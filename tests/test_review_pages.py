"""Spec 0016 on the pages. There is no JavaScript engine in this suite, so these checks read the source: the page is served like the others, every text exists
in both languages, what comes from the history is escaped and the links are encoded, what the address says is cleaned, a failed read of the exercises never hides the
questions, the controls survive the empty state, the menu and the History link are there, and the styles exist. What the pages do is checked in a real browser
(tests/e2e/test_review.py)."""
import re
import unittest
import urllib.request

from tests.helpers import ROOT, RunningServer
from tests.test_catalog_pages import CSS, COMMON, code_only, keys_of

HTML = (ROOT / "web" / "review.html").read_text(encoding="utf-8")
JS = (ROOT / "web" / "review.js").read_text(encoding="utf-8")
HISTORY_JS = (ROOT / "web" / "history.js").read_text(encoding="utf-8")
MARK = "/* ---------- review what I missed (spec 0016) ---------- */"

KEYS = ("eyebrow", "title", "sub", "loading", "loadErr", "sumQ", "sumRep", "sumEx", "exT", "exN", "exNone", "exGo", "section", "allSections", "topics", "repeated", "clear",
        "showing", "noneT", "noneP", "capped", "emptyT", "emptyP", "emptyCta", "times", "last", "answer", "why", "noWhy", "practice", "practiceN")


def rules(css, selector):
    return " ".join(re.findall(rf"^{re.escape(selector)}\{{([^}}]*)\}}", css, re.M))


class ReviewServedTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.srv = RunningServer()
        cls.addClassCleanup(cls.srv.close)

    def get(self, path):
        with urllib.request.urlopen(f"{self.srv.client.base}{path}") as r:
            return r.status, r.headers, r.read()

    def test_the_page_and_its_script_are_served_like_the_others(self):
        status, headers, body = self.get("/review")
        self.assertEqual(200, status)
        self.assertIn("text/html", headers["Content-Type"])
        self.assertIn(b'<script src="/review.js"></script>', body)
        self.assertNotRegex(body.decode(), r"<script(?![^>]*\bsrc=)")                                                    # no inline script: the CSP forbids it
        status, headers, body = self.get("/review.js")
        self.assertEqual(200, status)
        self.assertIn("javascript", headers["Content-Type"])
        self.assertIn("default-src 'none'", self.get("/review")[1]["Content-Security-Policy"])

    def test_the_page_is_in_the_title_language_and_theme_machinery_of_the_others(self):
        for part in ('<html lang="es">', '<title>Interview Lab · Repasar</title>', '<meta name="color-scheme" content="dark light">', '<script src="/theme.js"></script>',
                     '<div id="appbar"></div>', '<footer id="foot"></footer>', '<script src="/common.js"></script>', 'data-t="eyebrow"', 'data-t="title"', 'data-t="sub"'):
            self.assertIn(part, HTML)


