"""The client of the MCP server (spec 0018, D1 and D7): the one piece that decides what the server may ask of the app. Standard library only, so it always runs."""
import os
import time
import unittest
import urllib.request
from unittest import mock

from interview_lab_mcp import __version__, client
from tests.mcp.stubs import Recorder, Stub, free_port, json_answer, slow_answer

EID = "001-seat-lookup"


class UrlTest(unittest.TestCase):
    def test_what_is_accepted_is_normalised(self):
        for given, want in [("http://127.0.0.1:8765", "http://127.0.0.1:8765"), ("http://127.0.0.1:8765/", "http://127.0.0.1:8765"),
                            ("  http://localhost:9000  ", "http://localhost:9000"), ("HTTP://LOCALHOST:9000", "http://localhost:9000"),
                            ("http://[::1]:8765", "http://[::1]:8765"), ("http://127.0.0.1", "http://127.0.0.1")]:
            self.assertEqual(want, client.check_url(given), given)

    def test_only_this_computer_over_plain_http_and_nothing_else_in_the_address(self):
        for bad in ["https://127.0.0.1:8765", "http://example.com", "http://192.168.1.5:8765", "http://0.0.0.0:8765", "http://127.0.0.1.evil.com:8765",
                    "http://localhost.evil.com:8765", "http://127.0.0.1@evil.com", "http://user:secret@127.0.0.1:8765", "http://127.0.0.1:8765/api",
                    "http://127.0.0.1:8765?x=1", "http://127.0.0.1:8765#x", "ftp://127.0.0.1", "", "127.0.0.1:8765", "http://127.0.0.1:99999",
                    "http://2130706433:8765", "http://127.1:8765", "http://[::ffff:127.0.0.1]:8765", "http://127.0.0.1:8765/\nX", "file:///etc/passwd"]:
            with self.assertRaises(ValueError, msg=repr(bad)):
                client.check_url(bad)

    def test_the_reason_is_written_for_a_person(self):
        with self.assertRaises(ValueError) as cm:
            client.check_url("http://example.com")
        self.assertIn("this computer", str(cm.exception))
        self.assertIn("no login", str(cm.exception))
        with self.assertRaises(ValueError) as cm:
            client.AppClient("https://127.0.0.1:8765")
        self.assertIn("http://", str(cm.exception))


class WhitelistTest(unittest.TestCase):
    ALLOWED = ["/api/version", "/api/problems", f"/api/problems/{EID}", f"/api/problems/{EID}/hints/1", f"/api/problems/{EID}/hints/12",
               f"/api/problems/{EID}/submissions", f"/api/problems/{EID}/submissions/20261204-200948", f"/api/problems/{EID}/submissions/20261204-200948-2",
               "/api/theory", "/api/theory/big-o", "/api/paths", "/api/progress", "/api/daily"]
    REFUSED = [f"/api/problems/{EID}/solution", "/api/problems/sql-001-vip-customers/solution", "/api/grade", "/api/run", "/api/history", "/api/profile", "/api/assist",
               "/api/problems/../etc/passwd", f"/api/problems/{EID}/hints/abc", f"/api/problems/{EID}/hints/", f"/api/problems/{EID}/hints/123",
               f"/api/problems/{EID}/submissions/../../x", f"/api/problems/{EID}/submissions/2026", f"/api/problems/{EID}/other", "//evil.com/api/problems",
               "http://evil.com/api/problems", "/api/problems?x=1", f"/api/problems/{EID}/", "/API/problems", "/api/problems%2Fx", f"/api/problems/{EID.upper()}",
               "/api/problems/ab", "/", "", "/index.html", "/web/app.js", "api/problems", "/api/theory/Big-O", "/api/theory/", "/api/progress/x"]

    def test_the_eleven_shapes(self):
        for path in self.ALLOWED:
            self.assertTrue(client.is_allowed(path), path)
        self.assertEqual(11, len(client.ALLOWED))

    def test_everything_else_is_refused(self):
        for path in self.REFUSED:
            self.assertFalse(client.is_allowed(path), repr(path))

    def test_a_trailing_newline_does_not_slip_through(self):
        """`$` accepts a newline at the end: the patterns are matched whole, not with `^...$`."""
        for path in ["/api/problems\n", f"/api/problems/{EID}\n", "/api/theory/big-o\n", "/api/paths\r\n"]:
            self.assertFalse(client.is_allowed(path), repr(path))
        self.assertFalse(client.is_id(EID + "\n"))
        self.assertFalse(client.is_card("big-o\n"))
        self.assertFalse(client.is_stamp("20261204-200948\n"))

    def test_the_ids_the_tools_check(self):
        self.assertTrue(client.is_id(EID) and client.is_id("sql-001-vip-customers") and client.is_id("ms-002-circuit-breaker"))
        for bad in ["", "ab", "UPPER-CASE", "-start", "has space", "../x", "a" * 65, None, 5, ["x"]]:
            self.assertFalse(client.is_id(bad), repr(bad))
        self.assertTrue(client.is_card("big-o") and client.is_card("dynamic-programming"))
        self.assertFalse(client.is_card("Big-O") or client.is_card("a") or client.is_card(None))
        self.assertTrue(client.is_stamp("20261204-200948") and client.is_stamp("20261204-200948-12"))
        self.assertFalse(client.is_stamp("2026-12-04") or client.is_stamp("20261204-2009") or client.is_stamp(None))

    def test_a_refused_path_never_reaches_the_network(self):
        stub = Stub(lambda m, p: json_answer({}))
        self.addCleanup(stub.close)
        app = client.AppClient(stub.url)
        for path in self.REFUSED + [None, 5, b"/api/problems"]:
            with self.assertRaises(client.Refused, msg=repr(path)):
                app.get(path)
        self.assertEqual([], stub.requests)

    def test_the_solution_is_not_among_the_paths_the_client_can_name(self):
        """The whole point of spec 0018, D2, on the client's side: not one of the allowed shapes can be `.../solution`."""
        for rx in client.ALLOWED:
            self.assertNotIn("solution", rx.pattern)
            self.assertIsNone(rx.fullmatch(f"/api/problems/{EID}/solution"))

    def test_the_language_is_checked(self):
        stub = Stub(lambda m, p: json_answer({}))
        self.addCleanup(stub.close)
        with self.assertRaises(client.Refused):
            client.AppClient(stub.url).get("/api/problems", lang="fr&x=1")
        self.assertEqual([], stub.requests)


