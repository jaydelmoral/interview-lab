"""Spec 0006: the rules of the general coding assessment (pure: tiers, the clock, picking tasks, the score, integrity counters)."""
import random
import unittest

from interview_lab.domain import assessment as a


def task(tier, earned, available=100, submitted=True):
    return {"tier": tier, "earned": earned, "available": available, "submitted": submitted}


def cand(pid, level, minutes=20, module="coding", min_java=8):
    return {"ref": {"t": "code", "id": pid}, "module": module, "level": level, "min_java": min_java, "language": "java", "tags": [], "minutes": minutes}


class TiersAndClockTest(unittest.TestCase):
    def test_the_rising_profile_grows_from_easy_to_hard(self):
        self.assertEqual([1, 2, 3, 4], a.tiers_for("rising", 4))
        self.assertEqual([3], a.tiers_for("rising", 1))                       # one task is a medium one
        self.assertEqual([1, 3], a.tiers_for("rising", 2))
        self.assertEqual([1, 2, 3], a.tiers_for("rising", 3))
        self.assertEqual([1, 1, 2, 3, 4], a.tiers_for("rising", 5))
        self.assertEqual([1, 1, 2, 3, 3, 4], a.tiers_for("rising", 6))
        for n in range(1, 7):
            t = a.tiers_for("rising", n)
            self.assertEqual(sorted(t), t, n)                                  # never goes down
        self.assertEqual([1, 1, 1], a.tiers_for("easy", 3))
        self.assertEqual([3, 3], a.tiers_for("medium", 2))
        self.assertEqual([4, 4, 4], a.tiers_for("hard", 3))

    def test_the_default_clock_adjusts_to_the_tasks(self):
        self.assertEqual(70, a.plan("rising", 4)["minutes"])                   # the standard assessment
        self.assertEqual(40, a.plan("medium", 2)["minutes"])
        self.assertEqual(75, a.plan("hard", 3)["minutes"])
        self.assertEqual(20, a.plan("rising", 1)["minutes"])
        self.assertEqual(100, a.plan("rising", 6)["minutes"])
        self.assertEqual(55, a.plan("rising", 4, 55)["minutes"])               # the person may edit it...
        self.assertEqual(70, a.plan("rising", 4, 55)["default_minutes"])       # ...and the default stays visible
        self.assertEqual([1, 2, 3, 4], a.plan("rising", 4)["tiers"])

    def test_the_default_clock_is_never_shorter_than_the_shortest_a_person_may_choose(self):
        self.assertEqual(15, a.plan("easy", 1)["minutes"])                     # one easy task adds up to 10 minutes: raised to the minimum
        for profile in a.PROFILES:
            for n in range(1, a.MAX_TASKS + 1):
                with self.subTest((profile, n)):
                    default = a.plan(profile, n)["default_minutes"]
                    self.assertEqual(default, a.plan(profile, n, default)["minutes"])      # what the builder shows is always accepted

    def test_what_the_builder_sends_is_checked(self):
        for bad in (("nope", 4, None), ("rising", 0, None), ("rising", 7, None), ("rising", "4", None), ("rising", True, None), ("rising", 4, 14), ("rising", 4, 181), ("rising", 4, "70"),
                    ("rising", 4, True), ("rising", 4, 70.5)):
            with self.subTest(bad):
                with self.assertRaises(ValueError):
                    a.plan(*bad)
        self.assertEqual(15, a.plan("easy", 1, 15)["minutes"])
        self.assertEqual(180, a.plan("hard", 6, 180)["minutes"])


