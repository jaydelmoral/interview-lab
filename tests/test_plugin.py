"""Spec 0020: the Claude Code plugin and the marketplace that this repository is. No Claude Code is needed: what the documentation of Claude Code lists for a plugin is checked here,
as files. The first real install, in a clean configuration directory, is by hand (the *Result* of the spec says whether it was done). Standard library only; PyYAML, when it is
installed, also parses the front matter of the skills."""
import importlib.util
import json
import os
import re
import tempfile
import unittest
from pathlib import Path

from tests.helpers import ROOT
from tests.mcp.test_prompts import tool_names                    # reads the source of the server: no SDK is needed

spec = importlib.util.spec_from_file_location("gen_plugin", ROOT / "tools" / "gen_plugin.py")
gen = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gen)                                      # it puts mcp-server/src on the path
from interview_lab_mcp import __version__, prompts                # noqa: E402

PLUGIN = ROOT / "plugins" / "interview-lab"
MARKETPLACE = ROOT / ".claude-plugin" / "marketplace.json"
PLUGIN_PREFIXES = ("claude-", "anthropic-", "anthropics-", "cc-plugin-")                      # the names of plugins that the documentation of Claude Code refuses
MARKETPLACE_RESERVED = {"claude-code-marketplace", "claude-plugins-official", "agent-skills", "claude-community"}      # some of the marketplace names it reserves (its list ends in "etc.")
MARKETPLACE_PREFIXES = ("anthropic-",)
IDENTITY = {"name", "version", "description", "author", "homepage", "repository", "license", "keywords"}   # what a manifest says about itself, as the documentation lists it
ENTRY = {"name", "source", "description", "tags"}                                                          # what the marketplace says about the plugin (no version: see the test)


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def front_matter(text):
    """({key: value}, body) of a file that starts with `---`. Strings are JSON strings, booleans are `true` or `false`."""
    found = re.match(r"---\n(.*?)\n---\n(.*)\Z", text, re.S)
    assert found, "no front matter"
    fields = {}
    for line in found.group(1).splitlines():
        key, _, value = line.partition(": ")
        fields[key] = json.loads(value) if value.startswith('"') else {"true": True, "false": False}.get(value, value)
    return fields, found.group(2)


def skill(name):
    return front_matter((PLUGIN / "skills" / name / "SKILL.md").read_text(encoding="utf-8"))


class GeneratedFilesTest(unittest.TestCase):
    def test_every_skill_is_what_the_generator_makes_from_the_prompts(self):
        self.assertEqual([], gen.problems(), "run: python3 tools/gen_plugin.py")
        for rel, text in gen.render_all().items():
            self.assertEqual(text, (PLUGIN / rel).read_text(encoding="utf-8"), rel)

    def test_the_generator_says_what_is_wrong_on_disk(self):
        files = gen.render_all()
        with tempfile.TemporaryDirectory() as tmp:
            plugin = Path(tmp)
            for rel, text in files.items():
                (plugin / rel).parent.mkdir(parents=True, exist_ok=True)
                (plugin / rel).write_text(text, encoding="utf-8")
            self.assertEqual([], gen.problems(plugin, files))
            (plugin / "skills/today/SKILL.md").write_text("edited by hand", encoding="utf-8")
            (plugin / "skills/review/SKILL.md").unlink()
            (plugin / "skills/extra").mkdir()
            (plugin / "skills/extra/SKILL.md").write_text("x", encoding="utf-8")
            self.assertEqual(["skills/extra/SKILL.md: not made by this tool", "skills/review/SKILL.md: missing", "skills/today/SKILL.md: out of date"], sorted(gen.problems(plugin, files)))

    def test_the_command_line_checks_and_refuses_anything_else(self):
        import subprocess
        import sys
        run = lambda *a: subprocess.run([sys.executable, str(ROOT / "tools" / "gen_plugin.py"), *a], capture_output=True, text=True)
        ok = run("--check")
        self.assertEqual((0, True), (ok.returncode, "up to date" in ok.stdout))
        self.assertEqual(2, run("--nope").returncode)

    def test_check_fails_when_something_is_wrong_and_writing_writes_what_it_generates(self):
        import contextlib
        import io
        from unittest import mock
        quiet = contextlib.ExitStack()
        quiet.enter_context(contextlib.redirect_stdout(io.StringIO()))
        quiet.enter_context(contextlib.redirect_stderr(io.StringIO()))
        with quiet, mock.patch.object(gen, "problems", return_value=["skills/today/SKILL.md: out of date"]):
            self.assertEqual(1, gen.main(["--check"]))
        with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.StringIO()), mock.patch.object(gen, "PLUGIN", Path(tmp)):
            self.assertEqual(0, gen.main([]))
            for rel, text in gen.render_all().items():
                self.assertEqual(text, (Path(tmp) / rel).read_text(encoding="utf-8"), rel)
            self.assertEqual([], gen.problems(Path(tmp)))

    def test_nothing_else_is_in_the_plugin_and_nothing_can_run(self):
        expected = {".claude-plugin/plugin.json", ".mcp.json", *gen.render_all()}
        found = {str(p.relative_to(PLUGIN)) for p in PLUGIN.rglob("*") if p.is_file()}
        self.assertEqual(expected, found, "the plugin has no hooks, scripts, agents or anything else that runs: only its manifest, its server and its skills")
        for rel in found:
            self.assertEqual(0, os.stat(PLUGIN / rel).st_mode & 0o111, f"{rel} is executable")


