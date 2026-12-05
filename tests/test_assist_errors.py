"""Spec 0009 on the server: the compiler's errors for the open file, the imports that fix an unknown class, and the import that comes with a
suggestion. The helper is the real one (a real JVM; skipped without a JDK). Also: the classes the grader adds reach the editor, and no
exercise's reference solution is reported as having an error."""
import json
import os
import shutil
import tempfile
import unittest
from pathlib import Path

from interview_lab.adapters.fs_problems import FsProblems
from interview_lab.application.assist import AssistService
from interview_lab.application.errors import InvalidRequest
from tests.helpers import ROOT, RunningServer
from tests.test_assist import HAS_JDK, J, FakePort, Table, body


def u16(text, i):
    """The offset of text[i] in UTF-16 units, the way the editor counts."""
    return len(text[:i].encode("utf-16-le")) // 2


def apply(text, edit):
    return text[:edit["offset"]] + edit["text"] + text[edit["offset"]:]


class ServiceTest(unittest.TestCase):
    def test_diagnostics_has_no_cursor_and_every_other_operation_still_needs_one(self):
        port = FakePort(answer={"diagnostics": []})
        svc = AssistService(port, max_file_bytes=1000)
        self.assertEqual({"available": True, "diagnostics": []}, svc.analyze(body(op="diagnostics", offset=None)))
        self.assertEqual(0, port.seen[0]["offset"])
        for op in ("complete", "signature", "hover"):
            with self.subTest(op), self.assertRaises(InvalidRequest):
                svc.analyze(body(op=op, offset=None))
        with self.assertRaises(InvalidRequest):                      # given, so it has to be a valid one
            svc.analyze(body(op="diagnostics", offset=99))
        with self.assertRaises(InvalidRequest):
            svc.analyze(body(op="diagnostics", language="python", offset=None))


