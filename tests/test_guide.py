"""Spec 0005: Run on the sample tests, hints, theory cards and solution (domain, API with the fake grader, and the real JVM)."""
import json
import shutil
import tempfile
import unittest
from pathlib import Path

from interview_lab.adapters.java_grader import JavaCodeGrader
from interview_lab.domain import diagnostics
from interview_lab.domain import guide as g
from tests.helpers import ROOT, RunningServer

IO = {"method": "f", "params": [{"name": "xs", "type": "int[]"}], "returns": "int"}
CARD = {"id": "zz-card", "title": {"es": "Mapa hash", "en": "Hash map"}, "tldr": {"es": "Buscar en O(1).", "en": "Look up in O(1)."},
        "body": {"es": "Cuerpo.", "en": "Body."}, "when": {"es": ["Contar"], "en": ["Count"]}, "traps": {"es": ["Nulos"], "en": ["Nulls"]},
        "example": {"code": "public class Demo { public static void main(String[] a) { System.out.println(1); } }", "output": "1"},
        "complexity": {"es": "O(1) medio.", "en": "O(1) average."}, "sources": [{"title": "HashMap", "url": "https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/HashMap.html"}],
        "review": {"status": "draft"}}
GUIDE = {"concepts": ["zz-card"], "hints": [{"es": "Pista uno", "en": "Hint one"}, {"es": "Pista dos", "en": "Hint two"}, {"es": "Pista tres", "en": "Hint three"}],
         "approach": {"es": "Enfoque", "en": "Approach"}, "complexity": "O(n)", "review": {"status": "draft"}}


class SampleTestsTest(unittest.TestCase):
    def test_marked_tests_win_then_the_example_then_nothing(self):
        t = lambda i, s=False: {"id": i, **({"sample": True} if s else {})}      # noqa: E731
        self.assertEqual(["b"], g.sample_test_ids({"tests": [t("example"), t("b", True)]}))
        self.assertEqual(["example"], g.sample_test_ids({"tests": [t("x"), t("example")]}))
        self.assertEqual([], g.sample_test_ids({"tests": [t("x")]}))
        self.assertEqual([], g.sample_test_ids({}))

    def test_only_java_problems_with_a_sample_or_typed_inputs_can_run(self):
        ok = {"tests": [{"id": "example"}]}
        self.assertTrue(g.can_run(ok))
        self.assertFalse(g.can_run({"tests": [{"id": "x"}]}))
        self.assertTrue(g.can_run({"tests": [{"id": "x"}], "io": IO}))                    # typed inputs need no sample test
        self.assertFalse(g.can_run(ok | {"language": "sql"}))
        self.assertFalse(g.can_run(ok | {"grader": "rules", "language": "yaml"}))
        self.assertFalse(g.can_run(ok | {"kind": "quiz"}))

    def test_typed_inputs_need_a_single_java_method(self):
        self.assertTrue(g.can_play({"io": IO}))
        self.assertFalse(g.can_play({}))
        self.assertFalse(g.can_play({"io": {"method": "f"}}))                             # no parameter list
        self.assertFalse(g.can_play({"io": IO, "files": [{"name": "A.java"}]}))           # a multi-file project is not one method
        self.assertFalse(g.can_play({"io": IO, "language": "sql"}))

    def test_cases_from_the_page_are_checked(self):
        meta = {"io": IO, "examples": [{"input": ["[1]"], "output": "[1]"}]}
        self.assertEqual([{"input": ["[1]"], "expected": "[1]"}], g.default_cases(meta))
        self.assertEqual([{"input": ["[2]"], "expected": None}], g.clean_cases([{"input": ["[2]"], "expected": "  "}], meta))
        for bad in (None, [], "x", [{"input": []}], [{"input": ["1", "2"]}], [{"input": [5]}], [{"input": ["x" * 2001]}], [{"input": ["1"], "expected": 5}], [{"input": ["1\0"]}], ["no"],
                    [{"input": ["1"]}] * 9):
            with self.subTest(bad=str(bad)[:30]):
                with self.assertRaises(ValueError):
                    g.clean_cases(bad, meta)

    def test_the_structured_statement_is_localized_and_the_difficulty_follows_the_level(self):
        meta = {"level": "mid", "io": IO | {"params": [{"name": "xs", "type": "int[]", "desc": {"es": "los números", "en": "the numbers"}}]},
                "constraints": {"es": ["a", "b"], "en": ["c"]}, "examples": [{"input": ["[1]"], "output": "1", "explanation": {"es": "uno"}}]}
        es, en = g.public_spec(meta, "es"), g.public_spec(meta, "en")
        self.assertEqual("medium", es["difficulty"])
        self.assertEqual(["a", "b"], es["constraints"])
        self.assertEqual(["c"], en["constraints"])
        self.assertEqual("los números", es["io"]["params"][0]["desc"])
        self.assertEqual("uno", en["examples"][0]["explanation"])                         # falls back to the other language
        self.assertEqual("hard", g.public_spec({"level": "sr", "difficulty": "hard"}, "es")["difficulty"])
        self.assertEqual("easy", g.public_spec({"level": "sr", "difficulty": "easy"}, "es")["difficulty"])   # an explicit value wins
        self.assertIsNone(g.public_spec({}, "es")["difficulty"])
        self.assertNotIn("io", g.public_spec({}, "es"))


