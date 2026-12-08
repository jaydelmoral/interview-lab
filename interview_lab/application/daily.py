"""APPLICATION: today's challenge (spec 0015, ADR-0037). Reading only: nothing is stored. The challenge is a pure function of the history as it was when the day
began and of the date, so it does not move while the person works and needs no table; what *is* told live is whether it was done today and the streak."""
from __future__ import annotations

from datetime import date
from typing import Callable

from ..domain import analytics, daily
from ..domain import submissions as rules


class DailyService:
    def __init__(self, problems, history, profile: str, clock: Callable[[], date] = date.today):
        self.problems, self.history, self.profile, self.clock = problems, history, profile, clock

    def today(self) -> dict:
        day = self.clock()
        iso = day.isoformat()
        runs, attempts = self._read()
        past_runs = [r for r in runs if r["finished_at"][:10] < iso]
        past_attempts = [a for a in attempts if a["attempted_at"][:10] < iso]
        seen = analytics.summarize(past_runs, past_attempts, day)                    # the weak modules and topics as they were when today began
        by: dict = {}
        for a in past_attempts:
            by.setdefault(a["problem_id"], []).append(a)
        progress = {pid: rules.progress_of(rs) for pid, rs in by.items()}
        days = analytics.active_days(runs, attempts)                                 # the streak does count what was done today
        out = {"day": iso, "streak": analytics.streak_days(days, day), "active_today": iso in days, "challenge": None}
        pick = daily.choose(self.problems.list_summaries(), progress, seen["modules"], seen["weak_tags"], day)
        if pick:
            out["challenge"] = {**pick, "today": daily.today_state(pick["id"], [a for a in attempts if a["attempted_at"][:10] == iso])}
        return out

    def _read(self) -> tuple:
        """The finished simulations and the attempts; none when the history cannot be read: it is a convenience here, never a reason to fail."""
        try:
            if self.history:
                return self.history.runs(self.profile, with_details=True), self.history.attempts(self.profile)
        except Exception:                                                            # noqa: BLE001
            pass
        return [], []
