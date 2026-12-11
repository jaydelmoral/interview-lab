"""Spec 0005, amendment 2, in a real browser: an exercise of several files (the microservices lab) has both buttons, Run and Submit, in the practice page and
in a simulation. A Run executes the sample tests and counts for nothing; a Submit runs them all and counts."""
import json
import urllib.request

from tests.e2e.harness import BrowserCase

PID = "ms-002-circuit-breaker"
SAMPLES = ["closed", "opens", "halfopen_success"]
HIDDEN = ["A success resets the count", "A failed trial call opens the circuit again", "Invalid arguments are rejected"]     # titles of tests a Run never shows


class RunAndSubmitTest(BrowserCase):
    fresh = True                                          # what is submitted is checked: every test gets a home of its own

    def get(self, path):
        with urllib.request.urlopen(self.base + path) as r:
            return json.loads(r.read())

    def recorded(self):
        """What the app kept about this exercise: its graded submissions and the attempts of the history."""
        return self.get(f"/api/problems/{PID}/submissions")["total"], self.get("/api/progress")["attempted"]

    def rows(self):
        return self.js("Array.from(document.querySelectorAll('#wsConBody ul.tests li')).map(li => ({cls: li.className, text: li.innerText}))")

    def open_tab(self, name):
        self.page.click(f'#wsConTabs button[data-c="{name}"]')

    def both_buttons(self):
        """Run and Submit, in this order, both there and enabled (the Submit is the main one)."""
        self.page.wait_for_selector("#wsRunBtn", state="visible", timeout=20000)
        boxes = self.js("['wsRunBtn', 'wsSubmitBtn'].map(id => { const b = document.getElementById(id); const r = b.getBoundingClientRect();"
                        " return {id, x: r.x, w: r.width, h: r.height, off: b.disabled, main: b.classList.contains('primary')}; })")
        self.assertEqual(["wsRunBtn", "wsSubmitBtn"], [b["id"] for b in boxes])
        self.assertLess(boxes[0]["x"], boxes[1]["x"])
        self.assertTrue(all(b["w"] > 0 and b["h"] > 0 and not b["off"] for b in boxes), boxes)
        self.assertEqual([False, True], [b["main"] for b in boxes])

    def test_the_practice_page_has_run_and_submit_and_only_submit_counts(self):
        self.open(PID)
        self.both_buttons()
        self.assertEqual((0, 0), self.recorded())
        # Run: the scenarios of the statement, with the program's verdicts, and nothing is kept
        self.page.click("#wsRunBtn")
        self.until("document.querySelectorAll('#wsConBody ul.tests li').length === 3", 60, "the three sample tests")
        rows = self.rows()
        self.assertEqual(["pass", "fail", "fail"], [r["cls"] for r in rows])         # the starter passes the plain scenario and not the ones that need work
        text = " ".join(r["text"] for r in rows)
        self.assertIn("closed circuit passes calls through", text)
        for hidden in HIDDEN:
            self.assertNotIn(hidden, text)
        self.assertEqual((0, 0), self.recorded())
        self.until("!document.getElementById('wsRunBtn').disabled", 10, "the Run button free again")
        # Submit: every test, and now it is recorded
        self.page.click("#wsSubmitBtn")
        self.page.wait_for_selector("#wsConBody .ws-verdict", timeout=60000)
        self.assertEqual(6, len(self.rows()))
        self.assertEqual((1, 1), self.recorded())

    def test_a_simulation_has_run_and_submit_and_only_submit_counts(self):
        """The screen of the report that started this: a simulation of the microservices lab (its tabs say `Exercise N`, and `· 15%` once one is graded)."""
        exam = self.handlers.exams.create({"seniority": "sr", "language": "java", "modules": ["microservices-lab"], "counts": {"microservices-lab": 3}}, "en")
        ids = [i["id"] for i in self.get("/api/exams/" + exam["id"])["sections"][0]["items"]]
        index = ids.index(PID)
        tab = f'#body [data-i="{index}"]'
        self.page.goto(f"{self.base}/exam?id={exam['id']}")
        self.page.click('button[data-act="start"][data-i="0"]')
        self.page.wait_for_selector("#body [data-i]", timeout=20000)
        self.page.click(tab)
        self.both_buttons()
        self.assertNotRegex(self.page.inner_text(tab), r"%")
        # Run: the samples only, and the exercise has no grade
        self.page.click("#wsRunBtn")
        self.until("document.querySelectorAll('#wsConBody ul.tests li').length === 3", 60, "the three sample tests")
        self.assertEqual(["pass", "fail", "fail"], [r["cls"] for r in self.rows()])
        self.until("!document.getElementById('wsRunBtn').disabled", 10, "the Run button free again")
        self.assertNotRegex(self.page.inner_text(tab), r"%")
        # Submit: the whole exercise is graded and the tab shows its grade
        self.page.click("#wsSubmitBtn")
        self.page.wait_for_selector("#wsConBody .ws-verdict", timeout=60000)
        self.assertEqual(6, len(self.rows()))
        self.until(f"/· \\d+%/.test(document.querySelector('{tab}').textContent)", 10, "the grade in the tab")


if __name__ == "__main__":
    import unittest
    unittest.main()
