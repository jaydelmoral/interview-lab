"""Spec 0017 in a real browser: the lists of exercises say how hard each one is with a traffic light, go from easy to hard and from the shortest to the longest, and say
where the idea was seen. The first class calls the pure functions of the common script with data of its own; the second reads the real drop-down of the practice page and
the catalog over the real server and the real exercises (read from the API, so the tests do not break when one is added), and runs the reference solutions of the four new
exercises through the real grader."""
import json
import urllib.request

from tests.e2e.harness import ROOT, BrowserCase
from tests.e2e.test_catalog import GROUPS, group

NEW = ["025-validate-arithmetic-results", "026-command-history-expansion", "027-brightest-point-on-street", "028-diagonal-bounce-until-corner"]
LEVEL_RANK = {"easy": 0, "medium": 1, "hard": 2}
LIGHT = {"es": {"easy": "🟢 Verde - Fácil", "medium": "🟡 Amarillo - Media", "hard": "🔴 Rojo - Difícil", None: "⚪ Gris - Sin nivel"},
         "en": {"easy": "🟢 Green - Easy", "medium": "🟡 Yellow - Medium", "hard": "🔴 Red - Hard", None: "⚪ Grey - No level"}}
TITLE = {"es": {"coding": "Programación", "sql-lab": "SQL", "microservices-lab": "Microservicios", "containers-lab": "Docker y Kubernetes", "other": "Otros", "mine": "Mis problemas"},
         "en": {"coding": "Coding", "sql-lab": "SQL", "microservices-lab": "Microservices", "containers-lab": "Docker and Kubernetes", "other": "Other", "mine": "My problems"}}


def order_key(p):
    return (LEVEL_RANK.get(p.get("difficulty"), 3), p.get("time_limit_min") or 0, p["id"])


def label(p, lang):
    time = "" if p.get("kind") == "quiz" or not p.get("time_limit_min") else f" · {p['time_limit_min']} min"
    legend = p.get("platform") or ("" if p.get("source") == "user" else "Original")
    return f"[{LIGHT[lang][p.get('difficulty')]}] {p['title']}{time}" + (f" - {legend}" if legend else "")


class Pure(BrowserCase):
    def test_the_order_is_difficulty_then_time_then_id(self):
        self.page.goto(self.base + "/practice")
        self.until("typeof exOrder === 'function'", 20, "the common script")
        lst = [{"id": "c", "difficulty": "hard", "time_limit_min": 5}, {"id": "b", "difficulty": "easy", "time_limit_min": 20}, {"id": "a", "difficulty": "easy", "time_limit_min": 20},
               {"id": "d", "difficulty": None}, {"id": "e", "difficulty": "medium", "time_limit_min": 10}, {"id": "z", "difficulty": "easy"},
               {"id": "f", "difficulty": "legendary", "time_limit_min": 1}, {"id": "g", "difficulty": "easy", "time_limit_min": 3}]
        got = self.js("(l) => [...l].sort(exOrder).map(p => p.id)", lst)
        self.assertEqual(["z", "g", "a", "b", "e", "c", "d", "f"], got)                       # easy by time (no time first), then ties by id; medium; hard; no level or an unknown one last, by time
        self.assertEqual(got, self.js("(l) => [...l].reverse().sort(exOrder).map(p => p.id)", lst))      # whatever order they come in

    def test_the_label_in_both_languages_for_every_kind_of_exercise(self):
        cases = [({"id": "a", "title": "A", "difficulty": "easy", "time_limit_min": 15, "kind": "code", "source": "builtin"}, "[{easy}] A · 15 min - Original"),
                 ({"id": "a", "title": "A", "difficulty": "medium", "time_limit_min": 25, "kind": "code", "source": "builtin", "platform": "CodeSignal"}, "[{medium}] A · 25 min - CodeSignal"),
                 ({"id": "q", "title": "Q", "kind": "quiz", "source": "builtin", "time_limit_min": 20}, "[{none}] Q - Original"),
                 ({"id": "u", "title": "U", "difficulty": "hard", "time_limit_min": 40, "kind": "code", "source": "user"}, "[{hard}] U · 40 min"),
                 ({"id": "u", "title": "U", "difficulty": "hard", "time_limit_min": 40, "kind": "code", "source": "user", "platform": "LeetCode"}, "[{hard}] U · 40 min - LeetCode"),
                 ({"id": "x", "title": "X", "difficulty": "legendary", "time_limit_min": 5, "kind": "code", "source": "builtin", "platform": 5}, "[{none}] X · 5 min - Original")]
        for lang in ("es", "en"):
            self.page.add_init_script(f"try {{ localStorage.setItem('lang', JSON.stringify('{lang}')); }} catch (e) {{}}")
            self.page.goto(self.base + "/practice")
            self.until("typeof exLabel === 'function'", 20, "the common script")
            for p, want in cases:
                keys = {"easy": LIGHT[lang]["easy"], "medium": LIGHT[lang]["medium"], "hard": LIGHT[lang]["hard"], "none": LIGHT[lang][None]}
                self.assertEqual(want.format(**keys), self.js("(p) => exLabel(p)", p), f"{lang} {p}")
            self.page.context.clear_cookies()


