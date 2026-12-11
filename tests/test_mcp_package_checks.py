"""Spec 0019: the checks a release of the MCP package depends on. Each one is shown to accept a good archive and to refuse every kind of bad one: a check that cannot fail is worth nothing.

The archives here are made by the tests, small and wrong on purpose. The real wheel and sdist are checked by CI with the same functions (job `package` of release-mcp.yml).
Standard library only; the `server.json` tests need `jsonschema` and are skipped without it (the CI jobs that publish have it, locked, in mcp-server/requirements-ci.txt)."""
import importlib.util
import io
import json
import re
import subprocess
import sys
import tarfile
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest import mock

from tests.helpers import ROOT

spec = importlib.util.spec_from_file_location("mcp_package_checks", ROOT / "tools" / "mcp_package_checks.py")
pc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pc)

VERSION = pc.package_version()
MODULES = pc.source_modules()
ENTRY = f"[console_scripts]\n{pc.ENTRY_POINT}\n"
HAS_JSONSCHEMA = importlib.util.find_spec("jsonschema") is not None


def metadata(version=VERSION, name=pc.NAME, requires=("mcp>=2.0,<3", "typing-extensions>=4.12"), mcp_name=True, requires_python=">=3.11", licence="AGPL-3.0-only", docs=True):
    lines = ["Metadata-Version: 2.4", f"Name: {name}", f"Version: {version}", f"Requires-Python: {requires_python}", f"License-Expression: {licence}"]
    if docs:
        lines.append("Project-URL: Documentation, https://example.org/docs")
    lines += [f"Requires-Dist: {r}" for r in requires]
    body = f"# {pc.NAME}\n\n<!-- mcp-name: {pc.MCP_NAME} -->\n" if mcp_name else f"# {pc.NAME}\n"
    return "\n".join(lines) + "\n\n" + body


def make_wheel(directory, version=VERSION, modules=MODULES, meta=None, entry=ENTRY, licences=True, extra=(), filename=None, pad=0):
    path = Path(directory) / (filename or f"{pc.MODULE}-{version}-py3-none-any.whl")
    dist_info = f"{pc.MODULE}-{version}.dist-info"
    with zipfile.ZipFile(path, "w") as z:
        for m in sorted(modules):
            z.writestr(f"{pc.MODULE}/{m}", "x = 1\n")
        z.writestr(f"{dist_info}/METADATA", metadata(version) if meta is None else meta)
        z.writestr(f"{dist_info}/WHEEL", "Wheel-Version: 1.0\n")
        z.writestr(f"{dist_info}/RECORD", "")
        if entry is not None:
            z.writestr(f"{dist_info}/entry_points.txt", entry)
        if licences:
            z.writestr(f"{dist_info}/licenses/LICENSE", "licence")
            z.writestr(f"{dist_info}/licenses/NOTICE", "notice")
        for name in extra:
            z.writestr(name, "x")
        if pad:
            z.writestr(f"{pc.MODULE}/padding.bin", b"\0" * pad, compress_type=zipfile.ZIP_STORED)
    return path


def make_sdist(directory, version=VERSION, modules=MODULES, files=pc.SDIST_FILES, extra=(), meta=None, filename=None):
    path = Path(directory) / (filename or f"{pc.MODULE}-{version}.tar.gz")
    top = f"{pc.MODULE}-{version}"
    with tarfile.open(path, "w:gz") as t:
        def add(name, text):
            data = text.encode("utf-8")
            info = tarfile.TarInfo(f"{top}/{name}")
            info.size = len(data)
            t.addfile(info, io.BytesIO(data))
        for f in sorted(files):
            add(f, (metadata(version) if meta is None else meta) if f == "PKG-INFO" else "x")
        for m in sorted(modules):
            add(f"src/{pc.MODULE}/{m}", "x = 1\n")
        for e in extra:
            add(e, "x")
    return path


class TempDirCase(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)

    def assertProblem(self, problems, fragment):
        self.assertTrue(any(fragment in p for p in problems), f"no problem mentions {fragment!r}: {problems}")


