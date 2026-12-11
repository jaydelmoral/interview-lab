"""No solution reaches the assistant (spec 0018, D2 and the first criterion): the whole bank, every tool, checked against an oracle built from the files.

The oracle (`oracle.py`) knows the reference solutions, the hidden tests and mutants, the explained solutions and the quiz explanations, as they are on disk; a tool leaks when
its answer holds six words in a row of one of them that no public text holds. Two more tests keep the oracle honest: it must see a leak that is put in on purpose, and
it must see the secrets of every exercise (a check that finds nothing because it looks at nothing proves nothing)."""
import json
import unittest
from unittest import mock

from tests.helpers import ROOT, RunningServer
from tests.mcp import require_sdk
from tests.mcp.oracle import Oracle
from tests.mcp.support import in_process, tour

oracle = None


def setUpModule():
    require_sdk()
    global oracle
    oracle = Oracle(ROOT)


def leaks_in(seen):
    """`[(label, window)]` for everything in the tour that holds a secret: per-exercise answers against that exercise's secrets, the rest against all of them."""
    return [(label, w) for label, pid, text, _ in seen for w in oracle.leaks(text, pid)]


class OracleTest(unittest.TestCase):
    def test_every_exercise_has_secrets_to_look_for(self):
        self.assertGreaterEqual(len(oracle.secret), 60)
        for pid, windows in oracle.secret.items():
            self.assertGreaterEqual(len(windows), 3, f"{pid}: the oracle holds almost nothing to look for")          # an SQL answer is one short query: a few windows
        self.assertGreater(sum(len(w) for w in oracle.secret.values()), 10_000)

    def test_it_sees_the_solution_of_each_exercise(self):
        for pid, text in oracle.secret_text.items():
            self.assertTrue(oracle.leaks(text, pid), pid)
            self.assertTrue(oracle.leaks("some prose before. " + text[:600] + " and after", pid) or len(text) < 200, pid)

    def test_it_does_not_take_public_text_for_a_secret(self):
        for d in sorted((ROOT / "problems").iterdir()):
            public = [d / "problem.md", d / "problem.es.md", d / "starter.java", d / "starter.sql"] + sorted((d / "files").glob("*") if (d / "files").exists() else [])
            for f in public:
                if f.exists():
                    self.assertEqual([], oracle.leaks(f.read_text(encoding="utf-8"), d.name), f"{d.name}/{f.name}")

    def test_the_kinds_of_secret_it_holds(self):
        """The files that hold answers, hidden tests and mutants are really in it (and a rename of one of them would show here)."""
        text = {pid: oracle.secret_text[pid] for pid in ("005-booking-windows", "ms-003-write-the-tests", "sql-001-vip-customers", "101-predice-la-salida")}
        self.assertIn("Solution", text["005-booking-windows"])
        self.assertIn("class", text["005-booking-windows"])
        self.assertIn("PricingService", text["ms-003-write-the-tests"])              # the hidden mutants
        self.assertIn("SELECT", text["sql-001-vip-customers"].upper())
        quiz = json.loads((ROOT / "problems/101-predice-la-salida/quiz.json").read_text())
        self.assertIn(quiz[0]["explanation"][:30], text["101-predice-la-salida"])


class NoLeakTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import asyncio
        cls.srv = RunningServer()
        cls.addClassCleanup(cls.srv.close)
        cls.url = f"http://127.0.0.1:{cls.srv.port}"
        for pid, code in (("005-booking-windows", "class Solution {}"), ("sql-001-vip-customers", "SELECT 1")):
            assert cls.srv.client.post("/api/grade", {"problem": pid, "code": code, "lang": "en"})[0] == 200

        async def run():
            async with in_process(cls.url) as c:
                return await tour(c)
        cls.seen = asyncio.run(run())

    def test_the_tour_covered_the_bank(self):
        calls = [label.split(" ")[0] for label, *_ in self.seen]
        problems = self.srv.client.get("/api/problems")[1]
        self.assertEqual(2 * len(problems), calls.count("get_exercise"))
        self.assertGreater(calls.count("get_hint"), 50)
        self.assertGreater(calls.count("get_theory"), 5)
        self.assertEqual(len(problems) + 2, calls.count("get_submission"))                         # one list per exercise, and the code of the two that were submitted
        self.assertTrue(all(not r.is_error for *_, r in self.seen), [label for label, _, _, r in self.seen if r.is_error][:5])
        self.assertGreater(sum(len(text) for _, _, text, _ in self.seen), 500_000)                 # a tour of a small corner would prove nothing

    def test_nothing_the_tools_say_holds_a_secret(self):
        self.assertEqual([], leaks_in(self.seen))

    def test_the_global_answers_hold_none_of_any_exercise(self):
        for label, pid, text, _ in self.seen:
            if pid is None:
                self.assertEqual([], oracle.leaks(text), label)

    def test_no_answer_of_a_quiz_comes_with_the_questions(self):
        for label, pid, _, r in self.seen:
            if pid == "101-predice-la-salida" and label.startswith("get_exercise"):
                body = r.structured_content
                self.assertEqual({"id", "topic", "code"}, {k for q in body["questions"] for k in q})


class InjectedLeakTest(unittest.IsolatedAsyncioTestCase):
    """The check must fail when something leaks: each test puts a leak into the server on purpose and expects the oracle to catch it."""

    @classmethod
    def setUpClass(cls):
        cls.srv = RunningServer()
        cls.addClassCleanup(cls.srv.close)
        cls.url = f"http://127.0.0.1:{cls.srv.port}"

    async def leaks_with(self, patch_target, replacement, only):
        from interview_lab_mcp import views
        with mock.patch.object(views, patch_target, replacement):
            async with in_process(self.url) as c:
                return leaks_in(await tour(c, only=only))

    async def test_a_reference_solution_in_the_statement_is_caught(self):
        from interview_lab_mcp import views
        real = views.exercise

        def leaky(row, payload, language):
            out = real(row, payload, language)
            ref = next((ROOT / "problems" / payload["id"] / "reference").glob("*.java"))
            out["statement"] += "\n" + ref.read_text(encoding="utf-8")
            return out
        found = await self.leaks_with("exercise", leaky, {"005-booking-windows"})
        self.assertTrue(found)
        self.assertTrue(all(label.startswith("get_exercise") for label, _ in found))

    async def test_the_explained_solution_in_a_hint_is_caught(self):
        from interview_lab_mcp import views
        real = views.hint
        guide = json.loads((ROOT / "problems/005-booking-windows/guide.json").read_text())

        def leaky(payload):
            out = real(payload)
            out["text"] += " " + json.dumps(guide["approach"])
            return out
        found = await self.leaks_with("hint", leaky, {"005-booking-windows"})
        self.assertTrue(found)
        self.assertTrue(all(label.startswith("get_hint") for label, _ in found))

    async def test_without_the_leak_the_same_tour_is_clean(self):
        async with in_process(self.url) as c:
            self.assertEqual([], leaks_in(await tour(c, only={"005-booking-windows"})))


if __name__ == "__main__":
    unittest.main()
