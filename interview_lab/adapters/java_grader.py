"""ADAPTER: code grader that compiles and runs the hidden tests on a JVM (CodeGrader port). Wraps grader/grade.py."""
from __future__ import annotations

import importlib.util
import os
from pathlib import Path


class JavaCodeGrader:
    def __init__(self, root: Path, home: Path):
        # grader/grade.py reads ILAB_HOME at import time; load a private copy bound to this home
        os.environ["ILAB_HOME"] = str(home)
        spec = importlib.util.spec_from_file_location("ilab_grade_" + str(abs(hash(str(home)))), Path(root) / "grader" / "grade.py")
        self._mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self._mod)

    def grade(self, problem_id: str, source: Path, lang: str = "es", only=None, capture: bool = False) -> dict:
        """`only` (test ids) and `capture` (the program's own output) are what the Run button uses; a Submit passes neither."""
        return self._mod.grade(problem_id, source, lang=lang, only=only, capture=capture)

    def play(self, problem_id: str, source: Path, cases: list, lang: str = "es") -> dict:
        """The Run button on typed inputs (examples or the student's own): the submission's method on each case, no hidden tests."""
        return self._mod.play(problem_id, source, cases, lang=lang)
