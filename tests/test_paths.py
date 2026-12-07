"""Spec 0014: the preparation paths. The rules as tables (domain), the files (adapter), the endpoint, and the paths that ship, checked against the exercises that
ship: every id exists, none twice, the difficulty never goes down, both languages, and no built-in exercise is left out of every path."""
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from interview_lab.adapters.fs_paths import MAX_BYTES, FsPaths
from interview_lab.adapters.fs_problems import FsProblems
from interview_lab.application.paths import PathService
from interview_lab.domain import paths
from tests.helpers import ROOT, RunningServer


def known():
    """The summaries of the exercises that ship, as the server lists them."""
    home = Path(tempfile.mkdtemp(prefix="ilab-paths-"))
    return {p["id"]: p for p in FsProblems(ROOT, home).list_summaries()}


def good(**over):
    base = {"id": "my-path", "order": 10, "title": {"es": "Mi ruta", "en": "My path"}, "summary": {"es": "Resumen", "en": "Summary"},
            "exercises": ["aaa-1", "bbb-2", "ccc-3"]}
    return {**base, **over}


PROBLEMS = {"aaa-1": {"difficulty": "easy"}, "bbb-2": {"difficulty": "medium"}, "ccc-3": {"difficulty": "hard"}, "quiz-1": {"difficulty": None}}


class CleanPathTest(unittest.TestCase):
    def test_a_good_file_is_kept_as_it_is(self):
        c = paths.clean_path(good(), "my-path")
        self.assertEqual({"id": "my-path", "order": 10, "title": {"es": "Mi ruta", "en": "My path"}, "summary": {"es": "Resumen", "en": "Summary"},
                          "exercises": ["aaa-1", "bbb-2", "ccc-3"]}, c)

    def test_what_is_not_an_object_or_has_no_title_is_nothing(self):
        for raw in (None, [], "x", 3, good(title=None), good(title={}), good(title={"es": "  ", "en": ""}), good(title="Mi ruta")):
            self.assertIsNone(paths.clean_path(raw, "my-path"), repr(raw))

    def test_one_language_is_enough_to_be_shown(self):
        c = paths.clean_path(good(title={"es": "Solo español"}, summary={}), "my-path")
        self.assertEqual({"es": "Solo español"}, c["title"])
        self.assertEqual({}, c["summary"])

    def test_texts_are_trimmed_and_cut(self):
        c = paths.clean_path(good(title={"es": "  " + "t" * 200 + "  ", "en": "x"}, summary={"es": "s" * 999, "en": 5}), "my-path")
        self.assertEqual("t" * paths.MAX_TITLE, c["title"]["es"])
        self.assertEqual("s" * paths.MAX_SUMMARY, c["summary"]["es"])
        self.assertNotIn("en", c["summary"])

    def test_exercise_ids_must_look_like_ids_and_appear_once(self):
        c = paths.clean_path(good(exercises=["aaa-1", "aaa-1", "../etc", 5, None, "UPPER", "bbb-2", "x", "ccc-3", ["aaa-1"], {"a": 1}]), "my-path")
        self.assertEqual(["aaa-1", "bbb-2", "ccc-3"], c["exercises"])

    def test_exercises_that_are_not_a_list_are_an_empty_list(self):
        for value in (None, "aaa-1", {"a": 1}, 3):
            self.assertEqual([], paths.clean_path(good(exercises=value), "my-path")["exercises"])

    def test_there_are_at_most_thirty(self):
        ids = [f"exercise-{n:03d}" for n in range(60)]
        self.assertEqual(ids[:paths.MAX_EXERCISES], paths.clean_path(good(exercises=ids), "my-path")["exercises"])

    def test_the_order_is_an_integer_in_range_or_it_goes_last(self):
        for value in (0, 7, paths.MAX_ORDER):
            self.assertEqual(value, paths.clean_path(good(order=value), "p-1")["order"])
        for value in (-1, paths.MAX_ORDER + 1, 1.5, "3", None, True, [1]):
            self.assertEqual(paths.IDLE_ORDER, paths.clean_path(good(order=value), "p-1")["order"], repr(value))


