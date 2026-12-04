"""Spec 0006, the pages: the exam page hands over to assessment.js, the texts exist in both languages, and the page never runs inline code
(the content security policy forbids it). The behaviour of the screens was checked in a real browser (see the spec's Result)."""
import re
import unittest

from tests.helpers import ROOT, RunningServer
from tests.test_content import _strings

def _skip_string(s, i):
    """Index just after the JavaScript string or template literal that starts at s[i]."""
    q = s[i]
    i += 1
    while s[i] != q:
        if s[i] == "\\":
            i += 2
            continue
        if q == "`" and s.startswith("${", i):
            i += 2
            depth = 1
            while depth:
                if s[i] in "'\"`":
                    i = _skip_string(s, i)
                    continue
                depth += {"{": 1, "}": -1}.get(s[i], 0)
                i += 1
            continue
        i += 1
    return i + 1


def top_keys(src, lang):
    """The keys of one language of an addStrings() block, read properly (strings, templates and nesting are skipped), in order."""
    start = src.index(f"\n  {lang}: {{") + len(f"\n  {lang}: {{")
    i, depth, keys, prev = start, 1, [], "{"
    while depth:
        c = src[i]
        if c in "'\"`":
            i, prev = _skip_string(src, i), "s"
            continue
        if c in "{[(":
            depth += 1
        elif c in "}])":
            depth -= 1
        elif depth == 1 and (c.isalpha() or c == "_") and prev in "{,":
            name = re.match(r"[A-Za-z_][A-Za-z0-9_]*", src[i:]).group(0)
            j = i + len(name)
            while src[j].isspace():
                j += 1
            if src[j] == ":":
                keys.append(name)
            i, prev = j, "k"
            continue
        if not c.isspace():
            prev = c
        i += 1
    return keys


JS = (ROOT / "web" / "assessment.js").read_text(encoding="utf-8")
COMMON_JS = (ROOT / "web" / "common.js").read_text(encoding="utf-8")
HISTORY_JS = (ROOT / "web" / "history.js").read_text(encoding="utf-8")
EXAM_JS = (ROOT / "web" / "exam.js").read_text(encoding="utf-8")
LANDING_JS = (ROOT / "web" / "landing.js").read_text(encoding="utf-8")


class AssessmentPagesTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.srv = RunningServer()
        cls.c = cls.srv.client

    @classmethod
    def tearDownClass(cls):
        cls.srv.close()

    def test_the_exam_page_loads_the_assessment_script_before_the_exam_script_and_it_is_served(self):
        st, body = self.c.get("/exam?id=20260101-000000-abcd")
        self.assertEqual(200, st)
        self.assertLess(body.index(b'src="/assessment.js"'), body.index(b'src="/exam.js"'))    # exam.js hands over to it, so it must exist by then
        self.assertGreater(body.index(b'src="/assessment.js"'), body.index(b'src="/workspace.js"'))
        st, js = self.c.get("/assessment.js")
        self.assertEqual(200, st)
        self.assertIn(b"const Assessment", js)

    def test_the_landing_page_has_the_builder_and_a_regular_exam_does_not_depend_on_it(self):
        st, body = self.c.get("/")
        self.assertEqual(200, st)
        for ident in (b'id="assess"', b'id="aTasks"', b'id="aProfile"', b'id="aMinutes"', b'id="aCreate"'):
            self.assertIn(ident, body)
        exam_js = (ROOT / "web" / "exam.js").read_text(encoding="utf-8")
        self.assertEqual(1, len([line for line in exam_js.splitlines() if "Assessment." in line]), "exam.js touches the assessment in exactly one line: the hand-over")
        self.assertIn("if (Assessment.is(EXAM)) return Assessment.start(", exam_js)

    def test_both_languages_have_the_same_texts(self):
        for name, src in (("assessment.js", JS), ("history.js", HISTORY_JS), ("exam.js", EXAM_JS)):
            with self.subTest(name):
                es, en = top_keys(src, "es"), top_keys(src, "en")
                self.assertEqual(sorted(es), sorted(en))
                self.assertEqual(len(es), len(set(es)), "a key defined twice in one language")
                self.assertGreater(len(es), 10)

    def test_every_text_the_script_asks_for_exists_in_both_languages(self):
        asked = set(re.findall(r"T\('([A-Za-z0-9_]+)'\)", JS))
        asked |= {f"asTier{n}" for n in (1, 2, 3, 4)} | {f"asPr_{p}" for p in ("rising", "easy", "medium", "hard")} | {f"asHow{n}" for n in range(7)} | {"asWarn10", "asWarn5"}
        asked |= {k for pair in re.findall(r"\['(cat[A-Za-z]+)', '(tip[A-Za-z]+)'\]", JS) for k in pair}
        for lang in ("es", "en"):
            with self.subTest(lang):
                known = set(top_keys(JS, lang)) | _strings(COMMON_JS, lang)
                self.assertEqual(set(), asked - known)
        asked_exam = set(re.findall(r"T\('([A-Za-z0-9_]+)'\)", EXAM_JS)) | {"stTime", "stClosed"}     # the last two are chosen with a condition
        for lang in ("es", "en"):                                   # the section menu and the rest of the exam page
            known = set(top_keys(EXAM_JS, lang)) | _strings(COMMON_JS, lang)
            self.assertEqual(set(), asked_exam - known, lang)
        for lang in ("es", "en"):                                   # the landing builder
            known = _strings(LANDING_JS, lang) | _strings(COMMON_JS, lang)
            asked_landing = set(re.findall(r"T\('(a[A-Z][A-Za-z0-9]*)'\)", LANDING_JS)) | {"c5t", "c5p"}
            self.assertEqual(set(), asked_landing - known, lang)

    def test_nothing_runs_inline_and_every_dynamic_text_is_escaped(self):
        self.assertNotRegex(JS, r"\son[a-z]+=\"", "inline event handlers are forbidden by the content security policy")
        self.assertNotIn("eval(", JS)
        # what comes from a problem file or from the server never reaches the markup without esc()
        for raw in ("${t.title}", "${X.title}", "${w.label}", "${w.tip}", "${e.message}", "${a.profile}", "${t.id}"):
            self.assertNotIn(raw, JS, raw)


if __name__ == "__main__":
    unittest.main()
