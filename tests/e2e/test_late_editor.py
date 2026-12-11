"""An editor that arrives late must not break the page. Monaco is a big download: the practice page mounts its workspace at once, with a plain textarea, and the editor takes the
textarea's place when it comes. If the person has moved on by then (another exercise, another language), the workspace the editor was for is gone and, until the next one is on the
page, there is no textarea at all: the late editor has to be dropped quietly. The CI found it once, on a slower machine than this one: the language was changed while the editor was
still on its way and the old workspace reached for an element the page no longer had ("Cannot read properties of null (reading 'style')"). Here the editor and the next exercise are
held back by hand, so the moment is always the same and the test does not depend on how fast the machine is."""
import json
import re
import time
import urllib.request

from tests.e2e.harness import BrowserCase, poll

FIRST, SECOND = "002-first-non-repeating-char", "026-command-history-expansion"
ONE_EXERCISE = re.compile(r"/api/problems/[^/?]+\?lang=")              # the request for one exercise (not the list, not its hints)


class AnEditorThatArrivesLate(BrowserCase):
    def until(self, expression, timeout=10.0, what=""):
        poll(self.page, expression, timeout, what)                      # the harness' message adds the editor's markers: here the editor is not there, on purpose

    def starter(self, problem):
        with urllib.request.urlopen(f"{self.base}/api/problems/{problem}?lang=en") as r:
            return json.load(r)["starter"]

    def wait_for(self, condition, what, timeout=20.0):
        end = time.time() + timeout
        while time.time() < end:
            if condition():
                return
            self.page.wait_for_timeout(50)                              # lets the requests of the page reach their handlers
        raise AssertionError(f"timed out after {timeout} s waiting for {what}")

    def the_editor_comes_after_the_person_moved_on(self, problem, move_on):
        """Opens `problem` with the editor held back, moves on (`move_on()`) and, while the page shows its skeleton, lets the editor arrive. Then lets the next exercise in."""
        editor, exercise = [], []
        self.page.route("**/vendor/monaco/vs/loader.js", lambda route: editor.append(route))
        self.page.goto(f"{self.base}/practice?p={problem}", wait_until="domcontentloaded")
        self.until("!!document.querySelector('#code') && !!document.querySelector('#wsSubmitBtn')", 30, "the first workspace, with its plain textarea")
        self.wait_for(lambda: len(editor) == 1, "the request for the editor")
        self.page.route(ONE_EXERCISE, lambda route: exercise.append(route))     # from here on the page is not given another exercise until the test says so
        move_on()
        self.until("!document.querySelector('#code') && !!document.querySelector('.ws-skel')", 10, "the skeleton where the workspace was")
        self.wait_for(lambda: len(exercise) == 1, "the request for the next exercise")
        editor[0].continue_()                                           # the editor arrives: the workspace it was for is gone and the next one is not here yet
        self.assertTrue(self.js("EditorKit.available()"))               # it has settled: the loader is done and so is everything that was waiting for it
        self.js("new Promise(resolve => setTimeout(resolve, 100))")     # the page reports the exception of a promise one turn later than the exception itself
        self.assertEqual([], self.page_errors, "the editor that came late raised an exception")
        exercise[0].continue_()
        self.until("!!document.querySelector('#code')", 30, "the next workspace")
        self.until("!!(window.monaco && monaco.editor.getEditors().length > 0)", 30, "the editor of the next workspace")
        self.assertEqual(1, self.js("monaco.editor.getEditors().length"))

    def test_picking_another_exercise_while_the_editor_is_on_its_way(self):
        self.the_editor_comes_after_the_person_moved_on(FIRST, lambda: self.page.select_option("#sel", SECOND))
        self.assertEqual(SECOND, self.page.input_value("#sel"))
        self.assertEqual(self.starter(SECOND), self.js("monaco.editor.getEditors()[0].getValue()"))        # the next exercise has an editor of its own, with its own code

    def test_changing_the_language_while_the_editor_is_on_its_way(self):
        """What the CI did: the page draws the list again and loads the same exercise in the other language."""
        self.the_editor_comes_after_the_person_moved_on(
            FIRST, lambda: self.page.select_option("#langSel", "en" if self.page.input_value("#langSel") == "es" else "es"))
        self.assertEqual(FIRST, self.page.input_value("#sel"))
        self.assertEqual(self.starter(FIRST), self.js("monaco.editor.getEditors()[0].getValue()"))