class ReviewPageTest(unittest.TestCase):
    def test_both_languages_have_every_text(self):
        for lang in ("es", "en"):
            have = keys_of(JS, lang)
            for key in KEYS:
                self.assertEqual(1, have.count(key), f"{key} in {lang}")
        self.assertEqual(set(keys_of(JS, "es")), set(keys_of(JS, "en")))

    def test_the_page_only_reads_and_only_these_three_endpoints(self):
        code = code_only(JS)
        self.assertEqual({"/api/review", "/api/progress", "/api/problems"}, set(re.findall(r"api\('(/api/[a-z/]+)'", code)))
        self.assertNotRegex(code, r"\bpost\(|method\s*:\s*['\"](?:POST|PUT|PATCH|DELETE)")

    def test_what_comes_from_the_history_is_escaped_and_the_links_are_encoded(self):
        card = code_only(JS).split("function cardHtml")[1].split("function renderTopics")[0]
        for part in ("${esc(q.section)}", "${esc(q.question)}", "${esc(meta)}", "${esc(q.expected)}", "${esc(q.explanation || T('noWhy'))}", 'data-topic="${esc(t)}">${esc(t)}</button>',
                     "encodeURIComponent(t)", "${esc(T('practice'))}: ${esc(T('practiceN')(t, TAG_EX.get(t)))}", "${esc(T('answer'))}", "${esc(T('why'))}"):
            self.assertIn(part, card)
        self.assertNotRegex(card, r"\$\{(?:q\.(?:section|question|expected|explanation|tags|last)|meta|t)\}")                # nothing from the history is interpolated bare
        summary = code_only(JS).split("function renderSummary")[1].split("/* One question")[0]
        self.assertIn("${esc(T('sumQ')(QS.length))}", summary)
        self.assertIn("${esc(T('sumRep')(repeated))}", summary)

    def test_what_the_address_says_is_cleaned_and_only_known_values_survive(self):
        code = code_only(JS)
        sane = code.split("function rvSane")[1].split("const rvMatches")[0]
        for rule in ("typeof o.section === 'string'", ".slice(0, RV_MAX_SECTION)", "typeof o.topic === 'string'", ".slice(0, RV_MAX_TOPIC)", "o.repeated === true || o.repeated === '1'"):
            self.assertIn(rule, sane)
        load = code.split("async function load")[1].split("(async function init")[0]
        for rule in ("if (view.section && !SECTIONS.includes(view.section)) view.section = '';", "if (view.topic && !TOPICS.includes(view.topic)) view.topic = '';"):
            self.assertIn(rule, load)
        self.assertNotRegex(code, r"innerHTML\s*=\s*[^;]*\blocation\b")                                                  # nothing of the address is drawn as HTML
        write = code.split("function rvWrite")[1].split("/* ---- the page")[0]
        self.assertIn("q.set('repeated', '1')", write)

    def test_a_failed_read_of_the_exercises_never_hides_the_questions_and_a_failed_read_of_the_questions_says_so(self):
        code = code_only(JS)
        self.assertIn("api('/api/progress').catch(() => null)", code)
        self.assertIn("api('/api/problems').catch(() => null)", code)
        self.assertNotIn("api('/api/review').catch", code)                                                               # that one is the page: its failure is shown
        self.assertIn("box.hidden = ATTEMPTED === null;", code)
        self.assertIn("TAG_EX ? q.tags.filter(t => TAG_EX.get(t))", code)                                                # no exercises read: no practice links
        self.assertIn("loadErr", code.split("(async function init")[1])

    def test_the_controls_survive_the_empty_state(self):
        code = code_only(JS)
        self.assertIn("$('rvBody').hidden = !QS.length; $('rvEmpty').hidden = !!QS.length;", code)
        shell = code.split("function shell")[1].split("function toggleTopic")[0]
        self.assertIn('<div id="rvEmpty" hidden></div>', shell)
        self.assertLess(shell.index('id="rvBody"'), shell.index('id="rvEmpty"'))
        render = code.split("function render()")[1].split("function applyLang")[0]
        self.assertNotIn("$('rvBody').innerHTML", render)                                                                # the empty state must not destroy the controls

    def test_the_view_is_drawn_with_the_language_and_again_when_the_page_comes_back(self):
        code = code_only(JS)
        self.assertIn("labels(); renderSummary(); render();", code)
        self.assertIn("await load(); labels(); renderSummary(); render();", code)

    def test_a_capped_answer_says_so(self):
        self.assertIn("(TOTAL > QS.length ? ' · ' + T('capped')(QS.length, TOTAL) : '')", code_only(JS))

    def test_the_filters_are_the_documented_ones(self):
        code = code_only(JS)
        self.assertIn("const rvMatches = (q, v) => (!v.section || q.section === v.section) && (!v.topic || q.tags.includes(v.topic)) && (!v.repeated || q.times > 1);", code)
        self.assertIn("const RV_DEFAULT = {section: '', topic: '', repeated: false};", code)
        self.assertIn("function clearAll(){ view = {...RV_DEFAULT};", code)

    def test_a_card_is_a_native_details_so_the_keyboard_and_readers_get_it_for_free(self):
        card = code_only(JS).split("function cardHtml")[1].split("function renderTopics")[0]
        self.assertIn('<details class="rv"><summary>', card)
        self.assertNotIn("onclick", card)

    def test_the_exercises_card_goes_to_the_catalog_with_the_attempted_ones(self):
        summary = code_only(JS).split("function renderSummary")[1].split("/* One question")[0]
        self.assertIn('href="/catalog?state=attempted&amp;sort=recent"', summary)
        self.assertIn("ATTEMPTED ? T('exN')(ATTEMPTED) : T('exNone')", summary)
        self.assertIn("(ATTEMPTED ? `<a", summary)                                                                       # no button when there is nothing to go to

    def test_the_new_global_names_do_not_clash_with_the_common_script(self):
        names = set(re.findall(r"^(?:const|let|function)\s+([A-Za-z_][A-Za-z0-9_]*)", JS, re.M))
        for name in names:
            if name in ("view", "shell", "render", "load", "labels", "applyLang", "toggleTopic", "clearAll", "focusTopic", "syncControls"):
                continue                                                                                                 # the same names the catalog uses next to the same common script
            self.assertEqual(0, len(re.findall(rf"\b{re.escape(name)}\b", COMMON)), name)


