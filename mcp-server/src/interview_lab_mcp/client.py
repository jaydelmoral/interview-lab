"""The port to the running app (spec 0018, D1 and D7): GET only, a fixed list of path shapes, a size cap, a timeout, no redirects, loopback only.

This is the only module that touches the network, and it is small on purpose: whatever the server can ask of the app is written down here. It holds no secret and
asks for none. The messages of its errors are written for the assistant that will read them: they say what happened and what to do."""
from __future__ import annotations

import http.client
import json
import re
import urllib.error
import urllib.parse
import urllib.request

from . import __version__

DEFAULT_URL = "http://127.0.0.1:8765"
DEFAULT_TIMEOUT = 10.0
MAX_BYTES = 2_000_000                 # one answer of the app: the biggest real one (the list of exercises) is a small part of this
LOOPBACK = ("127.0.0.1", "localhost", "::1")
LANGUAGES = ("en", "es")
API_SUPPORTED = 1                     # the `api` that `GET /api/version` reports and that this server knows how to read

_ID = r"[a-z0-9][a-z0-9-]{2,63}"      # the ids of exercises, as the app validates them
_CARD = r"[a-z0-9][a-z0-9-]{1,39}"    # the ids of theory cards
_STAMP = r"\d{8}-\d{6}(?:-\d{1,3})?"  # the time of a submission
# The eleven shapes of path this server may ask for. `/api/problems/{id}/solution` is not one of them, on purpose: nothing here can fetch a solution.
# They are matched with `fullmatch`: with `^...$`, `$` would also accept a trailing newline.
ALLOWED = tuple(re.compile(p) for p in (
    r"/api/version",
    r"/api/problems",
    rf"/api/problems/{_ID}",
    rf"/api/problems/{_ID}/hints/\d{{1,2}}",
    rf"/api/problems/{_ID}/submissions",
    rf"/api/problems/{_ID}/submissions/{_STAMP}",
    r"/api/theory",
    rf"/api/theory/{_CARD}",
    r"/api/paths",
    r"/api/progress",
    r"/api/daily",
))
_ID_RE, _CARD_RE, _STAMP_RE = re.compile(_ID), re.compile(_CARD), re.compile(_STAMP)


def is_id(value: object) -> bool:
    """Is it the id of an exercise, as the app writes them?"""
    return isinstance(value, str) and _ID_RE.fullmatch(value) is not None


def is_card(value: object) -> bool:
    return isinstance(value, str) and _CARD_RE.fullmatch(value) is not None


def is_stamp(value: object) -> bool:
    return isinstance(value, str) and _STAMP_RE.fullmatch(value) is not None


def is_allowed(path: object) -> bool:
    """Is it one of the paths this server may ask the app for?"""
    return isinstance(path, str) and any(rx.fullmatch(path) for rx in ALLOWED)


class ClientError(Exception):
    """Base of what can go wrong; `str(e)` is a message that is safe to show to the assistant and to the person."""


class Unreachable(ClientError):
    """The app does not answer."""


class Refused(ClientError):
    """The request is not one this client may make (a programming error, or something an exercise tried to smuggle in)."""


class BadAnswer(ClientError):
    """The app answered with something that is not what it promises (not JSON, too big, a redirect)."""


class AppError(ClientError):
    """The app answered with an error status. `status` and `body` are what it said."""

    def __init__(self, status: int, message: str, body: dict):
        super().__init__(message)
        self.status, self.body = status, body


