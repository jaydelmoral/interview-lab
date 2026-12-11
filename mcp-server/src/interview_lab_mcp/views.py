"""Pure functions that shape what the app answers into what the tools return (spec 0018, D3). No network and no SDK here: they take the app's JSON and give plain data.

Two rules hold for everything in this module. It only *copies fields it names*: a field the app adds tomorrow does not reach the assistant until someone decides it should.
And what comes out is bounded: lists have a limit and long texts are cut, with a note that says so."""
from __future__ import annotations

import json
from typing import Any

from typing_extensions import NotRequired, TypedDict       # pydantic, which builds the output schemas, wants this TypedDict before Python 3.12

DEFAULT_LIMIT, MAX_LIMIT = 25, 100
CAP_STATEMENT, CAP_CODE, CAP_LESSON = 20_000, 20_000, 10_000
CAP_FILES, CAP_TABLES, CAP_ROWS = 12, 12, 10
LEVELS = ("easy", "medium", "hard")
DAILY_WHY = {
    "retake": "You tried it and have not solved it yet.",
    "weak_module": "Your weakest module so far.",
    "start_easy": "A gentle start: an easy exercise.",
}


# ---------------------------------------------------------------- shapes (they become the tools' output schemas)
class ExerciseRow(TypedDict):
    id: str
    title: str
    module: str
    difficulty: str                      # easy | medium | hard | none
    minutes: int | None
    legend: str                          # where the idea was seen, or "Original"
    kind: str                            # code | quiz
    language: str                        # java | sql | yaml | dockerfile | ...
    tags: list[str]
    source: str                          # builtin | user: whose text it is
    state: str                           # new | attempted | solved
    best: int | None                     # best score so far, of `max` points
    max: int | None
    attempts: int


class ExerciseList(TypedDict):
    total: int                           # how many exercises match
    shown: int
    offset: int                          # where this page starts
    next_offset: int | None              # pass it as `offset` for the next page; None on the last one
    exercises: list[ExerciseRow]
    modules: dict[str, int]              # every module of the bank and how many exercises it has, to know what `module` can be


class TestInfo(TypedDict):
    title: str
    category: str
    points: int


class GivenFile(TypedDict):
    name: str
    editable: bool
    content: str


class Exercise(TypedDict):
    id: str
    title: str
    module: str
    difficulty: str
    minutes: int | None
    legend: str
    kind: str
    language: str
    source: str
    license: str
    tags: list[str]
    domain: str
    author: NotRequired[str]
    statement: NotRequired[str]
    statement_language: NotRequired[str]
    signature: NotRequired[dict[str, Any]]
    constraints: list[str]
    examples: list[dict[str, Any]]
    starter_code: NotRequired[str]
    files: NotRequired[list[GivenFile]]
    graded_tests: list[TestInfo]         # the names of the hidden tests, never what they feed or expect
    hints: int                           # how many hints exist (ask for them one at a time)
    has_explained_solution: bool         # the app has one, to open after a first submission: never returned here
    concepts: list[dict[str, str]]
    lesson: NotRequired[str]
    dataset: NotRequired[str]
    engine: NotRequired[str]
    tables: NotRequired[list[dict[str, Any]]]
    questions: NotRequired[list[dict[str, str]]]
    notes: list[str]


class Hint(TypedDict):
    n: int
    total: int
    text: str
    next: int | None
    reminder: str


class CardRow(TypedDict):
    id: str
    title: str
    tldr: str


class Card(TypedDict):
    id: str
    title: str
    tldr: str
    when: list[str]
    body: str
    example: dict[str, str]
    complexity: str
    traps: list[str]
    sources: list[dict[str, str]]
    exercises: list[dict[str, str]]


class Theory(TypedDict):
    """One shape for both ways of calling get_theory (a union would be wrapped by the SDK): `cards` without an id, `card` with one."""
    cards: NotRequired[list[CardRow]]
    card: NotRequired[Card]


class PathExercise(TypedDict):
    id: str
    title: str
    difficulty: str
    state: str
    best: int | None
    max: int | None


class PathRow(TypedDict):
    id: str
    title: str
    summary: str
    total: int
    solved: int
    exercises: list[PathExercise]
    next: PathExercise | None            # the first one not solved yet, in the order of the path


class PathList(TypedDict):
    paths: list[PathRow]


class SubmissionRow(TypedDict):
    stamp: str
    at: str
    state: str
    score: int | None
    max: int | None
    passed: int | None
    total: int | None
    ms: int | None


