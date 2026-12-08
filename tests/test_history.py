"""History and analytics: pure analytics, the SQLite adapter, and the HTTP flow (finish exam -> dashboard data)."""
import json
import tempfile
import unittest
from datetime import date, timedelta
from pathlib import Path

from interview_lab.adapters.sqlite_history import MIGRATIONS, SqliteHistory
from interview_lab.domain import analytics
from tests.helpers import RunningServer


def run(exam_id="e1", when="2026-11-10 10:00:00", overall=50.0, sections=None, missed=None, title="T"):
    return {"exam_id": exam_id, "finished_at": when, "title": title, "seniority": "sr", "language": "java", "version": 21,
            "overall_pct": overall, "total_minutes": 20, "used_minutes": 10,
            "sections": sections if sections is not None else [{"module": "sql", "title": "SQL", "pct": overall, "correct": 2, "total": 5, "used_min": 4, "allotted_min": 6}],
            "missed": missed or []}


class TestAnalytics(unittest.TestCase):
    def test_delta_needs_two_points_and_compares_with_previous_mean(self):
        self.assertIsNone(analytics.delta([50]))
        self.assertEqual(analytics.delta([40, 60]), 20.0)
        self.assertEqual(analytics.delta([30, 50, 70, 80]), 30.0)         # 80 - mean(30,50,70)

    def test_streak_counts_back_from_today_or_yesterday(self):
        days = {"2026-11-08", "2026-11-09", "2026-11-10"}
        self.assertEqual(analytics.streak_days(days, date(2026, 11, 10)), 3)
        self.assertEqual(analytics.streak_days({"2026-11-09"}, date(2026, 11, 10)), 1)      # nothing yet today, but yesterday counts
        self.assertEqual(analytics.streak_days({"2026-11-01"}, date(2026, 11, 10)), 0)

    def test_the_active_days_are_those_with_a_submission_or_a_simulation_that_sent_something(self):
        runs = [dict(run("a", "2026-11-09 09:00:00"), id=1), dict(run("b", "2026-11-10 09:00:00"), id=2, abandoned=1)]
        attempts = [{"problem_id": "p", "kind": "code", "attempted_at": "2026-11-08 10:00:00", "score": 1, "max": 2, "passed": 0, "total": 1}]
        self.assertEqual({"2026-11-08", "2026-11-09"}, analytics.active_days(runs, attempts))          # a simulation finished with nothing sent is not a day of practice

    def test_the_longest_streak_is_the_longest_run_of_consecutive_days(self):
        self.assertEqual(0, analytics.longest_streak(set()))
        self.assertEqual(1, analytics.longest_streak({"2026-11-01"}))
        self.assertEqual(3, analytics.longest_streak({"2026-11-01", "2026-11-02", "2026-11-04", "2026-11-05", "2026-11-06", "2026-11-09"}))
        self.assertEqual(2, analytics.longest_streak({"2026-10-31", "2026-11-01"}))                     # across a month...
        self.assertEqual(3, analytics.longest_streak({"2026-12-31", "2027-01-01", "2027-01-02"}))       # ...and across a year
        self.assertEqual(1, analytics.longest_streak({"not a day", "2026-11-01"}))                      # a value that is not a day is ignored

    def test_the_calendar_is_26_weeks_that_start_on_a_monday_and_end_with_this_one(self):
        today = date(2026, 12, 9)                                                                       # a Wednesday
        out = analytics.activity([], [], today)
        self.assertEqual("2026-12-09", out["today"])
        self.assertEqual(26, out["weeks"])
        first = date.fromisoformat(out["from"])
        self.assertEqual(0, first.weekday())                                                            # a Monday
        self.assertEqual(date(2026, 12, 7) - timedelta(weeks=25), first)                                # the Monday of this week, 25 weeks back
        self.assertEqual({}, out["days"])

    def test_the_calendar_counts_what_was_done_each_day_inside_the_window_only(self):
        today = date(2026, 12, 9)
        first = analytics.activity([], [], today)["from"]
        runs = [dict(run("a", "2026-12-07 09:00:00"), id=1), dict(run("b", "2026-12-07 18:00:00"), id=2), dict(run("c", "2026-12-08 08:00:00"), id=3, abandoned=1)]
        att = lambda when: {"problem_id": "p", "kind": "code", "attempted_at": when, "score": 1, "max": 2, "passed": 0, "total": 1}      # noqa: E731
        attempts = [att("2026-12-07 10:00:00"), att(first + " 00:00:01"), att("2026-06-14 23:59:59"), att("2026-12-10 09:00:00")]
        out = analytics.activity(runs, attempts, today)
        self.assertEqual({first: 1, "2026-12-07": 3}, out["days"])                                       # two simulations and a submission; the first day of the window
        # left out: the day before the window, tomorrow, and the simulation that sent nothing

    def test_summarize_orders_weakest_modules_first_and_counts_tags(self):
        runs = [
            dict(run("a", "2026-11-09 09:00:00", 70, [{"module": "sql", "title": "SQL", "pct": 80, "correct": 4, "total": 5, "used_min": 4, "allotted_min": 6},
                                                      {"module": "unix", "title": "Unix", "pct": 40, "correct": 2, "total": 5, "used_min": 6, "allotted_min": 6}],
                      [{"section": "Unix", "question": "q", "expected": "x", "tags": ["permissions"]}]), id=1),
            dict(run("b", "2026-11-10 09:00:00", 60, [{"module": "unix", "title": "Unix", "pct": 60, "correct": 3, "total": 5, "used_min": 5, "allotted_min": 6}],
                      [{"section": "Unix", "question": "q2", "expected": "y", "tags": ["permissions", "pipes"]}]), id=2),
        ]
        out = analytics.summarize(runs, [{"problem_id": "p1", "kind": "code", "attempted_at": "2026-11-10 10:00:00", "score": 5, "max": 10, "passed": 1, "total": 2},
                                         {"problem_id": "p1", "kind": "code", "attempted_at": "2026-11-10 11:00:00", "score": 10, "max": 10, "passed": 2, "total": 2}],
                                date(2026, 11, 10))
        self.assertEqual([m["module"] for m in out["modules"]], ["unix", "sql"])             # weakest first
        self.assertEqual(out["weak_tags"][0], {"tag": "permissions", "count": 2, "last_seen": "2026-11-10"})
        self.assertEqual(out["kpis"]["runs"], 2)
        self.assertEqual(out["kpis"]["streak_days"], 2)
        self.assertEqual(out["kpis"]["longest_streak"], 2)
        self.assertEqual(out["activity"]["days"], {"2026-11-09": 1, "2026-11-10": 3})         # one simulation; then one simulation and two submissions
        self.assertEqual(out["code"][0]["improved"], 50.0)
        self.assertEqual(out["recent"][0]["id"], 2)                                          # newest first

    def test_empty_history_is_safe(self):
        out = analytics.summarize([], [])
        self.assertEqual(out["kpis"]["runs"], 0)
        self.assertIsNone(out["kpis"]["avg_overall"])
        self.assertEqual(out["kpis"]["longest_streak"], 0)
        self.assertEqual(out["activity"]["days"], {})
        self.assertEqual(out["activity"]["weeks"], 26)


