"""Spec 0015: today's challenge. The rules over plain data (domain), the use case with a fixed date and a history of its own (service), and the endpoint over the
real server and the exercises that ship. The page and the browser are checked in test_daily_pages.py and tests/e2e/test_daily.py."""
import unittest
from datetime import date, timedelta
from pathlib import Path

from interview_lab.application.daily import DailyService
from interview_lab.application.services import PROFILE
from interview_lab.domain import daily
from tests.helpers import RunningServer

DAY = date(2026, 12, 7)


def prob(pid, module="coding", difficulty="easy", tags=(), kind="code"):
    return {"id": pid, "title": pid.upper(), "module": module, "difficulty": difficulty, "tags": list(tags), "kind": kind}


def attempted(best, top=100):
    return {"state": "attempted", "best": best, "max": top, "attempts": 1, "last": "2026-12-01 10:00:00"}


SOLVED = {"state": "solved", "best": 100, "max": 100, "attempts": 1, "last": "2026-12-01 10:00:00"}


def mod(module, avg, title=None):
    return {"module": module, "title": title or module.upper(), "avg": avg}


def missed(tag, count):
    return {"tag": tag, "count": count, "last_seen": "2026-12-01"}


def ids(ranked):
    return [p["id"] for p in ranked]


class RankTest(unittest.TestCase):
    def rank(self, problems, progress=None, modules=(), weak=()):
        return daily.rank(problems, progress or {}, list(modules), list(weak))

    def test_with_no_history_the_easiest_come_first_in_the_suggested_order(self):
        problems = [prob("h1", difficulty="hard"), prob("e1"), prob("m1", difficulty="medium"), prob("e2"), prob("quiz", difficulty=None, kind="quiz")]
        ranked, reason = self.rank(problems)
        self.assertEqual(["e1", "e2", "m1", "h1", "quiz"], ids(ranked))             # an exercise with no difficulty comes after the others
        self.assertEqual({"kind": "start_easy"}, reason)

    def test_a_solved_exercise_is_never_a_candidate(self):
        ranked, _ = self.rank([prob("a"), prob("b"), prob("c")], {"a": SOLVED, "c": SOLVED})
        self.assertEqual(["b"], ids(ranked))

    def test_nothing_left_means_no_ranking(self):
        self.assertIsNone(self.rank([prob("a")], {"a": SOLVED}))
        self.assertIsNone(self.rank([]))

    def test_an_exercise_attempted_and_not_solved_comes_first_the_closest_to_solved_first(self):
        problems = [prob("a"), prob("b"), prob("c"), prob("d")]
        ranked, reason = self.rank(problems, {"a": attempted(10), "b": SOLVED, "c": attempted(90)})
        self.assertEqual(["c", "a"], ids(ranked))                                   # d was never attempted: not a retake; b is solved
        self.assertEqual({"kind": "retake"}, reason)

    def test_the_same_closeness_keeps_the_suggested_order_and_a_score_out_of_zero_is_safe(self):
        ranked, _ = self.rank([prob("a"), prob("b"), prob("c")], {"a": attempted(50), "b": attempted(50), "c": attempted(0, 0)})
        self.assertEqual(["a", "b", "c"], ids(ranked))

    def test_a_retake_goes_before_a_weak_module(self):
        problems = [prob("c1", module="coding"), prob("s1", module="sql-lab")]
        ranked, reason = self.rank(problems, {"c1": attempted(20)}, [mod("sql-lab", 5.0)])
        self.assertEqual(["c1"], ids(ranked))
        self.assertEqual("retake", reason["kind"])

    def test_the_weakest_module_below_the_line_that_has_exercises_left(self):
        problems = [prob("c1", module="coding"), prob("s1", module="sql-lab", difficulty="hard"), prob("s2", module="sql-lab")]
        ranked, reason = self.rank(problems, modules=[mod("sql-lab", 10.0, "SQL lab"), mod("coding", 40.0)])
        self.assertEqual(["s2", "s1"], ids(ranked))                                  # only that module, the easiest first
        self.assertEqual({"kind": "weak_module", "module": "sql-lab", "title": "SQL lab", "avg": 10.0}, reason)

    def test_a_weak_module_with_nothing_left_is_skipped_for_the_next_one(self):
        problems = [prob("c1", module="coding"), prob("s1", module="sql-lab")]
        ranked, reason = self.rank(problems, {"s1": SOLVED}, [mod("sql-lab", 10.0), mod("coding", 40.0)])
        self.assertEqual(["c1"], ids(ranked))
        self.assertEqual("coding", reason["module"])

    def test_a_module_that_no_exercise_has_is_skipped(self):
        ranked, reason = self.rank([prob("c1", module="coding")], modules=[mod("java-cert", 20.0), mod("coding", 50.0)])
        self.assertEqual("coding", reason["module"])
        self.assertEqual(["c1"], ids(ranked))

    def test_the_passing_line_is_the_edge_of_weak(self):
        problems = [prob("c1", module="coding")]
        self.assertEqual("weak_module", self.rank(problems, modules=[mod("coding", 59.9)])[1]["kind"])
        self.assertEqual("start_easy", self.rank(problems, modules=[mod("coding", 60.0)])[1]["kind"])      # on the line is not weak
        self.assertEqual("start_easy", self.rank(problems, modules=[mod("coding", 75.0)])[1]["kind"])

    def test_three_modules_of_the_simulations_are_mapped_to_the_exercise_modules(self):
        for exam_module, exercise_module in (("sql", "sql-lab"), ("microservices", "microservices-lab"), ("devops", "containers-lab")):
            ranked, reason = self.rank([prob("x1", module="coding"), prob("x2", module=exercise_module)], modules=[mod(exam_module, 30.0, "From the exam")])
            self.assertEqual(["x2"], ids(ranked), exam_module)
            self.assertEqual({"kind": "weak_module", "module": exercise_module, "title": "From the exam", "avg": 30.0}, reason, exam_module)

    def test_missed_topics_go_first_inside_each_rule_the_most_missed_weighing_most(self):
        # start easy: the same difficulty, the one with the missed topic comes first although it is later in the list
        ranked, _ = self.rank([prob("a", tags=["x"]), prob("b", tags=["joins"]), prob("c", tags=["y"])], weak=[missed("joins", 3), missed("x", 1)])
        self.assertEqual(["b", "a", "c"], ids(ranked))
        # several tags add up
        ranked, _ = self.rank([prob("a", tags=["x"]), prob("b", tags=["y", "z"])], weak=[missed("x", 3), missed("y", 2), missed("z", 2)])
        self.assertEqual(["b", "a"], ids(ranked))
        # a missed topic outweighs the difficulty
        ranked, _ = self.rank([prob("easy", difficulty="easy"), prob("hard", difficulty="hard", tags=["joins"])], weak=[missed("joins", 1)])
        self.assertEqual(["hard", "easy"], ids(ranked))

    def test_missed_topics_also_go_first_in_a_weak_module_and_in_a_retake(self):
        problems = [prob("s1", module="sql-lab"), prob("s2", module="sql-lab", tags=["joins"])]
        ranked, _ = self.rank(problems, modules=[mod("sql-lab", 5.0)], weak=[missed("joins", 2)])
        self.assertEqual(["s2", "s1"], ids(ranked))
        ranked, _ = self.rank(problems, {"s1": attempted(90), "s2": attempted(10)}, weak=[missed("joins", 2)])
        self.assertEqual(["s2", "s1"], ids(ranked))                                 # the missed topic before the closeness

    def test_the_difficulty_order_is_easy_medium_hard_and_then_no_difficulty(self):
        problems = [prob("q", difficulty=None), prob("h", difficulty="hard"), prob("m", difficulty="medium"), prob("e", difficulty="easy"), prob("odd", difficulty="legendary")]
        self.assertEqual(["e", "m", "h", "q", "odd"], ids(self.rank(problems)[0]))   # a value that is not a difficulty is like none, and keeps the list order


