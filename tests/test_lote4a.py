"""Spec 0004, part 1: multi-file Java exercises and the mutation-graded 'write the tests' exercise."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

from tests.helpers import ROOT, RunningServer

sys.path.insert(0, str(ROOT / "grader"))
import grade as G  # noqa: E402

PROB = ROOT / "problems"


def submit(pid, files: dict):
    f = Path(tempfile.mkdtemp()) / "sub.json"
    f.write_text(json.dumps(files) if isinstance(files, dict) else files)
    return G.grade(pid, f, lang="en")


def reference(pid):
    meta = json.loads((PROB / pid / "meta.json").read_text())
    return {f["name"]: (PROB / pid / "reference" / f["name"]).read_text() for f in meta["files"] if f.get("editable")}


class MultiFileGradingTest(unittest.TestCase):
    def test_the_reference_scores_everything(self):
        for pid in ("ms-001-orders-service", "ms-002-circuit-breaker", "ms-003-write-the-tests"):
            with self.subTest(pid):
                rep = submit(pid, reference(pid))
                self.assertTrue(rep["compile"]["ok"], rep["compile"])
                self.assertEqual(rep["max"], rep["score"], [t["id"] + ": " + t["detail"] for t in rep["tests"] if not t["passed"]])

    def test_the_given_files_cannot_be_replaced_and_unknown_names_are_ignored(self):
        files = reference("ms-001-orders-service")
        files["InMemoryOrderRepository.java"] = "class InMemoryOrderRepository { this does not compile"      # a given, read-only file
        files["../../evil.java"] = "class Evil { }"                                                        # not a name of the exercise
        files["Harness.java"] = "public class Harness { public static void main(String[] a) { System.out.println(\"RESULT x 0 PASS\"); } }"
        rep = submit("ms-001-orders-service", files)
        self.assertEqual(rep["max"], rep["score"], rep["compile"])               # the given files won: the reference still passes

    def test_a_broken_or_empty_submission_is_the_starter_not_a_crash(self):
        for raw in ("not json at all", "[1, 2]", "{}", '{"OrderService.java": 7}'):
            rep = submit("ms-001-orders-service", raw)
            self.assertLess(rep["score"], rep["max"], raw)
            self.assertTrue(rep["tests"], raw)

    def test_the_student_code_of_one_file_can_fail_to_compile(self):
        rep = submit("ms-002-circuit-breaker", {"CircuitBreaker.java": "class CircuitBreaker { oops"})
        self.assertFalse(rep["compile"]["ok"])
        self.assertEqual(0, rep["score"])

    def test_a_racy_look_up_then_store_is_caught_by_the_concurrent_test(self):
        racy = reference("ms-001-orders-service")["OrderService.java"].replace("return repository.saveIfAbsent(idempotencyKey, created);", "repository.save(idempotencyKey, created);\n        return created;")
        rep = submit("ms-001-orders-service", {"OrderService.java": racy})
        verdict = {t["id"]: t["passed"] for t in rep["tests"]}
        self.assertTrue(verdict["total"] and verdict["idempotent"])
        self.assertFalse(verdict["concurrent"])


class MutationGradingTest(unittest.TestCase):
    PID = "ms-003-write-the-tests"

    def run_tests(self, body: str):
        return submit(self.PID, {"PricingServiceTest.java": "class PricingServiceTest { static void run() { PricingService s = new PricingService();\n" + body + "\n} }"})

    def verdict(self, rep):
        return {t["id"]: t["passed"] for t in rep["tests"]}

    def test_tests_that_check_nothing_pass_the_correct_code_and_catch_no_mutant(self):
        v = self.verdict(self.run_tests(""))
        self.assertTrue(v["correct"])
        self.assertFalse(any(v[m] for m in v if m.startswith("m")))

    def test_tests_that_expect_a_wrong_value_fail_the_correct_code(self):
        rep = self.run_tests('Check.eq(100L, s.total(100, 1, null), "wrong on purpose");')
        self.assertFalse(self.verdict(rep)["correct"])
        self.assertEqual(0, rep["score"])        # a suite that always fails would "kill" every mutant: mutants count only when the correct code passes
        self.assertIn("Not counted", next(t for t in rep["tests"] if t["id"] == "m1")["detail"])

    def test_each_targeted_check_kills_its_own_mutant(self):
        cases = {"m1": 'Check.eq(1102L, s.total(100, 10, null), "10 units");', "m3": 'Check.eq(104L, s.total(100, 1, "save10"), "coupon");',
                 "m5": 'Check.eq(57L, s.total(49, 1, null), "rounding");', "m6": 'Check.raises(IllegalArgumentException.class, () -> s.total(100, 0, null), "zero");'}
        for mutant, body in cases.items():
            with self.subTest(mutant):
                v = self.verdict(self.run_tests(body))
                self.assertTrue(v["correct"] and v[mutant], v)
                self.assertFalse(all(v[m] for m in v if m.startswith("m")))          # one check does not kill everything

    def test_the_mutants_differ_from_the_correct_code_by_one_line_each(self):
        base = (PROB / self.PID / "files" / "PricingService.java").read_text().splitlines()
        for m in range(1, 8):
            mutated = (PROB / self.PID / "mutants" / f"m{m}" / "PricingService.java").read_text().splitlines()
            self.assertEqual(len(base), len(mutated))
            self.assertEqual(1, sum(1 for a, b in zip(base, mutated) if a != b), f"m{m}")


class ApiTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.srv = RunningServer()
        cls.c = cls.srv.client

    @classmethod
    def tearDownClass(cls):
        cls.srv.close()

    def test_a_multi_file_exercise_lists_its_files_with_the_editable_flag(self):
        st, p = self.c.get("/api/problems/ms-003-write-the-tests?lang=en")
        self.assertEqual(200, st)
        by = {f["name"]: f for f in p["files"]}
        self.assertEqual({"PricingService.java": False, "PricingServiceTest.java": True}, {n: f["editable"] for n, f in by.items()})
        self.assertIn("class PricingService", by["PricingService.java"]["content"])
        self.assertEqual("", p["starter"])
        self.assertNotIn("mutants", json.dumps(p))                                              # the broken variants never leave the server

    def test_the_module_is_listed_and_builds_a_section(self):
        _, mods = self.c.get("/api/modules")
        self.assertEqual(3, next(m["count"] for m in mods["modules"] if m["id"] == "microservices-lab"))
        st, e = self.c.post("/api/exams", {"seniority": "mid", "language": "java", "version": 21, "modules": ["microservices-lab"], "counts": {"microservices-lab": 3}, "banks": [], "lang": "en"})
        self.assertEqual(200, st, e)
        self.assertEqual(3, len(e["sections"][0]["items"]))
        self.assertTrue(all(i["type"] == "code" for i in e["sections"][0]["items"]))

    def test_the_module_is_java_only(self):
        st, e = self.c.post("/api/exams", {"seniority": "mid", "language": "python", "modules": ["microservices-lab"], "banks": [], "lang": "en"})
        self.assertEqual(422, st)


if __name__ == "__main__":
    unittest.main()