class TestSqliteHistory(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp(prefix="ilab-hist-"))
        self.h = SqliteHistory(self.dir / "ilab.db")

    def test_schema_is_versioned_and_reopening_is_safe(self):
        self.assertEqual(self.h.schema_version(), len(MIGRATIONS))
        self.assertEqual(SqliteHistory(self.dir / "ilab.db").schema_version(), len(MIGRATIONS))

    def test_the_second_migration_keeps_the_data_and_marks_only_the_runs_that_scored_nothing(self):
        import sqlite3
        path = self.dir / "old.db"
        c = sqlite3.connect(path)
        c.executescript(MIGRATIONS[0] + "\nPRAGMA user_version=1;")                      # a database as the first version left it
        c.execute("INSERT INTO profiles(id, name) VALUES ('local', 'Local')")
        for rid, when, pct, correct in ((1, "2026-11-01 10:00:00", 0.0, 0), (2, "2026-11-02 10:00:00", 55.0, 6), (3, "2026-11-03 10:00:00", 0.0, None), (4, "2026-11-04 10:00:00", 0.0, 2)):
            c.execute("INSERT INTO exam_runs(id, profile_id, exam_id, finished_at, overall_pct) VALUES (?, 'local', ?, ?, ?)", (rid, f"e{rid}", when, pct))
            c.execute("INSERT INTO section_results(run_id, module, pct, correct, total) VALUES (?, 'sql', ?, ?, 10)", (rid, pct, correct))
        c.commit(); c.close()
        h = SqliteHistory(path)
        self.assertEqual(len(MIGRATIONS), h.schema_version())
        runs = {r["id"]: r for r in h.runs("local")}
        self.assertEqual({1: 1, 2: 0, 3: 1, 4: 0}, {i: r["abandoned"] for i, r in runs.items()})         # 0 % with no correct answer: abandoned; the rest as they were
        self.assertEqual([55.0], [r["overall_pct"] for r in runs.values() if r["overall_pct"] > 0])        # nothing was lost
        self.assertEqual(4, len(runs))
        out = analytics.summarize(h.runs("local"), [])
        self.assertEqual((2, 2, 27.5), (out["kpis"]["runs"], out["kpis"]["abandoned"], out["kpis"]["avg_overall"]))

    def test_an_assessment_run_keeps_its_scale_score_and_the_facts_about_how_it_was_taken(self):
        facts = {"profile": "rising", "tasks_count": 4, "tiers": [1, 2, 3, 4], "minutes": 70, "integrity": {"switches": 2}}
        rid = self.h.record_run("local", run() | {"scale_score": 482, "assessment": facts})
        got = self.h.run("local", rid)
        self.assertEqual((482, facts), (got["scale_score"], got["assessment"]))
        plain = self.h.run("local", self.h.record_run("local", run() | {"exam_id": "other", "finished_at": "2026-12-03 10:00:00"}))
        self.assertEqual((None, None), (plain["scale_score"], plain["assessment"]))                      # an ordinary simulation has neither
        out = analytics.summarize(self.h.runs("local"), [])
        self.assertEqual({482, None}, {r["scale_score"] for r in out["recent"]})

    def test_the_third_migration_adds_the_columns_without_touching_the_rows(self):
        import sqlite3
        path = self.dir / "v2.db"
        c = sqlite3.connect(path)
        c.executescript(MIGRATIONS[0] + MIGRATIONS[1] + "\nPRAGMA user_version=2;")
        c.execute("INSERT INTO profiles(id, name) VALUES ('local', 'Local')")
        c.execute("INSERT INTO exam_runs(id, profile_id, exam_id, finished_at, overall_pct) VALUES (1, 'local', 'e1', '2026-12-01 10:00:00', 55.0)")
        c.commit(); c.close()
        h = SqliteHistory(path)
        self.assertEqual(len(MIGRATIONS), h.schema_version())
        row = h.runs("local")[0]
        self.assertEqual((55.0, None, None), (row["overall_pct"], row["scale_score"], row["assessment"]))

    def test_records_run_with_sections_and_missed_and_is_idempotent(self):
        rid = self.h.record_run("local", run(missed=[{"section": "SQL", "question": "q", "expected": "x", "explanation": "e", "tags": ["join"]}]))
        self.assertEqual(self.h.record_run("local", run()), rid)                              # same exam, same second
        r = self.h.run("local", rid)
        self.assertEqual(r["sections"][0]["module"], "sql")
        self.assertEqual(r["missed"][0]["tags"], ["join"])
        self.assertEqual(len(self.h.runs("local")), 1)

    def test_profiles_are_isolated(self):
        self.h._ensure_profile("other", "Other")
        self.h.record_run("local", run("a"))
        self.h.record_run("other", run("b", "2026-11-10 11:00:00"))
        self.assertEqual([r["exam_id"] for r in self.h.runs("local")], ["a"])
        self.assertEqual([r["exam_id"] for r in self.h.runs("other")], ["b"])

    def test_legacy_jsonl_is_imported_once_and_bad_lines_are_skipped(self):
        runs_dir, exams_dir = self.dir / "runs", self.dir / "exams"
        runs_dir.mkdir()
        exams_dir.mkdir()
        (exams_dir / "x1.json").write_text(json.dumps({"id": "x1", "title": "Old", "total_minutes": 30, "config": {"seniority": "mid", "language": "java", "version": 17}}))
        (runs_dir / "exams.jsonl").write_text(json.dumps({"exam": "x1", "when": "2026-11-01 10:00:00", "score": 60, "max": 100, "sections": [{"module": "sql", "score": 60, "max": 100}]}) + "\nnot json\n")
        (runs_dir / "results.jsonl").write_text(json.dumps({"timestamp": "2026-11-01 10:05:00", "problem": "p1", "score": 5, "max": 10}) + "\n")
        self.assertEqual(self.h.import_legacy(runs_dir, exams_dir), {"runs": 1, "attempts": 1, "skipped": False})
        self.assertTrue(self.h.import_legacy(runs_dir, exams_dir)["skipped"])
        self.assertEqual(self.h.runs("local")[0]["title"], "Old")
        self.assertEqual(len(self.h.attempts("local")), 1)