class RequestTest(unittest.TestCase):
    def test_it_sends_one_get_and_says_who_it_is(self):
        stub = Stub(lambda m, p: json_answer({"ok": True}))
        self.addCleanup(stub.close)
        self.assertEqual({"ok": True}, client.AppClient(stub.url).get("/api/problems"))
        self.assertEqual({"ok": True}, client.AppClient(stub.url).get("/api/theory", lang="es"))
        self.assertEqual([("GET", "/api/problems"), ("GET", "/api/theory?lang=es")], stub.requests)
        h = {k.lower(): v for k, v in stub.last_headers.items()}
        self.assertEqual(f"interview-lab-mcp/{__version__}", h["user-agent"])
        self.assertIn("application/json", h["accept"])
        self.assertNotIn("cookie", h)
        self.assertNotIn("authorization", h)

    def test_the_client_has_no_way_to_send_anything_else(self):
        """Not a promise in a docstring: the only public method that goes out is `get`, and it builds a GET."""
        out = [n for n in dir(client.AppClient) if not n.startswith("_") and callable(getattr(client.AppClient, n))]
        self.assertEqual(["check_version", "get"], sorted(out))
        stub = Stub(lambda m, p: json_answer({}))
        self.addCleanup(stub.close)
        app = client.AppClient(stub.url)
        for path in ["/api/problems", "/api/progress", "/api/daily"]:
            app.get(path)
        self.assertEqual({"GET"}, {m for m, _ in stub.requests})

    def test_a_redirect_is_not_followed(self):
        elsewhere = Stub(lambda m, p: json_answer({"secret": 1}))
        self.addCleanup(elsewhere.close)
        stub = Stub(lambda m, p: (302, {"Location": elsewhere.url + "/api/problems"}, b""))
        self.addCleanup(stub.close)
        with self.assertRaises(client.BadAnswer) as cm:
            client.AppClient(stub.url).get("/api/problems")
        self.assertIn("redirect", str(cm.exception))
        self.assertEqual([], elsewhere.requests)

    def test_too_big_an_answer_is_refused(self):
        stub = Stub(lambda m, p: json_answer({"pad": "x" * 500}))
        self.addCleanup(stub.close)
        with mock.patch.object(client, "MAX_BYTES", 100):
            with self.assertRaises(client.BadAnswer) as cm:
                client.AppClient(stub.url).get("/api/problems")
        self.assertIn("bigger", str(cm.exception))
        with mock.patch.object(client, "MAX_BYTES", 10_000):
            self.assertEqual({"pad": "x" * 500}, client.AppClient(stub.url).get("/api/problems"))          # the same answer, under the cap

    def test_what_is_not_json_is_refused(self):
        for answer, why in [((200, {"Content-Type": "text/html"}, b"<html></html>"), "did not answer JSON"),
                            ((200, {"Content-Type": "application/json"}, b"{not json"), "not valid JSON"),
                            ((200, {}, b"{}"), "no content type")]:
            stub = Stub(lambda m, p, a=answer: a)
            self.addCleanup(stub.close)
            with self.assertRaises(client.BadAnswer) as cm:
                client.AppClient(stub.url).get("/api/problems")
            self.assertIn(why, str(cm.exception))

    def test_an_error_status_keeps_what_the_app_said(self):
        stub = Stub(lambda m, p: json_answer({"error": "locked", "reason": "no_submission"}, 403) if "solution" in p else
                    json_answer({"error": "not found"}, 404) if "nope" in p else (500, {"Content-Type": "text/plain"}, b"boom"))
        self.addCleanup(stub.close)
        app = client.AppClient(stub.url)
        with self.assertRaises(client.AppError) as cm:
            app.get(f"/api/problems/nope-nope")
        self.assertEqual((404, "not found"), (cm.exception.status, str(cm.exception)))
        with self.assertRaises(client.AppError) as cm:
            app.get("/api/problems")
        self.assertEqual((500, "HTTP 500", {}), (cm.exception.status, str(cm.exception), cm.exception.body))

    def test_a_slow_app_is_given_up_on(self):
        stub = Stub(slow_answer(2))
        self.addCleanup(stub.close)
        started = time.monotonic()
        with self.assertRaises(client.Unreachable):
            client.AppClient(stub.url, timeout=0.3).get("/api/problems")
        self.assertLess(time.monotonic() - started, 1.5)

    def test_an_app_that_is_not_running_is_explained(self):
        with self.assertRaises(client.Unreachable) as cm:
            client.AppClient(f"http://127.0.0.1:{free_port()}").get("/api/problems")
        message = str(cm.exception)
        self.assertIn("does not answer", message)
        self.assertIn("ILAB_URL", message)
        self.assertIn("Start the app", message)

    def test_environment_proxies_are_ignored(self):
        """Loopback is never proxied. The premise is checked too: urllib's own default would have gone through the proxy under the same environment."""
        app_stub = Stub(lambda m, p: json_answer({"from": "app"}))
        proxy_stub = Stub(lambda m, p: json_answer({"from": "proxy"}))
        self.addCleanup(app_stub.close)
        self.addCleanup(proxy_stub.close)
        env = {"http_proxy": proxy_stub.url, "HTTP_PROXY": proxy_stub.url, "no_proxy": "", "NO_PROXY": ""}
        with mock.patch.dict(os.environ, env):
            with urllib.request.build_opener().open(app_stub.url + "/premise", timeout=5) as r:      # (a fresh one: `urlopen` caches its opener for the whole process)
                self.assertIn(b"proxy", r.read())                       # the default opener does use the proxy of the environment...
            proxy_stub.requests.clear()
            self.assertEqual({"from": "app"}, client.AppClient(app_stub.url).get("/api/problems"))      # ...ours does not
        self.assertEqual([], proxy_stub.requests)


