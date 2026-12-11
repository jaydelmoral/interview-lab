"""The MCP server as an assistant meets it (spec 0018): the SDK's own client, over stdio, against the real command and a real app.

What is pinned here is the public surface: which tools and prompts there are, what each takes and promises, the words that go with them (golden files), and what each
tool answers, for the four kinds of exercise, with and without a submission, with the app down and with an app the server does not know."""
import json
import os
import subprocess
import sys
import unittest
import urllib.request
from pathlib import Path

from tests.helpers import RunningServer
from tests.mcp import PYTHON_PATH, require_sdk
from tests.mcp.stubs import Recorder, Stub, free_port, json_answer
from tests.mcp.support import connected, flat, in_process, keys, result_text

GOLDEN = Path(__file__).parent / "golden"
UPDATE = os.environ.get("ILAB_MCP_UPDATE_GOLDEN") == "1"
TOOLS = ["get_exercise", "get_hint", "get_submission", "get_theory", "list_exercises", "list_paths", "my_progress"]
PROMPTS = ["explain_concept", "plan_my_week", "practice_today", "review_my_submission"]
JAVA, MULTI, SQL, QUIZ = "005-booking-windows", "ms-002-circuit-breaker", "sql-001-vip-customers", "101-predice-la-salida"
CODE = "class Solution { /* what the person submitted */ int marker = 42; }"


def setUpModule():
    require_sdk()


def data(result):
    """The structured answer of a tool call that worked."""
    assert not result.is_error, result_text(result)
    return result.structured_content


def project(schema):
    """The part of a JSON schema that this project decides (names, requiredness, types, bounds, defaults, words), without what the schema builder adds on its own."""
    required = set(schema.get("required", []))
    out = {}
    for name, p in sorted(schema.get("properties", {}).items()):
        branches = p.get("anyOf") or [p]
        item = {"required": name in required, "type": "|".join(sorted({b.get("type", "?") for b in branches})), "description": p.get("description", "")}
        enum = sorted({e for b in branches for e in b.get("enum", [])})
        if enum:
            item["enum"] = enum
        for k in ("minimum", "maximum", "default"):
            for b in (p, *branches):
                if k in b:
                    item[k] = b[k]
        out[name] = item
    return out


def surface_of_tools(tools):
    out = {}
    for t in sorted(tools, key=lambda t: t.name):
        wire = t.model_dump(mode="json", by_alias=True, exclude_none=True)
        out[t.name] = {"title": wire["title"], "description": wire["description"], "annotations": {k: v for k, v in sorted(wire["annotations"].items())},
                       "input": project(wire["inputSchema"]), "output": {"fields": sorted(wire["outputSchema"].get("properties", {})), "required": sorted(wire["outputSchema"].get("required", []))}}
    return out


def compare_golden(case, name, actual):
    path = GOLDEN / name
    text = json.dumps(actual, indent=2, ensure_ascii=False, sort_keys=True) + "\n"
    if UPDATE:
        path.write_text(text, encoding="utf-8")
        return
    case.assertTrue(path.exists(), f"{name} is missing: run with ILAB_MCP_UPDATE_GOLDEN=1 to write it, and read it before you commit it")
    case.assertEqual(path.read_text(encoding="utf-8"), text, f"{name} changed: this is the public surface of the server. If it is on purpose, run with ILAB_MCP_UPDATE_GOLDEN=1, "
                                                          "read the diff, and say so in the CHANGELOG")


