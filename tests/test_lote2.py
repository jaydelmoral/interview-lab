"""Spec 0002: simulations avoid what the last ones already showed, and stop favouring only the exact-level items."""
import unittest

from interview_lab.domain import exam as ex
from tests.helpers import RunningServer


def cand(ref_id, module="sql", level="sr"):
    return {"ref": {"t": "mcq", "id": ref_id}, "module": module, "level": level, "min_java": 0, "language": "any", "tags": [], "minutes": 1.5}


def keys(e):
    return [ex.item_key(r) for s in e["sections"] for r in s["items"]]


class VarietyTest(unittest.TestCase):
    def test_consecutive_simulations_do_not_repeat_until_the_bank_is_used_up(self):
        pool = [cand(f"q{i}", level=("sr", "mid", "staff", "jr")[i % 4]) for i in range(40)]
        seen, shown = [], []
        for i in range(5):                                           # 5 simulations x 8 questions = the whole pool of 40
            e = ex.build({"modules": ["sql"], "seniority": "sr", "counts": {"sql": 8}}, pool, now=1_000_000 + i * 60, seen=seen)
            shown += keys(e)
            seen.insert(0, set(keys(e)))
        self.assertEqual(40, len(set(shown)), "every question appears exactly once before any is repeated")

    def test_when_fresh_items_run_out_the_least_recently_seen_complete_the_section(self):
        pool = [cand(c) for c in "abcdef"]
        seen = [{"mcq:a", "mcq:b", "mcq:c"}, {"mcq:d", "mcq:e"}]     # newest simulation first; f was never shown
        e = ex.build({"modules": ["sql"], "counts": {"sql": 4}}, pool, now=2_000_000, seen=seen)
        got = set(keys(e))
        self.assertEqual(4, len(got))
        self.assertTrue({"mcq:f", "mcq:d", "mcq:e"} <= got, got)     # the never-seen one, then the oldest exposures, before the latest ones

    def test_a_section_never_repeats_an_item_or_exceeds_the_pool(self):
        pool = [cand(c) for c in "abc"]
        e = ex.build({"modules": ["sql"], "counts": {"sql": 8}}, pool, now=3_000_000, seen=[{"mcq:a"}])
        self.assertEqual(3, len(keys(e)))
        self.assertEqual(3, len(set(keys(e))))

    def test_the_same_id_and_the_same_memory_give_the_same_simulation(self):
        pool = [cand(f"q{i}") for i in range(30)]
        seen = [{"mcq:q1", "mcq:q2"}]
        a = ex.build({"modules": ["sql"]}, pool, now=4_000_000, seen=seen)
        b = ex.build({"modules": ["sql"]}, pool, now=4_000_000, seen=seen)
        self.assertEqual(a["sections"], b["sections"])

    def test_levels_are_a_preference_not_a_wall(self):
        pool = [cand(f"x{i}", level="sr") for i in range(20)] + [cand(f"y{i}", level="mid") for i in range(20)]
        exact = other = 0
        for i in range(60):
            e = ex.build({"modules": ["sql"], "seniority": "sr", "counts": {"sql": 8}}, pool, now=5_000_000 + i * 7)
            ks = keys(e)
            exact += sum(k.startswith("mcq:x") for k in ks)
            other += sum(k.startswith("mcq:y") for k in ks)
        self.assertGreater(exact, other)                              # the requested level still wins on average
        self.assertGreater(other, 0)                                  # but the next level down does show up

    def test_turning_the_memory_off_restores_the_old_ranking(self):
        pool = [cand(f"x{i}", level="sr") for i in range(8)] + [cand(f"y{i}", level="mid") for i in range(8)]
        for i in range(10):
            e = ex.build({"modules": ["sql"], "seniority": "sr", "counts": {"sql": 8}, "avoid_recent": False}, pool, now=6_000_000 + i * 11,
                         seen=[{"mcq:x0"}])
            self.assertTrue(all(k.startswith("mcq:x") for k in keys(e)))   # exact level first, only ties shuffled, memory ignored
            self.assertFalse(e["config"]["avoid_recent"])


class VarietyThroughTheApiTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.srv = RunningServer()
        cls.c = cls.srv.client

    @classmethod
    def tearDownClass(cls):
        cls.srv.close()

    def _make(self, **extra):
        st, e = self.c.post("/api/exams", {"seniority": "sr", "language": "java", "version": 21, "modules": ["unix"], "counts": {"unix": 3}, "banks": [], "lang": "es", **extra})
        self.assertEqual(200, st)
        return {i["key"] for s in e["sections"] for i in s["items"]}

    def test_the_second_simulation_takes_what_the_first_left_out(self):
        first = self._make()
        _, mods = self.c.get("/api/modules")
        total = next(m["count"] for m in mods["modules"] if m["id"] == "unix")
        second = self._make()
        left_out = total - len(first)
        self.assertGreaterEqual(left_out, 1)
        self.assertEqual(3, len(second))
        self.assertGreaterEqual(len(second - first), min(left_out, 3))   # every question the first one skipped is in the second one

    def test_the_switch_is_stored_and_a_bad_value_means_the_default(self):
        st, e = self.c.post("/api/exams", {"seniority": "sr", "modules": ["unix"], "avoid_recent": False, "lang": "es"})
        self.assertEqual((200, False), (st, e["config"]["avoid_recent"]))
        st, e = self.c.post("/api/exams", {"seniority": "sr", "modules": ["unix"], "avoid_recent": "no", "lang": "es"})
        self.assertEqual((200, True), (st, e["config"]["avoid_recent"]))


if __name__ == "__main__":
    unittest.main()