class TestHistoryApi(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.srv = RunningServer()
        cls.c = cls.srv.client

    @classmethod
    def tearDownClass(cls):
        cls.srv.close()

    def test_finishing_an_exam_feeds_the_dashboard(self):
        st, exam = self.c.post("/api/exams", {"seniority": "sr", "language": "java", "version": 21, "pace": "standard", "modules": ["sql"], "banks": [], "lang": "es"})
        self.assertEqual(st, 200)
        att = "1" * 32
        self.c.post(f"/api/exams/{exam['id']}/start", {"section": 0, "attempt": att})
        wrong = {i["key"]: 99 for i in exam["sections"][0]["items"]}                                 # a real attempt that scores 0 (an option that does not exist)
        st, rep = self.c.post(f"/api/exams/{exam['id']}/section", {"section": 0, "answers": wrong, "lang": "es", "attempt": att})
        self.assertEqual(st, 200)
        st, _ = self.c.post(f"/api/exams/{exam['id']}/finish", {"sections": [{"section": 0}], "attempt": att, "lang": "es"})
        self.assertEqual(st, 200)
        st, data = self.c.get("/api/history")
        self.assertEqual(st, 200)
        self.assertEqual(data["kpis"]["runs"], 1)
        self.assertEqual(data["kpis"]["avg_overall"], 0.0)
        self.assertTrue(data["weak_tags"])                                  # the missed questions come from the server's own grading
        run_id = data["recent"][0]["id"]
        st, detail = self.c.get(f"/api/history/runs/{run_id}")
        self.assertEqual((st, len(detail["sections"])), (200, 1))
        self.assertEqual(len(rep["items"]), len(detail["missed"]))

    def test_a_simulation_finished_without_sending_anything_is_abandoned_and_does_not_count(self):
        st, exam = self.c.post("/api/exams", {"seniority": "sr", "language": "java", "version": 21, "pace": "standard", "modules": ["sql"], "banks": [], "lang": "es"})
        att = "2" * 32
        self.c.post(f"/api/exams/{exam['id']}/start", {"section": 0, "attempt": att})
        self.assertEqual(200, self.c.post(f"/api/exams/{exam['id']}/finish", {"sections": [{"section": 0}], "attempt": att, "lang": "es"})[0])      # nothing was sent
        data = self.c.get("/api/history")[1]
        self.assertGreaterEqual(data["kpis"]["abandoned"], 1)
        self.assertTrue(any(r["abandoned"] and r["overall"] == 0.0 for r in data["recent"]))      # it is listed, marked as abandoned
        self.assertNotIn(exam["id"], [t["title"] for t in data["trend"]])                          # ...but it is not a point of the trend
        counted = [r for r in data["recent"] if not r["abandoned"]]
        self.assertTrue(all(r["overall"] is not None for r in counted))

    def test_unknown_run_is_404_and_bad_id_is_not_routed(self):
        self.assertEqual(self.c.get("/api/history/runs/999999")[0], 404)
        self.assertEqual(self.c.get("/api/history/runs/abc")[0], 404)

    def test_code_attempt_is_recorded(self):
        st, _ = self.c.post("/api/grade", {"problem": "001-seat-lookup", "code": "class Solution {}", "lang": "es"})
        self.assertEqual(st, 200)
        _, data = self.c.get("/api/history")
        self.assertTrue(any(p["problem"] == "001-seat-lookup" for p in data["code"]))


if __name__ == "__main__":
    unittest.main()
