"""Spec 0003: hands-on SQL (engine safety, grading on two datasets, API, exam flow) without a JVM and without Docker."""
import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

from interview_lab.adapters.fs_catalog import FsCatalog
from interview_lab.adapters.fs_problems import FsProblems
from interview_lab.adapters.sql_engines import MariaDbEngine, SqlError, SqliteEngine
from interview_lab.adapters.sql_grader import SqlGrader, SqlSets
from interview_lab.domain import sqlrules
from tests.helpers import ROOT, RunningServer

SEED = ["CREATE TABLE t(id INTEGER PRIMARY KEY, name TEXT); INSERT INTO t VALUES (1,'a'),(2,'b'),(3,'c');"]
EX = "sql-001-vip-customers"


class RulesTest(unittest.TestCase):
    def test_same_rows_in_any_order_when_order_does_not_matter(self):
        self.assertIsNone(sqlrules.compare([(1, "a"), (2, "b")], [(2, "b"), (1, "a")], ordered=False))
        self.assertEqual("values", sqlrules.compare([(1, "a"), (2, "b")], [(2, "b"), (1, "a")], ordered=True)["kind"])

    def test_the_reason_is_columns_rows_or_values(self):
        self.assertEqual("columns", sqlrules.compare([(1, "a")], [(1,)], True)["kind"])
        self.assertEqual("rows", sqlrules.compare([(1,), (2,)], [(1,)], True)["kind"])
        w = sqlrules.compare([(1, "a"), (2, "b")], [(1, "a"), (2, "x")], True)
        self.assertEqual(("values", 2), (w["kind"], w["row"]))

    def test_numbers_compare_by_value(self):
        self.assertIsNone(sqlrules.compare([(5, 2.5)], [(5.0, 2.50001)], True))     # 5 == 5.0 and 4 decimals are enough
        self.assertIsNotNone(sqlrules.compare([(5, 2.5)], [(5, 2.6)], True))
        self.assertIsNone(sqlrules.compare([(None, "x")], [(None, "x")], True))     # NULL matches NULL

    def test_a_single_statement_is_recognised_around_quotes_and_comments(self):
        for ok in ("SELECT 1", "SELECT 1;", "SELECT ';' ; ", "SELECT 1 -- ; no", "SELECT 'it''s; fine'", "SELECT /* ; */ 1"):
            self.assertTrue(sqlrules.single_statement(ok), ok)
        for bad in ("SELECT 1; SELECT 2", "SELECT 1;;x", "DROP TABLE t; --"):
            self.assertFalse(sqlrules.single_statement(bad), bad)


class EngineSafetyTest(unittest.TestCase):
    engine = SqliteEngine()

    def test_a_select_returns_columns_and_rows(self):
        r = self.engine.run(SEED, "SELECT id, name FROM t ORDER BY id")
        self.assertEqual((["id", "name"], [[1, "a"], [2, "b"], [3, "c"]], False), (r["columns"], r["rows"], r["truncated"]))

    def test_only_reading_is_allowed(self):
        for q in ("DROP TABLE t", "INSERT INTO t VALUES (9,'z')", "UPDATE t SET name='x'", "DELETE FROM t", "CREATE TABLE u(x)",
                  "ATTACH 'x.db' AS x", "PRAGMA table_info(t)", "VACUUM", "SELECT load_extension('x')", "BEGIN"):
            with self.assertRaises(SqlError, msg=q):
                self.engine.run(SEED, q)

    def test_one_statement_only_and_no_empty_query(self):
        for q in ("SELECT 1; SELECT 2", "", "   ", "-- nothing"):
            with self.assertRaises(SqlError, msg=repr(q)):
                self.engine.run(SEED, q)

    def test_a_runaway_query_is_stopped(self):
        with self.assertRaises(SqlError) as cm:
            self.engine.run(SEED, "WITH RECURSIVE c(x) AS (SELECT 1 UNION ALL SELECT x+1 FROM c) SELECT count(*) FROM c", timeout_s=0.4)
        self.assertIn("seconds", str(cm.exception))

    def test_a_huge_string_is_refused_and_a_big_result_is_cut(self):
        with self.assertRaises(SqlError):
            self.engine.run(SEED, "SELECT hex(zeroblob(100000000))")
        r = self.engine.run(SEED, "WITH RECURSIVE c(x) AS (SELECT 1 UNION ALL SELECT x+1 FROM c WHERE x < 1000) SELECT x FROM c")
        self.assertEqual((200, True), (len(r["rows"]), r["truncated"]))

    def test_errors_carry_a_readable_message_and_each_run_has_fresh_data(self):
        with self.assertRaises(SqlError) as cm:
            self.engine.run(SEED, "SELECT * FROM missing")
        self.assertIn("missing", str(cm.exception))
        self.assertEqual(3, len(self.engine.run(SEED, "SELECT * FROM t")["rows"]))                       # nothing leaks between runs

    def test_too_long_a_query_is_refused(self):
        with self.assertRaises(SqlError):
            self.engine.run(SEED, "SELECT '" + "x" * 30000 + "'")