class WheelTest(TempDirCase):
    def test_a_good_wheel_has_no_problems(self):
        self.assertEqual([], pc.check_wheel(make_wheel(self.dir), VERSION))

    def test_a_module_the_wheel_forgot_or_added_is_found(self):
        self.assertProblem(pc.check_wheel(make_wheel(self.dir, modules=MODULES - {"views.py"}), VERSION), "missing ['views.py']")
        self.assertProblem(pc.check_wheel(make_wheel(self.dir, modules=MODULES | {"secrets.py"}), VERSION), "extra ['secrets.py']")

    def test_nothing_else_may_ride_along(self):
        self.assertProblem(pc.check_wheel(make_wheel(self.dir, extra=["tests/test_x.py"]), VERSION), "neither the package nor its metadata")
        self.assertProblem(pc.check_wheel(make_wheel(self.dir, extra=[f"{pc.MODULE}/__pycache__/x.cpython-312.pyc"]), VERSION), "compiled files")

    def test_the_name_and_the_version_must_be_the_codes(self):
        self.assertProblem(pc.check_wheel(make_wheel(self.dir, filename="other-0.1.0-py3-none-any.whl"), VERSION), "is called other-0.1.0-py3-none-any.whl")
        self.assertProblem(pc.check_wheel(make_wheel(self.dir, meta=metadata(version="9.9.9")), VERSION), "Version is '9.9.9'")
        self.assertProblem(pc.check_wheel(make_wheel(self.dir, meta=metadata(name="someone-else")), VERSION), "Name is 'someone-else'")

    def test_the_registry_must_be_able_to_tell_the_package_is_ours(self):
        self.assertProblem(pc.check_wheel(make_wheel(self.dir, meta=metadata(mcp_name=False)), VERSION), "no `mcp-name:")

    def test_what_it_installs_is_exactly_what_we_mean(self):
        extra = pc.check_wheel(make_wheel(self.dir, meta=metadata(requires=("mcp>=2.0,<3", "typing-extensions>=4.12", "requests>=2"))), VERSION)
        self.assertProblem(extra, "it installs ['mcp', 'requests', 'typing-extensions']")
        self.assertProblem(pc.check_wheel(make_wheel(self.dir, meta=metadata(requires=("mcp>=2.0,<3",))), VERSION), "it installs ['mcp']")
        # an optional extra is not installed with the package, so it does not count
        ok = metadata(requires=("mcp>=2.0,<3", "typing-extensions>=4.12", 'pytest>=8; extra == "dev"'))
        self.assertEqual([], pc.check_wheel(make_wheel(self.dir, meta=ok), VERSION))

    def test_python_licence_and_url_are_declared(self):
        self.assertProblem(pc.check_wheel(make_wheel(self.dir, meta=metadata(requires_python=">=3.9")), VERSION), "Requires-Python")
        self.assertProblem(pc.check_wheel(make_wheel(self.dir, meta=metadata(licence="MIT")), VERSION), "License-Expression")
        self.assertProblem(pc.check_wheel(make_wheel(self.dir, meta=metadata(docs=False)), VERSION), "no Documentation URL")

    def test_the_command_and_the_licences_are_there(self):
        self.assertProblem(pc.check_wheel(make_wheel(self.dir, entry=None), VERSION), "entry_points.txt")
        self.assertProblem(pc.check_wheel(make_wheel(self.dir, entry="[console_scripts]\nother = x:y\n"), VERSION), "does not say")
        self.assertProblem(pc.check_wheel(make_wheel(self.dir, licences=False), VERSION), "licenses/LICENSE")

    def test_a_wheel_much_bigger_than_the_package_is_refused(self):
        with mock.patch.object(pc, "MAX_WHEEL_BYTES", 2000):
            self.assertProblem(pc.check_wheel(make_wheel(self.dir, pad=50_000), VERSION), "bigger than")

    def test_what_is_not_a_zip_is_said_so(self):
        bad = self.dir / f"{pc.MODULE}-{VERSION}-py3-none-any.whl"
        bad.write_bytes(b"not a zip")
        self.assertProblem(pc.check_wheel(bad, VERSION), "is not a zip file")


class SdistTest(TempDirCase):
    def test_a_good_sdist_has_no_problems(self):
        self.assertEqual([], pc.check_sdist(make_sdist(self.dir), VERSION))

    def test_the_ignore_file_hatchling_adds_is_allowed_but_not_required(self):
        self.assertEqual([], pc.check_sdist(make_sdist(self.dir, extra=[".gitignore"]), VERSION))

    def test_nothing_that_is_not_the_package_may_ride_along(self):
        for extra in ("requirements-ci.txt", ".env", "server.json", "tests/test_x.py"):
            with self.subTest(extra=extra):
                self.assertProblem(pc.check_sdist(make_sdist(self.dir, extra=[extra]), VERSION), f"'{pc.MODULE}-{VERSION}/{extra}', which should not be in it")

    def test_what_is_missing_is_found(self):
        self.assertProblem(pc.check_sdist(make_sdist(self.dir, files=pc.SDIST_FILES - {"README.md"}), VERSION), "is missing")
        self.assertProblem(pc.check_sdist(make_sdist(self.dir, files=pc.SDIST_FILES - {"LICENSE"}), VERSION), "LICENSE")
        self.assertProblem(pc.check_sdist(make_sdist(self.dir, modules=MODULES - {"client.py"}), VERSION), "client.py")

    def test_its_metadata_is_checked_too(self):
        self.assertProblem(pc.check_sdist(make_sdist(self.dir, meta=metadata(mcp_name=False)), VERSION), "no `mcp-name:")
        self.assertProblem(pc.check_sdist(make_sdist(self.dir, meta=metadata(version="9.9.9")), VERSION), "Version is '9.9.9'")

    def test_the_name_must_be_the_codes(self):
        self.assertProblem(pc.check_sdist(make_sdist(self.dir, filename="other-0.1.0.tar.gz"), VERSION), "is called other-0.1.0.tar.gz")

    def test_what_is_not_a_tarball_is_said_so(self):
        bad = self.dir / f"{pc.MODULE}-{VERSION}.tar.gz"
        bad.write_bytes(b"not a tarball")
        self.assertProblem(pc.check_sdist(bad, VERSION), "cannot be read")


