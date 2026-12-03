"""Spec 0001 (usability batch): section order chosen by the user, and the history filtered to one simulation."""
import unittest

from interview_lab.domain import exam as ex
from tests.helpers import RunningServer


def cand(ref_id, module, level="mid"):
    return {"ref": {"t": "mcq", "id": ref_id}, "module": module, "level": level, "min_java": 0, "language": "any", "tags": [], "minutes": 1.5}


POOL = [cand(f"{m}-{i}", m) for m in ("architecture", "coding", "sql", "qa") for i in range(4)]


class SectionOrderTest(unittest.TestCase):
    def test_sections_follow_the_order_asked_for(self):
        e = ex.build({"modules": ["architecture", "coding", "sql"]}, POOL)
        self.assertEqual(["architecture", "coding", "sql"], [s["module"] for s in e["sections"]])
        self.assertEqual(["architecture", "coding", "sql"], e["config"]["modules"])

    def test_the_default_order_is_still_the_catalogue_order(self):
        e = ex.build({"modules": ["sql", "coding"]}, POOL)
        self.assertEqual(["sql", "coding"], [s["module"] for s in e["sections"]])      # asked for sql first: it is first
        e = ex.build({"modules": [m for m in ex.MODULE_ORDER if m in ("coding", "sql", "qa")]}, POOL)
        self.assertEqual(["coding", "sql", "qa"], [s["module"] for s in e["sections"]])

    def test_unknown_modules_duplicates_and_bad_shapes_are_ignored(self):
        e = ex.build({"modules": ["sql", "nope", "sql", 7, "qa"]}, POOL)
        self.assertEqual(["sql", "qa"], [s["module"] for s in e["sections"]])
        for bad in ("sql", None, {"sql": 1}, 5):
            self.assertEqual([], ex.build({"modules": bad}, POOL)["sections"], bad)


class FilteredHistoryTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.srv = RunningServer()
        cls.c = cls.srv.client

    @classmethod
    def tearDownClass(cls):
        cls.srv.close()

    def _make(self, modules):
        st, e = self.c.post("/api/exams", {"seniority": "sr", "language": "java", "version": 21, "pace": "standard", "modules": modules, "banks": [], "lang": "es"})
        self.assertEqual(st, 200)
        return e

    def _finish(self, e, attempt):
        self.c.post(f"/api/exams/{e['id']}/start", {"section": 0, "attempt": attempt})
        wrong = {i["key"]: 99 for i in e["sections"][0]["items"]}               # a real attempt that scores 0 (nothing at all would make the run "abandoned")
        self.c.post(f"/api/exams/{e['id']}/section", {"section": 0, "answers": wrong, "lang": "es", "attempt": attempt})
        st, _ = self.c.post(f"/api/exams/{e['id']}/finish", {"sections": [{"section": 0}], "attempt": attempt, "lang": "es"})
        self.assertEqual(st, 200)

    def test_the_created_exam_keeps_the_requested_order(self):
        e = self._make(["unix", "sql"])
        self.assertEqual(["unix", "sql"], [s["module"] for s in e["sections"]])
        st, again = self.c.get(f"/api/exams/{e['id']}")
        self.assertEqual(["unix", "sql"], [s["module"] for s in again["sections"]])        # the stored definition keeps it, so a retake does too

    def test_history_can_be_restricted_to_one_simulation(self):
        a, b = self._make(["sql"]), self._make(["unix"])
        self._finish(a, "a" * 32)
        self._finish(b, "b" * 32)
        st, whole = self.c.get("/api/history")
        self.assertGreaterEqual(whole["kpis"]["runs"], 2)
        st, only = self.c.get(f"/api/history?exam={a['id']}")
        self.assertEqual(200, st)
        self.assertEqual(1, only["kpis"]["runs"])
        self.assertEqual(1, len(only["recent"]))
        self.assertEqual(0, only["kpis"]["attempts"])                                      # code attempts are not tied to a simulation
        st, run = self.c.get(f"/api/history/runs/{only['recent'][0]['id']}")
        self.assertEqual(200, st)
        self.assertTrue(run["missed"])                                                     # what was missed is there to be reviewed

    def test_an_exam_without_finished_runs_gives_an_empty_report(self):
        c = self._make(["qa"])
        st, none = self.c.get(f"/api/history?exam={c['id']}")
        self.assertEqual((200, 0, []), (st, none["kpis"]["runs"], none["recent"]))

    def test_a_malformed_exam_id_is_refused(self):
        for bad in ("abc", "../../etc/passwd", "20261120-120000-zzzz", "1" * 40):
            self.assertEqual(400, self.c.get(f"/api/history?exam={bad}")[0], bad)


if __name__ == "__main__":
    unittest.main()
