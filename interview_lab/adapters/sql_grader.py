"""ADAPTER (CodeGrader port): grades SQL exercises by running the student's query and a reference solution on two datasets.

An SQL exercise is a normal problem folder with `language: "sql"` in `meta.json`, its own `solution.sql` (the reference), `starter.sql`
and a `dataset` name pointing to `sqlsets/<name>/{schema.sql,data.sql,data_hidden.sql}`. The visible data is what the student sees;
the hidden data has the same shape and different rows, so a query that hard-codes the visible answer fails there.
"""
from __future__ import annotations

import re
import time
from pathlib import Path
from typing import Optional

from ..domain import sqlrules
from .sql_engines import SqlError

COMMENTS = re.compile(r"--[^\n]*|/\*.*?\*/", re.S)
CREATE_TABLE = re.compile(r"CREATE TABLE\s+(\w+)\s*\((.*?)\)\s*;", re.S | re.I)

TXT = {
    "es": {"no_run": "La consulta no se pudo ejecutar", "rows": "Se esperaban {e} filas y la consulta devolvió {g}.",
           "columns": "Se esperaban {e} columnas y la consulta devolvió {g}.",
           "values": "La fila {row} no coincide: se esperaba {expected} y se obtuvo {got}.",
           "hidden": "La consulta funciona con los datos de ejemplo pero falla con otros datos (que no se muestran).",
           "skipped": "No se ejecutó: la consulta tiene un error.", "static": "chequeo estático de la consulta", "unknown": "prueba desconocida"},
    "en": {"no_run": "The query could not run", "rows": "Expected {e} rows and the query returned {g}.",
           "columns": "Expected {e} columns and the query returned {g}.",
           "values": "Row {row} does not match: expected {expected} and got {got}.",
           "hidden": "The query works on the sample data but fails on other data (which is not shown).",
           "skipped": "Not run: the query has an error.", "static": "static check of the query", "unknown": "unknown test"},
}


class SqlSets:
    """The datasets: sqlsets/<name>/ under the product root (and, for your own exercises, under your workspace)."""

    def __init__(self, root: Path, home: Path):
        self.dirs = (Path(root) / "sqlsets", Path(home) / "sqlsets")

    def seeds(self, name: str, hidden: bool) -> list:
        if not isinstance(name, str) or not re.fullmatch(r"[a-z0-9][a-z0-9-]{1,40}", name):
            raise SqlError("unknown dataset")
        for d in self.dirs:
            if (d / name / "schema.sql").is_file():
                return [(d / name / "schema.sql").read_text(), (d / name / ("data_hidden.sql" if hidden else "data.sql")).read_text()]
        raise SqlError("unknown dataset")


