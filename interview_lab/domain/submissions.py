"""DOMAIN: what the submissions of an exercise say (spec 0012). Pure rules: the files and the history are read elsewhere.

A graded submission is kept as a file named after the moment grading *started* (`20261204-200948.java`), and the history stamps the moment it
*ended*. A submission made since spec 0012 also has a summary file beside its code; an older one does not, so its result is matched from the
history by time. This module turns those facts into states, does the matching and summarizes the progress of an exercise."""
from __future__ import annotations

import re
from datetime import datetime, timedelta
from typing import Optional

PROBLEM_ID = re.compile(r"^[a-z0-9][a-z0-9-]{2,63}$")
STAMP = re.compile(r"^(\d{8})-(\d{6})(?:-\d{1,3})?$")          # the optional suffix: the same exercise twice within one second
WINDOW = timedelta(minutes=2)                                   # grading takes seconds; the history stamp comes after the file's
MAX_LISTED = 50


def stamp_time(stamp) -> Optional[datetime]:
    m = STAMP.match(stamp) if isinstance(stamp, str) else None
    try:
        return datetime.strptime(m.group(1) + m.group(2), "%Y%m%d%H%M%S") if m else None
    except ValueError:
        return None


def history_time(text) -> Optional[datetime]:
    try:
        return datetime.strptime(text, "%Y-%m-%d %H:%M:%S") if isinstance(text, str) else None
    except ValueError:
        return None


def state_of(score, max_score, compiled=None) -> Optional[str]:
    """`error` when it did not compile, `accepted` with every point, `partial` with some, `failed` with none; None when the result is unknown."""
    if not isinstance(score, int) or not isinstance(max_score, int):
        return None
    if compiled is False:
        return "error"
    if max_score > 0 and score >= max_score:
        return "accepted"
    return "partial" if score > 0 else "failed"


def match_history(stamps: list, records: list, window: timedelta = WINDOW) -> dict:
    """For each (key, time) of a submission, the first history record, not used before, that comes at or after it within the window.
    The oldest submission picks first, so two submissions a minute apart each get their own record."""
    pool = sorted(((history_time(r.get("attempted_at")), i, r) for i, r in enumerate(records) if history_time(r.get("attempted_at"))), key=lambda x: (x[0], x[1]))
    used, out = set(), {}
    for key, at in sorted(stamps, key=lambda s: (s[1], str(s[0]))):
        for when, i, record in pool:
            if when < at or i in used:
                continue
            if when - at > window:
                break                                           # the pool is sorted: the rest is later still
            used.add(i)
            out[key] = record
            break
    return out


def progress_of(records: list) -> dict:
    """The state of one exercise from its history records: solved when some attempt earned every point, else attempted."""
    best = max(records, key=lambda r: (r["score"], r["attempted_at"]))
    solved = any(r["max"] > 0 and r["score"] >= r["max"] for r in records)
    return {"state": "solved" if solved else "attempted", "best": best["score"], "max": best["max"], "attempts": len(records),
            "last": max(r["attempted_at"] for r in records)}