class SubmissionDetail(SubmissionRow):
    code_shared: bool
    code: NotRequired[str]               # the one file that was submitted
    files: NotRequired[dict[str, str]]   # or, for an exercise of several files, each editable file


class SubmissionResult(TypedDict):
    """One shape for both ways of calling get_submission: `submissions` (newest first, at most the 50 the app lists) without a stamp, `submission` with one."""
    exercise: str
    total: NotRequired[int]
    submissions: NotRequired[list[SubmissionRow]]
    submission: NotRequired[SubmissionDetail]
    note: NotRequired[str]


class ModuleProgress(TypedDict):
    module: str
    total: int
    solved: int
    attempted: int                       # tried and not solved yet
    new: int


class Today(TypedDict):
    id: str
    title: str
    difficulty: str
    minutes: int | None
    why: str
    status: str                          # pending | tried | solved


class Progress(TypedDict):
    total_exercises: int
    solved: int
    attempted: int
    new: int
    modules: list[ModuleProgress]
    streak: int
    active_today: bool
    today: NotRequired[Today]


# ---------------------------------------------------------------- small helpers
def _s(v: Any, default: str = "") -> str:
    return v if isinstance(v, str) else default


def _i(v: Any) -> int | None:
    return v if isinstance(v, int) and not isinstance(v, bool) else None


def _list(v: Any) -> list:
    return v if isinstance(v, list) else []


def _strs(v: Any) -> list[str]:
    return [x for x in _list(v) if isinstance(x, str)]


def cut(text: str, cap: int, notes: list[str] | None = None, what: str = "text") -> str:
    """The text, or its first `cap` characters with a note (when there is somewhere to put it) saying that it was cut."""
    if len(text) <= cap:
        return text
    if notes is not None:
        notes.append(f"The {what} is {len(text)} characters long and was cut at {cap}: read the rest in the app.")
    return text[:cap]


def difficulty_of(p: dict) -> str:
    d = p.get("difficulty")
    return d if d in LEVELS else "none"


def legend_of(p: dict) -> str:
    """What the app's lists write after a title: the platform where the idea was seen, or *Original* for what the project wrote; nothing for the person's own."""
    platform = " ".join(_s(p.get("platform")).split())
    return platform or ("" if p.get("source") == "user" else "Original")


def _rank(p: dict) -> int:
    d = difficulty_of(p)
    return LEVELS.index(d) if d in LEVELS else len(LEVELS)


def order_key(p: dict) -> tuple:
    """The order of the app's own lists: easy to hard, then short to long, then by id (so ties are always the same)."""
    return (_rank(p), _i(p.get("time_limit_min")) or 0, _s(p.get("id")))


def _entry(progress: Any, pid: str) -> dict | None:
    """What `/api/progress` says about one exercise, or None (nothing yet, or an answer that is not the shape it promises)."""
    table = progress.get("exercises") if isinstance(progress, dict) else None
    e = table.get(pid) if isinstance(table, dict) else None
    return e if isinstance(e, dict) else None


def state_of(progress: Any, pid: str) -> str:
    e = _entry(progress, pid)
    s = e.get("state") if e else None
    return s if s in ("solved", "attempted") else "new"


def _best(progress: Any, pid: str) -> tuple[int | None, int | None, int]:
    e = _entry(progress, pid)
    if not e:
        return None, None, 0
    return _i(e.get("best")), _i(e.get("max")), _i(e.get("attempts")) or 0


def row_of(p: dict, progress: dict) -> ExerciseRow:
    pid = _s(p.get("id"))
    best, top, attempts = _best(progress, pid)
    return {"id": pid, "title": _s(p.get("title")), "module": _s(p.get("module")), "difficulty": difficulty_of(p), "minutes": _i(p.get("time_limit_min")),
            "legend": legend_of(p), "kind": _s(p.get("kind"), "code"), "language": _s(p.get("language")), "tags": _strs(p.get("tags")),
            "source": _s(p.get("source"), "builtin"), "state": state_of(progress, pid), "best": best, "max": top, "attempts": attempts}


