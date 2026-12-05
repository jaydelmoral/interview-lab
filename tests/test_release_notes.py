"""Spec 0011: the notes of a release come from CHANGELOG.md, and a release cannot go out without them, for another version, or undated."""
import importlib.util
import subprocess
import sys
import unittest

from tests.helpers import ROOT

spec = importlib.util.spec_from_file_location("release_notes", ROOT / "tools" / "release_notes.py")
rn = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rn)

SAMPLE = """# Changelog

Intro text.

## [1.2.0] - unreleased

### Added
- Something in progress.

## [1.1.0] - 2026-12-05

### Added
- One thing.
- Another thing.

### Fixed
- A bug.

## [1.0.0] - 2026-11-10

### Added
- The first release.
"""


class SectionTest(unittest.TestCase):
    def test_a_section_is_what_is_between_its_heading_and_the_next_one(self):
        date, notes = rn.section(SAMPLE, "1.1.0")
        self.assertEqual("2026-12-05", date)
        self.assertEqual("### Added\n- One thing.\n- Another thing.\n\n### Fixed\n- A bug.", notes)
        self.assertEqual("- The first release.", rn.section(SAMPLE, "1.0.0")[1].split("\n")[-1])
        self.assertNotIn("1.0.0", rn.section(SAMPLE, "1.1.0")[1])

    def test_a_missing_or_empty_section_is_an_error(self):
        with self.assertRaisesRegex(ValueError, "no section for 9.9.9"):
            rn.section(SAMPLE, "9.9.9")
        with self.assertRaisesRegex(ValueError, "is empty"):
            rn.section("## [1.0.0] - 2026-11-10\n\n## [0.9.0] - 2026-10-01\n- x\n", "1.0.0")

    def test_a_release_needs_the_codes_version_and_a_real_date(self):
        self.assertIn("- One thing.", rn.notes_for_release(SAMPLE, "1.1.0", "1.1.0"))
        with self.assertRaisesRegex(ValueError, "interview_lab.__version__ is 1.0.0"):
            rn.notes_for_release(SAMPLE, "1.1.0", "1.0.0")                       # a tag on the wrong commit, or a version nobody bumped
        with self.assertRaisesRegex(ValueError, "no release date"):
            rn.notes_for_release(SAMPLE, "1.2.0", "1.2.0")                       # `unreleased` is for the work in progress
        with self.assertRaisesRegex(ValueError, "no release date"):
            rn.notes_for_release("## [1.3.0]\n- x\n", "1.3.0", "1.3.0")


class RepositoryTest(unittest.TestCase):
    def test_the_changelog_has_notes_for_the_version_of_the_code(self):
        """Bumping `__version__` without writing what changed fails here, and in CI, long before a tag exists."""
        version = rn.code_version()
        date, notes = rn.section((ROOT / "CHANGELOG.md").read_text(encoding="utf-8"), version)
        self.assertTrue(notes)
        self.assertRegex(date, r"^(\d{4}-\d{2}-\d{2}|unreleased)$")

    def run_tool(self, *args):
        return subprocess.run([sys.executable, str(ROOT / "tools" / "release_notes.py"), *args], capture_output=True, text=True)

    def test_the_command_line(self):
        version = rn.code_version()
        ok = self.run_tool("--check")
        self.assertEqual((0, True), (ok.returncode, version in ok.stdout))
        wrong = self.run_tool("0.0.1")                                            # not the code's version: refused, nothing printed
        self.assertEqual((1, ""), (wrong.returncode, wrong.stdout))
        self.assertIn("interview_lab.__version__", wrong.stderr)
        self.assertEqual(2, self.run_tool("not-a-version").returncode)
        self.assertEqual(2, self.run_tool().returncode)


if __name__ == "__main__":
    unittest.main()
