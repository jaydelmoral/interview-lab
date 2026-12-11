#!/usr/bin/env python3
"""The notes of one version, taken from CHANGELOG.md, for the release workflow (spec 0011, ADR-0033).

    python3 tools/release_notes.py 1.1.0     # the notes of 1.1.0 on stdout; refuses unless the code is at 1.1.0 and the section has a date
    python3 tools/release_notes.py --check   # the version of the code has a section with something in it (what the CI job checks)
    python3 tools/release_notes.py --package mcp-server 0.1.0     # the same for the MCP package, with its own changelog and version (spec 0019)
    python3 tools/release_notes.py --package mcp-server --check

The changelog follows Keep a Changelog: a heading `## [1.1.0] - 2026-12-05`, the notes, and the next `## [` heading ends them.
A release cannot go out without notes, with notes for another version, or with a version that does not match the code."""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
APP = {"changelog": "CHANGELOG.md", "version_file": "interview_lab/__init__.py", "label": "interview_lab.__version__"}
PACKAGES = {"mcp-server": {"changelog": "mcp-server/CHANGELOG.md", "version_file": "mcp-server/src/interview_lab_mcp/__init__.py", "label": "interview_lab_mcp.__version__"}}
HEADING = re.compile(r"^## \[(?P<version>[^\]]+)\](?: - (?P<date>.+?))?\s*$")
DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def code_version(root: Path = ROOT, version_file: str = APP["version_file"]) -> str:
    found = re.search(r'^__version__ = "([^"]+)"', (root / version_file).read_text(encoding="utf-8"), re.M)
    if not found:
        raise ValueError(f"{version_file} has no __version__")
    return found.group(1)


def section(text: str, version: str) -> tuple:
    """(date, notes) of the `## [version]` section; ValueError if it is missing or has nothing in it."""
    lines, date, body, inside = text.splitlines(), None, [], False
    for line in lines:
        h = HEADING.match(line)
        if h:
            if inside:
                break
            if h.group("version") == version:
                inside, date = True, (h.group("date") or "").strip()
            continue
        if inside:
            body.append(line)
    if not inside:
        raise ValueError(f"CHANGELOG.md has no section for {version}")
    notes = "\n".join(body).strip()
    if not notes:
        raise ValueError(f"the section of {version} in CHANGELOG.md is empty")
    return date, notes


def notes_for_release(text: str, version: str, code: str, label: str = APP["label"]) -> str:
    """What the release is published with. The version must be the code's, and the section must carry a real date (not `unreleased`)."""
    if version != code:
        raise ValueError(f"the tag says {version} but {label} is {code}: bump the version (or tag the right commit)")
    date, notes = section(text, version)
    if not DATE.match(date or ""):
        raise ValueError(f"the section of {version} in CHANGELOG.md has no release date (found {date or 'none'!r}): write it as YYYY-MM-DD")
    return notes


def main(argv: list) -> int:
    target = APP
    if argv[:1] == ["--package"]:
        if len(argv) < 2 or argv[1] not in PACKAGES:
            print(__doc__, file=sys.stderr)
            return 2
        target, argv = PACKAGES[argv[1]], argv[2:]
    try:
        text = (ROOT / target["changelog"]).read_text(encoding="utf-8")
        code = code_version(ROOT, target["version_file"])
        if argv == ["--check"]:
            section(text, code)
            print(f"{target['changelog']} has notes for {code}")
            return 0
        if len(argv) == 1 and re.fullmatch(r"\d+\.\d+\.\d+(?:-[0-9A-Za-z.]+)?", argv[0]):
            print(notes_for_release(text, argv[0], code, target["label"]))
            return 0
        print(__doc__, file=sys.stderr)
        return 2
    except (OSError, ValueError) as e:
        print(f"release notes: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
