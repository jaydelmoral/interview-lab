"""DOMAIN (pure): the general coding assessment (spec 0006): tiers, the clock, picking the tasks, the score, the integrity counters.

An assessment is an exam with one `coding` section of 1 to 6 tasks under one clock. Every task has a tier from 1 (easy) to 4 (hard);
the tier gives its time allowance and its weight. The score is ours (CodeSignal does not publish its weights) and is documented in the
"How you are scored" section and in ADR-0028.

Nothing here touches files, clocks or the JVM: the candidates and the numbers come from the caller.
"""
from __future__ import annotations

import hashlib
import json
import random
import time
from typing import Optional

TIER_MINUTES = {1: 10, 2: 15, 3: 20, 4: 25}        # time allowance of a task, by tier
TIER_LEVEL = {1: "jr", 2: "jr", 3: "mid", 4: "sr"}   # which problems a tier draws from
TIER_NAME = {1: "easy", 2: "easy-plus", 3: "medium", 4: "hard"}
PROFILES = ("rising", "easy", "medium", "hard")
MAX_TASKS = 6
MIN_MINUTES, MAX_MINUTES = 15, 180
SCALE, BASE, BONUS = 600, 570, 30                   # the score goes from 0 to 600: up to 570 for the tasks and up to 30 for finishing early
PASS_LINE = 360                                      # 60 % of the scale, the pass line of the rest of the product
PRACTICE_LEVEL = {"easy": "jr", "medium": "mid", "hard": "sr"}
TITLE = {"es": "Evaluación general de código", "en": "General coding assessment"}


class PoolTooSmall(ValueError):
    """There are not enough problems of a level to draw that many tasks without repeating one."""

    def __init__(self, level: str, need: int, have: int):
        super().__init__(f"{have} {level} problem(s) available, {need} needed")
        self.level, self.need, self.have = level, need, have


# ------------------------------------------------------------------ the plan: tiers and clock
def tiers_for(profile: str, n: int) -> list:
    """The tier of each task. `rising` with 4 tasks is 1, 2, 3, 4; with N tasks, `1 + floor(4 i / N)` (one task is a medium one)."""
    if profile == "easy":
        return [1] * n
    if profile == "medium":
        return [3] * n
    if profile == "hard":
        return [4] * n
    return [3] if n == 1 else [1 + (4 * i) // n for i in range(n)]


def default_minutes(tiers: list) -> int:
    """The sum of the tasks' allowances, but never under the shortest clock a person may choose (one easy task adds up to 10)."""
    return min(MAX_MINUTES, max(MIN_MINUTES, sum(TIER_MINUTES[t] for t in tiers)))


def plan(profile, tasks, minutes=None) -> dict:
    """Checks what the builder sent and returns {profile, tasks, tiers, default_minutes, minutes}. Raises ValueError with a message safe to show."""
    if profile not in PROFILES:
        raise ValueError("the difficulty must be one of: " + ", ".join(PROFILES))
    if isinstance(tasks, bool) or not isinstance(tasks, int) or not 1 <= tasks <= MAX_TASKS:
        raise ValueError(f"the number of tasks must be between 1 and {MAX_TASKS}")
    tiers = tiers_for(profile, tasks)
    default = default_minutes(tiers)
    if minutes is None:
        minutes = default
    elif isinstance(minutes, bool) or not isinstance(minutes, int) or not MIN_MINUTES <= minutes <= MAX_MINUTES:
        raise ValueError(f"the time must be between {MIN_MINUTES} and {MAX_MINUTES} minutes")
    return {"profile": profile, "tasks": tasks, "tiers": tiers, "default_minutes": default, "minutes": minutes}


# ------------------------------------------------------------------ building
def pick_tasks(tiers: list, candidates: list, language: str, version: Optional[int], rng: random.Random, age: dict) -> list:
    """The refs of the tasks, in order, each with its tier. A tier draws from the problems of its level (not seen recently first);
    inside a level the shorter problems go to the lower tier. Raises PoolTooSmall instead of repeating a problem."""
    need: dict = {}
    for t in tiers:
        need[TIER_LEVEL[t]] = need.get(TIER_LEVEL[t], 0) + 1
    drawn = {}
    for level, n in need.items():
        pool = [c for c in candidates if c["module"] == "coding" and c["level"] == level and language == "java" and not (version and c.get("min_java", 0) > version)]
        if len(pool) < n:
            raise PoolTooSmall(level, n, len(pool))
        key = lambda c: c["ref"]["t"] + ":" + str(c["ref"].get("id") or c["ref"].get("q"))   # noqa: E731 - the same key the exam uses
        fresh = [c for c in pool if key(c) not in age]
        rng.shuffle(fresh)
        old = [c for c in pool if key(c) in age]
        rng.shuffle(old)
        old.sort(key=lambda c: -age[key(c)])                  # the oldest exposure first
        drawn[level] = sorted((fresh + old)[:n], key=lambda c: (c["minutes"], key(c)))
    used = {level: 0 for level in drawn}
    refs = []
    for t in tiers:
        level = TIER_LEVEL[t]
        refs.append(drawn[level][used[level]]["ref"] | {"tier": t})
        used[level] += 1
    return refs


def build_exam(pl: dict, config: dict, candidates: list, now: Optional[float] = None, seen: Optional[list] = None, lang: str = "es") -> dict:
    """An exam definition (the same shape as `exam.build`) with one coding section; raises PoolTooSmall."""
    language = config.get("language") or "java"
    version = config.get("version") if isinstance(config.get("version"), int) and not isinstance(config.get("version"), bool) else None
    created = now if now is not None else time.time()
    exam_id = time.strftime("%Y%m%d-%H%M%S", time.localtime(created)) + "-" + hashlib.sha1(f"{created}assessment{json.dumps(pl, sort_keys=True)}".encode()).hexdigest()[:4]
    age: dict = {}
    for pos, keys in enumerate(seen or []):
        for k in keys:
            age.setdefault(k, pos)
    refs = pick_tasks(pl["tiers"], candidates, language, version, random.Random(exam_id), age)
    n = pl["tasks"]
    word = ("task" if n == 1 else "tasks") if lang == "en" else ("tarea" if n == 1 else "tareas")
    title = (config.get("title") or "").strip()[:120] or f"{TITLE.get(lang, TITLE['es'])} · {n} {word}"
    return {"id": exam_id, "created": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(created)), "title": title,
            "config": {"template": "assessment", "seniority": "any", "language": language, "version": version, "modules": ["coding"], "pace": "standard", "banks": [],
                       "avoid_recent": True, "profile": pl["profile"], "tasks": pl["tasks"], "tiers": pl["tiers"], "minutes": pl["minutes"]},
            "sections": [{"module": "coding", "title": TITLE, "minutes": pl["minutes"], "items": refs}], "notes": [], "total_minutes": pl["minutes"]}


