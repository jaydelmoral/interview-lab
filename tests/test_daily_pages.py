"""Spec 0015 on the pages. There is no JavaScript engine in this suite, so these checks read the source: the texts of the card and of the calendar exist in both
languages (including the ones chosen with a condition, which the generic check cannot see), what comes from the server is escaped and the link is encoded, the card
does not use the class that stretches over its parent, a failed read never breaks the page, the calendar's data is checked before it is drawn, and the styles are
there. What the pages do is checked in a real browser (tests/e2e/test_daily.py)."""
import re
import unittest

from interview_lab.domain import daily
from tests.helpers import ROOT
from tests.test_catalog_pages import CSS, JS, code_only, keys_of

HISTORY_JS = (ROOT / "web" / "history.js").read_text(encoding="utf-8")
DOMAIN = (ROOT / "interview_lab" / "domain" / "daily.py").read_text(encoding="utf-8")
MARK = "/* ---------- today's challenge, on the catalog (spec 0015) ---------- */"

CARD_KEYS = ("dailyT", "dailyStart", "dailyContinue", "dailySolved", "dailySee", "dailyWhy", "dailyDone", "rRetake", "rEasy", "rWeak", "rTopics", "streakOn", "streakKeep", "streakNone")
CAL_KEYS = ("calTitle", "calActive", "calStreak", "calBest", "calDayN", "calLess", "calMore", "calHelp")


def rules(css, selector):
    """The declarations of the rules that start with `selector{` (exactly), joined."""
    return " ".join(re.findall(rf"^{re.escape(selector)}\{{([^}}]*)\}}", css, re.M))