class SqlGrader:
    def __init__(self, problems, sets: SqlSets, engines: dict):
        self.problems, self.sets, self.engines = problems, sets, engines

    def available_engines(self) -> set:
        return {name for name, e in self.engines.items() if e.available()}

    def _engine(self, meta: dict):
        e = self.engines.get(meta.get("engine", "sqlite"))
        if e is None:
            raise SqlError("this exercise needs an engine that is not enabled")
        return e

    def _meta(self, pid: str):
        found = self.problems.find(pid)
        if not found or self.problems.meta(pid).get("language") != "sql":
            raise SqlError("unknown exercise")
        return found[0], self.problems.meta(pid)

    # ---- the tables the student can query: names, columns and a few sample rows (read from our own schema script)
    def describe(self, pid: str) -> list:
        try:
            d, meta = self._meta(pid)
            engine = self._engine(meta)
            seeds = self.sets.seeds(meta["dataset"], hidden=False)
        except SqlError:
            return []
        out = []
        for name, body in CREATE_TABLE.findall(seeds[0]):
            columns = []
            for part in re.split(r",\s*(?![^()]*\))", body.strip()):
                words = part.split()
                if words and words[0].upper() not in ("PRIMARY", "FOREIGN", "UNIQUE", "CONSTRAINT", "KEY"):
                    columns.append({"name": words[0].strip('`"'), "type": words[1].upper() if len(words) > 1 else ""})
            try:
                sample = engine.run(seeds, f"SELECT * FROM {name} LIMIT 3")
            except SqlError:
                sample = {"columns": [], "rows": []}
            out.append({"name": name, "columns": columns, "sample": {"columns": sample["columns"], "rows": sample["rows"]}})
        return out

    # ---- "Run": the student's query on the visible data, nothing graded
    def run(self, pid: str, query: str) -> dict:
        try:
            d, meta = self._meta(pid)
            res = self._engine(meta).run(self.sets.seeds(meta["dataset"], hidden=False), query)
            return {"ok": True, **res}
        except SqlError as e:
            return {"ok": False, "error": str(e)}

    # ---- grading
    def grade(self, pid: str, source: Path, lang: str = "es") -> dict:
        t = TXT["en" if lang == "en" else "es"]
        d, meta = self._meta(pid)
        engine = self._engine(meta)
        query = Path(source).read_text()
        reference = (d / "solution.sql").read_text()
        ordered = bool(meta.get("ordered", False))
        report = {"problem": pid, "title": meta["title"], "solution": str(source), "lang": lang, "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
                  "compile": {"ok": True, "message": ""}, "tests": [], "score": 0, "max": 0}
        visible = self._outcome(engine, meta, reference, query, False, ordered)
        if visible["error"]:
            report["compile"] = {"ok": False, "message": visible["error"]}
        hidden = None
        cleaned = COMMENTS.sub(" ", query)
        for test in meta["tests"]:
            report["max"] += test["points"]
            why = test.get("fail_why_en") if lang == "en" and test.get("fail_why_en") else test["fail_why"]
            how = test.get("fail_how_en") if lang == "en" and test.get("fail_how_en") else test["fail_how"]
            entry = {"id": test["id"], "title": test["title"], "category": test["category"], "points": test["points"], "fail_why": why, "fail_how": how}
            static = meta.get("static_checks", {})
            if test["id"] in static:
                rule = static[test["id"]]
                passed = bool(re.search(rule, cleaned, re.I)) if isinstance(rule, str) else not re.search(rule["forbid"], cleaned, re.I)
                entry.update(passed=passed, ms=0, detail=t["static"])
            elif test["id"] == "sample":
                entry.update(self._verdict(visible, t, show=True))
            elif test["id"] == "hidden":
                if hidden is None:
                    hidden = self._outcome(engine, meta, reference, query, True, ordered) if not visible["error"] else visible
                entry.update(self._verdict(hidden, t, show=False))
            else:
                entry.update(passed=False, ms=0, detail=t["unknown"])
            if entry["passed"]:
                report["score"] += test["points"]
            report["tests"].append(entry)
        return report

    def _outcome(self, engine, meta, reference: str, query: str, hidden: bool, ordered: bool) -> dict:
        seeds = self.sets.seeds(meta["dataset"], hidden)
        expected = engine.run(seeds, reference)                      # the reference is ours: if it fails the exercise is broken, let it raise
        try:
            got = engine.run(seeds, query)
        except SqlError as e:
            return {"error": str(e), "why": None, "ms": 0}
        return {"error": None, "why": sqlrules.compare(expected["rows"], got["rows"], ordered), "ms": got["ms"]}

    @staticmethod
    def _verdict(o: dict, t: dict, show: bool) -> dict:
        if o["error"]:
            return {"passed": False, "ms": o["ms"], "detail": f"{t['no_run']}: {o['error']}" if show else t["skipped"]}
        if o["why"] is None:
            return {"passed": True, "ms": o["ms"], "detail": ""}
        if not show:
            return {"passed": False, "ms": o["ms"], "detail": t["hidden"]}
        w = o["why"]
        return {"passed": False, "ms": o["ms"], "detail": t[w["kind"]].format(e=w.get("expected"), g=w.get("got"), row=w.get("row"),
                                                                              expected=w.get("expected"), got=w.get("got"))}


class GraderRouter:
    """Sends a submission to the grader of its language: SQL to the SQL grader, everything else to the JVM grader."""

    def __init__(self, problems, java, sql: SqlGrader, config=None):
        self.problems, self.java, self.sql, self.config = problems, java, sql, config

    def grade(self, pid: str, source: Path, lang: str = "es", only=None, capture: bool = False) -> dict:
        meta = self.problems.meta(pid) or {}
        if only is not None:                                   # a Run: sample tests on the JVM only (SQL has its own Run, config files have none)
            return self.java.grade(pid, source, lang, only=only, capture=capture)
        if meta.get("grader") == "rules" and self.config:
            return self.config.grade(pid, source, lang)
        return (self.sql if meta.get("language") == "sql" else self.java).grade(pid, source, lang)

    def play(self, pid: str, source: Path, cases: list, lang: str = "es") -> dict:
        return self.java.play(pid, source, cases, lang)
