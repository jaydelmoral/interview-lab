"""Spec 0016 in a real browser: the Review page over the real server and the exercises that ship, with the pages' own Content-Security-Policy in force. The first
class calls the pure functions of the page with data of its own; the others seed what a person's history would hold (the history is data: each of their tests gets
a server of its own). The tests read the exercises from the API, so they do not break when one is added."""
import json
import urllib.request
from datetime import date, timedelta
from urllib.parse import parse_qs, urlparse

from interview_lab.application.services import PROFILE
from tests.e2e.harness import BrowserCase

MONTHS_EN = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
TODAY = date.today()


def long_en(day):
    return f"{MONTHS_EN[day.month - 1]} {day.day}, {day.year}"


def back(days):
    return TODAY - timedelta(days=days)


def q(section, question, expected="the answer", explanation="the reason", *tags):
    return {"section": section, "question": question, "expected": expected, "explanation": explanation, "tags": list(tags)}


JOIN = q("SQL", "What does a LEFT JOIN keep?", "Every row of the left table", "Rows with no match get NULL on the right.", "join", "group-by")
HAVING = q("SQL", "What is HAVING for?", "To filter groups", "WHERE filters rows before grouping; HAVING filters the groups.", "group-by")
CHMOD = q("Unix", "What does chmod 600 do?", "Only the owner can read and write", "6 is read plus write, and 0 for group and others.", "permissions")


class Pure(BrowserCase):
    def test_the_page_cleans_what_the_server_sends(self):
        self.page.goto(self.base + "/review")
        self.until("typeof rvClean === 'function'", 20, "the review script")
        got = self.js("(l) => rvClean(l)", [
            {"section": "S", "question": "Q", "expected": "E", "explanation": "X", "tags": ["a", "", 5, "b"], "times": 3, "last_seen": "2026-12-01"},
            {"question": "only a question", "times": 0, "last_seen": "yesterday", "tags": "no"},
            {"question": ""}, {"question": 5}, {}, None, "text", 7, {"section": "no question"}])
        self.assertEqual([{"section": "S", "question": "Q", "expected": "E", "explanation": "X", "tags": ["a", "b"], "times": 3, "last": "2026-12-01"},
                          {"section": "", "question": "only a question", "expected": "", "explanation": "", "tags": [], "times": 1, "last": ""}], got)
        for not_a_list in (None, {}, "x", 5):
            self.assertEqual([], self.js("(l) => rvClean(l)", not_a_list), not_a_list)

    def test_the_view_from_the_address_keeps_only_what_has_the_right_shape(self):
        self.page.goto(self.base + "/review")
        self.until("typeof rvSane === 'function'", 20, "the review script")
        self.assertEqual({"section": "SQL", "topic": "join", "repeated": True}, self.js("(o) => rvSane(o)", {"section": "SQL", "topic": "join", "repeated": "1"}))
        self.assertEqual({"section": "", "topic": "", "repeated": False}, self.js("(o) => rvSane(o)", {"section": 5, "topic": ["x"], "repeated": "yes"}))
        self.assertEqual(True, self.js("(o) => rvSane(o).repeated", {"repeated": True}))
        self.assertEqual(False, self.js("(o) => rvSane(o).repeated", {"repeated": "0"}))
        for nothing in (None, "text", 5, []):
            self.assertEqual({"section": "", "topic": "", "repeated": False}, self.js("(o) => rvSane(o)", nothing), nothing)
        self.assertEqual(120, self.js("(o) => rvSane(o).section.length", {"section": "s" * 500}))
        self.assertEqual(60, self.js("(o) => rvSane(o).topic.length", {"topic": "t" * 500}))
        self.assertTrue(self.js("(o) => rvIsDefault(rvSane(o))", {}))
        self.assertFalse(self.js("(o) => rvIsDefault(rvSane(o))", {"repeated": "1"}))

    def test_the_filters_combine(self):
        self.page.goto(self.base + "/review")
        self.until("typeof rvSelect === 'function'", 20, "the review script")
        qs = [{"section": "SQL", "question": "a", "tags": ["x", "y"], "times": 2}, {"section": "SQL", "question": "b", "tags": ["y"], "times": 1},
              {"section": "Unix", "question": "c", "tags": ["x"], "times": 3}, {"section": "Unix", "question": "d", "tags": [], "times": 1}]
        pick = "([l, v]) => rvSelect(l, v).map(x => x.question)"
        self.assertEqual(["a", "b", "c", "d"], self.js(pick, [qs, {"section": "", "topic": "", "repeated": False}]))
        self.assertEqual(["a", "b"], self.js(pick, [qs, {"section": "SQL", "topic": "", "repeated": False}]))
        self.assertEqual(["a", "c"], self.js(pick, [qs, {"section": "", "topic": "x", "repeated": False}]))
        self.assertEqual(["a", "c"], self.js(pick, [qs, {"section": "", "topic": "", "repeated": True}]))
        self.assertEqual(["a"], self.js(pick, [qs, {"section": "SQL", "topic": "x", "repeated": True}]))
        self.assertEqual([], self.js(pick, [qs, {"section": "Unix", "topic": "y", "repeated": False}]))

    def test_the_topics_come_most_frequent_first_and_by_name_when_they_tie(self):
        self.page.goto(self.base + "/review")
        self.until("typeof rvTopics === 'function'", 20, "the review script")
        qs = [{"tags": ["b", "a", "c"]}, {"tags": ["c", "b"]}, {"tags": ["c", "c", "z"]}, {"tags": []}]
        self.assertEqual(["c", "b", "a", "z"], self.js("(l) => rvTopics(l)", qs))
        twice = [{"tags": ["x", "x", "x"]}, {"tags": ["y"]}, {"tags": ["y"]}]                                                       # written three times in one question: it counts once for it
        self.assertEqual(["y", "x"], self.js("(l) => rvTopics(l)", twice))
        self.assertEqual([], self.js("(l) => rvTopics(l)", []))


