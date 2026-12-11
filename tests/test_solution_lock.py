"""Spec 0018, D2 and D9: the solution is locked on the server until the person has a graded submission of the exercise, and the app says which version it is.

Until now *the solution unlocks after your first submission* was kept by the page alone: `GET /api/problems/{id}/solution` answered anyone with the reference
code. A rule that only the page keeps cannot be promised to anything else that talks to the app (the MCP server of this spec, a script, a plugin)."""
import json
import unittest
from pathlib import Path

import interview_lab
from interview_lab.application.errors import Forbidden, NotFound
from interview_lab.application.services import GuideService
from interview_lab.application.submissions import SubmissionService
from tests.helpers import ROOT, RunningServer

PID = "005-booking-windows"                    # an exercise with an explained solution
CODE = "class Solution { }"
GUIDE = {"hints": [{"es": "uno", "en": "one"}, {"es": "dos", "en": "two"}], "approach": {"es": "Enfoque", "en": "Approach"}, "complexity": {"es": "O(n)", "en": "O(n)"},
         "concepts": [], "review": "draft"}


class FakeProblems:
    def __init__(self, guides):
        self.guides, self.reference_asked = guides, []

    def guide(self, pid):
        return self.guides.get(pid)

    def reference_files(self, pid):
        self.reference_asked.append(pid)
        return [{"name": "Solution.java", "code": "class Solution { /* the answer */ }"}]


class FakeSubmissions:
    def __init__(self, *done):
        self.done, self.asked = set(done), []

    def has_submission(self, pid):
        self.asked.append(pid)
        return pid in self.done


class LockInTheServiceTest(unittest.TestCase):
    def service(self, *done, guides=None):
        self.problems = FakeProblems({"p": GUIDE} if guides is None else guides)
        self.submissions = FakeSubmissions(*done)
        return GuideService(self.problems, None, self.submissions)

    def test_the_solution_is_locked_until_the_person_has_a_graded_submission(self):
        svc = self.service()
        with self.assertRaises(Forbidden) as cm:
            svc.solution("p", "en")
        self.assertEqual(("locked", {"reason": "no_submission"}), (cm.exception.message, cm.exception.details))
        self.assertEqual([], self.problems.reference_asked)                       # the reference code was not even read

    def test_with_a_submission_the_solution_is_what_it_always_was(self):
        out = self.service("p").solution("p", "en")
        self.assertEqual({"approach", "complexity", "files", "review"}, set(out))
        self.assertEqual("Approach", out["approach"])
        self.assertEqual("Solution.java", out["files"][0]["name"])

    def test_an_exercise_with_nothing_to_lock_is_not_found_before_and_after(self):
        for guides in ({}, {"p": GUIDE | {"approach": None}}):
            for done in ((), ("p",)):
                with self.subTest(guides=sorted(guides), done=done), self.assertRaises(NotFound):
                    self.service(*done, guides=guides).solution("p", "en")

    def test_what_is_not_an_id_is_not_found(self):
        for bad in (None, 5, ["p"], {"p": 1}):
            with self.subTest(bad), self.assertRaises(NotFound):
                self.service("p").solution(bad, "en")

    def test_the_submission_service_answers_with_the_count_of_its_own_list(self):
        import tempfile
        home = Path(tempfile.mkdtemp(prefix="ilab-lock-"))
        svc = SubmissionService(home, None, "default", 50_000)
        self.assertFalse(svc.has_submission("001-seat-lookup"))
        (home / "001-seat-lookup").mkdir()
        (home / "001-seat-lookup" / "20261204-200948.java").write_text("class Solution {}")
        self.assertTrue(svc.has_submission("001-seat-lookup"))
        self.assertEqual(1, svc.list("001-seat-lookup")["total"])
        (home / "001-seat-lookup" / "20261204-200948.report.json").write_text("{}")      # a summary file is not a submission
        self.assertEqual(1, svc.list("001-seat-lookup")["total"])
        for bad in ("", "../x", None, 5, "AB"):
            self.assertFalse(svc.has_submission(bad), bad)


