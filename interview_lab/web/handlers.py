"""WEB: route handlers. Thin translation between HTTP (paths, JSON) and application services."""
from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, Optional

from .. import API_VERSION, __version__
from ..application.errors import InvalidRequest, NotFound

STATIC_TYPES = {".png": "image/png", ".json": "application/json; charset=utf-8", ".js": "text/javascript; charset=utf-8", ".css": "text/css; charset=utf-8", ".ttf": "font/ttf", ".woff2": "font/woff2", ".svg": "image/svg+xml", ".map": "application/json"}
PAGES = {"/": "landing.html", "/index.html": "landing.html", "/practice": "index.html", "/catalog": "catalog.html", "/review": "review.html", "/exam": "exam.html", "/history": "history.html"}
ASSETS = {"/common.js", "/common.css", "/theme.js", "/assist.js", "/editor.js", "/workspace.js", "/assessment.js", "/exam.js", "/history.js", "/catalog.js", "/review.js", "/index.js", "/landing.js", "/fonts/Outfit-latin-400-600.woff2"}
EXAM_ID = re.compile(r"^\d{8}-\d{6}-[0-9a-f]{4}$")        # same shape as the ids the exam repository hands out
BRAND_FILE = re.compile(r"^/brand/([a-z0-9._-]+\.(?:png|json))$")


@dataclass
class Request:
    method: str
    path: str
    query: dict
    headers: object
    body: Optional[dict] = None
    lang: str = "es"
    params: dict = field(default_factory=dict)


@dataclass
class Response:
    status: int = 200
    body: object = None
    content_type: str = "application/json; charset=utf-8"

    def payload(self) -> bytes:
        if isinstance(self.body, bytes):
            return self.body
        if isinstance(self.body, str):
            return self.body.encode()
        return json.dumps(self.body, ensure_ascii=False).encode()


def lang_of(value) -> str:
    return "en" if value == "en" else "es"


