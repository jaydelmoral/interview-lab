"""The server only reads (spec 0018, D1 and the second criterion): a full tour of every tool and prompt, with a recorder between the server and the app.

What is checked is what the app *saw*, not what the server says about itself: every request was a GET, every path is one of the eleven the client may ask for (and all
eleven were used, so the list is not an empty promise), none was a solution, and when it was over nothing in the app's home had changed."""
import asyncio
import hashlib
import os
import unittest
import urllib.parse

from tests.helpers import RunningServer
from tests.mcp import require_sdk
from tests.mcp.stubs import Recorder
from tests.mcp.support import in_process, tour


def setUpModule():
    require_sdk()


def tree(home):
    """Every file under the app's home with the hash of what is in it."""
    out = {}
    for root, _, names in os.walk(home):
        for name in names:
            path = os.path.join(root, name)
            with open(path, "rb") as f:
                out[os.path.relpath(path, home)] = hashlib.sha256(f.read()).hexdigest()
    return out


class ReadOnlyTourTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from interview_lab_mcp import prompts
        cls.srv = RunningServer()
        cls.addClassCleanup(cls.srv.close)
        for pid, code in (("005-booking-windows", "class Solution {}"), ("sql-001-vip-customers", "SELECT 1")):
            assert cls.srv.client.post("/api/grade", {"problem": pid, "code": code, "lang": "en"})[0] == 200
        cls.rec = Recorder(cls.srv.port)
        cls.addClassCleanup(cls.rec.close)
        cls.files_before = tree(cls.srv.home)
        cls.progress_before = cls.srv.client.get("/api/progress")[1]
        cls.rec.requests.clear()                                                  # (the two reads just above were the test's own)

        async def run():
            async with in_process(cls.rec.url) as c:
                seen = await tour(c)
                for spec in prompts.PROMPTS:                                      # prompts too: they read nothing, and they must write nothing
                    await c.get_prompt(spec.name, {a.name: ("001-seat-lookup" if a.name == "exercise" else "hash maps") for a in spec.args})
                await c.call_tool("get_exercise", {"id": "../../etc/passwd"})      # and the calls that go wrong
                await c.call_tool("get_hint", {"id": "005-booking-windows", "n": 99})
                await c.call_tool("get_theory", {"id": "no-such-card"})
                return seen
        cls.seen = asyncio.run(run())
        cls.files_after = tree(cls.srv.home)
        cls.progress_after = cls.srv.client.get("/api/progress")[1]
        cls.paths = [urllib.parse.urlsplit(p).path for _, p in cls.rec.requests]

    def test_the_tour_was_big_enough_to_mean_something(self):
        self.assertGreater(len(self.rec.requests), 300)
        self.assertGreater(len(self.seen), 250)

    def test_every_request_was_a_get(self):
        self.assertEqual({"GET"}, {m for m, _ in self.rec.requests})

    def test_every_path_is_one_the_client_may_ask_for(self):
        from interview_lab_mcp import client
        for path in self.paths:
            self.assertTrue(client.is_allowed(path), path)

    def test_all_eleven_shapes_were_used(self):
        from interview_lab_mcp import client
        used = {i for path in self.paths for i, rx in enumerate(client.ALLOWED) if rx.fullmatch(path)}
        self.assertEqual(set(range(len(client.ALLOWED))), used, "the tour did not use every shape the client may ask for")

    def test_no_solution_was_ever_asked_for(self):
        self.assertEqual([], [p for p in self.paths if p.rstrip("/").split("/")[-1] == "solution"])          # (the last segment: `sql-021-team-resolution-time` is an exercise, not a solution)
        self.assertIn("/api/problems/sql-021-team-resolution-time", self.paths)                              # and the premise: an id that holds the word is among what was asked
        status, body = self.srv.client.get("/api/problems/005-booking-windows/solution")
        self.assertEqual(200, status)                                             # it IS open in the app after a submission: the server just never goes there

    def test_the_app_is_exactly_as_it_was(self):
        self.assertEqual(self.files_before, self.files_after)
        self.assertEqual(self.progress_before, self.progress_after)
        self.assertGreater(len(self.files_before), 3)                             # (there was something in it to change)


if __name__ == "__main__":
    unittest.main()
