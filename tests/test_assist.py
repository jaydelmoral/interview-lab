"""Spec 0008 on the server: what the page may send (the service), how the helper process is kept (a fake JVM, no waiting), what the real
helper answers on half-written code (a real JVM, skipped without a JDK) and the endpoint."""
import json
import logging
import os
import shutil
import tempfile
import time
import unittest
from collections import deque

from interview_lab.adapters.java_assist import JavacAssist
from interview_lab.application.assist import AssistService, utf16_len
from interview_lab.application.errors import InvalidRequest
from tests.helpers import ROOT, RunningServer

HAS_JDK = bool(shutil.which("java") and shutil.which("javac"))
logging.getLogger("ilab.assist").setLevel(logging.CRITICAL)      # the failures these tests provoke on purpose
J = "import java.util.*;\nimport java.util.stream.*;\n"


def body(**over):
    out = {"op": "complete", "language": "java", "files": [{"name": "Solution.java", "text": "class Solution { }"}], "file": "Solution.java", "offset": 3}
    out.update(over)
    return out


class FakePort:
    def __init__(self, available=True, answer=None):
        self._available, self.answer, self.seen = available, answer or {"items": []}, []

    def available(self):
        return self._available

    def analyze(self, request):
        self.seen.append(request)
        return self.answer


class ServiceTest(unittest.TestCase):
    def setUp(self):
        self.port = FakePort()
        self.svc = AssistService(self.port, max_file_bytes=1000)

    def test_a_good_request_reaches_the_port_with_only_what_it_needs(self):
        out = self.svc.analyze(body(extra="ignored", files=[{"name": "Solution.java", "text": "class Solution { }", "editable": True}]))
        self.assertEqual({"available": True, "items": []}, out)
        self.assertEqual([{"op": "complete", "files": [{"name": "Solution.java", "text": "class Solution { }"}], "file": "Solution.java", "offset": 3}], self.port.seen)

    def test_out_of_limits_requests_are_refused_and_never_reach_the_port(self):
        big = "x" * 1001
        bad = {
            "not an object": [], "no op": body(op=None), "unknown op": body(op="run"), "another language": body(language="python"),
            "no files": body(files=[]), "files not a list": body(files="x"), "too many files": body(files=[{"name": f"A{i}.java", "text": ""} for i in range(9)]),
            "bad name": body(files=[{"name": "../Solution.java", "text": ""}], file="../Solution.java", offset=0),
            "name without .java": body(files=[{"name": "Solution.py", "text": ""}], file="Solution.py", offset=0),
            "text not a string": body(files=[{"name": "Solution.java", "text": 5}]),
            "same name twice": body(files=[{"name": "A.java", "text": ""}, {"name": "A.java", "text": ""}], file="A.java", offset=0),
            "a file over the limit": body(files=[{"name": "Solution.java", "text": big}], offset=0),
            "a file that was not sent": body(file="Other.java"), "no offset": body(offset=None), "offset as text": body(offset="3"),
            "offset as a boolean": body(offset=True), "negative offset": body(offset=-1), "offset past the end": body(offset=19),
            "lone surrogate": body(files=[{"name": "Solution.java", "text": "\ud800"}], offset=0),
        }
        for what, b in bad.items():
            with self.subTest(what):
                with self.assertRaises(InvalidRequest):
                    self.svc.analyze(b)
        self.assertEqual([], self.port.seen)

    def test_offsets_count_utf16_units_like_the_editor_does(self):
        text = "\U0001F600a"                                   # an emoji is two units in JavaScript and in Java
        self.assertEqual(3, utf16_len(text))
        ok = body(files=[{"name": "Solution.java", "text": text}], offset=3)
        self.assertTrue(self.svc.analyze(ok)["available"])
        with self.assertRaises(InvalidRequest):
            self.svc.analyze(body(files=[{"name": "Solution.java", "text": text}], offset=4))

    def test_when_the_service_is_off_the_answer_says_so_but_bad_requests_are_still_refused(self):
        off = AssistService(FakePort(available=False), 1000)
        self.assertEqual({"available": False}, off.analyze(body()))
        with self.assertRaises(InvalidRequest):
            off.analyze(body(op="run"))

    def test_a_skipped_answer_is_passed_on_as_it_is(self):
        svc = AssistService(FakePort(answer={"skipped": "busy"}), 1000)
        self.assertEqual({"available": True, "skipped": "busy"}, svc.analyze(body()))