class ChooseTest(unittest.TestCase):
    problems = [prob(f"p{i}") for i in range(1, 8)]                                 # seven easy ones: the first five are the candidates

    def choose(self, day, problems=None, progress=None, modules=(), weak=()):
        return daily.choose(problems if problems is not None else self.problems, progress or {}, list(modules), list(weak), day)

    def test_the_day_picks_one_of_the_first_five_and_walks_through_them(self):
        top = ["p1", "p2", "p3", "p4", "p5"]
        picked = [self.choose(DAY + timedelta(days=k))["id"] for k in range(10)]
        self.assertEqual([top[(DAY + timedelta(days=k)).toordinal() % 5] for k in range(10)], picked)
        self.assertEqual(top, sorted(set(picked)))                                   # five days, five different exercises; p6 and p7 are never offered
        self.assertEqual(picked[:5], picked[5:])

    def test_with_fewer_than_five_candidates_the_day_picks_among_those(self):
        two = [prob("a"), prob("b")]
        self.assertEqual([two[(DAY + timedelta(days=k)).toordinal() % 2]["id"] for k in range(4)], [self.choose(DAY + timedelta(days=k), two)["id"] for k in range(4)])

    def test_the_same_day_and_the_same_data_give_the_same_answer(self):
        self.assertEqual(self.choose(DAY), self.choose(DAY))

    def test_nothing_left_is_no_challenge(self):
        self.assertIsNone(self.choose(DAY, [prob("a")], {"a": SOLVED}))
        self.assertIsNone(self.choose(DAY, []))

    def test_the_reason_carries_codes_and_facts_and_up_to_three_missed_topics_the_most_missed_first(self):
        only = [prob("a", tags=["t1", "t2", "t3", "t4", "other"])]
        weak = [missed("t1", 1), missed("t2", 5), missed("t3", 3), missed("t4", 2), missed("elsewhere", 9)]
        got = self.choose(DAY, only, weak=weak)
        self.assertEqual({"id": "a", "reason": {"kind": "start_easy", "topics": ["t2", "t3", "t4"]}}, got)
        self.assertEqual([], self.choose(DAY, only)["reason"]["topics"])              # none missed: an empty list, never missing
        got = self.choose(DAY, [prob("s", module="sql-lab")], modules=[mod("sql-lab", 12.5, "SQL")])
        self.assertEqual({"id": "s", "reason": {"kind": "weak_module", "module": "sql-lab", "title": "SQL", "avg": 12.5, "topics": []}}, got)

    def test_a_problem_with_no_tags_or_odd_tags_is_safe(self):
        odd = [{"id": "a", "module": "coding", "difficulty": "easy"}, {"id": "b", "module": "coding", "difficulty": "easy", "tags": None}]
        self.assertIn(self.choose(DAY, odd, weak=[missed("x", 1)])["id"], ("a", "b"))