class DistDirTest(TempDirCase):
    def test_one_wheel_and_one_sdist_and_nothing_else(self):
        make_wheel(self.dir), make_sdist(self.dir)
        self.assertEqual([], pc.check_dist_dir(self.dir, VERSION))
        make_wheel(self.dir, version="0.0.9")                            # a leftover of an earlier build would be published too
        self.assertProblem(pc.check_dist_dir(self.dir, VERSION), "exactly one wheel and one sdist")

    def test_an_empty_directory_is_a_problem_and_not_a_pass(self):
        self.assertProblem(pc.check_dist_dir(self.dir, VERSION), "exactly one wheel and one sdist")


class CommandLineTest(TempDirCase):
    def run_tool(self, *args):
        return subprocess.run([sys.executable, str(ROOT / "tools" / "mcp_package_checks.py"), *args], capture_output=True, text=True)

    def test_dist(self):
        make_wheel(self.dir), make_sdist(self.dir)
        ok = self.run_tool("dist", str(self.dir))
        self.assertEqual((0, True), (ok.returncode, "hold what they should" in ok.stdout))
        make_wheel(self.dir, modules=MODULES - {"views.py"})
        bad = self.run_tool("dist", str(self.dir))
        self.assertEqual(1, bad.returncode)
        self.assertIn("views.py", bad.stdout)
        self.assertNotIn("hold what they should", bad.stdout)

    def test_unknown_commands_and_missing_files(self):
        self.assertEqual(2, self.run_tool().returncode)
        self.assertEqual(2, self.run_tool("dist").returncode)
        self.assertEqual(2, self.run_tool("whatever").returncode)
        self.assertEqual(1, self.run_tool("server-json", "--schema", str(self.dir / "missing.json")).returncode)

    def test_the_schema_comes_only_from_the_registrys_own_host(self):
        with self.assertRaisesRegex(ValueError, "should come from"):
            pc.fetch_schema("https://evil.example/server.schema.json")
        with self.assertRaisesRegex(ValueError, "should come from"):
            pc.fetch_schema("http://static.modelcontextprotocol.io.evil.example/x.json")


SCHEMA = {"$schema": "https://json-schema.org/draft/2020-12/schema", "type": "object", "required": ["name", "version"],
          "properties": {"name": {"type": "string", "pattern": "^[a-z.]+/[a-z-]+$"}, "version": {"type": "string"}, "description": {"type": "string", "maxLength": 100}}}


@unittest.skipUnless(HAS_JSONSCHEMA, "jsonschema is not installed")
class ServerJsonTest(TempDirCase):
    def test_a_good_document_has_no_problems_and_a_bad_one_says_where(self):
        self.assertEqual([], pc.check_server_json({"name": "a.b/c", "version": "1"}, SCHEMA))
        missing = pc.check_server_json({"name": "a.b/c"}, SCHEMA)
        self.assertProblem(missing, "'version' is a required property")
        wrong = pc.check_server_json({"name": "NOPE", "version": "1", "description": "x" * 101}, SCHEMA)
        self.assertProblem(wrong, "server.json/name")
        self.assertProblem(wrong, "server.json/description")

    def test_the_command_reads_the_schema_it_is_given(self):
        schema = self.dir / "schema.json"
        schema.write_text(json.dumps(SCHEMA), encoding="utf-8")
        out = subprocess.run([sys.executable, str(ROOT / "tools" / "mcp_package_checks.py"), "server-json", "--schema", str(schema)], capture_output=True, text=True)
        # the real server.json is not a document of that tiny schema (it has no `pattern`-valid name there), but it has a name and a version, so it must pass the two required ones
        self.assertNotIn("is a required property", out.stdout)