class PathErrorsTest(unittest.TestCase):
    def errors(self, **over):
        return paths.path_errors(good(**over), "my-path", PROBLEMS)

    def test_a_good_path_has_no_error_with_or_without_the_exercises_to_look_at(self):
        self.assertEqual([], self.errors())
        self.assertEqual([], paths.path_errors(good(), "my-path"))

    def test_the_file_must_be_an_object(self):
        for raw in (None, [], "x", 3):
            self.assertEqual(["the path must be an object"], paths.path_errors(raw, "my-path", PROBLEMS))

    def test_the_id_is_the_file_name(self):
        self.assertTrue(any("id must be 'my-path'" in e for e in self.errors(id="other")))
        self.assertTrue(any("id must be" in e for e in paths.path_errors(good(id="Bad Id"), "Bad Id", PROBLEMS)))

    def test_a_field_nobody_reads_is_a_typo(self):
        self.assertEqual(["unknown field 'summery' (a typo?)"], self.errors(summery={"es": "x", "en": "y"}))

    def test_the_order_must_be_an_integer_in_range(self):
        for value in (None, -1, paths.MAX_ORDER + 1, 1.5, "3", True):
            self.assertTrue(any(e.startswith("order:") for e in self.errors(order=value)), repr(value))

    def test_both_languages_of_the_title_and_the_summary_are_needed_and_cut_by_a_limit(self):
        self.assertEqual(["title.en: missing"], self.errors(title={"es": "Mi ruta"}))
        self.assertEqual(["summary.es: missing"], self.errors(summary={"es": " ", "en": "Summary"}))
        self.assertEqual(["title: needs es and en"], self.errors(title="Mi ruta"))
        self.assertEqual([f"summary.en: longer than {paths.MAX_SUMMARY} characters"], self.errors(summary={"es": "x", "en": "y" * (paths.MAX_SUMMARY + 1)}))

    def test_the_exercises_are_a_list_of_ids(self):
        for value in (None, "aaa-1", ["aaa-1", 3, "bbb-2"], ["../x", "bbb-2", "ccc-3"]):
            self.assertEqual(["exercises: a list of exercise ids"], [e for e in self.errors(exercises=value) if e.startswith("exercises")], repr(value))

    def test_from_three_to_thirty_exercises(self):
        self.assertTrue(any("from 3 to 30, not 2" in e for e in self.errors(exercises=["aaa-1", "bbb-2"])))
        many = [f"exercise-{n:03d}" for n in range(31)]
        self.assertTrue(any("from 3 to 30, not 31" in e for e in paths.path_errors(good(exercises=many), "my-path")))

    def test_an_exercise_twice_is_named(self):
        self.assertEqual(["exercises: 'aaa-1' is listed more than once"], self.errors(exercises=["aaa-1", "aaa-1", "bbb-2", "ccc-3"]))

    def test_an_exercise_that_does_not_exist_is_named_when_there_are_exercises_to_look_at(self):
        self.assertEqual(["exercises: 'nope-9' does not exist"], self.errors(exercises=["aaa-1", "nope-9", "bbb-2", "ccc-3"]))
        self.assertEqual([], paths.path_errors(good(exercises=["aaa-1", "nope-9", "bbb-2"]), "my-path"))

    def test_the_difficulty_never_goes_down(self):
        errs = self.errors(exercises=["aaa-1", "ccc-3", "bbb-2"])
        self.assertEqual(1, len(errs))
        self.assertIn("'bbb-2' (medium) comes after 'ccc-3', which is harder", errs[0])
        self.assertEqual([], self.errors(exercises=["aaa-1", "bbb-2", "ccc-3"]))                      # going up is what a path is

    def test_equal_difficulties_are_fine_and_an_exercise_with_none_is_not_compared(self):
        problems = {**PROBLEMS, "aaa-2": {"difficulty": "easy"}, "ccc-4": {"difficulty": "hard"}}
        self.assertEqual([], paths.path_errors(good(exercises=["aaa-1", "aaa-2", "quiz-1", "bbb-2", "ccc-3"]), "my-path", problems))
        self.assertEqual([], paths.path_errors(good(exercises=["quiz-1", "aaa-1", "bbb-2", "ccc-3", "ccc-4"]), "my-path", problems))
        self.assertEqual([], paths.path_errors(good(exercises=["ccc-3", "ccc-4", "quiz-1"]), "my-path", problems))

    def test_every_fault_is_reported_not_only_the_first(self):
        errs = paths.path_errors({"id": "x", "order": "a", "title": {}, "summary": 3, "exercises": ["aaa-1", "aaa-1"], "extra": 1}, "my-path", PROBLEMS)
        self.assertGreaterEqual(len(errs), 7)


