"""Real-browser tests (spec 0010, ADR-0032): the real server, with the real code assist and the real grader, a temporary home and a free port,
driven through Chromium with Playwright, with the app's own Content-Security-Policy in force (so an inline script or an eval in the page fails
here too). They are optional: without Playwright, Chromium, the editor (Monaco) or a JDK they are skipped, unless ILAB_E2E_REQUIRED=1 (what the
CI job sets), which turns a missing piece into a failure so that the job can never pass by running nothing."""
import os
import shutil
import tempfile
import threading
import time
import unittest
from pathlib import Path

from interview_lab.config import Settings
from interview_lab.web.app import compose, make_server
from tests.helpers import ROOT

try:
    from playwright.sync_api import sync_playwright
except ImportError:                                   # optional: pip install -r tests/e2e/requirements.txt
    sync_playwright = None

REQUIRED = os.environ.get("ILAB_E2E_REQUIRED") == "1"
FAILURES = ROOT / "e2e-failures"                      # a screenshot of every test that fails (git-ignored; the CI job uploads it)
WARM = {"op": "complete", "language": "java", "files": [{"name": "Solution.java", "text": "class Solution { }"}], "file": "Solution.java", "offset": 0}


def missing():
    if sync_playwright is None:
        return "Playwright is not installed (python3 -m pip install -r tests/e2e/requirements.txt, then python3 -m playwright install chromium)"
    if not (shutil.which("java") and shutil.which("javac")):
        return "needs a JDK (java and javac)"
    if not (ROOT / "web" / "vendor" / "monaco" / "vs" / "loader.js").is_file():
        return "needs the editor (python3 tools/fetch_monaco.py)"
    return ""


class App:
    """The real server (the real code assist and grader, a temporary home, a free port) in a thread of this process, with the helper JVM
    already up: a page that asks while it is still starting would be skipped by design. Also used by the screenshots of the README."""

    def __init__(self):
        self.home = Path(tempfile.mkdtemp(prefix="ilab-e2e-"))
        settings = Settings.from_env(ROOT, {"ILAB_HOME": str(self.home), "ILAB_PORT": "0", "ILAB_PACKS_DIR": str(self.home / "no-packs")})
        self.handlers = compose(settings)             # no fake: the grader runs the JVM and the assist is the real helper
        self.server = make_server(settings, self.handlers)
        self.base = f"http://127.0.0.1:{self.server.server_address[1]}"
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        self.handlers.assist.analyze(WARM)

    def close(self):
        self.server.shutdown()
        self.server.server_close()
        self.handlers.assist.port.close()
        shutil.rmtree(self.home, ignore_errors=True)


def poll(page, expression, timeout=10.0, what=""):
    """Waits until the expression is true in the page. evaluate() is not subject to the page's CSP (page.wait_for_function() is: it evals a
    string), so it is polled."""
    end = time.time() + timeout
    while time.time() < end:
        if page.evaluate(expression):
            return
        time.sleep(0.1)
    raise AssertionError(f"timed out after {timeout} s waiting for {what or expression}")


