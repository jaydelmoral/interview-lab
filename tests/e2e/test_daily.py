"""Spec 0015 in a real browser: today's challenge on the catalog and the activity calendar on the history, over the real server and the exercises that ship, with the
pages' own Content-Security-Policy in force. The first class calls the pure functions of the pages with data of its own; the others seed what a person's history would
hold (the history is data: each of their tests gets a server of its own). The tests read the exercises from the API, so they do not break when one is added."""
import json
import urllib.request
from datetime import date, timedelta

from interview_lab.application.services import PROFILE
from tests.e2e.harness import BrowserCase
from tests.e2e.test_catalog import LABEL_ES, group

LABEL_EN = {"coding": "Coding", "sql-lab": "SQL", "microservices-lab": "Microservices", "containers-lab": "Docker and Kubernetes", "other": "Other", "mine": "My problems"}
LIGHT_ES = {"easy": "🟢 Verde - Fácil", "medium": "🟡 Amarillo - Media", "hard": "🔴 Rojo - Difícil", None: "⚪ Gris - Sin nivel"}
LIGHT_EN = {"easy": "🟢 Green - Easy", "medium": "🟡 Yellow - Medium", "hard": "🔴 Red - Hard", None: "⚪ Grey - No level"}
MONTHS_EN = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
MONTHS_ES = {"ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "sept", "oct", "nov", "dic"}
TODAY = date.today()


def when(back, clock="10:00:00"):
    return f"{(TODAY - timedelta(days=back)).isoformat()} {clock}"


def long_en(day):
    return f"{MONTHS_EN[day.month - 1]} {day.day}, {day.year}"


class Seeded(BrowserCase):
    """What a person's history holds, written the way the app writes it."""
    fresh = True

    def attempt(self, pid, back, score=100, top=100, clock="10:00:00"):
        self.handlers.history.history.record_attempt(PROFILE, {"problem_id": pid, "kind": "code", "attempted_at": when(back, clock), "score": score, "max": top,
                                                               "passed": 1, "total": 3})

    def finish(self, back, module="sql-lab", pct=20.0, tags=(), abandoned=0, clock="10:00:00", exam="e1"):
        self.handlers.history.history.record_run(PROFILE, {
            "exam_id": exam, "finished_at": when(back, clock), "title": "T", "seniority": "sr", "language": "java", "version": 21, "overall_pct": pct,
            "total_minutes": 20, "used_minutes": 10, "abandoned": abandoned,
            "sections": [{"module": module, "title": "Section " + module, "pct": pct, "correct": 1, "total": 5, "used_min": 4, "allotted_min": 6}],
            "missed": [{"section": "S", "question": "q", "expected": "x", "explanation": "", "tags": list(tags)}]})

    def exercises(self):
        with urllib.request.urlopen(self.base + "/api/problems") as r:
            return json.load(r)

    def daily(self):
        with urllib.request.urlopen(self.base + "/api/daily") as r:
            return json.load(r)

    def language(self, code):
        self.page.add_init_script(f"try {{ localStorage.setItem('lang', JSON.stringify('{code}')); }} catch (e) {{}}")


# ---------------------------------------------------------------- the pure functions of both pages
class PureFunctionsInTheBrowser(BrowserCase):
    def test_the_levels_of_the_calendar(self):
        self.page.goto(self.base + "/history")
        self.until("typeof calLevel === 'function'", 20, "the history script")
        self.assertEqual([0, 1, 2, 2, 3, 3, 3, 4, 4, 4], self.js("[0, 1, 2, 3, 4, 5, 6, 7, 8, 100].map(calLevel)"))

    def test_the_grid_is_made_of_weeks_that_start_on_a_monday_and_marks_today_and_the_future(self):
        self.page.goto(self.base + "/history")
        self.until("typeof calGrid === 'function'", 20, "the history script")
        act = {"from": "2026-12-07", "today": "2026-12-09", "weeks": 2,
               "days": {"2026-12-07": 1, "2026-12-08": 4, "2026-12-09": 9, "2026-12-12": 3, "2026-12-14": -2, "2026-12-15": "x", "2026-12-16": 1.5, "2026-12-17": 2}}
        cols = self.js("(a) => calGrid(a)", act)
        self.assertEqual(2, len(cols))
        self.assertTrue(all(len(c) == 7 for c in cols))
        flat = [d for c in cols for d in c]
        self.assertEqual([(date(2026, 12, 7) + timedelta(days=i)).isoformat() for i in range(14)], [d["date"] for d in flat])          # consecutive, from the Monday
        self.assertEqual("2026-12-07", cols[0][0]["date"])                                                                               # the first row is Monday
        self.assertEqual("2026-12-14", cols[1][0]["date"])
        by = {d["date"]: d for d in flat}
        self.assertEqual((1, 1), (by["2026-12-07"]["n"], by["2026-12-07"]["level"]))
        self.assertEqual((4, 3), (by["2026-12-08"]["n"], by["2026-12-08"]["level"]))
        self.assertEqual((9, 4), (by["2026-12-09"]["n"], by["2026-12-09"]["level"]))
        for odd in ("2026-12-14", "2026-12-15", "2026-12-16"):                                                                          # a negative, a text, a fraction: nothing
            self.assertEqual((0, 0), (by[odd]["n"], by[odd]["level"]), odd)
        self.assertEqual({"2026-12-09"}, {d["date"] for d in flat if d["today"]})
        self.assertEqual([f"2026-12-{n}" for n in range(10, 21)], [d["date"] for d in flat if d["future"]])
        self.assertEqual(0, by["2026-12-10"]["n"])

    def test_the_month_names_go_above_the_first_column_of_each_month_and_a_cramped_first_one_is_dropped(self):
        self.page.goto(self.base + "/history")
        self.until("typeof calMonths === 'function'", 20, "the history script")
        start = date(2026, 6, 15)
        got = self.js("(a) => calMonths(calGrid(a)).map(m => [m.col, m.month])", {"from": start.isoformat(), "today": "2026-12-09", "weeks": 26, "days": {}})
        expect, last = [], None
        for w in range(26):
            month = (start + timedelta(weeks=w)).isoformat()[:7]
            if month != last:
                expect.append([w, month])
                last = month
        self.assertEqual(expect, got)
        self.assertEqual([0, "2026-06"], got[0])
        # December 28th starts a week in December and the next one is in January: the first name would not fit, so it is left out
        got = self.js("(a) => calMonths(calGrid(a)).map(m => [m.col, m.month])", {"from": "2026-12-28", "today": "2027-01-20", "weeks": 4, "days": {}})
        self.assertEqual([[1, "2027-01"]], got)

    def test_the_data_of_the_calendar_is_checked_before_it_is_drawn(self):
        self.page.goto(self.base + "/history")
        self.until("typeof calOk === 'function'", 20, "the history script")
        good = {"from": "2026-06-15", "today": "2026-12-09", "weeks": 26, "days": {}}
        self.assertTrue(self.js("(a) => calOk(a)", good))
        for bad in ({}, {**good, "from": "x"}, {**good, "from": "2026-13-45"}, {**good, "today": "2026-1-1"}, {**good, "weeks": 0}, {**good, "weeks": 61}, {**good, "weeks": 2.5},
                    {**good, "weeks": "26"}, {**good, "days": None}, {**good, "days": "no"}):
            self.assertFalse(self.js("(a) => calOk(a)", bad), bad)
        self.assertFalse(self.js("calOk(null)"))
        self.assertFalse(self.js("calOk(undefined)"))
        self.assertFalse(self.js("calOk('2026-06-15')"))

    def test_the_card_drops_what_it_does_not_understand_and_keeps_what_it_does(self):
        self.page.goto(self.base + "/catalog")
        self.until("typeof dailyView === 'function' && document.querySelectorAll('.cat-row').length > 0", 20, "the catalog")
        call = "([d, ids]) => { const v = dailyView(d, new Map(ids.map(i => [i, {p: {id: i}}]))); return v && {id: v.row.p.id, state: v.state, kind: v.kind, module: v.module, title: v.title, avg: v.avg, topics: v.topics, streak: v.streak, active: v.active}; }"
        full = {"streak": 3, "active_today": True, "challenge": {"id": "a", "today": "tried", "reason": {"kind": "weak_module", "module": "sql-lab", "title": "SQL", "avg": 33.6, "topics": ["x", "y"]}}}
        self.assertEqual({"id": "a", "state": "tried", "kind": "weak_module", "module": "sql-lab", "title": "SQL", "avg": 34, "topics": ["x", "y"], "streak": 3, "active": True},
                         self.js(call, [full, ["a"]]))
        for nothing in (None, {}, {"challenge": None}, {"challenge": {}}, {"challenge": {"id": 7}}, {"challenge": {"id": "unknown"}}, "text", 5):
            self.assertIsNone(self.js(call, [nothing, ["a"]]), nothing)
        odd = {"streak": -2, "active_today": "yes", "challenge": {"id": "a", "today": "later", "reason": {"kind": "magic", "module": 5, "title": [], "avg": "x", "topics": ["a", 1, "b", "c", "d"]}}}
        self.assertEqual({"id": "a", "state": "pending", "kind": "start_easy", "module": "", "title": "", "avg": None, "topics": ["a", "b", "c"], "streak": 0, "active": False},
                         self.js(call, [odd, ["a"]]))
        self.assertEqual(0, self.js("([d, ids]) => dailyView(d, new Map(ids.map(i => [i, {p: {id: i}}]))).streak", [{"streak": 1.5, "challenge": {"id": "a"}}, ["a"]]))   # a fraction is no streak


# ---------------------------------------------------------------- today's challenge on the catalog
class ChallengeCardInTheBrowser(Seeded):
    def catalog(self):
        self.page.goto(self.base + "/catalog")
        self.until("document.querySelectorAll('#catList .cat-row').length > 0", 20, "the list")

    def card_text(self, selector):
        return self.page.text_content(f"#catDaily {selector}").strip()

    def expected_meta(self, p, labels, lights, original):
        """The facts line of the card (spec 0017): the module, the traffic light, the time and where the idea was seen."""
        parts = [labels[group(p)], lights[p.get("difficulty")], f"{p['time_limit_min']} min" if p.get("time_limit_min") else "", p.get("platform") or original]
        return " · ".join(x for x in parts if x)

    def test_with_no_history_the_card_offers_an_easy_start_and_says_there_is_no_streak(self):
        self.language("en")
        self.catalog()
        pick = self.daily()["challenge"]
        by_id = {p["id"]: p for p in self.exercises()}
        p = by_id[pick["id"]]
        self.assertTrue(self.page.is_visible("#catDaily"))
        self.assertEqual("Today's challenge", self.card_text(".cat-daily-t"))
        self.assertEqual(p["title"], self.card_text(".cat-daily-title"))
        self.assertEqual(f"/practice?p={p['id']}", self.page.get_attribute("#catDaily .cat-daily-title", "href"))
        self.assertEqual(self.expected_meta(p, LABEL_EN, LIGHT_EN, "Original"), self.card_text(".cat-meta"))
        self.assertEqual("Why today: among what you have left, it is one of the easiest to start with.", " ".join(self.card_text(".cat-why").split()))
        self.assertEqual("No streak yet: practise today to start one.", self.card_text(".cat-streak"))
        self.assertEqual("Start the challenge", self.card_text("#catDailyGo"))
        self.assertEqual(f"/practice?p={p['id']}", self.page.get_attribute("#catDailyGo", "href"))
        self.assertEqual("easy", p["difficulty"])                                                                                   # one of the easiest ones
        self.assertFalse(self.page.evaluate("document.getElementById('catDaily').classList.contains('done')"))
        self.assertEqual(1, self.page.locator("#catDaily h2").count())                                                              # a heading the keyboard and readers can find
        self.assertEqual("catDailyT", self.page.get_attribute("#catDaily", "aria-labelledby"))                                      # and the region is named by it
        self.assertEqual("catDailyT", self.page.get_attribute("#catDaily h2", "id"))

    def test_the_same_card_in_spanish_and_the_language_switch_draws_it_again(self):
        self.language("en")
        self.catalog()
        self.assertEqual("Today's challenge", self.card_text(".cat-daily-t"))
        self.page.select_option("#langSel", "es")
        self.until("document.querySelector('#catDaily .cat-daily-t').textContent === 'Reto de hoy'", 10, "the card in Spanish")
        p = {p["id"]: p for p in self.exercises()}[self.daily()["challenge"]["id"]]
        self.assertEqual(self.expected_meta(p, LABEL_ES, LIGHT_ES, "Original"), self.card_text(".cat-meta"))
        self.assertEqual("Por qué hoy: de lo que te falta, es de lo más fácil para empezar.", " ".join(self.card_text(".cat-why").split()))
        self.assertEqual("Sin racha todavía: practica hoy para empezarla.", self.card_text(".cat-streak"))
        self.assertEqual("Empezar el reto", self.card_text("#catDailyGo"))

    def test_the_button_follows_what_was_done_today_and_the_challenge_does_not_move(self):
        pid = [p["id"] for p in self.exercises()][7]
        self.attempt(pid, back=1, score=30)                                                                                          # attempted yesterday, never solved: a retake
        self.language("en")
        self.catalog()
        self.assertEqual(pid, self.daily()["challenge"]["id"])
        self.assertEqual("Why today: you tried it and have not solved it yet.", " ".join(self.card_text(".cat-why").split()))
        self.assertEqual("Start the challenge", self.card_text("#catDailyGo"))
        self.attempt(pid, back=0, score=50, clock="09:00:00")
        self.catalog()
        self.assertEqual(pid, self.page.get_attribute("#catDaily .cat-daily-title", "href").split("p=")[1])                           # the same exercise all day
        self.assertEqual("Continue the challenge", self.card_text("#catDailyGo"))
        self.attempt(pid, back=0, score=100, clock="09:30:00")
        self.catalog()
        self.assertEqual(pid, self.page.get_attribute("#catDaily .cat-daily-title", "href").split("p=")[1])                           # solving it did not bring another one
        self.assertEqual(0, self.page.locator("#catDailyGo").count())                                                                # no start button any more
        self.assertEqual("✓ Solved today", self.page.text_content("#catDaily .path-done").strip())
        self.assertEqual("Nice work. There will be another challenge tomorrow.", " ".join(self.card_text(".cat-why").split()))       # no "why" any more: it would contradict the check mark
        self.assertNotIn("Why today", self.page.text_content("#catDaily"))
        self.assertEqual("See the exercise", self.page.text_content("#catDaily .cat-daily-act a").strip())
        self.assertTrue(self.page.evaluate("document.getElementById('catDaily').classList.contains('done')"))

    def test_the_streak_line_for_none_for_yesterday_only_and_for_today(self):
        self.language("en")
        ids = [p["id"] for p in self.exercises()]
        self.catalog()
        self.assertEqual("No streak yet: practise today to start one.", self.card_text(".cat-streak"))
        self.attempt(ids[0], back=2, score=10)
        self.attempt(ids[1], back=1, score=10)
        self.catalog()
        self.assertEqual("2-day streak: practise today to keep it.", self.card_text(".cat-streak"))                                  # yesterday counts, today does not yet
        self.attempt(ids[2], back=0, score=10)
        self.catalog()
        self.assertEqual("3-day streak: today already counts.", self.card_text(".cat-streak"))
        self.page.select_option("#langSel", "es")
        self.until("document.querySelector('#catDaily .cat-streak').textContent.startsWith('Racha')", 10, "the streak in Spanish")
        self.assertEqual("Racha de 3 días: hoy ya cuenta.", self.card_text(".cat-streak"))

    def test_the_weak_module_and_the_missed_topic_are_written_in_words_in_both_languages(self):
        everything = self.exercises()
        sql = [p for p in everything if p["module"] == "sql-lab"]
        target = sql[-1]
        for other in sql[:-1]:
            self.attempt(other["id"], back=2)                                                                                        # solved before today
        self.finish(back=3, module="sql-lab", pct=20.0, tags=[target["tags"][0]])                                                    # the weakest module, and a topic that was missed
        self.language("en")
        self.catalog()
        pick = self.daily()["challenge"]
        self.assertEqual(target["id"], pick["id"])                                                                                   # the only one left in the weak module
        self.assertEqual({"kind": "weak_module", "module": "sql-lab", "title": "Section sql-lab", "avg": 20.0, "topics": [target["tags"][0]]}, pick["reason"])
        self.assertEqual(f"Why today: your weakest module in simulations is SQL (average 20 %). It includes topics you have missed: {target['tags'][0]}.",
                         " ".join(self.card_text(".cat-why").split()))
        self.page.select_option("#langSel", "es")
        self.until("document.querySelector('#catDaily .cat-why').textContent.includes('Por qué hoy')", 10, "the reason in Spanish")
        self.assertEqual(f"Por qué hoy: tu módulo más débil en simulacros es SQL (promedio 20 %). Incluye temas que has fallado: {target['tags'][0]}.",
                         " ".join(self.card_text(".cat-why").split()))

    def test_with_every_exercise_solved_there_is_no_card_and_the_rest_of_the_catalog_works(self):
        for p in self.exercises():
            self.attempt(p["id"], back=1)
        self.catalog()
        self.assertIsNone(self.daily()["challenge"])
        self.assertTrue(self.page.is_hidden("#catDaily"))
        self.assertEqual("", self.page.inner_html("#catDaily").strip())
        self.assertEqual(len(self.exercises()), self.page.locator("#catList .cat-row").count())

    def test_a_failed_read_of_the_challenge_hides_only_the_card(self):
        self.page.route("**/api/daily", lambda route: route.fulfill(status=500, content_type="application/json", body='{"error": "no"}'))
        self.catalog()
        self.assertTrue(self.page.is_hidden("#catDaily"))
        self.assertEqual(len(self.exercises()), self.page.locator("#catList .cat-row").count())
        self.assertEqual(2, self.page.locator("#catViews [data-view]").count())                                                      # and the views still work

    def test_a_challenge_for_an_exercise_the_catalog_does_not_list_hides_the_card(self):
        body = json.dumps({"day": TODAY.isoformat(), "streak": 1, "active_today": True, "challenge": {"id": "no-such-exercise", "today": "pending", "reason": {"kind": "start_easy", "topics": []}}})
        self.page.route("**/api/daily", lambda route: route.fulfill(status=200, content_type="application/json", body=body))
        self.catalog()
        self.assertTrue(self.page.is_hidden("#catDaily"))

    def test_what_the_server_sends_is_drawn_as_text_never_as_markup(self):
        pid = self.exercises()[0]["id"]
        body = json.dumps({"day": TODAY.isoformat(), "streak": 2, "active_today": False,
                           "challenge": {"id": pid, "today": "pending", "reason": {"kind": "weak_module", "module": "constructor", "title": "<img src=x onerror=alert(1)>", "avg": 10.0,
                                                                                    "topics": ["<b>bold</b>", "a&b"]}}})
        self.page.route("**/api/daily", lambda route: route.fulfill(status=200, content_type="application/json", body=body))
        self.language("en")
        self.catalog()
        why = " ".join(self.card_text(".cat-why").split())
        self.assertIn("<img src=x onerror=alert(1)>", why)                                                                          # the module's own text, as text (its id is a name of Object, not a module)
        self.assertIn("<b>bold</b>, a&b", why)
        self.assertEqual(0, self.page.locator("#catDaily img").count())
        self.assertEqual(1, self.page.locator("#catDaily b").count())                                                               # only the label "Why today:"

    def test_the_button_goes_to_the_exercise_and_the_keyboard_reaches_it(self):
        self.language("en")
        self.catalog()
        pid = self.daily()["challenge"]["id"]
        self.page.focus("#catDailyGo")
        self.assertTrue(self.js("document.activeElement.id === 'catDailyGo'"))
        self.page.keyboard.press("Enter")
        self.page.wait_for_url(f"{self.base}/practice?p={pid}", timeout=15000)                                                       # a navigation: wait for it, do not poll through it
        self.page.wait_for_load_state("load")
        self.assertEqual(pid, self.js("new URLSearchParams(location.search).get('p')"))

    def test_nothing_overflows_the_page_and_the_card_stays_readable_in_both_themes(self):
        self.language("en")
        self.catalog()
        for width in (1400, 900):
            self.page.set_viewport_size({"width": width, "height": 900})
            self.assertTrue(self.js("document.documentElement.scrollWidth <= window.innerWidth"), width)
        self.page.set_viewport_size({"width": 600, "height": 900})
        self.assertTrue(self.js("(() => { const r = document.getElementById('catDaily').getBoundingClientRect(); return r.left >= 0 && r.right <= window.innerWidth; })()"))
        self.assertTrue(self.js("(() => { const c = document.getElementById('catDaily'); return c.scrollWidth <= c.clientWidth; })()"))                  # nothing sticks out of the card
        for _ in range(2):                                                                                                           # the dark and the light theme
            self.page.click("#themeBtn")
            colour, back = self.js("(() => { const c = getComputedStyle(document.querySelector('#catDaily .cat-why')); return [c.color, getComputedStyle(document.body).backgroundColor]; })()")
            self.assertNotEqual(colour, back)
            self.assertTrue(self.page.is_visible("#catDailyGo"))


# ---------------------------------------------------------------- the activity calendar on the history
class CalendarInTheBrowser(Seeded):
    def history(self, query=""):
        self.page.goto(f"{self.base}/history{query}")
        self.until("document.querySelectorAll('.cal-day, .empty').length > 0", 20, "the history")

    def seed_days(self):
        ids = [p["id"] for p in self.exercises()]
        for i in range(3):
            self.attempt(ids[i], back=0, clock=f"09:{i}0:00")                                                                       # today: three submissions...
        self.finish(back=0, clock="10:00:00", exam="e-today")                                                                       # ...and a simulation finished: four
        self.attempt(ids[3], back=1)                                                                                                 # yesterday: one
        for i in range(7):
            self.attempt(ids[4 + i], back=3, clock=f"08:{i}0:00")                                                                   # three days ago: seven
        for i in range(2):
            self.attempt(ids[12 + i], back=10, clock=f"08:{i}0:00")
        self.attempt(ids[15], back=30)
        self.finish(back=30, abandoned=1, clock="11:00:00", exam="e-abandoned")                                                     # finished with nothing sent: it does not count
        self.attempt(ids[16], back=200)                                                                                              # outside the 26 weeks
        return {0: 4, 1: 1, 3: 7, 10: 2, 30: 1}

    def cells(self):
        return self.js("Array.from(document.querySelectorAll('.cal-grid .cal-day')).map(e => ({date: e.dataset.date, n: Number(e.dataset.n), cls: e.className, title: e.getAttribute('title')}))")

    def test_the_squares_show_what_was_done_each_day_and_the_summary_says_it_in_words(self):
        seeded = self.seed_days()
        self.language("en")
        self.history()
        cells = self.cells()
        self.assertEqual(26 * 7, len(cells))
        first = TODAY - timedelta(days=TODAY.weekday() + 7 * 25)
        self.assertEqual([(first + timedelta(days=i)).isoformat() for i in range(182)], [c["date"] for c in cells])                 # Monday first, consecutive, ends this week
        self.assertEqual(0, self.js("new Date(document.querySelector('.cal-grid .cal-day').dataset.date + 'T00:00:00Z').getUTCDay() - 1"))   # a Monday
        by = {c["date"]: c for c in cells}
        level = {1: 1, 4: 3, 7: 4, 2: 2}
        for back, n in seeded.items():
            c = by[(TODAY - timedelta(days=back)).isoformat()]
            self.assertEqual(n, c["n"], back)
            self.assertIn(f"l{level[n]}", c["cls"].split(), back)
            word = "1 activity" if n == 1 else f"{n} activities"
            self.assertEqual(f"{long_en(TODAY - timedelta(days=back))} · {word}", c["title"], back)
        listed = {(TODAY - timedelta(days=b)).isoformat() for b in seeded}
        self.assertEqual(listed, {c["date"] for c in cells if c["n"]})                                                               # no other day shows anything
        self.assertEqual(set(), {c["date"] for c in cells if c["n"] == 0 and any(x in c["cls"].split() for x in ("l1", "l2", "l3", "l4"))})
        empty = next(c for c in cells if c["n"] == 0 and "future" not in c["cls"].split())
        self.assertTrue(empty["title"].endswith("· No activity"))
        self.assertEqual([TODAY.isoformat()], [c["date"] for c in cells if "today" in c["cls"].split()])
        future = [c for c in cells if "future" in c["cls"].split()]
        self.assertEqual(6 - TODAY.weekday(), len(future))                                                                          # the rest of this week
        self.assertTrue(all(c["title"] is None and c["date"] > TODAY.isoformat() for c in future))
        self.assertEqual("5 active days · current streak: 2 days · longest streak: 2 days", self.page.text_content(".cal-sum").strip())
        self.assertEqual(self.page.text_content(".cal-sum").strip(), self.page.get_attribute(".cal[role=img]", "aria-label"))        # the same in words for a reader
        self.assertEqual("Activity · last 26 weeks", self.page.text_content(".cal-panel h4").strip())
        self.assertEqual(5, self.page.locator(".cal-legend .cal-day").count())
        self.assertIn("Less", self.page.text_content(".cal-legend"))
        self.assertIn("More", self.page.text_content(".cal-legend"))
        self.assertEqual(["M", "", "W", "", "F", "", ""], self.js("Array.from(document.querySelectorAll('.cal-wd span')).map(e => e.textContent)"))
        months = self.js("Array.from(document.querySelectorAll('.cal-months span')).map(e => e.textContent)")
        self.assertTrue(set(months) <= set(MONTHS_EN), months)
        self.assertTrue(5 <= len(months) <= 7, months)                                                                              # 26 weeks span six months or so; the first name may be left out

    def test_a_day_after_today_is_not_drawn_as_a_square(self):
        self.seed_days()
        self.history()
        # a cell of a future day, made here so that the check does not depend on the day of the week: no fill and no border
        got = self.js("""(() => { const e = document.createElement('i'); e.className = 'cal-day future'; document.querySelector('.cal-grid').appendChild(e);
                          const s = getComputedStyle(e); const r = [s.backgroundColor, s.borderTopColor, s.borderLeftColor]; e.remove(); return r; })()""")
        self.assertEqual(["rgba(0, 0, 0, 0)"] * 3, got)
        empty = self.js("""(() => { const e = document.createElement('i'); e.className = 'cal-day'; document.querySelector('.cal-grid').appendChild(e);
                          const s = getComputedStyle(e); const r = s.backgroundColor; e.remove(); return r; })()""")
        self.assertNotEqual("rgba(0, 0, 0, 0)", empty)                                                                               # a day with no activity does have its square

    def test_the_same_calendar_in_spanish(self):
        self.seed_days()
        self.language("es")
        self.history()
        self.assertEqual("Actividad · últimas 26 semanas", self.page.text_content(".cal-panel h4").strip())
        self.assertEqual("5 días activos · racha actual: 2 días · mejor racha: 2 días", self.page.text_content(".cal-sum").strip())
        self.assertEqual(["L", "", "X", "", "V", "", ""], self.js("Array.from(document.querySelectorAll('.cal-wd span')).map(e => e.textContent)"))
        months = self.js("Array.from(document.querySelectorAll('.cal-months span')).map(e => e.textContent.replace('.', ''))")
        self.assertTrue(months and set(months) <= MONTHS_ES, months)
        today_cell = self.page.get_attribute(f".cal-day[data-date='{TODAY.isoformat()}']", "title")
        self.assertTrue(today_cell.endswith("· 4 actividades"), today_cell)
        self.assertIn("Menos", self.page.text_content(".cal-legend"))
        self.page.select_option("#langSel", "en")                                                                                    # and the language switch draws it again
        self.until("document.querySelector('.cal-panel h4').textContent.startsWith('Activity')", 10, "the calendar in English")

    def test_there_is_no_calendar_with_no_history_nor_in_the_report_of_one_simulation(self):
        self.history()
        self.assertEqual(0, self.page.locator(".cal-day").count())                                                                   # an empty history: the empty card
        self.assertEqual(1, self.page.locator(".card.empty").count())
        self.seed_days()
        self.finish(back=2, exam="20261201-100000-abcd")
        self.history()
        self.assertEqual(182, self.page.locator(".cal-grid .cal-day").count())
        self.page.goto(f"{self.base}/history?exam=20261201-100000-abcd")
        self.until("document.querySelectorAll('tr.click, .card.empty').length > 0", 20, "the report of one simulation")
        self.assertEqual(0, self.page.locator(".cal-day").count())                                                                   # attempts are left out of that report, and so is the calendar

    def test_a_history_with_only_simulations_also_has_its_calendar(self):
        self.finish(back=0, exam="e-a", clock="09:00:00")
        self.finish(back=1, exam="e-b", clock="09:00:00")
        self.history()
        cells = {c["date"]: c for c in self.cells()}
        self.assertEqual(1, cells[TODAY.isoformat()]["n"])
        self.assertEqual(1, cells[(TODAY - timedelta(days=1)).isoformat()]["n"])
        self.assertEqual(2, sum(1 for c in cells.values() if c["n"]))

    def test_the_five_levels_look_different_in_both_themes(self):
        self.seed_days()
        self.history()
        for _ in range(2):
            colours = self.js("Array.from(document.querySelectorAll('.cal-legend .cal-day')).map(e => getComputedStyle(e).backgroundColor)")
            self.assertEqual(5, len(set(colours)), colours)                                                                          # none, 1, 2 to 3, 4 to 6, 7 or more
            self.page.click("#themeBtn")
        today = self.js(f"getComputedStyle(document.querySelector(\".cal-day[data-date='{TODAY.isoformat()}']\")).outlineStyle")
        self.assertEqual("solid", today)                                                                                             # today is marked

    def test_nothing_overflows_the_page_and_a_narrow_screen_scrolls_the_grid_inside_its_panel(self):
        self.seed_days()
        self.history()
        self.assertTrue(self.js("document.documentElement.scrollWidth <= window.innerWidth"))
        self.page.set_viewport_size({"width": 1100, "height": 900})
        self.assertTrue(self.js("document.documentElement.scrollWidth <= window.innerWidth"))
        self.page.set_viewport_size({"width": 420, "height": 900})
        scrolls = self.js("(() => { const s = document.querySelector('.cal-scroll'); return [s.scrollWidth > s.clientWidth, getComputedStyle(s).overflowX]; })()")
        self.assertEqual([True, "auto"], scrolls)                                                                                    # the grid is wider than the phone: it scrolls on its own
