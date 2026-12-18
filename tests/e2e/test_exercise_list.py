"""Spec 0017 in a real browser: the lists of exercises say how hard each one is with a traffic light, go from easy to hard and from the shortest to the longest, and say
where the idea was seen. The first class calls the pure functions of the common script with data of its own; the second reads the real drop-down of the practice page and
the catalog over the real server and the real exercises (read from the API, so the tests do not break when one is added), and runs the reference solutions of the four new
exercises through the real grader. Amendment 1 of the spec (2026-12-11): no list names a colour, and the symbol of the light is a dot painted with the colours of the page."""
import json
import re
import urllib.request

from tests.e2e.harness import ROOT, BrowserCase
from tests.e2e.test_catalog import GROUPS, group

NEW = ["025-validate-arithmetic-results", "026-command-history-expansion", "027-brightest-point-on-street", "028-diagonal-bounce-until-corner"]
RAFFLE = "029-raffle-ticket-rules"                                                                    # spec 0021: one more exercise that says where the idea was met
SET22 = {"030-number-check-factories": "[🟢 Easy] Number Check Factories · 15 min - HackerRank",       # spec 0022: four of its ten exercises say it too (the other six are Original)
         "031-operator-table-with-lambdas": "[🟢 Easy] Operator Table with Lambdas · 15 min - CodeSignal",
         "032-top-customer-by-successful-spend": "[🟢 Easy] Top Customer by Successful Spend · 15 min - CodeInterview",
         "033-customer-spend-ranking": "[🟡 Medium] Customer Spend Ranking · 20 min - CodeInterview"}
LEVEL_RANK = {"easy": 0, "medium": 1, "hard": 2}
LIGHT = {"es": {"easy": "🟢 Fácil", "medium": "🟡 Media", "hard": "🔴 Difícil", None: "⚪ Sin nivel"},
         "en": {"easy": "🟢 Easy", "medium": "🟡 Medium", "hard": "🔴 Hard", None: "⚪ No level"}}
TITLE = {"es": {"coding": "Programación", "sql-lab": "SQL", "microservices-lab": "Microservicios", "containers-lab": "Docker y Kubernetes", "other": "Otros", "mine": "Mis problemas"},
         "en": {"coding": "Coding", "sql-lab": "SQL", "microservices-lab": "Microservices", "containers-lab": "Docker and Kubernetes", "other": "Other", "mine": "My problems"}}


def order_key(p):
    return (LEVEL_RANK.get(p.get("difficulty"), 3), p.get("time_limit_min") or 0, p["id"])


