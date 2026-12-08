"""DOMAIN (pure): today's challenge (spec 0015): the one exercise to practise today, chosen from what the person has already done and from nothing else.

The caller hands in the facts *as they were when the day began*, so the answer does not move during the day; nothing here reads a clock or a file.
  problem  = a summary from the list of exercises: {id, module, difficulty, tags, ...}
  progress = {problem_id: {state 'attempted'|'solved', best, max, ...}} from the attempts made before today (spec 0012)
  module   = {module, title, avg}: a module of the finished simulations, from `analytics.summarize` (weakest first)
  weak tag = {tag, count}: a topic of the questions missed in simulations, from `analytics.summarize`

The rules, the first that applies (an exercise is *left* when it is not solved):
  1. retake       exercises attempted and not solved, the closest to solved first;
  2. weak_module  the weakest module of the simulations that is below the passing line and has exercises left, the easiest first;
  3. start_easy   the easiest exercises left.
In each rule an exercise with topics the person missed goes first. The day then picks one of the first five of that ranking.
"""
from __future__ import annotations

from datetime import date
from typing import Optional

from .analytics import PASS_LINE
from .paths import DIFFICULTY_RANK

TOP_CHOICES = 5                                                      # the day picks among the first five of the ranking
MAX_TOPICS = 3                                                       # the missed topics a reason names
NO_DIFFICULTY = len(DIFFICULTY_RANK)                                 # a quiz (or an odd value) comes after the exercises that have a difficulty
EXERCISE_MODULE = {"sql": "sql-lab", "microservices": "microservices-lab", "devops": "containers-lab"}   # the simulation modules whose id differs from the exercises'


def _difficulty(problem: dict) -> int:
    return DIFFICULTY_RANK.get(problem.get("difficulty"), NO_DIFFICULTY)


def _closeness(progress: dict) -> float:
    """How near an attempted exercise is to solved: the best score over the maximum; 0 when there is no maximum."""
    top = progress.get("max") or 0
    return progress.get("best", 0) / top if top > 0 else 0.0


def _tags(problem: dict) -> list:
    tags = problem.get("tags")
    return [t for t in tags if isinstance(t, str)] if isinstance(tags, list) else []


def _weights(weak_tags: list) -> dict:
    return {t["tag"]: t["count"] for t in weak_tags}


def rank(problems: list, progress: dict, modules: list, weak_tags: list) -> Optional[tuple]:
    """`(candidates, reason)`: every exercise left, best first, and why that order (`{"kind": ...}`); None when every exercise is solved."""
    weak = _weights(weak_tags)

    def weight(p):                                                   # the missed topics an exercise has, counted by how many times they were missed
        return sum(weak.get(t, 0) for t in _tags(p))

    left = [(i, p, progress.get(p["id"])) for i, p in enumerate(problems) if (progress.get(p["id"]) or {}).get("state") != "solved"]
    if not left:
        return None
    retake = [x for x in left if x[2]]
    if retake:
        retake.sort(key=lambda x: (-weight(x[1]), -_closeness(x[2]), x[0]))
        return [p for _, p, _ in retake], {"kind": "retake"}
    for m in modules:
        if m.get("avg") is None or m["avg"] >= PASS_LINE:
            continue
        target = EXERCISE_MODULE.get(m["module"], m["module"])
        inside = [x for x in left if x[1].get("module") == target]
        if inside:
            inside.sort(key=lambda x: (-weight(x[1]), _difficulty(x[1]), x[0]))
            return [p for _, p, _ in inside], {"kind": "weak_module", "module": target, "title": m["title"], "avg": m["avg"]}
    left.sort(key=lambda x: (-weight(x[1]), _difficulty(x[1]), x[0]))
    return [p for _, p, _ in left], {"kind": "start_easy"}


def choose(problems: list, progress: dict, modules: list, weak_tags: list, day: date) -> Optional[dict]:
    """`{id, reason}` of the challenge of `day`, or None when there is nothing left to solve. The reason is codes and facts, never a sentence:
    the page writes it in its language."""
    ranked = rank(problems, progress, modules, weak_tags)
    if ranked is None:
        return None
    candidates, reason = ranked
    pool = candidates[:TOP_CHOICES]
    pick = pool[day.toordinal() % len(pool)]                         # the same all day, another one tomorrow
    weak = _weights(weak_tags)
    topics = sorted((t for t in set(_tags(pick)) if t in weak), key=lambda t: (-weak[t], t))[:MAX_TOPICS]
    return {"id": pick["id"], "reason": {**reason, "topics": topics}}


def today_state(problem_id: str, attempts_today: list) -> str:
    """`solved` when an attempt made today earned every point, `tried` when there is any attempt, `pending` otherwise (for that exercise only)."""
    mine = [a for a in attempts_today if a.get("problem_id") == problem_id]
    if any(a["max"] > 0 and a["score"] >= a["max"] for a in mine):
        return "solved"
    return "tried" if mine else "pending"
