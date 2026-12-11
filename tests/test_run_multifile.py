"""Spec 0005, amendment 2: every Java code exercise can Run, the multi-file ones (the microservices lab) too.

Those three exercises had no Run button: a Run executes the *sample* tests (or typed inputs, which only a single method has) and none of their
tests was marked as a sample, so the editor drew a Submit and nothing else. A Run counts for nothing and records nothing; a Submit runs them all."""
import importlib.util
import json
import shutil
import tempfile
import unittest
from pathlib import Path

from interview_lab.adapters.java_grader import JavaCodeGrader
from interview_lab.domain import guide as g
from tests.helpers import ROOT, RunningServer

LAB = {                                       # exercise -> the tests its statement shows, so the ones a Run executes (the others stay hidden for the Submit)
    "ms-001-orders-service": ["total", "idempotent"],
    "ms-002-circuit-breaker": ["closed", "opens", "halfopen_success"],
    "ms-003-write-the-tests": ["correct"],
}


def meta_of(pid):
    return json.loads((ROOT / "problems" / pid / "meta.json").read_text(encoding="utf-8"))


def java_code_exercises():
    for f in sorted((ROOT / "problems").glob("*/meta.json")):
        meta = json.loads(f.read_text(encoding="utf-8"))
        if meta.get("kind", "code") == "code" and meta.get("language", "java") == "java" and meta.get("grader") != "rules":
            yield meta


class EveryExerciseCanRunTest(unittest.TestCase):
    def test_every_java_code_exercise_of_the_bank_has_something_to_run(self):
        """The class of defect, not the three cases: a new exercise that forgets both `io` and a sample test fails here, with its name."""
        found = list(java_code_exercises())
        self.assertGreaterEqual(len(found), 30)
        self.assertEqual([], [m["id"] for m in found if not g.can_run(m)], "declare `io` (one method) or mark a test with \"sample\": true")

    def test_the_microservices_lab_marks_the_scenarios_its_statements_show(self):
        for pid, expected in LAB.items():
            with self.subTest(pid):
                meta = meta_of(pid)
                self.assertTrue(meta.get("files"), "a multi-file exercise: it has no `io`, so its samples are the way to Run")
                self.assertEqual(expected, g.sample_test_ids(meta))
                self.assertTrue(g.can_run(meta))

    def test_a_submit_still_has_tests_a_run_does_not_show(self):
        """The hidden part is what the score is made of: a Run that executed every test would be a Submit that counts for nothing."""
        for pid in ("ms-001-orders-service", "ms-002-circuit-breaker"):
            with self.subTest(pid):
                meta = meta_of(pid)
                self.assertLess(len(g.sample_test_ids(meta)), len(meta["tests"]))
        meta = meta_of("ms-003-write-the-tests")
        self.assertEqual({"correct"} | {f"m{i}" for i in range(1, 8)}, {t["id"] for t in meta["tests"]})   # the broken versions are the score: a Run never executes them

    def test_the_validator_asks_every_java_exercise_for_something_to_run_multi_file_ones_included(self):
        spec = importlib.util.spec_from_file_location("ilab_validate_run", ROOT / "tools" / "validate.py")
        validate = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(validate)
        pid = "ms-002-circuit-breaker"
        root = Path(tempfile.mkdtemp(prefix="ilab-val-run-"))
        self.addCleanup(shutil.rmtree, root, True)
        shutil.copytree(ROOT / "problems" / pid, root / pid)
        nothing = lambda issues: [m for level, m in issues if "nothing to run" in m]      # noqa: E731
        self.assertEqual([], nothing(validate.validate(root / pid, False)))
        meta = meta_of(pid)
        for t in meta["tests"]:
            t.pop("sample", None)
        (root / pid / "meta.json").write_text(json.dumps(meta), encoding="utf-8")
        self.assertEqual(1, len(nothing(validate.validate(root / pid, False))))


class RunApiTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.srv = RunningServer()
        cls.c = cls.srv.client
        cls.addClassCleanup(cls.srv.close)

    def test_the_three_exercises_announce_that_they_can_run(self):
        for pid in LAB:
            with self.subTest(pid):
                st, p = self.c.get(f"/api/problems/{pid}")
                self.assertEqual(200, st)
                self.assertTrue(p["can_run"])
                self.assertNotIn("io", p)                                      # not typed inputs: the samples

    def test_a_run_of_files_executes_only_the_samples_and_counts_for_nothing(self):
        pid = "ms-002-circuit-breaker"
        files = json.dumps({"CircuitBreaker.java": "class CircuitBreaker { }"})
        before = (self.c.get("/api/progress")[1], self.c.get(f"/api/problems/{pid}/submissions")[1]["total"])
        st, r = self.c.post("/api/run", {"problem": pid, "code": files, "lang": "en"})
        self.assertEqual(200, st, r)
        self.assertTrue(r["run"])
        self.assertEqual(sorted(LAB[pid]), sorted(t["id"] for t in r["results"]))              # (the fake grader answers from a set: the order is the real one's, tested below)
        self.assertEqual(set(LAB[pid]), self.srv.grader.last_only)             # what the grader was asked to run: the samples, with the program's own output
        self.assertTrue(self.srv.grader.last_capture)
        self.assertEqual(files, self.srv.grader.calls[-1][1])                  # the files travel as the JSON the Submit sends
        self.assertEqual(before, (self.c.get("/api/progress")[1], self.c.get(f"/api/problems/{pid}/submissions")[1]["total"]))    # nothing recorded

    def test_every_exercise_of_the_lab_can_be_run_through_the_api(self):
        for pid in LAB:
            with self.subTest(pid):
                st, r = self.c.post("/api/run", {"problem": pid, "code": "{}", "lang": "en"})
                self.assertEqual(200, st, r)
                self.assertEqual(sorted(LAB[pid]), sorted(t["id"] for t in r["results"]))


@unittest.skipUnless(shutil.which("javac") and shutil.which("java"), "no JDK")
class RealRunTest(unittest.TestCase):
    """The real grader on the real files: what the Run button shows a person who has not written anything yet, and who has finished."""

    @classmethod
    def setUpClass(cls):
        cls.home = Path(tempfile.mkdtemp(prefix="ilab-run-lab-"))
        cls.grader = JavaCodeGrader(ROOT, cls.home)
        cls.addClassCleanup(shutil.rmtree, cls.home, True)

    def run_files(self, pid, files):
        f = self.home / "run.json"
        f.write_text(json.dumps(files), encoding="utf-8")
        return self.grader.grade(pid, f, "en", only=set(g.sample_test_ids(meta_of(pid))), capture=True)

    def test_the_samples_pass_on_the_reference_and_only_they_run(self):
        for pid, expected in LAB.items():
            with self.subTest(pid):
                ref = {f.name: f.read_text(encoding="utf-8") for f in (ROOT / "problems" / pid / "reference").glob("*.java")}
                r = self.run_files(pid, ref)
                self.assertTrue(r["compile"]["ok"], r["compile"]["message"])
                self.assertEqual(expected, [t["id"] for t in r["tests"]])
                self.assertEqual([True] * len(expected), [t["passed"] for t in r["tests"]], [(t["id"], t["detail"]) for t in r["tests"]])

    def test_a_run_of_the_starter_says_what_is_still_missing(self):
        starter = {"CircuitBreaker.java": (ROOT / "problems" / "ms-002-circuit-breaker" / "files" / "CircuitBreaker.java").read_text(encoding="utf-8")}
        r = self.run_files("ms-002-circuit-breaker", starter)
        self.assertEqual({"closed": True, "opens": False, "halfopen_success": False}, {t["id"]: t["passed"] for t in r["tests"]})
        self.assertTrue(all("stdout" in t for t in r["tests"]))                  # the same shape as every Run


if __name__ == "__main__":
    unittest.main()