class PublicPathTest(unittest.TestCase):
    def test_only_the_exercises_that_exist_stay_in_order(self):
        p = paths.clean_path(good(exercises=["ccc-3", "nope-9", "aaa-1"]), "my-path")
        self.assertEqual(["ccc-3", "aaa-1"], paths.public_path(p, PROBLEMS)["exercises"])

    def test_a_path_with_none_is_not_shown(self):
        self.assertIsNone(paths.public_path(paths.clean_path(good(exercises=["nope-1", "nope-2"]), "my-path"), PROBLEMS))
        self.assertIsNone(paths.public_path(paths.clean_path(good(exercises=[]), "my-path"), PROBLEMS))

    def test_the_shape_is_the_one_the_page_reads(self):
        shown = paths.public_path(paths.clean_path(good(), "my-path"), PROBLEMS)
        self.assertEqual({"id", "order", "title", "summary", "exercises"}, set(shown))


class FsPathsTest(unittest.TestCase):
    def setUp(self):
        self.root, self.home = (Path(tempfile.mkdtemp(prefix="ilab-fsp-")) for _ in range(2))
        (self.root / "bank" / "paths").mkdir(parents=True)
        (self.home / "paths").mkdir()
        self.repo = FsPaths(self.root, self.home)

    def put(self, where, name, doc, raw=None):
        folder = (self.root / "bank" / "paths") if where == "builtin" else (self.home / "paths")
        (folder / name).write_text(raw if raw is not None else json.dumps(doc), encoding="utf-8")

    def ids(self):
        return [p["id"] for p in self.repo.all()]

    def test_nothing_anywhere_is_an_empty_list_even_without_the_folders(self):
        self.assertEqual([], self.ids())
        self.assertEqual([], FsPaths(Path(tempfile.mkdtemp()), Path(tempfile.mkdtemp())).all())

    def test_the_paths_of_both_folders_are_listed(self):
        self.put("builtin", "aaa-path.json", good(id="aaa-path"))
        self.put("own", "zzz-path.json", good(id="zzz-path", title={"es": "Mía", "en": "Mine"}))
        self.assertEqual(["aaa-path", "zzz-path"], self.ids())

    def test_a_built_in_path_wins_over_one_of_your_own_with_the_same_id(self):
        self.put("builtin", "same-id.json", good(id="same-id", title={"es": "De fábrica", "en": "Built in"}))
        self.put("own", "same-id.json", good(id="same-id", title={"es": "Mía", "en": "Mine"}))
        found = self.repo.all()
        self.assertEqual(1, len(found))
        self.assertEqual("De fábrica", found[0]["title"]["es"])

    def test_the_order_decides_and_the_id_breaks_ties(self):
        self.put("builtin", "bbb-late.json", good(id="bbb-late", order=50))
        self.put("builtin", "ccc-tie-b.json", good(id="ccc-tie-b", order=10))
        self.put("builtin", "ccc-tie-a.json", good(id="ccc-tie-a", order=10))
        self.put("builtin", "ddd-first.json", good(id="ddd-first", order=1))
        self.put("builtin", "eee-none.json", good(id="eee-none", order="soon"))
        self.assertEqual(["ddd-first", "ccc-tie-a", "ccc-tie-b", "bbb-late", "eee-none"], self.ids())

    def test_a_bad_file_never_breaks_the_others(self):
        self.put("builtin", "good-one.json", good(id="good-one"))
        self.put("builtin", "not-json.json", None, raw="{this is not json")
        self.put("builtin", "a-list.json", None, raw="[1, 2, 3]")
        self.put("builtin", "no-title.json", good(id="no-title", title={}))
        self.put("builtin", "binary.json", None, raw="\x00\x01\x02")
        (self.root / "bank" / "paths" / "folder.json").mkdir()                    # a folder with a name like a file
        (self.root / "bank" / "paths" / "notes.txt").write_text("not a path")      # not a json
        self.put("builtin", "Bad Name.json", good(id="Bad Name"))                  # a name that is not an id
        self.put("builtin", ".hidden.json", good(id=".hidden"))
        self.assertEqual(["good-one"], self.ids())

    def test_a_file_larger_than_a_path_can_be_is_skipped(self):
        self.put("builtin", "huge.json", None, raw=json.dumps(good(id="huge", summary={"es": "x", "en": "y" * (MAX_BYTES + 10)})))
        self.put("builtin", "small.json", good(id="small"))
        self.assertEqual(["small"], self.ids())

    def test_the_file_name_is_the_id_whatever_the_file_says(self):
        self.put("builtin", "real-name.json", good(id="what-it-says"))
        self.assertEqual(["real-name"], self.ids())

    def test_the_files_are_read_again_every_time(self):
        self.assertEqual([], self.ids())
        self.put("own", "new-one.json", good(id="new-one"))
        self.assertEqual(["new-one"], self.ids())


