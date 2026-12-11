"""WEB: composition root + HTTP server. Wires adapters into services and services into handlers."""
from __future__ import annotations

import atexit
import json
import logging
import os
import re
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlsplit

from ..adapters.anthropic_generator import AnthropicQuestionGenerator
from ..adapters.config_grader import ConfigGrader
from ..adapters.fs_catalog import FsCatalog
from ..adapters.fs_problems import FsProblems
from ..adapters.fs_repositories import FsAttemptRepository, FsBankRepository, FsExamRepository, JsonlLog
from ..adapters.fs_paths import FsPaths
from ..adapters.fs_theory import FsTheory
from ..adapters.java_assist import JavacAssist
from ..adapters.java_grader import JavaCodeGrader
from ..adapters.offline_generator import OfflineQuestionGenerator
from ..adapters.ollama_generator import OllamaQuestionGenerator
from ..adapters.pdf_text import PdftotextExtractor
from ..adapters.runtimes import RuntimeCatalog
from ..adapters.sql_engines import MariaDbEngine, SqliteEngine
from ..adapters.sql_grader import GraderRouter, SqlGrader, SqlSets
from ..adapters.sqlite_history import SqliteHistory
from ..adapters.web_fetcher import SafeUrlFetcher
from ..application.assist import AssistService
from ..application.daily import DailyService
from ..application.errors import AppError, Forbidden, InvalidRequest, NotFound, Unprocessable
from ..application.paths import PathService
from ..application.ports import GenerationError
from ..application.review import ReviewService
from ..application.services import PROFILE, AnalysisService, BankService, ExamService, GuideService, HistoryService, PracticeService
from ..application.submissions import SubmissionService
from ..config import Settings
from .handlers import Handlers, Request, Response, build_routes, lang_of
from .security import SECURITY_HEADERS, RequestGuard

log = logging.getLogger("interview_lab")
STATUS = {NotFound: 404, InvalidRequest: 400, Forbidden: 403, Unprocessable: 422}


def compose(settings: Settings, grader=None, assist=None) -> Handlers:
    """Composition root: the only place that knows which concrete adapter implements each port."""
    problems = FsProblems(settings.root, settings.home)
    sql_engines = {"sqlite": SqliteEngine()}
    if os.environ.get("ILAB_MARIADB_CONTAINER"):                    # optional: a MariaDB container, see docker-compose.yml (profile "mariadb")
        maria = MariaDbEngine()
        if maria.available():
            sql_engines["mariadb"] = maria
        else:
            log.warning("ILAB_MARIADB_CONTAINER is set but the MariaDB container is not ready (still starting, not running, or created without "
                        "docker/mariadb-init.sql): MariaDB exercises are not offered; restart the app once it is ready")
    sql_grader = SqlGrader(problems, SqlSets(settings.root, settings.home), sql_engines)
    catalog = FsCatalog(settings.root, settings.home, problems, settings.packs_dir, engines=lambda: set(sql_engines))
    offline = OfflineQuestionGenerator()
    generator, ai_enabled = offline, False
    if settings.ai_provider in ("anthropic", "ollama"):
        try:
            if settings.ai_provider == "ollama":
                generator = OllamaQuestionGenerator(settings.ollama_url, settings.ai_model, settings.ollama_allow_remote)
                log.info("local AI generator: ollama model %s", generator.model)
            else:
                generator = AnthropicQuestionGenerator(settings.ai_model)
            ai_enabled = True
        except GenerationError as e:
            log.warning("AI generator disabled: %s", e)
    history = SqliteHistory(settings.home / "ilab.db")
    history.import_legacy(settings.home / "runs", settings.home / "exams")      # one-time, idempotent
    submissions = SubmissionService(settings.home / "runs" / "attempts", history, PROFILE, settings.max_code_bytes)
    guides = GuideService(problems, FsTheory(settings.root, settings.home), submissions)      # the lock of the solution asks it (spec 0018)
    practice = PracticeService(problems, GraderRouter(problems, grader or JavaCodeGrader(settings.root, settings.home), sql_grader, ConfigGrader(problems)),
                               JsonlLog(settings.home / "runs" / "results.jsonl"), settings.home / "runs" / "attempts", settings.max_code_bytes, history, sql_grader, guides)
    if assist is None:                                                  # the helper JVM only starts at the first request, and ends with the server
        assist = JavacAssist(settings.root, enabled=settings.assist, idle_s=settings.assist_idle_s)
        atexit.register(assist.close)
    return Handlers(settings, AnalysisService(PdftotextExtractor()), ExamService(catalog, FsExamRepository(settings.home), FsAttemptRepository(settings.home), history, problems,
                                                                grade_code=practice.grade_code, max_code=settings.max_code_bytes),
                    BankService(FsBankRepository(settings.home), SafeUrlFetcher(), generator, offline, settings.allow_fetch),
                    practice, ai_enabled, generator.name, HistoryService(history), RuntimeCatalog(settings.root), guides, AssistService(assist, settings.max_code_bytes),
                    submissions,
                    PathService(FsPaths(settings.root, settings.home), problems), DailyService(problems, history, PROFILE),
                    ReviewService(history, PROFILE))


