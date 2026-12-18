"""Spec 0021: the exercise *Raffle Ticket Rules* (write lambdas and return them from methods), written for this app from a challenge the owner met on a
coding-practice platform. The facts and files of the exercise, the label, its place on the path, and (with a JDK) the hidden tests against the reference, the
template, a few wrong solutions and a few different correct ones."""
import importlib.util
import json
import re
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

from tests.helpers import ROOT, RunningServer

sys.path.insert(0, str(ROOT / "grader"))
import grade as G  # noqa: E402

PID = "029-raffle-ticket-rules"
FOLDER = ROOT / "problems" / PID
PATH_FILE = ROOT / "bank" / "paths" / "streams-and-lambdas.json"
TEXTS = ("problem.md", "problem.es.md", "guide.json", "starter.java", "Harness.java", "reference/Solution.java")
HAS_JDK = bool(shutil.which("javac") and shutil.which("java"))
TESTS = {"small": "Problem solving", "odd_edges": "Reliability", "prime_edges": "Reliability", "palindrome_edges": "Reliability",
         "bulk": "Problem solving", "large": "Problem solving", "lambda": "Language knowledge"}


def meta():
    return json.loads((FOLDER / "meta.json").read_text(encoding="utf-8"))


class FactsAndFilesTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.srv = RunningServer()
        cls.addClassCleanup(cls.srv.close)

    def test_the_list_says_what_the_spec_says(self):
        p = {x["id"]: x for x in self.srv.client.get("/api/problems")[1]}[PID]
        self.assertEqual(("easy", 20, "coding", "java", "HackerRank"), (p["difficulty"], p["time_limit_min"], p["module"], p["language"], p["platform"]))
        self.assertTrue({"lambda", "functional-interface"} <= set(p["tags"]))
        self.assertTrue(p["has_es"])                                                                    # both languages

    def test_it_has_the_files_of_the_other_exercises_and_a_guide_in_both_languages(self):
        for name in TEXTS + ("meta.json",):
            self.assertTrue((FOLDER / name).is_file(), name)
        guide = json.loads((FOLDER / "guide.json").read_text(encoding="utf-8"))
        self.assertEqual(3, len(guide["hints"]))                                                        # three graded hints
        for hint in guide["hints"]:
            self.assertTrue(hint["es"].strip() and hint["en"].strip())
        for key in ("approach", "complexity"):
            self.assertTrue(guide[key]["es"].strip() and guide[key]["en"].strip(), key)
        self.assertEqual("draft", guide["review"]["status"])                                           # a person reviews it before it is anything else

    def test_the_hidden_tests_are_the_seven_of_the_spec_in_their_categories(self):
        tests = meta()["tests"]
        self.assertEqual(TESTS, {t["id"]: t["category"] for t in tests})
        self.assertEqual(len(tests), len({t["id"] for t in tests}))
        for t in tests:
            self.assertTrue(t["points"] > 0 and all(t[k].strip() for k in ("title", "fail_why", "fail_how", "fail_why_en", "fail_how_en")), t["id"])

    def test_run_executes_the_statements_examples_and_nothing_hidden(self):
        sample = [t["id"] for t in meta()["tests"] if t.get("sample")]
        self.assertEqual(["small"], sample)                                                             # the basic scenario, never an edge case
        self.assertNotIn("io", meta())                                                                  # three methods and a type of its own: no typed inputs

    def test_the_lambda_check_accepts_a_lambda_or_a_method_reference_and_not_an_anonymous_class(self):
        rule = meta()["static_checks"]["lambda"]
        self.assertEqual({"lambda"}, set(meta()["static_checks"]))
        self.assertTrue(re.search(rule, "return n -> n % 2 != 0;"))
        self.assertTrue(re.search(rule, "return Solution::isPrime;"))
        self.assertFalse(re.search(rule, "return new TicketRule() { public boolean accepts(int n) { return n % 2 != 0; } };"))

    def test_the_statement_the_signature_and_the_files_use_the_same_names_in_both_languages(self):
        names = ("oddRule", "primeRule", "palindromeRule", "TicketRule")
        for name in ("problem.md", "problem.es.md"):
            text = (FOLDER / name).read_text(encoding="utf-8")
            for word in names:
                self.assertIn(word, text, f"{name}: {word}")
            for word in names[:3]:
                self.assertIn(f"`{word}()`", text, f"{name}: the specification that says what {word}() accepts")      # not only somewhere in the text
            self.assertIn("interface TicketRule {", text, name)                                                         # the interface that the template gives is shown
            self.assertIn("boolean accepts(int number);", text, name)
        for word in names[:3]:
            self.assertIn(word, meta()["signature"])
            self.assertIn(f"static TicketRule {word}()", (FOLDER / "starter.java").read_text(encoding="utf-8"))
            self.assertIn(f"static TicketRule {word}()", (FOLDER / "reference" / "Solution.java").read_text(encoding="utf-8"))
            self.assertIn(f"Solution.{word}()", (FOLDER / "Harness.java").read_text(encoding="utf-8"))
        for name in ("starter.java", "reference/Solution.java"):                                         # the interface is given: the student writes lambdas, not the type
            self.assertIn("interface TicketRule", (FOLDER / name).read_text(encoding="utf-8"), name)


