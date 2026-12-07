"""APPLICATION: the preparation paths (spec 0014). Reading only: the content is a folder of JSON files, and the progress of the person along a path is joined
by the page, from `GET /api/progress` (spec 0012) and the list of exercises, as in ADR-0035."""
from __future__ import annotations

from ..domain import paths as rules


class PathService:
    def __init__(self, paths, problems):
        self.paths, self.problems = paths, problems

    def list(self) -> dict:
        """Every path whose exercises exist, in order, each with only the exercises that exist (a premium exercise that is not installed is left out)."""
        known = {p["id"]: p for p in self.problems.list_summaries()}
        return {"paths": [p for p in (rules.public_path(path, known) for path in self.paths.all()) if p]}
