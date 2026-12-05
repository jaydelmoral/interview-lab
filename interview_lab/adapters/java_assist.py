"""ADAPTER: code assist on the JDK's own compiler, in a helper JVM that stays alive between requests (spec 0008, ADR-0030).

The helper (grader/assist/Assist.java) only ANALYSES text: it never writes class files and never loads or runs the person's code.
This adapter starts it at the first request, talks to it one JSON line at a time, restarts it when it fails and ends it when nobody
has used it for a while. Any trouble is reported as {"skipped": reason}: the editor then behaves as it did before assist existed.
Nothing the requests carry is logged.
"""
from __future__ import annotations

import json
import logging
import os
import queue
import shutil
import signal
import subprocess
import tempfile
import threading
import time
from pathlib import Path

log = logging.getLogger("ilab.assist")


class _StartFailed(Exception):
    pass


class _Process:
    """A helper JVM. A reader thread turns its stdout into a queue of lines; None in the queue means the helper is gone."""

    def __init__(self, cmd: list, cwd: str, env: dict):
        self.proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, cwd=cwd, env=env,
                                     start_new_session=os.name == "posix", text=True, encoding="utf-8", bufsize=1)
        self.lines: queue.Queue = queue.Queue()
        threading.Thread(target=self._pump, daemon=True).start()

    def _pump(self):
        try:
            for line in self.proc.stdout:
                self.lines.put(line)
        except (OSError, ValueError):
            pass
        self.lines.put(None)

    def send(self, line: str):
        self.proc.stdin.write(line + "\n")
        self.proc.stdin.flush()

    def recv(self, timeout: float):
        try:
            return self.lines.get(timeout=timeout)
        except queue.Empty:
            raise TimeoutError

    def alive(self) -> bool:
        return self.proc.poll() is None

    def kill(self):
        try:
            if os.name == "posix":
                os.killpg(self.proc.pid, signal.SIGKILL)         # the group created by start_new_session
            else:
                self.proc.kill()
        except (ProcessLookupError, PermissionError, OSError):
            pass
        try:
            self.proc.wait(3)
        except subprocess.TimeoutExpired:
            pass
        for stream in (self.proc.stdin, self.proc.stdout):
            try:
                stream.close()
            except (OSError, ValueError):
                pass


class JavacAssist:
    """CodeAssist port. Thread-safe: one request at a time (the helper is single-threaded); a request that cannot get its turn
    quickly is skipped, because by then the person has typed on and would not see its answer anyway."""

    def __init__(self, root, *, enabled: bool = True, idle_s: float = 300.0, call_timeout_s: float = 2.0, start_timeout_s: float = 10.0,
                 busy_wait_s: float = 0.3, heap_mb: int = 192, check_s: float = 30.0, clock=time.monotonic, spawn=None, which=shutil.which):
        self._helper = Path(root).resolve() / "grader" / "assist" / "Assist.java"       # absolute: the helper runs in its own folder
        self._enabled, self._idle_s, self._call_timeout_s, self._start_timeout_s = enabled, idle_s, call_timeout_s, start_timeout_s
        self._busy_wait_s, self._heap_mb, self._check_s, self._clock, self._which = busy_wait_s, heap_mb, check_s, clock, which
        self._spawn = spawn or (lambda cmd, cwd, env: _Process(cmd, cwd, env))
        self._lock = threading.Lock()
        self._closed = threading.Event()
        self._avail = None
        self._proc = None
        self._tmp = None
        self._reaper = None
        self._seq = 0
        self._last_used = 0.0
        self._failures: list = []
        self._rest_until = 0.0

    # ---- the port
    def available(self) -> bool:
        if self._avail is None:
            self._avail = bool(self._enabled and self._helper.is_file() and self._which("java") and self._which("javac"))
        return self._avail

    def analyze(self, request: dict) -> dict:
        if not self._lock.acquire(timeout=self._busy_wait_s):
            return {"skipped": "busy"}
        try:
            now = self._clock()
            if now < self._rest_until:
                return {"skipped": "resting"}
            try:
                proc = self._ensure_started()
            except _StartFailed:
                self._failed("start")
                return {"skipped": "unavailable"}
            self._seq += 1
            try:
                proc.send(json.dumps({"id": self._seq, **request}))             # ASCII escapes: positions and surrogates arrive exact
                answer = proc.recv(self._call_timeout_s)
            except TimeoutError:
                self._failed("timeout", kill=True)
                return {"skipped": "timeout"}
            except OSError:
                self._failed("crash", kill=True)
                return {"skipped": "crash"}
            if answer is None:
                self._failed("crash", kill=True)
                return {"skipped": "crash"}
            try:
                data = json.loads(answer)
            except ValueError:
                self._failed("garbled", kill=True)
                return {"skipped": "crash"}
            self._last_used = self._clock()
            if not isinstance(data, dict) or not data.get("ok"):
                self._failed("error")                                          # a request it could not answer: the process itself is fine
                return {"skipped": "error"}
            data.pop("id", None)
            data.pop("ok", None)
            return data
        finally:
            self._lock.release()

    def reap_if_idle(self) -> bool:
        """Ends the helper when nobody has used it for `idle_s` seconds. Called by the reaper thread (and by the tests)."""
        if not self._lock.acquire(blocking=False):
            return False                                                        # a request is in flight
        try:
            if self._proc is not None and self._clock() - self._last_used >= self._idle_s:
                self._stop()
                return True
            return False
        finally:
            self._lock.release()

    def close(self):
        self._closed.set()
        got = self._lock.acquire(timeout=3)
        try:
            self._stop()
        finally:
            if got:
                self._lock.release()

    # ---- the process
    def _ensure_started(self) -> _Process:
        if self._proc is not None and self._proc.alive():
            return self._proc
        self._stop()
        tmp = tempfile.mkdtemp(prefix="ilab-assist-")
        env = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": tmp, "LANG": "C.UTF-8", "JAVA_TOOL_OPTIONS": "-Djava.io.tmpdir=" + tmp}
        cmd = [self._which("java") or "java", f"-Xmx{self._heap_mb}m", "-XX:+UseSerialGC", "-XX:TieredStopAtLevel=1", str(self._helper)]
        proc = None
        try:
            proc = self._spawn(cmd, tmp, env)
            first = proc.recv(self._start_timeout_s)                            # {"ready": true} once the compiler is warm
            if not first or '"ready"' not in first:
                raise _StartFailed
        except (OSError, TimeoutError, _StartFailed):
            if proc is not None:
                proc.kill()
            shutil.rmtree(tmp, ignore_errors=True)
            raise _StartFailed
        self._proc, self._tmp, self._last_used = proc, tmp, self._clock()
        if self._reaper is None or not self._reaper.is_alive():
            self._reaper = threading.Thread(target=self._reap_loop, daemon=True)
            self._reaper.start()
        return proc

    def _stop(self):
        proc, tmp, self._proc, self._tmp = self._proc, self._tmp, None, None
        if proc is not None:
            proc.kill()
        if tmp:
            shutil.rmtree(tmp, ignore_errors=True)

    def _reap_loop(self):
        while not self._closed.wait(self._check_s):
            self.reap_if_idle()

    def _failed(self, reason: str, kill: bool = False):
        """Three failures within a minute and the helper rests for a minute: a broken installation must not cost every keystroke."""
        if kill:
            self._stop()
        now = self._clock()
        self._failures = [t for t in self._failures if now - t < 60] + [now]
        log.warning("code assist: %s", reason)
        if len(self._failures) >= 3:
            self._rest_until, self._failures = now + 60, []
