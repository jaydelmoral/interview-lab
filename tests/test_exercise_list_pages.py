"""Spec 0017 on the pages. There is no JavaScript engine in this suite, so these checks read the source: the words of the traffic light exist in both languages, the label of
an exercise is one line of plain text that is escaped where it is drawn, the order is the one of the spec on every page that lists exercises, the drop-down is drawn again
when the language changes, and the new names do not clash with the other scripts. What the pages do is checked in a real browser (tests/e2e/test_exercise_list.py)."""
import re
import unittest

from tests.helpers import ROOT
from tests.test_catalog_pages import COMMON, JS as CATALOG_JS, code_only

INDEX_JS = (ROOT / "web" / "index.js").read_text(encoding="utf-8")
BLOCK = COMMON[COMMON.index("how a list tells an exercise"):]
WORDS = ("exEasy", "exMedium", "exHard", "exNone", "exGreen", "exYellow", "exRed", "exGrey", "exOriginal")


class SharedHelpersTest(unittest.TestCase):
    def test_both_languages_have_every_word(self):
        es, en = BLOCK.split("en: {")[0], BLOCK.split("en: {")[1].split("\n});")[0]
        for word in WORDS:
            self.assertEqual(1, len(re.findall(rf"\b{word}:", es)), f"{word} in es")
            self.assertEqual(1, len(re.findall(rf"\b{word}:", en)), f"{word} in en")

    def test_the_three_lights_and_the_grey_one_are_those_of_the_brief(self):
        code = code_only(BLOCK)
        self.assertIn("easy: ['🟢', 'exGreen', 'exEasy']", code)
        self.assertIn("medium: ['🟡', 'exYellow', 'exMedium']", code)
        self.assertIn("hard: ['🔴', 'exRed', 'exHard']", code)
        self.assertIn("none: ['⚪', 'exGrey', 'exNone']", code)                                                          # an exercise with no level (the quiz)

    def test_the_order_is_difficulty_then_time_then_id(self):
        self.assertIn("const exOrder = (a, b) => exLevelRank(a) - exLevelRank(b) || (a.time_limit_min || 0) - (b.time_limit_min || 0) || (a.id < b.id ? -1 : a.id > b.id ? 1 : 0);",
                      code_only(BLOCK))

    def test_the_label_is_one_line_in_the_shape_of_the_brief(self):
        code = code_only(BLOCK)
        self.assertIn("return `[${exLight(p)}] ${p.title}${time}${legend ? ' - ' + legend : ''}`;", code)
        self.assertIn("`${dot} ${T(colour)} - ${T(level)}`", code)                                                      # "🟢 Verde - Fácil"
        self.assertIn("p.kind === 'quiz' || !p.time_limit_min ? '' : ' · ' + p.time_limit_min + ' min'", code)           # as before: the quiz has no time

    def test_the_legend_is_the_platform_or_original_and_nothing_for_your_own_exercises(self):
        code = code_only(BLOCK)
        self.assertIn("const exLegend = p => exPlatform(p) || (p && p.source === 'user' ? '' : T('exOriginal'));", code)
        self.assertIn("typeof p.platform === 'string' && p.platform ? p.platform : ''", code)                           # only a text counts

    def test_the_new_names_are_defined_once_and_only_in_the_common_script(self):
        names = set(re.findall(r"^(?:const|function)\s+(ex[A-Z][A-Za-z]*|EX_[A-Z]+)\b", COMMON, re.M))
        self.assertEqual({"exLevel", "exLevelRank", "exLight", "exPlatform", "exLegend", "exOrder", "exLabel", "EX_LEVELS", "EX_LIGHTS"}, names)
        for other in ("index.js", "catalog.js", "history.js", "review.js", "exam.js", "workspace.js", "assessment.js", "landing.js", "assist.js", "editor.js"):
            text = (ROOT / "web" / other).read_text(encoding="utf-8")
            for name in names:
                self.assertEqual(0, len(re.findall(rf"^(?:const|let|var|function)\s+{name}\b", text, re.M)), f"{name} is declared again in {other}")


class PracticePageTest(unittest.TestCase):
    def test_the_drop_down_is_drawn_with_the_label_and_the_order(self):
        code = code_only(INDEX_JS)
        draw = code.split("function drawList")[1].split("async function loadList")[0]
        self.assertIn("${esc(exLabel(p))}", draw)                                                                        # the label is escaped where it is drawn
        self.assertIn("groups[k].sort(exOrder)", draw)
        self.assertNotIn("${p.title}", draw)

    def test_it_is_drawn_again_when_the_language_changes_and_keeps_the_exercise(self):
        code = code_only(INDEX_JS)
        self.assertIn("if (LIST.length) drawList($('sel').value);", code.split("function applyLang")[1].split("function drawMode")[0])
        self.assertIn("if (keep) $('sel').value = keep;", code)

    def test_the_list_is_kept_and_not_reordered_by_the_drawing(self):
        code = code_only(INDEX_JS)
        self.assertIn("LIST = await api('/api/problems');", code)
        self.assertNotRegex(code, r"LIST\.sort\(")                                                                       # the groups are sorted, never the list itself


class CatalogPageTest(unittest.TestCase):
    def test_the_suggested_order_is_the_one_of_the_drop_down(self):
        code = code_only(CATALOG_JS)
        join = code.split("function join")[1].split("/* The text a search")[0]
        self.assertIn("const place = new Map([...list].sort(exOrder).map((p, i) => [p, i]));", join)
        self.assertIn("rank: GROUPS.indexOf(g) * 1e6 + place.get(p)", join)

    def test_the_rows_and_the_card_say_the_light_and_the_legend(self):
        code = code_only(CATALOG_JS)
        row = code.split("function rowHtml")[1].split("function renderStates")[0]
        self.assertIn("[T(GROUP_KEY[r.g]), exLight(p), p.time_limit_min ? p.time_limit_min + ' ' + T('min') : '', exLegend(p)]", row)
        card = code.split("function renderDaily")[1].split("function rowHtml")[0]
        self.assertIn("[T(GROUP_KEY[v.row.g]), exLight(p), p.time_limit_min ? p.time_limit_min + ' ' + T('min') : '', exLegend(p)]", card)
        self.assertIn("esc(meta)", card)                                                                                 # drawn as text

    def test_a_search_also_looks_into_the_platform(self):
        self.assertIn("exPlatform(r.p)].join(' '))", code_only(CATALOG_JS).split("function reindex")[1].split("/* A view from")[0])


if __name__ == "__main__":
    unittest.main()
