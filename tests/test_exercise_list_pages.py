"""Spec 0017 on the pages (and its amendment of 2026-12-11). There is no JavaScript engine in this suite, so these checks read the source: the words of the traffic light exist
in both languages and name no colour, the label of an exercise is one line that is escaped where it is drawn, the order is the one of the spec on every page that lists
exercises, the drop-down is drawn again when the language changes, the dots are painted with the page's own colours and nothing of their own, and the new names do not
clash with the other scripts. What the pages do is checked in a real browser (tests/e2e/test_exercise_list.py)."""
import re
import unittest

from tests.helpers import ROOT
from tests.test_catalog_pages import COMMON, JS as CATALOG_JS, code_only

INDEX_JS = (ROOT / "web" / "index.js").read_text(encoding="utf-8")
INDEX_HTML = (ROOT / "web" / "index.html").read_text(encoding="utf-8")
CSS = (ROOT / "web" / "common.css").read_text(encoding="utf-8")
BLOCK = COMMON[COMMON.index("how a list tells an exercise"):]
LAMPS = CSS[CSS.index("/* The traffic light of the lists"):]                                                          # the rules of the dots, at the end of the stylesheet
WORDS = ("exEasy", "exMedium", "exHard", "exNone", "exOriginal")
COLOUR_WORDS = ("Verde", "Amarillo", "Rojo", "Gris", "Green", "Yellow", "Red", "Grey", "Gray")                      # the names of the colours that the lists no longer say


class SharedHelpersTest(unittest.TestCase):
    def test_both_languages_have_every_word(self):
        es, en = BLOCK.split("en: {")[0], BLOCK.split("en: {")[1].split("\n});")[0]
        for word in WORDS:
            self.assertEqual(1, len(re.findall(rf"\b{word}:", es)), f"{word} in es")
            self.assertEqual(1, len(re.findall(rf"\b{word}:", en)), f"{word} in en")

    def test_the_three_lights_and_the_grey_one_are_those_of_the_brief(self):
        code = code_only(BLOCK)
        self.assertIn("easy: ['🟢', 'exEasy']", code)
        self.assertIn("medium: ['🟡', 'exMedium']", code)
        self.assertIn("hard: ['🔴', 'exHard']", code)
        self.assertIn("none: ['⚪', 'exNone']", code)                                                                    # an exercise with no level (the quiz)

    def test_no_word_of_the_lists_names_a_colour_in_either_language(self):
        words = BLOCK[:BLOCK.index("const EX_LEVELS")]                                                                    # the dictionaries of both languages
        for name in COLOUR_WORDS:
            self.assertNotIn(name, words)
        for gone in ("exGreen", "exYellow", "exRed", "exGrey"):
            self.assertNotIn(gone, COMMON)                                                                               # nor the keys that held them

    def test_the_order_is_difficulty_then_time_then_id(self):
        self.assertIn("const exOrder = (a, b) => exLevelRank(a) - exLevelRank(b) || (a.time_limit_min || 0) - (b.time_limit_min || 0) || (a.id < b.id ? -1 : a.id > b.id ? 1 : 0);",
                      code_only(BLOCK))

    def test_the_label_is_one_line_in_the_shape_of_the_brief(self):
        code = code_only(BLOCK)
        self.assertIn("return `[${light}] ${text(p.title)}${time}${legend ? ' - ' + text(legend) : ''}`;", code)          # "[🟢 Fácil] Name · 20 min - Original"
        self.assertIn("const exLight = p => `${EX_LIGHTS[exLevel(p)][0]} ${exWord(p)}`;", code)                          # the symbol and the word of the level, no colour name
        self.assertIn("const exWord = p => T(EX_LIGHTS[exLevel(p)][1]);", code)
        self.assertIn("p.kind === 'quiz' || !p.time_limit_min ? '' : ' · ' + text(p.time_limit_min + ' min')", code)       # as before: the quiz has no time (and the minutes are text too: a file may say anything)

    def test_the_label_exists_as_plain_text_and_as_escaped_html(self):
        code = code_only(BLOCK)
        self.assertIn("const exLabel = p => exLabelWith(p, exLight(p), s => s);", code)                                   # what a menu drawn by the browser shows, and what copies read
        self.assertIn("const exLabelHtml = p => exLabelWith(p, exLightHtml(p), esc);", code)                              # title and legend escaped; the light is built from constants and escaped words
        self.assertIn("const exLightHtml = p => `${exLamp(p)} ${esc(exWord(p))}`;", code)

    def test_the_dot_is_a_span_that_keeps_the_symbol_as_its_text(self):
        code = code_only(BLOCK)
        self.assertIn('const exLamp = p => `<span class="lamp lamp-${exLevel(p)}" aria-hidden="true">${EX_LIGHTS[exLevel(p)][0]}</span>`;', code)
        self.assertIn("function exLabelWith(p, light, text){", code)

    def test_the_legend_is_the_platform_or_original_and_nothing_for_your_own_exercises(self):
        code = code_only(BLOCK)
        self.assertIn("const exLegend = p => exPlatform(p) || (p && p.source === 'user' ? '' : T('exOriginal'));", code)
        self.assertIn("typeof p.platform === 'string' && p.platform ? p.platform : ''", code)                           # only a text counts

    def test_the_new_names_are_defined_once_and_only_in_the_common_script(self):
        names = set(re.findall(r"^(?:const|function)\s+(ex[A-Z][A-Za-z]*|EX_[A-Z]+)\b", COMMON, re.M))
        self.assertEqual({"exLevel", "exLevelRank", "exWord", "exLight", "exLamp", "exLightHtml", "exPlatform", "exLegend", "exOrder", "exLabelWith", "exLabel", "exLabelHtml",
                          "EX_LEVELS", "EX_LIGHTS"}, names)
        for other in ("index.js", "catalog.js", "history.js", "review.js", "exam.js", "workspace.js", "assessment.js", "landing.js", "assist.js", "editor.js"):
            text = (ROOT / "web" / other).read_text(encoding="utf-8")
            for name in names:
                self.assertEqual(0, len(re.findall(rf"^(?:const|let|var|function)\s+{name}\b", text, re.M)), f"{name} is declared again in {other}")