class ListsInTheBrowser(BrowserCase):
    def listed(self):
        with urllib.request.urlopen(self.base + "/api/problems") as r:
            return json.load(r)

    def language(self, code):
        self.page.add_init_script(f"try {{ localStorage.setItem('lang', JSON.stringify('{code}')); }} catch (e) {{}}")

    def practice(self, query=""):
        self.page.goto(f"{self.base}/practice{query}")
        self.until("document.querySelectorAll('#sel option').length > 20", 30, "the drop-down")

    def groups(self):
        return self.js("Array.from(document.querySelectorAll('#sel optgroup')).map(g => [g.label, Array.from(g.children).map(o => [o.value, o.textContent])])")

    def expected(self, lang):
        listed = self.listed()
        out = []
        for g in GROUPS:
            members = sorted((p for p in listed if group(p) == g), key=order_key)
            if members:
                out.append([TITLE[lang][g], [[p["id"], label(p, lang)] for p in members]])
        return out

    def test_the_drop_down_has_every_group_sorted_and_labelled_in_both_languages(self):
        for lang in ("es", "en"):
            self.language(lang)
            self.practice()
            self.assertEqual(self.expected(lang), self.groups(), lang)

    def test_inside_a_group_the_difficulty_never_goes_down_and_inside_a_level_the_time_does_not_either(self):
        by_id = {p["id"]: p for p in self.listed()}
        self.practice()
        for title, options in self.groups():
            keys = [order_key(by_id[value]) for value, _ in options]
            self.assertEqual(sorted(keys), keys, title)
            levels = [k[0] for k in keys]
            self.assertEqual(sorted(levels), levels, title)                                         # easy, medium, hard (no level last)
        first = self.groups()[0][1][0]
        self.assertEqual("easy", by_id[first[0]]["difficulty"])                                      # the first one to practise is an easy one

    def test_the_four_new_exercises_say_where_the_idea_was_seen_and_the_rest_say_original(self):
        self.language("en")
        self.practice()
        options = {value: text for _, group_options in self.groups() for value, text in group_options}
        lights = ["🟢 Green - Easy", "🟡 Yellow - Medium", "🟡 Yellow - Medium", "🔴 Red - Hard"]
        for pid, light in zip(NEW, lights):
            self.assertTrue(options[pid].startswith(f"[{light}] "), options[pid])
            self.assertTrue(options[pid].endswith(" - CodeSignal"), options[pid])
        others = [text for value, text in options.items() if value not in NEW and "Predict" not in text]
        self.assertTrue(all(t.endswith(" - Original") for t in others))

    def test_a_change_of_language_draws_the_list_again_and_keeps_the_exercise(self):
        self.language("es")
        self.practice(f"?p={NEW[1]}")
        self.assertEqual(NEW[1], self.page.input_value("#sel"))
        self.assertIn("[🟡 Amarillo - Media] Command History Expansion · 25 min - CodeSignal", self.js("document.querySelector('#sel option:checked').textContent"))
        self.page.select_option("#langSel", "en")
        self.until("document.querySelector('#sel option:checked').textContent.includes('Yellow - Medium')", 10, "the list in English")
        self.assertEqual(NEW[1], self.page.input_value("#sel"))                                     # the same exercise is still the chosen one
        self.assertEqual(self.expected("en"), self.groups())
        self.page.select_option("#langSel", "es")
        self.until("document.querySelector('#sel option:checked').textContent.includes('Amarillo - Media')", 10, "the list in Spanish")
        self.assertEqual(NEW[1], self.page.input_value("#sel"))

    def test_choosing_from_the_list_still_loads_the_exercise(self):
        self.language("en")
        self.practice()
        self.page.select_option("#sel", NEW[3])
        self.until("!!(window.monaco && monaco.editor.getEditors().length > 0)", 30, "the editor")
        self.until("monaco.editor.getEditors()[0].getValue().includes('bouncesUntilCorner')", 30, "the starter code of the chosen exercise")      # its own starter, not the previous one
        self.assertEqual(NEW[3], self.page.input_value("#sel"))
        self.assertEqual(NEW[3], self.js("new URLSearchParams(location.search).get('p') || localStorage.getItem('last')").strip('"'))

    def test_the_catalog_rows_say_the_same_and_a_search_finds_the_platform(self):
        self.language("en")
        self.page.goto(self.base + "/catalog?q=codesignal")
        self.until("document.querySelectorAll('#catList .cat-row').length > 0", 20, "the list")
        self.assertEqual(sorted(NEW), sorted(self.js("Array.from(document.querySelectorAll('#catList .cat-row')).map(r => r.dataset.id)")))
        meta = self.js("Array.from(document.querySelectorAll('#catList .cat-row')).map(r => [r.dataset.id, r.querySelector('.cat-meta').textContent])")
        by_id = {p["id"]: p for p in self.listed()}
        for pid, text in meta:
            p = by_id[pid]
            self.assertEqual(f"Coding · {LIGHT['en'][p['difficulty']]} · {p['time_limit_min']} min · CodeSignal", text)
        self.page.goto(self.base + "/catalog?sort=suggested")                                       # (with no address the catalog brings back the view it had: the search)
        self.until("document.querySelectorAll('#catList .cat-row').length > 0", 20, "the whole list")
        first = self.js("document.querySelector('#catList .cat-row .cat-meta').textContent")
        self.assertTrue(first.endswith(" · Original"), first)                                        # the suggested order starts with an easy one

    def test_the_reference_solutions_of_the_four_new_exercises_pass_their_examples_in_the_app(self):
        for pid in NEW:
            code = (ROOT / "problems" / pid / "reference" / "Solution.java").read_text(encoding="utf-8")
            request = urllib.request.Request(self.base + "/api/run", data=json.dumps({"problem": pid, "code": code}).encode(),
                                             headers={"Content-Type": "application/json", "Origin": self.base})
            with urllib.request.urlopen(request, timeout=120) as r:
                report = json.load(r)
            self.assertTrue(report["compile"]["ok"], pid)
            self.assertGreaterEqual(len(report["results"]), 3, pid)
            self.assertEqual({"passed"}, {x["status"] for x in report["results"]}, pid)