class LockOnTheRouteTest(unittest.TestCase):
    def setUp(self):
        self.srv = RunningServer()
        self.addCleanup(self.srv.close)
        self.c = self.srv.client

    def test_the_route_says_locked_with_a_reason_and_opens_after_the_first_graded_submission(self):
        st, body = self.c.get(f"/api/problems/{PID}/solution")
        self.assertEqual((403, {"error": "locked", "reason": "no_submission"}), (st, body))
        self.assertEqual(0, self.c.get(f"/api/problems/{PID}/submissions")[1]["total"])
        self.assertEqual(200, self.c.post("/api/grade", {"problem": PID, "code": CODE, "lang": "en"})[0])
        self.assertEqual(1, self.c.get(f"/api/problems/{PID}/submissions")[1]["total"])
        st, body = self.c.get(f"/api/problems/{PID}/solution?lang=en")
        self.assertEqual(200, st)
        self.assertEqual({"approach", "complexity", "files", "review"}, set(body))
        self.assertTrue(body["approach"] and body["files"])

    def test_it_opens_for_that_exercise_only(self):
        self.c.post("/api/grade", {"problem": PID, "code": CODE, "lang": "en"})
        self.assertEqual(200, self.c.get(f"/api/problems/{PID}/solution")[0])
        self.assertEqual(403, self.c.get("/api/problems/004-event-window/solution")[0])

    def test_what_does_not_count_as_a_graded_submission_does_not_unlock(self):
        self.assertEqual(200, self.c.post("/api/run", {"problem": PID, "code": CODE, "lang": "en"})[0])                       # a Run
        self.assertEqual(200, self.c.post("/api/grade", {"problem": PID, "code": CODE, "lang": "en", "dry": True})[0])        # the practice task of an assessment: kept nowhere
        self.assertEqual(0, self.c.get(f"/api/problems/{PID}/submissions")[1]["total"])
        self.assertEqual(403, self.c.get(f"/api/problems/{PID}/solution")[0])

    def test_nothing_to_unlock_is_not_found_and_so_is_an_unknown_exercise(self):
        for pid in ("sql-001-vip-customers", "ms-002-circuit-breaker", "101-predice-la-salida", "never-heard-of-it", "AB", "..%2f..%2fetc"):
            with self.subTest(pid):
                self.assertEqual(404, self.c.get(f"/api/problems/{pid}/solution")[0])

    def test_every_exercise_with_a_solution_is_locked_in_a_fresh_home(self):
        explained = [f.parent.name for f in sorted((ROOT / "problems").glob("*/guide.json")) if json.loads(f.read_text(encoding="utf-8")).get("approach")]
        self.assertGreaterEqual(len(explained), 25)
        for pid in explained:
            with self.subTest(pid):
                st, body = self.c.get(f"/api/problems/{pid}/solution")
                self.assertEqual((403, "locked"), (st, body.get("error")))
                self.assertNotIn("files", body)


class PageSourceTest(unittest.TestCase):
    """What the Solution tab does with the server's answer (the browser tests run it; these keep the shape of the code from drifting)."""

    def body(self):
        src = (ROOT / "web" / "workspace.js").read_text(encoding="utf-8")
        start = src.index("const drawSolution = async () => {")
        return src[start:src.index("/* ----", start)]

    def test_a_locked_answer_shows_the_unlock_note_and_is_not_an_error(self):
        body = self.body()
        self.assertIn("err.data && err.data.error === 'locked'", body)
        self.assertEqual(1, body.count("wsSolNeedsSubmit"))                        # one note, drawn by `lockedNote`...
        self.assertEqual(2, body.count("lockedNote()"))                           # ...before the request (the list says none) and after it (the server says locked)

    def test_an_answer_that_comes_after_the_person_moved_on_is_dropped(self):
        body = self.body()
        self.assertEqual(2, body.count("if (gone) return;"))                      # after the request, in the success path and in the failure path


class VersionTest(unittest.TestCase):
    def test_the_app_says_which_version_it_is_and_which_shape_its_answers_have(self):
        srv = RunningServer()
        self.addCleanup(srv.close)
        st, body = srv.client.get("/api/version")
        self.assertEqual((200, {"app": interview_lab.__version__, "api": 1}), (st, body))
        self.assertEqual(1, interview_lab.API_VERSION)

    def test_the_api_document_lists_both(self):
        text = (ROOT / "docs" / "API.md").read_text(encoding="utf-8")
        self.assertIn("| GET | `/api/version` |", text)
        row = text[text.index("/api/problems/{id}/solution"):].splitlines()[0]
        self.assertIn('`403 {"error": "locked", "reason": "no_submission"}`', row)


if __name__ == "__main__":
    unittest.main()
