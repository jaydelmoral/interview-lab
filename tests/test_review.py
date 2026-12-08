"""Spec 0016: the questions missed in the simulations, gathered across all of them. The rules over plain data (domain), the use case with a history of its own
(service), and the endpoint over the real server. The page and the browser are checked in test_review_pages.py and tests/e2e/test_review.py."""
import unittest
from pathlib import Path

from interview_lab.application.review import ReviewService
from interview_lab.application.services import PROFILE
from interview_lab.domain import review
from tests.helpers import RunningServer


def q(section="SQL", question="What does this print?", expected="a", explanation="because", tags=()):
    return {"section": section, "question": question, "expected": expected, "explanation": explanation, "tags": list(tags)}


def run(rid, day, *missed, abandoned=0, clock="10:00:00"):
    return {"id": rid, "exam_id": f"e{rid}", "finished_at": f"{day} {clock}", "abandoned": abandoned, "missed": list(missed)}


class GatherTest(unittest.TestCase):
    def test_a_question_missed_once_is_one_entry_with_its_day(self):
        got, total = review.gather([run(1, "2026-11-10", q(tags=["x"]))])
        self.assertEqual(1, total)
        self.assertEqual([{"section": "SQL", "question": "What does this print?", "expected": "a", "explanation": "because", "tags": ["x"], "times": 1, "last_seen": "2026-11-10"}], got)

    def test_the_same_question_in_two_simulations_is_one_entry_that_counts_them_and_keeps_the_latest_day(self):
        for runs in ([run(1, "2026-11-10", q()), run(2, "2026-11-20", q())], [run(2, "2026-11-20", q()), run(1, "2026-11-10", q())]):        # either order
            got, total = review.gather(runs)
            self.assertEqual((1, 2, "2026-11-20"), (total, got[0]["times"], got[0]["last_seen"]))

    def test_the_same_question_twice_in_one_simulation_counts_once_for_it(self):
        got, _ = review.gather([run(1, "2026-11-10", q(), q())])
        self.assertEqual(1, got[0]["times"])

    def test_the_key_is_the_four_texts_together(self):
        base = q()
        runs = [run(1, "2026-11-10", base), run(2, "2026-11-11", q(expected="b")), run(3, "2026-11-12", q(explanation="another")), run(4, "2026-11-13", q(section="Unix")),
                run(5, "2026-11-14", q(question="Another question"))]
        got, total = review.gather(runs)
        self.assertEqual(5, total)                                                      # none of them is the same question as another
        self.assertEqual({1}, {e["times"] for e in got})

    def test_a_simulation_finished_with_nothing_sent_is_left_out(self):
        got, total = review.gather([run(1, "2026-11-10", q(), abandoned=1), run(2, "2026-11-11", q(question="Other"))])
        self.assertEqual((1, ["Other"]), (total, [e["question"] for e in got]))
        self.assertEqual(([], 0), review.gather([run(1, "2026-11-10", q(), abandoned=1)]))

    def test_the_tags_are_the_union_in_the_order_found_without_repeats_and_at_most_six(self):
        got, _ = review.gather([run(1, "2026-11-10", q(tags=["a", "b"])), run(2, "2026-11-11", q(tags=["b", "c", "d", "e", "f", "g", "h"]))])
        self.assertEqual(["a", "b", "c", "d", "e", "f"], got[0]["tags"])
        got, _ = review.gather([run(1, "2026-11-10", q(tags=["a", "", None, 5, "a", ["x"], "b"]))])
        self.assertEqual(["a", "b"], got[0]["tags"])                                    # only texts, none empty, none twice

    def test_the_order_is_most_missed_first_then_the_most_recent_then_section_and_text(self):
        runs = [run(1, "2026-11-01", q(question="twice"), q(question="old once"), q(question="old once Unix", section="Unix")),
                run(2, "2026-11-05", q(question="twice")),
                run(3, "2026-11-09", q(question="new once"), q(question="new once Unix", section="Unix"))]
        got, _ = review.gather(runs)
        self.assertEqual(["twice", "new once", "new once Unix", "old once", "old once Unix"], [e["question"] for e in got])         # 2 times first; then the day, newest first; then the section
        same_day, _ = review.gather([run(1, "2026-11-01", q(question="z"), q(question="a", section="Unix"), q(question="m"))])
        self.assertEqual(["m", "z", "a"], [e["question"] for e in same_day])                                              # the same times and day: the section, then the text

    def test_at_most_300_are_sent_and_the_total_counts_them_all(self):
        got, total = review.gather([run(1, "2026-11-10", *[q(question=f"question {i:04d}") for i in range(305)])])
        self.assertEqual((300, 305), (len(got), total))
        self.assertEqual(300, review.MAX_QUESTIONS)

    def test_odd_records_are_safe(self):
        runs = [{"id": 1, "finished_at": "2026-11-10 10:00:00", "missed": [None, "text", 5, {"question": "only a question"}, {}]},
                {"finished_at": None, "missed": None}, {"id": 3, "finished_at": "2026-11-11 10:00:00"}, {}]
        got, total = review.gather(runs)
        self.assertEqual((1, ["only a question"]), (total, [e["question"] for e in got]))                                 # an empty record is not a question: there is nothing to review
        self.assertEqual(([], 0), review.gather([]))

    def test_a_run_with_no_id_still_counts_as_one_simulation(self):
        got, _ = review.gather([{"finished_at": "2026-11-10 10:00:00", "missed": [q()]}, {"finished_at": "2026-11-11 10:00:00", "missed": [q()]}])
        self.assertEqual(2, got[0]["times"])                                              # two simulations without ids are still two