class Handlers:
    """Holds the services (injected by the composition root) and exposes one method per endpoint."""

    def __init__(self, settings, analysis, exams, banks, practice, ai_enabled: bool, generator_name: str, history=None, runtimes=None, guides=None, assist=None,
                 submissions=None, paths=None, daily=None, review=None):
        self.s, self.analysis, self.exams, self.banks, self.practice, self.history, self.runtimes = settings, analysis, exams, banks, practice, history, runtimes
        self.guides, self.assist, self.submissions, self.paths, self.daily, self.review = guides, assist, submissions, paths, daily, review
        self.ai_enabled, self.generator_name = ai_enabled, generator_name
        self.web = settings.root / "web"

    # ---- pages and static files
    def page(self, req: Request) -> Response:
        return Response(200, (self.web / PAGES[req.path]).read_bytes(), "text/html; charset=utf-8")

    def asset(self, req: Request) -> Response:
        return Response(200, (self.web / req.path[1:]).read_bytes(), STATIC_TYPES[Path(req.path).suffix])

    def vendor_file(self, req: Request) -> Response:
        """Optional vendored Monaco editor (installed by tools/fetch_monaco.py, git-ignored). Read-only, confined to its folder."""
        base = (self.web / "vendor" / "monaco").resolve()
        rel = req.params["path"]
        f = (base / rel).resolve()
        if ".." in rel.split("/") or base not in f.parents or not f.is_file() or f.suffix not in STATIC_TYPES:
            raise NotFound("not found")
        return Response(200, f.read_bytes(), STATIC_TYPES[f.suffix])

    def brand_file(self, req: Request) -> Response:
        f = self.web / "brand" / req.params["file"]
        if not f.is_file():
            raise NotFound("not found")
        return Response(200, f.read_bytes(), STATIC_TYPES[f.suffix])

    def brand(self, req: Request):
        return json.loads((self.web / "brand" / "brand.json").read_text())

    # ---- profile / catalog
    def analyze(self, req: Request):
        b = req.body
        return self.analysis.analyze(text=b.get("text"), filename=str(b.get("filename", "")), data_b64=b.get("data"))

    def modules(self, req: Request):
        return self.exams.modules(req.lang, self.s.allow_fetch, self.ai_enabled) | {"generator": self.generator_name}

    # ---- exams
    def exams_list(self, req: Request):
        return self.exams.list()

    def exam_create(self, req: Request):
        cfg = {k: req.body.get(k) for k in ("seniority", "language", "version", "modules", "pace", "banks", "counts", "title", "avoid_recent", "template", "profile", "tasks", "minutes")}
        return self.exams.create(cfg, req.lang)

    def exam_get(self, req: Request):
        return self.exams.get_public(req.params["id"], req.lang)

    def exam_section(self, req: Request):
        return self.exams.grade_section(req.params["id"], req.body.get("section"), req.body.get("answers"), req.lang, req.body.get("attempt"))

    def exam_start(self, req: Request):
        return self.exams.start_section(req.params["id"], req.body.get("section"), req.body.get("attempt"), req.body.get("integrity"))

    def exam_code(self, req: Request):
        return self.exams.save_code(req.params["id"], req.body.get("section"), req.body.get("problem"), req.body.get("code"), req.body.get("attempt"))

    def exam_events(self, req: Request):
        return self.exams.record_integrity(req.params["id"], req.body.get("attempt"), req.body.get("counters"))

    def exam_complete(self, req: Request):
        return self.exams.complete_section(req.params["id"], req.body.get("section"), req.body.get("attempt"))

    def exam_progress(self, req: Request):
        return self.exams.progress(req.params["id"], req.query.get("attempt"))

    def assessment_plan(self, req: Request):
        def num(name, default):
            v = req.query.get(name)
            return int(v) if isinstance(v, str) and v.isdigit() else default if v is None else -1
        return self.exams.plan_assessment(req.query.get("profile", "rising"), num("tasks", 4), num("minutes", None))

    def exam_answers(self, req: Request):
        return self.exams.save_answers(req.params["id"], req.body.get("section"), req.body.get("answers"), req.body.get("attempt"))

    def exam_finish(self, req: Request):
        return self.exams.finish(req.params["id"], req.body.get("sections"), req.body.get("attempt"), req.lang, req.body.get("early"))

    # ---- memory banks
    def banks_list(self, req: Request):
        return self.banks.list()

    def bank_create(self, req: Request):
        b = req.body
        urls = [u for u in (b.get("urls") if isinstance(b.get("urls"), list) else []) if isinstance(u, str) and u.strip()]
        notes = b.get("notes") if isinstance(b.get("notes"), str) else ""
        return self.banks.create(str(b.get("title", ""))[:80], urls, notes)

    def bank_delete(self, req: Request):
        self.banks.delete(req.params["id"])
        return {"deleted": req.params["id"]}

    # ---- installed runtimes (read-only: the app never installs anything, see ADR-0019)
    def runtimes_list(self, req: Request):
        return self.runtimes.list(req.lang)

    # ---- history and analytics
    def history_overview(self, req: Request):
        exam = req.query.get("exam")
        if exam is not None and not EXAM_ID.match(exam):
            raise InvalidRequest("invalid exam id")
        return self.history.overview(exam)

    def history_run(self, req: Request):
        return self.history.run(int(req.params["id"]))

    # ---- free practice
    def problems_list(self, req: Request):
        return self.practice.list()

    def problem_get(self, req: Request):
        return self.practice.get(req.params["id"], req.lang)

    def grade_code(self, req: Request):
        b = req.body
        if b.get("dry") is True:                                   # the practice task of an assessment: graded, kept nowhere
            if b.get("exam") is not None or b.get("attempt") is not None:
                raise InvalidRequest("a practice grade belongs to no exam")
            return self.practice.grade_dry(b.get("problem"), b.get("code"), req.lang)
        target = self.exams.code_target(b.get("exam"), b.get("attempt"), b.get("problem"))    # None: plain free practice
        report = self.practice.grade_code(b.get("problem"), b.get("code"), req.lang)
        if target:
            self.exams.record_code(target, report, b.get("code"))
        return report

    def run_code(self, req: Request):
        return self.practice.run_code(req.body.get("problem"), req.body.get("code"), req.lang, req.body.get("cases"))

    def hint(self, req: Request):
        return self.guides.hint(req.params["id"], int(req.params["n"]), req.lang)

    def solution(self, req: Request):
        return self.guides.solution(req.params["id"], req.lang)

    def progress(self, req: Request):
        return self.submissions.progress()

    def version(self, req: Request):
        """Which app this is and which shape its answers have (spec 0018, D9): a client that needs a newer `api` can say so instead of failing on a missing field."""
        return {"app": __version__, "api": API_VERSION}

    def paths_list(self, req: Request):
        return self.paths.list()

    def daily_get(self, req: Request):
        return self.daily.today()

    def review_get(self, req: Request):
        return self.review.questions()

    def submissions_list(self, req: Request):
        return self.submissions.list(req.params["id"])

    def submission_get(self, req: Request):
        return self.submissions.get(req.params["id"], req.params["stamp"])

    def theory_list(self, req: Request):
        return self.guides.cards(req.lang)

    def theory_get(self, req: Request):
        return self.guides.card(req.params["id"], req.lang)

    def sql_run(self, req: Request):
        return self.practice.run_sql(req.body.get("problem"), req.body.get("query"))

    def assist_op(self, req: Request):
        return self.assist.analyze(req.body) if self.assist else {"available": False}

    def grade_quiz(self, req: Request):
        return self.practice.grade_quiz(req.body.get("problem"), req.body.get("answers"), req.lang)


