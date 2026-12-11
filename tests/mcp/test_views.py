"""The views of the MCP server (spec 0018, D3): what the app says, shaped into what a tool returns. Pure functions: no network and no SDK calls, but they are written for the
SDK's schema builder, so the module needs the SDK's dependencies (Python 3.11 and `typing_extensions`)."""
import json
import unittest

from tests.helpers import ROOT, RunningServer
from tests.mcp import require_sdk
from tests.mcp.support import flat, keys

views = None


def setUpModule():
    require_sdk()
    global views
    from interview_lab_mcp import views as v
    views = v


def row(pid, module="coding", difficulty="easy", minutes=10, **more):
    return {"id": pid, "title": pid.title(), "module": module, "difficulty": difficulty, "time_limit_min": minutes, "tags": ["a", "b"], "kind": "code", "language": "java",
            "source": "builtin", "platform": "", **more}


class ListTest(unittest.TestCase):
    PROBLEMS = [row("003-hard-one", difficulty="hard", minutes=40), row("001-easy-long", minutes=30), row("002-easy-short", minutes=5), row("004-no-level", difficulty=None, minutes=1),
                row("sql-001-q", module="sql-lab", difficulty="medium", minutes=15, language="sql", tags=["select", "retail"], platform="CodeSignal"),
                row("101-quiz", module="java-trivia", difficulty="easy", minutes=5, kind="quiz", source="user")]
    PROGRESS = {"exercises": {"002-easy-short": {"state": "solved", "best": 10, "max": 10, "attempts": 2}, "003-hard-one": {"state": "attempted", "best": 3, "max": 10, "attempts": 1}}}

    def ids(self, **kw):
        return [e["id"] for e in views.list_exercises(self.PROBLEMS, self.PROGRESS, **kw)["exercises"]]

    def test_the_order_is_the_apps_own_easy_to_hard_short_to_long_then_id(self):
        self.assertEqual(["002-easy-short", "101-quiz", "001-easy-long", "sql-001-q", "003-hard-one", "004-no-level"], self.ids())

    def test_each_row_carries_the_persons_state(self):
        by = {e["id"]: e for e in views.list_exercises(self.PROBLEMS, self.PROGRESS)["exercises"]}
        self.assertEqual(("solved", 10, 10, 2), (by["002-easy-short"]["state"], by["002-easy-short"]["best"], by["002-easy-short"]["max"], by["002-easy-short"]["attempts"]))
        self.assertEqual(("attempted", 3), (by["003-hard-one"]["state"], by["003-hard-one"]["best"]))
        self.assertEqual(("new", None, None, 0), (by["001-easy-long"]["state"], by["001-easy-long"]["best"], by["001-easy-long"]["max"], by["001-easy-long"]["attempts"]))
        self.assertEqual("none", by["004-no-level"]["difficulty"])
        self.assertEqual(("CodeSignal", "Original", ""), (by["sql-001-q"]["legend"], by["001-easy-long"]["legend"], by["101-quiz"]["legend"]))

    def test_filters(self):
        self.assertEqual(["sql-001-q"], self.ids(module="SQL-Lab"))
        self.assertEqual(["003-hard-one"], self.ids(difficulty="hard"))
        self.assertEqual(["002-easy-short"], self.ids(state="solved"))
        self.assertEqual(["003-hard-one"], self.ids(state="attempted"))
        self.assertEqual(["sql-001-q"], self.ids(topic="SELECT"))
        self.assertEqual(["sql-001-q"], self.ids(query="codesignal retail"))
        self.assertEqual(["002-easy-short"], self.ids(query="short"))
        self.assertEqual([], self.ids(query="short hard"))                       # every word must be there
        self.assertEqual(["003-hard-one"], self.ids(module="coding", difficulty="hard", state="attempted"))

    def test_the_limit_is_bounded_and_the_totals_are_honest(self):
        out = views.list_exercises(self.PROBLEMS, self.PROGRESS, limit=2)
        self.assertEqual((6, 2, 2), (out["total"], out["shown"], len(out["exercises"])))
        for bad in (0, -5, 10_000, None, "x"):
            out = views.list_exercises(self.PROBLEMS, self.PROGRESS, limit=bad)
            self.assertTrue(1 <= out["shown"] <= views.MAX_LIMIT, bad)
        self.assertEqual({"coding": 4, "sql-lab": 1, "java-trivia": 1}, views.list_exercises(self.PROBLEMS, self.PROGRESS)["modules"])

    def test_pages(self):
        first = views.list_exercises(self.PROBLEMS, self.PROGRESS, limit=4)
        self.assertEqual((6, 4, 0, 4), (first["total"], first["shown"], first["offset"], first["next_offset"]))
        second = views.list_exercises(self.PROBLEMS, self.PROGRESS, limit=4, offset=first["next_offset"])
        self.assertEqual((2, 4, None), (second["shown"], second["offset"], second["next_offset"]))
        self.assertEqual(self.ids(), [e["id"] for e in first["exercises"] + second["exercises"]])               # the pages put together are the whole list, once each
        past = views.list_exercises(self.PROBLEMS, self.PROGRESS, offset=500)
        self.assertEqual((6, 0, None, []), (past["total"], past["shown"], past["next_offset"], past["exercises"]))
        for bad in (-3, None, "x", True):
            self.assertEqual(0, views.list_exercises(self.PROBLEMS, self.PROGRESS, offset=bad)["offset"], bad)

    def test_junk_from_the_app_does_not_break_it(self):
        out = views.list_exercises([None, 5, "x", {}, {"id": ""}, row("001-ok")], {"exercises": "nope"})
        self.assertEqual(["001-ok"], [e["id"] for e in out["exercises"]])
        self.assertEqual(0, views.list_exercises("nope", None)["total"])

    def test_fields_the_app_adds_later_are_not_passed_on(self):
        p = row("001-ok", reference="class Solution {}", secret="x", solution_url="/api/x")
        out = views.list_exercises([p], {})
        self.assertEqual({"id", "title", "module", "difficulty", "minutes", "legend", "kind", "language", "tags", "source", "state", "best", "max", "attempts"}, set(out["exercises"][0]))
        self.assertNotIn("class Solution", json.dumps(out))


