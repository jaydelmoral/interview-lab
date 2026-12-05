"""Spec 0012: what the person has submitted, read back. The rules (pure), the service over a temporary attempts folder with and without summary
files, and the endpoints, including a real grading through the fake grader and every way of asking for something that is not there."""
import json
import shutil
import tempfile
import unittest
from datetime import datetime, timedelta
from pathlib import Path

from interview_lab.application.errors import NotFound
from interview_lab.application.submissions import SubmissionService
from interview_lab.domain import submissions as rules
from tests.helpers import RunningServer

PID = "001-seat-lookup"


def rec(at, score=5, top=10, passed=1, total=2, pid=PID):
    return {"problem_id": pid, "kind": "code", "attempted_at": at, "score": score, "max": top, "passed": passed, "total": total}


class RulesTest(unittest.TestCase):
    def test_a_stamp_is_a_time_and_only_a_time(self):
        self.assertEqual(datetime(2026, 12, 4, 20, 9, 48), rules.stamp_time("20261204-200948"))
        self.assertEqual(datetime(2026, 12, 4, 20, 9, 48), rules.stamp_time("20261204-200948-3"))             # the same second twice
        for bad in ("", None, 5, "2026-12-04", "20261204-2009", "20261304-200948", "../20261204-200948", "20261204-200948.java", "20261204-200948-1234"):
            self.assertIsNone(rules.stamp_time(bad), bad)

    def test_the_state_of_a_result(self):
        for args, want in (((10, 10), "accepted"), ((12, 10), "accepted"), ((5, 10), "partial"), ((0, 10), "failed"), ((0, 0), "failed"), ((0, 10, False), "error"),
                           ((10, 10, False), "error"), ((None, 10), None), ((5, None), None), ((True, 10), "partial")):
            with self.subTest(args):
                self.assertEqual(want, rules.state_of(*args))

    def test_old_submissions_take_the_first_unused_record_within_two_minutes(self):
        t = datetime(2026, 12, 4, 20, 9, 0)
        records = [rec("2026-12-04 20:09:20", 3), rec("2026-12-04 20:10:05", 7), rec("2026-12-04 20:30:00", 10)]
        got = rules.match_history([("a", t), ("b", t + timedelta(seconds=40))], records)
        self.assertEqual({"a": 3, "b": 7}, {k: v["score"] for k, v in got.items()})                         # each record is used once, the oldest picks first
        self.assertEqual({}, rules.match_history([("late", t + timedelta(minutes=30, seconds=1))], records))   # nothing within two minutes after it
        self.assertEqual({}, rules.match_history([("early", t - timedelta(minutes=5))], records[:1]))        # a record cannot come before its submission
        self.assertEqual({}, rules.match_history([("x", t)], [rec("not a time"), {"attempted_at": None}]))

    def test_the_progress_of_an_exercise(self):
        a = rules.progress_of([rec("2026-12-01 10:00:00", 3), rec("2026-12-02 10:00:00", 7)])
        self.assertEqual({"state": "attempted", "best": 7, "max": 10, "attempts": 2, "last": "2026-12-02 10:00:00"}, a)
        b = rules.progress_of([rec("2026-12-01 10:00:00", 10), rec("2026-12-03 10:00:00", 2)])
        self.assertEqual(("solved", 10, 2), (b["state"], b["best"], b["attempts"]))                          # solved stays solved


class FakeHistory:
    def __init__(self, records):
        self.records = records

    def attempts(self, profile):
        return list(self.records)