class ScoreTest(unittest.TestCase):
    """The formula, case by case. Tiers 1-2-3-4 weigh 1-2-3-4 (sum 10); base = 570 x weighted fraction; bonus <= 30; at most 600."""
    FOUR = (1, 2, 3, 4)

    def run_case(self, fractions, left=0.0, total=70.0, early=False, submitted=True, tiers=FOUR):
        tasks = [task(t, round(f * 100), 100, submitted) for t, f in zip(tiers, fractions)]
        return a.score(tasks, total, left, early)

    def test_nothing_solved(self):
        r = self.run_case([0, 0, 0, 0])
        self.assertEqual((0, 0.0, 0.0), (r["score"], r["base"], r["bonus"]))

    def test_everything_solved_with_no_time_left(self):
        r = self.run_case([1, 1, 1, 1])
        self.assertEqual((570, 570.0, 0.0), (r["score"], r["base"], r["bonus"]))

    def test_partial_credit_counts_by_weight(self):
        r = self.run_case([1, 1, 0.5, 0])                                       # 1 + 2 + 1.5 + 0 = 4.5 of 10
        self.assertEqual((257, 256.5, 0.0), (r["score"], r["base"], r["bonus"]))
        self.assertEqual(228, self.run_case([0, 0, 0, 1])["score"])            # the hardest task alone is worth 4/10 of 570
        self.assertEqual(57, self.run_case([1, 0, 0, 0])["score"])             # and the easiest 1/10 = 57

    def test_finishing_early_adds_a_bonus_in_proportion_to_the_time_left_and_to_the_result(self):
        r = self.run_case([1, 1, 1, 1], left=20, early=True)                    # 30 x (20/70) = 8.57
        self.assertEqual((579, 570.0, 8.6), (r["score"], r["base"], r["bonus"]))
        r = self.run_case([1, 1, 1, 1], left=70, early=True)                    # everything at once: the whole bonus
        self.assertEqual((600, 30.0), (r["score"], r["bonus"]))
        r = self.run_case([1, 1, 0.5, 0], left=35, early=True)                  # a worse result earns a smaller bonus: 30 x 0.5 x 0.45
        self.assertEqual((263, 6.8), (r["score"], r["bonus"]))                 # 256.5 + 6.75

    def test_the_bonus_has_conditions(self):
        self.assertEqual(0.0, self.run_case([1, 1, 1, 1], left=20, early=False)["bonus"])                  # time ran out or the person did not press Finish
        self.assertEqual(0.0, self.run_case([1, 1, 1, 0], left=20, early=True, submitted=False)["bonus"])  # a task was never submitted
        self.assertEqual(0.0, self.run_case([0, 0, 0, 0], left=60, early=True)["bonus"])                   # an empty early finish earns nothing
        self.assertEqual(0.0, self.run_case([1, 1, 1, 1], left=0, early=True)["bonus"])                    # no time left
        self.assertEqual(0.0, a.score([], 70, 20, True)["bonus"])                                           # no tasks

    def test_an_easy_profile_reaches_the_same_ceiling(self):
        r = a.score([task(1, 100), task(1, 100), task(1, 100)], 30, 30, True)
        self.assertEqual(600, r["score"])                                       # the scale is relative to the profile chosen

    def test_a_long_clock_scales_the_bonus_by_time_left_over_total(self):
        r = a.score([task(t, 100) for t in self.FOUR], 120, 60, True)           # half the time left: 15
        self.assertEqual((585, 15.0), (r["score"], r["bonus"]))

    def test_it_never_goes_above_600_or_below_0_and_bad_numbers_are_contained(self):
        r = a.score([task(1, 500, 100), task(2, -5, 100), task(3, 10, 0)], 30, 999, True)
        self.assertLessEqual(r["score"], 600)
        self.assertGreaterEqual(r["score"], 0)
        self.assertEqual([1.0, 0.0, 0.0], [t["fraction"] for t in r["tasks"]])  # earned more than available counts as all; nothing available counts as none

    def test_it_rounds_half_up(self):
        self.assertEqual(257, self.run_case([1, 1, 0.5, 0])["score"])           # 256.5 -> 257, not 256 (banker's rounding)

    def test_the_breakdown_adds_up_to_the_base(self):
        r = self.run_case([1, 0.5, 0.25, 0.8])
        self.assertAlmostEqual(r["base"], sum(t["weighted"] for t in r["tasks"]), delta=0.2)