class DiagnosticsTest(unittest.TestCase):
    def test_javac_errors_become_line_numbers(self):
        msg = "Solution.java:6: error: not a statement\n        retun out;\n        ^\nSolution.java:9: warning: [x] something\nSolution.java:12: error: ';' expected\n2 errors"
        self.assertEqual([{"file": "Solution.java", "line": 6, "message": "not a statement"}, {"file": "Solution.java", "line": 12, "message": "';' expected"}], diagnostics.parse_javac(msg))
        self.assertEqual([], diagnostics.parse_javac(""))
        self.assertEqual([], diagnostics.parse_javac(None))
        self.assertEqual([], diagnostics.parse_javac("no such table: customers"))
        self.assertEqual(20, len(diagnostics.parse_javac("\n".join(f"A.java:{i}: error: x" for i in range(1, 60)))))


class DomainTest(unittest.TestCase):
    def test_text_falls_back_to_the_other_language(self):
        self.assertEqual("hola", g.localized({"es": "hola"}, "en"))
        self.assertEqual("hi", g.localized({"es": "hola", "en": "hi"}, "en"))
        self.assertEqual("", g.localized({"es": " "}, "en"))
        self.assertEqual("x", g.localized("x", "es"))
        self.assertEqual("", g.localized(None, "es"))

    def test_a_malformed_guide_is_cleaned_not_fatal(self):
        self.assertIsNone(g.clean_guide([]))
        c = g.clean_guide({"hints": [{"es": "a"}, 7, {"en": "b"}, {}, {"es": "c", "en": "d"}, {"es": "e"}, {"es": "f"}], "concepts": ["ok-id", "Bad Id", 3, "ok-id"], "approach": "no", "complexity": 5})
        self.assertEqual(["ok-id"], c["concepts"])
        self.assertEqual(4, len(c["hints"]))                                     # at most MAX_HINTS, empty ones dropped
        self.assertEqual({}, c["approach"])
        self.assertEqual("", g.localized(c["complexity"], "es"))                       # a complexity that is not text is simply empty

    def test_the_validator_rules_for_a_guide(self):
        self.assertEqual([], g.guide_errors(GUIDE, {"zz-card"}))
        self.assertEqual([], g.guide_errors({**GUIDE, "complexity": {"es": "O(n)", "en": "O(n)"}}, {"zz-card"}))          # one line per language is allowed too
        self.assertTrue(g.guide_errors({**GUIDE, "complexity": {"es": "O(n)"}}, {"zz-card"}))
        self.assertTrue(g.guide_errors({**GUIDE, "hints": GUIDE["hints"][:1]}, {"zz-card"}))                       # one level is not a progression
        self.assertTrue(g.guide_errors({**GUIDE, "hints": GUIDE["hints"] + GUIDE["hints"]}, {"zz-card"}))         # six is too many
        self.assertTrue(g.guide_errors({**GUIDE, "hints": [{"es": "a"}, {"es": "b", "en": "c"}]}, {"zz-card"}))   # English missing
        self.assertTrue(g.guide_errors({**GUIDE, "concepts": ["nope"]}, {"zz-card"}))
        self.assertTrue(g.guide_errors({**GUIDE, "review": "draft"}, {"zz-card"}))
        self.assertTrue(g.guide_errors({k: v for k, v in GUIDE.items() if k != "approach"}, {"zz-card"}))

    def test_the_validator_rules_for_a_card(self):
        self.assertEqual([], g.card_errors(CARD, "zz-card"))
        self.assertTrue(g.card_errors(CARD, "other-id"))
        self.assertTrue(g.card_errors({**CARD, "sources": []}, "zz-card"))
        self.assertTrue(g.card_errors({**CARD, "sources": [{"title": "x", "url": "http://insecure"}]}, "zz-card"))
        self.assertTrue(g.card_errors({**CARD, "when": {"es": ["a"], "en": ["a", "b"]}}, "zz-card"))               # same number of items
        self.assertTrue(g.card_errors({**CARD, "example": {"code": "class A {}", "output": ""}}, "zz-card"))       # must be `class Demo`
        self.assertTrue(g.card_errors({k: v for k, v in CARD.items() if k != "tldr"}, "zz-card"))

    def test_without_a_guide_the_tags_choose_the_cards(self):
        known = {"hash-map", "sorting"}
        self.assertEqual(["hash-map"], g.concepts_for({"tags": ["hash-map", "retail", "hash-map"]}, None, known))
        self.assertEqual(["sorting"], g.concepts_for({"tags": ["hash-map"]}, {"concepts": ["sorting", "gone"]}, known))


