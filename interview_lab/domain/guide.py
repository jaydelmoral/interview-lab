"""DOMAIN (pure): which problems can Run on their samples, and the shape of the learning aids (a problem's guide and the theory cards).

Nothing here touches files or the network: the adapters read the JSON, these functions decide what is valid and what a page may see.
Text is stored per language as {"es": ..., "en": ...}; a missing language falls back to the other one instead of leaving a hole.
"""
from __future__ import annotations

import re

LANGS = ("es", "en")
ID_RE = re.compile(r"^[a-z0-9][a-z0-9-]{1,39}$")          # theory card ids, also used for the `concepts` of a problem
MIN_HINTS, MAX_HINTS = 2, 4
MAX_HINT, MAX_APPROACH, MAX_TLDR, MAX_BODY, MAX_ITEM, MAX_CODE = 1_200, 4_000, 400, 6_000, 400, 4_000
REVIEW_STATES = ("draft", "reviewed")


# ---------------------------------------------------------------- Run
def sample_test_ids(meta: dict) -> list:
    """The tests a Run executes: the ones marked `"sample": true`, else the one called `example` (the statement's own example), else none."""
    tests = meta.get("tests") or []
    marked = [t["id"] for t in tests if t.get("sample")]
    return marked or [t["id"] for t in tests if t.get("id") == "example"]


def _java_code(meta: dict) -> bool:
    return meta.get("kind", "code") == "code" and meta.get("language", "java") == "java" and meta.get("grader") != "rules"


def can_play(meta: dict) -> bool:
    """Typed inputs (the statement's examples, or the student's own) can run when the problem is one method of a Java class and says which in `io`."""
    io = meta.get("io")
    return _java_code(meta) and not meta.get("files") and isinstance(io, dict) and isinstance(io.get("method"), str) and isinstance(io.get("params"), list)


def can_run(meta: dict) -> bool:
    """A Run needs the JVM grader (not SQL, which has its own Run, nor the config-file checks) and either typed inputs or at least one sample test."""
    return _java_code(meta) and (can_play(meta) or bool(sample_test_ids(meta)))


MAX_CASES, MAX_LITERAL = 8, 2_000
DIFFICULTY_OF_LEVEL = {"jr": "easy", "mid": "medium", "sr": "hard"}
MAX_PLATFORM = 40


def platform_label(value) -> str:
    """Where the idea of an exercise was seen (spec 0017): a short plain label such as `CodeSignal`, shown in the lists. It is a label and never content:
    anything that is not a text becomes empty, spaces are tidied and it is cut to MAX_PLATFORM characters."""
    return " ".join(value.split())[:MAX_PLATFORM] if isinstance(value, str) else ""


def default_cases(meta: dict) -> list:
    """The statement's examples as runnable cases."""
    return [{"input": list(e["input"]), "expected": e["output"]} for e in meta.get("examples") or [] if isinstance(e, dict) and isinstance(e.get("input"), list) and isinstance(e.get("output"), str)]


def clean_cases(raw, meta: dict) -> list:
    """Cases sent by the page: [{"input": [one JSON literal per parameter], "expected": optional literal}]. Raises ValueError with a message that is safe to show."""
    params = len((meta.get("io") or {}).get("params") or [])
    if not isinstance(raw, list) or not 1 <= len(raw) <= MAX_CASES:
        raise ValueError(f"between 1 and {MAX_CASES} cases are needed")
    out = []
    for c in raw:
        inp = c.get("input") if isinstance(c, dict) else None
        if not isinstance(inp, list) or len(inp) != params or not all(isinstance(x, str) and len(x) <= MAX_LITERAL and "\0" not in x for x in inp):
            raise ValueError(f"each case needs {params} input value(s), written as text")
        exp = c.get("expected")
        if exp is not None and not (isinstance(exp, str) and len(exp) <= MAX_LITERAL and "\0" not in exp):
            raise ValueError("the expected output must be text")
        out.append({"input": list(inp), "expected": exp.strip() if isinstance(exp, str) and exp.strip() else None})
    return out


