"""DOMAIN (pure): the shape of a preparation path (spec 0014): the exercises about one topic, in the order to practise them, from easier to harder.

A path is content (`bank/paths/<id>.json`, and the person's own in `$ILAB_HOME/paths/`). The adapter reads the JSON; these functions decide what is valid
and what a page may see. Texts are kept per language, `{"es": ..., "en": ...}`, like the rest of the learning aids; a missing language is left out and the
page falls back to the other one."""
from __future__ import annotations

from typing import Optional

from .guide import ID_RE, LANGS
from .submissions import PROBLEM_ID

MIN_EXERCISES, MAX_EXERCISES = 3, 30
MAX_TITLE, MAX_SUMMARY, MAX_ORDER = 80, 400, 10_000
DIFFICULTY_RANK = {"easy": 0, "medium": 1, "hard": 2}
FIELDS = {"id", "order", "title", "summary", "exercises"}
IDLE_ORDER = MAX_ORDER + 1                                       # a path with no usable `order` goes after the ones that have it


def _is_int(value) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def _text(value, limit: int) -> dict:
    """Keeps only the languages that carry a string, cut to `limit`."""
    return {k: value[k].strip()[:limit] for k in LANGS if isinstance(value, dict) and isinstance(value.get(k), str) and value[k].strip()}


def clean_path(raw, path_id: str) -> Optional[dict]:
    """A path as the server uses it: texts per language, exercise ids that look like ids, each once, at most MAX_EXERCISES.
    None when the file is not an object, or has no title (a page could not show it)."""
    if not isinstance(raw, dict):
        return None
    title = _text(raw.get("title"), MAX_TITLE)
    if not title:
        return None
    listed = raw.get("exercises") if isinstance(raw.get("exercises"), list) else []
    ids = list(dict.fromkeys(x for x in listed if isinstance(x, str) and PROBLEM_ID.match(x)))[:MAX_EXERCISES]
    order = raw.get("order")
    return {"id": path_id, "order": order if _is_int(order) and 0 <= order <= MAX_ORDER else IDLE_ORDER,
            "title": title, "summary": _text(raw.get("summary"), MAX_SUMMARY), "exercises": ids}


def path_errors(raw, path_id: str, problems: Optional[dict] = None) -> list:
    """The strict check of the validator, with the reason of every fault. `problems` maps the id of every known exercise to its summary
    (`difficulty` is read from it): with it the ids are checked to exist and the difficulty to never go down; without it, the file alone."""
    if not isinstance(raw, dict):
        return ["the path must be an object"]
    errs = [] if raw.get("id") == path_id and ID_RE.match(path_id) else [f"id must be '{path_id}' (the file name) and use lowercase letters, digits and hyphens"]
    errs += [f"unknown field '{k}' (a typo?)" for k in raw if k not in FIELDS]
    if not _is_int(raw.get("order")) or not 0 <= raw["order"] <= MAX_ORDER:
        errs.append(f"order: an integer from 0 to {MAX_ORDER}")
    for field, limit in (("title", MAX_TITLE), ("summary", MAX_SUMMARY)):
        value = raw.get(field)
        if not isinstance(value, dict):
            errs.append(f"{field}: needs es and en")
            continue
        for k in LANGS:
            v = value.get(k)
            if not isinstance(v, str) or not v.strip():
                errs.append(f"{field}.{k}: missing")
            elif len(v.strip()) > limit:
                errs.append(f"{field}.{k}: longer than {limit} characters")
    ids = raw.get("exercises")
    if not isinstance(ids, list) or not all(isinstance(x, str) and PROBLEM_ID.match(x) for x in ids):
        return errs + ["exercises: a list of exercise ids"]
    if not MIN_EXERCISES <= len(ids) <= MAX_EXERCISES:
        errs.append(f"exercises: from {MIN_EXERCISES} to {MAX_EXERCISES}, not {len(ids)}")
    errs += [f"exercises: '{x}' is listed more than once" for x in dict.fromkeys(i for i in ids if ids.count(i) > 1)]
    if problems is not None:
        errs += [f"exercises: '{x}' does not exist" for x in ids if x not in problems]
        errs += _ramp_errors([x for x in ids if x in problems], problems)
    return errs


def _ramp_errors(ids: list, problems: dict) -> list:
    """A path is a ramp: the difficulty never goes down. An exercise with no difficulty (the quiz) is not compared."""
    errs, top, seen = [], -1, ""
    for x in ids:
        rank = DIFFICULTY_RANK.get(problems[x].get("difficulty"))
        if rank is None:
            continue
        if rank < top:
            errs.append(f"exercises: '{x}' ({problems[x]['difficulty']}) comes after '{seen}', which is harder: a path never goes down in difficulty")
        elif rank > top:
            top, seen = rank, x
    return errs


def public_path(path: dict, known: dict) -> Optional[dict]:
    """The path as a page sees it: only the exercises that exist, in the path's order; None when none does."""
    ids = [x for x in path["exercises"] if x in known]
    if not ids:
        return None
    return {"id": path["id"], "order": path["order"], "title": path["title"], "summary": path["summary"], "exercises": ids}
