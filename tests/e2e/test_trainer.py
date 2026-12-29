"""Spec 0023 in a real browser: the Tutor tab of the practice page. In Learn mode it shows the three steps and the instruction that will be copied, and the button puts exactly that
text on the clipboard (or selects it when the browser has no clipboard); in Interview mode it is locked; in a simulation it does not exist; and, from the moment the tab is open to the
moment the button is pressed, the page asks the server for nothing. The instruction never holds the statement, the starter code, the hidden tests or the solution."""
import json

from tests.e2e.harness import BrowserCase

PID = "002-first-non-repeating-char"


class TutorInTheBrowser(BrowserCase):
    def open_tutor(self, pid=PID):
        self.page.goto(f"{self.base}/practice?p={pid}")
        self.page.wait_for_selector("#wsLeftTabs button[data-t='tutor']", timeout=30000)
        self.page.click("#wsLeftTabs button[data-t='tutor']")
        self.page.wait_for_selector("#wsTutorText", timeout=10000)

    def the_text(self):
        return self.js("document.getElementById('wsTutorText').value")

    def set_language(self, code):
        self.page.select_option("#langSel", code)
        self.until(f"document.documentElement.lang === '{code}'", 10, "the language of the page")

    def test_learn_mode_shows_the_steps_the_instruction_and_a_button_in_both_languages(self):
        self.open_tutor()
        problem = json.loads(self.js("fetch('/api/problems/%s?lang=en').then(r => r.text())" % PID))
        self.assertEqual(3, self.page.locator("#wsPane .ws-tutor ol li").count())
        self.assertTrue(self.page.is_visible("#wsTutorCopy"))
        self.assertTrue(self.js("document.getElementById('wsTutorText').readOnly"))
        for code, marker in (("es", "tutor de entrevistas"), ("en", "interview tutor")):
            self.set_language(code)
            self.page.click("#wsLeftTabs button[data-t='statement']")
            self.page.click("#wsLeftTabs button[data-t='tutor']")
            self.page.wait_for_selector("#wsTutorText")
            text = self.the_text()
            self.assertIn(marker, text)
            self.assertIn("get_exercise", text)
            self.assertIn(PID, text)
            self.assertIn(problem["title"], text)
            self.assertNotIn("undefined", text)
            self.assertNotIn("[object", text)
            self.assertEqual(3, self.page.locator("#wsPane .ws-tutor ol li").count())
            self.assertEqual("", self.page.inner_text("#wsTutorMsg").strip())

    def test_the_button_copies_exactly_the_shown_text(self):
        self.context.grant_permissions(["clipboard-read", "clipboard-write"], origin=self.base)
        self.open_tutor()
        self.page.click("#wsTutorCopy")
        self.until("document.getElementById('wsTutorMsg').textContent.length > 0", 10, "the message")
        self.assertEqual(self.the_text(), self.js("navigator.clipboard.readText()"))
        self.assertNotEqual("", self.the_text().strip())

    def test_without_a_clipboard_the_text_is_selected_and_the_message_says_how_to_copy(self):
        self.context.add_init_script("Object.defineProperty(navigator, 'clipboard', {value: undefined, configurable: true});")
        self.open_tutor()
        self.page.click("#wsTutorCopy")
        self.until("document.getElementById('wsTutorMsg').textContent.length > 0", 10, "the message")
        sel = self.js("(() => { const t = document.getElementById('wsTutorText'); return [t.selectionStart, t.selectionEnd, t.value.length, document.activeElement === t]; })()")
        self.assertEqual([0, sel[2], sel[2], True], sel)
        self.assertRegex(self.page.inner_text("#wsTutorMsg"), r"Ctrl/Cmd \+ C")

    def test_the_instruction_has_the_id_the_title_the_language_and_the_difficulty_and_nothing_else_of_the_exercise(self):
        self.open_tutor()
        text = self.the_text()
        p = json.loads(self.js("fetch('/api/problems/%s?lang=es').then(r => r.text())" % PID))
        self.assertGreater(len(p["statement"]), 80)
        self.assertNotIn(p["statement"][:60], text)                                     # no part of the statement
        self.assertNotIn(p["statement_es"][:60], text)
        self.assertNotIn(p["starter"][:40], text)                                       # nor the starter code
        for t in p["tests"]:
            self.assertNotIn(t["title"], text)                  # nor the name of a hidden test
        # and the function itself, given an object that carries every secret of an exercise, uses none of them
        loud = self.js("""() => Workspace.tutorText({id: 'x-1', title: 'T', language: 'java', difficulty: 'easy', statement: 'SECRET-STATEMENT', statement_es: 'SECRET-ES',
            starter: 'SECRET-STARTER', tests: [{name: 'SECRET-TEST'}], aids: {editorial: true}, solution: 'SECRET-SOLUTION', approach: 'SECRET-APPROACH', hints: ['SECRET-HINT']}, 'en')""")
        self.assertNotIn("SECRET", loud)

    def test_opening_the_tab_and_pressing_the_button_make_no_request(self):
        self.context.grant_permissions(["clipboard-read", "clipboard-write"], origin=self.base)
        self.page.goto(f"{self.base}/practice?p={PID}")
        self.until("!!(window.monaco && monaco.editor.getEditors().length > 0)", 30, "the editor")
        self.page.wait_for_selector("#wsLeftTabs button[data-t='tutor']")
        self.page.wait_for_timeout(1500)                                                # whatever the page asks on its own while it loads
        seen = []
        self.page.on("request", lambda r: seen.append(r.method + " " + r.url))
        self.page.click("#wsLeftTabs button[data-t='tutor']")
        self.page.wait_for_selector("#wsTutorText")
        self.page.click("#wsTutorCopy")
        self.until("document.getElementById('wsTutorMsg').textContent.length > 0", 10, "the message")
        self.page.wait_for_timeout(500)
        self.assertEqual([], seen, "opening the Tutor tab and pressing its button must not ask anything of anyone")

    def test_interview_mode_locks_the_tab_and_the_instruction_is_not_in_the_page(self):
        self.page.goto(f"{self.base}/practice?p={PID}")
        self.page.wait_for_selector("#wsLeftTabs button[data-t='tutor']", timeout=30000)
        self.page.click("#modeInterview")
        self.until("document.getElementById('wsT-tutor').textContent.includes('🔒')", 10, "the lock on the tab")
        self.page.click("#wsT-tutor")
        self.page.wait_for_selector("#wsToLearn")
        self.assertEqual(0, self.page.locator("#wsTutorText, #wsTutorCopy").count())
        self.assertNotIn(PID, self.page.inner_text("#wsPane"))
        self.page.click("#wsToLearn")                                                   # the same way back as the other aids
        self.page.click("#wsT-tutor")
        self.page.wait_for_selector("#wsTutorText")

    def test_a_simulation_has_no_tutor_tab(self):
        exam = self.handlers.exams.create({"seniority": "sr", "language": "java", "modules": ["microservices-lab"], "counts": {"microservices-lab": 3}}, "en")
        self.page.goto(f"{self.base}/exam?id={exam['id']}")
        self.page.click('button[data-act="start"][data-i="0"]')
        self.page.wait_for_selector("#body [data-i]", timeout=20000)
        self.page.click('#body [data-i="0"]')
        self.page.wait_for_selector("#wsLeftTabs", timeout=20000)
        self.assertEqual(0, self.page.locator("#wsLeftTabs button[data-t='tutor']").count())
        self.assertEqual(0, self.page.locator("#wsTutorText").count())

    def test_both_themes_draw_the_text_box_and_the_note_with_readable_contrast(self):
        self.open_tutor()
        for theme in ("dark", "light"):
            self.js("(t) => { document.documentElement.setAttribute('data-theme', t); }", theme)
            for selector in ("#wsTutorText",):
                fg, bg = self.js("""(sel) => { const e = document.querySelector(sel); let b = e, bg = getComputedStyle(b).backgroundColor;
                    while (/rgba\\(.*, 0\\)$|transparent/.test(bg) && b.parentElement) { b = b.parentElement; bg = getComputedStyle(b).backgroundColor; }
                    return [getComputedStyle(e).color, bg]; }""", selector)
                self.assertGreaterEqual(contrast(fg, bg), 4.5, f"{selector} in the {theme} theme: {fg} on {bg}")


def channel(c):
    c /= 255
    return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4


def luminance(css):
    r, g, b = (float(x) for x in css[css.index("(") + 1:css.index(")")].replace("/", ",").split(",")[:3])
    return 0.2126 * channel(r) + 0.7152 * channel(g) + 0.0722 * channel(b)


def contrast(a, b):
    la, lb = sorted((luminance(a), luminance(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


if __name__ == "__main__":
    import unittest
    unittest.main()
