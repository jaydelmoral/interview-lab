"""Spec 0013 in a real browser: the catalog over the real server and the real exercises (56 as of this spec; the tests read them from the API, so
they do not break when one is added), with the page's own Content-Security-Policy in force. The first class only reads; the second seeds what a
person's history would hold (the history is data: each of its tests gets a server of its own) and does one real submission with the real grader.
The language of the page is chosen by the test when the texts matter, and otherwise the structure is asserted, not the words."""
import json
import unicodedata
import urllib.request
from urllib.parse import parse_qs, quote, urlparse

from interview_lab.application.services import PROFILE
from tests.e2e.harness import ROOT, BrowserCase

GROUPS = ["coding", "sql-lab", "microservices-lab", "containers-lab", "other", "mine"]
LABEL_ES = {"coding": "Programación", "sql-lab": "SQL", "microservices-lab": "Microservicios", "containers-lab": "Docker y Kubernetes", "other": "Otros", "mine": "Mis problemas"}
DIFFICULTY_ES = {"easy": "Fácil", "medium": "Media", "hard": "Difícil"}
PID = "002-first-non-repeating-char"


def group(p):
    return "mine" if p["source"] == "user" else p["module"] if p["module"] in GROUPS[:4] else "other"


def norm(text):
    return "".join(c for c in unicodedata.normalize("NFD", str(text)) if unicodedata.category(c) != "Mn").lower()


LEVEL_RANK = {"easy": 0, "medium": 1, "hard": 2}


def suggested(listed):
    """The order of the practice page's drop-down (spec 0017): by module, and inside each from easy to hard, then from the shortest to the longest, then by id."""
    return [p["id"] for p in sorted(listed, key=lambda p: (GROUPS.index(group(p)), LEVEL_RANK.get(p.get("difficulty"), 3), p.get("time_limit_min") or 0, p["id"]))]


class CatalogCase(BrowserCase):
    def exercises(self):
        with urllib.request.urlopen(self.base + "/api/problems") as r:
            return json.load(r)

    def language(self, code):
        self.page.add_init_script(f"try {{ localStorage.setItem('lang', JSON.stringify('{code}')); }} catch (e) {{}}")

    def catalog(self, query=""):
        self.page.goto(f"{self.base}/catalog{query}")
        self.until("document.querySelectorAll('#catList .cat-row, #catList .empty').length > 0", 20, "the list")

    def ids(self):
        return self.js("Array.from(document.querySelectorAll('#catList .cat-row')).map(r => r.dataset.id)")

    def query(self):
        return parse_qs(urlparse(self.page.url).query)

    def haystack(self, p):
        return norm(" ".join([p["title"], *p["tags"], p["domain"], p["id"], LABEL_ES[group(p)], DIFFICULTY_ES.get(p.get("difficulty"), "")]))


