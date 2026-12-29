"""Spec 0012 on the page. There is no JavaScript engine in this suite, so these checks read the source: both languages have every new text, the tab
does not exist in a simulation, the code of a submission is shown as text, the solution is gated by the list, and the CSS is there. What the
page does is checked in a real browser (tests/e2e/test_my_submissions.py)."""
import re
import unittest

from tests.helpers import ROOT

WORKSPACE = (ROOT / "web" / "workspace.js").read_text(encoding="utf-8")
CSS = (ROOT / "web" / "common.css").read_text(encoding="utf-8")
KEYS = ("wsMine", "wsMineNone", "wsMineIntro", "wsMineMore", "wsStAccepted", "wsStPartial", "wsStFailed", "wsStError", "wsStNone", "wsMineLoad",
        "wsMineLoadSure", "wsMineLoaded", "wsMineNoLoad", "wsMineCopy", "wsMineCopied", "wsSolNeedsSubmit")


def code_only(src):
    return re.sub(r"/\*.*?\*/|(?<![:'\"`])//[^\n]*", "", src, flags=re.S)


class MySubmissionsPageTest(unittest.TestCase):
    def test_both_languages_have_every_new_text(self):
        es, en = WORKSPACE.index("\n    es: {"), WORKSPACE.index("\n    en: {")
        for key in KEYS:
            self.assertEqual(1, len(re.findall(rf"\b{key}:", WORKSPACE[es:en])), f"{key} in es")
            self.assertEqual(1, len(re.findall(rf"\b{key}:", WORKSPACE[en:])), f"{key} in en")

    def test_the_tab_is_not_in_a_simulation_and_is_not_an_aid_that_interview_mode_locks(self):
        code = code_only(WORKSPACE)
        self.assertIn("m === 'exam' ? [] : [['theory', 'wsTheory'], ['hints', 'wsHints'], ['solution', 'wsSolution'], ['mine', 'wsMine'], ['tutor', 'wsTutor']]", code)
        self.assertIn("id !== 'statement' && id !== 'mine'", code)                       # the person's own history is not locked by the interview mode
        self.assertIn("setMode(m){ mode = m; aidTabs.length = 0; aidTabs.push(...tabsFor(mode));", code)
        self.assertIn("if (mode !== 'exam') loadSubs();", code)                          # nothing is asked of the server in a simulation

    def test_the_code_of_a_submission_is_shown_as_text(self):
        code = code_only(WORKSPACE)
        self.assertIn("<pre class=\"ws-src\"><code>${esc(s.code)}</code></pre>", code)
        self.assertNotRegex(code, r"innerHTML\s*=\s*s\.code")
        self.assertIn("<span>${esc(e.at)}</span>", code)                                 # the time with its seconds: three submissions in a minute differ

    def test_the_solution_waits_for_the_first_submission_but_a_failed_request_never_locks_it(self):
        code = code_only(WORKSPACE)
        self.assertIn("if (subs.total === 0 && !subs.error)", code)
        self.assertIn("subs = {items: [], total: 0, error: true}", code)                 # unknown is not none
        self.assertIn("/submissions`", code)
        self.assertIn("/submissions/${encodeURIComponent(id)}`", code)

    def test_loading_a_submission_into_the_editor_asks_first_and_only_for_what_can_be_loaded(self):
        code = code_only(WORKSPACE)
        self.assertIn("wsMineLoadSure", code)
        self.assertIn("!s.loadable", code)
        self.assertIn("q('code').value = s.code; persist(); markErrors(null);", code)

    def test_a_new_submission_refreshes_the_list(self):
        code = code_only(WORKSPACE)
        self.assertRegex(code, r"if \(o\.onSubmitted\) o\.onSubmitted\(r\);\s+if \(mode !== 'exam'\) loadSubs\(\);")

    def test_the_styles_exist(self):
        for cls in (".ws-subs", ".ws-sub-head", ".ws-sub-body", ".ws-sub-st.ok", ".ws-sub-st.bad", ".ws-sub-st.warn"):
            self.assertIn(cls, CSS)

    def test_the_new_classes_do_not_reuse_one_that_the_console_already_has(self):
        """`ws-st` is the status of a test case in the console's result: the first version of the tab used it and restyled the console."""
        self.assertEqual(1, len(re.findall(r"^\.ws-st\{", CSS, re.M)))                          # the console's, defined once and not redefined
        chip = code_only(WORKSPACE).split("const subChip")[1].split("const drawMine")[0]
        self.assertIn("ws-sub-st", chip)
        self.assertNotIn('class="ws-st ', chip)


if __name__ == "__main__":
    unittest.main()
