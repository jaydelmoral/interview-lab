"""APPLICATION: the questions the person missed in their simulations, gathered across all of them (spec 0016). Reading only: the History already stores every
missed question with the simulation that missed it; this puts the repeats together, so that what is *kept* being missed shows."""
from __future__ import annotations

from ..domain import review


class ReviewService:
    def __init__(self, history, profile: str):
        self.history, self.profile = history, profile

    def questions(self) -> dict:
        questions, total = review.gather(self._runs())
        return {"questions": questions, "total": total}

    def _runs(self) -> list:
        """The finished simulations with their missed questions; none when the history cannot be read: it is a convenience here, never a reason to fail."""
        try:
            return self.history.runs(self.profile, with_details=True) if self.history else []
        except Exception:                                             # noqa: BLE001
            return []
