"""DOMAIN (pure): the questions missed in the finished simulations, gathered across all of them (spec 0016).

Input: the runs of a HistoryRepository, oldest first, each `{id, finished_at 'YYYY-MM-DD HH:MM:SS', abandoned, missed: [{section, question, expected, explanation, tags}]}`.
A question is *the same question* when its section, its text, its expected answer and its explanation are all the same: texts such as "What does this program print?" are
used by many different questions, and it is the answer and the explanation that tell them apart.
"""
from __future__ import annotations

MAX_QUESTIONS = 300                                                  # the history keeps at most 200 per simulation
MAX_TAGS = 6
FIELDS = ("section", "question", "expected", "explanation")


def _text(value) -> str:
    return value if isinstance(value, str) else ""


def gather(runs: list) -> tuple:
    """`(questions, total)`: one entry per question missed in a finished simulation that sent something, with how many different simulations missed it (`times`) and
    the day of the latest (`last_seen`). The most missed come first, then the most recent, then by section and text, so the order is always the same; at most
    MAX_QUESTIONS are returned and `total` counts them all. A record with no question text is not a question: there is nothing to review."""
    found: dict = {}
    for position, r in enumerate(runs):
        if not isinstance(r, dict) or r.get("abandoned"):
            continue                                                  # a simulation finished with nothing sent does not count, as in the History
        which = ("id", r["id"]) if r.get("id") is not None else ("position", position)
        day = _text(r.get("finished_at"))[:10]
        for m in r["missed"] if isinstance(r.get("missed"), list) else []:
            if not isinstance(m, dict):
                continue
            key = tuple(_text(m.get(f)) for f in FIELDS)
            if not key[1]:
                continue
            e = found.setdefault(key, {"runs": set(), "last_seen": "", "tags": []})
            e["runs"].add(which)                                      # the same question twice in one simulation counts once for it
            e["last_seen"] = max(e["last_seen"], day)
            for tag in m["tags"] if isinstance(m.get("tags"), list) else []:
                if isinstance(tag, str) and tag and tag not in e["tags"] and len(e["tags"]) < MAX_TAGS:
                    e["tags"].append(tag)
    out = [{**dict(zip(FIELDS, key)), "tags": e["tags"], "times": len(e["runs"]), "last_seen": e["last_seen"]} for key, e in found.items()]
    out.sort(key=lambda x: (x["section"], x["question"], x["expected"], x["explanation"]))
    out.sort(key=lambda x: x["last_seen"], reverse=True)              # each sort keeps the order of the one before for what it leaves equal
    out.sort(key=lambda x: x["times"], reverse=True)
    return out[:MAX_QUESTIONS], len(out)
