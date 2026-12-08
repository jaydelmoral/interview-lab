"""Spec 0013 on the page. There is no JavaScript engine in this suite, so these checks read the source: the page and its script are served like the
others, both languages have every text, nothing is written, what comes from the address is only compared and never drawn as HTML, and what comes
from the content (titles, topics) is escaped. What the page does is checked in a real browser (tests/e2e/test_catalog.py)."""
import re
import unittest
import urllib.request

from tests.helpers import ROOT, RunningServer

HTML = (ROOT / "web" / "catalog.html").read_text(encoding="utf-8")
JS = (ROOT / "web" / "catalog.js").read_text(encoding="utf-8")
CSS = (ROOT / "web" / "common.css").read_text(encoding="utf-8")
COMMON = (ROOT / "web" / "common.js").read_text(encoding="utf-8")
PRACTICE_HTML = (ROOT / "web" / "index.html").read_text(encoding="utf-8")
PRACTICE_JS = (ROOT / "web" / "index.js").read_text(encoding="utf-8")


def code_only(src):
    return re.sub(r"/\*.*?\*/|(?<![:'\"`])//[^\n]*", "", src, flags=re.S)


def without_strings(src):
    """The source with its string and template literals emptied, so that what is left are the keys and the code."""
    return re.sub(r"'(?:[^'\\\n]|\\.)*'|\"(?:[^\"\\\n]|\\.)*\"|`(?:[^`\\]|\\.)*`", "''", src, flags=re.S)


def keys_of(src, language):
    """The keys of one language of the addStrings() block."""
    start = src.index("addStrings({")
    block = src[start:src.index("\n});", start)]
    es, en = block.index("\n  es: {"), block.index("\n  en: {")
    part = block[es:en] if language == "es" else block[en:]
    return re.findall(r"([A-Za-z][A-Za-z0-9]*)\s*:", without_strings(part))[1:]                 # the first match is the language itself


def values_of(name):
    """The strings that a constant map of the script points to (`const GROUP_KEY = {coding: 'mCoding', ...}`)."""
    line = re.search(rf"const {name} = \{{(.*?)\}};", JS, re.S).group(1)
    return re.findall(r"'([A-Za-z]+)'", line)


class CatalogServedTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.srv = RunningServer()
        cls.addClassCleanup(cls.srv.close)

    def get(self, path):
        with urllib.request.urlopen(f"{self.srv.client.base}{path}") as r:
            return r.status, r.headers, r.read()

    def test_the_page_and_its_script_are_served_with_the_same_headers_as_the_other_pages(self):
        status, headers, body = self.get("/catalog")
        self.assertEqual(200, status)
        self.assertIn(b"Interview Lab", body)
        self.assertTrue(headers["Content-Type"].startswith("text/html"))
        _, other, _ = self.get("/history")
        for h in ("Content-Security-Policy", "X-Content-Type-Options", "Referrer-Policy", "X-Frame-Options"):
            self.assertEqual(other[h], headers[h], h)
        status, headers, body = self.get("/catalog.js")
        self.assertEqual(200, status)
        self.assertTrue(headers["Content-Type"].startswith("text/javascript"))
        self.assertIn(b"/api/progress", body)

    def test_only_the_catalog_files_are_new_and_an_unknown_page_is_still_not_found(self):
        self.assertEqual(404, self.srv.client.get("/catalog.html")[0])
        self.assertEqual(404, self.srv.client.get("/catalogs")[0])