# ---------------------------------------------------------------- list_exercises
def list_exercises(problems: list, progress: dict, *, module: str | None = None, difficulty: str | None = None, state: str | None = None,
                   topic: str | None = None, query: str | None = None, limit: int = DEFAULT_LIMIT, offset: int = 0) -> ExerciseList:
    items = sorted((p for p in _list(problems) if isinstance(p, dict) and p.get("id")), key=order_key)
    modules: dict[str, int] = {}
    for p in items:
        modules[_s(p.get("module"))] = modules.get(_s(p.get("module")), 0) + 1
    rows = [row_of(p, progress) for p in items]
    keep = []
    for row in rows:
        if module and row["module"].lower() != module.strip().lower():
            continue
        if difficulty and row["difficulty"] != difficulty:
            continue
        if state and row["state"] != state:
            continue
        if topic and not any(topic.strip().lower() in t.lower() for t in row["tags"]):
            continue
        if query:
            hay = " ".join([row["id"], row["title"], row["legend"], row["module"], *row["tags"]]).lower()
            if not all(word in hay for word in query.lower().split()):
                continue
        keep.append(row)
    limit = max(1, min(MAX_LIMIT, limit if isinstance(limit, int) else DEFAULT_LIMIT))
    offset = max(0, offset if isinstance(offset, int) and not isinstance(offset, bool) else 0)
    page = keep[offset:offset + limit]
    more = offset + len(page) < len(keep)
    return {"total": len(keep), "shown": len(page), "offset": offset, "next_offset": offset + len(page) if more else None, "exercises": page, "modules": modules}


# ---------------------------------------------------------------- get_exercise
def exercise(row: dict | None, payload: dict, language: str) -> Exercise:
    """`row` is the exercise's line in the app's list (it has the module), `payload` what `GET /api/problems/{id}` says."""
    notes: list[str] = []
    row = row or {}
    out: Exercise = {
        "id": _s(payload.get("id")), "title": _s(payload.get("title")), "module": _s(row.get("module")),
        "difficulty": difficulty_of(payload), "minutes": _i(payload.get("time_limit_min")),
        "legend": legend_of({**payload, **row}), "kind": _s(payload.get("kind"), "code"),
        "language": _s(payload.get("language")), "source": _s(payload.get("source"), "builtin"), "license": _s(payload.get("license")),
        "tags": _strs(payload.get("tags")), "domain": _s(payload.get("domain")),
        "constraints": _strs(payload.get("constraints")), "examples": [_example(e) for e in _list(payload.get("examples")) if isinstance(e, dict)],
        "graded_tests": [{"title": _s(t.get("title")), "category": _s(t.get("category")), "points": _i(t.get("points")) or 0} for t in _list(payload.get("tests")) if isinstance(t, dict)],
        "hints": 0, "has_explained_solution": False, "concepts": [], "notes": notes,
    }
    if _s(payload.get("author")):
        out["author"] = _s(payload.get("author"))
    aids = payload.get("aids") if isinstance(payload.get("aids"), dict) else {}
    out["hints"] = _i(aids.get("hints")) or 0
    out["has_explained_solution"] = bool(aids.get("editorial"))
    out["concepts"] = [{"id": _s(c.get("id")), "title": _s(c.get("title"))} for c in _list(aids.get("concepts")) if isinstance(c, dict)]
    if isinstance(payload.get("io"), dict):
        out["signature"] = _signature(payload["io"])
    if payload.get("kind") == "quiz":
        out["questions"] = [{"id": _s(q.get("id")), "topic": _s(q.get("topic")), "code": _s(q.get("code"))} for q in _list(payload.get("questions")) if isinstance(q, dict)]
        return out
    out["statement"], out["statement_language"] = _pick(payload, "statement", language, notes, CAP_STATEMENT, "statement")
    if _s(payload.get("starter")):
        out["starter_code"] = cut(_s(payload.get("starter")), CAP_CODE, notes, "starter code")
    files = [f for f in _list(payload.get("files")) if isinstance(f, dict)]
    if files:
        out["files"] = [{"name": _s(f.get("name")), "editable": bool(f.get("editable")), "content": cut(_s(f.get("content")), CAP_CODE, notes, f"file {_s(f.get('name'))}")}
                        for f in files[:CAP_FILES]]
        if len(files) > CAP_FILES:
            notes.append(f"Only the first {CAP_FILES} of {len(files)} files are shown.")
    if _s(payload.get("lesson")) or _s(payload.get("lesson_es")):
        out["lesson"], _ = _pick(payload, "lesson", language, notes, CAP_LESSON, "lesson")
    if _s(payload.get("dataset")):
        out["dataset"] = _s(payload.get("dataset"))
    if _s(payload.get("engine")):
        out["engine"] = _s(payload.get("engine"))
    tables = [t for t in _list(payload.get("tables")) if isinstance(t, dict)]
    if tables:
        out["tables"] = [_table(t) for t in tables[:CAP_TABLES]]
        if len(tables) > CAP_TABLES:
            notes.append(f"Only the first {CAP_TABLES} of {len(tables)} tables are shown.")
    return out


