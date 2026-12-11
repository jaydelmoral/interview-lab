"""Spec 0006 on the server: creating an assessment, the clock, the autosave, the drafts graded when time ends, the score, the integrity counters,
the practice grade that keeps nothing, and the history. A fake clock and a scripted grader (no JVM)."""
import json
import unittest
from pathlib import Path

from tests.helpers import ROOT, RunningServer

ATTEMPT = "a" * 32


class FakeClock:
    def __init__(self):
        self.now = 1_800_000_000.0

    def __call__(self):
        return self.now

    def advance(self, seconds):
        self.now += seconds


def script(srv):
    """The grader reads the code: `ALL` passes every test of the problem, `HALF` the first one, anything else none."""
    def grade(pid, path, lang="es", only=None, capture=False):
        code = Path(path).read_text()
        meta = json.loads((ROOT / "problems" / pid / "meta.json").read_text(encoding="utf-8"))
        n = len(meta["tests"]) if "ALL" in code else 1 if "HALF" in code else 0
        tests = [{"id": t["id"], "title": t["title"], "category": t["category"], "points": t["points"], "passed": i < n, "status": "passed" if i < n else "failed", "ms": 1, "detail": "",
                  "fail_why": "", "fail_how": ""} for i, t in enumerate(meta["tests"])]
        return {"problem": pid, "title": pid, "lang": lang, "timestamp": "t", "compile": {"ok": True, "message": ""}, "tests": tests,
                "score": sum(t["points"] for t in tests if t["passed"]), "max": sum(t["points"] for t in tests)}
    srv.grader.grade = grade


def points(pid):
    meta = json.loads((ROOT / "problems" / pid / "meta.json").read_text(encoding="utf-8"))
    return [t["points"] for t in meta["tests"]]


class AssessmentApiTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.srv = RunningServer()
        cls.c = cls.srv.client
        cls.clock = cls.srv.handlers.exams.clock = FakeClock()
        script(cls.srv)

    @classmethod
    def tearDownClass(cls):
        cls.srv.close()

    def create(self, **kw):
        st, e = self.c.post("/api/exams", {"template": "assessment", "language": "java", "lang": "en", **kw})
        self.assertEqual(200, st, e)
        return e

    def start(self, e, **kw):
        return self.c.post(f"/api/exams/{e['id']}/start", {"section": 0, "attempt": ATTEMPT, **kw})

    def submit(self, e, task, code):
        return self.c.post("/api/grade", {"problem": e["sections"][0]["items"][task]["id"], "code": code, "exam": e["id"], "attempt": ATTEMPT})

    def save(self, e, task, code, attempt=ATTEMPT):
        return self.c.post(f"/api/exams/{e['id']}/code", {"section": 0, "problem": e["sections"][0]["items"][task]["id"], "code": code, "attempt": attempt})

    def finish(self, e, early=False):
        return self.c.post(f"/api/exams/{e['id']}/finish", {"sections": [{"section": 0}], "attempt": ATTEMPT, "early": early, "lang": "en"})

    # ---- creating
    def test_the_default_assessment_is_four_tasks_of_rising_difficulty_on_one_clock_of_70_minutes(self):
        e = self.create()
        self.assertEqual(1, len(e["sections"]))
        s = e["sections"][0]
        self.assertEqual((70, 70), (s["minutes"], e["total_minutes"]))
        self.assertEqual([1, 2, 3, 4], [i["tier"] for i in s["items"]])
        self.assertTrue(all(i["type"] == "code" for i in s["items"]))
        self.assertEqual(4, len({i["id"] for i in s["items"]}))
        c = e["config"]
        self.assertEqual(("assessment", "rising", 4, 70), (c["template"], c["profile"], c["tasks"], c["minutes"]))
        self.assertEqual(e, self.c.get(f"/api/exams/{e['id']}?lang=en")[1])            # what is stored is what is served

    def test_the_clock_adjusts_to_the_tasks_and_can_be_edited(self):
        self.assertEqual(40, self.create(profile="medium", tasks=2)["total_minutes"])
        self.assertEqual(75, self.create(profile="hard", tasks=3)["total_minutes"])
        self.assertEqual(55, self.create(minutes=55)["total_minutes"])
        self.assertEqual(20, self.create(tasks=1)["total_minutes"])
        st, plan = self.c.get("/api/assessment/plan?tasks=2&profile=medium")
        self.assertEqual((200, 40, [3, 3], 40, [10, 15, 20, 25]), (st, plan["minutes"], plan["tiers"], plan["default_minutes"], plan["tier_minutes"]))
        self.assertEqual(70, self.c.get("/api/assessment/plan")[1]["minutes"])         # the defaults are the standard assessment

    def test_what_the_builder_sends_is_checked(self):
        for body in ({"profile": "nope"}, {"tasks": 0}, {"tasks": 7}, {"tasks": "4"}, {"minutes": 14}, {"minutes": 181}, {"minutes": True}, {"language": "python"}):
            with self.subTest(body):
                self.assertEqual(400, self.c.post("/api/exams", {"template": "assessment", **body})[0])
        for q in ("tasks=0", "tasks=9", "profile=x", "minutes=5", "tasks=abc"):
            self.assertEqual(400, self.c.get("/api/assessment/plan?" + q)[0], q)

    def test_it_says_how_many_it_can_make_instead_of_repeating_a_problem(self):
        # The pool is limited here to three senior problems: with the real catalog the shortage cannot happen any more (there are six senior problems and an
        # assessment has at most six tasks), and what this test guards is the answer, not the size of the catalog.
        catalog = self.srv.handlers.exams.catalog
        real = catalog.candidates
        seniors = [c for c in real() if c["module"] == "coding" and c["level"] == "sr"]
        self.assertGreaterEqual(len(seniors), 4)
        catalog.candidates = lambda *a, **k: [c for c in real(*a, **k) if c not in seniors or c in seniors[:3]]
        self.addCleanup(lambda: catalog.__dict__.pop("candidates", None))
        st, r = self.c.post("/api/exams", {"template": "assessment", "profile": "hard", "tasks": 6, "lang": "en"})
        self.assertEqual(422, st)
        self.assertEqual(3, r["available"])
        self.assertIn("senior", r["notes"][0]["text"])
        self.assertIn("3", r["notes"][0]["text"])
        st, e = self.c.post("/api/exams", {"template": "assessment", "profile": "hard", "tasks": 3, "lang": "en"})              # as many as there are: it is fine
        self.assertEqual(200, st)
        self.assertEqual(3, len(e["sections"][0]["items"]))

    def test_an_ordinary_simulation_is_not_touched(self):
        st, e = self.c.post("/api/exams", {"modules": ["coding"], "seniority": "mid", "language": "java", "lang": "en"})
        self.assertEqual(200, st)
        self.assertNotIn("template", e["config"])
        self.assertTrue(all("tier" not in i for i in e["sections"][0]["items"]))

    # ---- the clock, the options and the autosave
    def test_integrity_is_on_unless_the_person_turns_it_off_before_starting(self):
        a, b = self.create(), self.create()
        self.assertTrue(self.start(a)[1]["integrity"])
        self.assertFalse(self.start(b, integrity=False)[1]["integrity"])
        self.assertFalse(self.c.post(f"/api/exams/{a['id']}/start", {"section": 0, "attempt": ATTEMPT, "integrity": False})[1]["integrity"] is False)   # chosen once: asking again changes nothing

    def test_the_autosave_needs_a_running_section_and_one_of_its_own_tasks(self):
        e = self.create()
        self.assertEqual(400, self.save(e, 0, "x")[0])                                  # not started
        self.start(e)
        self.assertEqual(200, self.save(e, 0, "class A {}")[0])
        for body in ({"section": 0, "problem": "sql-001-vip-customers", "code": "x"}, {"section": 0, "problem": e["sections"][0]["items"][0]["id"], "code": 5}, {"section": 3, "problem": "x", "code": "x"},
                     {"section": 0, "problem": e["sections"][0]["items"][0]["id"], "code": "x" * 60_000}):
            with self.subTest(str(body)[:50]):
                self.assertEqual(400, self.c.post(f"/api/exams/{e['id']}/code", {**body, "attempt": ATTEMPT})[0])
        self.assertEqual(400, self.save(e, 0, "x", attempt="not-an-attempt")[0])
        self.clock.advance(70 * 60 + 60)                                                 # past the deadline and its grace
        self.assertEqual(400, self.save(e, 0, "class B {}")[0])

    # ---- the end: drafts are graded, the best version stays, the score is the formula
    def test_code_written_and_never_submitted_is_graded_when_time_ends(self):
        e = self.create()
        self.start(e)
        self.save(e, 2, "// ALL")                                                         # only task 3, never submitted
        self.clock.advance(71 * 60)
        st, rec = self.finish(e, early=True)                                              # the client says "early" but the server's clock says time is up
        self.assertEqual(200, st, rec)
        a = rec["assessment"]
        self.assertEqual((171, 0.0, False), (a["score"], a["bonus"], a["finished_early"]))   # 570 x 3/10
        self.assertEqual([0.0, 0.0, 1.0, 0.0], [t["fraction"] for t in a["tasks"]])
        self.assertEqual([False] * 4, [t["submitted"] for t in a["tasks"]])
        self.assertEqual(600, a["max"])
        self.assertEqual(360, a["pass_line"])

    def test_an_earlier_better_submission_stays_when_the_last_draft_is_worse(self):
        e = self.create()
        self.start(e)
        self.assertEqual(100, round(100 * self.submit(e, 0, "// ALL")[1]["score"] / sum(points(e["sections"][0]["items"][0]["id"]))))
        self.save(e, 0, "// NONE")                                                        # changed after the submission: graded at the end, 0 points
        self.clock.advance(71 * 60)
        a = self.finish(e)[1]["assessment"]
        self.assertEqual(1.0, a["tasks"][0]["fraction"])
        self.assertTrue(a["tasks"][0]["submitted"])
        self.assertEqual(57, a["score"])                                                   # the easiest task alone: 570 x 1/10

    def test_a_draft_equal_to_the_last_submission_is_not_graded_twice(self):
        e = self.create()
        self.start(e)
        self.submit(e, 0, "// HALF")
        self.save(e, 0, "// HALF")
        graded = []
        original = self.srv.grader.grade
        self.srv.grader.grade = lambda *a, **k: (graded.append(1), original(*a, **k))[1]
        try:
            self.clock.advance(71 * 60)
            self.finish(e)
        finally:
            self.srv.grader.grade = original
        self.assertEqual([], graded)

    def test_a_task_left_as_its_template_earns_nothing_and_is_not_graded(self):
        e = self.create()
        self.start(e)
        starter = self.c.get(f"/api/problems/{e['sections'][0]['items'][0]['id']}")[1]["starter"]
        self.save(e, 0, starter.replace("\n", "\r\n") + "   ")                    # only opened: the editor still holds the template (other line endings, a trailing blank)
        self.save(e, 1, "   \n")                                                      # and a blank editor
        self.save(e, 2, "// ALL")                                                      # while a task with real work is graded
        graded = []
        original = self.srv.grader.grade
        self.srv.grader.grade = lambda pid, *a, **k: (graded.append(pid), original(pid, *a, **k))[1]
        try:
            self.clock.advance(71 * 60)
            a = self.finish(e)[1]["assessment"]
        finally:
            self.srv.grader.grade = original
        self.assertEqual([e["sections"][0]["items"][2]["id"]], graded)
        self.assertEqual([0.0, 0.0, 1.0, 0.0], [t["fraction"] for t in a["tasks"]])

    def test_finishing_early_with_every_task_submitted_adds_the_bonus(self):
        e = self.create()
        self.start(e)
        for i in range(4):
            self.assertEqual(200, self.submit(e, i, "// ALL")[0])
        self.clock.advance(50 * 60)                                                       # 20 of 70 minutes left
        st, rec = self.finish(e, early=True)
        a = rec["assessment"]
        self.assertEqual((579, 570.0, 8.6, True), (a["score"], a["base"], a["bonus"], a["finished_early"]))      # 30 x 20/70
        self.assertTrue(all(t["submitted"] for t in a["tasks"]))
        self.assertEqual(self.finish(e, early=True)[1], rec)                              # finishing twice returns the stored result
        self.assertEqual(20, round(70 - a["used_min"]))

    def test_the_bonus_needs_a_submission_in_every_task_and_the_finish_button(self):
        e = self.create()
        self.start(e)
        for i in range(3):
            self.submit(e, i, "// ALL")
        self.save(e, 3, "// ALL")                                                         # the fourth is only a draft: graded at the end, but not a submission
        self.clock.advance(10 * 60)
        a = self.finish(e, early=True)[1]["assessment"]
        self.assertEqual(570, a["score"])
        self.assertEqual((0.0, False), (a["bonus"], a["bonus_eligible"]))

    def test_the_category_breakdown_comes_from_the_best_graded_version(self):
        e = self.create()
        self.start(e)
        self.submit(e, 0, "// ALL")
        self.clock.advance(71 * 60)
        cats = self.finish(e)[1]["assessment"]["categories"]
        meta = json.loads((ROOT / "problems" / e["sections"][0]["items"][0]["id"] / "meta.json").read_text(encoding="utf-8"))
        want = {}
        for t in meta["tests"]:
            want[t["category"]] = want.get(t["category"], 0) + t["points"]
        self.assertEqual(want, {k: v["got"] for k, v in cats.items() if k in want and v["got"]})

    # ---- integrity
    def test_integrity_counters_are_recorded_when_on_and_only_grow(self):
        e = self.create()
        self.start(e)
        post = lambda c: self.c.post(f"/api/exams/{e['id']}/events", {"attempt": ATTEMPT, "counters": c})      # noqa: E731
        self.assertEqual((200, True), (post({"switches": 2, "away_ms": 5000, "pastes": 1, "paste_chars": 300, "paste_max": 300})[0], True))
        self.assertTrue(post({"switches": 1, "away_ms": 100, "pastes": 3, "paste_chars": 100, "paste_max": 50, "text": "my secret code"})[1]["saved"])
        self.clock.advance(71 * 60)
        integ = self.finish(e)[1]["assessment"]["integrity"]
        self.assertEqual({"switches": 2, "away_ms": 5000, "pastes": 3, "paste_chars": 300, "paste_max": 300}, integ)
        self.assertNotIn("secret", json.dumps(integ))                                      # counters only, never text
        state = json.loads(next((self.srv.home / "exam-attempts").glob(f"{e['id']}-*.json")).read_text())
        self.assertNotIn("secret", json.dumps(state["integrity"]))

    def test_nothing_is_recorded_when_the_person_turned_it_off(self):
        e = self.create()
        self.start(e, integrity=False)
        st, r = self.c.post(f"/api/exams/{e['id']}/events", {"attempt": ATTEMPT, "counters": {"switches": 9}})
        self.assertEqual((200, False), (st, r["saved"]))
        self.clock.advance(71 * 60)
        a = self.finish(e)[1]["assessment"]
        self.assertEqual((False, None), (a["integrity_on"], a["integrity"]))

    def test_the_events_are_only_for_assessments_and_need_an_attempt(self):
        _, plain = self.c.post("/api/exams", {"modules": ["unix"], "language": "java", "lang": "en"})
        self.assertEqual(400, self.c.post(f"/api/exams/{plain['id']}/events", {"attempt": ATTEMPT, "counters": {}})[0])
        e = self.create()
        self.assertEqual(400, self.c.post(f"/api/exams/{e['id']}/events", {"counters": {}})[0])

    # ---- the practice grade keeps nothing
    def test_a_practice_grade_is_graded_and_stored_nowhere(self):
        pid = self.create()["sections"][0]["items"][0]["id"]
        runs = self.srv.home / "runs"
        before = sorted(map(str, runs.rglob("*"))) if runs.exists() else []
        results = runs / "results.jsonl"
        lines = results.read_text().count("\n") if results.exists() else 0
        st, r = self.c.post("/api/grade", {"problem": pid, "code": "// ALL", "dry": True, "lang": "en"})
        self.assertEqual((200, r["max"]), (st, sum(points(pid))))
        self.assertEqual(r["max"], r["score"])
        self.assertNotIn("solution", r)
        after = sorted(map(str, runs.rglob("*"))) if runs.exists() else []
        self.assertEqual(before, after)
        self.assertEqual(lines, results.read_text().count("\n") if results.exists() else 0)
        self.assertEqual([], [a for a in self.c.get("/api/history")[1]["code"] if a["problem"] == pid])
        for body in ({"problem": pid, "code": "x", "dry": True, "exam": "20260101-000000-abcd", "attempt": ATTEMPT}, {"problem": "nope-nope", "code": "x", "dry": True}, {"problem": pid, "code": 5, "dry": True},
                     {"problem": "sql-001-vip-customers", "code": "select 1", "dry": True}):
            with self.subTest(str(body)[:40]):
                self.assertEqual(400, self.c.post("/api/grade", body)[0])

    # ---- the history
    def test_the_history_lists_the_assessment_with_its_scale_score(self):
        e = self.create(profile="medium", tasks=2)
        self.start(e)
        self.submit(e, 0, "// ALL")
        self.submit(e, 1, "// ALL")
        self.clock.advance(5 * 60)
        rec = self.finish(e, early=True)[1]
        self.assertGreater(rec["assessment"]["bonus"], 0)
        recent = self.c.get("/api/history")[1]["recent"][0]
        self.assertEqual(rec["assessment"]["score"], recent["scale_score"])
        self.assertEqual(("medium", 2, [3, 3]), (recent["assessment"]["profile"], recent["assessment"]["tasks_count"], recent["assessment"]["tiers"]))
        self.assertFalse(recent["abandoned"])
        self.assertGreater(recent["overall"], 90)                                          # the percentage is the weighted fraction: it feeds the averages

    def test_an_assessment_finished_without_sending_or_saving_anything_is_abandoned(self):
        e = self.create()
        self.start(e)
        self.clock.advance(71 * 60)
        rec = self.finish(e)[1]
        self.assertEqual(0, rec["assessment"]["score"])
        recent = self.c.get("/api/history")[1]["recent"][0]
        self.assertTrue(recent["abandoned"])


if __name__ == "__main__":
    unittest.main()