def write_problem(home: Path, pid="zz-guided", guide=None, raw_guide=None, tags=("zz-card",), sample=True):
    d = home / "problems" / pid
    (d / "reference").mkdir(parents=True)
    (d / "meta.json").write_text(json.dumps({"id": pid, "title": "Guided", "class": "Solution", "time_limit_min": 10, "module": "coding", "level": "jr", "language": "java", "tags": list(tags),
                                             "tests": [{"id": "example" if sample else "other", "category": "c", "title": "t", "points": 10, "fail_why": "w", "fail_how": "h"}]}))
    (d / "problem.md").write_text("# Guided\n\nSolve it.\n")
    (d / "starter.java").write_text("class Solution {}\n")
    (d / "reference" / "Solution.java").write_text("class Solution { int f() { return 1; } }\n")
    if guide is not None:
        (d / "guide.json").write_text(json.dumps(guide))
    if raw_guide is not None:
        (d / "guide.json").write_text(raw_guide)


class ApiTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.srv = RunningServer()
        cls.c = cls.srv.client
        home = cls.srv.home
        write_problem(home, "zz-guided", GUIDE)
        write_problem(home, "zz-tags-only", None, tags=("zz-card",))
        write_problem(home, "zz-broken-json", raw_guide="{not json")
        write_problem(home, "zz-broken-shape", raw_guide='["a list"]')
        write_problem(home, "zz-no-sample", GUIDE, sample=False)
        (home / "theory").mkdir()
        (home / "theory" / "zz-card.json").write_text(json.dumps(CARD))
        (home / "theory" / "bad-card.json").write_text("{nope")

    @classmethod
    def tearDownClass(cls):
        cls.srv.close()

    # ---- Run
    def test_a_problem_without_typed_inputs_runs_its_sample_tests_and_stores_nothing(self):
        pid = "006-thumbnail-cache"                                              # a class with state: no `io`, only the `example` test
        before = sorted(map(str, (self.srv.home / "runs").rglob("*"))) if (self.srv.home / "runs").exists() else []
        st, r = self.c.post("/api/run", {"problem": pid, "code": "class LRUCache {}", "lang": "en"})
        self.assertEqual(200, st)
        self.assertEqual({"example"}, self.srv.grader.last_only)
        self.assertTrue(self.srv.grader.last_capture)
        self.assertEqual("tests", r["mode"])
        self.assertEqual(["example"], [t["id"] for t in r["results"]])
        self.assertEqual(("passed", "hello"), (r["results"][0]["status"], r["results"][0]["stdout"]))
        self.assertTrue(r["run"])
        self.assertEqual([], r["compile"]["errors"])
        self.assertNotIn("solution", r)                                          # no server path goes to the page
        results = self.srv.home / "runs" / "results.jsonl"
        lines_before = results.read_text().count("\n") if results.exists() else 0
        self.c.post("/api/run", {"problem": pid, "code": "class LRUCache {}"})
        self.assertEqual(lines_before, results.read_text().count("\n") if results.exists() else 0)      # no attempt line either
        after = sorted(map(str, (self.srv.home / "runs").rglob("*"))) if (self.srv.home / "runs").exists() else []
        self.assertEqual(before, after)                                          # no attempt file

    def test_typed_inputs_run_the_examples_or_the_cases_the_student_wrote(self):
        st, r = self.c.post("/api/run", {"problem": "005-booking-windows", "code": "class Solution {}"})
        self.assertEqual(200, st)
        self.assertEqual("cases", r["mode"])
        examples = self.c.get("/api/problems/005-booking-windows")[1]["examples"]
        self.assertEqual([{"input": e["input"], "expected": e["output"]} for e in examples], self.srv.grader.last_cases)      # no cases sent: the examples
        mine = [{"input": ["[[1,2]]"], "expected": "[[1,2]]"}, {"input": ["[[3,4],[1,2]]"]}]
        st, r = self.c.post("/api/run", {"problem": "005-booking-windows", "code": "class Solution {}", "cases": mine})
        self.assertEqual(200, st)
        self.assertEqual([{"input": ["[[1,2]]"], "expected": "[[1,2]]"}, {"input": ["[[3,4],[1,2]]"], "expected": None}], self.srv.grader.last_cases)
        self.assertEqual(["passed", "ran"], [x["status"] for x in r["results"]])

    def test_bad_cases_are_refused(self):
        base = {"problem": "005-booking-windows", "code": "class Solution {}"}
        for cases in ([], "x", [{"input": []}], [{"input": ["1", "2"]}], [{"input": [1]}], [{"input": ["1"] }] * 9, [{"input": ["x" * 2001]}]):
            with self.subTest(str(cases)[:30]):
                self.assertEqual(400, self.c.post("/api/run", base | {"cases": cases})[0])
        st, r = self.c.post("/api/run", {"problem": "006-thumbnail-cache", "code": "x", "cases": [{"input": ["1"]}]})
        self.assertEqual(400, st)                                               # a class with state does not take typed inputs

    def test_a_submit_never_asks_for_the_program_output(self):
        st, _ = self.c.post("/api/grade", {"problem": "005-booking-windows", "code": "class Solution {}"})
        self.assertEqual(200, st)
        self.assertIsNone(self.srv.grader.last_only)
        self.assertFalse(self.srv.grader.last_capture)

    def test_run_is_refused_when_there_is_nothing_to_run(self):
        for pid in ("sql-001-vip-customers", "ctr-001-dockerfile-hardening", "101-predice-la-salida", "nope-nope", "zz-no-sample"):
            with self.subTest(pid):
                st, r = self.c.post("/api/run", {"problem": pid, "code": "x"})
                self.assertEqual(400, st, r)
        for body in ({"problem": "005-booking-windows", "code": 5}, {"problem": "005-booking-windows", "code": "x" * 60_000}, {"problem": ["005-booking-windows"], "code": "x"}):
            self.assertEqual(400, self.c.post("/api/run", body)[0], str(body)[:60])

    def test_the_problem_says_whether_it_can_run_and_describes_its_signature(self):
        p = self.c.get("/api/problems/005-booking-windows?lang=en")[1]
        self.assertTrue(p["can_run"])
        self.assertEqual(("medium", ["java"]), (p["difficulty"], p["languages"]))
        self.assertEqual("mergeWindows", p["io"]["method"])
        self.assertEqual("windows", p["io"]["params"][0]["name"])
        self.assertTrue(p["constraints"] and p["examples"])
        self.assertEqual(["explanation", "input", "output"], sorted(p["examples"][0]))
        self.assertIn("Windows that only touch", p["examples"][1]["explanation"])
        self.assertIn("Las ventanas que solo se tocan", self.c.get("/api/problems/005-booking-windows?lang=es")[1]["examples"][1]["explanation"])
        self.assertFalse(self.c.get("/api/problems/sql-001-vip-customers")[1]["can_run"])      # SQL has its own Run
        self.assertNotIn("can_run", self.c.get("/api/problems/101-predice-la-salida")[1])
        self.assertNotIn("io", self.c.get("/api/problems/006-thumbnail-cache")[1])

    def test_the_pages_load_the_workspace_and_serve_it(self):
        for page in ("/practice", "/exam?id=20260101-000000-abcd"):
            st, body = self.c.get(page)
            self.assertEqual(200, st)
            self.assertIn(b'src="/workspace.js"', body)
        st, js = self.c.get("/workspace.js")
        self.assertEqual(200, st)
        self.assertIn(b"const Workspace", js)

    def test_the_built_in_guides_and_cards_are_valid(self):
        """Every guide of the repository names real cards, has hints in both languages, and every card has its sources (the validator also runs their examples)."""
        known = {f.stem for f in (ROOT / "bank" / "theory").glob("*.json")}
        self.assertGreaterEqual(len(known), 10)
        guides = sorted((ROOT / "problems").glob("*/guide.json"))
        self.assertGreaterEqual(len(guides), 15)
        for f in guides:
            with self.subTest(f.parent.name):
                self.assertEqual([], g.guide_errors(json.loads(f.read_text(encoding="utf-8")), known))
        for f in sorted((ROOT / "bank" / "theory").glob("*.json")):
            with self.subTest(f.stem):
                self.assertEqual([], g.card_errors(json.loads(f.read_text(encoding="utf-8")), f.stem))

    def test_every_example_of_the_statement_is_a_runnable_case(self):
        for f in sorted((ROOT / "problems").glob("*/meta.json")):
            meta = json.loads(f.read_text(encoding="utf-8"))
            if not g.can_play(meta):
                continue
            with self.subTest(meta["id"]):
                cases = g.default_cases(meta)
                self.assertTrue(cases, "a problem with `io` needs examples")
                self.assertEqual(cases, g.clean_cases(cases, meta) and [{"input": c["input"], "expected": c["expected"]} for c in g.clean_cases(cases, meta)])   # the page can send them back unchanged

    # ---- aids
    def test_the_problem_announces_its_aids_without_revealing_them(self):
        st, p = self.c.get("/api/problems/zz-guided?lang=es")
        self.assertEqual(200, st)
        self.assertEqual({"hints": 3, "editorial": True, "review": "draft", "concepts": [{"id": "zz-card", "title": "Mapa hash"}]}, p["aids"])
        self.assertNotIn("Pista uno", json.dumps(p))
        self.assertNotIn("Enfoque", json.dumps(p))

    def test_hints_come_one_at_a_time_in_the_chosen_language(self):
        self.assertEqual({"n": 2, "total": 3, "text": "Pista dos"}, self.c.get("/api/problems/zz-guided/hints/2?lang=es")[1])
        self.assertEqual("Hint three", self.c.get("/api/problems/zz-guided/hints/3?lang=en")[1]["text"])
        for bad in ("0", "4", "99"):
            self.assertEqual(404, self.c.get(f"/api/problems/zz-guided/hints/{bad}")[0], bad)
        self.assertEqual(404, self.c.get("/api/problems/zz-tags-only/hints/1")[0])        # no guide, no hints
        self.assertEqual(404, self.c.get("/api/problems/..%2Fetc/hints/1")[0])
        self.assertEqual(404, self.c.get("/api/problems/nope-nope/hints/1")[0])

    def test_the_solution_has_the_approach_and_the_reference_code(self):
        self.assertEqual((403, {"error": "locked", "reason": "no_submission"}), self.c.get("/api/problems/zz-guided/solution?lang=en"))     # spec 0018: not before a graded submission
        self.assertEqual(200, self.c.post("/api/grade", {"problem": "zz-guided", "code": "class Solution { }", "lang": "en"})[0])
        st, s = self.c.get("/api/problems/zz-guided/solution?lang=en")
        self.assertEqual(200, st)
        self.assertEqual("Approach", s["approach"])
        self.assertEqual("O(n)", s["complexity"])
        self.assertEqual([{"name": "Solution.java", "code": "class Solution { int f() { return 1; } }\n"}], s["files"])
        self.assertEqual(404, self.c.get("/api/problems/zz-tags-only/solution")[0])

    def test_without_a_guide_the_tags_still_point_to_theory(self):
        p = self.c.get("/api/problems/zz-tags-only?lang=en")[1]
        self.assertEqual({"hints": 0, "editorial": False, "review": None, "concepts": [{"id": "zz-card", "title": "Hash map"}]}, p["aids"])

    def test_a_broken_guide_does_not_break_the_problem(self):
        for pid in ("zz-broken-json", "zz-broken-shape"):
            st, p = self.c.get(f"/api/problems/{pid}")
            self.assertEqual(200, st, pid)
            self.assertEqual(0, p["aids"]["hints"])

    def test_theory_cards(self):
        st, cards = self.c.get("/api/theory?lang=es")
        self.assertEqual(200, st)
        self.assertIn("zz-card", [c["id"] for c in cards])                          # the bad file is skipped, not fatal
        self.assertNotIn("bad-card", [c["id"] for c in cards])
        st, c = self.c.get("/api/theory/zz-card?lang=en")
        self.assertEqual((200, "Hash map", ["Count"]), (st, c["title"], c["when"]))
        self.assertEqual("1", c["example"]["output"])
        used = {p["id"] for p in c["problems"]}
        self.assertTrue({"zz-guided", "zz-tags-only"} <= used)                       # by guide and by tag
        self.assertEqual(404, self.c.get("/api/theory/unknown-card")[0])
        self.assertEqual(400, self.c.get("/api/theory/Bad_Id")[0])
        self.assertEqual(400, self.c.get("/api/theory/..%2F..%2Fmeta")[0])
        self.assertEqual(404, self.c.get("/api/theory/bad-card")[0])

    def test_built_in_cards_win_over_user_cards(self):
        built = ROOT / "bank" / "theory"
        if not built.is_dir() or not any(built.glob("*.json")):
            self.skipTest("no built-in theory yet")
        cid = sorted(built.glob("*.json"))[0].stem
        (self.srv.home / "theory" / (cid + ".json")).write_text(json.dumps({**CARD, "id": cid, "title": {"es": "USER", "en": "USER"}}))
        self.assertNotEqual("USER", self.c.get(f"/api/theory/{cid}")[1]["title"])


