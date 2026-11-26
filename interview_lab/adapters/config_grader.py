"""ADAPTER (CodeGrader port): grades "fix the file" exercises (Dockerfile, docker compose, Kubernetes manifests) by reading the file.

The submission is parsed (a syntax problem is reported like a compile error) and each test of the exercise names a rule from
`domain/configfiles.py` (`meta["rules"][test id] = {"rule": ..., "args": {...}}`). Nothing is executed: no Docker, no cluster.
"""
from __future__ import annotations

import time
from pathlib import Path

from ..domain import configfiles

TXT = {"es": {"unreadable": "El archivo no se pudo leer", "skipped": "No se evaluó: el archivo tiene un error de sintaxis", "line": "línea"},
       "en": {"unreadable": "The file could not be read", "skipped": "Not checked: the file has a syntax error", "line": "line"}}


class ConfigGrader:
    def __init__(self, problems):
        self.problems = problems

    def grade(self, pid: str, source: Path, lang: str = "es") -> dict:
        t = TXT["en" if lang == "en" else "es"]
        meta = self.problems.meta(pid)
        report = {"problem": pid, "title": meta["title"], "solution": str(source), "lang": lang, "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
                  "compile": {"ok": True, "message": ""}, "tests": [], "score": 0, "max": 0}
        parsed = None
        try:
            parsed = configfiles.parse(meta["format"], Path(source).read_text())
        except configfiles.ConfigError as e:
            report["compile"] = {"ok": False, "message": (f"{t['line']} {e.line}: " if e.line else "") + e.message}
        for test in meta["tests"]:
            report["max"] += test["points"]
            why = test.get("fail_why_en") if lang == "en" and test.get("fail_why_en") else test["fail_why"]
            how = test.get("fail_how_en") if lang == "en" and test.get("fail_how_en") else test["fail_how"]
            entry = {"id": test["id"], "title": test["title"], "category": test["category"], "points": test["points"], "fail_why": why, "fail_how": how, "ms": 0}
            if parsed is None:
                entry.update(passed=False, detail=t["skipped"])
            else:
                rule = meta["rules"][test["id"]]
                passed, detail = configfiles.check(rule["rule"], parsed, rule.get("args"))
                entry.update(passed=passed, detail=detail)
            if entry["passed"]:
                report["score"] += test["points"]
            report["tests"].append(entry)
        return report