class MenuAndHistoryLinkTest(unittest.TestCase):
    def test_the_menu_has_the_page_in_both_languages_between_the_catalog_and_the_history(self):
        for lang, word in (("es", "Repasar"), ("en", "Review")):
            start = COMMON.index(f"  {lang}: {{navHome")
            self.assertIn(f"navReview: '{word}'", COMMON[start:start + 500], lang)
        link = "${lk('navReview', '/review', 'navReview', 'review')}"
        self.assertIn(link, COMMON)
        self.assertLess(COMMON.index("lk('navCatalog'"), COMMON.index(link))
        self.assertLess(COMMON.index(link), COMMON.index("lk('navHistory'"))
        self.assertIn("'navCatalog', 'navReview', 'navHistory']", COMMON)                                                # its label is set with the others
        self.assertIn("renderChrome('review', applyLang)", JS)                                                           # and it is the active one on its own page

    def test_the_weak_topics_of_the_history_lead_to_their_review(self):
        code = code_only(HISTORY_JS)
        self.assertIn('<a class="n" href="/review?topic=${encodeURIComponent(t.tag)}" title="${esc(T(\'reviewTopic\')(t.tag))}">${esc(t.tag)}</a>', code)
        for lang in ("es", "en"):
            self.assertEqual(1, keys_of(HISTORY_JS, lang).count("reviewTopic"), lang)
        self.assertEqual(code.count("encodeURIComponent(t.tag)"), 1)


class MenuFitsTest(unittest.TestCase):
    def test_the_menu_has_a_row_of_its_own_where_seven_entries_no_longer_fit(self):
        block = re.search(r"@media \(max-width:1200px\)\{[^\n]*\n(.*?)\n\}", CSS, re.S)
        self.assertIsNotNone(block, "the media rule of the menu")
        for rule in (".appbar-in{grid-template-columns:1fr auto}", ".pill-nav{grid-column:1/-1;order:3;justify-self:center;overflow-x:auto;max-width:100%}"):
            self.assertIn(rule, block.group(1))
        self.assertNotIn("@media (max-width:900px){\n  .appbar-in", CSS)                                                          # the old, narrower breakpoint is gone

    def test_the_height_of_the_bar_is_published_for_the_sticky_bars(self):
        self.assertIn("document.documentElement.style.setProperty('--appbar-h', Math.max(0, Math.round(bar.getBoundingClientRect().height) - 11) + 'px')", COMMON)
        self.assertIn("new ResizeObserver(fit).observe(bar)", COMMON)
        self.assertIn("top:var(--appbar-h,62px)", CSS)                                                                                # who reads it, with the old value as fallback


class ReviewStylesTest(unittest.TestCase):
    def test_the_styles_exist_once_and_every_class_the_script_uses_is_defined(self):
        for cls in (".rv-sum", ".rv-ex", ".rv-ex-t", ".rv-ex-p", ".rv-ctl", ".rv-fields", ".rv-topics", ".rv-count", ".rv", ".rv[open]", ".rv summary", ".rv-q", ".rv-sec", ".rv-meta",
                    ".rv-meta.rep", ".rv-body", ".rv-tags", ".rv-practice", ".rv-go"):
            self.assertEqual(1, len(re.findall(rf"^{re.escape(cls)}\{{", CSS, re.M)), cls)
        for cls in set(re.findall(r'class="((?:rv)[a-z-]*)', code_only(JS))):
            self.assertTrue(re.search(rf"\.{re.escape(cls)}(?![A-Za-z0-9_-])", CSS), f"the class {cls} is used by the script and never mentioned in the styles")

    def test_the_new_styles_use_only_the_colours_of_the_theme_so_both_themes_work(self):
        new = CSS[CSS.index(MARK):]
        self.assertNotRegex(new, r"#[0-9a-fA-F]{3,8}\b")
        self.assertNotRegex(new, r"\b(?:rgb|rgba|hsl|hsla)\(")

    def test_the_marker_and_the_focus_style_of_a_card_exist(self):
        self.assertIn(MARK, CSS)
        self.assertIn("outline:2px solid var(--accent)", rules(CSS, ".rv summary:focus-visible"))                          # the keyboard sees where it is

    def test_the_topic_links_of_the_history_read_as_links(self):
        self.assertIn("underline dotted", rules(CSS, ".hrow a.n"))
        self.assertIn("text-decoration-style:solid", rules(CSS, ".hrow a.n:hover,.hrow a.n:focus-visible"))


if __name__ == "__main__":
    unittest.main()
