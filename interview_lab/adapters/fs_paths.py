"""ADAPTER (PathRepository port): preparation paths stored as JSON files, `bank/paths/<id>.json` (built-in) and `$ILAB_HOME/paths/<id>.json` (yours).

Built-in paths win over yours with the same id. A malformed or oversized file is skipped: one bad path must not break the page that lists them.
"""
from __future__ import annotations

import json
from pathlib import Path

from ..domain import paths

MAX_BYTES = 20_000                                  # a path is a title, a summary and a list of ids


class FsPaths:
    def __init__(self, root: Path, home: Path):
        self.sources = (Path(root) / "bank" / "paths", Path(home) / "paths")

    def all(self) -> list:
        """Every usable path, cleaned, sorted by `order` and then by id."""
        found = {}
        for base in self.sources:
            if not base.is_dir():
                continue
            for f in sorted(base.glob("*.json")):
                if f.stem in found or not paths.ID_RE.match(f.stem):
                    continue
                try:
                    if not f.is_file() or f.stat().st_size > MAX_BYTES:
                        continue
                    path = paths.clean_path(json.loads(f.read_text(encoding="utf-8")), f.stem)
                except (OSError, ValueError):
                    continue
                if path:
                    found[f.stem] = path
        return sorted(found.values(), key=lambda p: (p["order"], p["id"]))