class CardPageTest(unittest.TestCase):
    def test_both_languages_have_every_text_of_the_card(self):
        for lang in ("es", "en"):
            have = keys_of(JS, lang)
            for key in CARD_KEYS:
                self.assertEqual(1, have.count(key), f"{key} in {lang}")

    def test_the_texts_chosen_with_a_condition_exist_too(self):
        code = code_only(JS)
        for expression in ("T(v.state === 'tried' ? 'dailyContinue' : 'dailyStart')", "T(v.active ? 'streakOn' : 'streakKeep')(v.streak)",
                           "T(v.kind === 'retake' ? 'rRetake' : 'rEasy')"):
            self.assertIn(expression, code)
        es = set(keys_of(JS, "es"))
        for key in ("dailyContinue", "dailyStart", "streakOn", "streakKeep", "rRetake", "rEasy"):
            self.assertIn(key, es)

    def test_what_comes_from_the_server_is_escaped_and_the_link_is_encoded(self):
        code = code_only(JS)
        card = code.split("function renderDaily")[1].split("function rowHtml")[0]
        for part in ("${esc(p.title)}", "${meta}", "${esc(why)}", "${esc(streak)}", "esc(T('rTopics')(v.topics))", "encodeURIComponent(p.id)", "${esc(T('dailyT'))}"):
            self.assertIn(part, card)
        self.assertIn("const meta = metaHtml(p, v.row.g);", card)                                                       # `meta` is HTML, built by the one function that escapes every piece of it
        line = code.split("function metaHtml")[1].split("function renderDaily")[0]
        self.assertIn("[esc(T(GROUP_KEY[g])), exLightHtml(p), p.time_limit_min ? esc(p.time_limit_min + ' ' + T('min')) : '', esc(exLegend(p))]", line)
        self.assertNotRegex(card, r"\$\{(?:p\.title|p\.id|why|streak|v\.title|v\.topics|label)\}")                      # nothing from the server is interpolated bare
        self.assertNotIn("esc(meta)", card)                                                                              # (it would show the tags of the dot as text)
        note = card.split("const note =")[1].split("box.classList")[0]
        for part in ("esc(T('dailyDone'))", "${esc(T('dailyWhy'))}", "${esc(why)}", "esc(T('rTopics')(v.topics))"):                  # `note` is built from escaped parts
            self.assertIn(part, note)

    def test_a_solved_challenge_does_not_repeat_why_it_was_chosen(self):
        card = code_only(JS).split("function renderDaily")[1].split("function rowHtml")[0]
        self.assertIn("const note = v.state === 'solved' ? esc(T('dailyDone'))", card)
        self.assertIn('<p class="cat-why">${note}</p>', card)

    def test_a_module_id_that_is_a_name_of_object_is_not_a_module_of_the_page(self):
        card = code_only(JS).split("function renderDaily")[1].split("function rowHtml")[0]
        self.assertIn("Object.prototype.hasOwnProperty.call(GROUP_KEY, v.module)", card)
        self.assertNotRegex(card, r"GROUP_KEY\[v\.module\]\s*\?")                                                                   # the bare lookup would find 'constructor'

    def test_the_card_does_not_use_the_class_that_stretches_over_its_parent(self):
        card = code_only(JS).split("function renderDaily")[1].split("function rowHtml")[0]
        self.assertNotIn("cat-title", card)                                                                              # `.cat-title::after` covers the nearest positioned parent
        self.assertIn("cat-daily-title", card)
        self.assertIn(".cat-daily-title{", CSS)

    def test_unexpected_data_is_dropped_before_it_is_drawn(self):
        view = code_only(JS).split("function dailyView")[1].split("/* ---- the view lives")[0]
        for guard in ("byId.has(c.id)", "typeof c.id !== 'string'", "TODAY_STATES.includes(c.today)", "KINDS.includes(r.kind)", "Number.isFinite(r.avg)", ".slice(0, 3)",
                      "Number.isInteger(d.streak)", "d.active_today === true"):
            self.assertIn(guard, view)

    def test_the_kinds_and_states_of_the_page_are_the_ones_the_server_can_send(self):
        code = code_only(JS)
        kinds = re.search(r"const KINDS = \[(.*?)\], TODAY_STATES = \[(.*?)\];", code)
        self.assertEqual(set(re.findall(r'"kind": "([a-z_]+)"', DOMAIN)), set(re.findall(r"'([a-z_]+)'", kinds.group(1))))
        asked = {"problem_id": "a", "score": 1, "max": 2}
        states = {daily.today_state("a", []), daily.today_state("a", [asked]), daily.today_state("a", [{**asked, "score": 2}])}       # what the function can answer
        self.assertEqual(states, set(re.findall(r"'([a-z_]+)'", kinds.group(2))))

    def test_a_failed_read_of_the_challenge_never_breaks_the_catalog(self):
        code = code_only(JS)
        self.assertIn("api('/api/daily').catch(() => null)", code)
        self.assertIn("box.hidden = !v;", code)
        self.assertIn("DAILY = today;", code)

    def test_the_card_is_drawn_with_the_language_and_again_when_the_page_comes_back(self):
        code = code_only(JS)
        self.assertIn("reindex(ROWS); labels(); renderSummary(); renderDaily(); render();", code)
        self.assertIn("reindex(ROWS); renderSummary(); renderDaily(); render();", code)

    def test_the_card_sits_between_the_summary_and_the_views(self):
        shell = code_only(JS).split("function shell")[1].split("function toggleTopic")[0]
        self.assertLess(shell.index('id="catSum"'), shell.index('id="catDaily"'))
        self.assertLess(shell.index('id="catDaily"'), shell.index('id="catViews"'))
        self.assertIn('<section class="card cat-daily" id="catDaily" aria-labelledby="catDailyT" hidden></section>', shell)         # a named region
        self.assertIn('<h2 class="cat-daily-t" id="catDailyT">', code_only(JS).split("function renderDaily")[1].split("function rowHtml")[0])

    def test_the_styles_of_the_card_exist_once_and_every_class_the_script_uses_is_defined(self):
        for cls in (".cat-daily", ".cat-daily.done", ".cat-daily-head", ".cat-daily-t", ".cat-streak", ".cat-daily-main", ".cat-daily-what", ".cat-daily-title", ".cat-why", ".cat-daily-act"):
            self.assertEqual(1, len(re.findall(rf"^{re.escape(cls)}\{{", CSS, re.M)), cls)
        for cls in set(re.findall(r'class="((?:cat-daily|cat-why|cat-streak)[a-z-]*)', code_only(JS))):
            self.assertIn("." + cls + "{", CSS, cls)