class PathServiceTest(unittest.TestCase):
    def test_a_path_shows_only_exercises_that_exist_and_one_with_none_is_left_out(self):
        class Repo:
            def all(self):
                return [paths.clean_path(good(id="has-some", exercises=["aaa-1", "gone-1", "bbb-2"]), "has-some"),
                        paths.clean_path(good(id="has-none", exercises=["gone-1", "gone-2", "gone-3"]), "has-none")]

        class Problems:
            def list_summaries(self):
                return [{"id": "aaa-1"}, {"id": "bbb-2"}]
        out = PathService(Repo(), Problems()).list()
        self.assertEqual(["has-some"], [p["id"] for p in out["paths"]])
        self.assertEqual(["aaa-1", "bbb-2"], out["paths"][0]["exercises"])


class PathsEndpointTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.srv = RunningServer()
        cls.addClassCleanup(cls.srv.close)
        cls.c = cls.srv.client

    def test_the_paths_that_ship_are_served_in_order_with_both_languages(self):
        status, body = self.c.get("/api/paths")
        self.assertEqual(200, status)
        listed = body["paths"]
        self.assertGreaterEqual(len(listed), 10)
        self.assertEqual([p["order"] for p in listed], sorted(p["order"] for p in listed))
        existing = {p["id"] for p in self.c.get("/api/problems")[1]}
        for p in listed:
            self.assertEqual({"id", "order", "title", "summary", "exercises"}, set(p))
            for field in ("title", "summary"):
                self.assertEqual({"es", "en"}, set(p[field]), (p["id"], field))
            self.assertTrue(set(p["exercises"]) <= existing, p["id"])
            self.assertGreaterEqual(len(p["exercises"]), 3, p["id"])

    def test_a_path_of_your_own_is_served_and_its_unknown_exercises_are_left_out(self):
        folder = self.srv.home / "paths"
        folder.mkdir(exist_ok=True)
        existing = [p["id"] for p in self.c.get("/api/problems")[1]][:3]
        (folder / "zz-mine.json").write_text(json.dumps(good(id="zz-mine", order=9999, exercises=[existing[0], "does-not-exist", existing[1], existing[2]])), encoding="utf-8")
        self.addCleanup((folder / "zz-mine.json").unlink)
        mine = [p for p in self.c.get("/api/paths")[1]["paths"] if p["id"] == "zz-mine"]
        self.assertEqual(1, len(mine))
        self.assertEqual(existing, mine[0]["exercises"])

    def test_a_path_whose_exercises_are_all_unknown_is_not_listed(self):
        folder = self.srv.home / "paths"
        folder.mkdir(exist_ok=True)
        (folder / "zz-empty.json").write_text(json.dumps(good(id="zz-empty", exercises=["no-such-1", "no-such-2", "no-such-3"])), encoding="utf-8")
        self.addCleanup((folder / "zz-empty.json").unlink)
        self.assertNotIn("zz-empty", [p["id"] for p in self.c.get("/api/paths")[1]["paths"]])

    def test_the_endpoint_only_reads(self):
        for method in ("POST", "DELETE"):
            self.assertIn(self.c.call(method, "/api/paths", {} if method == "POST" else None)[0], (404, 405))