class TodayStateTest(unittest.TestCase):
    def attempt(self, pid, score, top=100):
        return {"problem_id": pid, "kind": "code", "attempted_at": "2026-12-07 09:00:00", "score": score, "max": top, "passed": 1, "total": 3}

    def test_pending_tried_and_solved(self):
        self.assertEqual("pending", daily.today_state("a", []))
        self.assertEqual("tried", daily.today_state("a", [self.attempt("a", 40)]))
        self.assertEqual("solved", daily.today_state("a", [self.attempt("a", 40), self.attempt("a", 100)]))
        self.assertEqual("solved", daily.today_state("a", [self.attempt("a", 100), self.attempt("a", 40)]))      # a later, worse attempt does not undo it

    def test_an_attempt_at_another_exercise_does_not_count(self):
        self.assertEqual("pending", daily.today_state("a", [self.attempt("b", 100)]))

    def test_a_score_out_of_zero_is_tried_never_solved(self):
        self.assertEqual("tried", daily.today_state("a", [self.attempt("a", 0, 0)]))


# ---------------------------------------------------------------- the use case
class FakeProblems:
    def __init__(self, items):
        self.items = items

    def list_summaries(self):
        return self.items


class FakeHistory:
    def __init__(self, runs=(), attempts=()):
        self._runs, self._attempts = list(runs), list(attempts)

    def runs(self, profile, with_details=True):
        return self._runs

    def attempts(self, profile):
        return self._attempts