class ExerciseTest(unittest.TestCase):
    def payload(self, **more):
        return {"id": "001-x", "title": "X", "time_limit_min": 20, "tags": ["t"], "domain": "retail", "source": "builtin", "license": "CC-BY-4.0", "author": "Someone", "kind": "code",
                "language": "java", "statement": "English text", "statement_es": "Texto en español", "starter": "class S {}", "tests": [{"title": "works", "category": "basic", "points": 3}],
                "difficulty": "easy", "constraints": ["n <= 10"], "examples": [{"input": ["1"], "output": "2", "explanation": ""}], "io": {"method": "f", "params": [], "returns": "int"},
                "aids": {"hints": 3, "editorial": True, "review": True, "concepts": [{"id": "big-o", "title": "Big O"}]}, **more}

    def test_what_is_there(self):
        e = views.exercise(row("001-x", module="coding"), self.payload(), "en")
        self.assertEqual(("001-x", "coding", "easy", 20, "java", "builtin", "Someone"), (e["id"], e["module"], e["difficulty"], e["minutes"], e["language"], e["source"], e["author"]))
        self.assertEqual(("English text", "en", "class S {}"), (e["statement"], e["statement_language"], e["starter_code"]))
        self.assertEqual([{"title": "works", "category": "basic", "points": 3}], e["graded_tests"])
        self.assertEqual((3, True, [{"id": "big-o", "title": "Big O"}]), (e["hints"], e["has_explained_solution"], e["concepts"]))
        self.assertEqual({"method": "f", "params": [], "returns": "int"}, e["signature"])

    def test_the_language_and_the_fallback(self):
        self.assertEqual(("Texto en español", "es"), tuple(views.exercise(None, self.payload(), "es")[k] for k in ("statement", "statement_language")))
        e = views.exercise(None, self.payload(statement_es=None), "es")
        self.assertEqual(("English text", "en"), (e["statement"], e["statement_language"]))
        self.assertIn("no Spanish statement", " ".join(e["notes"]))
        e = views.exercise(None, self.payload(statement=""), "en")
        self.assertEqual("es", e["statement_language"])
        self.assertIn("no English statement", " ".join(e["notes"]))

    def test_only_named_fields_are_copied(self):
        evil = self.payload(reference="class Solution { SECRET_REFERENCE }", solution="SECRET_SOLUTION", harness="SECRET_HARNESS", expected="SECRET_EXPECTED", approach="SECRET_APPROACH",
                            aids={"hints": 1, "editorial": True, "review": True, "concepts": [], "approach": "SECRET_AIDS"}, hint_texts=["SECRET_HINT"])
        out = views.exercise(None, evil, "en")
        self.assertNotIn("SECRET", json.dumps(out))
        self.assertFalse({"reference", "solution", "harness", "expected", "approach", "hint_texts"} & set(keys(out)))

    def test_the_signature_and_the_examples_are_copied_key_by_key(self):
        """They are dicts that the app builds, so it is easy to pass them on whole: a key that the app adds tomorrow (or that a file smuggles in) must not travel."""
        out = views.exercise(None, self.payload(
            io={"method": "f", "returns": "int", "unordered": 1, "desc": "the sum", "extra": "SECRET_IO", "params": [{"name": "a", "type": "int", "desc": "first", "hidden": "SECRET_PARAM"}, 7]},
            examples=[{"input": ["1", "2"], "output": "3", "explanation": "adds", "expected": "SECRET_EXAMPLE"}, "junk"]), "en")
        self.assertEqual({"method": "f", "returns": "int", "unordered": True, "desc": "the sum", "params": [{"name": "a", "type": "int", "desc": "first"}]}, out["signature"])
        self.assertEqual([{"input": ["1", "2"], "output": "3", "explanation": "adds"}], out["examples"])
        self.assertNotIn("SECRET", json.dumps(out))

    def test_a_quiz_has_questions_and_no_answers(self):
        quiz = {"id": "101-q", "title": "Q", "time_limit_min": 10, "tags": [], "domain": "", "source": "builtin", "license": "", "kind": "quiz",
                "questions": [{"id": "q1", "topic": "ints", "code": "int a = 1;", "expected": "ANSWER", "explanation": "WHY"}], "aids": {}}
        out = views.exercise(row("101-q", module="java-trivia", kind="quiz"), quiz, "en")
        self.assertEqual([{"id": "q1", "topic": "ints", "code": "int a = 1;"}], out["questions"])
        self.assertNotIn("ANSWER", json.dumps(out))
        self.assertNotIn("WHY", json.dumps(out))
        self.assertNotIn("statement", out)

    def test_multi_file_sql_and_caps(self):
        files = [{"name": f"F{i}.java", "editable": i == 0, "content": "x" * 5} for i in range(15)]
        out = views.exercise(None, self.payload(starter="", files=files), "en")
        self.assertEqual(views.CAP_FILES, len(out["files"]))
        self.assertTrue(out["files"][0]["editable"] and not out["files"][1]["editable"])
        self.assertIn(f"first {views.CAP_FILES} of 15 files", " ".join(out["notes"]))
        self.assertNotIn("starter_code", out)
        sql = self.payload(language="sql", lesson="L", lesson_es="LE", dataset="shop", engine="sqlite",
                           tables=[{"name": "t", "columns": [{"name": "a", "type": "INT"}], "sample": {"columns": ["a"], "rows": [[i] for i in range(30)]}}])
        out = views.exercise(None, sql, "en")
        self.assertEqual(("L", "shop", "sqlite"), (out["lesson"], out["dataset"], out["engine"]))
        self.assertEqual(views.CAP_ROWS, len(out["tables"][0]["sample"]["rows"]))

    def test_a_long_statement_is_cut_and_says_so(self):
        out = views.exercise(None, self.payload(statement="y" * (views.CAP_STATEMENT + 50)), "en")
        self.assertEqual(views.CAP_STATEMENT, len(out["statement"]))
        self.assertIn("was cut", " ".join(out["notes"]))

    def test_junk_does_not_break_it(self):
        out = views.exercise(None, {"id": 5, "tests": "x", "aids": [], "files": "x", "constraints": 3, "examples": [1, 2], "tags": None, "io": 4}, "en")
        self.assertEqual(("", [], [], 0), (out["id"], out["graded_tests"], out["examples"], out["hints"]))