def lamp_class(p):
    """The class of the dot of an exercise: its level, or none for what has no level (the quiz) or an unknown one."""
    return f"lamp lamp-{p['difficulty'] if p.get('difficulty') in LEVEL_RANK else 'none'}"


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

    def test_the_html_of_a_label_is_escaped_has_one_dot_and_reads_like_the_plain_label(self):
        cases = [{"id": "a", "title": "A <b>bold</b> & \"quoted\" 'single'", "difficulty": "easy", "time_limit_min": 15, "kind": "code", "source": "builtin", "platform": "<i>Code</i>Signal"},
                 {"id": "m", "title": "M", "difficulty": "medium", "time_limit_min": 25, "kind": "code", "source": "builtin"},
                 {"id": "h", "title": "H", "difficulty": "hard", "time_limit_min": 35, "kind": "code", "source": "user"},
                 {"id": "q", "title": "Q", "kind": "quiz", "source": "builtin", "time_limit_min": 20},
                 {"id": "x", "title": "X", "difficulty": "legendary", "time_limit_min": 5, "kind": "code", "source": "builtin", "platform": 5},
                 {"id": "t", "title": "T", "difficulty": "easy", "time_limit_min": "<u>5</u>", "kind": "code", "source": "user"}]                 # a file may say anything, the minutes included
        for lang in ("es", "en"):
            self.page.add_init_script(f"try {{ localStorage.setItem('lang', JSON.stringify('{lang}')); }} catch (e) {{}}")
            self.page.goto(self.base + "/practice")
            self.until("typeof exLabelHtml === 'function'", 20, "the common script")
            for p in cases:
                html = self.js("(p) => exLabelHtml(p)", p)
                self.assertEqual(["span", "/span"], re.findall(r"<(/?[a-z]+)", html), f"{lang} {p['id']}: the dot is the only element: {html}")      # what the exercise says is text, not markup
                self.assertIn(f'<span class="{lamp_class(p)}" aria-hidden="true">', html, f"{lang} {p['id']}")
                text = self.js("(h) => { const d = document.createElement('div'); d.innerHTML = h; return d.textContent; }", html)
                self.assertEqual(self.js("(p) => exLabel(p)", p), text, f"{lang} {p['id']}")                       # the dot keeps the symbol as its text: copies read the same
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

    def test_the_exercises_met_on_a_platform_say_where_and_the_rest_say_original(self):
        self.language("en")
        self.practice()
        options = {value: text for _, group_options in self.groups() for value, text in group_options}
        lights = ["🟢 Easy", "🟡 Medium", "🟡 Medium", "🔴 Hard"]
        for pid, light in zip(NEW, lights):
            self.assertTrue(options[pid].startswith(f"[{light}] "), options[pid])
            self.assertTrue(options[pid].endswith(" - CodeSignal"), options[pid])
        self.assertEqual("[🟢 Easy] Raffle Ticket Rules · 20 min - HackerRank", options[RAFFLE])                    # spec 0021
        for pid, text in SET22.items():                                                             # spec 0022
            self.assertEqual(text, options[pid], pid)
        others = [text for value, text in options.items() if value not in NEW and value != RAFFLE and value not in SET22 and "Predict" not in text]
        self.assertTrue(all(t.endswith(" - Original") for t in others))

    def test_a_change_of_language_draws_the_list_again_and_keeps_the_exercise(self):
        self.language("es")
        self.practice(f"?p={NEW[1]}")
        self.assertEqual(NEW[1], self.page.input_value("#sel"))
        self.assertIn("[🟡 Media] Command History Expansion · 25 min - CodeSignal", self.js("document.querySelector('#sel option:checked').textContent"))
        self.page.select_option("#langSel", "en")
        self.until("document.querySelector('#sel option:checked').textContent.includes('[🟡 Medium]')", 10, "the list in English")
        self.assertEqual(NEW[1], self.page.input_value("#sel"))                                     # the same exercise is still the chosen one
        self.assertEqual(self.expected("en"), self.groups())
        self.page.select_option("#langSel", "es")
        self.until("document.querySelector('#sel option:checked').textContent.includes('[🟡 Media]')", 10, "the list in Spanish")
        self.assertEqual(NEW[1], self.page.input_value("#sel"))

    def test_between_the_brackets_there_is_a_symbol_and_the_level_and_never_the_name_of_a_colour(self):
        for lang in ("es", "en"):
            self.language(lang)
            self.practice()
            heads = {re.match(r"\[([^\]]*)\]", text).group(1) for _, options in self.groups() for _, text in options}
            self.assertTrue(heads and heads <= set(LIGHT[lang].values()), f"{lang}: {heads}")

    def test_where_the_page_draws_the_select_every_option_has_its_dot_and_the_closed_face_follows_the_choice(self):
        self.language("es")
        self.practice(f"?p={NEW[1]}")
        self.assertTrue(self.js("CSS.supports('appearance', 'base-select')"), "this browser cannot let a page draw a select (Chromium 135 or later)")
        self.assertEqual("base-select", self.js("getComputedStyle(document.getElementById('sel')).appearance"))     # the page draws it (the rules of the stylesheet reached it)
        by_id = {p["id"]: p for p in self.listed()}
        dots = self.js("Array.from(document.querySelectorAll('#sel option')).map(o => [o.value, o.querySelectorAll('.lamp').length, (o.querySelector('.lamp') || {}).className || ''])")
        self.assertEqual(sorted(by_id), sorted(value for value, _, _ in dots))
        for value, count, name in dots:
            self.assertEqual(1, count, value)
            self.assertEqual(lamp_class(by_id[value]), name, value)
        face = "document.querySelector('#sel > button selectedcontent')"
        self.assertEqual("lamp lamp-medium", self.js(f"{face}.querySelector('.lamp').className"))                  # the chosen exercise, with its dot, on the closed face
        self.assertIn("Command History Expansion", self.js(f"{face}.textContent"))
        self.assertGreater(self.js(f"{face}.querySelector('.lamp').getBoundingClientRect().width"), 4)            # and it is drawn
        self.assertEqual("0px", self.js(f"getComputedStyle({face}.querySelector('.lamp')).fontSize"))              # as a dot: the symbol inside it is not
        self.page.select_option("#sel", NEW[0])                                                                    # an easy one
        self.until(f"({face}.querySelector('.lamp') || {{}}).className === 'lamp lamp-easy'", 10, "the closed face of the new choice")
        self.assertIn("Validate Arithmetic Results", self.js(f"{face}.textContent"))

    def test_the_catalog_rows_and_the_card_of_the_day_draw_one_dot_each_in_the_class_of_their_level(self):
        self.language("en")
        self.page.goto(self.base + "/catalog?sort=suggested")
        self.until("document.querySelectorAll('#catList .cat-row').length > 5", 20, "the rows")
        by_id = {p["id"]: p for p in self.listed()}
        rows = self.js("Array.from(document.querySelectorAll('#catList .cat-row')).map(r => [r.dataset.id, r.querySelectorAll('.cat-meta .lamp').length, (r.querySelector('.cat-meta .lamp') || {}).className || ''])")
        for pid, count, name in rows:
            self.assertEqual(1, count, pid)
            self.assertEqual(lamp_class(by_id[pid]), name, pid)
        self.assertFalse(self.js("document.getElementById('catDaily').hidden"), "a fresh home has a challenge for today")
        card = self.js("(document.querySelector('#catDaily .cat-meta .lamp') || {}).className || ''")
        self.assertRegex(card, r"^lamp lamp-(easy|medium|hard|none)$")

    def test_a_platform_that_looks_like_html_is_only_text_in_the_catalog_and_in_the_card_of_the_day(self):
        self.language("en")

        def with_a_platform(route):                                                                               # the same list, with the platform of every exercise written as markup
            response = route.fetch()
            listed = json.loads(response.body())
            for p in listed:
                p["platform"] = "<b>Site</b>"
            route.fulfill(response=response, body=json.dumps(listed))

        self.page.route(re.compile(r"/api/problems$"), with_a_platform)
        self.page.goto(self.base + "/catalog?sort=suggested")
        self.until("document.querySelectorAll('#catList .cat-row').length > 5", 20, "the rows")
        self.assertFalse(self.js("document.getElementById('catDaily').hidden"))
        self.assertEqual(0, self.js("document.querySelectorAll('#catList .cat-meta b, #catDaily .cat-meta b').length"))
        for where in ("#catList .cat-row .cat-meta", "#catDaily .cat-meta"):
            text = self.js(f"document.querySelector('{where}').textContent")
            self.assertTrue(text.endswith(" · <b>Site</b>"), text)
            self.assertEqual(1, self.js(f"document.querySelector('{where}').querySelectorAll('.lamp').length"))      # the dot is still there, and still one

    def test_the_dots_are_painted_with_the_colours_of_the_page_in_each_theme(self):
        self.language("es")
        self.page.goto(self.base + "/catalog?sort=suggested")
        self.until("document.querySelectorAll('#catList .cat-row .lamp').length > 5", 20, "the rows")
        read = """(theme) => {
            setTheme(theme);
            const paint = name => { const i = document.createElement('i'); i.style.background = `var(${name})`; document.body.appendChild(i); const c = getComputedStyle(i).backgroundColor; i.remove(); return c; };
            const dot = level => { const l = document.querySelector('#catList .lamp-' + level); return l ? getComputedStyle(l).backgroundColor : null; };
            return {easy: [dot('easy'), paint('--ok')], medium: [dot('medium'), paint('--gold')], hard: [dot('hard'), paint('--bad')], none: [dot('none'), paint('--muted')]};
        }"""
        tones = {}
        for theme in ("dark", "light"):
            for level, (dot, token) in self.js(read, theme).items():
                if dot is None and level == "none":
                    continue                                                                                          # (no exercise without a level in this catalog)
                self.assertEqual(token, dot, f"{theme} {level}: the dot is the colour of the page, not one of its own")
                tones.setdefault(level, set()).add(dot)
        for level in ("easy", "medium", "hard"):
            self.assertEqual(2, len(tones[level]), f"{level}: each theme has its own tone")                          # it follows the theme
        self.assertEqual(3, len({min(t) for level, t in tones.items() if level != "none"}), "the three levels are three different colours")

    def test_a_title_or_a_platform_that_looks_like_html_is_only_text_in_an_option(self):
        self.language("en")
        self.practice()
        p = {"id": "x1", "title": "<img src=x onerror=window.__pwned=1>", "difficulty": "easy", "time_limit_min": 10, "kind": "code", "source": "user", "platform": "<b>Site</b>"}
        self.js("(p) => { LIST = [p]; drawList(p.id); }", p)
        self.assertEqual(["[🟢 Easy] <img src=x onerror=window.__pwned=1> · 10 min - <b>Site</b>"], self.js("Array.from(document.querySelectorAll('#sel option')).map(o => o.textContent)"))
        self.assertEqual(0, self.js("document.querySelectorAll('#sel img, #sel b').length"))
        self.assertIsNone(self.js("window.__pwned === undefined ? null : window.__pwned"))
        self.assertEqual("x1", self.page.input_value("#sel"))                                                          # drawn again with the same chosen exercise
        self.assertEqual(1, self.js("document.querySelectorAll('#sel > button').length"))                              # and with its closed face, not without it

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
        self.assertEqual(sorted(NEW + ["031-operator-table-with-lambdas"]),                           # the four of spec 0017 and the one of spec 0022 that says CodeSignal
                         sorted(self.js("Array.from(document.querySelectorAll('#catList .cat-row')).map(r => r.dataset.id)")))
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
