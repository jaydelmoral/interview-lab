"""Spec 0021 in a real browser: the exercise *Raffle Ticket Rules* in the practice page. The page shows its statement and the template, a Run on the template says what is
missing, a Run on the reference solution passes the sample test and records nothing, and a Submit of it is graded by every hidden test and is recorded."""
import json
import urllib.request

from tests.e2e.harness import ROOT, BrowserCase

PID = "029-raffle-ticket-rules"


class RaffleTicketRulesInTheBrowser(BrowserCase):
    fresh = True                                          # what is submitted is checked: every test gets a home of its own

    def get(self, path):
        with urllib.request.urlopen(self.base + path) as r:
            return json.loads(r.read())

    def rows(self):
        return self.js("Array.from(document.querySelectorAll('#wsConBody ul.tests li')).map(li => ({cls: li.className, text: li.innerText}))")

    def reference(self):
        return (ROOT / "problems" / PID / "reference" / "Solution.java").read_text(encoding="utf-8")

    def english(self):
        self.page.add_init_script("try { localStorage.setItem('lang', JSON.stringify('en')); } catch (e) {}")

    def run_once(self):
        self.page.click("#wsRunBtn")
        self.until("document.querySelectorAll('#wsConBody ul.tests li').length === 1", 60, "the sample test")
        self.until("!document.getElementById('wsRunBtn').disabled", 10, "the Run button free again")

    def test_the_page_shows_the_statement_and_the_template_and_both_buttons(self):
        self.english()
        self.open(PID)
        self.page.wait_for_selector("#wsRunBtn", state="visible", timeout=20000)
        text = self.page.inner_text("#wsHost")
        for word in ("Raffle Ticket Rules", "oddRule()", "primeRule()", "palindromeRule()"):
            self.assertIn(word, text)
        self.assertNotIn("hackerrank", text.lower())                                    # the platform is the label of the lists, not part of the exercise
        template = self.code()
        self.assertIn("interface TicketRule", template)                                 # the interface is given
        self.assertEqual(3, template.count("return null;"))                             # and nothing is written yet

    def test_run_on_the_template_says_what_is_missing(self):
        self.english()
        self.open(PID)
        self.page.wait_for_selector("#wsRunBtn", state="visible", timeout=20000)
        self.run_once()
        rows = self.rows()
        self.assertEqual(["fail"], [r["cls"] for r in rows])
        self.assertIn("returned null", rows[0]["text"])                                 # it says that a lambda is missing, not a stack trace
        self.assertEqual(0, self.get(f"/api/problems/{PID}/submissions")["total"])      # a Run is not recorded

    def test_the_reference_solution_passes_the_run_and_a_submit_passes_every_hidden_test(self):
        self.english()
        self.open(PID)
        self.page.wait_for_selector("#wsRunBtn", state="visible", timeout=20000)
        self.load(self.reference())
        self.run_once()
        self.assertEqual(["pass"], [r["cls"] for r in self.rows()])                     # the sample test only: the others stay hidden
        self.assertEqual(0, self.get(f"/api/problems/{PID}/submissions")["total"])
        self.page.click("#wsSubmitBtn")
        self.page.wait_for_selector("#wsConBody .ws-verdict", timeout=60000)
        rows = self.rows()
        self.assertEqual(7, len(rows))                                                  # the seven hidden tests
        self.assertEqual({"pass"}, {r["cls"] for r in rows}, rows)
        self.assertEqual(1, self.get(f"/api/problems/{PID}/submissions")["total"])      # a Submit is recorded


if __name__ == "__main__":
    import unittest
    unittest.main()