class SmallViewsTest(unittest.TestCase):
    def test_hints_say_what_comes_next(self):
        self.assertEqual((2, 3, 3, "Do"), (lambda h: (h["n"], h["total"], h["next"], h["text"][:2]))(views.hint({"n": 2, "total": 3, "text": "Do it"})))
        last = views.hint({"n": 3, "total": 3, "text": "Last"})
        self.assertIsNone(last["next"])
        self.assertIn("Do not write the solution", last["reminder"])
        self.assertIn("next hint only if", views.hint({"n": 1, "total": 3, "text": "x"})["reminder"])

    def test_theory(self):
        self.assertEqual({"cards": [{"id": "a", "title": "A", "tldr": "t"}]}, views.card_list([{"id": "a", "title": "A", "tldr": "t", "review": "x"}, 5]))
        c = views.card({"id": "big-o", "title": "B", "tldr": "t", "when": ["w"], "body": "b", "example": {"code": "c", "output": "o", "note": "", "x": "y"}, "complexity": "O(n)",
                        "traps": ["t"], "sources": [{"title": "s", "url": "https://u", "x": 1}], "problems": [{"id": "001-x", "title": "T", "language": "java", "reference": "no"}]})["card"]
        self.assertEqual({"code": "c", "output": "o"}, c["example"])
        self.assertEqual([{"id": "001-x", "title": "T", "language": "java"}], c["exercises"])
        self.assertEqual([{"title": "s", "url": "https://u"}], c["sources"])

    def test_paths_point_at_the_next_exercise_not_yet_solved(self):
        problems = [row("001-a"), row("002-b", difficulty="medium"), row("003-c", difficulty="hard")]
        progress = {"exercises": {"001-a": {"state": "solved", "best": 5, "max": 5, "attempts": 1}}}
        payload = {"paths": [{"id": "p2", "order": 2, "title": {"es": "Dos", "en": "Two"}, "summary": {"es": "s2"}, "exercises": ["003-c", "gone-gone"]},
                             {"id": "p1", "order": 1, "title": {"es": "Uno", "en": "One"}, "summary": {"es": "s1", "en": "S1"}, "exercises": ["001-a", "002-b"]}]}
        out = views.paths(payload, problems, progress, "en")["paths"]
        self.assertEqual(["p1", "p2"], [p["id"] for p in out])
        self.assertEqual(("One", "S1", 2, 1, "002-b"), (out[0]["title"], out[0]["summary"], out[0]["total"], out[0]["solved"], out[0]["next"]["id"]))
        self.assertEqual(("s2", ["003-c"], 1), (out[1]["summary"], [e["id"] for e in out[1]["exercises"]], out[1]["total"]))          # no English summary: the Spanish one; a gone id is skipped
        self.assertIsNone(views.paths({"paths": [{"id": "p", "exercises": ["001-a"]}]}, problems, progress, "en")["paths"][0]["next"])           # all solved: nothing next
        self.assertEqual([], views.paths("junk", problems, progress, "en")["paths"])

    def test_progress_and_today(self):
        problems = [row("001-a"), row("002-b", module="sql-lab"), row("003-c", module="sql-lab")]
        progress = {"exercises": {"001-a": {"state": "solved"}, "002-b": {"state": "attempted"}}}
        daily = {"streak": 3, "active_today": True, "challenge": {"id": "002-b", "reason": {"kind": "weak_module", "title": "SQL"}, "today": "tried"}}
        out = views.progress(problems, progress, daily)
        self.assertEqual((3, 1, 1, 1), (out["total_exercises"], out["solved"], out["attempted"], out["new"]))
        self.assertEqual([{"module": "coding", "total": 1, "solved": 1, "attempted": 0, "new": 0}, {"module": "sql-lab", "total": 2, "solved": 0, "attempted": 1, "new": 1}], out["modules"])
        self.assertEqual((3, True), (out["streak"], out["active_today"]))
        self.assertEqual(("002-b", "tried", "Your weakest module so far: SQL."), (out["today"]["id"], out["today"]["status"], out["today"]["why"]))
        self.assertNotIn("today", views.progress(problems, progress, {"streak": 0, "challenge": None}))
        for kind, why in [("retake", "tried it"), ("start_easy", "easy exercise"), ("other", "")]:
            got = views.progress(problems, progress, {"challenge": {"id": "001-a", "reason": {"kind": kind}}})["today"]["why"]
            self.assertIn(why, got)