def is_assessment(exam: dict) -> bool:
    return (exam.get("config") or {}).get("template") == "assessment"


# ------------------------------------------------------------------ the score
def _round(x: float) -> int:
    return int(x + 0.5)                                       # half up, not the banker's rounding of round()


def score(tasks: list, total_minutes: float, minutes_left: float, finished_early: bool) -> dict:
    """Our own formula (spec 0006). `tasks`: [{"tier": 1..4, "earned": points, "available": points, "submitted": bool}].

    - a task weighs its tier; its fraction is the points earned over the points available (partial credit by test points);
    - base = 570 x sum(weight x fraction) / sum(weight);
    - bonus = 30 x (time left / total time) x (base / 570), only when the person pressed Finish with a submission in every task;
    - score = base + bonus rounded half up, at most 600.
    """
    weights = [t["tier"] for t in tasks]
    fractions = [min(1.0, max(0.0, t["earned"] / t["available"])) if t.get("available") else 0.0 for t in tasks]
    total_weight = sum(weights) or 1
    weighted = sum(w * f for w, f in zip(weights, fractions)) / total_weight
    base = BASE * weighted
    eligible = bool(finished_early) and bool(tasks) and all(t.get("submitted") for t in tasks) and total_minutes > 0
    bonus = BONUS * max(0.0, min(1.0, minutes_left / total_minutes)) * weighted if eligible else 0.0
    return {"score": min(SCALE, _round(base + bonus)), "base": round(base, 1), "bonus": round(bonus, 1), "bonus_eligible": eligible, "weighted": round(weighted, 4),
            "tasks": [{"tier": w, "fraction": round(f, 4), "weighted": round(w * f / total_weight * BASE, 1)} for w, f in zip(weights, fractions)]}


def same_code(a: str, b: str) -> bool:
    """Two versions of the code that differ only in line endings or trailing blanks are the same code (and a blank one is the same as none)."""
    def norm(s) -> str:
        return "\n".join(line.rstrip() for line in str(s).replace("\r\n", "\n").split("\n")).strip()
    return norm(a) == norm(b)


def tier_name(tier: int) -> str:
    return TIER_NAME.get(tier, "medium")


# ------------------------------------------------------------------ integrity (informational counters, never text)
def clean_integrity(raw) -> dict:
    """The counters the page may send: whole numbers, clamped. Anything else is dropped."""
    limits = {"switches": 10_000, "away_ms": 86_400_000, "pastes": 10_000, "paste_chars": 10_000_000, "paste_max": 1_000_000}
    out = {}
    for k, cap in limits.items():
        v = raw.get(k) if isinstance(raw, dict) else None
        out[k] = min(cap, max(0, v)) if isinstance(v, int) and not isinstance(v, bool) else 0
    return out


def merge_integrity(old: Optional[dict], new: dict) -> dict:
    """Counters only grow: a late or repeated message never lowers what was already recorded."""
    base = old or {}
    return {k: max(int(base.get(k, 0)), int(new.get(k, 0))) for k in ("switches", "away_ms", "pastes", "paste_chars", "paste_max")}
