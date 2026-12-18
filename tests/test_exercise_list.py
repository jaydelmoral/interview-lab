"""Spec 0017, the server side: the platform label of an exercise (where the idea was seen), and the four exercises that came with it. What the lists draw is checked
in test_exercise_list_pages.py and, in a real browser, in tests/e2e/test_exercise_list.py."""
import importlib.util
import json
import re
import shutil
import tempfile
import unittest
from pathlib import Path

from interview_lab.domain import guide
from tests.helpers import ROOT, RunningServer

NEW = {  # id: (difficulty, minutes, tags the author listed)
    "025-validate-arithmetic-results": ("easy", 15, {"arrays", "simulation", "o(n)"}),
    "026-command-history-expansion": ("medium", 25, {"arrays", "strings", "memoization", "o(n)"}),
    "027-brightest-point-on-street": ("medium", 30, {"sweep-line", "sorting", "treemap", "o(n log n)"}),
    "028-diagonal-bounce-until-corner": ("hard", 35, {"matrix", "simulation", "cycle-detection"}),
}


class PlatformLabelTest(unittest.TestCase):
    def test_it_is_a_short_plain_text(self):
        self.assertEqual("CodeSignal", guide.platform_label("CodeSignal"))
        self.assertEqual("Code Signal", guide.platform_label("  Code \n  Signal  "))                 # spaces are tidied
        self.assertEqual("x" * guide.MAX_PLATFORM, guide.platform_label("x" * 500))                  # and it is cut
        self.assertEqual(40, guide.MAX_PLATFORM)

    def test_anything_that_is_not_a_text_is_no_label(self):
        for odd in (None, 5, 3.5, True, ["CodeSignal"], {"a": 1}, b"bytes"):
            self.assertEqual("", guide.platform_label(odd), odd)
        self.assertEqual("", guide.platform_label(""))
        self.assertEqual("", guide.platform_label("   "))


class PlatformInTheListTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.srv = RunningServer()
        cls.addClassCleanup(cls.srv.close)
        cls.c = cls.srv.client

    def listed(self):
        return {p["id"]: p for p in self.c.get("/api/problems")[1]}

    def test_every_exercise_carries_the_field_as_a_text(self):
        for pid, p in self.listed().items():
            self.assertIsInstance(p["platform"], str, pid)

    def test_the_exercises_met_on_a_platform_say_where_and_none_of_the_others_does(self):
        labelled = {**{pid: "CodeSignal" for pid in NEW}, "029-raffle-ticket-rules": "HackerRank",                # the four of spec 0017 and the one of spec 0021
                    "030-number-check-factories": "HackerRank", "031-operator-table-with-lambdas": "CodeSignal",           # four of the ten of spec 0022 (the others say nothing)
                    "032-top-customer-by-successful-spend": "CodeInterview", "033-customer-spend-ranking": "CodeInterview"}
        self.assertEqual(labelled, {pid: p["platform"] for pid, p in self.listed().items() if p["platform"]})

    def test_an_exercise_of_your_own_can_say_it_too_and_a_bad_value_is_ignored(self):
        folder = self.srv.home / "problems"
        for pid, value in (("zz-own-tidy", "  Some   Platform "), ("zz-own-number", 5)):
            d = folder / pid
            d.mkdir(parents=True, exist_ok=True)
            (d / "meta.json").write_text(json.dumps({"id": pid, "title": pid, "time_limit_min": 10, "tags": [], "module": "coding", "platform": value}), encoding="utf-8")
            self.addCleanup(lambda d=d: [f.unlink() for f in d.iterdir()] and d.rmdir())
        listed = self.listed()
        self.assertEqual("Some Platform", listed["zz-own-tidy"]["platform"])
        self.assertEqual("", listed["zz-own-number"]["platform"])


class NewExercisesTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.srv = RunningServer()
        cls.addClassCleanup(cls.srv.close)
        cls.listed = {p["id"]: p for p in cls.srv.client.get("/api/problems")[1]}

    def test_their_facts_are_the_ones_of_the_brief(self):
        for pid, (difficulty, minutes, tags) in NEW.items():
            p = self.listed[pid]
            self.assertEqual((difficulty, minutes, "coding", "java"), (p["difficulty"], p["time_limit_min"], p["module"], p["language"]), pid)
            self.assertTrue(tags <= set(p["tags"]), pid)
            self.assertTrue(p["has_es"], pid)                                                          # both languages

    def test_each_one_has_a_statement_in_both_languages_a_starter_and_a_guide(self):
        for pid in NEW:
            d = ROOT / "problems" / pid
            for name in ("problem.md", "problem.es.md", "starter.java", "Harness.java", "reference/Solution.java", "guide.json", "meta.json"):
                self.assertTrue((d / name).is_file(), f"{pid}/{name}")
            guide_json = json.loads((d / "guide.json").read_text(encoding="utf-8"))
            self.assertEqual(3, len(guide_json["hints"]), pid)                                          # three graded hints
            for hint in guide_json["hints"]:
                self.assertTrue(hint["es"] and hint["en"], pid)

    def test_the_hidden_tests_are_grouped_in_the_categories_of_the_other_exercises(self):
        for pid in NEW:
            meta = json.loads((ROOT / "problems" / pid / "meta.json").read_text(encoding="utf-8"))
            self.assertTrue({t["category"] for t in meta["tests"]} <= {"Problem solving", "Reliability", "Language knowledge"}, pid)
            self.assertTrue({"Problem solving", "Reliability"} <= {t["category"] for t in meta["tests"]}, pid)
            self.assertEqual(len(meta["tests"]), len({t["id"] for t in meta["tests"]}), pid)           # no id twice

    def test_the_name_of_the_platform_is_only_a_label_never_in_the_texts(self):
        for pid in NEW:
            for name in ("problem.md", "problem.es.md", "guide.json", "starter.java", "Harness.java"):
                self.assertNotRegex((ROOT / "problems" / pid / name).read_text(encoding="utf-8").lower(), r"codesignal|leetcode|hackerrank", f"{pid}/{name}")
            meta = json.loads((ROOT / "problems" / pid / "meta.json").read_text(encoding="utf-8"))
            texts = json.dumps({k: v for k, v in meta.items() if k != "platform"}, ensure_ascii=False).lower()
            self.assertNotRegex(texts, r"codesignal|leetcode|hackerrank", pid)

    def test_exercise_one_asks_for_values_that_really_overflow_an_int(self):
        meta = json.loads((ROOT / "problems" / "025-validate-arithmetic-results" / "meta.json").read_text(encoding="utf-8"))
        text = json.dumps(meta["constraints"], ensure_ascii=False)
        self.assertIn("2·10⁹", text)                                                                   # 2·10⁹ + 2·10⁹ does not fit in an int (the limit is 2³¹ − 1)
        self.assertGreater(2 * 2 * 10 ** 9, 2 ** 31 - 1)
        self.assertLess(2 * 10 ** 9, 2 ** 31 - 1)                                                      # while the operands themselves do fit
        harness = (ROOT / "problems" / "025-validate-arithmetic-results" / "Harness.java").read_text(encoding="utf-8")
        self.assertRegex(harness, r"4_000_000_000L")

    def test_the_four_are_on_one_path_from_easy_to_hard(self):
        path = json.loads((ROOT / "bank" / "paths" / "coding-assessment-warmup.json").read_text(encoding="utf-8"))
        self.assertEqual(list(NEW), path["exercises"])
        self.assertEqual(["easy", "medium", "medium", "hard"], [NEW[i][0] for i in path["exercises"]])
        status, body = self.srv.client.get("/api/paths")                                                # and the server serves it as it is on disk
        self.assertEqual(200, status)
        served = next(p for p in body["paths"] if p["id"] == "coding-assessment-warmup")
        self.assertEqual(list(NEW), served["exercises"])
        self.assertEqual({"es", "en"}, set(served["title"]))


class ValidatorAndPlatformTest(unittest.TestCase):
    """`tools/validate.py`, which the CI runs: the `platform` label is not a platform quoted in the content, and the content is still checked."""

    @classmethod
    def setUpClass(cls):
        spec = importlib.util.spec_from_file_location("ilab_validate_17", ROOT / "tools" / "validate.py")
        cls.validate = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls.validate)

    def issues(self, folder):
        return [(level, msg) for level, msg in self.validate.validate(folder, False)]

    def test_the_four_new_exercises_have_no_error_and_no_warning(self):
        for pid in NEW:
            self.assertEqual([], self.issues(ROOT / "problems" / pid), pid)

    def copy_of(self, pid, edit):
        folder = Path(tempfile.mkdtemp(prefix="ilab-val-")) / pid
        shutil.copytree(ROOT / "problems" / pid, folder)
        self.addCleanup(shutil.rmtree, folder.parent, True)
        edit(folder)
        return folder

    def test_a_platform_named_in_a_statement_is_still_flagged(self):
        pid = "026-command-history-expansion"
        folder = self.copy_of(pid, lambda f: (f / "problem.md").write_text((f / "problem.md").read_text(encoding="utf-8") + "\nThis is a task from CodeSignal.\n", encoding="utf-8"))
        warnings = [msg for level, msg in self.issues(folder) if level == "WARN"]
        self.assertTrue(any("codesignal" in m and "problem.md" in m for m in warnings), warnings)

    def test_a_platform_named_in_the_title_is_flagged_but_the_label_is_not(self):
        pid = "027-brightest-point-on-street"

        def edit(f):
            meta = json.loads((f / "meta.json").read_text(encoding="utf-8"))
            meta["title"] = "LeetCode style brightest point"
            (f / "meta.json").write_text(json.dumps(meta), encoding="utf-8")

        warnings = [msg for level, msg in self.issues(self.copy_of(pid, edit)) if level == "WARN"]
        self.assertTrue(any("leetcode" in m and "meta.json" in m for m in warnings), warnings)
        self.assertEqual(1, len([m for m in warnings if "platform" in m]), warnings)                      # one for the title; the label "CodeSignal" adds none

    def test_large_numbers_that_are_data_may_be_allowed_and_otherwise_they_are_flagged(self):
        pid = "025-validate-arithmetic-results"

        def strip(f):
            meta = json.loads((f / "meta.json").read_text(encoding="utf-8"))
            meta.pop("lint_allow")
            (f / "meta.json").write_text(json.dumps(meta), encoding="utf-8")

        warnings = [msg for level, msg in self.issues(self.copy_of(pid, strip)) if level == "WARN"]
        self.assertTrue(any("phone number" in m for m in warnings), warnings)                           # without the allowance, a ten-digit value looks like a phone
        self.assertEqual(["phone"], json.loads((ROOT / "problems" / pid / "meta.json").read_text(encoding="utf-8"))["lint_allow"])


if __name__ == "__main__":
    unittest.main()