@unittest.skipUnless(HAS_JDK, "needs a JDK (java and javac)")
class DiagnosticsTest(Table, unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.start()

    @classmethod
    def tearDownClass(cls):
        cls.assist.close()

    def run_op(self, files, active="Solution.java"):
        out = self.assist.analyze({"op": "diagnostics", "files": [{"name": n, "text": t} for n, t in files.items()], "file": active})
        self.assertNotIn("skipped", out, out)
        return out

    def diag(self, code=None, files=None, active="Solution.java"):
        return self.run_op(files or {"Solution.java": code}, active)["diagnostics"]

    @staticmethod
    def under(code, d):
        return code[d["start"]:d["end"]]

    # ---- the errors
    def test_correct_code_has_no_errors(self):
        self.assertEqual([], self.diag(J + "class Solution { int f(List<String> names) { int n = 0; for (String s : names) n += s.length(); return n; } }"))
        self.assertEqual([], self.diag(""))
        self.assertEqual([], self.diag("// only a comment\n"))

    def test_an_unknown_name_is_underlined_with_the_compilers_message(self):
        code = "class Solution {\n int f() {\n  int x = y;\n  return x;\n }\n}"
        [d] = self.diag(code)
        self.assertEqual(("y", 3, "cant.resolve.location"), (self.under(code, d), d["line"], d["code"]))
        self.assertTrue(d["msg"].startswith("cannot find symbol"))
        self.assertIn("symbol:   variable y", d["msg"])
        self.assertNotIn("fixes", d)

    def test_type_and_flow_errors_are_underlined_on_the_expression(self):
        for what, line, under, msg in (                                  # the messages are the compiler's own, with its long type names
            ("a wrong type", "String s = 1;", "1", "incompatible types: int cannot be converted to java.lang.String"),
            ("a string for an int", 'int n = "a";', '"a"', "incompatible types: java.lang.String cannot be converted to int"),
            ("an unknown method", "foo();", "foo", "cannot find symbol"),
            ("an unknown field", 'int n = "a".size;', '"a".size', "cannot find symbol"),
            ("code after a return", "return 1; int y = 2;", "int y = 2;", "unreachable statement"),
            ("a variable that was never set", "int x; return x;", "x", "variable x might not have been initialized"),
        ):
            with self.subTest(what):
                code = "class Solution {\n int f() {\n  %s\n  return 0;\n }\n}" % line
                ds = self.diag(code)
                self.assertTrue(ds, code)
                self.assertEqual(under, self.under(code, ds[0]))
                self.assertTrue(ds[0]["msg"].startswith(msg), ds[0]["msg"])
        code = "class Solution {\n int f() {\n  int x = 1;\n }\n}"
        [d] = self.diag(code)                                           # the compiler names the whole body: only the closing brace is underlined
        self.assertEqual(("missing return statement", "}", 4), (d["msg"], self.under(code, d), d["line"]))

    def test_syntax_errors_come_alone_and_point_at_the_last_token(self):
        code = "class Solution {\n int f() {\n  int x = 1\n  String s = 2;\n  return x;\n }\n}"
        [d] = self.diag(code)                                          # the type error on the next line is not an error yet: it would be an echo
        self.assertEqual(("';' expected", "1", 3), (d["msg"], self.under(code, d), d["line"]))
        code = "class Solution {\n int f() {\n  int x = ;\n  return x;\n }\n}"
        [d] = self.diag(code)
        self.assertEqual(("illegal start of expression", ";"), (d["msg"], self.under(code, d)))
        code = "class Solution {\n int f() {\n  return 1;"
        [d] = self.diag(code)
        self.assertEqual(("reached end of file while parsing", ";"), (d["msg"], self.under(code, d)))

    def test_the_errors_of_the_open_file_only_and_the_other_files_resolve(self):
        files = {"Solution.java": "class Solution { int f() { return new Helper().twice(2); } }",
                 "Helper.java": "class Helper { int twice(int x) { return x * 2; } int bad() { return zzz; } }"}
        self.assertEqual([], self.diag(files=files))
        [d] = self.diag(files=files, active="Helper.java")
        self.assertEqual("zzz", self.under(files["Helper.java"], d))

    def test_a_public_class_in_a_file_with_another_name_is_not_reported(self):
        self.assertEqual([], self.diag("public class Other { int f() { return 1; } }"))

    def test_offsets_count_utf16_units_like_the_editor(self):
        code = 'class Solution {\n String s = "\U0001F600 é";\n int f() { return y; }\n}'
        [d] = self.diag(code)
        i = code.index("y;")
        self.assertEqual((u16(code, i), u16(code, i) + 1, 3), (d["start"], d["end"], d["line"]))

    def test_a_lot_of_errors_are_cut_at_fifty(self):
        code = "class Solution {\n void f() {\n" + "".join(f"  int a{i} = b{i};\n" for i in range(60)) + " }\n}"
        out = self.run_op({"Solution.java": code})
        self.assertEqual(50, len(out["diagnostics"]))
        self.assertTrue(out["truncated"])
        starts = [d["start"] for d in out["diagnostics"]]
        self.assertEqual(sorted(starts), starts)

    def test_the_persons_code_is_never_run(self):
        marker = os.path.join(tempfile.mkdtemp(prefix="ilab-assist-test-"), "pwned")
        code = ('class Solution { static { try { new java.io.File("%s").createNewFile(); } catch (Exception e) { } System.exit(3); }\n'
                ' int f() { return y; } }') % marker
        self.assertEqual(1, len(self.diag(code)))                       # it answered, so it did not exit...
        self.assertFalse(os.path.exists(marker))                        # ...and nothing was executed
        self.assertTrue(self.assist._proc.alive())
        shutil.rmtree(os.path.dirname(marker), ignore_errors=True)

    def test_hover_says_nothing_about_a_name_the_compiler_does_not_know(self):
        """It used to say `class y` under the underline that says the name does not exist."""
        for what, code in (("a variable", "class Solution { int f() {\n int x = y@@;\n return x; } }"), ("a method", "class Solution { void f() {\n fo@@o();\n } }"),
                           ("a class", "class Solution { void f() {\n Fo@@o z = null;\n } }")):
            with self.subTest(what):
                self.assertIsNone(self.ask("hover", code).get("hover"))
        self.assertEqual("int x", self.ask("hover", "class Solution { int f() {\n int x@@ = 1;\n return x; } }")["hover"]["text"])     # what is known still shows

    def test_the_reference_solution_of_every_exercise_has_no_error(self):
        """A false alarm on a correct solution would put a red line under work that is right: none of the exercises may produce one."""
        fs = FsProblems(ROOT, Path(tempfile.mkdtemp(prefix="ilab-home-")))
        checked = 0
        for d, _ in fs.folders():
            meta = json.loads((d / "meta.json").read_text())
            if meta.get("kind") == "quiz" or meta.get("language", "java") != "java" or meta.get("grader") == "rules":
                continue
            extra = {f["name"]: f["text"] for f in fs.public(meta["id"], "en").get("assist_files", [])}
            if meta.get("files"):
                files = {f["name"]: ((d / "reference" if f.get("editable") else d / "files") / f["name"]).read_text() for f in meta["files"]}
                for f in [x for x in meta["files"] if x.get("editable")]:
                    with self.subTest(meta["id"], file=f["name"]):
                        self.assertEqual([], self.diag(files={**files, **extra}, active=f["name"]))
                        checked += 1
            else:
                ref = d / "reference" / (meta.get("class", "Solution") + ".java")
                ref = ref if ref.exists() else sorted((d / "reference").glob("*.java"))[0]
                with self.subTest(meta["id"]):
                    self.assertEqual([], self.diag(files={"Solution.java": ref.read_text(), **extra}))
                    checked += 1
        self.assertGreater(checked, 20)                                  # it really looked at the exercises

    # ---- the imports that fix an unknown class
    def test_an_unknown_standard_class_comes_with_the_import_that_fixes_it(self):
        code = "class Solution {\n List<String> xs = new ArrayList<>();\n Map<String, Integer> m;\n Foo f;\n}"
        fixes = {self.under(code, d): [f["fqn"] for f in d.get("fixes", [])] for d in self.diag(code)}
        self.assertEqual({"List": ["java.util.List"], "ArrayList": ["java.util.ArrayList"], "Map": ["java.util.Map"], "Foo": []}, fixes)

    def test_a_name_that_exists_in_several_packages_lists_them_most_common_first(self):
        code = "class Solution {\n Date d;\n Function<String, Integer> f;\n}"
        fixes = {self.under(code, d): [f["fqn"] for f in d["fixes"]] for d in self.diag(code)}
        self.assertEqual(["java.util.Date", "java.sql.Date"], fixes["Date"])
        self.assertEqual(["java.util.function.Function"], fixes["Function"])

    def test_where_the_import_goes_and_that_the_fix_really_fixes(self):
        cls = "class Solution { List<String> xs; %s}"
        cases = {
            "nothing at all": ("class Solution { List<String> xs; }", "import java.util.List;\n\nclass Solution { List<String> xs; }"),
            "after package": ("package a.b;\n\nclass Solution { List<String> xs; }", "package a.b;\n\nimport java.util.List;\n\nclass Solution { List<String> xs; }"),
            "alphabetical place": ("import java.io.File;\nimport java.util.Map;\n\n" + cls % "File f; Map<String, String> m; ",
                                   "import java.io.File;\nimport java.util.List;\nimport java.util.Map;\n\n" + cls % "File f; Map<String, String> m; "),
            "after the last": ("import java.io.File;\n\n" + cls % "File f; ", "import java.io.File;\nimport java.util.List;\n\n" + cls % "File f; "),
            "before the first": ("import java.util.Map;\n\n" + cls % "Map<String, String> m; ", "import java.util.List;\nimport java.util.Map;\n\n" + cls % "Map<String, String> m; "),
            "ahead of the static imports": ("import static java.lang.Math.max;\n\n" + cls % "int m = max(1, 2); ",
                                            "import java.util.List;\n\nimport static java.lang.Math.max;\n\n" + cls % "int m = max(1, 2); "),
        }
        for what, (before, after) in cases.items():
            with self.subTest(what):
                [d] = self.diag(before)
                self.assertEqual(["java.util.List"], [f["fqn"] for f in d["fixes"]])
                fixed = apply(before, d["fixes"][0])
                self.assertEqual(after, fixed)
                self.assertEqual([], self.diag(fixed))                  # the fix fixes: the code compiles

    def test_no_fix_when_the_class_is_covered_or_the_name_is_taken(self):
        self.assertEqual([], self.diag("import java.util.*;\nclass Solution { List<String> xs; }"))                  # nothing to fix
        ds = self.diag("import com.example.List;\nclass Solution { List<String> xs; }")                                   # another List is imported
        self.assertTrue(ds)
        self.assertTrue(all("fixes" not in d for d in ds), ds)

    # ---- the import that comes with a suggestion
    def test_standard_classes_that_are_not_imported_are_offered_with_their_import(self):
        code = "class Solution {\n void f() {\n  List<String> z = new ArrayL@@\n }\n}"
        out = self.ask("complete", code)
        al = self.item(out, "ArrayList")
        self.assertEqual(("java.util.ArrayList", "java.util", 4, "class"), (al["imp"], al["ret"], al["rank"], al["kind"]))
        fixed = apply(code.replace("@@", ""), al["edit"])
        self.assertTrue(fixed.startswith("import java.util.ArrayList;\n\nclass Solution"))
        self.assertLess(self.labels(out).index("ArrayList"), self.labels(out).index("CopyOnWriteArrayList"))

    def test_classes_that_are_already_visible_carry_no_import(self):
        for what, head, label in (("named", "import java.util.ArrayList;\n", "ArrayList"), ("on demand", "import java.util.*;\n", "ArrayList"),
                                  ("the same file", "class ArrayLike { }\n", "ArrayLike")):
            with self.subTest(what):
                out = self.ask("complete", head + "class Solution {\n void f() {\n  Object o = new ArrayL@@\n }\n}")
                self.assertNotIn("imp", self.item(out, label))

    def test_what_is_typed_decides_whether_unimported_classes_are_offered(self):
        def imps(code):
            return [i["label"] for i in self.ask("complete", code)["items"] if "imp" in i]
        self.assertIn("ArrayList", imps("class Solution {\n void f() {\n  Object o = new arr@@\n }\n}"))                # after new, any letter
        self.assertEqual([], imps("class Solution {\n void f() {\n  arr@@\n }\n}"))                                      # a lowercase name is not a class
        self.assertEqual([], imps("class Solution {\n void f() {\n  @@\n }\n}"))                                         # nothing typed yet
        self.assertEqual([], imps("Arr@@"))                                                                              # the import would touch the word
        self.assertIn("List", imps("class Solution {\n void f() {\n  Lis@@\n }\n}"))

    def test_the_same_name_in_two_packages_is_offered_twice_the_common_one_first(self):
        out = self.ask("complete", "class Solution {\n void f() {\n  Dat@@\n }\n}")
        dates = [i["imp"] for i in out["items"] if i["label"] == "Date"]
        self.assertEqual(["java.util.Date", "java.sql.Date"], dates)


class ProblemPayloadTest(unittest.TestCase):
    """The classes the grader adds to the person's code reach the editor as read-only context (never the hidden harness)."""

    @classmethod
    def setUpClass(cls):
        cls.home = Path(tempfile.mkdtemp(prefix="ilab-home-"))
        cls.fs = FsProblems(ROOT, cls.home)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.home, ignore_errors=True)

    def names(self, pid):
        return [f["name"] for f in self.fs.public(pid, "en")["assist_files"]]

    def test_the_given_classes_of_an_exercise_come_with_it(self):
        self.assertEqual(["TreeNode.java"], self.names("009-common-manager"))
        self.assertEqual(["Check.java"], self.names("ms-003-write-the-tests"))
        self.assertEqual([], self.names("001-seat-lookup"))
        text = self.fs.public("ms-003-write-the-tests", "en")["assist_files"][0]["text"]
        self.assertIn("final class Check", text)

    def test_the_hidden_harness_never_goes_to_the_page_and_sql_has_no_such_field(self):
        for d, _ in self.fs.folders():
            p = self.fs.public(d.name, "en")
            self.assertNotIn("Harness.java", [f["name"] for f in p.get("assist_files", [])], d.name)
            if p.get("language") == "sql" or p.get("kind") == "quiz":
                self.assertNotIn("assist_files", p, d.name)

    def test_a_name_with_a_folder_in_it_is_ignored(self):
        problem = self.home / "problems" / "tricky-given"
        problem.mkdir(parents=True)
        (problem / "meta.json").write_text(json.dumps({
            "id": "tricky-given", "title": "t", "time_limit_min": 10, "tags": [], "tests": [], "support": ["Harness.java", "../../secret.java", "Given.java"],
            "assist_common": ["../Runner.java", "Check.java"]}))
        (problem / "problem.md").write_text("x")
        (problem / "starter.java").write_text("class Solution { }")
        (problem / "Given.java").write_text("class Given { }")
        self.assertEqual(["Given.java", "Check.java"], self.names("tricky-given"))


@unittest.skipUnless(HAS_JDK, "needs a JDK (java and javac)")
class EndpointTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rs = RunningServer()
        cls.c = cls.rs.client

    @classmethod
    def tearDownClass(cls):
        cls.rs.handlers.assist.port.close()
        cls.rs.close()

    def test_the_errors_of_a_file_through_the_endpoint(self):
        text = "class Solution { int f() { int x = y; return x; } }"
        st, out = self.c.post("/api/assist", {"op": "diagnostics", "language": "java", "files": [{"name": "Solution.java", "text": text}], "file": "Solution.java"})
        self.assertEqual(200, st, out)
        self.assertTrue(out["available"])
        self.assertEqual(["y"], [text[d["start"]:d["end"]] for d in out["diagnostics"]])

    def test_the_problem_endpoint_carries_the_given_classes(self):
        st, p = self.c.get("/api/problems/009-common-manager")
        self.assertEqual(200, st)
        self.assertEqual(["TreeNode.java"], [f["name"] for f in p["assist_files"]])


if __name__ == "__main__":
    unittest.main()