class CatalogInTheBrowser(CatalogCase):
    def test_every_exercise_is_listed_in_the_suggested_order_with_a_link_and_its_facts(self):
        listed = self.exercises()
        self.catalog()
        ids = self.ids()
        self.assertEqual(suggested(listed), ids)
        self.assertEqual([f"/practice?p={i}" for i in ids], self.js("Array.from(document.querySelectorAll('.cat-row .cat-title')).map(a => a.getAttribute('href'))"))
        first = next(p for p in listed if p["id"] == ids[0])
        text = self.page.inner_text(".cat-row >> nth=0")
        self.assertIn(str(first["time_limit_min"]), text)                                  # its facts are on the row: the time, the first topic
        self.assertIn(first["tags"][0], text)
        self.assertIn(str(len(listed)), self.page.inner_text("#catSum"))                   # the summary: how many there are
        self.assertEqual(len(listed), self.js("document.querySelectorAll('.cat-row.st-new').length"))     # nothing done yet: every one is new
        self.assertIn(f"{len(listed)}", self.page.inner_text("#catCount"))

    def test_the_search_ignores_case_and_accents_and_every_word_must_match(self):
        self.language("es")
        self.catalog()
        listed = self.exercises()
        for text in ("programacion", "PROGRAMACIÓN", "  Programación ", "HASHMAP", "group-by", "facil sql", "hash programacion", "retail  order", "o(n)", "zzzqqq"):
            self.page.fill("#catQ", text)
            words = norm(text).split()
            want = {p["id"] for p in listed if all(w in self.haystack(p) for w in words)}
            self.assertEqual(want, set(self.ids()), text)
        self.page.fill("#catQ", "programacion")
        self.assertEqual(sum(1 for p in listed if group(p) == "coding"), len(self.ids()))   # the coding module, not a vacuous match
        self.page.fill("#catQ", "facil sql")
        self.assertGreater(len(self.ids()), 0)
        self.assertLess(len(self.ids()), len(listed))

    def test_filters_combine_and_a_topic_is_chosen_by_clicking_it(self):
        listed = self.exercises()
        self.catalog()
        self.page.select_option("#catMod", "sql-lab")
        sql = {p["id"] for p in listed if group(p) == "sql-lab"}
        self.assertEqual(sql, set(self.ids()))
        self.page.select_option("#catDiff", "easy")
        easy_sql = {p["id"] for p in listed if group(p) == "sql-lab" and p.get("difficulty") == "easy"}
        self.assertEqual(easy_sql, set(self.ids()))
        self.assertGreater(len(easy_sql), 0)
        tag = self.js("document.querySelector('.cat-row .cat-tags .chip').dataset.topic")
        self.page.click(".cat-row .cat-tags .chip >> nth=0")                               # the topic of the first row: the click must reach the button, not the row's link
        both = {p["id"] for p in listed if p["id"] in easy_sql and tag in p["tags"]}
        self.assertEqual(both, set(self.ids()))
        self.assertEqual([tag], self.query()["topic"])
        self.assertEqual("true", self.page.get_attribute("#catTopics [aria-pressed=true]", "aria-pressed"))
        self.assertEqual(len(both), self.js("document.querySelectorAll('.cat-row').length"))
        self.assertIn(f"({len(both)})", self.page.inner_text("[data-state='new']"))        # the chips count what the rest of the choices leave
        self.assertIn("(0)", self.page.inner_text("[data-state='solved']"))
        self.page.click("#catTopics [aria-pressed=true]")                                  # again: the topic filter is lifted
        self.assertEqual(easy_sql, set(self.ids()))
        self.assertNotIn("topic", self.query())
        self.page.click("#catClear")
        self.assertEqual(len(listed), len(self.ids()))
        self.assertEqual({}, self.query())

    def test_the_strip_of_topics_has_the_ten_most_frequent_ones(self):
        listed = self.exercises()
        self.catalog()
        count = {}
        for p in listed:
            for t in set(p["tags"]):
                count[t] = count.get(t, 0) + 1
        shown = self.js("Array.from(document.querySelectorAll('#catTopics .chip')).map(b => b.dataset.topic)")
        self.assertEqual(10, len(shown))
        self.assertEqual(sorted(count.values(), reverse=True)[:10], sorted((count[t] for t in shown), reverse=True))

    def test_the_sorts_and_the_filters_on_data_of_their_own(self):
        """The rules, run in the page with five invented exercises: ties keep the suggested order, the quiz has no difficulty, the module of
        the quiz is last, accents are ignored, and 'never submitted' is last for the most recent and first for the longest ago."""
        self.catalog()
        out = self.js("""() => {
          const ex = (id, title, time, module, difficulty, tags) => ({id, title, time_limit_min: time, module, difficulty, tags: tags || [], source: 'builtin', domain: ''});
          const list = [ex('aaa-1', 'Zeta', 30, 'coding', 'hard', ['x']), ex('bbb-2', 'álfa', 10, 'coding', 'easy'), ex('ccc-3', 'Beta', 20, 'coding', 'medium'),
                        ex('ddd-4', 'Delta', 15, 'java-trivia', null), ex('eee-5', 'Echo', 10, 'coding', 'easy')];
          const progress = {exercises: {'aaa-1': {state: 'solved', best: 1, max: 1, attempts: 1, last: '2026-12-05 10:00:00'},
                                        'ccc-3': {state: 'attempted', best: 0, max: 1, attempts: 2, last: '2026-12-07 09:00:00'},
                                        'eee-5': {state: 'attempted', best: 0, max: 1, attempts: 1, last: '2026-12-01 08:00:00'}}};
          const rows = join(list, progress); reindex(rows);
          const ids = v => select(rows, {...DEFAULT, ...v}).map(r => r.p.id);
          const sorts = Object.fromEntries(SORTS.map(s => [s, ids({sort: s})]));
          return {sorts, attempted: ids({state: 'attempted'}), attemptedEasy: ids({state: 'attempted', difficulty: 'easy'}), topic: ids({topic: 'x'}), accent: ids({q: 'ALFA'}),
                  accent2: ids({q: 'álfa'}), both: ids({q: 'beta delta'}), none: ids({q: 'zzz'}), other: ids({module: 'other'}), solved: ids({state: 'solved'}), states: rows.map(r => r.state)};
        }""")
        self.assertEqual(["bbb-2", "eee-5", "ccc-3", "aaa-1", "ddd-4"], out["sorts"]["suggested"])     # coding first, easy to hard and short to long (the tie by id); the quiz's module ("other") last
        self.assertEqual(["bbb-2", "ccc-3", "ddd-4", "eee-5", "aaa-1"], out["sorts"]["title"])         # álfa before Beta: accents do not decide
        self.assertEqual(["bbb-2", "eee-5", "ccc-3", "aaa-1", "ddd-4"], out["sorts"]["difficulty"])    # easy, medium, hard, and none last; ties as suggested
        self.assertEqual(["bbb-2", "eee-5", "ddd-4", "ccc-3", "aaa-1"], out["sorts"]["time"])
        self.assertEqual(["ccc-3", "aaa-1", "eee-5", "bbb-2", "ddd-4"], out["sorts"]["recent"])        # newest first; never submitted last, as suggested
        self.assertEqual(["bbb-2", "ddd-4", "eee-5", "aaa-1", "ccc-3"], out["sorts"]["oldest"])        # never submitted first, then the longest ago
        self.assertEqual(["eee-5", "ccc-3"], out["attempted"])                                         # in the suggested order: the easy one first
        self.assertEqual(["eee-5"], out["attemptedEasy"])
        self.assertEqual(["aaa-1"], out["topic"])
        self.assertEqual(["bbb-2"], out["accent"])
        self.assertEqual(["bbb-2"], out["accent2"])
        self.assertEqual([], out["both"])                                                              # every word must match, and no exercise has both
        self.assertEqual([], out["none"])
        self.assertEqual(["ddd-4"], out["other"])
        self.assertEqual(["aaa-1"], out["solved"])
        self.assertEqual(["solved", "new", "attempted", "new", "attempted"], out["states"])

    def test_what_comes_from_the_address_or_the_browsers_memory_is_cleaned(self):
        self.catalog()
        out = self.js("""() => ({
          dirty: sane({module: 'nope', difficulty: 'x', state: 'new', sort: 'bogus', q: 'x'.repeat(500), topic: 5}),
          nothing: sane(null), text: sane('text'), good: sane({module: 'sql-lab', difficulty: 'hard', state: 'solved', sort: 'recent', q: 'a', topic: 'b'}),
          norm: norm('ÁÉÍ Ñandú  Ç'), normNull: norm(null)})""")
        self.assertEqual({"q": "x" * 80, "module": "", "difficulty": "", "state": "new", "topic": "", "sort": "suggested", "view": "exercises", "path": ""}, out["dirty"])
        self.assertEqual({"q": "", "module": "", "difficulty": "", "state": "", "topic": "", "sort": "suggested", "view": "exercises", "path": ""}, out["nothing"])
        self.assertEqual(out["nothing"], out["text"])
        self.assertEqual({"q": "a", "module": "sql-lab", "difficulty": "hard", "state": "solved", "topic": "b", "sort": "recent", "view": "exercises", "path": ""}, out["good"])
        self.assertEqual("aei nandu  c", out["norm"])
        self.assertEqual("", out["normNull"])

    def test_the_view_is_in_the_address_and_it_comes_back_with_a_reload(self):
        self.catalog()
        self.page.fill("#catQ", "group")
        self.page.select_option("#catMod", "sql-lab")
        self.page.select_option("#catSort", "title")
        self.page.click("[data-state='new']")
        self.assertEqual({"q": ["group"], "module": ["sql-lab"], "sort": ["title"], "state": ["new"]}, self.query())
        before = self.ids()
        self.assertGreater(len(before), 0)
        self.page.reload()
        self.until("document.querySelectorAll('#catList .cat-row').length > 0", 20, "the list after a reload")
        self.assertEqual(before, self.ids())
        self.assertEqual(("group", "sql-lab", "title"), (self.page.input_value("#catQ"), self.page.input_value("#catMod"), self.page.input_value("#catSort")))
        self.assertEqual("true", self.page.get_attribute("[data-state='new']", "aria-pressed"))

    def test_the_address_wins_over_the_memory_and_a_visit_with_no_address_gets_the_last_view_back(self):
        self.catalog("?module=sql-lab&sort=title")
        self.catalog("?state=solved")                                                      # an address was given: it is the view, whatever was remembered
        self.assertEqual("", self.page.input_value("#catMod"))
        self.assertEqual({"state": ["solved"]}, self.query())
        self.assertEqual(0, len(self.ids()))                                               # nothing is solved yet
        self.catalog("?module=sql-lab&sort=title")
        self.catalog()                                                                     # no address: the last view comes back, and the address shows it
        self.assertEqual("sql-lab", self.page.input_value("#catMod"))
        self.assertEqual({"module": ["sql-lab"], "sort": ["title"]}, self.query())
        self.page.click("#catClear")
        self.catalog()
        self.assertEqual("", self.page.input_value("#catMod"))                             # cleared: the memory is cleared too
        self.assertEqual({}, self.query())

    def test_a_value_in_the_address_that_the_page_does_not_know_is_ignored(self):
        listed = self.exercises()
        self.catalog("?module=nope&difficulty=x&state=new&sort=bogus&topic=no-such-topic&q=" + quote("a" * 300))
        self.assertEqual(80, len(self.query()["q"][0]))                                    # the text is cut, the rest is dropped and the address is rewritten
        self.assertEqual({"q", "state"}, set(self.query()))
        self.assertEqual("", self.page.input_value("#catMod"))
        self.assertEqual("suggested", self.page.input_value("#catSort"))
        self.assertEqual(0, len(self.ids()))                                               # 80 letters 'a' match nothing; the rest of the address did not hide that
        self.catalog("?module=nope&sort=bogus&topic=no-such-topic")
        self.assertEqual(len(listed), len(self.ids()))
        self.assertEqual({}, self.query())

    def test_nothing_matches_says_so_and_clearing_brings_everything_back(self):
        listed = self.exercises()
        self.catalog()
        self.page.fill("#catQ", "zzzqqqxx")
        self.assertEqual(0, self.page.locator(".cat-row").count())
        self.assertEqual(1, self.page.locator("#catList .empty").count())
        self.page.click("#catClear2")
        self.assertEqual(len(listed), self.page.locator(".cat-row").count())
        self.assertEqual("", self.page.input_value("#catQ"))
        self.assertTrue(self.js("document.activeElement.id === 'catQ'"))                   # the keyboard is back in the search box

    def test_a_row_opens_its_exercise_and_the_practice_page_leads_back(self):
        self.catalog()
        pid = self.ids()[3]
        row = self.page.locator(f".cat-row[data-id='{pid}']")
        row.scroll_into_view_if_needed()
        box = row.bounding_box()
        self.page.mouse.click(box["x"] + box["width"] * 0.6, box["y"] + 5)                 # anywhere on the row, not on its title: the whole row is the link
        self.page.wait_for_url(f"**/practice?p={pid}")
        self.until("!!document.querySelector('#wsHost .ws, #quizCard')", 20, "the exercise")
        self.assertEqual("/catalog", self.page.get_attribute("#catLink", "href"))
        self.page.click("#catLink")
        self.page.wait_for_url("**/catalog")
        self.until("document.querySelectorAll('#catList .cat-row').length > 0", 20, "the list")

    def test_continue_goes_to_the_exercise_the_practice_page_remembers(self):
        self.catalog()
        self.assertEqual(0, self.page.locator("#catCont").count())                         # nothing opened yet: there is nothing to continue
        pid = self.ids()[1]
        self.page.goto(f"{self.base}/practice?p={pid}")
        self.until(f"localStorage.getItem('last') === JSON.stringify('{pid}')", 20, "the practice page to remember the exercise")
        self.catalog()
        self.assertEqual(f"/practice?p={pid}", self.page.get_attribute("#catCont", "href"))

    def test_the_language_can_be_switched_without_losing_the_view(self):
        self.language("en")
        self.catalog("?module=sql-lab&sort=title")
        english = self.page.get_attribute("#catQ", "placeholder")
        before = self.ids()
        self.page.select_option("#langSel", "es")
        self.until("document.getElementById('catQ').placeholder !== " + json.dumps(english), 5, "the Spanish texts")
        self.assertEqual(before, self.ids())
        self.assertEqual(("sql-lab", "title"), (self.page.input_value("#catMod"), self.page.input_value("#catSort")))
        self.assertIn("Todos", self.page.inner_text("[data-state='']"))
        self.page.fill("#catQ", "programacion")                                            # the search looks into the module's name in the new language
        self.assertEqual(0, len(self.ids()))                                               # (inside SQL there is no coding exercise)
        self.page.select_option("#catMod", "")
        self.assertEqual(sum(1 for p in self.exercises() if group(p) == "coding"), len(self.ids()))

    def test_the_menu_has_the_catalog_and_marks_it_on_its_own_page(self):
        self.catalog()
        self.assertEqual("/catalog", self.page.get_attribute("#navCatalog", "href"))
        self.assertIn("active", self.page.get_attribute("#navCatalog", "class"))
        self.page.goto(f"{self.base}/history")
        self.until("!!document.getElementById('navCatalog')", 10, "the menu")
        self.assertNotIn("active", self.page.get_attribute("#navCatalog", "class") or "")