def _example(e: dict) -> dict[str, Any]:
    """An example as the page shows it: what goes in, what comes out and why. Only these three keys, like every other thing this module copies."""
    return {k: e[k] for k in ("input", "output", "explanation") if k in e}


def _signature(io: dict) -> dict[str, Any]:
    """The method the person writes: its name, parameters, return type and whether the order of the result matters. Only these keys."""
    out: dict[str, Any] = {k: _s(io.get(k)) for k in ("method", "returns", "desc") if k in io}
    if "unordered" in io:
        out["unordered"] = bool(io.get("unordered"))
    if "params" in io:
        out["params"] = [{"name": _s(p.get("name")), "type": _s(p.get("type")), "desc": _s(p.get("desc"))} for p in _list(io.get("params")) if isinstance(p, dict)]
    return out


def _pick(payload: dict, key: str, language: str, notes: list[str], cap: int, what: str) -> tuple[str, str]:
    """The text in the language asked, or in the other one when the exercise has not been translated (and a note says so)."""
    en, es = _s(payload.get(key)), _s(payload.get(key + "_es"))
    text, lang = (es, "es") if language == "es" and es else (en, "en") if en else (es, "es")
    if language == "es" and lang != "es":
        notes.append(f"There is no Spanish {what}: this one is in English.")
    elif language == "en" and lang != "en":
        notes.append(f"There is no English {what}: this one is in Spanish.")
    return cut(text, cap, notes, what), lang


def _table(t: dict) -> dict:
    sample = t.get("sample") if isinstance(t.get("sample"), dict) else {}
    return {"name": _s(t.get("name")), "columns": [{"name": _s(c.get("name")), "type": _s(c.get("type"))} for c in _list(t.get("columns")) if isinstance(c, dict)],
            "sample": {"columns": _strs(sample.get("columns")), "rows": _list(sample.get("rows"))[:CAP_ROWS]}}


# ---------------------------------------------------------------- get_hint
def hint(payload: dict) -> Hint:
    n, total = _i(payload.get("n")) or 0, _i(payload.get("total")) or 0
    return {"n": n, "total": total, "text": _s(payload.get("text")), "next": n + 1 if n < total else None,
            "reminder": "Give this as a nudge in your own words. Offer the next hint only if the person asks for it." if n < total else
                        "This was the last hint. Do not write the solution: help the person use it."}


# ---------------------------------------------------------------- get_theory
def card_list(cards: Any) -> Theory:
    return {"cards": [{"id": _s(c.get("id")), "title": _s(c.get("title")), "tldr": _s(c.get("tldr"))} for c in _list(cards) if isinstance(c, dict)]}


def card(payload: dict) -> Theory:
    return {"card": _card(payload)}


def _card(payload: dict) -> Card:
    ex = payload.get("example") if isinstance(payload.get("example"), dict) else {}
    return {"id": _s(payload.get("id")), "title": _s(payload.get("title")), "tldr": _s(payload.get("tldr")), "when": _strs(payload.get("when")),
            "body": _s(payload.get("body")), "example": {k: _s(ex.get(k)) for k in ("code", "output", "note") if _s(ex.get(k))},
            "complexity": _s(payload.get("complexity")), "traps": _strs(payload.get("traps")),
            "sources": [{"title": _s(s.get("title")), "url": _s(s.get("url"))} for s in _list(payload.get("sources")) if isinstance(s, dict)],
            "exercises": [{"id": _s(p.get("id")), "title": _s(p.get("title")), "language": _s(p.get("language"))} for p in _list(payload.get("problems")) if isinstance(p, dict)]}