class FakeProc:
    """Stands in for the helper JVM: answers instantly, or never, or dies. `behaviour(request)` says which."""

    def __init__(self, behaviour):
        self.behaviour, self.sent, self.killed, self._dead = behaviour, [], False, False
        self.pending = deque(['{"ready":true}\n'])

    def send(self, line):
        req = json.loads(line)
        self.sent.append(req)
        how = self.behaviour(req)
        if how == "ok":
            self.pending.append(json.dumps({"id": req["id"], "ok": True, "items": [{"label": "x"}]}) + "\n")
        elif how == "error":
            self.pending.append(json.dumps({"id": req["id"], "ok": False, "error": "StackOverflowError"}) + "\n")
        elif how == "garbled":
            self.pending.append("this is not json\n")
        elif how == "die":
            self._dead = True
            self.pending.append(None)

    def recv(self, timeout):
        if self.pending:
            return self.pending.popleft()
        raise TimeoutError

    def alive(self):
        return not self.killed and not self._dead

    def kill(self):
        self.killed = True


class Clock:
    def __init__(self):
        self.now = 1000.0

    def __call__(self):
        return self.now


class ProcessRulesTest(unittest.TestCase):
    def make(self, behaviour=lambda req: "ok", **kw):
        self.clock, self.spawned = Clock(), []

        def spawn(cmd, cwd, env):
            p = FakeProc(behaviour)
            p.cmd, p.cwd, p.env = cmd, cwd, env
            self.spawned.append(p)
            return p
        return JavacAssist(ROOT, clock=self.clock, spawn=spawn, which=lambda c: "/usr/bin/" + c, **kw)

    REQ = {"op": "complete", "files": [{"name": "Solution.java", "text": "class Solution { }"}], "file": "Solution.java", "offset": 3}

    def test_it_is_off_when_disabled_or_when_there_is_no_jdk(self):
        self.assertFalse(JavacAssist(ROOT, enabled=False, which=lambda c: "/usr/bin/" + c).available())
        self.assertFalse(JavacAssist(ROOT, which=lambda c: None).available())
        self.assertFalse(JavacAssist(ROOT, which=lambda c: "/usr/bin/javac" if c == "javac" else None).available())
        self.assertTrue(self.make().available())

    def test_the_helper_is_found_by_an_absolute_path_because_it_runs_in_its_own_folder(self):
        self.assertTrue(JavacAssist(".", which=lambda c: "/usr/bin/" + c)._helper.is_absolute())

    def test_the_helper_starts_at_the_first_request_and_is_reused(self):
        a = self.make()
        a.available()
        self.assertEqual(0, len(self.spawned))
        out = a.analyze(self.REQ)
        self.assertEqual({"items": [{"label": "x"}]}, out)                      # without the protocol's id and ok
        a.analyze(self.REQ)
        self.assertEqual(1, len(self.spawned))
        self.assertEqual([1, 2], [r["id"] for r in self.spawned[0].sent])
        self.assertEqual("complete", self.spawned[0].sent[0]["op"])
        cmd = self.spawned[0].cmd
        self.assertTrue(cmd[-1].endswith("grader/assist/Assist.java"), cmd)
        self.assertIn("-Xmx192m", cmd)
        self.assertNotIn("ANTHROPIC_API_KEY", self.spawned[0].env)              # a clean environment, like the grader's
        a.close()

    def test_a_timeout_ends_the_helper_and_the_next_request_starts_a_new_one(self):
        a = self.make(lambda req: "ok" if req["id"] != 1 else "hang")
        self.assertEqual({"skipped": "timeout"}, a.analyze(self.REQ))
        self.assertTrue(self.spawned[0].killed)
        self.assertEqual({"items": [{"label": "x"}]}, a.analyze(self.REQ))
        self.assertEqual(2, len(self.spawned))
        a.close()

    def test_a_crash_or_a_garbled_answer_is_skipped_and_recovered(self):
        for how in ("die", "garbled"):
            with self.subTest(how):
                a = self.make(lambda req, how=how: how if req["id"] == 1 else "ok")
                self.assertEqual({"skipped": "crash"}, a.analyze(self.REQ))
                self.assertTrue(self.spawned[0].killed)
                self.assertIn("items", a.analyze(self.REQ))
                a.close()

    def test_an_answer_that_says_error_skips_the_request_but_keeps_the_helper(self):
        a = self.make(lambda req: "error")
        self.assertEqual({"skipped": "error"}, a.analyze(self.REQ))
        self.assertFalse(self.spawned[0].killed)
        a.close()

    def test_three_failures_within_a_minute_make_it_rest_for_a_minute(self):
        a = self.make(lambda req: "hang" if self.clock.now < 1100 else "ok")
        self.assertEqual({"skipped": "timeout"}, a.analyze(self.REQ))
        self.assertEqual({"skipped": "timeout"}, a.analyze(self.REQ))
        self.assertEqual({"skipped": "timeout"}, a.analyze(self.REQ))
        started = len(self.spawned)
        self.clock.now += 30
        self.assertEqual({"skipped": "resting"}, a.analyze(self.REQ))            # no new helper while it rests
        self.assertEqual(started, len(self.spawned))
        self.clock.now = 1100                                                    # the minute is over (and so is the trouble)
        self.assertIn("items", a.analyze(self.REQ))
        a.close()

    def test_failures_spread_over_more_than_a_minute_do_not_add_up(self):
        a = self.make(lambda req: "hang" if req["id"] in (1, 2, 4) else "ok")
        a.analyze(self.REQ)
        a.analyze(self.REQ)
        self.clock.now += 61
        self.assertIn("items", a.analyze(self.REQ))
        self.assertEqual({"skipped": "timeout"}, a.analyze(self.REQ))            # the third failure, but of a new minute
        a.close()

    def test_a_helper_that_never_says_ready_is_a_failed_start(self):
        a = self.make()
        original = a._spawn

        def mute(cmd, cwd, env):
            p = original(cmd, cwd, env)
            p.pending.clear()
            return p
        a._spawn = mute
        self.assertEqual({"skipped": "unavailable"}, a.analyze(self.REQ))
        self.assertTrue(self.spawned[0].killed)
        a.close()

    def test_an_idle_helper_ends_and_the_next_request_starts_it_again(self):
        a = self.make(idle_s=300)
        a.analyze(self.REQ)
        self.clock.now += 299
        self.assertFalse(a.reap_if_idle())
        self.assertFalse(self.spawned[0].killed)
        a.analyze(self.REQ)                                                      # a use renews the time
        self.clock.now += 299
        self.assertFalse(a.reap_if_idle())
        self.clock.now += 2
        self.assertTrue(a.reap_if_idle())
        self.assertTrue(self.spawned[0].killed)
        self.assertFalse(os.path.exists(self.spawned[0].cwd))                    # its temporary folder went too
        self.assertIn("items", a.analyze(self.REQ))
        self.assertEqual(2, len(self.spawned))
        a.close()

    def test_the_reaper_thread_ends_an_idle_helper_by_itself(self):
        a = self.make(idle_s=300, check_s=0.01)                                  # the thread wakes every 10 ms
        a.analyze(self.REQ)
        self.clock.now += 301
        for _ in range(300):
            if self.spawned[0].killed:
                break
            time.sleep(0.01)
        self.assertTrue(self.spawned[0].killed)
        a.close()

    def test_a_request_that_cannot_get_its_turn_is_skipped(self):
        a = self.make(busy_wait_s=0.01)
        a._lock.acquire()                                                        # somebody else is being served
        try:
            self.assertEqual({"skipped": "busy"}, a.analyze(self.REQ))
            self.assertFalse(a.reap_if_idle())                                   # and the reaper never ends a helper that is working
        finally:
            a._lock.release()
        a.close()

    def test_closing_ends_the_helper(self):
        a = self.make()
        a.analyze(self.REQ)
        a.close()
        self.assertTrue(self.spawned[0].killed)