def public_spec(meta: dict, lang: str) -> dict:
    """The structured parts of a statement: difficulty, the signature (`io`), constraints and examples, in one language."""
    io = meta.get("io") if isinstance(meta.get("io"), dict) else None
    spec = {"difficulty": meta.get("difficulty") or DIFFICULTY_OF_LEVEL.get(meta.get("level")), "languages": list(meta.get("languages") or [meta.get("language", "java")]),
            "constraints": localized_list(meta.get("constraints"), lang)}
    if io:
        spec["io"] = {"method": io.get("method"), "returns": io.get("returns", ""), "unordered": bool(io.get("unordered")),
                      "params": [{"name": p.get("name", ""), "type": p.get("type", ""), "desc": localized(p.get("desc"), lang)} for p in io.get("params", []) if isinstance(p, dict)],
                      "desc": localized(io.get("desc"), lang)}
    spec["examples"] = [{"input": list(e["input"]), "output": e["output"], "explanation": localized(e.get("explanation"), lang)}
                        for e in meta.get("examples") or [] if isinstance(e, dict) and isinstance(e.get("input"), list) and isinstance(e.get("output"), str)]
    return spec


# ---------------------------------------------------------------- text helpers
def localized(value, lang: str) -> str:
    """`value` is {"es": ..., "en": ...} or a plain string; returns the requested language, else the other one, else ""."""
    if isinstance(value, str):
        return value
    if not isinstance(value, dict):
        return ""
    for k in (lang, *[x for x in LANGS if x != lang]):
        v = value.get(k)
        if isinstance(v, str) and v.strip():
            return v
    return ""


def localized_list(value, lang: str) -> list:
    """`value` is {"es": [...], "en": [...]}; returns the list of the requested language (or the other one), only strings."""
    if not isinstance(value, dict):
        return []
    for k in (lang, *[x for x in LANGS if x != lang]):
        v = value.get(k)
        if isinstance(v, list) and v:
            return [x for x in v if isinstance(x, str) and x.strip()]
    return []


def _text(value, limit: int) -> dict:
    """Keeps only the languages that carry a string, cut to `limit`."""
    return {k: value[k][:limit] for k in LANGS if isinstance(value, dict) and isinstance(value.get(k), str) and value[k].strip()}


def review_status(raw) -> str:
    status = raw.get("status") if isinstance(raw, dict) else raw
    return "reviewed" if status == "reviewed" else "draft"


# ---------------------------------------------------------------- a problem's guide
def clean_guide(raw):
    """What the app uses of a problem's guide.json. A malformed file never breaks the page: unusable parts are dropped, a non-object is no guide."""
    if not isinstance(raw, dict):
        return None
    hints = [_text(h, MAX_HINT) for h in (raw.get("hints") if isinstance(raw.get("hints"), list) else [])]
    concepts = [c for c in (raw.get("concepts") if isinstance(raw.get("concepts"), list) else []) if isinstance(c, str) and ID_RE.match(c)]
    return {"concepts": list(dict.fromkeys(concepts)), "hints": [h for h in hints if h][:MAX_HINTS], "approach": _text(raw.get("approach"), MAX_APPROACH),
            "complexity": _text(raw["complexity"], 160) if isinstance(raw.get("complexity"), dict) else (raw["complexity"][:160] if isinstance(raw.get("complexity"), str) else {}),
            "review": review_status(raw.get("review"))}


def guide_errors(raw, known_concepts) -> list:
    """Strict check for the validator: every problem of the repository must have a guide a student can trust."""
    if not isinstance(raw, dict):
        return ["guide.json must be an object"]
    errs = []
    hints = raw.get("hints")
    if not isinstance(hints, list) or not MIN_HINTS <= len(hints) <= MAX_HINTS:
        errs.append(f"hints: {MIN_HINTS} to {MAX_HINTS} levels are needed")
    else:
        for i, h in enumerate(hints, 1):
            errs += _both_languages(h, f"hints[{i}]", MAX_HINT)
    errs += _both_languages(raw.get("approach"), "approach", MAX_APPROACH)
    cx = raw.get("complexity")
    if isinstance(cx, dict):
        errs += _both_languages(cx, "complexity", 160)
    elif not isinstance(cx, str) or not cx.strip():
        errs.append("complexity: missing")
    concepts = raw.get("concepts")
    if not isinstance(concepts, list) or not concepts:
        errs.append("concepts: at least one theory card id")
    else:
        errs += [f"concepts: unknown theory card '{c}'" for c in concepts if c not in known_concepts]
    errs += _review_errors(raw.get("review"))
    return errs


