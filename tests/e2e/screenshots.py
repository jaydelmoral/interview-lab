"""Regenerates the editor screenshots of the README (docs/img/editor-*.png) from the real app, so that they are never out of date and need no
manual capture. A development tool, not a test; it needs what the browser tests need (see docs/INSTALL.md):

    python3 -m tests.e2e.screenshots
"""
import sys
import time

from tests.e2e.harness import ROOT, App, missing, poll, sync_playwright

OUT = ROOT / "docs" / "img"
VIEWPORT = {"width": 1400, "height": 900}


def editor(page, code):
    page.evaluate("(t) => { const ed = monaco.editor.getEditors()[0]; ed.setValue(t); ed.focus(); }", code)


def typed(page):
    """An edit at the end, as if typed: a loaded file is not checked."""
    page.evaluate("() => { const ed = monaco.editor.getEditors()[0], e = ed.getModel().getFullModelRange().getEndPosition(); "
                  "ed.executeEdits('shot', [{range: new monaco.Range(e.lineNumber, e.column, e.lineNumber, e.column), text: ' '}]); }")


def cursor(page, line, column):
    page.evaluate("([l, c]) => { const ed = monaco.editor.getEditors()[0]; ed.setPosition({lineNumber: l, column: c}); ed.focus(); }", [line, column])


def shoot(page, name):
    """The editor and what hangs from it (the hover, the list, the menu), without the rest of the page."""
    box = page.locator(".monaco-host").first.bounding_box()
    page.screenshot(path=str(OUT / name), clip={"x": box["x"] - 8, "y": box["y"] - 8, "width": box["width"] + 16, "height": min(box["height"], 330) + 16})
    print("wrote", (OUT / name).relative_to(ROOT))


def main():
    why = missing()
    if why:
        print(why, file=sys.stderr)
        return 1
    OUT.mkdir(exist_ok=True)
    app = App()
    try:
        with sync_playwright() as pw:
            browser = pw.chromium.launch()
            page = browser.new_context(viewport=VIEWPORT, color_scheme="dark").new_page()
            page.goto(f"{app.base}/practice?p=002-first-non-repeating-char")
            poll(page, "!!(window.monaco && monaco.editor.getEditors().length > 0)", 30, "the editor")

            # 1. an error underlined, with the compiler's message under the cursor
            editor(page, "import java.util.*;\n\nclass Solution {\n    // the first character that appears only once\n    public Optional<Character> firstUnique(String s) {\n"
                         "        Map<Character, Integer> seen = new HashMap<>();\n        for (char c : s.toCharArray()) seen.merge(c, 1, Integer::sum);\n"
                         "        int count = total;\n        return Optional.empty();\n    }\n}\n")
            typed(page)
            poll(page, "monaco.editor.getModelMarkers({}).some(k => k.owner === 'ilab-assist')", 10, "the underline")
            cursor(page, 8, 21)
            page.evaluate("monaco.editor.getEditors()[0].trigger('shot', 'editor.action.showHover', {})")
            page.wait_for_selector(".monaco-hover:not(.hidden)", timeout=8000)
            time.sleep(0.5)
            shoot(page, "editor-errors.png")

            # 2. the methods of the real type after a dot, with their types
            editor(page, "import java.util.*;\n\nclass Solution {\n    int total(List<String> names) {\n        names\n        return 0;\n    }\n}\n")
            cursor(page, 5, 14)
            page.keyboard.type(".")
            page.wait_for_selector(".suggest-widget.visible", timeout=10000)
            time.sleep(0.5)
            shoot(page, "editor-suggestions.png")
            page.keyboard.press("Escape")

            # 3. the quick fix that adds the import
            editor(page, "class Solution {\n    int total() {\n        List<String> names = new ArrayList<>();\n        return names.size();\n    }\n}\n")
            typed(page)
            poll(page, "monaco.editor.getModelMarkers({}).filter(k => k.owner === 'ilab-assist').length === 2", 10, "the underlines")
            cursor(page, 3, 12)
            page.evaluate("monaco.editor.getEditors()[0].trigger('shot', 'editor.action.quickFix', {})")
            page.wait_for_selector(".action-widget .monaco-list-row", timeout=8000)
            time.sleep(0.5)
            shoot(page, "editor-import.png")
            browser.close()
    finally:
        app.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
