"""ADAPTER (TheoryRepository port): theory cards stored as JSON files, `bank/theory/<id>.json` (built-in) and `$ILAB_HOME/theory/<id>.json` (yours).

Built-in cards win over yours with the same id. A malformed file is skipped: one bad card must not break the page that lists them.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Optional

from ..domain import guide


class FsTheory:
    def __init__(self, root: Path, home: Path):
        self.sources = (Path(root) / "bank" / "theory", Path(home) / "theory")

    def _file(self, card_id: str) -> Optional[Path]:
        if not isinstance(card_id, str) or not guide.ID_RE.match(card_id):
            return None
        for base in self.sources:
            f = base / (card_id + ".json")
            if f.is_file():
                return f
        return None

    def ids(self) -> list:
        found = {}
        for base in self.sources:
            if base.is_dir():
                for f in sorted(base.glob("*.json")):
                    if guide.ID_RE.match(f.stem):
                        found.setdefault(f.stem, f)
        return sorted(found)

    def get(self, card_id: str) -> Optional[dict]:
        f = self._file(card_id)
        if not f:
            return None
        try:
            return guide.clean_card(json.loads(f.read_text()), card_id)
        except (OSError, ValueError):
            return None
