"""Spec 0014 on the page. There is no JavaScript engine in this suite, so these checks read the source: the texts of the Paths view exist in both languages
(including the ones chosen with a condition, which the generic check cannot see), what comes from the content is escaped, the address is cleaned, a failed
read of the paths never hides the exercises, and the styles are there. What the page does is checked in a real browser (tests/e2e/test_paths.py)."""
import re
import unittest

from tests.helpers import ROOT
from tests.test_catalog_pages import CSS, JS, code_only, keys_of

KEYS = ("viewsLabel", "viewExercises", "viewPaths", "pathsIntro", "pathsSum", "pathCount", "pathStart", "pathNext", "pathDone", "pathShow", "pathHide")


class PathsPageTest(unittest.TestCase):
    def test_both_languages_have_every_text_of_the_view(self):
        for lang in ("es", "en"):
            have = keys_of(JS, lang)
            for key in KEYS:
                self.assertEqual(1, have.count(key), f"{key} in {lang}")

    def test_the_texts_chosen_with_a_condition_exist_too(self):
        code = code_only(JS)
        for expression in ("T(st.started ? 'pathNext' : 'pathStart')", "T(open ? 'pathHide' : 'pathShow')", "T(b.dataset.view === 'paths' ? 'viewPaths' : 'viewExercises')"):
            self.assertIn(expression, code)
        es = set(keys_of(JS, "es"))
        for key in ("pathNext", "pathStart", "pathHide", "pathShow", "viewPaths", "viewExercises"):
            self.assertIn(key, es)

    def test_what_comes_from_the_content_is_escaped(self):
        code = code_only(JS)
        card = code.split("function pathHtml")[1].split("function renderPaths")[0]
        for part in ("${esc(pick(p.title))}", "${esc(pick(p.summary))}", "${esc(st.next.p.title)}", "encodeURIComponent(st.next.p.id)", 'data-path-id="${esc(p.id)}"',
                     'data-path="${esc(p.id)}"', "${esc(fmtMin(st.minutes))}"):
            self.assertIn(part, card)
        self.assertNotRegex(card, r"\$\{(?:pick\(|p\.id\}|p\.title\}|st\.next\.p\.(?:id|title)\})")                # nothing from the content is interpolated bare

    def test_a_card_has_one_toggle_that_says_whether_it_is_open_and_what_it_controls(self):
        card = code_only(JS).split("function pathHtml")[1].split("function renderPaths")[0]
        self.assertIn('aria-expanded="${open}"', card)
        self.assertIn("aria-controls=\"pl-${esc(p.id)}\"", card)
        self.assertIn('id="pl-${esc(p.id)}"', card)
        self.assertIn("${open ? `<ol", card)                                                                        # the list exists only when it is open, and so does the reference to it
        self.assertIn("rowHtml(r, {n: i + 1, tags: false})", card)                                                   # numbered, and without topic buttons

    def test_the_next_exercise_is_the_first_that_is_not_solved(self):
        code = code_only(JS)
        self.assertIn("next: rows.find(r => r.state !== 'solved') || null", code)
        self.assertIn("started: solved + attempted > 0", code)

    def test_a_path_with_none_of_its_exercises_on_the_page_is_not_shown(self):
        code = code_only(JS)
        self.assertIn(".filter(x => x.rows.length)", code)
        self.assertIn("p.exercises.some(id => BY_ID.has(id))", code)

    def test_the_address_is_cleaned_for_the_view_and_the_path(self):
        code = code_only(JS)
        sane = code.split("function sane")[1].split("const words")[0]
        self.assertIn("VIEWS.includes(o.view)", sane)
        self.assertIn("PATH_ID.test(o.path)", sane)
        self.assertIn("const PATH_ID = /^[a-z0-9][a-z0-9-]{0,39}$/;", code)
        load = code.split("async function load")[1].split("(async function init")[0]
        for rule in ("if (view.path && !PATHS.some(p => p.id === view.path)) view.path = '';", "if (view.path) view.view = 'paths';",
                     "if (view.view === 'paths' && !PATHS.length) view.view = 'exercises';"):
            self.assertIn(rule, load)

    def test_leaving_the_paths_view_closes_the_path_so_that_a_reload_does_not_bring_it_back(self):
        self.assertIn("if (view.view !== 'paths') view.path = '';", code_only(JS))

    def test_clearing_the_filters_does_not_change_the_view(self):
        code = code_only(JS)
        self.assertIn("const FILTERS = {q: '', module: '', difficulty: '', state: '', topic: '', sort: 'suggested'};", code)
        self.assertIn("function clearAll(){ view = {...view, ...FILTERS};", code)
        self.assertIn("const isDefault = v => Object.keys(FILTERS).every(k => v[k] === FILTERS[k]);", code)

    def test_a_failed_read_of_the_paths_never_hides_the_exercises(self):
        code = code_only(JS)
        self.assertIn("api('/api/paths').catch(() => null)", code)
        self.assertIn("(found && Array.isArray(found.paths) ? found.paths : [])", code)
        self.assertIn("$('catViews').hidden = !PATHS.length;", code)

    def test_the_view_is_one_page_with_two_panels_and_the_exercises_panel_is_the_old_one(self):
        shell = code_only(JS).split("function shell")[1].split("function toggleTopic")[0]
        for part in ('id="catViews"', 'id="catEx"', 'id="catPaths"', 'id="catList"', 'id="catTopics"', 'id="catQ"'):
            self.assertIn(part, shell)
        self.assertLess(shell.index('id="catEx"'), shell.index('id="catList"'))
        self.assertLess(shell.index('id="catList"'), shell.index('id="catPaths"'))

    def test_the_styles_exist(self):
        for cls in (".cat-views", ".cat-intro", ".path-grid", ".path", ".path.open", ".path.done", ".path-head", ".path-sum", ".path-foot", ".path-act", ".path-done", ".path-next",
                    ".path-toggle", ".path-list", ".cat-n"):
            self.assertIn(cls + "{", CSS, cls)
        for cls in (".path", ".path-grid", ".cat-views"):
            self.assertEqual(1, len(re.findall(rf"^{re.escape(cls)}\{{", CSS, re.M)), cls)

    def test_the_new_classes_are_all_defined_and_none_reuses_a_name_of_another_part(self):
        for cls in set(re.findall(r'class="((?:path|cat)-[a-z-]+)', code_only(JS))):
            self.assertIn("." + cls, CSS, cls)
        self.assertNotIn(".path{", (ROOT / "web" / "workspace.js").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
