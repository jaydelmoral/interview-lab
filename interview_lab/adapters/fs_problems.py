"""ADAPTER: problems stored as folders (built-in under problems/, yours under $ILAB_HOME/problems/)."""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Optional

from ..domain import guide as guides

ID_RE = re.compile(r"^[a-z0-9][a-z0-9-]{2,63}$")


class FsProblems:
    def __init__(self, root: Path, home: Path):
        self.sources = ((Path(root) / "problems", "builtin"), (Path(home) / "problems", "user"))
        self.common = Path(root) / "grader" / "common"          # the helpers the grader copies next to every submission

    def folders(self):
        for base, source in self.sources:
            if base.is_dir():
                for d in sorted(base.iterdir()):
                    if (d / "meta.json").exists() and ID_RE.match(d.name):
                        yield d, source

    def find(self, pid: str) -> Optional[tuple]:
        """Built-in problems win over user problems with the same id."""
        if not isinstance(pid, str) or not ID_RE.match(pid):      # a number or a list is simply not a problem id
            return None
        for base, source in self.sources:
            d = base / pid
            if (d / "meta.json").exists():
                return d, source
        return None

    def meta(self, pid: str) -> Optional[dict]:
        found = self.find(pid)
        return json.loads((found[0] / "meta.json").read_text()) if found else None

    def list_summaries(self) -> list:
        out = []
        for d, source in self.folders():
            try:
                m = json.loads((d / "meta.json").read_text())
                out.append({"id": m["id"], "title": m["title"], "time_limit_min": m["time_limit_min"], "tags": m["tags"],
                            "kind": m.get("kind", "code"), "language": m.get("language", "java"), "multi": bool(m.get("files")), "domain": m.get("domain", ""), "source": source,
                            "module": m.get("module", ""), "level": m.get("level", ""), "difficulty": m.get("difficulty") or guides.DIFFICULTY_OF_LEVEL.get(m.get("level")),
                            "has_es": (d / "problem.es.md").exists() or m.get("kind") == "quiz",
                            "platform": guides.platform_label(m.get("platform"))})
            except Exception:
                continue                  # a malformed user problem must not break the list
        return out

    def guide(self, pid: str) -> Optional[dict]:
        """The learning aids of a problem (`guide.json`), cleaned; None when there is none or it is unusable."""
        found = self.find(pid)
        f = found[0] / "guide.json" if found else None
        try:
            return guides.clean_guide(json.loads(f.read_text())) if f and f.is_file() else None
        except (OSError, ValueError):
            return None

    def reference_files(self, pid: str) -> list:
        """The author's solution, as [{"name", "code"}]: `reference/*` (Java), or `solution.*` (SQL, config files). Small files only."""
        found = self.find(pid)
        if not found:
            return []
        d = found[0]
        files = sorted((d / "reference").glob("*")) if (d / "reference").is_dir() else sorted(d.glob("solution.*"))
        out = []
        for f in files[:5]:
            try:
                if f.is_file() and f.stat().st_size <= 20_000:
                    out.append({"name": f.name, "code": f.read_text()})
            except (OSError, UnicodeDecodeError):
                continue
        return out

    def quiz_questions(self, pid: str) -> list:
        found = self.find(pid)
        return json.loads((found[0] / "quiz.json").read_text()) if found else []

    def public(self, pid: str, lang: str) -> Optional[dict]:
        found = self.find(pid)
        if not found:
            return None
        d, source = found
        m = json.loads((d / "meta.json").read_text())
        author = m.get("author")                                # whose text it is: an assistant that reads the exercise has to be able to tell (spec 0018)
        base = {"id": m["id"], "title": m["title"], "time_limit_min": m["time_limit_min"], "tags": m["tags"],
                "domain": m.get("domain", ""), "source": source, "license": m.get("license", ""), "author": author[:120] if isinstance(author, str) else ""}
        if m.get("kind") == "quiz":
            qs = json.loads((d / "quiz.json").read_text())
            return base | {"kind": "quiz", "questions": [
                {"id": q["id"], "topic": q.get("topic_en") if lang == "en" and q.get("topic_en") else q["topic"], "code": q["code"]} for q in qs]}
        es = d / "problem.es.md"
        language = m.get("language", "java")
        out = base | {"kind": "code", "language": language, "statement": (d / "problem.md").read_text(),
                      "statement_es": es.read_text() if es.exists() else None,
                      "starter": "" if m.get("files") else (d / (m.get("starter_file") or ("starter.sql" if language == "sql" else "starter.java"))).read_text(),
                      "tests": [{"title": t["title"], "category": t["category"], "points": t["points"]} for t in m["tests"]]}
        out |= guides.public_spec(m, lang)                    # difficulty, signature, constraints, examples, languages
        if m.get("files"):                                     # a small project: given files (read-only) and files to complete
            out["files"] = [{"name": f["name"], "editable": bool(f.get("editable")), "content": (d / "files" / f["name"]).read_text()} for f in m["files"]]
        if language == "sql":                                  # a short lesson card (concept + example) and the dataset's name
            read = lambda f: (d / f).read_text() if (d / f).exists() else None   # noqa: E731
            out |= {"lesson": read("lesson.md"), "lesson_es": read("lesson.es.md"), "dataset": m.get("dataset", ""), "engine": m.get("engine", "sqlite")}
        if language == "java":
            out["assist_files"] = self._given(d, m)
        return out

    def _given(self, d: Path, m: dict) -> list:
        """The classes the grader puts next to the person's code (the statement says they are "already defined for you"), as read-only
        sources for the editor's assist (spec 0009): the problem's `support` files except the hidden harness, and the grader's own helpers
        named in `assist_common`. Plain file names only: a name with a folder in it is ignored."""
        sources = [(d, n) for n in m.get("support", []) if n != "Harness.java"] + [(self.common, n) for n in m.get("assist_common", [])]
        out = []
        for base, name in sources:
            if isinstance(name, str) and name == Path(name).name and name.endswith(".java") and (base / name).is_file():
                out.append({"name": name, "text": (base / name).read_text()})
        return out
