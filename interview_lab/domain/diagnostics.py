"""DOMAIN (pure): reads what a compiler printed and says where the errors are, so a page can point at the line."""
from __future__ import annotations

import re

JAVAC_LINE = re.compile(r"^(?P<file>[A-Za-z0-9_$.-]+\.java):(?P<line>\d{1,6}): (?P<kind>error|warning): (?P<msg>.*)$")
MAX_ERRORS = 20


def parse_javac(message: str) -> list:
    """`Solution.java:6: error: not a statement` -> [{"file": "Solution.java", "line": 6, "message": "not a statement"}], in the order printed.

    javac prints the source line and a caret under each error; they stay in the raw message and are not repeated here."""
    out = []
    for raw in (message or "").splitlines():
        m = JAVAC_LINE.match(raw.strip())
        if m and m["kind"] == "error":
            out.append({"file": m["file"], "line": int(m["line"]), "message": m["msg"][:300]})
            if len(out) >= MAX_ERRORS:
                break
    return out