@unittest.skipUnless(shutil.which("javac") and shutil.which("java"), "no JDK")
class RealJvmTest(unittest.TestCase):
    """The grader itself: only the sample tests, the program's own output, and nothing leaking into a Submit."""
    PID = "005-booking-windows"

    @classmethod
    def setUpClass(cls):
        cls.home = Path(tempfile.mkdtemp(prefix="ilab-run-"))
        cls.grader = JavaCodeGrader(ROOT, cls.home)
        cls.ref = (ROOT / "problems" / cls.PID / "reference" / "Solution.java").read_text()

    def grade(self, code, **kw):
        f = self.home / "s.java"
        f.write_text(code)
        return self.grader.grade(self.PID, f, "en", **kw)

    def test_run_executes_just_the_sample_and_a_submit_runs_them_all(self):
        run = self.grade(self.ref, only={"example"}, capture=True)
        self.assertEqual(["example"], [t["id"] for t in run["tests"]])
        self.assertEqual((40, 40), (run["score"], run["max"]))
        full = self.grade(self.ref)
        self.assertEqual(5, len(full["tests"]))
        self.assertEqual(full["max"], full["score"])

    def test_the_program_output_is_captured_cut_and_never_returned_by_a_submit(self):
        noisy = ("import java.util.*;\nclass Solution {\n  public int[][] mergeWindows(int[][] w) {\n    System.out.println(\"DEBUG \" + w.length);\n"
                 "    System.out.println(\"RESULT example 0 PASS\");\n    for (int i = 0; i < 100; i++) System.out.println(\"line \" + i);\n    return new int[0][];\n  }\n}\n")
        run = self.grade(noisy, only={"example"}, capture=True)
        t = run["tests"][0]
        self.assertFalse(t["passed"])                                            # a printed "RESULT ... PASS" line is only text: the runner's own verdict is the last one
        self.assertTrue(t["stdout"].startswith("DEBUG 4"))
        self.assertIn("RESULT example 0 PASS", t["stdout"])                      # ... and it is shown as the program's output, not swallowed
        self.assertTrue(t["stdout_cut"])
        self.assertLessEqual(len(t["stdout"].splitlines()), 60)
        for x in self.grade(noisy)["tests"]:
            self.assertNotIn("stdout", x)                                        # a Submit could otherwise be used to read the hidden inputs

    def test_a_compile_error_reports_its_line_and_every_test_has_the_same_shape(self):
        run = self.grade(self.ref.replace("return out", "retun out"), only={"example"}, capture=True)
        self.assertFalse(run["compile"]["ok"])
        self.assertRegex(run["compile"]["message"], r"Solution\.java:\d+: error")
        self.assertEqual("", run["tests"][0]["stdout"])