class CatalogWithProgressInTheBrowser(CatalogCase):
    fresh = True                                                                           # what the person has done is data: each test starts with none

    def seed(self, rows):
        for pid, when, score, top in rows:
            self.handlers.history.history.record_attempt(PROFILE, {"problem_id": pid, "kind": "code", "attempted_at": when, "score": score, "max": top, "passed": 1, "total": 3})

    def three(self):
        listed = self.exercises()
        coding = [p["id"] for p in listed if p["module"] == "coding"]
        sql = [p["id"] for p in listed if p["module"] == "sql-lab"]
        a, b, c = coding[0], coding[1], sql[0]
        self.seed([(a, "2026-12-03 20:00:00", 120, 300), (a, "2026-12-05 21:10:00", 300, 300),          # a: solved on the second try
                   (b, "2026-12-06 09:30:00", 150, 300), (b, "2026-12-06 09:50:00", 210, 300),          # b: attempted, best 210
                   (c, "2026-12-02 22:00:00", 100, 100)])                                               # c: solved at once
        return listed, a, b, c

    def test_state_best_score_submissions_and_last_date_come_from_the_history(self):
        listed, a, b, c = self.three()
        self.catalog()
        row = lambda pid: self.page.locator(f".cat-row[data-id='{pid}']")                  # noqa: E731
        self.assertIn("st-solved", row(a).get_attribute("class"))
        self.assertIn("st-attempted", row(b).get_attribute("class"))
        self.assertIn("st-solved", row(c).get_attribute("class"))
        self.assertEqual("300/300", row(a).locator(".cat-score").inner_text())               # the best, not the latest or the first
        self.assertEqual("210/300", row(b).locator(".cat-score").inner_text())
        self.assertEqual("100/100", row(c).locator(".cat-score").inner_text())
        self.assertIn("2026-12-05", row(a).locator(".cat-prog").inner_text())                # the date of the last submission
        self.assertIn("2026-12-06", row(b).locator(".cat-prog").inner_text())
        self.assertIn("2", row(a).locator(".cat-prog").inner_text())                         # two submissions
        n = len(listed)
        self.assertEqual(n - 3, self.js("document.querySelectorAll('.cat-row.st-new').length"))
        for state, want in (("", n), ("new", n - 3), ("attempted", 1), ("solved", 2)):
            self.assertIn(f"({want})", self.page.inner_text(f"[data-state='{state}']"), state)
        self.assertIn("2", self.page.inner_text("#catSum"))                                  # the summary says how many are solved
        self.page.click("[data-state='solved']")
        self.assertEqual({a, c}, set(self.ids()))
        self.assertIn(f"({n - 3})", self.page.inner_text("[data-state='new']"))              # choosing a state does not change what the chips count
        self.assertIn("(1)", self.page.inner_text("[data-state='attempted']"))
        self.page.click("[data-state='attempted']")
        self.assertEqual([b], self.ids())

    def test_the_longest_ago_and_the_most_recent_sorts_put_what_was_never_touched_where_they_should(self):
        listed, a, b, c = self.three()
        rest = [i for i in suggested(listed) if i not in (a, b, c)]
        self.catalog("?sort=oldest")
        self.assertEqual(rest + [c, a, b], self.ids())                                      # never touched first, in the suggested order; then 12-02, 12-05, 12-06
        self.catalog("?sort=recent")
        self.assertEqual([b, a, c] + rest, self.ids())

    def test_html_in_a_title_or_a_topic_is_shown_as_text_and_the_persons_own_problems_are_marked(self):
        folder = self.handlers.s.home / "problems" / "zz-own-problem"
        folder.mkdir(parents=True)
        title = "<img src=x onerror=alert(1)> Mine & <b>yours</b>"
        (folder / "meta.json").write_text(json.dumps({"id": "zz-own-problem", "title": title, "time_limit_min": 10, "tags": ["<b>bold</b>", "plain"], "module": "coding"}), encoding="utf-8")
        self.catalog("?module=mine")
        self.assertEqual(["zz-own-problem"], self.ids())                                    # a problem of the person's own is "mine", whatever its module says
        self.assertEqual(title, self.page.inner_text(".cat-row .cat-title"))
        self.assertEqual(0, self.page.locator("#catList img, #catList b").count())          # nothing in the title or the topics became markup
        self.assertEqual(["<b>bold</b>", "plain"], self.js("Array.from(document.querySelectorAll('.cat-row .cat-tags .chip')).map(b => b.textContent)"))
        self.page.click(".cat-row .cat-tags .chip >> nth=0")                                # and the topic still filters
        self.assertEqual(["zz-own-problem"], self.ids())
        self.assertEqual(["<b>bold</b>"], self.query()["topic"])

    def test_a_real_submission_turns_its_row_to_solved_with_its_score(self):
        reference = (ROOT / "problems" / PID / "reference" / "Solution.java").read_text(encoding="utf-8")
        self.page.goto(f"{self.base}/practice?p={PID}")
        self.until("!!(window.monaco && monaco.editor.getEditors().length > 0)", 30, "the editor")
        self.load(reference)
        self.page.click("#wsSubmitBtn")
        self.until("!!document.querySelector('#wsT-mine .ws-badge')", 90, "the graded submission to be listed")             # the real grader runs the JVM
        self.catalog(f"?q={PID}")
        row = self.page.locator(f".cat-row[data-id='{PID}']")
        self.assertIn("st-solved", row.get_attribute("class"))
        self.assertEqual("300/300", row.locator(".cat-score").inner_text())
        self.assertIn("1", self.page.inner_text("#catSum"))


if __name__ == "__main__":
    import unittest
    unittest.main()