class Table:
    """The real helper on half-written code. The cursor is marked with @@ in the text."""

    @classmethod
    def start(cls):
        cls.assist = JavacAssist(ROOT)

    def ask(self, op, code=None, files=None, active="Solution.java"):
        files = files or {"Solution.java": code}
        off = files[active].index("@@")
        sent = {**files, active: files[active].replace("@@", "", 1)}
        out = self.assist.analyze({"op": op, "files": [{"name": n, "text": t} for n, t in sent.items()], "file": active, "offset": off})
        self.assertNotIn("skipped", out, out)
        return out

    def labels(self, out):
        return [i["label"] for i in out["items"]]

    def item(self, out, label):
        found = [i for i in out["items"] if i["label"] == label]
        self.assertTrue(found, f"{label} is missing from {self.labels(out)[:30]}")
        return found[0]


@unittest.skipUnless(HAS_JDK, "needs a JDK (java and javac)")
class HelperTest(Table, unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.start()

    @classmethod
    def tearDownClass(cls):
        cls.assist.close()

    # ---- after a dot
    def test_members_of_a_parameter_with_its_generics_filled_in(self):
        out = self.ask("complete", J + "class Solution { int f(List<String> names) {\n names.@@\n } }")
        for name in ("add", "get", "size", "stream", "isEmpty", "contains"):
            self.assertIn(name, self.labels(out))
        get = self.item(out, "get")
        self.assertEqual(("(int)", "String", "method"), (get["sig"], get["ret"], get["kind"]))
        self.assertTrue(get["args"])
        size = self.item(out, "size")
        self.assertFalse(size["args"])
        self.assertEqual("Stream<String>", self.item(out, "stream")["ret"])
        self.assertNotIn("charAt", self.labels(out))
        self.assertLess(self.item(out, "get")["rank"], self.item(out, "stream")["rank"])        # its own, then inherited...
        self.assertLess(self.item(out, "stream")["rank"], self.item(out, "getClass")["rank"])   # ...then Object's

    def test_a_var_taken_from_a_stream_chain(self):
        code = J + "class Solution { int f(Map<String,Integer> counts) {\n var top = counts.entrySet().stream().sorted(Map.Entry.comparingByValue()).map(e -> e.getKey()).collect(Collectors.toList());\n top.@@\n return 0; } }"
        out = self.ask("complete", code)
        self.assertEqual("String", self.item(out, "get")["ret"])

    def test_the_parameter_of_a_lambda(self):
        out = self.ask("complete", J + "class Solution { void f(List<String> names) {\n names.forEach(n -> n.@@);\n } }")
        for name in ("charAt", "length", "toUpperCase"):
            self.assertIn(name, self.labels(out))

    def test_a_class_name_gives_its_static_members_only(self):
        out = self.ask("complete", J + "class Solution { int f() {\n return Collections.@@\n } }")
        for name in ("sort", "max", "emptyList"):
            self.assertIn(name, self.labels(out))
        self.assertNotIn("getClass", self.labels(out))
        math = self.ask("complete", "class Solution { int f() {\n return Math.@@\n } }")
        self.assertEqual("field", self.item(math, "PI")["kind"])
        self.assertGreater(self.item(math, "max")["ovl"], 0)                    # the overloads are one entry

    def test_nested_types_are_offered_after_the_outer_one(self):
        out = self.ask("complete", J + "class Solution { void f() {\n Map.@@\n } }")
        self.assertEqual("interface", self.item(out, "Entry")["kind"])

    def test_an_array_has_length(self):
        out = self.ask("complete", "class Solution { int f(int[] a) {\n a.@@\n } }")
        self.assertEqual("int", self.item(out, "length")["ret"])

    def test_the_persons_own_classes_including_package_private_members(self):
        out = self.ask("complete", "class Solution { static class Node { int val; Node next; int size() { return 1; } }\n int f(Node head) {\n head.next.@@\n } }")
        for name in ("val", "next", "size"):
            self.assertIn(name, self.labels(out))

    def test_classes_defined_in_the_other_files_of_the_exercise(self):
        files = {"Solution.java": "class Solution { int f(Helper h) {\n h.@@\n } }", "Helper.java": "public class Helper { public int count() { return 1; } String name; }"}
        out = self.ask("complete", files=files)
        self.assertEqual({"count", "name"}, {"count", "name"} & set(self.labels(out)))

    def test_unfinished_code_around_the_dot_does_not_get_in_the_way(self):
        for what, code, want in (
            ("an unclosed parenthesis", J + "class Solution { void f(List<String> names) {\n if (names.@@\n } }", "size"),
            ("a chain", J + "class Solution { void f(List<String> names) {\n names.get(0).@@\n } }", "length"),
            ("a statement after it", J + "class Solution { int f(List<String> names) {\n names.@@\n int x = 1;\n return x; } }", "size"),
            ("a statement before it", J + "class Solution { int f(List<String> names) {\n int x = ;\n names.@@\n return x; } }", "size"),
        ):
            with self.subTest(what):
                self.assertIn(want, self.labels(self.ask("complete", code)))
        out = self.ask("complete", J + "class Solution { void f(List<String> names) {\n names.ge@@\n } }")
        self.assertEqual({"get", "getFirst", "getLast"}, {"get", "getFirst", "getLast"} & set(self.labels(out)))      # the word typed so far narrows it
        self.assertNotIn("size", self.labels(out))

    # ---- while typing a name
    SCOPE = (J + "import java.io.File;\nclass Solution {\n private int memo = 0; static int COUNT = 1;\n private int helper(int x) { return x; }\n"
             " static int g() { %s }\n public int f(List<String> names, int k) {\n int total = 0;\n for (String n : names) {\n  %s\n }\n return total; } }")

    def scope(self, typed, static_body=""):
        return self.ask("complete", self.SCOPE % (static_body, typed))

    def test_variables_parameters_fields_methods_and_visible_types(self):
        out = self.scope("@@")
        kinds = {i["label"]: i["kind"] for i in out["items"]}
        self.assertEqual({"total": "variable", "names": "parameter", "k": "parameter", "n": "variable", "memo": "field", "helper": "method", "String": "class", "List": "interface", "File": "class"},
                         {k: kinds.get(k) for k in ("total", "names", "k", "n", "memo", "helper", "String", "List", "File")})
        self.assertEqual("java.util", self.item(out, "ArrayList")["ret"])
        self.assertEqual("List<String>", self.item(out, "names")["ret"])

    def test_what_was_typed_narrows_the_answer_like_the_editor_does(self):
        self.assertEqual({"total", "toString"}, {"total", "toString"} & set(self.labels(self.scope("to@@"))))
        self.assertIn("helper", self.labels(self.scope("hel@@")))
        out = self.scope("AL@@")
        self.assertIn("ArrayList", self.labels(out))                            # capital letters: ArrayList
        self.assertNotIn("total", self.labels(out))

    def test_after_new_only_types_are_offered(self):
        out = self.scope("List<String> z = new Arr@@")
        self.assertIn("ArrayList", self.labels(out))
        self.assertTrue(all(i["kind"] in ("class", "interface", "enum", "record") for i in out["items"]))

    def test_a_static_method_does_not_offer_instance_members(self):
        code = (self.SCOPE % ("@@", "")).replace("  \n", "")
        out = self.ask("complete", code)
        self.assertIn("COUNT", self.labels(out))
        self.assertNotIn("memo", self.labels(out))
        self.assertNotIn("helper", self.labels(out))

    def test_classes_of_the_other_files_are_visible(self):
        out = self.ask("complete", files={"Solution.java": "class Solution { int f() {\n Hel@@\n } }", "Helper.java": "public class Helper { }"})
        self.assertIn("Helper", self.labels(out))

    def test_nothing_is_offered_inside_comments_strings_numbers_imports_or_annotations(self):
        for what, code in {
            "a line comment": "class Solution { void f() {\n // to@@\n } }", "a block comment": "class Solution { void f() {\n /* a\n to@@ */\n } }",
            "a string": 'class Solution { void f() {\n String s = "to@@";\n } }', "a text block": 'class Solution { void f() {\n String s = """\n to@@\n """;\n } }',
            "a number": "class Solution { void f() {\n int x = 12@@;\n } }", "an import": "import java.ut@@\nclass Solution { }",
            "an annotation": "class Solution { @Over@@ void f() { } }", "a method reference": "import java.util.*;\nclass Solution { void f(List<String> l) {\n l.forEach(System.out::pr@@);\n } }",
        }.items():
            with self.subTest(what):
                self.assertEqual([], self.ask("complete", code)["items"])

    def test_the_wake_up_request_at_the_start_of_the_text_is_cheap_and_empty(self):
        self.assertEqual([], self.ask("complete", "@@" + J + "class Solution { }")["items"])

    # ---- parameter hints
    def sigs(self, code, **kw):
        out = self.ask("signature", code, **kw)
        return [f"{s['name']}({', '.join(s['params'])})" + (f" : {s['ret']}" if s["ret"] else "") for s in out["signatures"]], out

    def test_the_overloads_of_a_call_and_the_argument_being_typed(self):
        sigs, out = self.sigs("class Solution { int f() {\n return Math.max(@@);\n } }")
        self.assertEqual(["max(int, int) : int", "max(long, long) : long", "max(float, float) : float", "max(double, double) : double"], sigs)
        self.assertEqual(0, out["param"])
        _, out = self.sigs("class Solution { int f() {\n return Math.max(1, @@);\n } }")
        self.assertEqual(1, out["param"])
        sigs, out = self.sigs("class Solution { int f() {\n return Math.max(1, @@\n } }")           # the closing parenthesis is not there yet
        self.assertEqual((4, 1), (len(sigs), out["param"]))

    def test_hints_for_constructors_methods_of_the_class_and_varargs(self):
        sigs, _ = self.sigs(J + "class Solution { void f() {\n List<String> l = new ArrayList<String>(@@);\n } }")
        self.assertEqual(["ArrayList()", "ArrayList(int)", "ArrayList(Collection<? extends E>)"], sigs)
        sigs, out = self.sigs("class Solution { int helper(int a, String b) { return a; }\n int f() {\n return helper(1, @@);\n } }")
        self.assertEqual((["helper(int a, String b) : int"], 1), (sigs, out["param"]))               # the person's own names
        sigs, _ = self.sigs(J + "class Solution { void f(List<String> names) {\n names.get(@@);\n } }")
        self.assertEqual(["get(int) : String"], sigs)
        sigs, _ = self.sigs("class Solution { void f() {\n String.format(\"x\", @@);\n } }")
        self.assertEqual("format(String, Object...) : String", sigs[0])

    def test_no_hints_outside_a_call(self):
        self.assertEqual([], self.ask("signature", "class Solution { int f() {\n int x = 1 + @@;\n return x; } }")["signatures"])

    # ---- hover
    def hover(self, code):
        return self.ask("hover", code).get("hover")

    def test_the_type_of_a_variable_the_signature_of_a_method_and_what_a_class_is(self):
        self.assertEqual("int size()", self.hover(J + "class Solution { void f(List<String> names) {\n int n = names.si@@ze();\n } }")["text"])
        h = self.hover(J + "class Solution { void f(List<String> names) {\n names.get@@(0);\n } }")
        self.assertEqual(("String get(int)", "List"), (h["text"], h["from"]))
        self.assertEqual("List<String> names", self.hover(J + "class Solution { int f(List<String> names) {\n return names@@.size();\n } }")["text"])
        self.assertEqual("List<String> top", self.hover(J + "class Solution { void f(List<String> names) {\n var to@@p = names.stream().collect(Collectors.toList());\n } }")["text"])
        h = self.hover(J + "class Solution { void f() {\n Array@@List<String> z = null;\n } }")
        self.assertEqual(("class ArrayList<E>", "java.util"), (h["text"], h["from"]))
        self.assertIsNone(self.hover("class Solution { void f() {\n int x = 1 +@@ 2;\n } }"))

    # ---- safety
    def test_the_persons_code_is_never_run(self):
        marker = os.path.join(tempfile.mkdtemp(prefix="ilab-assist-test-"), "pwned")
        code = ('class Solution { static { try { new java.io.File("%s").createNewFile(); } catch (Exception e) { } System.exit(3); }\n'
                ' int f(String s) {\n return s.@@\n } }') % marker
        out = self.ask("complete", code)
        self.assertIn("length", self.labels(out))                               # it answered, so it did not exit...
        self.assertFalse(os.path.exists(marker))                                # ...and nothing was executed
        self.assertTrue(self.assist._proc.alive())
        shutil.rmtree(os.path.dirname(marker), ignore_errors=True)

    def test_a_pathological_text_costs_at_most_a_skipped_request(self):
        deep = "class Solution { int f() {\n return " + "(" * 3000 + "1" + ")" * 3000 + ".@@;\n } }"
        out = self.assist.analyze({"op": "complete", "files": [{"name": "Solution.java", "text": deep.replace("@@", "")}], "file": "Solution.java", "offset": deep.index("@@")})
        self.assertTrue("items" in out or "skipped" in out, out)
        self.assertIn("items", self.ask("complete", "class Solution { int f(String s) {\n return s.@@\n } }"))      # and the helper still serves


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

    def test_suggestions_through_the_endpoint(self):
        text = J + "class Solution { int f(List<String> names) {\n names.\n } }"
        st, out = self.c.post("/api/assist", body(files=[{"name": "Solution.java", "text": text}], offset=text.index("names.") + 6))
        self.assertEqual(200, st, out)
        self.assertTrue(out["available"])
        self.assertIn("get", [i["label"] for i in out["items"]])

    def test_out_of_limits_requests_get_a_400_and_a_body_over_the_limit_a_413(self):
        self.assertEqual(400, self.c.post("/api/assist", body(language="python"))[0])
        self.assertEqual(400, self.c.post("/api/assist", body(offset=10_000))[0])
        self.assertEqual(413, self.c.post("/api/assist", body(files=[{"name": "Solution.java", "text": "x" * 150_000}], offset=0))[0])

    def test_it_can_be_turned_off(self):
        rs = RunningServer(ILAB_ASSIST="0")
        try:
            self.assertEqual((200, {"available": False}), rs.client.post("/api/assist", body()))
        finally:
            rs.close()


if __name__ == "__main__":
    unittest.main()