class FakeHistory:
    def __init__(self, runs=()):
        self._runs = list(runs)

    def runs(self, profile, with_details=True):
        return self._runs


class BrokenHistory:
    def runs(self, profile, with_details=True):
        raise OSError("the database is locked")


class ReviewServiceTest(unittest.TestCase):
    def test_the_answer_has_the_questions_and_the_total(self):
        out = ReviewService(FakeHistory([run(1, "2026-11-10", q()), run(2, "2026-11-11", q())]), PROFILE).questions()
        self.assertEqual({"questions", "total"}, set(out))
        self.assertEqual((1, 2), (out["total"], out["questions"][0]["times"]))

    def test_with_no_history_or_an_unreadable_one_the_answer_is_empty_not_an_error(self):
        empty = {"questions": [], "total": 0}
        self.assertEqual(empty, ReviewService(FakeHistory(), PROFILE).questions())
        self.assertEqual(empty, ReviewService(None, PROFILE).questions())
        self.assertEqual(empty, ReviewService(BrokenHistory(), PROFILE).questions())

    def test_it_asks_for_the_details_of_the_simulations(self):
        seen = []

        class Spy(FakeHistory):
            def runs(self, profile, with_details=True):
                seen.append((profile, with_details))
                return []

        ReviewService(Spy(), "someone").questions()
        self.assertEqual([("someone", True)], seen)                                       # the missed questions are the details


class ReviewEndpointTest(unittest.TestCase):
    def setUp(self):
        self.srv = RunningServer()
        self.addCleanup(self.srv.close)
        self.c = self.srv.client
        self.repo = self.srv.handlers.history.history

    def finish(self, n, day, *missed, abandoned=0):
        self.repo.record_run(PROFILE, {"exam_id": f"e{n}", "finished_at": f"{day} 10:00:00", "title": "T", "seniority": "sr", "language": "java", "version": 21,
                                       "overall_pct": 40.0, "total_minutes": 20, "used_minutes": 10, "abandoned": abandoned,
                                       "sections": [{"module": "sql", "title": "SQL", "pct": 40.0, "correct": 2, "total": 5, "used_min": 4, "allotted_min": 6}],
                                       "missed": list(missed)})

    def test_with_no_history_it_answers_an_empty_list(self):
        status, body = self.c.get("/api/review")
        self.assertEqual((200, {"questions": [], "total": 0}), (status, body))

    def test_the_questions_missed_in_several_simulations_are_gathered_most_missed_first(self):
        self.finish(1, "2026-11-10", q(question="kept missing", tags=["join"]), q(question="once"))
        self.finish(2, "2026-11-20", q(question="kept missing", tags=["join", "null"]))
        self.finish(3, "2026-11-25", q(question="never counted"), abandoned=1)
        status, body = self.c.get("/api/review")
        self.assertEqual(200, status)
        self.assertEqual(2, body["total"])
        first, second = body["questions"]
        self.assertEqual(("kept missing", 2, "2026-11-20", ["join", "null"]), (first["question"], first["times"], first["last_seen"], first["tags"]))
        self.assertEqual(("once", 1, "2026-11-10"), (second["question"], second["times"], second["last_seen"]))
        self.assertEqual({"section", "question", "expected", "explanation", "tags", "times", "last_seen"}, set(first))

    def test_the_endpoint_only_reads(self):
        for method in ("POST", "DELETE"):
            self.assertIn(self.c.call(method, "/api/review", {} if method == "POST" else None)[0], (404, 405))

    def test_it_is_in_the_api_document(self):
        text = (Path(__file__).resolve().parent.parent / "docs" / "API.md").read_text(encoding="utf-8")
        self.assertTrue("| GET | `/api/review` |" in text, "docs/API.md must list GET /api/review")


if __name__ == "__main__":
    unittest.main()