class FreshAppTest(unittest.IsolatedAsyncioTestCase):
    """An app with nothing done in it."""

    @classmethod
    def setUpClass(cls):
        cls.srv = RunningServer()
        cls.addClassCleanup(cls.srv.close)
        cls.url = f"http://127.0.0.1:{cls.srv.port}"
        cls.problems = cls.srv.client.get("/api/problems")[1]

    # ---------------------------------------------------------------- who it is and what it offers
    async def test_the_server_introduces_itself(self):
        from interview_lab_mcp import __version__, prompts
        async with connected(self.url) as c:
            self.assertEqual(("interview-lab", __version__), (c.server_info.name, c.server_info.version))
            self.assertEqual(prompts.INSTRUCTIONS, c.instructions)

    async def test_seven_read_only_tools_that_say_what_they_return(self):
        async with connected(self.url) as c:
            tools = (await c.list_tools()).tools
        self.assertEqual(TOOLS, sorted(t.name for t in tools))
        for t in tools:
            wire = t.model_dump(mode="json", by_alias=True, exclude_none=True)
            self.assertEqual({"readOnlyHint": True, "idempotentHint": True, "destructiveHint": False, "openWorldHint": False}, {k: v for k, v in wire["annotations"].items() if k != "title"}, t.name)
            self.assertTrue(wire["title"] and len(wire["description"]) > 60, t.name)
            self.assertEqual("object", wire["outputSchema"]["type"], t.name)
            self.assertTrue(wire["outputSchema"]["properties"], t.name)
            self.assertEqual("object", wire["inputSchema"]["type"], t.name)

    async def test_the_four_prompts(self):
        from interview_lab_mcp import prompts
        async with connected(self.url) as c:
            listed = (await c.list_prompts()).prompts
            self.assertEqual(PROMPTS, sorted(p.name for p in listed))
            for spec in prompts.PROMPTS:
                args = {a.name: ("001-seat-lookup" if a.name == "exercise" else "hash maps") for a in spec.args}
                got = await c.get_prompt(spec.name, args)
                self.assertEqual(spec.render(**args), got.messages[0].content.text, spec.name)
                self.assertEqual("user", got.messages[0].role)

    async def test_a_prompt_refuses_what_is_not_an_exercise_id(self):
        async with connected(self.url) as c:
            with self.assertRaises(Exception) as cm:
                await c.get_prompt("review_my_submission", {"exercise": "../../etc/passwd"})
            self.assertIn("not an exercise id", str(cm.exception))

    async def test_golden_surface(self):
        async with connected(self.url) as c:
            tools = (await c.list_tools()).tools
            listed = (await c.list_prompts()).prompts
            from interview_lab_mcp import prompts
            rendered = {}
            for p in sorted(listed, key=lambda p: p.name):
                spec = prompts.BY_NAME[p.name]
                args = {a.name: ("001-seat-lookup" if a.name == "exercise" else "hash maps") for a in spec.args}
                rendered[p.name] = {"title": p.title, "description": p.description, "arguments": [{"name": a.name, "required": bool(a.required), "description": a.description or ""}
                                                                                                 for a in (p.arguments or [])], "text": (await c.get_prompt(p.name, args)).messages[0].content.text}
        compare_golden(self, "tools.json", surface_of_tools(tools))
        compare_golden(self, "prompts.json", rendered)

    async def test_stdout_is_only_for_the_protocol(self):
        """Anything else on stdout would break the conversation: a client that connects and hangs up must leave stdout empty."""
        r = subprocess.run([sys.executable, "-m", "interview_lab_mcp"], env={"PATH": os.environ.get("PATH", ""), "PYTHONPATH": PYTHON_PATH, "ILAB_URL": self.url},
                           stdin=subprocess.DEVNULL, capture_output=True, timeout=60)
        self.assertEqual((0, b""), (r.returncode, r.stdout))
        self.assertIn(b"serving on stdio", r.stderr)

    # ---------------------------------------------------------------- list_exercises
    async def test_list_exercises(self):
        async with connected(self.url) as c:
            out = data(await c.call_tool("list_exercises", {}))
            self.assertEqual((len(self.problems), 25, 25), (out["total"], out["shown"], len(out["exercises"])))
            self.assertEqual(sorted({p["module"] for p in self.problems}), sorted(out["modules"]))
            order = [e["difficulty"] for e in out["exercises"]]
            self.assertEqual(sorted(order, key=["easy", "medium", "hard", "none"].index), order)
            self.assertEqual({"new"}, {e["state"] for e in out["exercises"]})
            sql = data(await c.call_tool("list_exercises", {"module": "sql-lab", "limit": 100}))
            self.assertEqual(out["modules"]["sql-lab"], sql["total"])
            self.assertEqual({"sql-lab"}, {e["module"] for e in sql["exercises"]})
            hard = data(await c.call_tool("list_exercises", {"difficulty": "hard", "limit": 100}))
            self.assertEqual({"hard"}, {e["difficulty"] for e in hard["exercises"]})
            one = data(await c.call_tool("list_exercises", {"query": "booking windows"}))
            self.assertEqual([JAVA], [e["id"] for e in one["exercises"]])
            self.assertEqual(0, data(await c.call_tool("list_exercises", {"state": "solved"}))["total"])
            self.assertEqual(3, len(data(await c.call_tool("list_exercises", {"limit": 3}))["exercises"]))
            page1 = data(await c.call_tool("list_exercises", {"limit": 40}))
            page2 = data(await c.call_tool("list_exercises", {"limit": 40, "offset": page1["next_offset"]}))
            self.assertEqual((40, len(self.problems) - 40, None), (page1["shown"], page2["shown"], page2["next_offset"]))
            self.assertEqual(len(self.problems), len({e["id"] for e in page1["exercises"] + page2["exercises"]}))

    async def test_list_exercises_checks_what_it_is_given(self):
        async with connected(self.url) as c:
            for args in ({"limit": 0}, {"limit": 101}, {"offset": -1}, {"offset": 100_001}, {"difficulty": "impossible"}, {"state": "done"}, {"limit": "many"}):
                r = await c.call_tool("list_exercises", args)
                self.assertTrue(r.is_error, args)

    # ---------------------------------------------------------------- get_exercise
    async def test_get_exercise_for_each_kind(self):
        async with connected(self.url) as c:
            java = data(await c.call_tool("get_exercise", {"id": JAVA}))
            self.assertEqual(("coding", "java", "medium", "builtin"), (java["module"], java["language"], java["difficulty"], java["source"]))
            self.assertTrue(java["statement"].startswith("# "))
            self.assertIn("class Solution", java["starter_code"])
            self.assertTrue(java["graded_tests"] and java["hints"] == 3 and java["has_explained_solution"])
            self.assertEqual({"title", "category", "points"}, set(java["graded_tests"][0]))
            self.assertIn("signature", java)
            multi = data(await c.call_tool("get_exercise", {"id": MULTI}))
            self.assertEqual({True, False}, {f["editable"] for f in multi["files"]})
            self.assertNotIn("starter_code", multi)
            sql = data(await c.call_tool("get_exercise", {"id": SQL}))
            self.assertEqual(("sql", "sqlite"), (sql["language"], sql["engine"]))
            self.assertTrue(sql["lesson"] and sql["tables"] and sql["tables"][0]["sample"]["rows"])
            quiz = data(await c.call_tool("get_exercise", {"id": QUIZ}))
            self.assertEqual("quiz", quiz["kind"])
            self.assertEqual({"id", "topic", "code"}, {k for q in quiz["questions"] for k in q})
            self.assertNotIn("statement", quiz)

    async def test_get_exercise_in_spanish(self):
        async with connected(self.url) as c:
            es = data(await c.call_tool("get_exercise", {"id": JAVA, "language": "es"}))
            en = data(await c.call_tool("get_exercise", {"id": JAVA, "language": "en"}))
            self.assertEqual(("es", "en"), (es["statement_language"], en["statement_language"]))
            self.assertNotEqual(es["statement"], en["statement"])
            self.assertTrue((await c.call_tool("get_exercise", {"id": JAVA, "language": "fr"})).is_error)

    async def test_get_exercise_asks_nothing_of_the_app_for_a_bad_id(self):
        rec = Recorder(self.srv.port)
        self.addCleanup(rec.close)
        async with connected(rec.url) as c:
            for bad in ("../../etc/passwd", "UPPER", "a", "001-seat-lookup/solution", "001-seat-lookup\n", ""):
                r = await c.call_tool("get_exercise", {"id": bad})
                self.assertTrue(r.is_error, repr(bad))
                self.assertIn("is not an exercise id", result_text(r))
            self.assertEqual([], rec.requests)
            r = await c.call_tool("get_exercise", {"id": "nope-nope-nope"})
            self.assertTrue(r.is_error)
            self.assertIn("There is no exercise 'nope-nope-nope'", result_text(r))
            self.assertIn("list_exercises", result_text(r))

    # ---------------------------------------------------------------- get_hint
    async def test_get_hint_one_at_a_time(self):
        async with connected(self.url) as c:
            first = data(await c.call_tool("get_hint", {"id": JAVA, "n": 1}))
            self.assertEqual((1, 3, 2), (first["n"], first["total"], first["next"]))
            self.assertTrue(first["text"])
            last = data(await c.call_tool("get_hint", {"id": JAVA, "n": 3}))
            self.assertIsNone(last["next"])
            self.assertIn("Do not write the solution", last["reminder"])
            r = await c.call_tool("get_hint", {"id": JAVA, "n": 4})
            self.assertTrue(r.is_error)
            self.assertIn("get_exercise says how many", result_text(r))
            for bad in ({"id": JAVA, "n": 0}, {"id": JAVA, "n": 21}, {"id": JAVA}, {"id": "../x", "n": 1}, {"id": "sql-001-vip-customers", "n": 1}):
                self.assertTrue((await c.call_tool("get_hint", bad)).is_error, bad)

    # ---------------------------------------------------------------- theory and paths
    async def test_get_theory(self):
        async with connected(self.url) as c:
            listed = data(await c.call_tool("get_theory", {}))
            self.assertNotIn("card", listed)
            self.assertIn("big-o", [x["id"] for x in listed["cards"]])
            card = data(await c.call_tool("get_theory", {"id": "big-o", "language": "es"}))["card"]
            self.assertTrue(card["body"] and card["traps"] and card["exercises"])
            self.assertIn("is not a card id", result_text(await c.call_tool("get_theory", {"id": "Big O"})))
            r = await c.call_tool("get_theory", {"id": "no-such-card"})
            self.assertTrue(r.is_error)
            self.assertIn("There is no theory card", result_text(r))

    async def test_list_paths(self):
        async with connected(self.url) as c:
            paths = data(await c.call_tool("list_paths", {}))["paths"]
            self.assertTrue(paths)
            known = {p["id"] for p in self.problems}
            for p in paths:
                self.assertEqual((p["total"], 0), (len(p["exercises"]), p["solved"]))
                self.assertEqual(p["exercises"][0]["id"], p["next"]["id"])
                self.assertTrue({e["id"] for e in p["exercises"]} <= known)

    # ---------------------------------------------------------------- the person's own things, still empty
    async def test_nothing_submitted_yet(self):
        async with connected(self.url) as c:
            out = data(await c.call_tool("get_submission", {"id": JAVA}))
            self.assertEqual((0, []), (out["total"], out["submissions"]))
            self.assertIn("No graded submission", out["note"])
            r = await c.call_tool("get_submission", {"id": JAVA, "stamp": "20261204-200948"})
            self.assertTrue(r.is_error)
            self.assertIn("has no submission 20261204-200948", result_text(r))
            for bad in ("2026", "../../x", "20261204-200948\n"):
                self.assertIn("is not a submission stamp", result_text(await c.call_tool("get_submission", {"id": JAVA, "stamp": bad})), bad)
            prog = data(await c.call_tool("my_progress", {}))
            self.assertEqual((len(self.problems), 0, 0, len(self.problems)), (prog["total_exercises"], prog["solved"], prog["attempted"], prog["new"]))
            self.assertEqual("pending", prog["today"]["status"])
            self.assertTrue(prog["today"]["why"])

    # ---------------------------------------------------------------- when the app is not what it should be
    async def test_every_tool_explains_an_app_that_is_not_running(self):
        calls = {"list_exercises": {}, "get_exercise": {"id": JAVA}, "get_hint": {"id": JAVA, "n": 1}, "get_theory": {}, "list_paths": {}, "get_submission": {"id": JAVA},
                 "my_progress": {}}
        self.assertEqual(TOOLS, sorted(calls))
        async with connected(f"http://127.0.0.1:{free_port()}") as c:
            for name, args in calls.items():
                r = await c.call_tool(name, args)
                self.assertTrue(r.is_error, name)
                for want in ("does not answer", "Start the app", "ILAB_URL"):
                    self.assertIn(want, result_text(r), name)

    async def test_an_app_that_is_too_old_or_too_new(self):
        for answer, want in [(lambda m, p: json_answer({"error": "not found"}, 404), "too old"), (lambda m, p: json_answer({"app": "9", "api": 2}), "pip install -U interview-lab-mcp")]:
            stub = Stub(answer)
            self.addCleanup(stub.close)
            async with connected(stub.url) as c:
                for name, args in (("my_progress", {}), ("get_theory", {})):
                    r = await c.call_tool(name, args)
                    self.assertTrue(r.is_error, name)
                    self.assertIn(want, result_text(r))
            self.assertEqual({"/api/version"}, {p for _, p in stub.requests})                # it never went on to read anything else

    async def test_the_check_is_repeated_until_the_app_is_one_it_knows(self):
        """An app that starts late must work from then on: a failed first check is not remembered as a pass, nor as a ban."""
        state = {"up": False}

        def answer(method, path):
            if not state["up"]:
                return json_answer({"error": "starting"}, 503)
            with urllib.request.urlopen(f"{self.url}{path}") as r:                 # once it is up, it is the real app behind it
                return 200, {"Content-Type": "application/json"}, r.read()
        stub = Stub(answer)
        self.addCleanup(stub.close)
        async with connected(stub.url) as c:
            self.assertTrue((await c.call_tool("my_progress", {})).is_error)
            state["up"] = True
            self.assertEqual(len(self.problems), data(await c.call_tool("my_progress", {}))["total_exercises"])