class ShippedPathsTest(unittest.TestCase):
    """The paths of `bank/paths` against the exercises of `problems/`: what the validator checks in the CI, as unit tests."""

    @classmethod
    def setUpClass(cls):
        cls.known = known()
        cls.files = sorted((ROOT / "bank" / "paths").glob("*.json"))
        cls.docs = {f.stem: json.loads(f.read_text(encoding="utf-8")) for f in cls.files}

    def test_there_are_paths(self):
        self.assertGreaterEqual(len(self.files), 10)

    def test_every_path_passes_the_strict_check_against_the_real_exercises(self):
        for name, doc in self.docs.items():
            self.assertEqual([], paths.path_errors(doc, name, self.known), name)

    def test_no_built_in_exercise_is_left_out_of_every_path(self):
        used = {i for doc in self.docs.values() for i in doc["exercises"]}
        orphans = sorted(i for i, p in self.known.items() if p["source"] == "builtin" and i not in used)
        self.assertEqual([], orphans, "add these exercises to a path (bank/paths/*.json)")

    def test_the_order_and_the_titles_are_unique_so_that_the_list_is_stable_and_readable(self):
        orders = [d["order"] for d in self.docs.values()]
        self.assertEqual(len(orders), len(set(orders)))
        for lang in ("es", "en"):
            titles = [d["title"][lang] for d in self.docs.values()]
            self.assertEqual(len(titles), len(set(titles)), lang)

    def test_a_path_does_not_mix_sql_with_java(self):
        for name, doc in self.docs.items():
            languages = {self.known[i]["language"] for i in doc["exercises"]}
            if "sql" in languages:
                self.assertEqual({"sql"}, languages, f"{name} mixes SQL with {languages - {'sql'}}")

    def test_the_files_are_written_the_way_the_other_content_is(self):
        for f in self.files:
            text = f.read_text(encoding="utf-8")
            self.assertTrue(text.endswith("\n"), f.name)
            self.assertEqual(text, json.dumps(json.loads(text), ensure_ascii=False, indent=2) + "\n", f"{f.name} is not in the canonical format (2 spaces, UTF-8)")