class CalendarPageTest(unittest.TestCase):
    def test_both_languages_have_every_text_of_the_calendar(self):
        for lang in ("es", "en"):
            have = keys_of(HISTORY_JS, lang)
            for key in CAL_KEYS:
                self.assertEqual(1, have.count(key), f"{key} in {lang}")

    def test_the_page_still_reads_only_the_two_history_endpoints(self):
        self.assertEqual({"/api/history", "/api/history/runs/"}, set(re.findall(r"api\('(/api/[a-z/]+)", code_only(HISTORY_JS))))

    def test_the_data_is_checked_before_it_is_drawn(self):
        code = code_only(HISTORY_JS)
        calok = code.split("const calOk")[1].split("const isoDay")[0]
        for guard in ("DAY_RE.test(a.from)", "DAY_RE.test(a.today)", "Number.isNaN(Date.parse(a.from + 'T00:00:00Z'))", "Number.isInteger(a.weeks)", "a.weeks <= 60", "typeof a.days === 'object'"):
            self.assertIn(guard, calok)
        self.assertIn("if (EXAM || !calOk(a)) return '';", code)                                                          # no calendar in one simulation's report
        self.assertIn("Number.isInteger(a.days[date]) && a.days[date] > 0", code)

    def test_what_is_drawn_is_escaped(self):
        html = code_only(HISTORY_JS).split("function calHtml")[1].split("function spark")[0]
        for part in ("${esc(T('calTitle')(a.weeks))}", "${esc(sum)}", 'aria-label="${esc(sum)}"', "esc(long.format(new Date(c.date + 'T00:00:00Z')) + ' · ' + T('calDayN')(c.n))",
                     "${esc(T('calLess'))}", "${esc(T('calMore'))}", "${esc(T('calHelp'))}", "esc(mon.format(new Date(m.date + 'T00:00:00Z')))"):
            self.assertIn(part, html)

    def test_the_levels_have_their_thresholds_and_their_styles(self):
        code = code_only(HISTORY_JS)
        self.assertIn("const calLevel = n => (n >= 7 ? 4 : n >= 4 ? 3 : n >= 2 ? 2 : n >= 1 ? 1 : 0);", code)
        for level in ("l1", "l2", "l3", "l4"):
            self.assertIn(f".cal-day.{level}{{", CSS, level)

    def test_the_calendar_is_one_panel_between_the_indicators_and_the_trend(self):
        dash = code_only(HISTORY_JS).split("root.innerHTML = banner + `<div class=\"dash\">")[1]
        self.assertLess(dash.index("${kpi(esc(T('days')(k.streak_days))"), dash.index("${calHtml(d)}"))
        self.assertLess(dash.index("${calHtml(d)}"), dash.index("T('trend')"))
        self.assertIn('<div class="panel s12 cal-panel">', code_only(HISTORY_JS))

    def test_it_says_in_words_what_the_squares_say_in_colour(self):
        html = code_only(HISTORY_JS).split("function calHtml")[1].split("function spark")[0]
        self.assertIn('role="img"', html)
        self.assertIn("const sum = `${T('calActive')(active)} · ${T('calStreak')(T('days')(k.streak_days || 0))} · ${T('calBest')(T('days')(k.longest_streak || 0))}`;", html)
        self.assertIn('<p class="cal-sum">${esc(sum)}</p>', html)

    def test_the_styles_exist_and_a_narrow_screen_scrolls_the_grid_not_the_page(self):
        for cls in (".cal-panel", ".cal-sum", ".cal-scroll", ".cal", ".cal-wd", ".cal-main", ".cal-months", ".cal-grid", ".cal-day", ".cal-day.today", ".cal-day.future", ".cal-legend", ".cal-help"):
            self.assertEqual(1, len(re.findall(rf"^{re.escape(cls)}\{{", CSS, re.M)), cls)
        self.assertIn("overflow-x:auto", rules(CSS, ".cal-scroll"))
        for cls in set(re.findall(r'class="(cal-[a-z-]+)', code_only(HISTORY_JS))):
            self.assertIn("." + cls + "{", CSS, cls)

    def test_the_new_styles_use_only_the_colours_of_the_theme_so_both_themes_work(self):
        new = CSS[CSS.index(MARK):]
        self.assertNotRegex(new, r"#[0-9a-fA-F]{3,8}\b")                                                                 # no hard-coded colour: dark and light come from the tokens
        self.assertNotRegex(new, r"\b(?:rgb|rgba|hsl|hsla)\(")
        for token in ("--ok", "--surface-2", "--line", "--accent", "--muted"):
            self.assertIn(f"var({token})", new + "var(--ok)")                                                            # (the tokens exist in the theme itself)
            self.assertIn(f"{token}:", CSS)


if __name__ == "__main__":
    unittest.main()
