"""The command (spec 0018, D7): settings from the environment, `--check`, `--version`, and what it says when it cannot start. Standard library only."""
import io
import os
import subprocess
import sys
import unittest
from pathlib import Path
from unittest import mock

from interview_lab_mcp import __main__ as cli
from interview_lab_mcp import __version__, client
from tests.mcp import INSTALLED, PYTHON_PATH, SRC
from tests.mcp.stubs import Stub, free_port, json_answer


def app_answers(version=None):
    def answer(method, path):
        if path == "/api/version":
            return json_answer(version or {"app": "1.2.0", "api": 1})
        if path == "/api/problems":
            return json_answer([{"id": "001-seat-lookup"}, {"id": "002-first-non-repeating-char"}])
        if path == "/api/progress":
            return json_answer({"exercises": {}, "solved": 1, "attempted": 2})
        return json_answer({"error": "not found"}, 404)
    return answer


def run(*args, url=None, env=None):
    full = {"PATH": os.environ.get("PATH", ""), "PYTHONPATH": PYTHON_PATH, **({"ILAB_URL": url} if url else {}), **(env or {})}
    return subprocess.run([sys.executable, "-m", "interview_lab_mcp", *args], env=full, capture_output=True, text=True, timeout=60, stdin=subprocess.DEVNULL)


class WhichPackageTest(unittest.TestCase):
    """The source tree by default, the installed package with ILAB_MCP_INSTALLED=1 (CI runs the suite that way on the wheel it has just built): a run that silently used
    the other one would prove nothing about it, so this says which one every other test of the directory is looking at."""

    def where(self, code, **kwargs):
        full = {"PATH": os.environ.get("PATH", ""), "PYTHONPATH": PYTHON_PATH}
        out = subprocess.run([sys.executable, "-c", code], env=full, capture_output=True, text=True, timeout=60, stdin=subprocess.DEVNULL, **kwargs)
        self.assertEqual(0, out.returncode, out.stderr)
        return Path(out.stdout.strip()).resolve()

    def test_the_package_under_test_is_the_one_we_mean(self):
        import interview_lab_mcp
        for where in (Path(interview_lab_mcp.__file__).resolve(), self.where("import interview_lab_mcp; print(interview_lab_mcp.__file__)")):
            with self.subTest(where=str(where)):
                self.assertEqual(not INSTALLED, SRC.resolve() in where.parents)


class SettingsTest(unittest.TestCase):
    def test_defaults_and_overrides(self):
        self.assertEqual(("http://127.0.0.1:8765", 10.0), cli.settings({}))
        self.assertEqual(("http://localhost:9000", 2.5), cli.settings({"ILAB_URL": "http://localhost:9000/", "ILAB_MCP_TIMEOUT": "2.5"}))
        self.assertEqual(("http://127.0.0.1:8765", 10.0), cli.settings({"ILAB_URL": "", "ILAB_MCP_TIMEOUT": "  "}))

    def test_what_cannot_be_used_says_why(self):
        for env, why in [({"ILAB_URL": "http://example.com"}, "this computer"), ({"ILAB_URL": "https://127.0.0.1"}, "http://"), ({"ILAB_MCP_TIMEOUT": "soon"}, "number of seconds"),
                         ({"ILAB_MCP_TIMEOUT": "0"}, "between"), ({"ILAB_MCP_TIMEOUT": "5000"}, "between")]:
            with self.assertRaises(ValueError, msg=str(env)) as cm:
                cli.settings(env)
            self.assertIn(why, str(cm.exception))

    def test_sharing_the_code_is_on_unless_switched_off(self):
        for value, want in [(None, True), ("", True), ("1", True), ("yes", True), ("0", False), ("false", False), ("No", False), ("off", False)]:
            env = {} if value is None else {"ILAB_MCP_SHARE_CODE": value}
            with mock.patch.dict(os.environ, env, clear=False):
                if value is None:
                    os.environ.pop("ILAB_MCP_SHARE_CODE", None)
                self.assertEqual(want, cli._env_bool("ILAB_MCP_SHARE_CODE"), value)


class CheckTest(unittest.TestCase):
    def check(self, answer, share=True):
        stub = Stub(answer)
        self.addCleanup(stub.close)
        out = io.StringIO()
        code = cli.check(client.AppClient(stub.url), share, out)
        return code, out.getvalue()

    def test_an_app_that_answers(self):
        code, text = self.check(app_answers())
        self.assertEqual(0, code)
        for want in (f"interview-lab-mcp {__version__}", "Interview Lab 1.2.0 (api 1)", "exercises: 2", "solved: 1", "tried: 2", "shared with the assistant", "--no-code", "OK"):
            self.assertIn(want, text)

    def test_the_code_line_follows_the_switch(self):
        self.assertIn("NOT shared", self.check(app_answers(), share=False)[1])

    def test_an_app_that_does_not_answer_or_is_too_new_or_too_old(self):
        out = io.StringIO()
        self.assertEqual(1, cli.check(client.AppClient(f"http://127.0.0.1:{free_port()}"), True, out))
        self.assertIn("NOT READY", out.getvalue())
        self.assertNotIn("OK", out.getvalue().splitlines())                    # the last line, the good news, is only for an app that answers
        code, text = self.check(app_answers({"app": "9.0.0", "api": 2}))
        self.assertEqual(1, code)
        self.assertIn("pip install -U", text)
        code, text = self.check(lambda m, p: json_answer({"error": "not found"}, 404))
        self.assertEqual(1, code)
        self.assertIn("too old", text)


class CommandTest(unittest.TestCase):
    def test_version(self):
        r = run("--version")
        self.assertEqual((0, f"interview-lab-mcp {__version__}\n", ""), (r.returncode, r.stdout, r.stderr))

    def test_check_against_an_app(self):
        stub = Stub(app_answers())
        self.addCleanup(stub.close)
        r = run("--check", url=stub.url)
        self.assertEqual(0, r.returncode, r.stdout + r.stderr)
        self.assertIn("OK", r.stdout)
        r = run("--check", "--no-code", url=stub.url)
        self.assertIn("NOT shared", r.stdout)
        r = run("--check", url=stub.url, env={"ILAB_MCP_SHARE_CODE": "0"})
        self.assertIn("NOT shared", r.stdout)
        self.assertEqual({("GET", "/api/version"), ("GET", "/api/problems"), ("GET", "/api/progress")}, set(stub.requests))

    def test_check_when_the_app_is_not_there(self):
        r = run("--check", url=f"http://127.0.0.1:{free_port()}")
        self.assertEqual(1, r.returncode)
        self.assertIn("NOT READY", r.stdout)

    def test_a_url_that_is_refused_stops_the_command_before_anything_else(self):
        for args in ([], ["--check"]):
            r = run(*args, url="http://example.com")
            self.assertEqual((2, ""), (r.returncode, r.stdout), args)
            self.assertIn("this computer", r.stderr)
        r = run("--check", url="http://127.0.0.1:8765", env={"ILAB_MCP_TIMEOUT": "never"})
        self.assertEqual(2, r.returncode)
        self.assertIn("ILAB_MCP_TIMEOUT", r.stderr)

    def test_help_names_the_settings(self):
        r = run("--help")
        self.assertEqual(0, r.returncode)
        for want in ("ILAB_URL", "ILAB_MCP_TIMEOUT", "ILAB_MCP_SHARE_CODE", "--check", "--no-code"):
            self.assertIn(want, r.stdout)


if __name__ == "__main__":
    unittest.main()
