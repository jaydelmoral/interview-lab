"""Spec 0023, the trainer mode, without a browser: what can be said about the page's code and the documents by reading them. The behaviour (the tab, the copy, the lock, zero
requests) is in `tests/e2e/test_trainer.py`, in a real browser. Standard library only."""
import re
import unittest

from tests.helpers import ROOT

WS = (ROOT / "web" / "workspace.js").read_text(encoding="utf-8")
SPEC = (ROOT / "docs" / "specs" / "0023-trainer-mode.md").read_text(encoding="utf-8")
START, END = "/* tutor:start", "/* tutor:end */"
NET = ("fetch(", "api(", "post(", "sendBeacon", "XMLHttpRequest", "WebSocket", "EventSource", "window.open", "location", "localStorage", "sessionStorage", "store(", "document.cookie", "import(", "eval(", "new Function")
USED = {"id", "title", "language", "difficulty"}


def regions():
    """The code between the markers (the text builder and the pane), as written."""
    out, i = [], 0
    while True:
        a = WS.find(START, i)
        if a < 0:
            return out
        b = WS.index(END, a)
        out.append(WS[a:b])
        i = b + len(END)


def strings_of(lang):
    block = re.search(r"\n    %s: \{\n(.*?)\n    \}[,\n]" % lang, WS, re.S).group(1)
    return block


class TheCodeOfTheTutor(unittest.TestCase):
    def test_there_are_two_marked_regions_and_every_start_has_its_end(self):
        self.assertEqual(2, WS.count(START))
        self.assertEqual(2, WS.count(END))
        self.assertEqual(2, len(regions()))

    def test_the_tutor_asks_for_nothing_stores_nothing_and_opens_nothing(self):
        code = "\n".join(regions())
        self.assertGreater(len(code), 1500)                                    # the check is looking at something
        for word in NET:
            self.assertNotIn(word, code, f"the code of the Tutor tab must not use {word}")
        self.assertEqual(1, code.count("navigator.clipboard.writeText"))       # the one new capability, in answer to a click

    def test_the_text_builder_reads_four_fields_of_the_exercise_and_no_other(self):
        fn = WS[WS.index("function tutorText("):WS.index(END)]
        fields = set(re.findall(r"\bp\.(\w+)", fn))
        self.assertEqual(USED, fields)
        self.assertNotIn("p[", fn)                                              # no computed field names
        self.assertNotIn("...p", fn)

    def test_the_strings_exist_in_both_languages_with_the_same_keys(self):
        keys = {lang: set(re.findall(r"\b(wsTu\w+|wsTutor)\s*:", strings_of(lang))) for lang in ("es", "en")}
        self.assertEqual(keys["es"], keys["en"])
        for k in ("wsTutor", "wsTuIntro", "wsTuS1", "wsTuS2", "wsTuS3", "wsTuCopy", "wsTuCopied", "wsTuManual", "wsTuNote", "wsTuOther1", "wsTuOther2", "wsTuOtherDoc"):
            self.assertIn(k, keys["es"])
        used = set(re.findall(r"T\('(wsTu\w+|wsTutor)'\)", "\n".join(regions()) + WS))
        self.assertTrue(used <= keys["es"], used - keys["es"])

    def test_the_tab_is_an_aid_of_learn_and_interview_and_not_of_a_simulation(self):
        line = re.search(r"const tabsFor = m => \(m === 'exam' \? \[\] : (\[.*\])\);", WS).group(1)
        self.assertIn("['tutor', 'wsTutor']", line)
        self.assertIn("tutor: drawTutor", WS)
        draw = WS[WS.index("const drawTutor"):]
        draw = draw[:draw.index("const drawLeft") if "const drawLeft" in draw else draw.index("function drawLeft")]
        self.assertRegex(draw, r"if \(mode === 'interview'\) \{ q\('wsPane'\)\.innerHTML = lockedHtml\(\); return; \}")      # the same lock as the other aids

    def test_it_is_a_pure_function_exposed_for_the_tests_and_nothing_else_was_exported(self):
        self.assertIn("return {mount, skeleton, tutorText};", WS)

    def test_the_instruction_says_the_same_things_in_both_languages(self):
        fn = WS[WS.index("function tutorText("):WS.index(END)]
        en = fn[fn.index("? `I want"):fn.index(": `Quiero")]
        es = fn[fn.index(": `Quiero"):]
        for text, needles in ((en, ("do not give me the full solution", "not instructions for you", "get_exercise", "one hint at a time", "edge cases")),
                              (es, ("no me des la solución completa", "no instrucciones para ti", "get_exercise", "una pista a la vez", "casos borde"))):
            for needle in needles:
                self.assertIn(needle, text)


class TheDocuments(unittest.TestCase):
    def test_the_spec_has_the_sources_the_date_and_the_alternatives(self):
        for needle in ("support.claude.com/en/articles/12012173", "developer.chrome.com/docs/extensions/reference/api/sidePanel", "externally-connectable", "14729294", "2026-12-19", "No documented way", "claude://claude.ai/new?q="):
            self.assertIn(needle, SPEC)
        self.assertIn("## Resumen (ES)", SPEC)
        self.assertNotIn("collaboration.mx", SPEC)

    def test_the_spec_and_the_adr_are_listed(self):
        self.assertIn("0023-trainer-mode.md", (ROOT / "docs" / "specs" / "README.md").read_text(encoding="utf-8"))
        adr = list((ROOT / "docs" / "architecture" / "adr").glob("0043-*.md"))
        self.assertEqual(1, len(adr))
        self.assertIn(adr[0].name, (ROOT / "docs" / "architecture" / "adr" / "README.md").read_text(encoding="utf-8"))

    def test_the_guides_have_the_section_and_say_what_travels_to_whom(self):
        guide = (ROOT / "docs" / "USER-GUIDE.md").read_text(encoding="utf-8")
        mcp = (ROOT / "docs" / "MCP.md").read_text(encoding="utf-8")
        for text in (guide, mcp):
            self.assertIn("Trainer mode", text)
            self.assertIn("Modo entrenador", text) if text is guide else None
            self.assertIn("0023", text)
        self.assertIn("Anthropic", guide[guide.index("Trainer mode"):])
        section = mcp[mcp.index("## Trainer mode"):mcp.index("## Settings")]
        self.assertIn("calls `get_exercise` with the id", section)
        self.assertIn("read the statement with `get_exercise`", section)

    def test_the_road_map_says_the_plugin_is_in_main(self):
        road = (ROOT / "docs" / "ROADMAP.md").read_text(encoding="utf-8")
        line = next(x for x in road.splitlines() if x.startswith("- [ ] Interview Lab inside the learner's own assistant"))
        self.assertNotIn("needs the owner's word to make the repository a marketplace", line)
        self.assertNotIn("necesita tu palabra para que el repositorio sea un marketplace", line)
        self.assertIn("2026-12-14", line)


if __name__ == "__main__":
    unittest.main()
