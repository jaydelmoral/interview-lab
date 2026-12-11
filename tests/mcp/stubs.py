"""Small HTTP servers for the MCP tests: a stub that answers what a test says and remembers what it was asked, and a proxy that forwards to the real app and
remembers every request (so a test can say *what the MCP server asked of the app*, not only what it answered)."""
import http.server
import json
import socket
import threading
import time
import urllib.error
import urllib.request


def free_port():
    """A port nothing listens on (it was free a moment ago)."""
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


class _Server(http.server.ThreadingHTTPServer):
    daemon_threads = True


class Stub:
    """`answer(method, path) -> (status, {header: value}, body bytes)`; every request is kept in `.requests` as `(method, path)`."""

    def __init__(self, answer):
        outer = self
        self.requests = []
        self.answer = answer

        class Handler(http.server.BaseHTTPRequestHandler):
            protocol_version = "HTTP/1.1"

            def _go(self):
                outer.requests.append((self.command, self.path))
                outer.last_headers = dict(self.headers)
                status, headers, body = outer.answer(self.command, self.path)
                try:
                    self.send_response(status)
                    for k, v in headers.items():
                        self.send_header(k, v)
                    self.send_header("Content-Length", str(len(body)))
                    self.end_headers()
                    self.wfile.write(body)
                except OSError:                                        # the client gave up (a timeout test): nothing to say about it
                    pass

            do_GET = do_POST = do_PUT = do_DELETE = do_PATCH = do_HEAD = _go

            def log_message(self, *args):
                pass

        self.server = _Server(("127.0.0.1", 0), Handler)
        self.port = self.server.server_address[1]
        self.url = f"http://127.0.0.1:{self.port}"
        self.last_headers = {}
        threading.Thread(target=self.server.serve_forever, kwargs={"poll_interval": 0.02}, daemon=True).start()

    def close(self):
        self.server.shutdown()
        self.server.server_close()


def json_answer(payload, status=200):
    return status, {"Content-Type": "application/json"}, json.dumps(payload).encode()


class Recorder:
    """A proxy in front of the real app: forwards each request as it came and keeps `(method, path)`."""

    def __init__(self, target_port):
        outer = self
        self.requests = []

        class Handler(http.server.BaseHTTPRequestHandler):
            protocol_version = "HTTP/1.1"

            def _go(self):
                outer.requests.append((self.command, self.path))
                size = int(self.headers.get("Content-Length") or 0)
                data = self.rfile.read(size) if size else None
                headers = {k: v for k, v in self.headers.items() if k.lower() not in ("host", "connection", "content-length")}
                req = urllib.request.Request(f"http://127.0.0.1:{target_port}{self.path}", data=data, method=self.command, headers=headers)
                try:
                    with urllib.request.urlopen(req) as r:
                        status, payload, ctype = r.status, r.read(), r.headers.get("Content-Type", "")
                except urllib.error.HTTPError as e:
                    status, payload, ctype = e.code, e.read(), e.headers.get("Content-Type", "")
                    e.close()
                self.send_response(status)
                self.send_header("Content-Type", ctype)
                self.send_header("Content-Length", str(len(payload)))
                self.end_headers()
                self.wfile.write(payload)

            do_GET = do_POST = do_PUT = do_DELETE = do_PATCH = do_HEAD = _go

            def log_message(self, *args):
                pass

        self.server = _Server(("127.0.0.1", 0), Handler)
        self.port = self.server.server_address[1]
        self.url = f"http://127.0.0.1:{self.port}"
        threading.Thread(target=self.server.serve_forever, kwargs={"poll_interval": 0.02}, daemon=True).start()

    def close(self):
        self.server.shutdown()
        self.server.server_close()


def slow_answer(seconds, payload=None):
    def answer(method, path):
        time.sleep(seconds)
        return json_answer(payload or {})
    return answer