class BrokenHistory:
    def runs(self, profile, with_details=True):
        raise OSError("the database is locked")

    attempts = runs


def at(day, hour="10:00:00"):
    return f"{day.isoformat()} {hour}"


def attempt(pid, when, score=100, top=100):
    return {"problem_id": pid, "kind": "code", "attempted_at": when, "score": score, "max": top, "passed": 1, "total": 3}


def finished(when, module="sql-lab", pct=0.0, tags=(), abandoned=0):
    return {"id": 1, "exam_id": "e1", "finished_at": when, "title": "T", "seniority": "sr", "language": "java", "version": 21, "overall_pct": pct,
            "total_minutes": 20, "used_minutes": 10, "abandoned": abandoned,
            "sections": [{"module": module, "title": "Module " + module, "pct": pct, "correct": 0, "total": 5, "used_min": 4, "allotted_min": 6}],
            "missed": [{"section": "S", "question": "q", "expected": "x", "explanation": "", "tags": list(tags)}]}


class DailyServiceTest(unittest.TestCase):
    PROBLEMS = [prob(f"c{i}", module="coding") for i in range(1, 4)] + [prob(f"s{i}", module="sql-lab") for i in range(1, 4)]

    def service(self, history, problems=None, day=DAY):
        return DailyService(FakeProblems(problems if problems is not None else self.PROBLEMS), history, PROFILE, clock=lambda: day)

    def test_the_answer_has_the_day_the_streak_and_the_challenge(self):
        out = self.service(FakeHistory()).today()
        self.assertEqual({"day", "streak", "active_today", "challenge"}, set(out))
        self.assertEqual("2026-12-07", out["day"])
        self.assertEqual((0, False), (out["streak"], out["active_today"]))
        self.assertEqual({"id", "reason", "today"}, set(out["challenge"]))
        self.assertEqual("start_easy", out["challenge"]["reason"]["kind"])
        self.assertEqual("pending", out["challenge"]["today"])

    def test_the_challenge_does_not_change_during_the_day_whatever_is_done_today(self):
        yesterday = at(DAY - timedelta(days=1))
        history = FakeHistory([finished(at(DAY - timedelta(days=1)), "sql-lab", 20.0)], [attempt("c1", yesterday, 40)])
        before = self.service(history).today()["challenge"]
        self.assertEqual("retake", before["reason"]["kind"])
        self.assertEqual("c1", before["id"])
        # today: solve the challenge, practise another exercise, finish a simulation in another module with nothing in common
        history._attempts += [attempt("c1", at(DAY, "09:00:00"), 100), attempt("s1", at(DAY, "09:30:00"), 100)]
        history._runs.append(finished(at(DAY, "11:00:00"), "coding", 5.0, ["joins"]))
        after = self.service(history).today()["challenge"]
        self.assertEqual({"id": "c1", "reason": before["reason"]}, {"id": after["id"], "reason": after["reason"]})
        self.assertEqual("solved", after["today"])                                    # only the state of today moves

    def test_what_was_solved_yesterday_is_not_offered_today_and_the_day_after_the_ranking_moves_on(self):
        history = FakeHistory(attempts=[attempt("c1", at(DAY - timedelta(days=1)), 100)])
        first = self.service(history).today()["challenge"]["id"]
        self.assertNotEqual("c1", first)
        later = [self.service(history, day=DAY + timedelta(days=k)).today()["challenge"]["id"] for k in range(5)]
        self.assertNotIn("c1", later)
        self.assertGreater(len(set(later)), 1)                                        # it moves from one day to the next

    def test_the_weak_module_and_the_missed_topics_come_from_the_simulations_before_today(self):
        problems = [prob("c1", module="coding"), prob("s1", module="sql-lab", tags=["joins"]), prob("s2", module="sql-lab")]
        history = FakeHistory([finished(at(DAY - timedelta(days=2)), "sql-lab", 10.0, ["joins"])])
        got = self.service(history, problems).today()["challenge"]
        self.assertEqual({"kind": "weak_module", "module": "sql-lab", "title": "Module sql-lab", "avg": 10.0}, {k: v for k, v in got["reason"].items() if k != "topics"})
        self.assertEqual("s1", self.service(history, [problems[1]]).today()["challenge"]["id"])
        # a simulation finished today does not count for today's choice
        only_today = FakeHistory([finished(at(DAY, "08:00:00"), "sql-lab", 10.0, ["joins"])])
        self.assertEqual("start_easy", self.service(only_today, problems).today()["challenge"]["reason"]["kind"])

    def test_a_simulation_finished_with_nothing_sent_is_not_a_weak_module(self):
        history = FakeHistory([finished(at(DAY - timedelta(days=2)), "sql-lab", 0.0, abandoned=1)])
        self.assertEqual("start_easy", self.service(history).today()["challenge"]["reason"]["kind"])

    def test_the_states_of_today_belong_to_the_challenge_itself(self):
        history = FakeHistory()
        pick = self.service(history).today()["challenge"]["id"]
        other = next(p["id"] for p in self.PROBLEMS if p["id"] != pick)
        history._attempts.append(attempt(other, at(DAY), 100))                         # practising something else is not doing the challenge
        self.assertEqual("pending", self.service(history).today()["challenge"]["today"])
        history._attempts.append(attempt(pick, at(DAY, "10:30:00"), 30))
        self.assertEqual("tried", self.service(history).today()["challenge"]["today"])
        history._attempts.append(attempt(pick, at(DAY, "10:45:00"), 100))
        self.assertEqual("solved", self.service(history).today()["challenge"]["today"])

    def test_the_streak_counts_back_from_today_or_yesterday_and_says_if_today_counts(self):
        two = FakeHistory(attempts=[attempt("c1", at(DAY - timedelta(days=2)), 10), attempt("c2", at(DAY - timedelta(days=1)), 10)])
        out = self.service(two).today()
        self.assertEqual((2, False), (out["streak"], out["active_today"]))             # yesterday counts: practise today to keep it
        two._attempts.append(attempt("c3", at(DAY), 10))
        out = self.service(two).today()
        self.assertEqual((3, True), (out["streak"], out["active_today"]))
        gap = FakeHistory(attempts=[attempt("c1", at(DAY - timedelta(days=3)), 10)])
        self.assertEqual((0, False), (self.service(gap).today()["streak"], self.service(gap).today()["active_today"]))

    def test_with_every_exercise_solved_there_is_no_challenge(self):
        history = FakeHistory(attempts=[attempt(p["id"], at(DAY - timedelta(days=1)), 100) for p in self.PROBLEMS])
        out = self.service(history).today()
        self.assertIsNone(out["challenge"])
        self.assertEqual(1, out["streak"])                                             # the streak is still told

    def test_an_unreadable_history_is_not_an_error(self):
        out = self.service(BrokenHistory()).today()
        self.assertEqual((0, False), (out["streak"], out["active_today"]))
        self.assertEqual("start_easy", out["challenge"]["reason"]["kind"])

    def test_without_a_history_port_there_is_still_a_challenge(self):
        out = self.service(None).today()
        self.assertEqual("start_easy", out["challenge"]["reason"]["kind"])

    def test_the_real_clock_is_the_default(self):
        out = DailyService(FakeProblems(self.PROBLEMS), FakeHistory(), PROFILE).today()
        self.assertEqual(date.today().isoformat(), out["day"])


