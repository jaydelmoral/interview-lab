"""Spec 0018, D2, in a real browser: the Solution tab and the server keep the same rule. Locked until the first graded submission; if the server says *locked* when the page
thought it was open, the page shows the same note and no error; and a solution that arrives after the person moved on to another exercise is dropped, not written into the
workspace that has taken the place of the one it was for (both workspaces have a pane with the same id)."""
import json
import re

from tests.e2e.harness import BrowserCase

PID, OTHER = "001-seat-lookup", "002-first-non-repeating-char"
SUBMISSIONS = re.compile(r"/api/problems/[^/]+/submissions$")
SOLUTION = re.compile(r"/api/problems/[^/?]+/solution")
SAYS_ONE = json.dumps({"items": [], "total": 1})                       # what the list of submissions would say after one
LATE = {"approach": "LATE-APPROACH-MARKER", "complexity": "", "files": [], "review": "draft"}


class SolutionTabTest(BrowserCase):
    fresh = True

    def status_of_solution(self, pid):
        """What the server says, asked from the page (the same origin): [status, body]."""
        return self.js("async (id) => { const r = await fetch('/api/problems/' + id + '/solution'); return [r.status, await r.json()]; }", pid)

    def open_solution_tab(self, pid=PID):
        self.page.goto(f"{self.base}/practice?p={pid}")
        self.page.wait_for_selector("#wsSubmitBtn", timeout=30000)
        self.page.click('#wsLeftTabs button[data-t="solution"]')

    def the_list_says_there_is_a_submission(self):
        self.page.route(SUBMISSIONS, lambda route: route.fulfill(status=200, content_type="application/json", body=SAYS_ONE))

    def test_the_solution_is_locked_until_the_first_graded_submission_and_then_opens(self):
        self.open_solution_tab()
        self.until("document.querySelector('#wsPane').innerText.includes('🔒')", 10, "the unlock note")
        self.assertEqual(403, self.status_of_solution(PID)[0])
        self.page.click("#wsSubmitBtn")                                    # graded: the app keeps it
        self.page.wait_for_selector("#wsConBody .ws-verdict", timeout=60000)
        self.page.wait_for_selector("#wsSolAsk", timeout=10000)            # the tab itself opened: the intro and the button
        status, body = self.status_of_solution(PID)
        self.assertEqual(200, status)
        self.assertTrue(body["approach"] and body["files"])
        self.page.click("#wsSolAsk")
        self.page.click("#wsSolGo")
        self.page.wait_for_selector("#wsPane h4", timeout=10000)
        self.assertEqual(0, self.js("document.querySelectorAll('#wsPane .errtxt').length"))

    def test_a_locked_answer_shows_the_same_note_and_raises_no_error(self):
        """The page believes there is a submission (its list says so), the server knows there is none: the server wins, with the note and not with an error."""
        self.the_list_says_there_is_a_submission()
        self.open_solution_tab()
        self.page.click("#wsSolAsk")
        self.page.click("#wsSolGo")
        self.until("document.querySelector('#wsPane').innerText.includes('🔒')", 10, "the unlock note after the server said locked")
        self.assertEqual(0, self.js("document.querySelectorAll('#wsPane .errtxt').length"))
        self.assertEqual(0, self.js("document.querySelectorAll('#wsPane h4').length"))        # no solution was drawn

    def test_a_solution_that_arrives_after_the_person_moved_on_is_dropped(self):
        held = []
        self.the_list_says_there_is_a_submission()
        self.page.route(SOLUTION, lambda route: held.append(route))
        self.open_solution_tab()
        self.page.click("#wsSolAsk")
        self.page.click("#wsSolGo")
        end_wait = 0
        while not held and end_wait < 200:                                 # the request of the first exercise is on its way, and held
            self.page.wait_for_timeout(50)
            end_wait += 1
        self.assertEqual(1, len(held))
        self.page.select_option("#sel", OTHER)                             # the person moves on: another workspace, with a pane of the same id
        self.page.wait_for_selector("#wsSolAsk", timeout=30000)
        held[0].fulfill(status=200, content_type="application/json", body=json.dumps(LATE))
        self.js("new Promise(resolve => setTimeout(resolve, 300))")        # the page reports what a promise raised one turn later
        self.assertNotIn("LATE-APPROACH-MARKER", self.page.inner_text("#wsPane"))
        self.assertEqual([], self.page_errors)


if __name__ == "__main__":
    import unittest
    unittest.main()