class BuildTest(unittest.TestCase):
    POOL = [cand(f"jr-{i}", "jr", 10 + 3 * i) for i in range(5)] + [cand(f"mid-{i}", "mid", 20 + i) for i in range(4)] + [cand(f"sr-{i}", "sr", 30 + i) for i in range(2)] + [cand("sql-1", "jr", module="sql-lab")]

    def build(self, profile="rising", n=4, minutes=None, config=None, **kw):
        return a.build_exam(a.plan(profile, n, minutes), config or {"language": "java"}, self.POOL, now=1_700_000_000, **kw)

    def test_the_default_assessment_is_one_section_of_four_tasks_of_rising_difficulty_on_one_clock(self):
        e = self.build()
        self.assertEqual(1, len(e["sections"]))
        s = e["sections"][0]
        self.assertEqual(("coding", 70, 70), (s["module"], s["minutes"], e["total_minutes"]))
        self.assertEqual([1, 2, 3, 4], [r["tier"] for r in s["items"]])
        levels = [r["id"].split("-")[0] for r in s["items"]]
        self.assertEqual(["jr", "jr", "mid", "sr"], levels)                      # tiers 1 and 2 are junior problems, 3 mid, 4 senior
        self.assertEqual(len({r["id"] for r in s["items"]}), 4)                  # no repeats
        c = e["config"]
        self.assertEqual(("assessment", "rising", 4, [1, 2, 3, 4], 70), (c["template"], c["profile"], c["tasks"], c["tiers"], c["minutes"]))
        self.assertTrue(a.is_assessment(e))
        self.assertTrue(all(r["t"] == "code" for r in s["items"]))

    def test_inside_a_level_the_shorter_problem_is_the_easier_tier(self):
        for i in range(5):
            e = a.build_exam(a.plan("rising", 4), {"language": "java"}, self.POOL, now=1_700_000_000 + i)
            jr = [r["id"] for r in e["sections"][0]["items"][:2]]
            mins = {c["ref"]["id"]: c["minutes"] for c in self.POOL}
            self.assertLess(mins[jr[0]], mins[jr[1]])

    def test_a_uniform_profile_draws_every_task_from_its_level(self):
        self.assertEqual({"mid"}, {r["id"].split("-")[0] for r in self.build("medium", 3)["sections"][0]["items"]})
        self.assertEqual({"sr"}, {r["id"].split("-")[0] for r in self.build("hard", 2)["sections"][0]["items"]})

    def test_it_says_when_a_pool_is_too_small_instead_of_repeating_a_problem(self):
        with self.assertRaises(a.PoolTooSmall) as cm:
            self.build("hard", 3)                                               # only 2 senior problems here
        self.assertEqual(("sr", 3, 2), (cm.exception.level, cm.exception.need, cm.exception.have))

    def test_the_problems_seen_recently_come_last(self):
        seen = [{"code:jr-0", "code:jr-1", "code:jr-2", "code:mid-0", "code:mid-1", "code:mid-2", "code:sr-0"}]
        ids = {r["id"] for r in self.build(seen=seen)["sections"][0]["items"]}
        self.assertEqual({"jr-3", "jr-4", "mid-3", "sr-1"}, ids)               # exactly the ones that were not seen

    def test_the_same_inputs_give_the_same_assessment_and_the_java_version_filters(self):
        self.assertEqual(self.build()["sections"], self.build()["sections"])
        old = [cand("jr-a", "jr", min_java=21), cand("jr-b", "jr"), cand("jr-c", "jr"), cand("mid-a", "mid"), cand("sr-a", "sr")]
        e = a.build_exam(a.plan("rising", 4), {"language": "java", "version": 17}, old, now=1)
        self.assertEqual({"jr-b", "jr-c", "mid-a", "sr-a"}, {r["id"] for r in e["sections"][0]["items"]})

    def test_the_title_is_given_or_defaulted_in_the_language(self):
        self.assertTrue(self.build(config={"language": "java", "title": " My test "})["title"].startswith("My test"))
        self.assertEqual("General coding assessment · 4 tasks", a.build_exam(a.plan("rising", 4), {"language": "java"}, self.POOL, now=1, lang="en")["title"])
        self.assertEqual("Evaluación general de código · 4 tareas", a.build_exam(a.plan("rising", 4), {"language": "java"}, self.POOL, now=1, lang="es")["title"])
        self.assertEqual("General coding assessment · 1 task", a.build_exam(a.plan("easy", 1), {"language": "java"}, self.POOL, now=1, lang="en")["title"])

    def test_only_java_has_assessments_for_now(self):
        with self.assertRaises(a.PoolTooSmall):
            a.build_exam(a.plan("rising", 4), {"language": "python"}, self.POOL, now=1)


class SameCodeTest(unittest.TestCase):
    def test_line_endings_and_trailing_blanks_do_not_make_code_different(self):
        self.assertTrue(a.same_code("class A {\r\n  int x;  \r\n}\r\n", "class A {\n  int x;\n}"))
        self.assertTrue(a.same_code("", "  \n \n"))                      # a blank editor is the same as no code
        self.assertFalse(a.same_code("class A {}", "class B {}"))
        self.assertFalse(a.same_code("a b", "a  b"))                      # inside a line, spaces count


class IntegrityTest(unittest.TestCase):
    def test_counters_are_whole_numbers_clamped_and_nothing_else_gets_through(self):
        out = a.clean_integrity({"switches": 3, "away_ms": 9_999_999_999, "pastes": -4, "paste_chars": "x", "paste_max": 120, "text": "secret code", "extra": 1})
        self.assertEqual({"switches": 3, "away_ms": 86_400_000, "pastes": 0, "paste_chars": 0, "paste_max": 120}, out)
        self.assertEqual({"switches": 0, "away_ms": 0, "pastes": 0, "paste_chars": 0, "paste_max": 0}, a.clean_integrity("no"))
        self.assertEqual(0, a.clean_integrity({"switches": True})["switches"])

    def test_counters_only_grow(self):
        first = a.merge_integrity(None, {"switches": 2, "away_ms": 5000, "pastes": 1, "paste_chars": 300, "paste_max": 300})
        again = a.merge_integrity(first, {"switches": 1, "away_ms": 100, "pastes": 3, "paste_chars": 200, "paste_max": 250})
        self.assertEqual({"switches": 2, "away_ms": 5000, "pastes": 3, "paste_chars": 300, "paste_max": 300}, again)


if __name__ == "__main__":
    unittest.main()