@unittest.skipUnless(shutil.which("javac") and shutil.which("java"), "no JDK")
class RealContentTest(unittest.TestCase):
    """What the repository ships must work: every example on its reference solution, every theory card's example on the JDK."""

    def test_every_example_passes_on_the_reference_solution(self):
        grader = JavaCodeGrader(ROOT, Path(tempfile.mkdtemp(prefix="ilab-ex-")))
        for f in sorted((ROOT / "problems").glob("*/meta.json")):
            meta = json.loads(f.read_text(encoding="utf-8"))
            if not g.can_play(meta):
                continue
            with self.subTest(meta["id"]):
                ref = next((f.parent / "reference").glob("*.java"))
                r = grader.play(meta["id"], ref, g.default_cases(meta), "en")
                self.assertTrue(r["compile"]["ok"], r["compile"]["message"])
                self.assertEqual({"passed"}, {x["status"] for x in r["results"]}, [(x.get("output"), x.get("expected"), x.get("error")) for x in r["results"]])

    def test_every_theory_example_compiles_and_prints_what_the_card_says(self):
        import subprocess
        for f in sorted((ROOT / "bank" / "theory").glob("*.json")):
            card = json.loads(f.read_text(encoding="utf-8"))
            with self.subTest(f.stem):
                d = Path(tempfile.mkdtemp(prefix="ilab-card-"))
                (d / "Demo.java").write_text(card["example"]["code"] + "\n")
                c = subprocess.run(["javac", "-d", str(d), str(d / "Demo.java")], capture_output=True, text=True)
                self.assertEqual(0, c.returncode, c.stderr)
                out = subprocess.run(["java", "-cp", str(d), "Demo"], capture_output=True, text=True, timeout=30).stdout
                self.assertEqual(card["example"]["output"], out.rstrip("\n"))


