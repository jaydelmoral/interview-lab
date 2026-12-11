"""Spec 0019: the release workflow of the MCP package is read, as text, for the properties that keep a release safe: who may publish, after what, with which permissions, and with
what pinned. A workflow cannot be run in a test, but what it says can be held to a rule, and these rules are the ones a careless edit would break without anyone noticing until a
release (or worse, a compromised dependency) went out.

Standard library only; when PyYAML is installed (the CI job that publishes has it, locked) the files are also parsed as YAML and compared with what the text reading saw."""
import importlib.util
import re
import unittest

from tests.helpers import ROOT

WORKFLOWS = ROOT / ".github" / "workflows"
TEXT = (WORKFLOWS / "release-mcp.yml").read_text(encoding="utf-8")
APP_RELEASE = (WORKFLOWS / "release.yml").read_text(encoding="utf-8")
DEPENDABOT = (ROOT / ".github" / "dependabot.yml").read_text(encoding="utf-8")
PACKAGE = ROOT / "mcp-server"
PUBLISH = ("publish-testpypi", "publish-pypi", "publish-registry")


def jobs(text):
    """{job id: its block of text}. The workflow is ours and indents with two spaces: a job starts at `  name:` under `jobs:`."""
    body = text.split("\njobs:\n", 1)[1]
    parts = re.split(r"(?m)^  ([a-z][a-z0-9-]*):[ \t]*$", body)
    return dict(zip(parts[1::2], parts[2::2]))


def permissions(block):
    found = re.search(r"(?m)^    permissions:\n((?:      [^\n]+\n)+)", block)
    return dict(re.findall(r"(?m)^      ([a-z-]+): (\w+)", found.group(1))) if found else None


def uses(text):
    """[(reference, trailing comment)] of every `uses:` line."""
    return re.findall(r"(?m)^\s*(?:-\s+)?uses:\s*(\S+)[ \t]*(?:#[ \t]*(.*))?$", text)


JOBS = jobs(TEXT)
ON = TEXT.split("\non:\n", 1)[1].split("\npermissions:", 1)[0]


class TriggersTest(unittest.TestCase):
    def test_the_package_has_tags_of_its_own_and_the_apps_workflow_never_sees_them(self):
        mine = re.findall(r'tags: \["([^"]+)"\]', ON)
        theirs = re.findall(r'tags: \["([^"]+)"\]', APP_RELEASE)
        self.assertEqual(["mcp-v[0-9]+.[0-9]+.[0-9]+*"], mine)
        self.assertEqual(1, len(theirs))
        self.assertTrue(theirs[0].startswith("v["), "the app's tags start with v, a tag called mcp-v... cannot match them")
        self.assertFalse(mine[0].startswith(("v", "*")), "and the package's pattern must not be able to match a tag of the app")

    def test_a_pull_request_runs_the_checks_when_the_package_changes_and_never_with_its_secrets(self):
        self.assertRegex(ON, r"(?m)^  pull_request:\n    paths:\n(?:      - \"[^\"]+\"\n)+")
        self.assertIn('"mcp-server/**"', ON)
        self.assertIn('".github/workflows/release-mcp.yml"', ON)
        self.assertNotIn("pull_request_target", TEXT)        # that one runs with the repository's secrets and write access on code from a fork

    def test_the_rehearsal_is_manual_and_the_default_is_to_publish_nothing(self):
        self.assertIn("workflow_dispatch:", ON)
        self.assertIn("options: [none, testpypi]", ON)
        self.assertIn("default: none", ON)
        self.assertRegex(ON, r"schedule:\n    - cron: \"[^\"]+\"")


