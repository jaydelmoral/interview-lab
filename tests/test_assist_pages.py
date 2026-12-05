"""Spec 0008 on the page. There is no JavaScript engine here, so these checks read the sources: what is loaded and in which order, that the
providers are registered once and only for Java, that the preference is on by default and the old one is ignored, that both languages have
the new texts and that the page's limits are the server's. The behaviour itself is checked in a real browser (spec 0008, Verification)."""
import re
import unittest

from interview_lab.application.assist import MAX_FILES
from tests.helpers import ROOT, RunningServer

WEB = ROOT / "web"
ASSIST = (WEB / "assist.js").read_text(encoding="utf-8")
EDITOR = (WEB / "editor.js").read_text(encoding="utf-8")
WORKSPACE = (WEB / "workspace.js").read_text(encoding="utf-8")


def code_only(src):
    """The source without comments, so that a word in a comment cannot satisfy or break a check."""
    return re.sub(r"//[^\n]*|/\*.*?\*/", "", src, flags=re.S)


class AssistPageTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rs = RunningServer()
        cls.c = cls.rs.client

    @classmethod
    def tearDownClass(cls):
        cls.rs.close()

    def test_the_script_is_served_and_comes_before_the_editor_on_both_pages(self):
        st, js = self.c.get("/assist.js")
        self.assertEqual(200, st)
        self.assertIn(b"registerCompletionItemProvider", js)
        for page in ("/practice", "/exam"):
            body = self.c.get(page)[1]
            self.assertLess(body.index(b'src="/assist.js"'), body.index(b'src="/editor.js"'))
            self.assertLess(body.index(b'src="/editor.js"'), body.index(b'src="/workspace.js"'))

    def test_the_pages_load_the_script_before_the_editor_in_the_files_too(self):
        for page in ("index.html", "exam.html"):
            html = (WEB / page).read_text(encoding="utf-8")
            self.assertEqual(1, html.count('src="/assist.js"'), page)
            self.assertLess(html.index('src="/assist.js"'), html.index('src="/editor.js"'), page)

    def test_the_providers_are_registered_once_and_only_for_java(self):
        code = code_only(ASSIST)
        for call in ("registerCompletionItemProvider", "registerSignatureHelpProvider", "registerHoverProvider"):
            self.assertEqual(1, code.count(f"{call}('java'"), call)
            self.assertEqual(1, code.count(call), call)
        self.assertIn("if (registered) return;", code)
        self.assertIn("ctxOf.get(model)", code)                                   # a model that was not bound gets nothing

    def test_a_missing_service_or_a_failed_request_is_silent(self):
        code = code_only(ASSIST)
        self.assertIn("catch (e) { return null; }", code)                         # no error shown, no message in the console
        self.assertNotIn("console.", code)
        self.assertNotIn("alert(", code)
        self.assertIn("d.available === false) { off = true;", code)               # the service is off: stop asking
        self.assertIn("setTimeout(() => ac.abort(), 1500)", code)                 # ignored after 1.5 s
        self.assertIn("token.isCancellationRequested", code)                      # stale requests are not sent

    def test_the_preference_is_on_by_default_and_the_old_one_is_ignored(self):
        code = code_only(EDITOR)
        self.assertIn("assist: true", code)
        self.assertNotIn(".auto", code)                                           # `auto` was off by default and saved without being chosen
        self.assertNotIn(".auto", code_only(WORKSPACE).replace("'auto'", ""))
        self.assertIn("{[k]: v}", code)                                           # only the choice is stored over the defaults
        self.assertNotIn("setItem('editorPrefs', JSON.stringify(prefs", code)
        self.assertIn("const prefs = () => EditorKit.prefs();", WORKSPACE)        # one place reads them
        self.assertIn("setPref('assist', q('wsAutoChk').checked)", WORKSPACE)
        self.assertIn("q('wsAutoChk').checked = !!pf0.assist", WORKSPACE)

    def test_on_means_suggestions_but_never_inside_comments_or_strings_and_off_means_nothing(self):
        code = code_only(EDITOR)
        self.assertIn("quickSuggestions: on ? {other: 'on', comments: 'off', strings: 'off'} : false", code)
        self.assertIn("acceptSuggestionOnEnter: on ? 'smart' : 'off'", code)      # Enter accepts only when it changes what was typed
        self.assertIn("tabCompletion: on ? 'onlySnippets' : 'off'", code)         # Tab does not hijack indentation
        for opt in ("suggestOnTriggerCharacters: on", "wordBasedSuggestions: on ? 'currentDocument' : 'off'", "hover: {enabled: on}", "parameterHints: {enabled: on, cycle: true}"):
            self.assertIn(opt, code)

    def test_only_java_editors_are_bound_and_only_when_monaco_is_there(self):
        code = code_only(EDITOR)
        self.assertIn("opts.assist && langOf(language) === 'java' && typeof Assist !== 'undefined'", code)
        self.assertIn("!p.language || p.language === 'java' ? {", WORKSPACE)        # SQL, YAML and Dockerfile exercises send nothing to the server
        self.assertIn("EditorKit.attach(q('code'), p.language || 'java', {assist})", WORKSPACE)
        self.assertIn("q('wsAutoChk').disabled = true", WORKSPACE)                  # no Monaco: nothing to switch

    def test_the_page_stays_inside_the_servers_limits(self):
        self.assertIn(f"list.length > {MAX_FILES}", WORKSPACE)
        self.assertIn("f.text.length <= 45000", WORKSPACE)                          # the server takes 50 KB a file
        self.assertIn("> 90000", WORKSPACE)                                         # and about 100 KB a request
        self.assertIn("/^[A-Za-z_]\\w*\\.java$/", WORKSPACE)                        # the file names the server accepts

    def test_both_languages_have_the_new_texts(self):
        es, en = WORKSPACE.index("\n    es: {"), WORKSPACE.index("\n    en: {")
        for key in ("wsAutoNote", "wsAutoNoEditor"):
            self.assertEqual(1, WORKSPACE[es:en].count(key + ":"), f"{key} in es")
            self.assertEqual(1, WORKSPACE[en:].count(key + ":"), f"{key} in en")
        self.assertNotIn("Apagado por defecto", WORKSPACE)
        self.assertNotIn("Off by default", WORKSPACE)

    def test_a_kind_that_is_zero_is_not_taken_for_missing(self):
        """Monaco's CompletionItemKind.Method is 0: `kinds[x] || Text` showed every method as plain text (found in the real browser)."""
        code = code_only(ASSIST)
        self.assertIn("it.kind in kinds ? kinds[it.kind] : K.Text", code)
        self.assertNotIn("|| K.Text", code)

    def test_the_templates_are_valid_snippets_for_java(self):
        rows = re.findall(r"\['([a-z]+)', '((?:[^'\\]|\\.)*)', '(?:[^'\\]|\\.)*'\]", ASSIST)
        names = [r[0] for r in rows]
        for needed in ("sout", "fori", "foreach", "main"):
            self.assertIn(needed, names)
        self.assertEqual(len(names), len(set(names)))
        for name, body in rows:
            self.assertEqual(1, body.count("$0"), name)                              # one final cursor each

    # ---- spec 0009: errors underlined while typing, and the imports
    def test_the_underlines_wait_for_a_pause_ignore_what_was_only_loaded_and_never_show_stale_answers(self):
        code = code_only(ASSIST)
        self.assertIn("PAUSE_MS = 900", code)
        self.assertIn("OWNER = 'ilab-assist'", code)                                 # not the owner of the grader's own markers (Run)
        self.assertIn("if (e && e.isFlush)", code)                                   # a file that was loaded, switched to or reset is not typing
        self.assertIn("model.getVersionId() !== version", code)                      # an answer for older text is dropped
        self.assertIn("if (!d) return;", code)                                       # no answer: the underlines stay as they are
        self.assertIn("if (s.ac !== ac) return;", code)                              # a newer request took over
        self.assertIn("setModelMarkers(model, OWNER, [])", code)                     # and they go with the switch, a flush or a Run
        self.assertIn("op: 'diagnostics'", code)
        self.assertNotIn("console.", code)

    def test_the_quick_fix_is_registered_once_and_offered_only_for_the_text_that_was_analysed(self):
        code = code_only(ASSIST)
        self.assertEqual(1, code.count("registerCodeActionProvider('java'"))
        self.assertIn("s.version !== model.getVersionId()", code)                    # the offsets of the fix belong to that text
        self.assertIn("kind: 'quickfix'", code)
        self.assertIn("additionalTextEdits", code)                                   # the import comes with the suggestion
        self.assertIn("it.imp && it.edit", code)

    def test_the_switch_clears_the_underlines_and_a_run_replaces_them(self):
        editor = code_only(EDITOR)
        self.assertIn("Assist.sync(!!pf.assist)", editor)                            # off: gone at once; on: checked again
        self.assertIn("Assist.clear()", editor)                                      # the grader's markers of a Run win, until the next edit
        self.assertIn("lightbulb: {enabled: on ? 'onCode' : 'off'}", editor)
        self.assertIn("return {bind, wake, sync, clear};", code_only(ASSIST))        # what editor.js calls is exported

    def test_the_classes_the_grader_adds_reach_the_assist_and_the_notes_mention_the_errors(self):
        self.assertIn("(p.assist_files || [])", WORKSPACE)
        es, en = WORKSPACE.index("\n    es: {"), WORKSPACE.index("\n    en: {")
        self.assertIn("errores subrayados", WORKSPACE[es:en])
        self.assertIn("errors underlined", WORKSPACE[en:])


if __name__ == "__main__":
    unittest.main()
