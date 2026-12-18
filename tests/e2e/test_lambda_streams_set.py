"""Spec 0022 in a real browser: the ten exercises on lambdas and streams in the practice page. The page shows each statement and a template with nothing written, a Run on
the reference solution passes the sample test (the statement's examples) and records nothing, a Run on a template says what is missing, and a Submit of a reference is
graded by the six hidden tests and is recorded."""
import json
import urllib.request

from tests.e2e.harness import ROOT, BrowserCase

TITLES = {
    "030-number-check-factories": "Number Check Factories",
    "031-operator-table-with-lambdas": "Operator Table with Lambdas",
    "032-top-customer-by-successful-spend": "Top Customer by Successful Spend",
    "033-customer-spend-ranking": "Customer Spend Ranking",
    "034-longest-word-per-initial": "Longest Word per Initial",
    "035-first-repeated-word": "First Repeated Word",
    "036-top-k-frequent-characters": "Top-K Frequent Characters",
    "037-split-sensor-readings": "Split Sensor Readings",
    "038-composable-password-rules": "Composable Password Rules",
    "039-function-pipeline": "Function Pipeline",
}
SUBMITTED = ("031-operator-table-with-lambdas", "038-composable-password-rules")          # one with a map of lambdas, one that returns lambdas and combines them
TEMPLATES = ("030-number-check-factories", "032-top-customer-by-successful-spend", "039-function-pipeline")


class LambdasAndStreamsSetInTheBrowser(BrowserCase):
    fresh = True                                          # what is submitted is checked: every test gets a home of its own

    def get(self, path):
        with urllib.request.urlopen(self.base + path) as r:
            return json.loads(r.read())

    def rows(self):
        return self.js("Array.from(document.querySelectorAll('#wsConBody ul.tests li')).map(li => ({cls: li.className, text: li.innerText}))")

    def reference(self, pid):
        return (ROOT / "problems" / pid / "reference" / "Solution.java").read_text(encoding="utf-8")

    def english(self):
        self.page.add_init_script("try { localStorage.setItem('lang', JSON.stringify('en')); } catch (e) {}")

    def ready(self, pid):
        self.open(pid)
        self.page.wait_for_selector("#wsRunBtn", state="visible", timeout=20000)

    def run_once(self):
        self.page.click("#wsRunBtn")
        self.until("document.querySelectorAll('#wsConBody ul.tests li').length === 1", 60, "the sample test")
        self.until("!document.getElementById('wsRunBtn').disabled", 10, "the Run button free again")

    def test_the_page_shows_each_statement_and_a_template_with_nothing_written(self):
        self.english()
        for pid, title in TITLES.items():
            with self.subTest(pid):
                self.ready(pid)
                text = self.page.inner_text("#wsHost")
                self.assertIn(title, text)
                self.assertNotRegex(text.lower(), r"hackerrank|codesignal|codeinterview")           # the platform is the label of the lists, not part of the exercise
                template = self.code()
                self.assertIn("class Solution", template)
                self.assertIn("TODO", template)                                                     # nothing is written yet

    def test_run_on_the_reference_passes_the_sample_test_and_records_nothing(self):
        self.english()
        for pid in TITLES:
            with self.subTest(pid):
                self.ready(pid)
                self.load(self.reference(pid))
                self.run_once()
                self.assertEqual(["pass"], [r["cls"] for r in self.rows()])                         # the sample test only: the others stay hidden
                self.assertEqual(0, self.get(f"/api/problems/{pid}/submissions")["total"])          # a Run is not recorded

    def test_run_on_a_template_says_what_is_missing(self):
        self.english()
        for pid in TEMPLATES:
            with self.subTest(pid):
                self.ready(pid)
                self.run_once()
                rows = self.rows()
                self.assertEqual(["fail"], [r["cls"] for r in rows])
                self.assertRegex(rows[0]["text"], r"returned null|expected .* but got")             # it says what is missing, not a stack trace

    def test_a_submit_of_the_reference_passes_every_hidden_test_and_is_recorded(self):
        self.english()
        for pid in SUBMITTED:
            with self.subTest(pid):
                self.ready(pid)
                self.load(self.reference(pid))
                self.page.click("#wsSubmitBtn")
                self.page.wait_for_selector("#wsConBody .ws-verdict", timeout=60000)
                rows = self.rows()
                self.assertEqual(6, len(rows))                                                      # the six hidden tests
                self.assertEqual({"pass"}, {r["cls"] for r in rows}, rows)
                self.assertEqual(1, self.get(f"/api/problems/{pid}/submissions")["total"])          # a Submit is recorded


if __name__ == "__main__":
    import unittest
    unittest.main()