# ---------------------------------------------------------------- list_paths
def paths(payload: Any, problems: list, progress: dict, language: str) -> PathList:
    by_id = {p["id"]: p for p in _list(problems) if isinstance(p, dict) and isinstance(p.get("id"), str)}
    out: list[PathRow] = []
    for path in sorted((p for p in _list(_list_of(payload, "paths")) if isinstance(p, dict)), key=lambda p: (_i(p.get("order")) or 0, _s(p.get("id")))):
        items: list[PathExercise] = []
        for pid in _strs(path.get("exercises")):
            p = by_id.get(pid)
            if p is None:
                continue                                   # an id the bank no longer has is not an exercise to do
            best, top, _ = _best(progress, pid)
            items.append({"id": pid, "title": _s(p.get("title")), "difficulty": difficulty_of(p), "state": state_of(progress, pid), "best": best, "max": top})
        out.append({"id": _s(path.get("id")), "title": _loc(path.get("title"), language), "summary": _loc(path.get("summary"), language), "total": len(items),
                    "solved": sum(1 for i in items if i["state"] == "solved"), "exercises": items,
                    "next": next((i for i in items if i["state"] != "solved"), None)})
    return {"paths": out}


def _list_of(payload: Any, key: str) -> list:
    return payload.get(key) if isinstance(payload, dict) else []


def _loc(v: Any, language: str) -> str:
    if isinstance(v, dict):
        return _s(v.get(language)) or _s(v.get("en")) or _s(v.get("es"))
    return _s(v)


# ---------------------------------------------------------------- get_submission
def submission_row(e: dict) -> SubmissionRow:
    return {"stamp": _s(e.get("id")), "at": _s(e.get("at")), "state": _s(e.get("state")), "score": _i(e.get("score")), "max": _i(e.get("max")),
            "passed": _i(e.get("passed")), "total": _i(e.get("total")), "ms": _i(e.get("ms"))}


def submissions(pid: str, payload: dict) -> SubmissionResult:
    items = [submission_row(e) for e in _list(payload.get("items")) if isinstance(e, dict)]
    out: SubmissionResult = {"exercise": pid, "total": _i(payload.get("total")) or len(items), "submissions": items}
    if not items:
        out["note"] = "No graded submission of this exercise yet: nothing to review. The person can submit from the app."
    return out


def submission(pid: str, payload: dict, share_code: bool) -> SubmissionResult:
    detail: SubmissionDetail = {**submission_row(payload), "code_shared": share_code}
    out: SubmissionResult = {"exercise": pid, "submission": detail}
    if not share_code:
        out["note"] = "The code of submissions is switched off in this server (--no-code): only the result is shown."
        return out
    code = _s(payload.get("code"))
    if payload.get("ext") == "json":                       # an exercise of several files: the submission is a JSON object {file name: text}
        try:
            files = json.loads(code)
        except ValueError:
            files = None
        if isinstance(files, dict):
            detail["files"] = {k: cut(v, CAP_CODE) for k, v in list(files.items())[:CAP_FILES] if isinstance(k, str) and isinstance(v, str)}
            return out
    detail["code"] = cut(code, CAP_CODE)
    return out


# ---------------------------------------------------------------- my_progress
def progress(problems: list, prog: dict, daily: dict) -> Progress:
    items = [p for p in _list(problems) if isinstance(p, dict) and p.get("id")]
    rows = [row_of(p, prog) for p in items]
    by_module: dict[str, ModuleProgress] = {}
    for r in rows:
        m = by_module.setdefault(r["module"], {"module": r["module"], "total": 0, "solved": 0, "attempted": 0, "new": 0})
        m["total"] += 1
        m["solved" if r["state"] == "solved" else "attempted" if r["state"] == "attempted" else "new"] += 1
    out: Progress = {"total_exercises": len(rows), "solved": sum(1 for r in rows if r["state"] == "solved"),
                     "attempted": sum(1 for r in rows if r["state"] == "attempted"), "new": sum(1 for r in rows if r["state"] == "new"),
                     "modules": sorted(by_module.values(), key=lambda m: m["module"]), "streak": _i(daily.get("streak")) or 0, "active_today": bool(daily.get("active_today"))}
    ch = daily.get("challenge") if isinstance(daily.get("challenge"), dict) else None
    if ch and ch.get("id"):
        p = next((p for p in items if p["id"] == ch["id"]), {})
        reason = ch.get("reason") if isinstance(ch.get("reason"), dict) else {}
        why = DAILY_WHY.get(_s(reason.get("kind")), "")
        if reason.get("kind") == "weak_module" and _s(reason.get("title")):
            why = f"Your weakest module so far: {_s(reason.get('title'))}."
        out["today"] = {"id": _s(ch.get("id")), "title": _s(p.get("title")), "difficulty": difficulty_of(p), "minutes": _i(p.get("time_limit_min")), "why": why,
                        "status": _s(ch.get("today"), "pending")}
    return out