class Seeded(BrowserCase):
    fresh = True

    def finish(self, n, days_ago, *missed, abandoned=0, clock="10:00:00"):
        self.handlers.history.history.record_run(PROFILE, {
            "exam_id": f"e{n}", "finished_at": f"{back(days_ago).isoformat()} {clock}", "title": "T", "seniority": "sr", "language": "java", "version": 21, "overall_pct": 40.0,
            "total_minutes": 20, "used_minutes": 10, "abandoned": abandoned,
            "sections": [{"module": "sql", "title": "SQL", "pct": 40.0, "correct": 2, "total": 5, "used_min": 4, "allotted_min": 6}], "missed": list(missed)})

    def attempt(self, pid, days_ago, score, top=100, clock="10:00:00"):
        self.handlers.history.history.record_attempt(PROFILE, {"problem_id": pid, "kind": "code", "attempted_at": f"{back(days_ago).isoformat()} {clock}", "score": score,
                                                               "max": top, "passed": 1, "total": 3})

    def exercises(self):
        with urllib.request.urlopen(self.base + "/api/problems") as r:
            return json.load(r)

    def language(self, code):
        self.page.add_init_script(f"try {{ localStorage.setItem('lang', JSON.stringify('{code}')); }} catch (e) {{}}")

    def seed_three(self):
        """JOIN missed in three simulations, CHMOD in two, HAVING in one; and a simulation that sent nothing (its question never counts)."""
        self.finish(1, 30, JOIN, CHMOD)
        self.finish(2, 10, JOIN, HAVING)
        self.finish(3, 2, JOIN, CHMOD)
        self.finish(4, 1, q("SQL", "never counted", "x", "y", "ghost"), abandoned=1)

    def review(self, query=""):
        self.page.goto(f"{self.base}/review{query}")
        self.until("document.querySelectorAll('.rv, #rvEmpty .empty, .card.err').length > 0", 20, "the review page")

    def questions(self):
        return self.js("Array.from(document.querySelectorAll('#rvList .rv .rv-q')).map(e => e.lastChild.textContent)")

    def query(self):
        return parse_qs(urlparse(self.page.url).query)

    def text(self, selector):
        return " ".join(self.page.text_content(selector).split())