class AfterSubmissionTest(unittest.IsolatedAsyncioTestCase):
    """An app where the person has submitted one Java exercise and one of several files."""

    @classmethod
    def setUpClass(cls):
        cls.srv = RunningServer()
        cls.addClassCleanup(cls.srv.close)
        cls.url = f"http://127.0.0.1:{cls.srv.port}"
        cls.files = {"CircuitBreaker.java": "class CircuitBreaker { int marker = 7; }"}
        assert cls.srv.client.post("/api/grade", {"problem": JAVA, "code": CODE, "lang": "en"})[0] == 200
        status, body = cls.srv.client.post("/api/grade", {"problem": MULTI, "code": json.dumps(cls.files), "lang": "en"})
        assert status == 200, body

    async def test_the_list_and_the_code_of_a_submission(self):
        async with connected(self.url) as c:
            listed = data(await c.call_tool("get_submission", {"id": JAVA}))
            self.assertEqual(1, listed["total"])
            sub = listed["submissions"][0]
            self.assertEqual({"stamp", "at", "state", "score", "max", "passed", "total", "ms"}, set(sub))
            one = data(await c.call_tool("get_submission", {"id": JAVA, "stamp": sub["stamp"]}))["submission"]
            self.assertEqual((CODE, True, sub["stamp"]), (one["code"], one["code_shared"], one["stamp"]))

    async def test_a_submission_of_several_files(self):
        async with connected(self.url) as c:
            stamp = data(await c.call_tool("get_submission", {"id": MULTI}))["submissions"][0]["stamp"]
            one = data(await c.call_tool("get_submission", {"id": MULTI, "stamp": stamp}))["submission"]
            self.assertEqual(self.files, one["files"])
            self.assertNotIn("code", one)

    async def test_the_code_stays_out_with_no_code(self):
        for args, env in [(("--no-code",), None), ((), {"ILAB_MCP_SHARE_CODE": "0"})]:
            async with connected(self.url, *args, env=env) as c:
                stamp = data(await c.call_tool("get_submission", {"id": JAVA}))["submissions"][0]["stamp"]
                r = await c.call_tool("get_submission", {"id": JAVA, "stamp": stamp})
                out = data(r)
                self.assertEqual(False, out["submission"]["code_shared"])
                self.assertIn("--no-code", out["note"])
                self.assertFalse({"code", "files"} & set(keys(out)))
                self.assertNotIn("marker = 42", result_text(r))
                self.assertNotIn("marker", result_text(await c.call_tool("get_submission", {"id": MULTI, "stamp": data(await c.call_tool("get_submission", {"id": MULTI}))["submissions"][0]["stamp"]})))
                self.assertEqual(1, data(await c.call_tool("get_submission", {"id": JAVA}))["total"])              # the results are still there

    async def test_what_was_done_shows_in_the_lists_and_the_progress(self):
        async with connected(self.url) as c:
            listed = data(await c.call_tool("list_exercises", {"state": "attempted", "limit": 100}))
            self.assertEqual({JAVA, MULTI}, {e["id"] for e in listed["exercises"]})
            row = next(e for e in listed["exercises"] if e["id"] == JAVA)
            self.assertEqual(("attempted", 1), (row["state"], row["attempts"]))
            self.assertIsNotNone(row["best"])
            prog = data(await c.call_tool("my_progress", {}))
            self.assertEqual(2, prog["attempted"])
            mods = {m["module"]: m for m in prog["modules"]}
            self.assertEqual(1, mods["coding"]["attempted"])
            self.assertEqual(1, mods["microservices-lab"]["attempted"])
            paths = data(await c.call_tool("list_paths", {}))["paths"]
            self.assertIn("attempted", {e["state"] for p in paths for e in p["exercises"]})

    async def test_the_solution_is_now_open_in_the_app_but_still_not_here(self):
        """The app opens the explained solution after a first submission (spec 0018, D2). Nothing in this server can ask for it, and nothing it returns carries it."""
        status, body = self.srv.client.get(f"/api/problems/{JAVA}/solution")
        self.assertEqual(200, status)
        approach = flat(body["approach"])
        self.assertGreater(len(approach), 80)
        async with connected(self.url) as c:
            texts = [result_text(await c.call_tool("get_exercise", {"id": JAVA})), result_text(await c.call_tool("get_submission", {"id": JAVA})),
                     result_text(await c.call_tool("my_progress", {})), result_text(await c.call_tool("list_paths", {}))]
            texts += [result_text(await c.call_tool("get_hint", {"id": JAVA, "n": n})) for n in (1, 2, 3)]
        self.assertEqual(7, len(texts))
        for text in texts:
            self.assertNotIn(approach[:80], text)