class BrowserCase(unittest.TestCase):
    """One server and one Chromium for the class; for each test a new browser context (so empty storage) and a page. A class whose tests
    depend on the data folder (what has been submitted) sets `fresh = True`: then every test gets a server of its own, with an empty home."""
    fresh = False

    @classmethod
    def setUpClass(cls):
        why = missing()
        if why:
            if REQUIRED:
                raise RuntimeError(why)
            raise unittest.SkipTest(why)
        if not cls.fresh:
            app = App()
            cls.addClassCleanup(app.close)
            cls.handlers, cls.base = app.handlers, app.base
        cls.pw = sync_playwright().start()
        cls.addClassCleanup(cls.pw.stop)
        try:
            cls.browser = cls.pw.chromium.launch()
        except Exception as e:                        # the browser binary is not there
            why = "Chromium is not installed (python3 -m playwright install chromium): " + str(e).strip().splitlines()[0]
            if REQUIRED:
                raise RuntimeError(why)
            raise unittest.SkipTest(why)
        cls.addClassCleanup(cls.browser.close)

    def setUp(self):
        if self.fresh:
            app = App()
            self.addCleanup(app.close)
            self.handlers, self.base = app.handlers, app.base
        self.context = self.browser.new_context(viewport={"width": 1400, "height": 900})
        self.addCleanup(self.context.close)
        self.page = self.context.new_page()
        self.page_errors = []
        self.page.on("pageerror", lambda e: self.page_errors.append(str(e)))      # an uncaught exception in the page is always a bug
        self.csp_errors = []
        self.page.on("console", lambda m: self.csp_errors.append(m.text) if m.type == "error" and "Content Security Policy" in m.text else None)
        self.addCleanup(self._screenshot_if_failed)                               # registered last, so it runs before the context closes

    def tearDown(self):
        self.assertEqual([], self.page_errors, "the page raised an exception")
        self.assertEqual([], self.csp_errors, "the page broke its Content-Security-Policy")

    def run(self, result=None):
        self._seen = result
        self._problems_before = self._problems()
        return super().run(result)

    def _problems(self):
        return len(getattr(self._seen, "failures", [])) + len(getattr(self._seen, "errors", []))

    def _screenshot_if_failed(self):
        if self._problems() <= self._problems_before:                             # this test added no failure or error to the result
            return
        try:
            FAILURES.mkdir(exist_ok=True)
            self.page.screenshot(path=str(FAILURES / (self.id().rsplit(".", 2)[-2] + "." + self.id().rsplit(".", 1)[-1] + ".png")))
        except Exception:
            pass                                                                  # a screenshot must never hide the real failure

    # ---- the page
    def js(self, expression, arg=None):
        return self.page.evaluate(expression, arg) if arg is not None else self.page.evaluate(expression)

    def until(self, expression, timeout=10.0, what=""):
        try:
            poll(self.page, expression, timeout, what)
        except AssertionError as e:
            raise AssertionError(f"{e}; markers: {self.markers()}") from None

    def open(self, problem="002-first-non-repeating-char"):
        self.page.goto(f"{self.base}/practice?p={problem}")
        self.until("!!(window.monaco && monaco.editor.getEditors().length > 0)", 30, "the editor")

    # ---- the editor
    def code(self):
        return self.js("monaco.editor.getEditors()[0].getValue()")

    def load(self, text):
        """A file that was loaded (Monaco's setValue): not typing."""
        self.js("(t) => { const ed = monaco.editor.getEditors()[0]; ed.setValue(t); ed.focus(); }", text)

    def edit(self, text=" "):
        """Text added at the end by an edit, as if it had been typed (a setValue would be a load)."""
        self.js("(t) => { const ed = monaco.editor.getEditors()[0], e = ed.getModel().getFullModelRange().getEndPosition(); "
                "ed.executeEdits('e2e', [{range: new monaco.Range(e.lineNumber, e.column, e.lineNumber, e.column), text: t}]); }", text)

    def put_cursor(self, line, column=None):
        """The cursor at the end of a line (or at a column of it), with the focus in the editor."""
        self.js("([l, c]) => { const ed = monaco.editor.getEditors()[0]; ed.setPosition({lineNumber: l, column: c || ed.getModel().getLineMaxColumn(l)}); ed.focus(); }", [line, column])

    def markers(self, owner="ilab-assist"):
        return self.js("(o) => { const m = monaco.editor.getEditors()[0].getModel(); return monaco.editor.getModelMarkers({}).filter(k => k.owner === o)"
                       ".map(k => ({line: k.startLineNumber, col: k.startColumn, text: m.getValueInRange(k), message: k.message})); }", owner)

    def wait_for_markers(self, count=None, owner="ilab-assist", timeout=8.0):
        """Until the editor has `count` markers of that owner (or any, when count is None)."""
        self.until(f"monaco.editor.getModelMarkers({{}}).filter(k => k.owner === '{owner}').length {'> 0' if count is None else f'=== {count}'}",
                   timeout, f"{count if count is not None else 'some'} markers of {owner}")

    def suggestions(self, timeout=10.0):
        """The rows of the suggestion list: [{text, icon}], once it is visible."""
        self.page.wait_for_selector(".suggest-widget.visible", timeout=timeout * 1000)
        return self.js("Array.from(document.querySelectorAll('.suggest-widget .monaco-list-row')).map(r => ({text: r.innerText.replace(/\\n/g, ' | '), "
                       "icon: (r.querySelector('.suggest-icon') || {}).className || ''}))")