class PermissionsTest(unittest.TestCase):
    def test_nothing_is_granted_by_default(self):
        self.assertRegex(TEXT, r"(?m)^permissions: \{\}")

    def test_every_job_asks_for_its_own_and_only_the_publishing_ones_get_an_identity(self):
        self.assertEqual({"checks", *PUBLISH}, set(JOBS))
        for name, block in JOBS.items():
            with self.subTest(job=name):
                self.assertIsNotNone(permissions(block), "a job without `permissions:` inherits what the workflow grants, and the next edit could widen it")
        with_identity = {n for n, b in JOBS.items() if permissions(b).get("id-token") == "write"}
        self.assertEqual(set(PUBLISH), with_identity)
        for name, block in JOBS.items():
            writes = {k for k, v in permissions(block).items() if v == "write"}
            self.assertLessEqual(writes, {"id-token"}, f"{name} can write something that is not its identity")
        self.assertEqual({"contents": "read"}, permissions(JOBS["checks"]))       # the job that runs code of the repository and its dependencies has no identity to steal

    def test_there_is_no_secret_and_no_way_to_write_the_repository(self):
        for forbidden in ("secrets.", "contents: write", "password:", "PYPI_API_TOKEN", "pull-requests: write"):
            self.assertNotIn(forbidden, TEXT)

    def test_a_checkout_keeps_no_credentials_behind(self):
        checkouts = len(re.findall(r"uses: actions/checkout@", TEXT))
        self.assertGreaterEqual(checkouts, 2)
        self.assertEqual(checkouts, len(re.findall(r"uses: actions/checkout@v\d+\n\s+with:\n\s+persist-credentials: false", TEXT)))


class PublishingTest(unittest.TestCase):
    def test_the_upload_to_pypi_waits_for_the_owner_in_its_environment(self):
        for name, env, url in (("publish-pypi", "pypi", "https://pypi.org/p/interview-lab-mcp"), ("publish-testpypi", "testpypi", "https://test.pypi.org/p/interview-lab-mcp")):
            with self.subTest(job=name):
                found = re.search(r"(?m)^    environment:\n      name: (\S+)\n      url: (\S+)$", JOBS[name])
                self.assertIsNotNone(found, f"{name} has no environment: its protection rules (the owner's approval) would not apply")
                self.assertEqual((env, url), found.groups())

    def test_the_order_of_the_jobs(self):
        self.assertRegex(JOBS["publish-pypi"], r"(?m)^    needs: \[checks\]$")
        self.assertRegex(JOBS["publish-testpypi"], r"(?m)^    needs: \[checks\]$")
        self.assertRegex(JOBS["publish-registry"], r"(?m)^    needs: \[publish-pypi\]$")      # the registry reads the README that PyPI serves: PyPI first
        self.assertNotRegex(JOBS["checks"], r"(?m)^    needs:")

    def test_a_release_needs_a_pushed_tag_and_the_rehearsal_a_manual_run(self):
        release = "if: github.event_name == 'push' && startsWith(github.ref, 'refs/tags/mcp-v')"
        self.assertIn(release, JOBS["publish-pypi"])
        self.assertIn(release, JOBS["publish-registry"])
        self.assertIn("if: github.event_name == 'workflow_dispatch' && inputs.target == 'testpypi'", JOBS["publish-testpypi"])
        self.assertNotRegex(JOBS["checks"], r"(?m)^    if:")                                  # the checks run on every trigger: that is the point

    def test_the_jobs_that_upload_only_move_files(self):
        for name in ("publish-testpypi", "publish-pypi"):
            with self.subTest(job=name):
                block = JOBS[name]
                self.assertNotIn("run:", block)                                               # no code of the repository and no installation runs next to the identity
                self.assertNotIn("actions/checkout", block)
                self.assertEqual(["actions/download-artifact", "pypa/gh-action-pypi-publish"], [ref.split("@")[0] for ref, _ in uses(block)])

    def test_only_the_rehearsal_uses_the_test_index_and_skips_what_is_there(self):
        self.assertIn("repository-url: https://test.pypi.org/legacy/", JOBS["publish-testpypi"])
        self.assertIn("skip-existing: true", JOBS["publish-testpypi"])
        self.assertNotIn("repository-url", JOBS["publish-pypi"])
        self.assertNotIn("skip-existing", JOBS["publish-pypi"])                              # a second upload of the real index must fail loudly

    def test_what_is_published_is_what_the_checks_built(self):
        self.assertIn("name: mcp-dist", JOBS["checks"])
        self.assertIn("if-no-files-found: error", JOBS["checks"])
        for name in ("publish-testpypi", "publish-pypi"):
            self.assertIn("name: mcp-dist", JOBS[name])