# ---------------------------------------------------------------- theory cards
def clean_card(raw, card_id: str):
    """A theory card as the page uses it; None when the file is not an object."""
    if not isinstance(raw, dict):
        return None
    ex = raw.get("example") if isinstance(raw.get("example"), dict) else {}
    sources = [{"title": s["title"][:160], "url": s["url"]} for s in (raw.get("sources") if isinstance(raw.get("sources"), list) else [])
               if isinstance(s, dict) and isinstance(s.get("title"), str) and isinstance(s.get("url"), str) and s["url"].startswith("https://")]
    return {"id": card_id, "title": _text(raw.get("title"), 120), "tldr": _text(raw.get("tldr"), MAX_TLDR), "body": _text(raw.get("body"), MAX_BODY),
            "when": {k: v[:6] for k, v in ((k, localized_list(raw.get("when"), k)) for k in LANGS) if v},
            "traps": {k: v[:6] for k, v in ((k, localized_list(raw.get("traps"), k)) for k in LANGS) if v},
            "example": {"code": ex["code"][:MAX_CODE] if isinstance(ex.get("code"), str) else "", "output": ex["output"][:600] if isinstance(ex.get("output"), str) else "",
                        "note": _text(ex.get("note"), MAX_ITEM)},
            "complexity": _text(raw.get("complexity"), MAX_ITEM), "sources": sources[:5], "review": review_status(raw.get("review"))}


def card_errors(raw, card_id: str) -> list:
    """Strict check for the validator."""
    if not isinstance(raw, dict):
        return ["the card must be an object"]
    errs = [] if raw.get("id") == card_id and ID_RE.match(card_id) else [f"id must be '{card_id}' (the file name) and use lowercase letters, digits and hyphens"]
    for field, limit in (("title", 120), ("tldr", MAX_TLDR), ("body", MAX_BODY), ("complexity", MAX_ITEM)):
        errs += _both_languages(raw.get(field), field, limit)
    for field in ("when", "traps"):
        v = raw.get(field)
        if not isinstance(v, dict) or any(not isinstance(v.get(k), list) or not v[k] or not all(isinstance(x, str) and x.strip() and len(x) <= MAX_ITEM for x in v[k]) for k in LANGS):
            errs.append(f"{field}: a non-empty list of short strings in es and en")
        elif len(v["es"]) != len(v["en"]):
            errs.append(f"{field}: es and en must have the same number of items")
    ex = raw.get("example")
    if not isinstance(ex, dict) or not isinstance(ex.get("code"), str) or "class Demo" not in ex["code"] or not isinstance(ex.get("output"), str):
        errs.append("example: needs `code` (a complete `class Demo` with main) and the `output` it prints")
    srcs = raw.get("sources")
    if not isinstance(srcs, list) or not srcs or not all(isinstance(s, dict) and isinstance(s.get("title"), str) and str(s.get("url", "")).startswith("https://") for s in srcs):
        errs.append("sources: at least one official source with an https url")
    return errs + _review_errors(raw.get("review"))


def public_card(card: dict, lang: str, problems=()) -> dict:
    """The card in one language, plus the problems that use it."""
    ex = card["example"]
    return {"id": card["id"], "title": localized(card["title"], lang), "tldr": localized(card["tldr"], lang), "body": localized(card["body"], lang),
            "when": localized_list(card["when"], lang), "traps": localized_list(card["traps"], lang),
            "example": {"code": ex["code"], "output": ex["output"], "note": localized(ex["note"], lang)},
            "complexity": localized(card["complexity"], lang), "sources": card["sources"], "review": card["review"], "problems": list(problems)}


def concepts_for(meta: dict, guide, known) -> list:
    """The theory cards of a problem: the ones its guide names, or, without a guide, the cards whose id is one of its tags."""
    named = guide["concepts"] if guide else [t for t in (meta.get("tags") or []) if isinstance(t, str)]
    return [c for c in dict.fromkeys(named) if c in known]


# ---------------------------------------------------------------- shared checks
def _both_languages(value, name: str, limit: int) -> list:
    if not isinstance(value, dict):
        return [f"{name}: needs es and en"]
    errs = []
    for k in LANGS:
        v = value.get(k)
        if not isinstance(v, str) or not v.strip():
            errs.append(f"{name}.{k}: missing")
        elif len(v) > limit:
            errs.append(f"{name}.{k}: longer than {limit} characters")
    return errs


def _review_errors(raw) -> list:
    status = raw.get("status") if isinstance(raw, dict) else None
    return [] if status in REVIEW_STATES else ["review: {\"status\": \"draft\" | \"reviewed\", ...} is required"]