class VersionTest(unittest.TestCase):
    def check(self, answer):
        stub = Stub(answer)
        self.addCleanup(stub.close)
        return client.AppClient(stub.url).check_version()

    def test_a_version_it_knows(self):
        self.assertEqual({"app": "1.2.0", "api": 1}, self.check(lambda m, p: json_answer({"app": "1.2.0", "api": 1})))

    def test_an_older_app_is_told_to_update(self):
        with self.assertRaises(client.BadAnswer) as cm:
            self.check(lambda m, p: json_answer({"error": "not found"}, 404))
        self.assertIn("too old", str(cm.exception))
        self.assertIn("/api/version", str(cm.exception))

    def test_a_newer_api_is_told_to_upgrade_this_package(self):
        with self.assertRaises(client.BadAnswer) as cm:
            self.check(lambda m, p: json_answer({"app": "9.0.0", "api": client.API_SUPPORTED + 1}))
        self.assertIn("pip install -U interview-lab-mcp", str(cm.exception))

    def test_nonsense_is_refused(self):
        for answer in [[], {}, {"api": "1"}, {"api": True}, {"api": None}, "x"]:
            with self.assertRaises(client.BadAnswer, msg=repr(answer)):
                self.check(lambda m, p, a=answer: json_answer(a))

    def test_other_errors_are_not_called_old(self):
        with self.assertRaises(client.AppError) as cm:
            self.check(lambda m, p: json_answer({"error": "busy"}, 503))
        self.assertEqual(503, cm.exception.status)


class RecorderTest(unittest.TestCase):
    def test_the_recorder_used_by_other_tests_sees_every_method(self):
        """The helper that the read-only tour trusts must itself see a POST: otherwise 'only GETs' proves nothing."""
        backend = Stub(lambda m, p: json_answer({"m": m}))
        self.addCleanup(backend.close)
        rec = Recorder(backend.port)
        self.addCleanup(rec.close)
        req = urllib.request.Request(rec.url + "/api/grade", data=b"{}", method="POST", headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req) as r:
            self.assertEqual({"m": "POST"}, __import__("json").loads(r.read()))
        urllib.request.urlopen(rec.url + "/api/problems").close()
        self.assertEqual([("POST", "/api/grade"), ("GET", "/api/problems")], rec.requests)
        self.assertEqual(rec.requests, backend.requests)


if __name__ == "__main__":
    unittest.main()
