"""APPLICATION: ports (interfaces) that the use cases depend on. Adapters implement them.

Using typing.Protocol keeps the dependency direction clean: services know these shapes, never the concrete adapters.
"""
from __future__ import annotations

from pathlib import Path
from typing import Optional, Protocol


class FetchError(Exception):
    """A link could not be fetched safely."""


class GenerationError(Exception):
    """A question generator could not produce usable items."""


class ProblemRepository(Protocol):
    def list_summaries(self) -> list: ...
    def find(self, pid: str) -> Optional[tuple]: ...             # (folder, "builtin"|"user") or None
    def meta(self, pid: str) -> Optional[dict]: ...
    def public(self, pid: str, lang: str) -> Optional[dict]: ...
    def quiz_questions(self, pid: str) -> list: ...
    def guide(self, pid: str) -> Optional[dict]: ...             # hints, concepts and approach of a problem (None: no guide)
    def reference_files(self, pid: str) -> list: ...             # [{"name", "code"}] the author's solution


class SubmissionLog(Protocol):
    def has_submission(self, pid: str) -> bool: ...              # the person has at least one graded submission of this exercise that the app kept (spec 0018, D2)


class TheoryRepository(Protocol):
    def ids(self) -> list: ...
    def get(self, card_id: str) -> Optional[dict]: ...           # a cleaned card (see domain/guide.py) or None


class PathRepository(Protocol):
    def all(self) -> list: ...                                   # cleaned preparation paths (see domain/paths.py), sorted by `order`


class Catalog(Protocol):
    def candidates(self) -> list: ...                           # items usable to build exams
    def counts(self) -> dict: ...
    def resolve(self, ref: dict) -> Optional[dict]: ...         # full item (with answers) for a ref


class ExamRepository(Protocol):
    def save(self, exam: dict) -> None: ...
    def load(self, exam_id: str) -> Optional[dict]: ...
    def list(self) -> list: ...
    def record_result(self, record: dict) -> None: ...
    def last_results(self) -> dict: ...


class AttemptRepository(Protocol):
    """Server-side state of one attempt at an exam: graded sections, best code scores, and the stored result."""
    def load(self, exam_id: str, attempt_id: str) -> Optional[dict]: ...
    def save(self, exam_id: str, attempt_id: str, state: dict) -> None: ...


class BankRepository(Protocol):
    def save(self, bank: dict) -> None: ...
    def list(self) -> list: ...
    def delete(self, bank_id: str) -> bool: ...


class UrlFetcher(Protocol):
    def fetch_text(self, url: str) -> tuple: ...                # (title, text, headings); raises FetchError


class QuestionGenerator(Protocol):
    name: str
    def generate(self, title: str, text: str, headings: list) -> list: ...   # raises GenerationError


class CodeGrader(Protocol):
    def grade(self, problem_id: str, source: Path, lang: str, only=None, capture: bool = False) -> dict: ...   # only/capture: the Run button on sample tests
    def play(self, problem_id: str, source: Path, cases: list, lang: str) -> dict: ...                         # the Run button on typed inputs (examples or custom)


class CodeAssist(Protocol):
    """Suggestions, parameter hints and hover for the code editor (spec 0008). It analyses text; it never runs it."""
    def available(self) -> bool: ...
    def analyze(self, request: dict) -> dict: ...      # {op, files, file, offset} -> the answer, or {"skipped": reason} when it could not answer


class ResultsLog(Protocol):
    def append(self, record: dict) -> None: ...


class HistoryRepository(Protocol):
    """Long-term record of finished exams and code/quiz attempts, per profile (a single local profile for now)."""
    def record_run(self, profile_id: str, run: dict) -> int: ...
    def record_attempt(self, profile_id: str, attempt: dict) -> None: ...
    def runs(self, profile_id: str, with_details: bool = True) -> list: ...          # oldest first
    def run(self, profile_id: str, run_id: int) -> Optional[dict]: ...
    def attempts(self, profile_id: str) -> list: ...                                  # oldest first


class PdfExtractor(Protocol):
    def available(self) -> bool: ...
    def extract(self, raw: bytes) -> str: ...                 # raises FetchError with a user-facing message