# ---------------------------------------------------------------- the endpoint, over the exercises that ship
class DailyEndpointTest(unittest.TestCase):
    def setUp(self):
        self.srv = RunningServer()
        self.addCleanup(self.srv.close)
        self.c = self.srv.client
        self.repo = self.srv.handlers.history.history

    def exercises(self):
        return [p["id"] for p in self.c.get("/api/problems")[1]]

    def test_with_no_history_it_suggests_one_of_the_easiest_exercises_that_ship(self):
        status, body = self.c.get("/api/daily")
        self.assertEqual(200, status)
        self.assertEqual({"day", "streak", "active_today", "challenge"}, set(body))
        self.assertEqual(date.today().isoformat(), body["day"])
        self.assertEqual((0, False), (body["streak"], body["active_today"]))
        pick = body["challenge"]
        self.assertIn(pick["id"], self.exercises())
        self.assertEqual({"kind": "start_easy", "topics": []}, pick["reason"])
        self.assertEqual("pending", pick["today"])
        listed = {p["id"]: p for p in self.c.get("/api/problems")[1]}
        self.assertEqual("easy", listed[pick["id"]]["difficulty"])

    def test_an_exercise_attempted_and_not_solved_is_what_it_suggests_and_today_is_told(self):
        pid = self.exercises()[5]
        yesterday = (date.today() - timedelta(days=1)).isoformat()
        self.repo.record_attempt(PROFILE, {"problem_id": pid, "kind": "code", "attempted_at": f"{yesterday} 10:00:00", "score": 30, "max": 100, "passed": 1, "total": 3})
        body = self.c.get("/api/daily")[1]
        self.assertEqual({"id": pid, "today": "pending", "reason": {"kind": "retake", "topics": []}}, body["challenge"])
        self.assertEqual((1, False), (body["streak"], body["active_today"]))             # yesterday counts: practise today to keep it
        today = date.today().isoformat()
        self.repo.record_attempt(PROFILE, {"problem_id": pid, "kind": "code", "attempted_at": f"{today} 09:00:00", "score": 50, "max": 100, "passed": 2, "total": 3})
        body = self.c.get("/api/daily")[1]
        self.assertEqual(("tried", pid), (body["challenge"]["today"], body["challenge"]["id"]))
        self.assertEqual((2, True), (body["streak"], body["active_today"]))
        self.repo.record_attempt(PROFILE, {"problem_id": pid, "kind": "code", "attempted_at": f"{today} 09:30:00", "score": 100, "max": 100, "passed": 3, "total": 3})
        body = self.c.get("/api/daily")[1]
        self.assertEqual(("solved", pid), (body["challenge"]["today"], body["challenge"]["id"]))       # solving it did not make another one appear

    def test_a_weak_module_of_the_simulations_is_what_it_suggests(self):
        today = date.today()
        self.repo.record_run(PROFILE, {"exam_id": "e1", "finished_at": f"{(today - timedelta(days=3)).isoformat()} 10:00:00", "title": "T", "seniority": "sr",
                                       "language": "java", "version": 21, "overall_pct": 0.0, "total_minutes": 20, "used_minutes": 10,
                                       "sections": [{"module": "sql-lab", "title": "SQL practice", "pct": 0.0, "correct": 0, "total": 5, "used_min": 4, "allotted_min": 6}],
                                       "missed": []})
        pick = self.c.get("/api/daily")[1]["challenge"]
        listed = {p["id"]: p for p in self.c.get("/api/problems")[1]}
        self.assertEqual({"kind": "weak_module", "module": "sql-lab", "title": "SQL practice", "avg": 0.0, "topics": []}, pick["reason"])
        self.assertEqual("sql-lab", listed[pick["id"]]["module"])

    def test_the_endpoint_only_reads(self):
        for method in ("POST", "DELETE"):
            self.assertIn(self.c.call(method, "/api/daily", {} if method == "POST" else None)[0], (404, 405))

    def test_it_is_in_the_api_document(self):
        text = (Path(__file__).resolve().parent.parent / "docs" / "API.md").read_text(encoding="utf-8")
        self.assertTrue("| GET | `/api/daily` |" in text, "docs/API.md must list GET /api/daily")


if __name__ == "__main__":
    unittest.main()