class OwnWordingTest(unittest.TestCase):
    """The content guidelines: the idea may come from anywhere, the wording, the names and the numbers must be ours, and a platform is only a label."""

    def test_the_name_of_the_platform_is_only_a_label_never_in_the_texts(self):
        for name in TEXTS:
            self.assertNotRegex((FOLDER / name).read_text(encoding="utf-8").lower(), r"codesignal|leetcode|hackerrank", name)
        texts = json.dumps({k: v for k, v in meta().items() if k != "platform"}, ensure_ascii=False).lower()
        self.assertNotRegex(texts, r"codesignal|leetcode|hackerrank")
        self.assertEqual("HackerRank", meta()["platform"])

    def test_it_does_not_reuse_the_identifiers_or_the_numbers_of_the_original(self):
        for name in TEXTS:
            text = (FOLDER / name).read_text(encoding="utf-8")
            self.assertNotIn("PerformOperation", text, name)                                           # its interface
            self.assertNotRegex(text, r"\b898\b", name)                                                # the number of its sample
        for name in ("problem.md", "problem.es.md"):
            self.assertNotRegex((FOLDER / name).read_text(encoding="utf-8"), r"STDIN|STDOUT|stub", name)  # its locked program is not part of this exercise

    def test_it_says_who_wrote_it_and_under_which_licence_like_the_others(self):
        m = meta()
        self.assertEqual(("CC-BY-4.0", "original"), (m["license"], m["origin"]))
        self.assertIn("Claude (Anthropic)", m["author"])


class PathTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        spec = importlib.util.spec_from_file_location("ilab_validate_21", ROOT / "tools" / "validate.py")
        cls.validate = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls.validate)

    def test_it_is_the_first_exercise_of_streams_and_lambdas_and_the_rest_keep_their_order(self):
        path = json.loads(PATH_FILE.read_text(encoding="utf-8"))
        older = ["015-leading-digit-filter", "016-even-readings-filter", "013-longest-string-first", "018-revenue-by-region", "019-top-words", "101-predice-la-salida"]
        self.assertEqual(PID, path["exercises"][0])
        self.assertEqual(older, [e for e in path["exercises"] if e in older])                           # the older ones keep their order (the ten of spec 0022 go in between)
        for lang in ("es", "en"):
            self.assertRegex(path["summary"][lang], r"lambda", lang)                                    # the summary says what the first step is

    def test_the_server_serves_it_first(self):
        srv = RunningServer()
        self.addCleanup(srv.close)
        status, body = srv.client.get("/api/paths")
        self.assertEqual(200, status)
        served = next(p for p in body["paths"] if p["id"] == "streams-and-lambdas")
        self.assertEqual(PID, served["exercises"][0])

    def test_the_validator_finds_no_error_in_the_paths_and_no_error_or_warning_in_the_exercise(self):
        for name, issues in self.validate.validate_paths(home=Path(tempfile.mkdtemp(prefix="ilab-paths-"))):          # not the real workspace
            self.assertEqual([], issues, name)                                                          # a path is a ramp, and every built-in exercise is on one
        self.assertEqual([], self.validate.validate(FOLDER, False))                                     # (without the JVM; with it, tools/validate.py in CI runs the reference)


def solution(*, odd="return n -> n % 2 != 0;", prime=None, palindrome=None, extra=""):
    """A whole submission: the interface of the template and the three methods (the reference's, unless a mistake is given)."""
    reference = (FOLDER / "reference" / "Solution.java").read_text(encoding="utf-8")
    interface = reference[:reference.index("class Solution")]
    prime = prime or """return n -> {
            if (n < 2) return false;
            for (long d = 2; d * d <= n; d++) {
                if (n % d == 0) return false;
            }
            return true;
        };"""
    palindrome = palindrome or """return n -> {
            if (n < 0) return false;
            String s = Integer.toString(n);
            return new StringBuilder(s).reverse().toString().equals(s);
        };"""
    return (f"{interface}class Solution {{\n{extra}\n    static TicketRule oddRule() {{\n        {odd}\n    }}\n\n    static TicketRule primeRule() {{\n        {prime}\n    }}\n\n"
            f"    static TicketRule palindromeRule() {{\n        {palindrome}\n    }}\n}}\n")