class SubmissionTest(unittest.TestCase):
    ENTRY = {"id": "20261204-200948", "at": "2026-12-04 20:09:48", "ext": "java", "state": "partial", "score": 5, "max": 10, "passed": 2, "total": 4, "ms": 120}

    def test_the_list(self):
        out = views.submissions("001-x", {"items": [self.ENTRY, "junk"], "total": 7})
        self.assertEqual(("001-x", 7, "20261204-200948", 5), (out["exercise"], out["total"], out["submissions"][0]["stamp"], out["submissions"][0]["score"]))
        self.assertNotIn("note", out)
        empty = views.submissions("001-x", {"items": [], "total": 0})
        self.assertEqual((0, []), (empty["total"], empty["submissions"]))
        self.assertIn("No graded submission", empty["note"])

    def test_the_code_when_it_is_shared(self):
        out = views.submission("001-x", {**self.ENTRY, "code": "class S { int x; }", "loadable": True}, True)
        self.assertEqual(("001-x", True, "class S { int x; }"), (out["exercise"], out["submission"]["code_shared"], out["submission"]["code"]))
        self.assertNotIn("loadable", out["submission"])

    def test_no_code_means_no_code_anywhere(self):
        out = views.submission("001-x", {**self.ENTRY, "code": "SECRET_CODE_OF_THE_PERSON", "ext": "java"}, False)
        self.assertNotIn("SECRET_CODE", json.dumps(out))
        self.assertFalse({"code", "files"} & set(keys(out)))
        self.assertEqual(False, out["submission"]["code_shared"])
        self.assertIn("--no-code", out["note"])
        multi = views.submission("ms-002-circuit-breaker", {**self.ENTRY, "ext": "json", "code": json.dumps({"A.java": "SECRET_FILE"})}, False)
        self.assertNotIn("SECRET_FILE", json.dumps(multi))

    def test_several_files(self):
        code = json.dumps({"A.java": "class A {}", "B.java": "class B {}", "bad": 5})
        out = views.submission("ms-002-circuit-breaker", {**self.ENTRY, "ext": "json", "code": code}, True)["submission"]
        self.assertEqual({"A.java": "class A {}", "B.java": "class B {}"}, out["files"])
        self.assertNotIn("code", out)
        broken = views.submission("ms-002-circuit-breaker", {**self.ENTRY, "ext": "json", "code": "{not json"}, True)["submission"]
        self.assertEqual("{not json", broken["code"])

    def test_cut(self):
        notes = []
        self.assertEqual("abc", views.cut("abcdef", 3, notes, "thing"))
        self.assertIn("thing is 6 characters long and was cut at 3", notes[0])
        self.assertEqual("abc", views.cut("abc", 3, notes))
        self.assertEqual(1, len(notes))


