"""Spec 0010: what was only ever checked by hand in a real browser (specs 0008 and 0009), checked by a machine. The editor of the practice page,
with the real helper behind it: suggestions, the underlines, the quick fix, the imports, the checkbox, a Run, and the classes the grader adds."""
import time

from tests.e2e.harness import BrowserCase

OK = "import java.util.*;\n\nclass Solution {\n    public Optional<Character> firstUnique(String s) {\n        return Optional.empty();\n    }\n}\n"
BAD = OK.replace("return Optional.empty();", "int x = y;\n        return Optional.empty();")          # `y` is on line 5
PAUSE = 1.7                                                                                      # a little longer than the pause before a check (0.9 s)


class EditorAssistInTheBrowser(BrowserCase):
    def test_an_exercise_opens_with_the_assist_on_and_nothing_underlined(self):
        self.open()
        self.assertEqual([], self.markers())
        self.assertTrue(self.page.is_checked("#wsAutoChk"))
        self.assertIsNone(self.js("localStorage.getItem('editorPrefs')"))                       # only a choice is ever stored, never a default

    def test_loading_a_file_is_not_typing(self):
        self.open()
        self.load(BAD)
        time.sleep(PAUSE)
        self.assertEqual([], self.markers())                                                     # opened, switched to or reset: nothing until the next edit
        self.edit()
        self.wait_for_markers(1)

    def test_an_error_is_underlined_with_the_compilers_message_and_goes_when_it_is_fixed(self):
        self.open()
        self.load(BAD)
        self.edit()
        self.wait_for_markers(1)
        [m] = self.markers()
        self.assertEqual((5, "y"), (m["line"], m["text"]))
        self.assertTrue(m["message"].startswith("cannot find symbol"), m["message"])
        self.assertIn("variable y", m["message"])
        self.js("() => { const ed = monaco.editor.getEditors()[0], k = monaco.editor.getModelMarkers({})[0]; ed.executeEdits('e2e', [{range: k, text: '1'}]); }")
        self.wait_for_markers(0)

    def test_a_dot_suggests_the_methods_with_their_types_and_they_are_shown_as_methods(self):
        self.open()
        self.load("import java.util.*;\nclass Solution {\n void f(List<String> xs) {\n  xs\n }\n}")
        self.put_cursor(4)
        self.page.keyboard.type(".")
        rows = self.suggestions()
        self.assertTrue(rows[0]["text"].startswith("add"), rows[:3])
        self.assertIn("(String)", rows[0]["text"])                                               # the generics are filled in
        for row in rows[:5]:
            self.assertIn("codicon-symbol-method", row["icon"], row)                             # Monaco's kind Method is 0: it was once shown as plain text

    def test_a_class_that_is_not_imported_is_offered_with_its_package_and_enter_adds_the_import(self):
        self.open()
        self.load("import java.util.Map;\n\nclass Solution {\n void f() {\n  Object z = new \n }\n}")
        self.put_cursor(5)
        self.page.keyboard.type("ArrayL")
        rows = self.suggestions()
        self.assertTrue(rows[0]["text"].startswith("ArrayList") and "java.util" in rows[0]["text"], rows[:3])
        self.page.keyboard.press("Enter")
        self.until("monaco.editor.getEditors()[0].getValue().startsWith('import java.util.ArrayList;')", 5, "the import to be added")
        self.assertEqual(["import java.util.ArrayList;", "import java.util.Map;"], self.code().splitlines()[:2])        # alphabetical place
        self.assertIn("new ArrayList", self.code())

    def quick_fix(self):
        self.js("monaco.editor.getEditors()[0].trigger('e2e', 'editor.action.quickFix', {})")
        self.page.wait_for_selector(".action-widget .monaco-list-row", timeout=8000)
        return self.js("Array.from(document.querySelectorAll('.action-widget .monaco-list-row')).map(r => r.innerText.trim().split('\\n')[0])"
                       ".filter(t => t !== 'Quick Fix')")                                            # the group's header is a row too

    def test_the_quick_fix_adds_the_import_in_alphabetical_place_and_the_error_goes(self):
        self.open()
        self.load("import java.util.Map;\n\nclass Solution {\n void f() {\n  List<String> xs = null;\n }\n}")
        self.edit()
        self.wait_for_markers(1)
        self.put_cursor(5, 4)                                                                    # on `List`
        self.assertEqual(["Import java.util.List"], self.quick_fix())
        self.page.keyboard.press("Enter")
        self.until("monaco.editor.getEditors()[0].getValue().startsWith('import java.util.List;')", 5, "the import to be added")
        self.assertEqual(["import java.util.List;", "import java.util.Map;"], self.code().splitlines()[:2])
        self.wait_for_markers(0)

    def test_a_name_that_exists_in_two_packages_lists_both_the_common_one_first(self):
        self.open()
        self.load("class Solution {\n void f() {\n  Date d = null;\n }\n}")
        self.edit()
        self.wait_for_markers(1)
        self.put_cursor(3, 4)
        self.assertEqual(["Import java.util.Date", "Import java.sql.Date"], self.quick_fix())

    def test_the_checkbox_removes_the_underlines_at_once_and_brings_them_back(self):
        self.open()
        self.load(BAD)
        self.edit()
        self.wait_for_markers(1)
        self.js("document.getElementById('wsAutoChk').click()")
        self.assertEqual([], self.markers())                                                     # at once
        self.assertFalse(self.page.is_checked("#wsAutoChk"))
        self.edit()
        time.sleep(PAUSE)
        self.assertEqual([], self.markers())                                                     # and typing while it is off shows nothing
        self.js("document.getElementById('wsAutoChk').click()")
        self.wait_for_markers(1)                                                                 # back after the pause: the person had already typed
        self.assertEqual('{"assist":true}', self.js("localStorage.getItem('editorPrefs')"))

    def test_with_the_assist_off_the_editor_is_the_plain_whiteboard_after_a_reload(self):
        self.open()
        self.js("localStorage.setItem('editorPrefs', JSON.stringify({assist: false}))")
        self.page.reload()
        self.until("!!(window.monaco && monaco.editor.getEditors().length > 0)", 30, "the editor")
        self.assertFalse(self.page.is_checked("#wsAutoChk"))
        self.load("import java.util.*;\nclass Solution {\n void f(List<String> xs) {\n  int x = y;\n  xs\n }\n}")
        self.edit()
        self.put_cursor(5)
        self.page.keyboard.type(".")
        time.sleep(PAUSE)
        self.assertEqual([], self.markers())
        self.assertEqual(0, self.page.locator(".suggest-widget.visible").count())                # no popup of any kind

    def test_a_run_with_compile_errors_shows_the_graders_markers_instead_of_the_live_ones(self):
        self.open()
        self.load(BAD)
        self.edit()
        self.wait_for_markers(1)
        self.page.click("#wsRunBtn")
        self.wait_for_markers(1, owner="ilab", timeout=30)                                       # the grader's own line marker
        self.assertEqual([], self.markers())                                                     # an error is never drawn twice
        self.edit()
        self.wait_for_markers(1)                                                                 # typing brings the live one back...
        self.assertEqual([], self.markers("ilab"))                                               # ...and takes the grader's away

    def test_the_classes_the_grader_adds_are_not_underlined_and_their_members_are_suggested(self):
        self.open("009-common-manager")
        solution = ("class Solution {\n public TreeNode closestCommonManager(TreeNode root, TreeNode p, TreeNode q) {\n"
                    "  if (root == null || root == p || root == q) return root;\n"
                    "  TreeNode l = closestCommonManager(root.left, p, q), r = closestCommonManager(root.right, p, q);\n"
                    "  return l != null && r != null ? root : (l != null ? l : r);\n }\n}")
        self.load(solution)
        self.edit()
        time.sleep(PAUSE)
        self.assertEqual([], self.markers())                                                     # a correct solution is never underlined
        self.load("class Solution {\n public TreeNode f(TreeNode root) {\n  TreeNode a = root\n  return a;\n }\n}")
        self.put_cursor(3)
        self.page.keyboard.type(".")
        self.assertEqual(["left", "right", "val"], [r["text"].split(" |")[0] for r in self.suggestions()[:3]])

    def test_the_helper_class_of_the_write_the_tests_exercise_is_not_underlined(self):
        self.open("ms-003-write-the-tests")
        self.assertIn("Check.", self.code())
        self.edit("\n")
        time.sleep(PAUSE)
        self.assertEqual([], self.markers())


if __name__ == "__main__":
    import unittest
    unittest.main()