class ValidatorTest(unittest.TestCase):
    """`tools/validate.py`, which the CI runs, over the paths: it must fail when it should, or a broken path would pass in silence."""

    @classmethod
    def setUpClass(cls):
        spec = importlib.util.spec_from_file_location("ilab_validate", ROOT / "tools" / "validate.py")
        cls.validate = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls.validate)

    def small_repo(self, problems, paths_by_name):
        """A repository of its own: the given exercises (copied from the real ones) and the given paths."""
        root, home = (Path(tempfile.mkdtemp(prefix="ilab-val-")) for _ in range(2))
        for pid in problems:
            shutil.copytree(ROOT / "problems" / pid, root / "problems" / pid)
        (root / "bank" / "paths").mkdir(parents=True)
        for name, doc in paths_by_name.items():
            (root / "bank" / "paths" / name).write_text(doc if isinstance(doc, str) else json.dumps(doc), encoding="utf-8")
        return root, home

    def errors(self, root, home):
        return [(name, msg) for name, issues in self.validate.validate_paths(root, home) for level, msg in issues if level == "ERROR"]

    def test_the_command_passes_on_what_ships_and_says_how_many_paths_it_checked(self):
        r = subprocess.run([sys.executable, str(ROOT / "tools" / "validate.py"), "--no-run"], capture_output=True, text=True, cwd=ROOT, timeout=120,
                           env={**os.environ, "ILAB_HOME": tempfile.mkdtemp(prefix="ilab-val-home-")})
        self.assertEqual(0, r.returncode, r.stdout[-600:])
        self.assertRegex(r.stdout, r"\n1\d paths\n")
        self.assertNotIn("FAIL paths/", r.stdout)

    def test_the_command_fails_for_a_bad_path_of_your_own_and_names_the_fault(self):
        home = Path(tempfile.mkdtemp(prefix="ilab-val-home-"))
        (home / "paths").mkdir()
        (home / "paths" / "zz-bad.json").write_text(json.dumps({"id": "zz-bad", "order": 1, "title": {"es": "x", "en": "y"}, "summary": {"es": "x", "en": "y"},
                                                                "exercises": ["sql-001-vip-customers", "no-such-exercise", "sql-001-vip-customers"], "typo": 1}), encoding="utf-8")
        r = subprocess.run([sys.executable, str(ROOT / "tools" / "validate.py"), "--no-run"], capture_output=True, text=True, cwd=ROOT, timeout=120,
                           env={**os.environ, "ILAB_HOME": str(home)})
        self.assertEqual(1, r.returncode)
        for text in ("FAIL paths/zz-bad", "does not exist", "listed more than once", "unknown field 'typo'"):
            self.assertIn(text, r.stdout)

    def test_a_good_set_of_paths_has_no_error(self):
        problems = ["sql-001-vip-customers", "sql-002-top-office-products", "sql-004-spend-per-customer", "sql-007-priciest-per-category"]
        root, home = self.small_repo(problems, {"path-a.json": {"id": "path-a", "order": 1, "title": {"es": "a", "en": "b"}, "summary": {"es": "a", "en": "b"}, "exercises": problems[:3]},
                                                "path-b.json": {"id": "path-b", "order": 2, "title": {"es": "c", "en": "d"}, "summary": {"es": "c", "en": "d"}, "exercises": [problems[0], problems[2], problems[3]]}})                    # easy, medium, hard: a ramp
        self.assertEqual([], self.errors(root, home))

    def test_an_exercise_that_is_on_no_path_is_an_error_and_is_named(self):
        problems = ["sql-001-vip-customers", "sql-002-top-office-products", "sql-003-orders-per-status", "sql-004-spend-per-customer"]
        root, home = self.small_repo(problems, {"path-a.json": {"id": "path-a", "order": 1, "title": {"es": "a", "en": "b"}, "summary": {"es": "a", "en": "b"}, "exercises": problems[:3]}})
        errs = self.errors(root, home)
        self.assertEqual(1, len(errs))
        self.assertIn("sql-004-spend-per-customer", errs[0][1])
        self.assertIn("are on no path", errs[0][1])

    def test_your_own_exercise_does_not_have_to_be_on_a_path(self):
        problems = ["sql-001-vip-customers", "sql-002-top-office-products", "sql-003-orders-per-status"]
        root, home = self.small_repo(problems, {"path-a.json": {"id": "path-a", "order": 1, "title": {"es": "a", "en": "b"}, "summary": {"es": "a", "en": "b"}, "exercises": problems}})
        shutil.copytree(ROOT / "problems" / "sql-004-spend-per-customer", home / "problems" / "zz-mine")
        meta = json.loads((home / "problems" / "zz-mine" / "meta.json").read_text())
        (home / "problems" / "zz-mine" / "meta.json").write_text(json.dumps({**meta, "id": "zz-mine"}))
        self.assertEqual([], self.errors(root, home))

    def test_a_path_that_is_not_json_is_an_error_and_the_others_are_still_checked(self):
        problems = ["sql-001-vip-customers", "sql-002-top-office-products", "sql-003-orders-per-status"]
        root, home = self.small_repo(problems, {"bad.json": "{not json", "path-a.json": {"id": "path-a", "order": 1, "title": {"es": "a", "en": "b"}, "summary": {"es": "a", "en": "b"},
                                                                                   "exercises": problems}})
        errs = self.errors(root, home)
        self.assertEqual(["bad"], [name for name, _ in errs])
        self.assertIn("not valid JSON", errs[0][1])


if __name__ == "__main__":
    unittest.main()