class PracticePageTest(unittest.TestCase):
    def test_the_drop_down_is_drawn_with_the_label_and_the_order(self):
        code = code_only(INDEX_JS)
        draw = code.split("function drawList")[1].split("async function loadList")[0]
        self.assertIn("<option value=\"${esc(p.id)}\">${exLabelHtml(p)}</option>", draw)                                 # escaped inside; the symbol is a span that becomes a dot
        self.assertIn("groups[k].sort(exOrder)", draw)
        self.assertNotIn("${p.title}", draw)
        self.assertNotIn("${exLabel(p)}", draw)                                                                          # the plain text is never written as HTML

    def test_the_closed_face_of_a_drop_down_that_the_page_draws_is_part_of_what_is_drawn(self):
        code = code_only(INDEX_JS)
        self.assertIn("const SEL_BUTTON = '<button type=\"button\"><selectedcontent></selectedcontent></button>';", code)
        self.assertIn("$('sel').innerHTML = SEL_BUTTON + order.map(", code)                                               # redrawn with the options, or the redraw would take it away
        self.assertRegex(INDEX_HTML, r'<select id="sel" class="ex-select"')                                              # the rules of the stylesheet start from this class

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
        meta = code.split("function metaHtml")[1].split("function renderDaily")[0]
        self.assertIn("[esc(T(GROUP_KEY[g])), exLightHtml(p), p.time_limit_min ? esc(p.time_limit_min + ' ' + T('min')) : '', esc(exLegend(p))]", meta)       # every piece escaped
        row = code.split("function rowHtml")[1].split("function renderStates")[0]
        self.assertIn("const meta = metaHtml(p, r.g);", row)
        self.assertIn('<span class="cat-meta">${meta}</span>', row)
        card = code.split("function renderDaily")[1].split("function rowHtml")[0]
        self.assertIn("const meta = metaHtml(p, v.row.g);", card)
        self.assertIn('<span class="cat-meta">${meta}</span>', card)
        self.assertNotIn("esc(meta)", code)                                                                              # it is HTML already: escaping it again would show the tags

    def test_a_search_also_looks_into_the_platform(self):
        self.assertIn("exPlatform(r.p)].join(' '))", code_only(CATALOG_JS).split("function reindex")[1].split("/* A view from")[0])


class DotsTest(unittest.TestCase):
    """The dots are painted with the colours of the page (spec 0017, amendment 1): the variables that change with the theme, and no colour of their own."""

    def test_each_level_takes_the_variable_of_its_colour(self):
        css = code_only(LAMPS)
        self.assertIn(".lamp{--lamp:var(--muted);", css)                                                                 # no level: the quiet grey of the page
        self.assertIn(".lamp-easy{--lamp:var(--ok)}", css)
        self.assertIn(".lamp-medium{--lamp:var(--gold)}", css)                                                           # the brand's gold
        self.assertIn(".lamp-hard{--lamp:var(--bad)}", css)
        self.assertIn("background:var(--lamp)", css)

    def test_the_rules_of_the_dots_have_no_colour_of_their_own(self):
        css = code_only(LAMPS)
        self.assertNotRegex(css, r"#[0-9a-fA-F]{3,8}\b")
        self.assertNotRegex(css, r"\b(?:rgb|rgba|hsl|hsla|hwb|lab|lch|oklab|oklch)\(")
        self.assertNotRegex(css, r"(?<![-\w])(?:red|green|yellow|orange|pink|gold|blue|white|black|grey|gray|purple)(?![-\w])")

    def test_the_symbol_inside_the_span_is_hidden_where_the_page_draws_the_dot(self):
        self.assertRegex(code_only(LAMPS), r"\.lamp\{[^}]*font-size:0")

    def test_the_select_is_drawn_by_the_page_only_where_the_browser_allows_it(self):
        css = code_only(LAMPS)
        self.assertIn("@supports (appearance: base-select) {", css)
        guarded = css[css.index("@supports (appearance: base-select) {"):]
        self.assertEqual(css.count(".ex-select"), guarded.count(".ex-select"))                                           # every rule of the select is inside the guard
        self.assertIn(".ex-select, .ex-select::picker(select){appearance:base-select}", guarded)
        self.assertNotIn("appearance:none", css.split("@supports (appearance: base-select) {")[0])                       # outside it, the select is the browser's own


if __name__ == "__main__":
    unittest.main()