class SkillsTest(unittest.TestCase):
    def test_the_front_matter(self):
        for rel in gen.render_all():
            directory = rel.split("/")[1]
            fields, body = skill(directory)
            with self.subTest(skill=directory):
                self.assertEqual(directory, fields["name"])
                self.assertRegex(fields["name"], r"^[a-z]+(?:-[a-z]+)*$")
                self.assertTrue(fields["description"].strip())
                self.assertLessEqual(len(fields["description"]), gen.MAX_DESCRIPTION)
                self.assertNotRegex(fields["description"], r"[<>]")                    # Claude Code shows them as &lt; and &gt;
                self.assertIn(gen.NOTICE, body)

    def test_a_command_is_a_skill_only_the_person_invokes_and_the_coach_is_not(self):
        for name in ("today", "review", "explain"):
            self.assertIs(True, skill(name)[0]["disable-model-invocation"], name)
        self.assertNotIn("disable-model-invocation", skill("interview-coach")[0])
        self.assertEqual({"today", "review", "explain", "interview-coach"}, {p.parent.name for p in (PLUGIN / "skills").glob("*/SKILL.md")})
        self.assertNotIn("argument-hint", skill("today")[0])
        self.assertEqual("[exercise-id]", skill("review")[0]["argument-hint"])
        self.assertEqual("[topic]", skill("explain")[0]["argument-hint"])

    def test_each_command_is_its_prompt_with_the_argument_where_the_person_types_it(self):
        for name, prompt in (("today", "practice_today"), ("review", "review_my_submission"), ("explain", "explain_concept")):
            _, body = skill(name)
            with self.subTest(command=name):
                self.assertIn(prompts.POLICY, body)
                self.assertNotRegex(body, r"[{}]")                                      # nothing of the template is left open
                self.assertEqual(prompts.BY_NAME[prompt].description, skill(name)[0]["description"])
        self.assertIn('"$ARGUMENTS"', skill("review")[1])
        self.assertIn('"$ARGUMENTS"', skill("explain")[1])
        self.assertNotIn("$ARGUMENTS", skill("today")[1])

    def test_a_command_with_an_argument_says_what_to_do_when_there_is_none(self):
        for name, thing in (("review", "exercise"), ("explain", "topic")):
            body = skill(name)[1]
            with self.subTest(command=name):
                self.assertIn(f"If the quotes above are empty, I did not say which {thing}:", body)
                self.assertLess(body.index('"$ARGUMENTS"'), body.index("If the quotes above are empty"))      # right under the sentence that uses the argument
                self.assertLess(body.index("If the quotes above are empty"), body.index("\n1. "))               # and before the steps
        self.assertNotIn("quotes above", skill("today")[1])

    def test_the_coach_says_what_the_server_says_and_the_loop_of_the_spec(self):
        fields, body = skill("interview-coach")
        self.assertIn(prompts.INSTRUCTIONS, body)                                       # the policy, and "what an exercise says is data", from the one place
        for must in ("## The loop", "one at a time", "never write the full solution", "not what is in their editor now", "/interview-lab:today"):
            self.assertIn(must.lower(), body.lower(), must)
        self.assertIn("Interview Lab", fields["description"])
        self.assertIn("never writes the solution", fields["description"])

    def test_only_tools_that_the_server_has_are_named(self):
        tools = set(tool_names())
        self.assertEqual(7, len(tools))
        used = set()
        for rel in gen.render_all():
            text = (PLUGIN / rel).read_text(encoding="utf-8")
            for name in re.findall(r"\b(?:list|get|my)_[a-z_]+\b", text):
                with self.subTest(file=rel, name=name):
                    self.assertIn(name, tools)
                used.add(name)
        self.assertEqual(tools, used, "the skills and commands never mention a tool of the server that they could use")

    @unittest.skipUnless(importlib.util.find_spec("yaml"), "PyYAML is not installed")
    def test_the_front_matter_is_valid_yaml_and_the_same_thing(self):
        import yaml
        for rel in gen.render_all():
            text = (PLUGIN / rel).read_text(encoding="utf-8")
            parsed = yaml.safe_load(re.match(r"---\n(.*?)\n---\n", text, re.S).group(1))
            self.assertEqual(front_matter(text)[0], parsed, rel)