def build_routes(h: Handlers) -> list:
    """(method, compiled path regex, handler, max JSON body bytes). The table IS the API surface (see docs/API.md)."""
    big, small = 4_500_000, 100_000
    r = lambda m, p, fn, limit=small: (m, re.compile("^" + p + "$"), fn, limit)   # noqa: E731
    return [
        *[r("GET", re.escape(p), h.page) for p in PAGES],
        *[r("GET", re.escape(p), h.asset) for p in ASSETS],
        r("GET", r"/brand/(?P<file>[a-z0-9._-]+\.(?:png|json))", h.brand_file),
    r("GET", r"/vendor/monaco/(?P<path>vs(?:/[A-Za-z0-9_.@-]+)+)", h.vendor_file),
        r("GET", "/api/brand", h.brand),
        r("GET", "/api/version", h.version),
        r("GET", "/api/modules", h.modules),
        r("GET", "/api/problems", h.problems_list),
        r("GET", r"/api/problems/(?P<id>[^/]+)", h.problem_get),
        r("GET", r"/api/problems/(?P<id>[^/]+)/hints/(?P<n>\d{1,2})", h.hint),
        r("GET", r"/api/problems/(?P<id>[^/]+)/solution", h.solution),
        r("GET", r"/api/problems/(?P<id>[^/]+)/submissions", h.submissions_list),
        r("GET", r"/api/problems/(?P<id>[^/]+)/submissions/(?P<stamp>\d{8}-\d{6}(?:-\d{1,3})?)", h.submission_get),
        r("GET", "/api/progress", h.progress),
        r("GET", "/api/paths", h.paths_list),
        r("GET", "/api/daily", h.daily_get),
        r("GET", "/api/review", h.review_get),
        r("GET", "/api/theory", h.theory_list),
        r("GET", r"/api/theory/(?P<id>[^/]+)", h.theory_get),
        r("GET", "/api/exams", h.exams_list),
        r("GET", "/api/assessment/plan", h.assessment_plan),
        r("GET", r"/api/exams/(?P<id>[^/]+)", h.exam_get),
        r("GET", r"/api/exams/(?P<id>[^/]+)/progress", h.exam_progress),
        r("GET", "/api/banks", h.banks_list),
    r("GET", "/api/runtimes", h.runtimes_list),
    r("GET", "/api/history", h.history_overview),
    r("GET", r"/api/history/runs/(?P<id>\d{1,12})", h.history_run),
        r("POST", "/api/analyze", h.analyze, big),
        r("POST", "/api/exams", h.exam_create),
        r("POST", r"/api/exams/(?P<id>[^/]+)/section", h.exam_section),
        r("POST", r"/api/exams/(?P<id>[^/]+)/start", h.exam_start),
        r("POST", r"/api/exams/(?P<id>[^/]+)/complete", h.exam_complete),
        r("POST", r"/api/exams/(?P<id>[^/]+)/answers", h.exam_answers),
        r("POST", r"/api/exams/(?P<id>[^/]+)/code", h.exam_code, 100_000),
        r("POST", "/api/assist", h.assist_op),
        r("POST", r"/api/exams/(?P<id>[^/]+)/events", h.exam_events),
        r("POST", r"/api/exams/(?P<id>[^/]+)/finish", h.exam_finish),
        r("POST", "/api/banks", h.bank_create),
        r("POST", "/api/sql/run", h.sql_run),
        r("POST", "/api/run", h.run_code),
        r("POST", "/api/grade", h.grade_code),
        r("POST", "/api/quiz", h.grade_quiz),
        r("DELETE", r"/api/banks/(?P<id>[^/]+)", h.bank_delete),
    ]
