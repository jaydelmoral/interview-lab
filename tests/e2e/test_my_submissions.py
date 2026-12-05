"""Spec 0012 in a real browser: the "My submissions" tab with a real grading, the code of a submission, loading it into the editor, and the solution
that unlocks after the first submission. The language of the page is not assumed: the texts are not asserted, the structure is."""
from tests.e2e.harness import ROOT, BrowserCase

PID = "002-first-non-repeating-char"


class MySubmissionsInTheBrowser(BrowserCase):
    fresh = True                                                                                       # what has been submitted is data: each test starts with none

    def reference(self):
        return (ROOT / "problems" / PID / "reference" / "Solution.java").read_text(encoding="utf-8")

    def test_nothing_submitted_the_tab_is_empty_and_the_solution_is_locked(self):
        self.open(PID)
        self.until("!!document.getElementById('wsT-mine')", 10, "the tab")
        self.page.click("#wsT-mine")
        self.page.wait_for_selector("#wsPane .ws-empty")
        self.assertEqual(0, self.page.locator(".ws-sub").count())
        self.assertIn("🔒", self.page.inner_text("#wsT-solution"))                                    # the tab says it is locked...
        self.page.click("#wsT-solution")
        self.page.wait_for_selector("#wsPane .ws-empty")
        self.assertIn("🔒", self.page.inner_text("#wsPane"))                                          # ...and the pane says why
        self.assertEqual(0, self.page.locator("#wsSolAsk").count())

    def test_a_submission_is_listed_with_its_result_its_code_and_it_unlocks_the_solution(self):
        self.open(PID)
        self.load(self.reference())
        self.page.click("#wsSubmitBtn")
        self.until("!!document.querySelector('#wsT-mine .ws-badge')", 90, "the graded submission to be listed")          # the real grader runs the JVM
        self.page.click("#wsT-mine")
        self.page.wait_for_selector(".ws-sub-head")
        self.assertEqual(1, self.page.locator(".ws-sub-head").count())
        self.assertEqual(1, self.page.locator(".ws-sub-st.ok").count())                                # the reference solution is accepted
        self.page.click(".ws-sub-head")
        self.page.wait_for_selector(".ws-sub-body pre code")
        self.assertIn("class Solution", self.page.inner_text(".ws-sub-body pre"))                      # its code, read-only
        self.assertEqual("true", self.page.get_attribute(".ws-sub-head", "aria-expanded"))              # the row is open

    def test_loading_a_submission_asks_first_and_puts_its_code_in_the_editor(self):
        self.open(PID)
        reference = self.reference()
        self.load(reference)
        self.page.click("#wsSubmitBtn")
        self.until("!!document.querySelector('#wsT-mine .ws-badge')", 90, "the graded submission to be listed")
        self.load("class Solution { /* something else, typed after the submission */ }")
        self.page.click("#wsT-mine")
        self.page.click(".ws-sub-head")
        self.page.wait_for_selector("[data-a=load]")
        self.page.click("[data-a=load]")
        self.page.wait_for_selector("[data-a=go]")                                                     # it asks before replacing what is in the editor
        self.assertIn("something else", self.code())                                                   # nothing has changed yet
        self.page.click("[data-a=no]")
        self.assertIn("something else", self.code())
        self.page.click("[data-a=load]")
        self.page.click("[data-a=go]")
        self.until("!monaco.editor.getEditors()[0].getValue().includes('something else')", 5, "the submission's code")
        self.assertEqual(reference.strip(), self.code().strip())

    def test_the_solution_opens_after_the_first_submission(self):
        self.open(PID)
        self.load(self.reference())
        self.page.click("#wsSubmitBtn")
        self.until("!!document.querySelector('#wsT-mine .ws-badge')", 90, "the graded submission to be listed")
        self.assertNotIn("🔒", self.page.inner_text("#wsT-solution"))
        self.page.click("#wsT-solution")
        self.page.wait_for_selector("#wsSolAsk")                                                       # the usual "show me the solution" step, no longer behind the lock


if __name__ == "__main__":
    import unittest
    unittest.main()