class SupplyChainTest(unittest.TestCase):
    def test_actions_of_github_are_pinned_to_a_major_version_and_any_other_to_a_commit(self):
        found = uses(TEXT)
        self.assertGreaterEqual(len(found), 8)
        for ref, comment in found:
            with self.subTest(uses=ref):
                if ref.startswith("actions/"):
                    self.assertRegex(ref, r"^actions/[a-z-]+@v\d+$")
                else:
                    self.assertRegex(ref, r"^[\w.-]+/[\w./-]+@[0-9a-f]{40}$")              # a tag can be moved; a commit cannot
                    self.assertRegex(comment or "", r"^v\d+\.\d+\.\d+", "the version that commit is must be written next to it, or no one can review a bump")

    def test_the_registry_publisher_is_pinned_and_verified_before_it_is_ever_run(self):
        block = JOBS["publish-registry"]
        self.assertRegex(block, r"(?m)^      MCP_PUBLISHER_VERSION: v\d+\.\d+\.\d+\b")
        code = re.sub(r"(?m)^\s*#.*$|[ \t]+#.*$", "", block)                                  # what the shell and the runner read, not what a comment says
        self.assertNotRegex(code, r"releases/latest|MCP_PUBLISHER_VERSION:\s*latest|@latest")   # "the latest" changes under our feet: the registry's own documentation says not to
        verify, extract, first_use = block.index("cosign verify-blob"), block.index("tar xzf"), block.index('mcp-publisher" validate')
        self.assertLess(verify, extract)
        self.assertLess(extract, first_use)
        self.assertIn('--certificate-identity "https://github.com/modelcontextprotocol/registry/.github/workflows/release.yml@refs/tags/${MCP_PUBLISHER_VERSION}"', block)
        self.assertIn('--certificate-oidc-issuer "https://token.actions.githubusercontent.com"', block)
        self.assertIn("login github-oidc", block)                                           # no token is stored: the workflow proves who it is
        self.assertNotRegex(TEXT, r"\|\s*(ba)?sh\b")                                        # nothing downloaded is ever piped into a shell

    def test_the_checks_install_only_what_is_locked_and_audit_it(self):
        block = JOBS["checks"]
        for line in re.findall(r"pip install ([^\n]+)", block):
            if "requirements" in line:
                self.assertIn("--require-hashes", line)
        self.assertIn("pip-audit --require-hashes --disable-pip -r mcp-server/requirements-ci.txt", block)
        self.assertIn("python3 -m build --no-isolation", block)                              # the locked hatchling builds it, not one that pip fetched without hashes
        self.assertIn("twine check --strict", block)
        self.assertIn("tools/mcp_package_checks.py dist dist", block)
        self.assertIn("tools/mcp_package_checks.py server-json", block)

    def test_the_tests_run_against_the_built_wheel_in_an_environment_without_the_toolchain(self):
        block = JOBS["checks"]
        self.assertIn('python3 -m venv "$RUNNER_TEMP/clean"', block)
        self.assertIn('"$RUNNER_TEMP/clean/bin/python" -m pip install dist/*.whl', block)
        self.assertRegex(block, r'ILAB_MCP_REQUIRED=1 ILAB_MCP_INSTALLED=1 "\$RUNNER_TEMP/clean/bin/python" -m unittest discover -s tests/mcp -t \. -v')

    def test_a_tag_must_be_the_version_of_the_code_and_have_dated_notes(self):
        block = JOBS["checks"]
        self.assertIn('if [ "$GITHUB_REF_TYPE" = "tag" ]; then', block)
        self.assertIn('tools/release_notes.py --package mcp-server "${GITHUB_REF_NAME#mcp-v}"', block)
        self.assertIn("tools/release_notes.py --package mcp-server --check", block)

    def test_a_workflow_expression_is_never_pasted_into_a_shell_line(self):
        """`${{ github.ref_name }}` inside `run:` is text substituted before the shell reads it: a tag name can carry shell syntax. The shell's own variables are safe."""
        for name, block in JOBS.items():
            for run in re.findall(r"(?ms)^\s+run:\s*(?:\|\n)?(.*?)(?=^\s+- |\Z)", block):
                with self.subTest(job=name):
                    self.assertNotIn("${{", run)


class DependabotTest(unittest.TestCase):
    def test_the_package_and_the_workflows_are_watched(self):
        self.assertRegex(DEPENDABOT, r'package-ecosystem: "pip"\n    directory: "/mcp-server"\n    schedule:\n      interval: "weekly"')
        self.assertRegex(DEPENDABOT, r'package-ecosystem: "github-actions"\n    directory: "/"\n    schedule:\n      interval: "weekly"')
        self.assertEqual(2, DEPENDABOT.count("package-ecosystem:"))