class CatalogPageTest(unittest.TestCase):
    def test_both_languages_have_the_same_texts(self):
        es, en = keys_of(JS, "es"), keys_of(JS, "en")
        self.assertGreater(len(es), 30)
        self.assertEqual(sorted(es), sorted(en))
        self.assertEqual(len(es), len(set(es)), "a key is written twice")

    def test_every_text_the_page_asks_for_exists(self):
        known = set(keys_of(JS, "es")) | set(re.findall(r'data-t="([A-Za-z0-9]+)"', HTML))
        asked = set(re.findall(r"\bT\('([A-Za-z0-9]+)'\)", JS)) | set(re.findall(r'data-t="([A-Za-z0-9]+)"', HTML))
        for name in ("GROUP_KEY", "DIFF_KEY", "STATE_CHIP", "STATE_ROW", "SORT_KEY"):
            asked |= set(values_of(name))                                                      # T(GROUP_KEY[g]) and its kind: asked by a map
        self.assertEqual(set(), asked - set(keys_of(JS, "es")), "a text that the page asks for does not exist")
        self.assertTrue(set(re.findall(r'data-t="([A-Za-z0-9]+)"', HTML)) <= set(keys_of(JS, "es")) | known)

    def test_the_page_is_wired_like_the_other_pages(self):
        self.assertIn('<script src="/theme.js"></script>', HTML)
        self.assertIn('<link rel="stylesheet" href="/common.css">', HTML)
        self.assertIn('<script src="/common.js"></script>', HTML)
        self.assertIn('<script src="/catalog.js"></script>', HTML)
        self.assertIn("renderChrome('catalog'", JS)

    def test_the_navigation_and_the_practice_page_lead_to_it(self):
        self.assertIn("lk('navCatalog', '/catalog', 'navCatalog', 'catalog')", COMMON)
        self.assertIn("'navCatalog', 'navHistory']", COMMON)                                   # the label is set with the others
        for lang in ("es", "en"):
            start = COMMON.index(f"  {lang}: {{navHome")
            self.assertIn("navCatalog:", COMMON[start:start + 400], lang)
        self.assertIn('id="catLink" href="/catalog"', PRACTICE_HTML)
        self.assertIn("$('catLink').textContent = T('catalog');", PRACTICE_JS)
        self.assertEqual(2, len(re.findall(r"\bcatalog: '← Cat[aá]l", PRACTICE_JS)))          # both languages

    def test_the_page_only_reads_and_only_these_four_endpoints(self):
        code = code_only(JS)
        self.assertEqual({"/api/problems", "/api/progress", "/api/paths", "/api/daily"}, set(re.findall(r"api\('(/api/[a-z/]+)'", code)))
        self.assertNotRegex(code, r"\bpost\(|method\s*:\s*['\"](?:POST|PUT|PATCH|DELETE)")

    def test_what_comes_from_the_content_is_escaped(self):
        row = code_only(JS).split("function rowHtml")[1].split("function renderStates")[0]
        self.assertIn("${esc(p.title)}", row)
        self.assertIn('data-topic="${esc(t)}">${esc(t)}</button>', row)
        self.assertIn("encodeURIComponent(p.id)", row)
        self.assertNotRegex(row, r"\$\{p\.(?:title|id|domain)\}|\$\{t\}")
        self.assertIn("${esc(lr.p.title)}", code_only(JS))                                     # the title of the Continue button too

    def test_what_comes_from_the_address_is_compared_with_fixed_lists_and_never_drawn_as_html(self):
        code = code_only(JS)
        sane = code.split("function sane")[1].split("const words")[0]
        for check in ("GROUPS.includes(o.module)", "DIFFS.includes(o.difficulty)", "STATES.includes(o.state)", "SORTS.includes(o.sort)", ".slice(0, MAX_Q)", ".slice(0, MAX_TOPIC)"):
            self.assertIn(check, sane)
        self.assertIn("$('catQ').value = view.q;", code)                                         # the search text goes back into the box as a value
        self.assertNotRegex(code, r"\$\{\s*view\.(?:q|topic)\s*\}")                         # ...and is never interpolated into HTML (comparing it is fine)
        self.assertNotRegex(code, r"innerHTML\s*[+]?=\s*[^;`]*\bview\.(?:q|topic)\b")

    def test_the_view_is_in_the_address_and_remembered_only_as_a_convenience(self):
        code = code_only(JS)
        self.assertIn("history.replaceState(null, '', location.pathname +", code)
        self.assertIn("store('catalogView', view)", code)
        self.assertIn("q.toString() ? Object.fromEntries(q) : store('catalogView')", code)    # the address wins; the memory is for a visit with no query
        self.assertIn("catch (e) { /* the address is a convenience */ }", JS)                  # a browser that refuses it does not break the page

    def test_the_page_is_read_again_when_the_browser_brings_it_back_from_its_memory(self):
        code = code_only(JS)
        self.assertIn("addEventListener('pageshow'", code)
        self.assertIn("e.persisted", code)

    def test_a_failed_read_of_the_progress_is_said_and_never_hides_the_exercises(self):
        code = code_only(JS)
        self.assertIn("api('/api/progress').catch(() => null)", code)
        self.assertIn("PROG_OK ? '' : ", code)

    def test_the_exercise_row_is_one_link_with_buttons_above_it_and_no_control_inside_the_link(self):
        row = code_only(JS).split("function rowHtml")[1].split("function renderStates")[0]
        link = re.search(r"<a class=\"cat-title\".*?</a>", row, re.S).group(0)
        self.assertNotIn("<button", link)
        self.assertIn(".cat-title::after{content:\"\";position:absolute;inset:0", CSS)
        self.assertIn(".cat-tags .chip{position:relative;z-index:1", CSS)

    def test_the_styles_exist_and_do_not_reuse_names_of_other_parts(self):
        for cls in (".cat-sum", ".cat-bar", ".cat-ctl", ".cat-fields", ".cat-topics", ".cat-list", ".cat-row", ".cat-st.solved", ".cat-st.attempted", ".cat-st.new", ".cat-title", ".cat-meta",
                    ".cat-tags", ".cat-prog", ".cat-score"):
            self.assertIn(cls, CSS)
        for cls in (".cat-row", ".cat-list", ".cat-sum", ".cat-fields"):
            self.assertEqual(1, len(re.findall(rf"^{re.escape(cls)}\{{", CSS, re.M)), cls)
        for cls in re.findall(r'class="([a-z -]+)"', code_only(JS)):                          # a class of this page that another page already defines would restyle it
            first = cls.split()[0]
            if first.startswith("cat-"):
                self.assertIn("." + first, CSS, first)

    def test_the_order_of_the_suggested_sort_is_the_one_of_the_practice_pages_drop_down(self):
        self.assertIn("const GROUPS = ['coding', 'sql-lab', 'microservices-lab', 'containers-lab', 'other', 'mine'];", JS)
        order = re.search(r"const order = \[(.*?)\]\.filter", (ROOT / "web" / "index.js").read_text(encoding="utf-8")).group(1)
        self.assertEqual(["mCoding", "mSql", "mMicro", "mContainers", "mOther", "mine"], re.findall(r"'(\w+)'", order))


if __name__ == "__main__":
    unittest.main()