class MariaDbEngineTest(unittest.TestCase):
    """No Docker here: a fake `docker exec` shows what the adapter sends and how it reads the answer."""

    def fake(self, answers):
        calls = []

        def run(cmd, input=None, capture_output=None, text=None, timeout=None):
            calls.append((cmd, input))
            out = answers.pop(0) if answers else SimpleNamespace(returncode=0, stdout="", stderr="")
            return out
        return run, calls

    def test_it_seeds_a_throwaway_database_runs_as_the_read_only_user_and_drops_it(self):
        ok = lambda out="": SimpleNamespace(returncode=0, stdout=out, stderr="")   # noqa: E731
        run, calls = self.fake([ok(), ok("id\tname\n1\ta\n2\tNULL\n"), ok()])
        r = MariaDbEngine("box", run=run).run(SEED, "SELECT id, name FROM t")
        self.assertEqual((["id", "name"], [["1", "a"], ["2", None]]), (r["columns"], r["rows"]))
        self.assertTrue(all(c[0][:5] == ["docker", "exec", "-i", "box", "mariadb"] for c in calls))
        self.assertIn("-uroot", calls[0][0])
        self.assertIn("TO 'ilab_ro'@'localhost'", calls[0][1])                     # both accounts of the read-only user get SELECT on the throw-away DB
        self.assertIn("TO 'ilab_ro'@'%'", calls[0][1])
        self.assertIn("-uilab_ro", calls[1][0])                                    # the student's query never runs as root
        self.assertIn("max_statement_time", calls[1][1])
        self.assertIn("DROP DATABASE", calls[2][1])                                # cleaned up

    def test_it_drops_the_database_even_when_the_query_fails(self):
        ok = SimpleNamespace(returncode=0, stdout="", stderr="")
        bad = SimpleNamespace(returncode=1, stdout="", stderr="ERROR 1146: Table 'x.missing' doesn't exist\n")
        run, calls = self.fake([ok, bad, ok])
        with self.assertRaises(SqlError):
            MariaDbEngine("box", run=run).run(SEED, "SELECT * FROM missing")
        self.assertIn("DROP DATABASE", calls[-1][1])

    def test_it_refuses_several_statements_before_calling_docker(self):
        run, calls = self.fake([])
        with self.assertRaises(SqlError):
            MariaDbEngine("box", run=run).run(SEED, "SELECT 1; DROP TABLE t")
        self.assertEqual([], calls)

    def test_it_is_available_only_when_the_server_answers_and_the_read_only_user_exists(self):
        """The image runs its init script on a temporary server and then restarts: a bare `SELECT 1` passed too early (first CI run of
        the `mariadb` job: exercises 1-2 found no user, 3-7 found no server), so the read-only user the script creates must exist."""
        ok = lambda out="": SimpleNamespace(returncode=0, stdout=out, stderr="")   # noqa: E731
        run, calls = self.fake([ok("2\n")])
        self.assertTrue(MariaDbEngine("box", run=run).available())
        self.assertIn("-uroot", calls[0][0])
        self.assertIn("ilab_ro", calls[0][0][-1])                                  # it asks for the user, over the socket like run() does
        self.assertNotIn("-h127.0.0.1", calls[0][0])                               # not TCP: the 11.4+ client verifies the certificate there
        down = SimpleNamespace(returncode=1, stdout="", stderr="ERROR 2002 (HY000): Can't connect to local server through socket")
        for answer in (ok("0\n"), ok("1\n"), down):                                # no init script / half created / server not up yet
            run, _ = self.fake([answer])
            self.assertFalse(MariaDbEngine("box", run=run).available())

    def test_it_is_not_available_without_the_docker_command(self):
        def run(*args, **kwargs):
            raise FileNotFoundError("docker")
        self.assertFalse(MariaDbEngine("box", run=run).available())


class GradingTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.home = Path(tempfile.mkdtemp(prefix="ilab-sql-"))
        cls.problems = FsProblems(ROOT, cls.home)
        cls.grader = SqlGrader(cls.problems, SqlSets(ROOT, cls.home), {"sqlite": SqliteEngine()})

    def grade(self, query, pid=EX):
        f = self.home / "q.sql"
        f.write_text(query)
        return self.grader.grade(pid, f, "en")

    def test_the_reference_scores_everything_and_the_starter_does_not(self):
        ref = self.grade((ROOT / "problems" / EX / "solution.sql").read_text())
        self.assertEqual(ref["max"], ref["score"])
        starter = self.grade((ROOT / "problems" / EX / "starter.sql").read_text())
        self.assertLess(starter["score"], starter["max"])

    def test_a_query_that_hard_codes_the_visible_answer_fails_on_the_hidden_data(self):
        r = self.grade("SELECT 'Ana Torres' AS name, 'Monterrey' AS city UNION ALL SELECT 'Carla Mena', 'Monterrey' UNION ALL SELECT 'Elena Soto', 'CDMX' ORDER BY 1")
        verdict = {t["id"]: t["passed"] for t in r["tests"]}
        self.assertTrue(verdict["sample"])
        self.assertFalse(verdict["hidden"])
        self.assertTrue(next(t for t in r["tests"] if t["id"] == "hidden")["detail"])      # says why, without showing the hidden rows
        self.assertNotIn("Hugo", json.dumps(r))

    def test_a_syntax_error_is_reported_as_a_failed_run_not_a_crash(self):
        r = self.grade("SELEC name FROM customers")
        self.assertFalse(r["compile"]["ok"])
        self.assertIn("syntax", r["compile"]["message"].lower())
        self.assertEqual(0, r["score"])

    def test_the_technique_check_ignores_comments(self):
        good = (ROOT / "problems" / EX / "solution.sql").read_text()
        no_where = "SELECT name, city FROM customers ORDER BY name"
        faked = "-- WHERE is mentioned here only\n" + no_where
        for q, expect in ((good, True), (faked, False)):
            self.assertEqual(expect, next(t for t in self.grade(q)["tests"] if t["id"] == "technique")["passed"], q)

    def test_the_order_matters_only_when_the_exercise_says_so(self):
        reversed_order = "SELECT name, city FROM customers WHERE vip = 1 ORDER BY name DESC"
        self.assertFalse(next(t for t in self.grade(reversed_order)["tests"] if t["id"] == "sample")["passed"])    # this exercise is ordered

    def test_every_sql_exercise_has_a_lesson_a_dataset_and_a_valid_meta(self):
        ids = [p["id"] for p in self.problems.list_summaries() if p["language"] == "sql"]
        self.assertEqual(24, len(ids))
        for pid in ids:
            public = self.problems.public(pid, "en")
            self.assertTrue(public["lesson"] and public["lesson_es"] and public["statement_es"], pid)
            self.assertEqual(100, sum(t["points"] for t in public["tests"]), pid)


class CatalogEnginesTest(unittest.TestCase):
    def test_an_exercise_for_an_engine_that_is_not_running_is_not_offered(self):
        home = Path(tempfile.mkdtemp(prefix="ilab-eng-"))
        d = home / "problems" / "sql-maria-only"
        d.mkdir(parents=True)
        d.joinpath("meta.json").write_text(json.dumps({"id": "sql-maria-only", "title": "x", "time_limit_min": 5, "module": "sql-lab", "level": "mid",
                                                       "language": "sql", "engine": "mariadb", "tags": [], "tests": []}))
        problems = FsProblems(ROOT, home)
        for engines, expected in (({"sqlite"}, False), ({"sqlite", "mariadb"}, True)):
            cat = FsCatalog(ROOT, home, problems, home / "none", engines=lambda e=engines: e)
            self.assertEqual(expected, any(c["ref"].get("id") == "sql-maria-only" for c in cat.candidates()), engines)


class SqlApiTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.srv = RunningServer()
        cls.c = cls.srv.client

    @classmethod
    def tearDownClass(cls):
        cls.srv.close()

    def test_the_problem_page_data_has_the_lesson_and_the_tables(self):
        st, p = self.c.get(f"/api/problems/{EX}?lang=en")
        self.assertEqual((200, "sql"), (st, p["language"]))
        self.assertIn("SELECT", p["starter"])
        self.assertTrue(p["lesson"])
        names = {t["name"] for t in p["tables"]}
        self.assertEqual({"customers", "products", "orders", "order_items"}, names)
        cust = next(t for t in p["tables"] if t["name"] == "customers")
        self.assertEqual(["id", "name", "city", "signup_date", "vip"], [c["name"] for c in cust["columns"]])
        self.assertEqual(3, len(cust["sample"]["rows"]))
        self.assertNotIn("solution", json.dumps(p).lower().replace("solutions", ""))        # the reference never leaves the server

    def test_run_shows_the_rows_and_reports_errors_without_failing(self):
        st, r = self.c.post("/api/sql/run", {"problem": EX, "query": "SELECT name FROM customers WHERE vip = 1 ORDER BY name"})
        self.assertEqual((200, True, [["Ana Torres"], ["Carla Mena"], ["Elena Soto"]]), (st, r["ok"], r["rows"]))
        st, r = self.c.post("/api/sql/run", {"problem": EX, "query": "DROP TABLE customers"})
        self.assertEqual((200, False), (st, r["ok"]))
        self.assertTrue(r["error"])
        st, r = self.c.post("/api/sql/run", {"problem": EX, "query": "SELECT COUNT(*) FROM customers"})
        self.assertEqual(7, r["rows"][0][0])                                                  # the earlier DROP did nothing

    def test_run_refuses_bad_requests(self):
        for body in ({"problem": "001-seat-lookup", "query": "SELECT 1"}, {"problem": EX, "query": 5}, {"problem": 5, "query": "SELECT 1"}, {"problem": "nope-nope", "query": "SELECT 1"}, {}):
            self.assertEqual(400, self.c.post("/api/sql/run", body)[0], body)

    def test_grading_through_the_normal_endpoint(self):
        ref = (ROOT / "problems" / EX / "solution.sql").read_text()
        st, rep = self.c.post("/api/grade", {"problem": EX, "code": ref, "lang": "en"})
        self.assertEqual((200, rep["max"]), (st, rep["score"]))

    def test_a_simulation_can_mix_in_sql_exercises_and_is_scored_by_the_server(self):
        st, e = self.c.post("/api/exams", {"seniority": "mid", "language": "java", "version": 21, "modules": ["sql-lab"], "counts": {"sql-lab": 2}, "banks": [], "lang": "en"})
        self.assertEqual(200, st, e)
        items = e["sections"][0]["items"]
        self.assertEqual(2, len(items))
        self.assertTrue(all(i["type"] == "code" for i in items))
        att = "a" * 32
        self.c.post(f"/api/exams/{e['id']}/start", {"section": 0, "attempt": att})
        first = items[0]["id"]
        ref = (ROOT / "problems" / first / "solution.sql").read_text()
        st, rep = self.c.post("/api/grade", {"problem": first, "code": ref, "lang": "en", "exam": e["id"], "attempt": att})
        self.assertEqual((200, rep["max"]), (st, rep["score"]))
        st, fin = self.c.post(f"/api/exams/{e['id']}/finish", {"sections": [{"section": 0}], "attempt": att, "lang": "en"})
        self.assertEqual(200, st, fin)
        self.assertEqual(50, fin["sections"][0]["score"])                                 # one of two exercises solved, the other never sent

    def test_the_module_is_listed_with_its_count(self):
        _, mods = self.c.get("/api/modules")
        lab = next(m for m in mods["modules"] if m["id"] == "sql-lab")
        self.assertEqual(24, lab["count"])


if __name__ == "__main__":
    unittest.main()