def make_server(settings: Settings, handlers: Handlers = None) -> ThreadingHTTPServer:
    h = handlers or compose(settings)
    routes = build_routes(h)
    guard = RequestGuard(settings.allowed_hosts)

    class RequestHandler(BaseHTTPRequestHandler):
        server_version = "interview-lab"

        def log_message(self, fmt, *args):
            pass

        def _send(self, resp: Response):
            data = resp.payload()
            self.send_response(resp.status)
            self.send_header("Content-Type", resp.content_type)
            self.send_header("Content-Length", str(len(data)))
            for k, v in SECURITY_HEADERS.items():
                self.send_header(k, v)
            self.end_headers()
            self.wfile.write(data)

        def _error(self, status, message, details=None):
            body = {"error": message}
            if details:
                body.update(details)
            self._send(Response(status, body))

        def _dispatch(self, method: str):
            if not guard.host_ok(self.headers) or (method != "GET" and not guard.origin_ok(self.headers)):
                return self._error(403, "origin not allowed")
            parts = urlsplit(self.path)
            query = {k: v[0] for k, v in parse_qs(parts.query).items()}
            for m, rx, fn, limit in routes:
                match = rx.match(parts.path)
                if m != method or not match:
                    continue
                req = Request(method, parts.path, query, self.headers, None, lang_of(query.get("lang")), match.groupdict())
                if method == "POST":
                    if not guard.is_json(self.headers):
                        return self._error(415, "application/json required")
                    try:
                        length = int(self.headers.get("Content-Length", "0"))
                        if length < 0:                         # read(-1) would block this thread until the client hangs up
                            return self._error(400, "invalid request")
                        if length > limit:
                            return self._error(413, "request too large")
                        req.body = json.loads(self.rfile.read(length))
                        assert isinstance(req.body, dict)
                    except Exception:
                        return self._error(400, "invalid request")
                    req.lang = lang_of(req.body.get("lang", query.get("lang")))
                try:
                    out = fn(req)
                    return self._send(out if isinstance(out, Response) else Response(200, out))
                except AppError as e:
                    return self._error(STATUS.get(type(e), 400), e.message, e.details)
                except Exception:                              # last resort: never take the server down
                    log.exception("unhandled error on %s %s", method, parts.path)
                    return self._error(500, "internal error")
            self._error(404, "not found")

        def do_GET(self):
            self._dispatch("GET")

        def do_POST(self):
            self._dispatch("POST")

        def do_DELETE(self):
            self._dispatch("DELETE")

    return ThreadingHTTPServer((settings.host, settings.port), RequestHandler)


def main(root) -> None:
    settings = Settings.from_env(root)
    (settings.home / "problems").mkdir(parents=True, exist_ok=True)
    (settings.home / "runs" / "attempts").mkdir(parents=True, exist_ok=True)
    try:
        settings.home.chmod(0o700)                           # your history and answers are not for other users of this computer
    except OSError:
        pass
    server = make_server(settings)
    print(f"interview-lab on http://{'localhost' if settings.host in ('127.0.0.1', '0.0.0.0') else settings.host}:{settings.port}  (Ctrl+C to quit)")
    print(f"your data: {settings.home}")
    if settings.host not in ("127.0.0.1", "::1", "localhost"):
        print(f"WARNING: listening on {settings.host}, not only on this computer. This server compiles and runs code: anyone who can "
              "reach the port can run code as your user. Keep it behind a loopback port mapping (see SECURITY.md).")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