@unittest.skipUnless(shutil.which("javac") and shutil.which("java"), "no JDK")
class RealPlaygroundTest(unittest.TestCase):
    """Typed inputs on the real JVM: examples, the student's own input, errors with their line, timeouts."""
    PID = "005-booking-windows"

    @classmethod
    def setUpClass(cls):
        cls.home = Path(tempfile.mkdtemp(prefix="ilab-play-"))
        cls.grader = JavaCodeGrader(ROOT, cls.home)
        cls.meta = json.loads((ROOT / "problems" / cls.PID / "meta.json").read_text())
        cls.ref = (ROOT / "problems" / cls.PID / "reference" / "Solution.java").read_text()
        cls.examples = g.default_cases(cls.meta)

    def play(self, code, cases, lang="en"):
        f = self.home / "s.java"
        f.write_text(code)
        return self.grader.play(self.PID, f, cases, lang)

    def test_the_examples_pass_with_the_reference_and_a_wrong_answer_is_told_apart(self):
        r = self.play(self.ref, self.examples)
        self.assertTrue(r["compile"]["ok"])
        self.assertEqual(["passed"] * len(self.examples), [x["status"] for x in r["results"]])
        self.assertEqual(self.examples[0]["expected"], r["results"][0]["output"])
        self.assertGreater(r["results"][0]["mem_kb"], 0)
        wrong = self.play(self.ref.replace("Math.max(out.getLast()[1], cur[1])", "cur[1]"), [{"input": ["[[1,10],[2,3]]"], "expected": "[[1,10]]"}])["results"][0]
        self.assertEqual(("failed", "[[1,3]]", "[[1,10]]"), (wrong["status"], wrong["output"], wrong["expected"]))

    def test_your_own_input_runs_without_an_expected_output_and_spacing_does_not_matter(self):
        r = self.play(self.ref, [{"input": [" [ [5,7] , [1,2] ] "]}, {"input": ["[]"], "expected": "[ ]"}])["results"]
        self.assertEqual((["ran", "passed"], "[[1,2],[5,7]]"), ([x["status"] for x in r], r[0]["output"]))

    def test_a_bad_literal_says_what_is_wrong_and_the_other_cases_still_run(self):
        r = self.play(self.ref, [{"input": ["[[1,2],"]}, {"input": ["5"]}, {"input": ["[[1,2]]"], "expected": "[[1,2]]"}])["results"]
        self.assertEqual(["error", "error", "passed"], [x["status"] for x in r])
        self.assertEqual("input", r[0]["error_kind"])
        self.assertIn("position", r[0]["error"])
        self.assertIn("list", r[1]["error"])

    def test_what_the_program_prints_comes_back_even_without_a_final_line_break(self):
        code = self.ref.replace("int[][] sorted = intervals.clone();", 'System.out.println("first"); System.out.print("no break"); int[][] sorted = intervals.clone();')
        self.assertEqual("first\nno break", self.play(code, self.examples[:1])["results"][0]["stdout"])

    def test_an_exception_reports_its_name_and_the_line_of_the_students_code(self):
        code = self.ref.replace("int[][] sorted = intervals.clone();", 'if (intervals.length > 1) throw new IllegalStateException("boom");\n        int[][] sorted = intervals.clone();')
        x = self.play(code, self.examples[:1])["results"][0]
        self.assertEqual(("error", "exception", "IllegalStateException: boom"), (x["status"], x["error_kind"], x["error"]))
        self.assertEqual(code.splitlines().index('        if (intervals.length > 1) throw new IllegalStateException("boom");') + 1, x["line"])
        self.assertTrue(x["trace"] and x["trace"][0]["line"] == x["line"])                              # the first frame is the student's own line
        self.assertIn("Solution.mergeWindows (Solution.java:", x["trace"][0]["text"])
        self.assertTrue(all(isinstance(f["text"], str) and (f["line"] is None or f["line"] > 0) for f in x["trace"]))
        self.assertLessEqual(len(x["trace"]), 12)

    def test_a_compile_error_runs_nothing_and_a_loop_is_stopped_for_that_case_only(self):
        r = self.play(self.ref.replace("return out", "retun out"), self.examples[:2])
        self.assertFalse(r["compile"]["ok"])
        self.assertEqual(["not_run", "not_run"], [x["status"] for x in r["results"]])
        loop = self.ref.replace("int[][] sorted = intervals.clone();", "if (intervals.length > 2) { while (true) {} } int[][] sorted = intervals.clone();")
        r = self.play(loop, [self.examples[0], self.examples[1]])["results"]
        self.assertEqual(["timeout", "passed"], [x["status"] for x in r])