class AgreementTest(unittest.TestCase):
    """The places that say what the package is must say the same: the code, `server.json`, the README, the changelog, `pyproject.toml` and the CI matrix.
    Bumping one and forgetting another fails here, before a tag exists, and not at the registry after the package is already on PyPI."""
    PKG = ROOT / "mcp-server"

    @classmethod
    def setUpClass(cls):
        cls.server = json.loads((cls.PKG / "server.json").read_text(encoding="utf-8"))
        cls.pyproject = (cls.PKG / "pyproject.toml").read_text(encoding="utf-8")
        cls.readme = (cls.PKG / "README.md").read_text(encoding="utf-8")
        cls.changelog = (cls.PKG / "CHANGELOG.md").read_text(encoding="utf-8")

    def test_the_version_is_the_same_everywhere(self):
        package = self.server["packages"][0]
        self.assertEqual(VERSION, self.server["version"])
        self.assertEqual(VERSION, package["version"])                      # the registry wants the exact version that is on PyPI
        first = re.search(r"^## \[([^\]]+)\]", self.changelog, re.M)
        self.assertEqual(VERSION, first.group(1))                          # the newest section of the changelog is the one being released
        self.assertRegex(self.pyproject, r'(?m)^dynamic = \["version"\]')   # no second copy of the version in pyproject.toml
        self.assertNotRegex(self.pyproject, r'(?m)^version\s*=')

    def test_the_registry_entry_points_at_this_package(self):
        package = self.server["packages"][0]
        self.assertEqual(pc.MCP_NAME, self.server["name"])
        self.assertEqual(pc.NAME, package["identifier"])
        self.assertEqual("pypi", package["registryType"])
        self.assertEqual({"type": "stdio"}, package["transport"])
        self.assertEqual("mcp-server", self.server["repository"]["subfolder"])
        self.assertRegex(self.pyproject, rf'(?m)^name = "{re.escape(pc.NAME)}"$')
        self.assertTrue(self.server["$schema"].startswith(pc.SCHEMA_HOST))
        self.assertLessEqual(len(self.server["description"]), 100)          # the registry's own limit

    def test_the_docs_say_it_is_not_on_pypi_exactly_until_the_release(self):
        """Saying it is on PyPI before it is would send people to a command that fails; leaving the warning after the release would send them to the repository for nothing.
        The release commit dates the changelog and removes the warning, in one step, and a tag on a commit that did one without the other fails here."""
        unreleased = re.search(r"^## \[[^\]]+\] - (\S+)", self.changelog, re.M).group(1) == "unreleased"
        self.assertEqual(unreleased, "Not on PyPI yet" in self.readme)
        self.assertEqual(unreleased, "not on PyPI yet" in (ROOT / "docs" / "MCP.md").read_text(encoding="utf-8"))

    def test_the_licence_files_of_the_package_are_copies_of_the_apps(self):
        """The sdist and the wheel carry LICENSE and NOTICE (the AGPL and its additional terms), copied into the package's directory because a build only sees that directory.
        A NOTICE that changed at the root and not here would publish terms the app no longer has."""
        for name in ("LICENSE", "NOTICE"):
            with self.subTest(file=name):
                self.assertEqual((ROOT / name).read_bytes(), (self.PKG / name).read_bytes(), f"mcp-server/{name} is not the same as {name}: copy it again")

    def test_the_readme_carries_the_line_the_registry_reads(self):
        self.assertRegex(self.readme, rf"mcp-name: {re.escape(pc.MCP_NAME)}(?=\s|-->|$)")

    def test_the_settings_server_json_announces_are_the_ones_the_code_reads(self):
        names = {v["name"] for v in self.server["packages"][0]["environmentVariables"]}
        source = (ROOT / "mcp-server" / "src" / "interview_lab_mcp" / "__main__.py").read_text(encoding="utf-8")
        for name in names:
            self.assertIn(name, source, f"server.json announces {name} but the command never reads it")
        for name in re.findall(r'"(ILAB_[A-Z_]+)"', source):
            self.assertIn(name, names, f"the command reads {name} but server.json does not announce it")

    def test_the_pythons_it_claims_are_the_ones_ci_runs(self):
        claimed = set(re.findall(r"Programming Language :: Python :: (3\.\d+)", self.pyproject))
        ci = (ROOT / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8")
        matrix = re.search(r"(?s)\n  mcp:.*?python-version: \[([^\]]*)\]", ci)
        tested = set(re.findall(r'"(3\.\d+)"', matrix.group(1)))
        self.assertEqual(tested, claimed)
        self.assertRegex(self.pyproject, rf'requires-python = ">={min(claimed, key=lambda v: int(v.split(".")[1]))}"')


if __name__ == "__main__":
    unittest.main()