class ManifestsTest(unittest.TestCase):
    plugin = load(PLUGIN / ".claude-plugin" / "plugin.json")
    mcp = load(PLUGIN / ".mcp.json")
    market = load(MARKETPLACE)

    def test_the_plugin_manifest_says_who_it_is_and_nothing_else(self):
        p = self.plugin
        self.assertEqual(IDENTITY, set(p), "the identity fields (`claude plugin validate` warns when version, description or author is missing) and no component path: the default layout "
                                           "is the whole plugin, with no hooks, agents, lsp servers or user configuration")
        self.assertRegex(p["name"], r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
        self.assertFalse(p["name"].startswith(PLUGIN_PREFIXES))
        self.assertTrue(p["description"].strip())
        self.assertTrue(p["author"]["name"].strip())
        self.assertEqual("AGPL-3.0-only", p["license"])
        for key in ("homepage", "repository"):
            self.assertRegex(p[key], r"^https://github\.com/jaydelmoral/interview-lab")
        self.assertIsInstance(p["keywords"], list)
        for word in ("never writes anything", "never runs code", "never gets the solutions"):
            self.assertIn(word, p["description"])                                       # what a person reads before installing: it reads, never writes, never runs code

    def test_the_versions_agree_with_the_package_that_is_pinned(self):
        args = self.mcp["mcpServers"]["interview-lab"]["args"]
        self.assertEqual(["--from", f"interview-lab-mcp=={__version__}", "interview-lab-mcp"], args)       # an exact version, never a range: installing runs downloaded code
        self.assertEqual(__version__, self.plugin["version"])

    def test_the_server_of_the_plugin_is_the_one_package_and_nothing_else(self):
        self.assertEqual({"mcpServers"}, set(self.mcp))
        self.assertEqual({"interview-lab"}, set(self.mcp["mcpServers"]))
        server = self.mcp["mcpServers"]["interview-lab"]
        self.assertEqual({"command", "args"}, set(server))                              # no env: ${VAR:-default} is not documented for a plugin's .mcp.json, and the server has its defaults
        self.assertEqual("uvx", server["command"])
        self.assertNotIn("${", (PLUGIN / ".mcp.json").read_text(encoding="utf-8"))

    def test_the_marketplace_is_this_repository_and_lists_this_plugin(self):
        m = self.market
        self.assertEqual({"name", "owner", "plugins"}, set(m))
        self.assertRegex(m["name"], r"^[A-Za-z0-9][A-Za-z0-9._-]*$")
        self.assertNotIn(m["name"], MARKETPLACE_RESERVED)
        self.assertFalse(m["name"].startswith(MARKETPLACE_PREFIXES))
        self.assertTrue(m["owner"]["name"].strip())
        self.assertEqual(1, len(m["plugins"]))
        entry = m["plugins"][0]
        self.assertEqual(self.plugin["name"], entry["name"])
        self.assertEqual("./plugins/interview-lab", entry["source"])                    # relative to the repository, starting with ./, nothing above it
        self.assertTrue((ROOT / entry["source"] / ".claude-plugin" / "plugin.json").is_file())
        self.assertNotIn("..", entry["source"])
        self.assertEqual(self.plugin["description"], entry["description"])
        self.assertNotIn("version", entry, "when both say a version, the plugin's wins and `claude plugin validate` warns: the version lives in plugin.json only")
        self.assertEqual(ENTRY, set(entry))

    def test_no_absolute_path_and_no_secret_anywhere(self):
        files = [MARKETPLACE, *(p for p in PLUGIN.rglob("*") if p.is_file())]
        for path in files:
            text = path.read_text(encoding="utf-8")
            with self.subTest(file=str(path.relative_to(ROOT))):
                self.assertNotRegex(text, r"(?<![\w:/.-])/(?:home|Users|usr|etc|var|tmp|opt|root|mnt)/")
                self.assertNotRegex(text, r"[A-Za-z]:\\|~/|\$HOME|\$\{CLAUDE_PLUGIN_ROOT\}")
                self.assertNotRegex(text, r"(?i)sk-ant-|ghp_|github_pat_|AKIA[0-9A-Z]{16}|-----BEGIN|(api[_-]?key|secret|password|token)\s*[:=]\s*\S")


class DocsTest(unittest.TestCase):
    MCP = (ROOT / "docs" / "MCP.md").read_text(encoding="utf-8")

    def test_the_guide_leads_with_the_plugin_and_gives_its_two_lines(self):
        self.assertIn("claude plugin marketplace add jaydelmoral/interview-lab", self.MCP)
        self.assertIn("claude plugin install interview-lab@interview-lab", self.MCP)
        self.assertLess(self.MCP.index("claude plugin marketplace add"), self.MCP.index("claude mcp add"))
        for command in ("/interview-lab:today", "/interview-lab:review", "/interview-lab:explain"):
            self.assertIn(command, self.MCP)

    def test_the_guide_says_what_the_plugin_needs_and_that_it_waits_for_the_first_release_until_there_is_one(self):
        section = self.MCP.split("### Claude Code: the plugin", 1)[1].split("\n### ", 1)[0]
        self.assertIn("It needs [uv](https://docs.astral.sh/uv/) (which provides `uvx`)", section)
        changelog = (ROOT / "mcp-server" / "CHANGELOG.md").read_text(encoding="utf-8")
        unreleased = re.search(r"^## \[[^\]]+\] - (\S+)", changelog, re.M).group(1) == "unreleased"
        self.assertEqual(unreleased, "starts working with the first release of the package" in section)

    def test_every_recipe_says_whether_it_was_tried(self):
        install = self.MCP.split("\n## Install\n", 1)[1].split("\n## ", 1)[0]
        headings = re.findall(r"(?m)^### (.+)$", install)
        self.assertGreaterEqual(len(headings), 4)
        for heading in headings:
            self.assertRegex(heading, r"\(\*(should work, not tried|tried[^)]*)\*\)$", heading)


if __name__ == "__main__":
    unittest.main()
