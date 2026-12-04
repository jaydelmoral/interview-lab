"""Spec 0007 on the server: sections opened in any order, completed without being closed, still editable while their own clock runs, closed by time,
by hand or when the simulation finishes; a section never opened counts 0 % and adds nothing to the topics to review. A fake clock, no JVM."""
import unittest

from tests.helpers import RunningServer

ATTEMPT = "c" * 32


class FakeClock:
    def __init__(self):
        self.now = 1_800_000_000.0

    def __call__(self):
        return self.now

    def advance(self, seconds):
        self.now += seconds


class FreeSectionsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rs = RunningServer()
        cls.c = cls.rs.client
        cls.clock = cls.rs.handlers.exams.clock = FakeClock()

    @classmethod
    def tearDownClass(cls):
        cls.rs.close()

    def setUp(self):
        st, self.exam = self.c.post("/api/exams", {"modules": ["sql", "coding", "java-trivia"], "language": "java", "seniority": "mid", "lang": "en"})
        self.assertEqual(200, st, self.exam)
        self.eid = self.exam["id"]
        mods = [s["module"] for s in self.exam["sections"]]
        self.sql, self.coding, self.trivia = mods.index("sql"), mods.index("coding"), mods.index("java-trivia")
        self.limit = {i: s["minutes"] * 60 for i, s in enumerate(self.exam["sections"])}

    # ---- helpers
    def post(self, path, body=None, attempt=ATTEMPT):
        return self.c.post(f"/api/exams/{self.eid}/{path}", {"attempt": attempt, **(body or {})})

    def progress(self, attempt=ATTEMPT):
        st, out = self.c.get(f"/api/exams/{self.eid}/progress?attempt={attempt}")
        self.assertEqual(200, st, out)
        return out

    def state(self, i, attempt=ATTEMPT):
        return self.progress(attempt)["sections"][i]

    def keys(self, i):
        return [it["key"] for it in self.exam["sections"][i]["items"]]

    def wrong(self, i):
        return {k: 99 for k in self.keys(i)}

    # ---- the menu is built from the server
    def test_every_section_is_new_and_any_can_be_opened_first(self):
        out = self.progress()                                                   # an attempt the server has never seen
        self.assertEqual((False, ["new"] * 3), (out["finished"], [s["state"] for s in out["sections"]]))
        self.assertEqual([None] * 3, [s["remaining_ms"] for s in out["sections"]])
        last = len(self.exam["sections"]) - 1
        st, a = self.post("start", {"section": last})                           # the last one first: the creation order does not matter
        self.assertEqual((200, self.limit[last] * 1000), (st, a["remaining_ms"]))
        states = [s["state"] for s in self.progress()["sections"]]
        self.assertEqual("open", states[last])
        self.assertEqual(["new"] * last, states[:last])
        self.assertEqual(self.limit[last] * 1000, self.state(last)["remaining_ms"])
        self.clock.advance(60)
        self.assertEqual(self.limit[last] * 1000 - 60_000, self.state(last)["remaining_ms"])

    def test_progress_needs_a_valid_attempt_and_a_known_exam(self):
        for query in ("", "?attempt=nope", "?attempt=" + "z" * 32):
            with self.subTest(query):
                self.assertEqual(400, self.c.get(f"/api/exams/{self.eid}/progress{query}")[0])
        self.assertEqual(404, self.c.get(f"/api/exams/20200101-000000-abcd/progress?attempt={ATTEMPT}")[0])

    # ---- completed is not closed
    def test_a_completed_section_stays_open_and_editable_and_its_clock_does_not_restart(self):
        self.post("start", {"section": self.sql})
        self.post("answers", {"section": self.sql, "answers": self.wrong(self.sql)})
        self.clock.advance(120)
        st, view = self.post("complete", {"section": self.sql})
        self.assertEqual((200, "done"), (st, view["state"]))
        self.assertEqual(self.limit[self.sql] * 1000 - 120_000, view["remaining_ms"])
        self.assertEqual("done", self.state(self.sql)["state"])
        self.clock.advance(300)
        _, again = self.post("start", {"section": self.sql})                    # reopened to review: same window, less time
        self.assertEqual((self.limit[self.sql] * 1000 - 420_000, False), (again["remaining_ms"], again["expired"]))
        self.assertEqual(200, self.post("answers", {"section": self.sql, "answers": {self.keys(self.sql)[0]: 0}})[0])     # still editable
        self.assertEqual("done", self.state(self.sql)["state"])                 # reviewing does not undo the completion
        self.assertEqual(200, self.post("complete", {"section": self.sql})[0])   # and it can be completed again

    def test_complete_needs_a_section_that_is_open(self):
        self.assertEqual(400, self.post("complete", {"section": self.sql})[0])  # never started
        self.post("start", {"section": self.sql})
        for body in ({"section": 99}, {"section": -1}, {"section": "0"}, {"section": True}, {}):
            with self.subTest(str(body)):
                self.assertEqual(400, self.post("complete", body)[0])
        self.assertEqual(400, self.c.post(f"/api/exams/{self.eid}/complete", {"section": self.sql})[0])      # no attempt
        self.post("section", {"section": self.sql, "answers": {}})              # closed by hand
        self.assertEqual(400, self.post("complete", {"section": self.sql})[0])
        self.post("start", {"section": self.trivia})
        self.clock.advance(self.limit[self.trivia] + 120)                       # time is over (and its grace)
        self.assertEqual(400, self.post("complete", {"section": self.trivia})[0])

    def test_an_assessment_is_finished_as_a_whole(self):
        st, e = self.c.post("/api/exams", {"template": "assessment", "language": "java", "tasks": 1, "profile": "medium", "lang": "en"})
        self.assertEqual(200, st, e)
        self.c.post(f"/api/exams/{e['id']}/start", {"section": 0, "attempt": ATTEMPT})
        st, out = self.c.post(f"/api/exams/{e['id']}/complete", {"section": 0, "attempt": ATTEMPT})
        self.assertEqual(400, st)
        self.assertIn("assessment", out["error"])

    # ---- closing
    def test_a_completed_section_closes_by_time_and_is_graded_as_it_was_left(self):
        self.post("start", {"section": self.sql})
        half = {k: 99 for k in self.keys(self.sql)[:1]}
        self.post("answers", {"section": self.sql, "answers": half})
        self.post("complete", {"section": self.sql})
        self.clock.advance(self.limit[self.sql] + 600)                          # nobody looked at it: the time simply ran out
        view = self.state(self.sql)
        self.assertEqual(("closed", "time", 0), (view["state"], view["reason"], view["remaining_ms"]))
        self.assertNotIn("pct", view)                                           # nobody graded it yet: the page closes it
        self.assertEqual(400, self.post("answers", {"section": self.sql, "answers": half})[0])
        st, rep = self.post("section", {"section": self.sql, "answers": {self.keys(self.sql)[1]: 0}})     # a late claim is not trusted
        self.assertEqual((200, half), (st, rep["answers"]))
        self.assertIn("pct", self.state(self.sql))

    def test_closing_by_hand_shows_what_was_graded_and_measures_the_time_until_it_was_completed(self):
        self.post("start", {"section": self.sql})
        self.clock.advance(120)
        self.post("complete", {"section": self.sql})
        self.clock.advance(600)                                                 # ten idle minutes before pressing "close and see answers"
        st, rep = self.post("section", {"section": self.sql, "answers": self.wrong(self.sql)})
        self.assertEqual(200, st)
        view = self.state(self.sql)
        self.assertEqual(("closed", "closed", 0, 0), (view["state"], view["reason"], view["pct"], view["remaining_ms"]))
        self.assertEqual(2.0, view["used_min"])                                  # until the completion, not until the click
        self.assertEqual(400, self.post("complete", {"section": self.sql})[0])

    def test_a_code_section_closed_by_time_already_knows_its_score(self):
        self.post("start", {"section": self.coding})
        problem = self.exam["sections"][self.coding]["items"][0]["id"]
        self.assertEqual(200, self.c.post("/api/grade", {"problem": problem, "code": "x", "exam": self.eid, "attempt": ATTEMPT})[0])
        self.post("complete", {"section": self.coding})
        self.clock.advance(self.limit[self.coding] + 5)
        view = self.state(self.coding)
        self.assertEqual(("closed", "time"), (view["state"], view["reason"]))
        self.assertTrue(0 < view["pct"] <= 100, view)

    # ---- finishing the simulation
    def test_finishing_counts_a_section_never_opened_as_zero_and_not_as_missed_topics(self):
        self.post("start", {"section": self.sql})
        self.post("answers", {"section": self.sql, "answers": self.wrong(self.sql)})
        sections = [{"section": i, "title": s["title"]} for i, s in enumerate(self.exam["sections"])]
        st, rec = self.post("finish", {"sections": sections})
        self.assertEqual(200, st, rec)
        self.assertEqual(3, len(rec["sections"]))
        self.assertEqual([0, 0, 0], [s["score"] for s in rec["sections"]])
        run = self.c.get("/api/history")[1]["trend"][-1]
        detail = self.c.get(f"/api/history/runs/{run['id']}")[1]
        self.assertEqual(3, len(detail["sections"]))
        by_title = {s["title"]: s for s in detail["sections"]}
        self.assertEqual(0.0, by_title[self.exam["sections"][self.trivia]["title"]]["used_min"])        # never opened: no time
        titles = {m["section"] for m in detail["missed"]}
        self.assertEqual({self.exam["sections"][self.sql]["title"]}, titles)    # only what was opened and answered wrong
        out = self.progress()
        self.assertTrue(out["finished"])
        self.assertEqual("closed", out["sections"][self.sql]["state"])
        self.assertEqual("new", out["sections"][self.trivia]["state"])

    def test_finishing_a_simulation_where_nothing_was_opened_is_abandoned_as_before(self):
        before = self.c.get("/api/history")[1]["kpis"]
        sections = [{"section": i} for i in range(len(self.exam["sections"]))]
        self.assertEqual(200, self.post("finish", {"sections": sections})[0])
        after = self.c.get("/api/history")[1]["kpis"]
        self.assertEqual(before["runs"], after["runs"])                         # an abandoned run is not counted
        self.assertEqual(before["abandoned"] + 1, after["abandoned"])

    def test_the_time_of_a_completed_section_ends_where_it_was_completed(self):
        self.post("start", {"section": self.sql})
        self.post("answers", {"section": self.sql, "answers": self.wrong(self.sql)})
        self.clock.advance(150)                                                 # 2.5 minutes of work
        self.post("complete", {"section": self.sql})
        self.clock.advance(1200)                                                # the rest of the time went to other sections
        self.assertEqual(2.5, self.state(self.sql)["used_min"])
        self.assertEqual(200, self.post("finish", {"sections": [{"section": self.sql}]})[0])
        run = self.c.get("/api/history")[1]["trend"][-1]
        detail = self.c.get(f"/api/history/runs/{run['id']}")[1]
        self.assertEqual(2.5, detail["sections"][0]["used_min"])

    def test_a_completed_section_is_graded_from_the_saved_answers_when_the_simulation_finishes(self):
        other = "d" * 32
        self.post("start", {"section": self.sql}, attempt=other)                 # a probe attempt to learn the right answers
        _, probe = self.post("section", {"section": self.sql, "answers": {}}, attempt=other)
        right = {r["key"]: (r["expected_index"] if len(r["expected_index"]) > 1 else r["expected_index"][0]) for r in probe["items"]}
        self.post("start", {"section": self.sql})
        self.post("answers", {"section": self.sql, "answers": right})
        self.post("complete", {"section": self.sql})                             # never graded: no "close and see answers", no time out
        st, rec = self.post("finish", {"sections": [{"section": self.sql}]})
        self.assertEqual((200, 100), (st, rec["sections"][0]["score"]))


if __name__ == "__main__":
    unittest.main()
