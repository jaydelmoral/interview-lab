"""APPLICATION: reading back what the person has submitted (spec 0012): the list of an exercise's graded submissions, one submission with its
code, and the progress of every exercise. Reading only: the code files, their summary files and the history are written when code is graded.

Nothing here builds a path from anything but a validated exercise id and a validated stamp."""
from __future__ import annotations

import json
import re
from pathlib import Path

from ..domain import submissions as rules
from .errors import NotFound

CODE_FILE = re.compile(r"^(\d{8}-\d{6}(?:-\d{1,3})?)\.(java|sql|json|txt)$")      # the summary file is `<stamp>.report.json`: it does not match
LOADABLE = {"java", "sql", "txt"}                                                 # one text that goes back into the editor (a multi-file submission is JSON)


class SubmissionService:
    def __init__(self, attempts_dir: Path, history, profile: str, max_code: int):
        self.dir, self.history, self.profile, self.max_code = Path(attempts_dir), history, profile, max_code

    # ---- progress of every exercise the person has submitted (the catalog and the kits read it)
    def progress(self) -> dict:
        by = {}
        for r in self._records():
            by.setdefault(r["problem_id"], []).append(r)
        exercises = {pid: rules.progress_of(rs) for pid, rs in by.items()}
        return {"exercises": exercises, "solved": sum(1 for v in exercises.values() if v["state"] == "solved"), "attempted": len(exercises)}

    # ---- the submissions of one exercise
    def list(self, pid) -> dict:
        entries = self._entries(self._valid(pid))
        return {"items": [self._public(e) for e in entries[:rules.MAX_LISTED]], "total": len(entries)}

    def has_submission(self, pid) -> bool:
        """The rule behind the lock of the solution (spec 0018, D2): the same count that the list above reports, `total > 0`."""
        try:
            return bool(self._entries(self._valid(pid)))
        except NotFound:
            return False

    def get(self, pid, stamp) -> dict:
        pid = self._valid(pid)
        entry = next((e for e in self._entries(pid) if e["id"] == stamp), None)
        if entry is None:
            raise NotFound("not found")
        try:
            code = entry["path"].read_text(encoding="utf-8", errors="replace")[:self.max_code]
        except OSError:
            raise NotFound("not found")
        return {**self._public(entry), "code": code, "loadable": entry["ext"] in LOADABLE}

    # ---- internals
    @staticmethod
    def _valid(pid) -> str:
        if not isinstance(pid, str) or not rules.PROBLEM_ID.match(pid):
            raise NotFound("not found")
        return pid

    def _records(self) -> list:
        try:
            return self.history.attempts(self.profile) if self.history else []
        except Exception:                                    # noqa: BLE001: the history is a convenience here, never a reason to fail
            return []

    def _files(self, pid: str) -> list:
        folder = self.dir / pid
        if not folder.is_dir():
            return []
        out = []
        for p in folder.iterdir():
            m = CODE_FILE.match(p.name)
            if m and p.is_file() and rules.stamp_time(m.group(1)):
                out.append((m.group(1), m.group(2), p))
        return out

    @staticmethod
    def _summary(path: Path):
        """The summary written beside the code when it was graded, or None (an older submission, or an unreadable file)."""
        try:
            d = json.loads(path.with_name(path.stem + ".report.json").read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return None
        ok = isinstance(d, dict) and all(isinstance(d.get(k), int) and not isinstance(d.get(k), bool) for k in ("score", "max", "passed", "total"))
        return d if ok else None

    def _entries(self, pid: str) -> list:
        """Newest first. Each has the result from its summary file, else from the history by time, else none."""
        files = self._files(pid)
        sums = {stamp: self._summary(path) for stamp, _, path in files}
        matched = rules.match_history([(stamp, rules.stamp_time(stamp)) for stamp, _, _ in files if sums[stamp] is None],
                                      [r for r in self._records() if r["problem_id"] == pid])
        entries = []
        for stamp, ext, path in files:
            d = sums[stamp] or matched.get(stamp) or {}
            score, top = d.get("score"), d.get("max")
            entries.append({"id": stamp, "at": rules.stamp_time(stamp).strftime("%Y-%m-%d %H:%M:%S"), "ext": ext, "path": path,
                            "state": rules.state_of(score, top, d.get("compiled")), "score": score, "max": top,
                            "passed": d.get("passed"), "total": d.get("total"), "ms": d.get("ms")})
        entries.sort(key=lambda e: (e["at"], e["id"]), reverse=True)
        return entries

    @staticmethod
    def _public(entry: dict) -> dict:
        return {k: v for k, v in entry.items() if k != "path"}