class ReviewInTheBrowser(Seeded):
    def test_the_cards_come_most_missed_first_with_their_facts_and_open_to_the_answer(self):
        self.seed_three()
        self.language("en")
        self.review()
        self.assertEqual(["What does a LEFT JOIN keep?", "What does chmod 600 do?", "What is HAVING for?"], self.questions())                    # 3 times, 2 times, once
        self.assertEqual("3 questions to review 2 missed in more than one simulation", self.text("#rvSum").replace(" 0 unsolved exercises", ""))
        first = self.page.locator("#rvList .rv").nth(0)
        self.assertEqual("SQL", first.locator(".rv-sec").inner_text())
        self.assertEqual(f"missed 3 times · last time: {long_en(back(2))}", first.locator(".rv-meta").inner_text())
        self.assertIn("rep", first.locator(".rv-meta").get_attribute("class").split())                                                  # the repeated ones stand out
        once = self.page.locator("#rvList .rv").nth(2)
        self.assertEqual(f"last time: {long_en(back(10))}", once.locator(".rv-meta").inner_text())                                       # no "missed n times" for one
        self.assertNotIn("rep", once.locator(".rv-meta").get_attribute("class").split())
        self.assertEqual(0, self.page.locator("#rvList .rv[open]").count())                                                             # closed until asked
        first.locator("summary").click()
        self.assertEqual(1, self.page.locator("#rvList .rv[open]").count())
        self.assertEqual("Correct answer: Every row of the left table", self.text("#rvList .rv[open] .rv-a"))
        self.assertEqual("Explanation: Rows with no match get NULL on the right.", self.text("#rvList .rv[open] .rv-e"))
        self.assertEqual(["join", "group-by"], self.js("Array.from(document.querySelectorAll('#rvList .rv[open] .rv-tags .chip')).map(e => e.textContent)"))
        first.locator("summary").click()
        self.assertEqual(0, self.page.locator("#rvList .rv[open]").count())
        self.page.focus("#rvList .rv >> nth=1 >> summary")                                                                              # the keyboard opens it too
        self.page.keyboard.press("Enter")
        self.assertEqual(1, self.page.locator("#rvList .rv[open]").count())
        self.page.keyboard.press("Enter")
        self.assertEqual(0, self.page.locator("#rvList .rv[open]").count())

    def test_a_question_with_no_explanation_says_so(self):
        self.finish(1, 3, q("SQL", "No explanation here", "yes", ""))
        self.language("en")
        self.review()
        self.page.locator("#rvList .rv summary").click()
        self.assertEqual("Explanation: This question has no explanation.", self.text("#rvList .rv[open] .rv-e"))

    def test_the_filters_combine_their_counts_follow_each_other_and_they_live_in_the_address(self):
        self.seed_three()
        self.language("en")
        self.review()
        sections = self.js("Array.from(document.querySelectorAll('#rvSection option')).map(o => o.textContent)")
        self.assertEqual(["All sections", "SQL", "Unix"], sections)                                                                     # the ghost's section is not there
        self.assertEqual("Missed more than once (2)", self.page.text_content("#rvRepeated").strip())
        self.assertEqual("Showing 3 of 3", self.page.text_content("#rvCount").strip())
        self.page.select_option("#rvSection", "SQL")
        self.assertEqual({"section": ["SQL"]}, self.query())
        self.assertEqual(["What does a LEFT JOIN keep?", "What is HAVING for?"], self.questions())
        self.assertEqual("Missed more than once (1)", self.page.text_content("#rvRepeated").strip())                                     # the count follows the section
        self.page.click("#rvRepeated")
        self.assertEqual({"section": ["SQL"], "repeated": ["1"]}, self.query())
        self.assertEqual(["What does a LEFT JOIN keep?"], self.questions())
        self.assertEqual("true", self.page.get_attribute("#rvRepeated", "aria-pressed"))
        self.assertEqual("Showing 1 of 3", self.page.text_content("#rvCount").strip())
        self.page.click("#rvTopics [data-topic='permissions']")                                                                         # SQL and permissions: nothing
        self.assertEqual({"section": ["SQL"], "topic": ["permissions"], "repeated": ["1"]}, self.query())
        self.assertEqual("true", self.page.get_attribute("#rvTopics [data-topic='permissions']", "aria-pressed"))
        self.assertEqual("No question matches", self.page.text_content("#rvList .empty h3").strip())
        self.assertEqual(1, self.page.locator("#rvClear2").count())
        self.page.reload()                                                                                                              # the same view comes back
        self.until("document.querySelectorAll('#rvList .empty, #rvList .rv').length > 0", 20, "the list again")
        self.assertEqual({"section": ["SQL"], "topic": ["permissions"], "repeated": ["1"]}, self.query())
        self.assertEqual("SQL", self.page.input_value("#rvSection"))
        self.page.click("#rvClear2")
        self.assertEqual({}, self.query())
        self.assertEqual(3, len(self.questions()))
        self.assertTrue(self.page.is_disabled("#rvClear"))
        self.assertTrue(self.js("document.activeElement.id === 'rvSection'"))                                                           # the keyboard lands on the first control
        self.page.click("#rvTopics [data-topic='join']")
        self.assertFalse(self.page.is_disabled("#rvClear"))
        self.assertEqual(["What does a LEFT JOIN keep?"], self.questions())
        self.page.click("#rvTopics [data-topic='join']")                                                                                # the same topic again: off
        self.assertEqual(3, len(self.questions()))

    def test_a_value_in_the_address_that_does_not_exist_is_dropped(self):
        self.seed_three()
        self.language("en")
        self.review("?section=Nope&topic=nope&repeated=yes")
        self.assertEqual(3, len(self.questions()))
        self.assertEqual({}, self.query())                                                                                              # and the address is cleaned
        self.review("?section=Unix&topic=permissions&repeated=1")
        self.assertEqual(["What does chmod 600 do?"], self.questions())
        self.review("?topic=" + "t" * 500)
        self.assertEqual(3, len(self.questions()))

    def test_a_topic_button_on_a_card_filters_and_a_topic_with_exercises_offers_them(self):
        by_tag = {}
        for p in self.exercises():
            for t in p["tags"]:
                by_tag[t] = by_tag.get(t, 0) + 1
        with_ex = sorted((t for t, n in by_tag.items() if n >= 2), key=lambda t: (-by_tag[t], t))[:3]
        none = "no-exercise-has-this-topic"
        self.finish(1, 3, q("Mixed", "A question on many topics", "yes", "because", with_ex[0], none, with_ex[1], with_ex[2]), q("Mixed", "Another one", "no", "so", none))
        self.language("en")
        self.review()
        self.page.locator("#rvList .rv summary").first.click()
        links = self.js("Array.from(document.querySelectorAll('#rvList .rv[open] .rv-go')).map(a => [a.textContent, a.getAttribute('href')])")
        self.assertEqual(2, len(links))                                                                                                 # at most two
        self.assertEqual([[f"Practise: {t} · {by_tag[t]} exercises", f"/catalog?topic={t}"] for t in (with_ex[0], with_ex[1])], links)
        self.assertNotIn(none, [h for _, h in links])                                                                                   # a topic with no exercises offers none
        self.page.click(f"#rvList .rv[open] .rv-tags [data-topic='{with_ex[0]}']")
        self.assertEqual({"topic": [with_ex[0]]}, self.query())
        self.assertEqual(["A question on many topics"], self.questions())
        self.assertTrue(self.js("(t) => document.activeElement.dataset.topic === t && document.activeElement.closest('#rvTopics') !== null", with_ex[0]))   # focus on the chip
        self.page.goto(self.base + links[0][1])                                                                                         # and the catalog understands the link
        self.until("document.querySelectorAll('#catList .cat-row').length > 0", 20, "the catalog")
        self.assertEqual({"topic": [with_ex[0]]}, self.query())
        self.assertEqual(by_tag[with_ex[0]], self.page.locator("#catList .cat-row").count())

    def test_the_exercises_card_counts_what_was_attempted_and_not_solved_and_goes_to_the_catalog(self):
        ids = [p["id"] for p in self.exercises()]
        self.attempt(ids[0], 3, 40)
        self.attempt(ids[1], 2, 10)
        self.attempt(ids[2], 2, 100)                                                                                                    # solved: not counted
        self.attempt(ids[3], 5, 20)
        self.attempt(ids[3], 4, 100)                                                                                                    # attempted, then solved: not counted
        self.attempt("an-exercise-that-was-removed", 2, 30)                                                                             # not in the catalog: not counted
        self.finish(1, 3, JOIN)
        self.language("en")
        self.review()
        self.assertEqual("2 exercises you tried and have not solved yet.", self.text("#rvEx .rv-ex-p"))
        self.assertIn("2 unsolved exercises", self.text("#rvSum"))
        self.assertEqual("Unsolved exercises", self.page.text_content("#rvExT").strip())
        self.assertEqual("rvExT", self.page.get_attribute("#rvEx", "aria-labelledby"))
        self.assertEqual("/catalog?state=attempted&sort=recent", self.page.get_attribute("#rvExGo", "href"))
        self.page.click("#rvExGo")
        self.page.wait_for_url(f"{self.base}/catalog?state=attempted&sort=recent", timeout=15000)
        self.until("document.querySelectorAll('#catList .cat-row').length > 0", 20, "the catalog")
        self.assertEqual(sorted([ids[0], ids[1]]), sorted(self.js("Array.from(document.querySelectorAll('#catList .cat-row')).map(r => r.dataset.id)")))

    def test_with_nothing_attempted_the_card_says_so_and_has_no_button(self):
        self.finish(1, 3, JOIN)
        self.language("en")
        self.review()
        self.assertEqual("You have no attempted exercise left unsolved.", self.text("#rvEx .rv-ex-p"))
        self.assertEqual(0, self.page.locator("#rvExGo").count())

    def test_with_no_questions_the_page_says_how_they_appear_and_survives_a_language_switch(self):
        self.language("en")
        self.review()
        self.assertTrue(self.page.is_visible("#rvEmpty"))
        self.assertTrue(self.page.is_hidden("#rvBody"))                                                                                 # the controls are kept, hidden
        self.assertEqual("No missed questions yet", self.page.text_content("#rvEmpty h3").strip())
        self.assertEqual("/#crear", self.page.get_attribute("#rvEmpty a", "href"))
        self.assertIn("0 questions to review", self.text("#rvSum"))
        self.page.select_option("#langSel", "es")                                                                                       # drawing it again must not break
        self.until("document.querySelector('#rvEmpty h3').textContent === 'Aún no hay preguntas falladas'", 10, "the empty state in Spanish")
        self.assertEqual("0 preguntas para repasar", self.text("#rvSum b"))
        self.assertEqual(1, self.page.locator("#rvSection").count())

    def test_what_comes_from_the_history_is_text_never_markup(self):
        evil = "<img src=x onerror=alert(1)>"
        self.finish(1, 3, q(evil, evil + " question", evil + " answer", "<b>bold</b> why", "<i>tag</i>", "a&b"))
        self.language("en")
        self.review()
        self.page.locator("#rvList .rv summary").click()
        self.assertEqual(0, self.page.locator("#rvList img, #rvList i").count())                                                        # no element came out of the data
        self.assertEqual(1, self.page.locator("#rvList .rv-e b").count())                                                               # only the card's own label is bold
        self.assertIn(evil + " question", self.text("#rvList .rv-q"))
        self.assertIn(evil + " answer", self.text("#rvList .rv-a"))
        self.assertIn("<b>bold</b> why", self.text("#rvList .rv-e"))
        self.assertEqual(["<i>tag</i>", "a&b"], self.js("Array.from(document.querySelectorAll('#rvList .rv-tags .chip')).map(e => e.textContent)"))
        self.assertEqual([evil], self.js("Array.from(document.querySelectorAll('#rvSection option')).slice(1).map(o => o.textContent)"))
        self.page.click("#rvTopics [data-topic='a&b']")
        self.assertEqual({"topic": ["a&b"]}, self.query())
        self.assertEqual(1, len(self.questions()))

    def test_a_failed_read_of_the_exercises_does_not_hide_the_questions(self):
        self.seed_three()
        for pattern in ("**/api/progress", "**/api/problems"):
            self.page.route(pattern, lambda route: route.fulfill(status=500, content_type="application/json", body='{"error": "no"}'))
        self.language("en")
        self.review()
        self.assertEqual(3, len(self.questions()))
        self.assertTrue(self.page.is_hidden("#rvEx"))
        self.assertNotIn("unsolved", self.text("#rvSum"))
        self.page.locator("#rvList .rv summary").first.click()
        self.assertEqual(0, self.page.locator("#rvList .rv-go").count())                                                                # no exercises read: no practice links

    def test_a_failed_read_of_only_the_progress_keeps_the_practice_links_and_drops_the_count(self):
        by_tag = {t for p in self.exercises() for t in p["tags"]}
        tag = sorted(by_tag)[0]
        self.finish(1, 3, q("Mixed", "A question", "a", "b", tag))
        self.page.route("**/api/progress", lambda route: route.fulfill(status=500, content_type="application/json", body='{"error": "no"}'))
        self.language("en")
        self.review()
        self.assertTrue(self.page.is_hidden("#rvEx"))
        self.page.locator("#rvList .rv summary").click()
        self.assertEqual(1, self.page.locator("#rvList .rv-go").count())

    def test_a_failed_read_of_the_questions_says_so(self):
        self.page.route("**/api/review", lambda route: route.fulfill(status=500, content_type="application/json", body='{"error": "the history is gone"}'))
        self.language("en")
        self.page.goto(self.base + "/review")
        self.until("document.querySelector('.card.err') !== null", 20, "the error")
        self.assertIn("Your review could not be loaded", self.text(".card.err"))
        self.assertEqual(0, self.page.locator(".rv").count())

    def test_an_answer_with_more_questions_than_it_sent_says_so(self):
        body = json.dumps({"questions": [{"section": "S", "question": f"Q{i}", "expected": "e", "explanation": "x", "tags": [], "times": 1, "last_seen": "2026-12-01"} for i in range(3)], "total": 450})
        self.page.route("**/api/review", lambda route: route.fulfill(status=200, content_type="application/json", body=body))
        self.language("en")
        self.review()
        self.assertEqual("Showing 3 of 3 · the 3 most missed of 450", self.text("#rvCount"))

    def test_the_whole_page_in_spanish(self):
        self.seed_three()
        self.language("es")
        self.review()
        self.assertEqual("Repasa lo que fallaste", self.text("h2[data-t=title]"))
        self.assertIn("3 preguntas para repasar", self.text("#rvSum"))
        self.assertIn("2 las fallaste en más de un simulacro", self.text("#rvSum"))
        self.assertEqual("Todas las secciones", self.page.text_content("#rvSection option").strip())
        self.assertEqual("Falladas más de una vez (2)", self.page.text_content("#rvRepeated").strip())
        self.assertTrue(self.page.text_content("#rvList .rv .rv-meta").startswith("fallada 3 veces · última vez: "))
        self.assertEqual("Limpiar filtros", self.page.text_content("#rvClear").strip())
        self.page.locator("#rvList .rv summary").first.click()
        self.assertTrue(self.text("#rvList .rv[open] .rv-a").startswith("Respuesta correcta:"))
        self.assertTrue(self.text("#rvList .rv[open] .rv-e").startswith("Explicación:"))
        self.page.select_option("#langSel", "en")                                                                                       # and back
        self.until("document.querySelector('#rvList .rv-meta').textContent.startsWith('missed 3 times')", 10, "English again")

    def test_the_menu_marks_the_page_and_the_history_leads_to_the_review_of_a_topic(self):
        self.seed_three()
        self.language("en")
        self.review()
        self.assertEqual("Review", self.page.text_content("#navReview").strip())
        self.assertIn("active", self.page.get_attribute("#navReview", "class").split())
        self.assertEqual(["navCatalog", "navReview", "navHistory"], self.js("Array.from(document.querySelectorAll('.pill-nav a')).map(a => a.id).slice(-3)"))        # between the two
        self.page.goto(self.base + "/history")
        self.until("document.querySelectorAll('.hrow a.n').length > 0", 20, "the weak topics")
        links = self.js("Array.from(document.querySelectorAll('.hrow a.n')).map(a => [a.textContent, a.getAttribute('href'), a.getAttribute('title')])")
        self.assertEqual("group-by", links[0][0])                                                                                        # the most missed topic
        self.assertEqual(["group-by", "/review?topic=group-by", "Review: group-by"], links[0])
        self.assertNotIn("ghost", [t for t, _, _ in links])                                                                              # (the History skips the abandoned too)
        self.page.click(".hrow a.n >> nth=0")
        self.page.wait_for_url(f"{self.base}/review?topic=group-by", timeout=15000)
        self.until("document.querySelectorAll('#rvList .rv').length > 0", 20, "the review of the topic")
        self.assertEqual(["What does a LEFT JOIN keep?", "What is HAVING for?"], self.questions())
        self.assertEqual("true", self.page.get_attribute("#rvTopics [data-topic='group-by']", "aria-pressed"))

    def test_the_menu_fits_at_every_width_in_both_languages_and_the_sticky_bars_follow_its_height(self):
        self.review()
        for language in ("es", "en"):
            self.page.select_option("#langSel", language)
            for width in (700, 1000, 1100, 1199, 1200, 1201, 1250, 1400):
                self.page.set_viewport_size({"width": width, "height": 700})
                where = f"{language} {width}"
                self.assertTrue(self.js("document.documentElement.scrollWidth <= window.innerWidth"), where)                           # nothing is pushed out of the page
                right = self.js("Math.round(document.querySelector('.appbar .actions').getBoundingClientRect().right)")
                self.assertLessEqual(right, width, where)                                                                              # the language and theme buttons are in view
                bar, brand_bottom, nav_top = self.js("""(() => [Math.round(document.querySelector('.appbar').getBoundingClientRect().height),
                    document.querySelector('.appbar .brand').getBoundingClientRect().bottom, document.querySelector('.pill-nav').getBoundingClientRect().top])()""")
                if width <= 1200:
                    self.assertGreater(nav_top, brand_bottom - 1, where)                                                               # the menu has a row of its own
                    self.assertGreater(bar, 100, where)
                else:
                    self.assertLess(bar, 90, where)                                                                                    # one row, as it always was
                self.until("getComputedStyle(document.documentElement).getPropertyValue('--appbar-h').trim() === (Math.round(document.querySelector('.appbar').getBoundingClientRect().height) - 11) + 'px'",
                           5, f"the sticky offset to follow the bar at {where}")                                                    # the observer answers a moment after the resize
        self.page.set_viewport_size({"width": 1400, "height": 700})
        self.until("getComputedStyle(document.documentElement).getPropertyValue('--appbar-h').trim() === '62px'", 5, "62 px on a wide screen")   # as before

    def test_nothing_overflows_and_the_page_reads_in_both_themes(self):
        self.seed_three()
        self.language("en")
        self.review()
        self.page.locator("#rvList .rv summary").first.click()
        for width in (1400, 900):
            self.page.set_viewport_size({"width": width, "height": 900})
            self.assertTrue(self.js("document.documentElement.scrollWidth <= window.innerWidth"), width)
        self.page.set_viewport_size({"width": 600, "height": 900})
        self.assertTrue(self.js("(() => Array.from(document.querySelectorAll('#rvList .rv, #rvSum, #rvEx, .rv-ctl')).every(e => { const r = e.getBoundingClientRect(); return r.left >= 0 && r.right <= window.innerWidth; }))()"))
        for _ in range(2):                                                                                                              # the dark and the light theme
            self.page.click("#themeBtn")
            colour, back_colour = self.js("(() => [getComputedStyle(document.querySelector('.rv-a')).color, getComputedStyle(document.body).backgroundColor])()")
            self.assertNotEqual(colour, back_colour)
            warn = self.js("getComputedStyle(document.querySelector('.rv-meta.rep')).color")
            self.assertNotEqual(warn, self.js("getComputedStyle(document.querySelector('.rv-sec')).color"))                              # the repeated ones stand out in both
