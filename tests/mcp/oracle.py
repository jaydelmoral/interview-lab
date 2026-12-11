"""The oracle of the no-leak test (spec 0018, D2): what an assistant must never be handed, built from the *files* of the bank and not from what the app serves.

A secret is a piece of text that is in a file only the author's side reads (the reference solution, the hidden tests and mutants, the explained solution of the guide,
the explanations of a quiz) and that is not in anything the app shows before a first submission. It is cut into windows of six words; a tool's answer leaks when it contains
one of them. Only words count (letters, digits and underscores), so that punctuation stuck to a word (`topWords("login`, `= "login`) never makes two equal texts differ. Words that also appear in public text (a statement, a given file, a hint, a theory card) are not secret: they are removed first, so a common phrase is never a
false alarm and a solution's own lines always are a true one."""
from __future__ import annotations

import json
import re
from pathlib import Path

WORDS, MIN_CHARS = 6, 20
SECRET_FILES = ("Harness.java",)
SECRET_DIRS = ("reference", "mutants")
SECRET_PREFIX = "solution."                       # solution.sql, solution.yaml, solution.Dockerfile
GUIDE_SECRET = ("approach", "complexity", "review")
QUIZ_SECRET = ("expected", "explanation", "explanation_en")       # an answer is a few characters ("true", "5"): no window can hold it, so the tests also check by key that none is returned


def norm(text: str) -> str:
    """The words of a text, one space between them."""
    return " ".join(re.findall(r"\w+", text))


def windows(text: str):
    words = text.split()
    for i in range(len(words) - WORDS + 1):
        w = " ".join(words[i:i + WORDS])
        if len(w) >= MIN_CHARS:
            yield w


def _json_strings(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for v in value.values():
            yield from _json_strings(v)
    elif isinstance(value, list):
        for v in value:
            yield from _json_strings(v)


def _read(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except (UnicodeDecodeError, OSError):
        return ""


class Oracle:
    def __init__(self, root: Path):
        self.root = Path(root)
        self.public: set[str] = set()                 # windows of everything the app shows without a submission
        self.secret_text: dict[str, str] = {}         # exercise id -> its secret text, as it is in the files
        for d in sorted((self.root / "problems").iterdir()):
            if d.is_dir() and (d / "meta.json").exists():
                self._exercise(d)
        for folder in ("theory", "paths"):
            for f in sorted((self.root / "bank" / folder).glob("*.json")):
                self.public.update(windows(norm(" ".join(_json_strings(json.loads(_read(f)))))))
        self.secret: dict[str, set[str]] = {pid: {w for w in windows(norm(text)) if w not in self.public} for pid, text in self.secret_text.items()}

    def _exercise(self, d: Path):
        pid, secret, public = d.name, [], []
        for f in sorted(p for p in d.rglob("*") if p.is_file()):
            rel = f.relative_to(d).as_posix()
            if rel == "guide.json":
                guide = json.loads(_read(f))
                secret += [t for k in GUIDE_SECRET for t in _json_strings(guide.get(k))]
                public += [t for k, v in guide.items() if k not in GUIDE_SECRET for t in _json_strings(v)]
            elif rel == "quiz.json":
                for q in json.loads(_read(f)):
                    secret += [t for k in QUIZ_SECRET for t in _json_strings(q.get(k))]
                    public += [t for k, v in q.items() if k not in QUIZ_SECRET for t in _json_strings(v)]
            elif rel in SECRET_FILES or rel.split("/")[0] in SECRET_DIRS or rel.startswith(SECRET_PREFIX):
                secret.append(_read(f))
            else:
                public.append(_read(f))
        self.public.update(windows(norm(" ".join(public))))
        self.secret_text[pid] = " ".join(secret)

    # ------------------------------------------------------------------ the question
    def leaks(self, text: str, pid: str | None = None) -> list[str]:
        """The secret windows found in `text`: those of one exercise, or of every exercise when `pid` is None (for answers that are about the whole bank)."""
        body = f" {norm(text)} "                     # padded, so that a window only matches whole words
        pids = [pid] if pid else list(self.secret)
        return [w for p in pids for w in self.secret.get(p, ()) if f" {w} " in body]