class DescriptionTest(unittest.IsolatedAsyncioTestCase):
    """What a tool announces about itself must not depend on the Python that runs the server: 3.13 removes the indentation of a docstring when it compiles the file, 3.11 and 3.12
    keep it, and the SDK reads `__doc__` as it finds it. The golden files were written on one Python and CI runs three, so the words are cleaned in one place."""

    @staticmethod
    def indented_the_way_older_pythons_keep_it():
        def f() -> int:
            return 1
        f.__doc__ = "First line.\n        Second line, as Python before 3.13 leaves it.\n\n        Third.\n        "
        return f

    def test_describe_cleans_the_indentation(self):
        from interview_lab_mcp import server
        f = self.indented_the_way_older_pythons_keep_it()
        self.assertEqual("First line.\nSecond line, as Python before 3.13 leaves it.\n\nThird.", server.describe(f))
        f.__doc__ = None
        self.assertEqual("", server.describe(f))

    async def test_a_registered_tool_announces_the_cleaned_description(self):
        """The whole way, through the SDK, with a docstring indented as 3.11 and 3.12 leave it: so the test means the same on every Python, this one included."""
        from interview_lab_mcp import server
        from mcp.client import Client
        from mcp.server import MCPServer
        srv = MCPServer("t")
        server.read_only_tool(srv, "A tool")(self.indented_the_way_older_pythons_keep_it())
        async with Client(srv) as c:
            tools = (await c.list_tools()).tools
        self.assertEqual(["First line.\nSecond line, as Python before 3.13 leaves it.\n\nThird."], [t.description for t in tools])
        self.assertEqual([True], [t.annotations.read_only_hint for t in tools])

    async def test_no_tool_of_this_server_announces_an_indented_line(self):
        async with in_process("http://127.0.0.1:9") as c:                      # nothing listens there: listing the tools does not ask the app anything
            tools = (await c.list_tools()).tools
        self.assertEqual(7, len(tools))
        for t in tools:
            with self.subTest(t.name):
                self.assertFalse([l for l in t.description.split("\n")[1:] if l[:1] in (" ", "\t")])
                self.assertEqual(t.description, t.description.strip())


if __name__ == "__main__":
    unittest.main()
