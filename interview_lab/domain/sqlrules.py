"""Pure rules for SQL practice: normalizing and comparing query results, and recognizing a single statement.

No files, no database and no clock here: the engines (adapters) produce rows, these functions judge them.
"""
from __future__ import annotations

from typing import Optional


def normalize_value(v):
    """One cell, comparable across engines: booleans as integers, whole floats as integers, floats rounded to 4 decimals."""
    if isinstance(v, bool):
        return int(v)
    if isinstance(v, float):
        r = round(v, 4)
        return int(r) if r == int(r) else r
    if isinstance(v, (bytes, bytearray)):
        return "<blob>"
    return v


def normalize_rows(rows) -> list:
    return [tuple(normalize_value(x) for x in r) for r in rows]


def _sortable(row: tuple) -> tuple:
    return tuple(("" if v is None else type(v).__name__, repr(v)) for v in row)


def compare(expected: list, got: list, ordered: bool) -> Optional[dict]:
    """None when the two results are the same; otherwise a small dict saying why (kind: columns | rows | values).

    Column NAMES do not matter (an alias is the student's choice); the number of columns, the rows and, when `ordered`, their order do.
    """
    e, g = normalize_rows(expected), normalize_rows(got)
    ecols = len(e[0]) if e else None
    gcols = len(g[0]) if g else None
    if e and g and ecols != gcols:
        return {"kind": "columns", "expected": ecols, "got": gcols}
    if len(e) != len(g):
        return {"kind": "rows", "expected": len(e), "got": len(g)}
    if not ordered:
        e, g = sorted(e, key=_sortable), sorted(g, key=_sortable)
    for i, (a, b) in enumerate(zip(e, g)):
        if a != b:
            return {"kind": "values", "row": i + 1, "expected": list(a), "got": list(b)}
    return None


def single_statement(query: str) -> bool:
    """True when `query` holds exactly one statement: a ';' is only allowed at the very end (quotes and comments are skipped)."""
    i, n, quote = 0, len(query), None
    while i < n:
        c = query[i]
        if quote:
            if c == quote:
                if i + 1 < n and query[i + 1] == quote:     # a doubled quote is an escaped quote
                    i += 1
                else:
                    quote = None
        elif c in ("'", '"', "`"):
            quote = c
        elif c == "-" and query[i:i + 2] == "--":
            i = query.find("\n", i)
            if i == -1:
                return True
        elif c == "/" and query[i:i + 2] == "/*":
            j = query.find("*/", i + 2)
            if j == -1:
                return True
            i = j + 1
        elif c == ";":
            return query[i + 1:].strip() == ""
        i += 1
    return True