class RealPayloadsTest(unittest.TestCase):
    """The views against what the real app answers for every exercise of the bank (not frozen copies: they follow the app)."""

    @classmethod
    def setUpClass(cls):
        cls.srv = RunningServer()
        cls.addClassCleanup(cls.srv.close)
        cls.problems = cls.srv.client.get("/api/problems")[1]
        cls.progress = cls.srv.client.get("/api/progress")[1]

    def test_every_exercise_in_both_languages(self):
        self.assertGreater(len(self.problems), 50)
        for p in self.problems:
            for lang in ("en", "es"):
                status, payload = self.srv.client.get(f"/api/problems/{p['id']}?lang={lang}")
                self.assertEqual(200, status, p["id"])
                e = views.exercise(p, payload, lang)
                text = json.dumps(e)
                self.assertEqual(p["id"], e["id"])
                self.assertEqual(p["module"], e["module"])
                self.assertEqual([t["title"] for t in payload["tests"]] if payload["kind"] == "code" else [], [t["title"] for t in e["graded_tests"]], p["id"])
                self.assertLess(len(text), 200_000, p["id"])
                if payload["kind"] == "quiz":
                    self.assertTrue(e["questions"], p["id"])
                    self.assertFalse({"expected", "explanation", "explanation_en"} & set(keys(e)), p["id"])
                    self.assertEqual({"id", "topic", "code"}, {k for q in e["questions"] for k in q}, p["id"])
                else:
                    self.assertTrue(e["statement"].strip(), p["id"])
                    self.assertFalse({"reference", "solution", "harness", "approach", "review"} & set(keys(e)), p["id"])
                if payload.get("files"):
                    self.assertEqual(len(payload["files"]), len(e["files"]), p["id"])

    def test_the_list_and_progress_of_the_real_app(self):
        out = views.list_exercises(self.problems, self.progress, limit=100)
        self.assertEqual(len(self.problems), out["total"])
        self.assertEqual(sum(out["modules"].values()), len(self.problems))
        self.assertTrue(all(e["state"] == "new" for e in out["exercises"]))
        prog = views.progress(self.problems, self.progress, self.srv.client.get("/api/daily")[1])
        self.assertEqual((len(self.problems), 0, 0), (prog["total_exercises"], prog["solved"], prog["attempted"]))
        self.assertIn("today", prog)
        paths = views.paths(self.srv.client.get("/api/paths?lang=en")[1], self.problems, self.progress, "en")["paths"]
        self.assertTrue(paths and all(p["total"] == len(p["exercises"]) and p["next"] for p in paths))
        cards = views.card_list(self.srv.client.get("/api/theory?lang=en")[1])["cards"]
        self.assertTrue(cards)
        card = views.card(self.srv.client.get(f"/api/theory/{cards[0]['id']}?lang=en")[1])["card"]
        self.assertTrue(card["body"] and card["exercises"])

    def test_the_author_the_app_now_reports_reaches_the_view(self):
        p = next(p for p in self.problems if p["id"] == "001-seat-lookup")
        e = views.exercise(p, self.srv.client.get("/api/problems/001-seat-lookup")[1], "en")
        self.assertIn("Javier Morales Barrera", e["author"])
        self.assertEqual(json.loads((ROOT / "problems/001-seat-lookup/meta.json").read_text())["author"][:120], e["author"])
        self.assertEqual("builtin", e["source"])


if __name__ == "__main__":
    unittest.main()