def grade(source):
    path = Path(tempfile.mkdtemp(prefix="ilab-raffle-")) / "Solution.java"
    path.write_text(source, encoding="utf-8")
    return G.grade(PID, path, lang="en")


def failed(report):
    return {t["id"] for t in report["tests"] if not t["passed"]}


@unittest.skipUnless(HAS_JDK, "JDK 21 not installed")
class HiddenTestsTest(unittest.TestCase):
    """The hidden tests, against what a student may write. The wider list (22 wrong solutions, 5 correct ones) was run for the spec; these are one per test."""

    def test_the_reference_scores_everything_and_the_template_nothing(self):
        report = grade((FOLDER / "reference" / "Solution.java").read_text(encoding="utf-8"))
        self.assertTrue(report["compile"]["ok"], report["compile"])
        self.assertEqual((200, 200), (report["score"], report["max"]), failed(report))
        starter = grade((FOLDER / "starter.java").read_text(encoding="utf-8"))
        self.assertEqual(0, starter["score"])
        for t in starter["tests"]:
            if t["id"] != "lambda":
                self.assertIn("returned null", t["detail"], t["id"])                                    # it says what is missing, not a stack trace

    def test_a_remainder_compared_with_one_misses_the_negative_odd_numbers(self):
        self.assertIn("odd_edges", failed(grade(solution(odd="return n -> n % 2 == 1;"))))

    def test_a_bound_that_stops_one_step_early_accepts_the_squares_of_primes(self):
        self.assertIn("prime_edges", failed(grade(solution(prime="""return n -> {
            if (n < 2) return false;
            for (long d = 2; d * d < n; d++) {
                if (n % d == 0) return false;
            }
            return true;
        };"""))))

    def test_a_product_in_int_overflows_near_the_limit_and_does_not_end_in_time(self):
        self.assertIn("large", failed(grade(solution(prime="""return n -> {
            if (n < 2) return false;
            for (int d = 2; d * d <= n; d++) {
                if (n % d == 0) return false;
            }
            return true;
        };"""))))

    def test_the_sign_ignored_makes_the_negative_numbers_palindromes(self):
        self.assertIn("palindrome_edges", failed(grade(solution(palindrome="""return n -> {
            String s = Integer.toString(Math.abs(n));
            return new StringBuilder(s).reverse().toString().equals(s);
        };"""))))

    def test_anonymous_classes_are_right_but_are_not_lambdas(self):
        report = grade(solution(
            odd="return new TicketRule() { public boolean accepts(int n) { return n % 2 != 0; } };",
            prime="""return new TicketRule() {
            public boolean accepts(int n) {
                if (n < 2) return false;
                for (long d = 2; d * d <= n; d++) if (n % d == 0) return false;
                return true;
            }
        };""",
            palindrome="""return new TicketRule() {
            public boolean accepts(int n) {
                if (n < 0) return false;
                String s = Integer.toString(n);
                return new StringBuilder(s).reverse().toString().equals(s);
            }
        };"""))
        self.assertEqual({"lambda"}, failed(report))                                                    # only the language test notices: the logic is right

    def test_other_correct_ways_of_writing_the_rules_score_everything(self):
        owner_style = solution(
            prime="""return n -> {
            if (n < 2) return false;
            for (int i = 2; (long) i * i <= n; i++) {
                if (n % i == 0) return false;
            }
            return true;
        };""",
            palindrome="""return n -> {
            String s = String.valueOf(n);
            return s.equals(new StringBuilder(s).reverse().toString());
        };""")
        references = solution(
            odd="return n -> (n & 1) != 0;", prime="return Solution::isPrime;",
            palindrome="""return n -> {
            if (n < 0) return false;
            long reversed = 0;
            for (long rest = n; rest > 0; rest /= 10) reversed = reversed * 10 + rest % 10;
            return reversed == n;
        };""",
            extra="""
    static boolean isPrime(int n) {
        if (n < 2) return false;
        if (n < 4) return true;
        if (n % 2 == 0 || n % 3 == 0) return false;
        for (long i = 5; i * i <= n; i += 6) {
            if (n % i == 0 || n % (i + 2) == 0) return false;
        }
        return true;
    }
""")
        for name, source in (("the owner's own style", owner_style), ("a bit trick, a method reference, an arithmetic palindrome", references)):
            report = grade(source)
            self.assertEqual((200, 200), (report["score"], report["max"]), f"{name}: {failed(report)}")


if __name__ == "__main__":
    unittest.main()