class LockTest(unittest.TestCase):
    LOCK = (PACKAGE / "requirements-ci.txt").read_text(encoding="utf-8")
    SOURCE = (PACKAGE / "requirements-ci.in").read_text(encoding="utf-8")

    @staticmethod
    def norm(name):
        return re.sub(r"[-_.]+", "-", name).lower()

    def locked(self):
        found = {}
        for m in re.finditer(r"(?m)^([A-Za-z0-9_.-]+)==(\S+) \\\n((?:    --hash=sha256:[0-9a-f]{64}(?: \\)?\n)+)", self.LOCK):
            found[self.norm(m.group(1))] = (m.group(2), re.findall(r"sha256:([0-9a-f]{64})", m.group(3)))
        return found

    def test_every_package_of_the_lock_has_its_hashes(self):
        pinned = re.findall(r"(?m)^([A-Za-z0-9_.-]+)==", self.LOCK)
        locked = self.locked()
        self.assertGreater(len(pinned), 40)
        self.assertEqual(sorted(self.norm(p) for p in pinned), sorted(locked), "a package is pinned without hashes: `pip --require-hashes` would refuse it, or a stranger's file would pass")
        for name, (_, hashes) in locked.items():
            self.assertTrue(hashes, name)

    def test_the_lock_says_where_it_comes_from_and_how_to_make_it_again(self):
        self.assertIn("autogenerated by uv", self.LOCK)
        self.assertIn("requirements-ci.in", self.LOCK)
        self.assertIn("--generate-hashes", self.LOCK)

    def test_what_the_package_declares_is_what_the_lock_starts_from(self):
        declared = re.search(r'(?m)^dependencies = \[(.*)\]$', (PACKAGE / "pyproject.toml").read_text(encoding="utf-8")).group(1)
        runtime = [d.strip().strip('"') for d in declared.split('",')]
        source = [line.strip() for line in self.SOURCE.splitlines() if line.strip() and not line.startswith("#")]
        wanted = {self.norm(re.split(r"[<>=!~ ]", s, maxsplit=1)[0]): s.replace("_", "-").lower() for s in source}
        for dep in runtime:
            with self.subTest(dependency=dep):
                self.assertEqual(dep.replace("_", "-").lower(), wanted.get(self.norm(re.split(r"[<>=!~ ]", dep, maxsplit=1)[0])))
        locked = self.locked()
        for name in wanted:
            self.assertIn(name, locked)
        self.assertIn("mcp", locked)
        self.assertIn("hatchling", locked)                                                   # the build tool is in the lock: `build --no-isolation` has nothing to fetch


@unittest.skipUnless(importlib.util.find_spec("yaml"), "PyYAML is not installed")
class YamlTest(unittest.TestCase):
    def test_the_files_are_valid_yaml_and_say_what_the_text_reading_saw(self):
        import yaml
        workflow = yaml.safe_load(TEXT)
        self.assertEqual(set(JOBS), set(workflow["jobs"]))
        for name, job in workflow["jobs"].items():
            self.assertEqual(permissions(JOBS[name]), {k: v for k, v in job["permissions"].items()}, name)
        self.assertEqual({}, workflow["permissions"])
        triggers = workflow.get("on", workflow.get(True))                                    # YAML 1.1 reads a bare `on` as the boolean True
        self.assertEqual({"push", "pull_request", "schedule", "workflow_dispatch"}, set(triggers))
        self.assertEqual(["mcp-v[0-9]+.[0-9]+.[0-9]+*"], triggers["push"]["tags"])
        self.assertEqual("pypi", workflow["jobs"]["publish-pypi"]["environment"]["name"])
        self.assertEqual(["checks"], workflow["jobs"]["publish-pypi"]["needs"])
        self.assertEqual(["publish-pypi"], workflow["jobs"]["publish-registry"]["needs"])
        updates = yaml.safe_load(DEPENDABOT)["updates"]
        self.assertEqual([("pip", "/mcp-server"), ("github-actions", "/")], [(u["package-ecosystem"], u["directory"]) for u in updates])


if __name__ == "__main__":
    unittest.main()