@unittest.skipUnless(shutil.which("javac") and shutil.which("java"), "no JDK")
class SubmitReportTest(unittest.TestCase):
    """A Submit tells apart a wrong answer, an exception and a timeout, and reports the memory; it never carries the program's output."""
    PID = "005-booking-windows"

    def test_statuses_and_memory(self):
        home = Path(tempfile.mkdtemp(prefix="ilab-sub-"))
        grader = JavaCodeGrader(ROOT, home)
        ref = (ROOT / "problems" / self.PID / "reference" / "Solution.java").read_text()
        f = home / "s.java"
        f.write_text(ref)
        good = grader.grade(self.PID, f, "en")
        self.assertEqual({"passed"}, {t["status"] for t in good["tests"]})
        self.assertTrue(all(t["mem_kb"] > 0 for t in good["tests"]))
        f.write_text(ref.replace("int[][] sorted = intervals.clone();", "if (intervals.length == 2) throw new IllegalStateException(\"x\"); int[][] sorted = intervals.clone();"))
        by_id = {t["id"]: t for t in grader.grade(self.PID, f, "en")["tests"]}
        self.assertEqual("error", by_id["touching"]["status"])                  # it threw: not the same as a wrong answer
        self.assertFalse(by_id["touching"]["passed"])
        self.assertRegex(by_id["touching"]["detail"], r"IllegalStateException: x \(at Solution\.java:\d+\)")      # where the student's code threw
        self.assertIsInstance(by_id["touching"]["line"], int)
        f.write_text(ref.replace("return out", "retun out"))
        self.assertEqual({"not_run"}, {t["status"] for t in grader.grade(self.PID, f, "en")["tests"]})


if __name__ == "__main__":
    unittest.main()