class ServiceTest(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp(prefix="ilab-sub-"))
        self.addCleanup(shutil.rmtree, self.dir, ignore_errors=True)
        (self.dir / PID).mkdir()

    def make(self, records=()):
        return SubmissionService(self.dir, FakeHistory(list(records)), "local", 1000)

    def code(self, stamp, text="class Solution {}", ext="java", summary=None):
        (self.dir / PID / f"{stamp}.{ext}").write_text(text)
        if summary is not None:
            (self.dir / PID / f"{stamp}.report.json").write_text(json.dumps(summary))

    def test_nothing_submitted(self):
        self.assertEqual({"items": [], "total": 0}, self.make().list(PID))
        self.assertEqual({"items": [], "total": 0}, self.make().list("never-submitted"))                 # no folder is no submissions, not an error
        self.assertEqual({"exercises": {}, "solved": 0, "attempted": 0}, self.make().progress())

    def test_a_new_submission_carries_its_exact_summary_and_the_newest_comes_first(self):
        self.code("20261204-200000", summary={"at": "x", "score": 4, "max": 10, "passed": 1, "total": 3, "compiled": True, "ms": 12})
        self.code("20261204-210000", summary={"at": "x", "score": 10, "max": 10, "passed": 3, "total": 3, "compiled": True, "ms": 30})
        self.code("20261204-220000", summary={"at": "x", "score": 0, "max": 10, "passed": 0, "total": 3, "compiled": False, "ms": None})
        out = self.make().list(PID)
        self.assertEqual(3, out["total"])
        self.assertEqual(["20261204-220000", "20261204-210000", "20261204-200000"], [e["id"] for e in out["items"]])
        self.assertEqual(["error", "accepted", "partial"], [e["state"] for e in out["items"]])
        newest = out["items"][1]
        self.assertEqual(("2026-12-04 21:00:00", 10, 10, 3, 3, 30, "java"), (newest["at"], newest["score"], newest["max"], newest["passed"], newest["total"], newest["ms"], newest["ext"]))
        self.assertNotIn("path", newest)                                                                    # no server path ever goes out

    def test_an_old_submission_takes_its_result_from_the_history_and_is_never_lost_without_one(self):
        self.code("20261204-200000")
        self.code("20261204-203000")
        self.code("20261204-210000")
        records = [rec("2026-12-04 20:00:25", 4), rec("2026-12-04 21:00:10", 10, 10, 2, 2)]                 # nothing near the second file
        got = {e["id"]: e for e in self.make(records).list(PID)["items"]}
        self.assertEqual(("partial", 4), (got["20261204-200000"]["state"], got["20261204-200000"]["score"]))
        self.assertEqual(("accepted", 2, 2), (got["20261204-210000"]["state"], got["20261204-210000"]["passed"], got["20261204-210000"]["total"]))
        self.assertEqual((None, None, None), (got["20261204-203000"]["state"], got["20261204-203000"]["score"], got["20261204-203000"]["max"]))   # still listed

    def test_a_broken_summary_is_ignored_and_other_files_are_not_submissions(self):
        self.code("20261204-200000")
        (self.dir / PID / "20261204-200000.report.json").write_text("{not json")
        self.code("20261204-210000", summary={"score": "ten", "max": 10, "passed": 1, "total": 1})          # wrong types
        for junk in ("notes.txt", "20261204-200000.java.bak", "2026-12-04.java", ".hidden", "20261399-000000.java"):
            (self.dir / PID / junk).write_text("x")
        (self.dir / PID / "20261204-230000.java").mkdir()                                                    # a folder with a code-like name
        self.assertEqual(["20261204-210000", "20261204-200000"], [e["id"] for e in self.make().list(PID)["items"]])

    def test_the_list_is_limited_to_fifty_and_says_how_many_there_are(self):
        for i in range(60):
            self.code(f"20261204-{i // 60:02d}{i % 60:02d}00", ext="java")
        out = self.make().list(PID)
        self.assertEqual((50, 60), (len(out["items"]), out["total"]))
        self.assertEqual("20261204-005900", out["items"][0]["id"])

    def test_one_submission_with_its_code_and_whether_it_can_go_back_into_the_editor(self):
        self.code("20261204-200000", text="class Solution { int f() { return 1; } }", summary={"score": 1, "max": 2, "passed": 1, "total": 2})
        self.code("20261204-210000", text='{"A.java": "class A {}"}', ext="json")
        sub = self.make().get(PID, "20261204-200000")
        self.assertEqual(("class Solution { int f() { return 1; } }", True, "partial"), (sub["code"], sub["loadable"], sub["state"]))
        self.assertFalse(self.make().get(PID, "20261204-210000")["loadable"])                               # a multi-file submission is JSON: copy, not load
        self.assertEqual(5, len(SubmissionService(self.dir, FakeHistory([]), "local", 5).get(PID, "20261204-200000")["code"]))   # never more than the code limit

    def test_what_does_not_exist_or_is_not_valid_is_not_found_and_nothing_outside_the_folder_is_read(self):
        (self.dir.parent / "secret.java").write_text("SECRET")
        self.addCleanup((self.dir.parent / "secret.java").unlink)
        self.code("20261204-200000")
        svc = self.make()
        for pid, stamp in ((PID, "20261204-999999"), (PID, "../secret"), (PID, "..%2fsecret"), (PID, "20261204-200000.java"), (PID, "20261204-200000/x"),
                           ("../" + self.dir.name, "20261204-200000"), ("..", "x"), ("/etc", "20261204-200000"), (None, "20261204-200000"), (5, "20261204-200000"),
                           ("a" * 70, "20261204-200000"), ("UPPER-case", "20261204-200000")):
            with self.subTest(pid=pid, stamp=stamp), self.assertRaises(NotFound):
                svc.get(pid, stamp)
        for pid in ("../x", "..", "/etc", None, 5, ""):
            with self.subTest(list=pid), self.assertRaises(NotFound):
                svc.list(pid)

    def test_progress_over_several_exercises_and_kinds(self):
        records = [rec("2026-12-01 10:00:00", 3, pid="002-first-non-repeating-char"), rec("2026-12-02 10:00:00", 10, pid="002-first-non-repeating-char"),
                   rec("2026-12-02 11:00:00", 5, pid="003-gift-card-pair"), {**rec("2026-12-03 09:00:00", 2, 4, pid="101-predice-la-salida"), "kind": "quiz"}]
        p = self.make(records).progress()
        self.assertEqual((1, 3), (p["solved"], p["attempted"]))
        self.assertEqual("solved", p["exercises"]["002-first-non-repeating-char"]["state"])
        self.assertEqual(("attempted", 5, 10, 1), tuple(p["exercises"]["003-gift-card-pair"][k] for k in ("state", "best", "max", "attempts")))
        self.assertIn("101-predice-la-salida", p["exercises"])                                              # the output quiz counts by its own score
        self.assertEqual({"exercises": {}, "solved": 0, "attempted": 0}, SubmissionService(self.dir, None, "local", 1000).progress())     # no history: no progress, no error

        class Broken:
            def attempts(self, profile):
                raise RuntimeError("database is locked")
        self.assertEqual(0, SubmissionService(self.dir, Broken(), "local", 1000).progress()["attempted"])


class EndpointTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rs = RunningServer()
        cls.c = cls.rs.client

    @classmethod
    def tearDownClass(cls):
        cls.rs.close()

    def test_a_graded_submission_appears_with_its_summary_and_its_code(self):
        code = "class Solution { static boolean isBooked(int[] a, int s) { return false; } }"
        st, report = self.c.post("/api/grade", {"problem": PID, "code": code, "lang": "en"})
        self.assertEqual(200, st, report)
        st, listing = self.c.get(f"/api/problems/{PID}/submissions")
        self.assertEqual((200, 1), (st, listing["total"]))
        item = listing["items"][0]
        self.assertEqual((5, 10, "partial", "java"), (item["score"], item["max"], item["state"], item["ext"]))      # from the summary the grading left beside the code
        st, one = self.c.get(f"/api/problems/{PID}/submissions/{item['id']}")
        self.assertEqual((200, code, True), (st, one["code"], one["loadable"]))
        st, progress = self.c.get("/api/progress")
        self.assertEqual(200, st)
        self.assertEqual(("attempted", 5, 10, 1), tuple(progress["exercises"][PID][k] for k in ("state", "best", "max", "attempts")))

    def test_a_summary_file_is_written_beside_the_code_and_it_is_not_taken_for_a_submission(self):
        folder = self.rs.home / "runs" / "attempts" / PID
        self.c.post("/api/grade", {"problem": PID, "code": "class Solution { }", "lang": "en"})
        names = sorted(p.name for p in folder.iterdir())
        self.assertTrue(any(n.endswith(".report.json") for n in names), names)
        self.assertEqual(len([n for n in names if n.endswith(".java")]), self.c.get(f"/api/problems/{PID}/submissions")[1]["total"])

    def test_every_way_of_asking_for_something_that_is_not_there(self):
        for path in (f"/api/problems/{PID}/submissions/20261204-999999", "/api/problems/never-submitted/submissions/20261204-200000",
                     "/api/problems/..%2f..%2fetc/submissions", f"/api/problems/{PID}/submissions/..%2f..%2fetc%2fpasswd", f"/api/problems/{PID}/submissions/20261204-200000.java",
                     f"/api/problems/{PID}/submissions/x", "/api/problems/AB/submissions"):
            with self.subTest(path):
                st, _ = self.c.get(path)
                self.assertEqual(404, st)
        self.assertEqual((200, 0), (self.c.get("/api/problems/never-submitted/submissions")[0], self.c.get("/api/problems/never-submitted/submissions")[1]["total"]))


if __name__ == "__main__":
    unittest.main()