def check_url(url: str) -> str:
    """The base URL, normalised, or ValueError with the reason. Only `http`, only this computer: the app has no login and must never be reached across a network
    (an SSH tunnel is fine: its end on this computer *is* loopback)."""
    try:
        parts = urllib.parse.urlsplit(url.strip())
        host, port = parts.hostname, parts.port
    except ValueError:
        raise ValueError(f"ILAB_URL is not a valid URL: {url!r}") from None
    if parts.scheme != "http":
        raise ValueError(f"ILAB_URL must start with http:// (got {parts.scheme or 'no scheme'}): the app is served on this computer, without TLS")
    if (host or "").lower() not in LOOPBACK:
        raise ValueError(f"ILAB_URL must point to this computer (127.0.0.1, localhost or [::1]), not to {host!r}: the app has no login and must not be exposed")
    if parts.username or parts.password or parts.query or parts.fragment or parts.path not in ("", "/"):
        raise ValueError("ILAB_URL must be just the address, like http://127.0.0.1:8765")
    shown = f"[{host}]" if ":" in host else host.lower()
    return f"http://{shown}" + (f":{port}" if port else "")


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None                                       # the 3xx stays an error: an app on loopback never needs to send us elsewhere


class AppClient:
    def __init__(self, base_url: str = DEFAULT_URL, timeout: float = DEFAULT_TIMEOUT):
        self.base = check_url(base_url)
        self.timeout = timeout
        self._opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), _NoRedirect)       # no proxy from the environment: loopback is never proxied

    # ---- the one way out
    def get(self, path: str, lang: str | None = None) -> object:
        """The JSON the app answers to `GET path`. Raises ClientError (and only that)."""
        if not is_allowed(path):
            raise Refused(f"this server does not ask the app for {path!r}")
        if lang is not None and lang not in LANGUAGES:
            raise Refused(f"language must be one of {', '.join(LANGUAGES)}")
        url = self.base + path + (f"?lang={lang}" if lang else "")
        req = urllib.request.Request(url, method="GET", headers={"Accept": "application/json", "User-Agent": f"interview-lab-mcp/{__version__}"})
        try:
            with self._opener.open(req, timeout=self.timeout) as resp:
                raw = resp.read(MAX_BYTES + 1)
                ctype = resp.headers.get("Content-Type", "")
        except urllib.error.HTTPError as e:
            body = self._read_error(e)
            if 300 <= e.code < 400:
                raise BadAnswer("the app answered with a redirect, which this server never follows") from None
            message = body.get("error") if isinstance(body.get("error"), str) else f"HTTP {e.code}"
            raise AppError(e.code, message, body) from None
        except (urllib.error.URLError, OSError, TimeoutError, http.client.HTTPException) as e:      # nothing listening, refused, timed out, reset, cut short
            why = getattr(e, "reason", e)
            raise Unreachable(f"Interview Lab does not answer at {self.base} ({why}). Start the app (python3 server.py, or docker compose up) and try again; "
                              "if it listens elsewhere, set ILAB_URL.") from None
        if len(raw) > MAX_BYTES:
            raise BadAnswer(f"the app's answer is bigger than {MAX_BYTES} bytes: not read")
        if "json" not in ctype:
            raise BadAnswer(f"the app did not answer JSON ({ctype or 'no content type'}): is {self.base} really Interview Lab?")
        try:
            return json.loads(raw)
        except ValueError:
            raise BadAnswer("the app's answer is not valid JSON") from None

    @staticmethod
    def _read_error(e: urllib.error.HTTPError) -> dict:
        try:
            body = json.loads(e.read(64_000))
        except Exception:                                 # noqa: BLE001 - an error body that is not JSON is simply not used
            body = {}
        finally:
            e.close()
        return body if isinstance(body, dict) else {}

    # ---- what the tools need to know about the app they are talking to
    def check_version(self) -> dict:
        """`{app, api}` of the app, or a ClientError that says what to do. An app that does not report a version is older than this server needs."""
        try:
            v = self.get("/api/version")
        except AppError as e:
            if e.status == 404:
                raise BadAnswer("this Interview Lab is too old for this server (it does not report /api/version): update Interview Lab (git pull, then restart it)") from None
            raise
        if not isinstance(v, dict) or not isinstance(v.get("api"), int) or isinstance(v.get("api"), bool):
            raise BadAnswer("the app's /api/version is not what this server expects")
        if v["api"] > API_SUPPORTED:
            raise BadAnswer(f"this Interview Lab speaks api {v['api']} and this server knows api {API_SUPPORTED}: upgrade interview-lab-mcp (pip install -U interview-lab-mcp)")
        return v
