"""Spec 0014 in a real browser: the Paths view of the catalog over the real server and the ten paths that ship (the tests read them from the API, so they do
not break when one is added). The first class only reads; the second seeds what a person's history would hold (the history is data: each of its tests gets a
server of its own). The page's own Content-Security-Policy is in force."""
import json
import urllib.request
from urllib.parse import parse_qs, urlparse

from interview_lab.application.services import PROFILE
from tests.e2e.test_catalog import CatalogCase


def fmt_min(m):
    """What the page writes for a number of minutes."""
    return f"{m // 60} h" + (f" {m % 60} min" if m % 60 else "") if m >= 60 else f"{m} min"


class PathsCase(CatalogCase):
    def paths(self):
        with urllib.request.urlopen(self.base + "/api/paths") as r:
            return json.load(r)["paths"]

    def open_paths(self, query="?view=paths"):
        self.page.goto(f"{self.base}/catalog{query}")
        self.until("document.querySelectorAll('.path').length > 0", 20, "the paths")

    def open_card_ids(self):
        return self.js("Array.from(document.querySelectorAll('.path.open')).map(c => c.dataset.pathId)")

    def card(self, path_id):
        return self.page.locator(f".path[data-path-id='{path_id}']")


class PathsInTheBrowser(PathsCase):
    def test_every_path_is_a_card_with_its_facts_a_start_button_and_nothing_is_done_yet(self):
        api = self.paths()
        by_id = {p["id"]: p for p in self.exercises()}
        self.language("en")
        self.open_paths()
        self.assertGreaterEqual(len(api), 10)
        self.assertEqual([p["title"]["en"] for p in api], self.js("Array.from(document.querySelectorAll('.path h3')).map(h => h.textContent)"))
        for i, p in enumerate(api):
            card = self.page.locator(".path").nth(i)
            minutes = sum(by_id[e]["time_limit_min"] for e in p["exercises"])
            head = card.locator(".path-head .muted").inner_text()
            self.assertIn(f"{len(p['exercises'])} exercise", head, p["id"])
            self.assertIn(fmt_min(minutes), head, p["id"])
            self.assertEqual(p["summary"]["en"], card.locator(".path-sum").inner_text())
            self.assertEqual(f"/practice?p={p['exercises'][0]}", card.locator(".path-next").get_attribute("href"))        # nothing done: the next is the first
            self.assertTrue(card.locator(".path-next").inner_text().startswith("Start:"), p["id"])
            self.assertIn(f"0 of {len(p['exercises'])} solved", card.locator(".path-foot .muted").inner_text())
        self.assertIn(f"0 of {len(api)} paths completed", self.page.inner_text("#catPaths .cat-count"))
        self.assertEqual(0, self.page.locator(".path.open").count())                                                    # no path is open by itself

    def test_the_two_views_the_open_path_and_the_address(self):
        api = self.paths()
        first, second = api[0], api[1]
        self.catalog()
        self.assertEqual(2, self.page.locator("#catViews [data-view]").count())
        self.assertEqual("true", self.page.get_attribute("[data-view='exercises']", "aria-pressed"))
        self.assertEqual("false", self.page.get_attribute("[data-view='paths']", "aria-pressed"))
        self.page.click("[data-view='paths']")
        self.assertEqual({"view": ["paths"]}, self.query())
        self.assertTrue(self.page.is_hidden("#catEx"))
        self.assertTrue(self.page.is_visible("#catPaths"))
        self.assertEqual("true", self.page.get_attribute("[data-view='paths']", "aria-pressed"))
        self.page.click(f"[data-path='{first['id']}']")                                                                 # open one: its exercises, in order and numbered
        self.assertEqual({"view": ["paths"], "path": [first["id"]]}, self.query())
        self.assertEqual(first["exercises"], self.js("Array.from(document.querySelectorAll('.path.open .cat-row')).map(r => r.dataset.id)"))
        numbers = self.js("Array.from(document.querySelectorAll('.path.open .cat-row .cat-title')).map(a => a.textContent.split(' ')[0])")
        self.assertEqual([f"{n}." for n in range(1, len(first["exercises"]) + 1)], numbers)
        self.assertEqual(0, self.page.locator(".path.open .cat-tags").count())                                          # no topic buttons inside a path
        button = self.page.locator(f"[data-path='{first['id']}']")
        self.assertEqual("true", button.get_attribute("aria-expanded"))
        self.assertEqual(1, self.page.locator("#" + button.get_attribute("aria-controls")).count())                     # what it controls exists
        self.assertTrue(self.js("(id) => document.activeElement.dataset.path === id", first["id"]))                       # and the keyboard stayed on it
        self.page.click(f"[data-path='{second['id']}']")                                                                # opening another closes the first
        self.assertEqual([second["id"]], self.open_card_ids())
        self.assertEqual("false", self.page.get_attribute(f"[data-path='{first['id']}']", "aria-expanded"))
        self.page.click(f"[data-path='{second['id']}']")                                                                # the same again: closed
        self.assertEqual([], self.open_card_ids())
        self.assertEqual({"view": ["paths"]}, self.query())
        self.page.click(f"[data-path='{second['id']}']")
        self.page.click("[data-view='exercises']")                                                                      # back to the list: the path is closed and the address clean
        self.assertEqual({}, self.query())
        self.assertTrue(self.page.is_visible("#catEx"))
        self.assertTrue(self.page.is_hidden("#catPaths"))

    def test_the_address_restores_the_view_and_ignores_what_it_does_not_know(self):
        api = self.paths()
        target = api[2]
        self.open_paths(f"?path={target['id']}")                                                                        # a path alone: it is the paths view, with that path open
        self.assertEqual({"view": ["paths"], "path": [target["id"]]}, self.query())
        self.assertEqual([target["id"]], self.open_card_ids())
        self.page.reload()
        self.until("document.querySelectorAll('.path').length > 0", 20, "the paths after a reload")
        self.assertEqual([target["id"]], self.open_card_ids())
        self.catalog("?path=no-such-path")                                                                              # an unknown path: ignored, and the list is what shows
        self.assertEqual({}, self.query())
        self.assertTrue(self.page.is_visible("#catEx"))
        self.open_paths("?view=paths&path=BAD%20ID%21")                                                                 # not even an id: the paths view, nothing open
        self.assertEqual({"view": ["paths"]}, self.query())
        self.assertEqual([], self.open_card_ids())
        self.catalog("?view=bogus")
        self.assertEqual({}, self.query())
        self.open_paths("?view=paths")                                                                                  # remembered for a visit with no address, like the filters
        self.page.goto(f"{self.base}/catalog")
        self.until("document.querySelectorAll('.path').length > 0", 20, "the remembered view")
        self.assertEqual({"view": ["paths"]}, self.query())

    def test_clearing_the_filters_of_the_list_does_not_throw_away_the_view(self):
        self.catalog("?q=hash&module=coding")
        self.page.click("[data-view='paths']")
        self.page.click("[data-view='exercises']")
        self.assertEqual({"q": ["hash"], "module": ["coding"]}, self.query())                                           # the filters survive a visit to the paths
        self.page.click("#catClear")
        self.assertEqual({}, self.query())

    def test_with_no_paths_there_is_no_button_and_a_failed_request_never_hides_the_exercises(self):
        self.page.route("**/api/paths", lambda route: route.fulfill(status=200, content_type="application/json", body='{"paths": []}'))
        self.catalog("?view=paths")
        self.assertTrue(self.page.is_hidden("#catViews"))
        self.assertTrue(self.page.is_visible("#catEx"))
        self.assertEqual({}, self.query())                                                                              # the address was cleaned
        self.page.unroute("**/api/paths")
        self.page.route("**/api/paths", lambda route: route.fulfill(status=500, content_type="application/json", body='{"error": "internal error"}'))
        self.catalog("?view=paths")
        self.assertTrue(self.page.is_hidden("#catViews"))
        self.assertGreater(len(self.ids()), 0)
        self.page.unroute("**/api/paths")
        self.page.route("**/api/paths", lambda route: route.fulfill(status=200, content_type="application/json", body='{"paths": "nope"}'))
        self.catalog("?view=paths")                                                                                     # nonsense from the server is nothing, not an error
        self.assertTrue(self.page.is_hidden("#catViews"))

    def test_a_path_whose_exercises_the_page_does_not_know_is_not_shown(self):
        real = self.paths()[0]
        body = json.dumps({"paths": [{"id": "ghost", "order": 1, "title": {"en": "Ghost"}, "summary": {"en": "x"}, "exercises": ["no-such-1", "no-such-2", "no-such-3"]},
                                     {"id": real["id"], "order": 2, "title": real["title"], "summary": real["summary"], "exercises": ["no-such-1"] + real["exercises"][:3]}]})
        self.page.route("**/api/paths", lambda route: route.fulfill(status=200, content_type="application/json", body=body))
        self.open_paths()
        self.assertEqual([real["id"]], self.js("Array.from(document.querySelectorAll('.path')).map(c => c.dataset.pathId)"))
        self.page.click(f"[data-path='{real['id']}']")
        self.assertEqual(real["exercises"][:3], self.js("Array.from(document.querySelectorAll('.path.open .cat-row')).map(r => r.dataset.id)"))     # only the ones that exist
        ghosts = json.dumps({"paths": [{"id": "ghost", "order": 1, "title": {"en": "Ghost"}, "summary": {"en": "x"}, "exercises": ["no-such-1", "no-such-2", "no-such-3"]}]})
        self.page.unroute("**/api/paths")
        self.page.route("**/api/paths", lambda route: route.fulfill(status=200, content_type="application/json", body=ghosts))
        self.catalog("?view=paths")                                                                                     # every path is a ghost: there are no paths, so no button
        self.assertTrue(self.page.is_hidden("#catViews"))
        self.assertTrue(self.page.is_visible("#catEx"))

    def test_the_rules_on_data_of_their_own(self):
        self.catalog()
        out = self.js("""() => {
          const row = (id, state, min) => ({p: {id, title: id, time_limit_min: min}, state});
          const s = r => [r.total, r.solved, r.attempted, r.fresh, r.minutes, r.next && r.next.p.id, r.started];
          return {
            mixed: s(pathStats([row('a', 'solved', 10), row('b', 'attempted', 15), row('c', 'new', 20)])),
            none: s(pathStats([row('a', 'new', 10), row('b', 'new', 10)])),
            all: s(pathStats([row('a', 'solved', 10), row('b', 'solved', 10)])),
            hole: s(pathStats([row('a', 'new', 10), row('b', 'solved', 10), row('c', 'attempted', 10)])),
            started: s(pathStats([row('a', 'solved', 5), row('b', 'solved', 5), row('c', 'new', 5)])),
            onlyAttempted: s(pathStats([row('a', 'attempted', 5), row('b', 'new', 5)])),
            empty: s(pathStats([])),
            noTime: s(pathStats([{p: {id: 'a', title: 'a'}, state: 'new'}])),
            fmt: [0, 1, 45, 59, 60, 61, 90, 135, 600].map(fmtMin),
            pick: [pick({es: 'A', en: 'B'}), pick({en: 'B'}), pick({es: 'A'}), pick({}), pick(null), pick('x'), pick(5)],
            sane: [sane({view: 'paths', path: 'sql-essentials'}), sane({view: 'x', path: '../x'}), sane({path: 'A'.repeat(50)}), sane({path: 'a'.repeat(41)}), sane({path: 'a'.repeat(40)})]
          };
        }""")
        self.assertEqual([3, 1, 1, 1, 45, "b", True], out["mixed"])                      # the first that is not solved: an attempted one before the later ones
        self.assertEqual([2, 0, 0, 2, 20, "a", False], out["none"])                      # nothing done: it starts with the first
        self.assertEqual([2, 2, 0, 0, 20, None, True], out["all"])                       # all solved: no next
        self.assertEqual([3, 1, 1, 1, 30, "a", True], out["hole"])                       # the first one, though later ones are done: the order is the path's
        self.assertEqual([3, 2, 0, 1, 15, "c", True], out["started"])
        self.assertEqual([2, 0, 1, 1, 10, "a", True], out["onlyAttempted"])                 # something attempted is something started, though nothing is solved
        self.assertEqual([0, 0, 0, 0, 0, None, False], out["empty"])
        self.assertEqual([1, 0, 0, 1, 0, "a", False], out["noTime"])                     # an exercise with no time limit counts zero minutes
        self.assertEqual(["0 min", "1 min", "45 min", "59 min", "1 h", "1 h 1 min", "1 h 30 min", "2 h 15 min", "10 h"], out["fmt"])
        self.assertEqual(["B", "B", "A", "", "", "", ""], out["pick"])                   # the page's language, else the other one, else nothing
        views = [{k: v[k] for k in ("view", "path")} for v in out["sane"]]
        self.assertEqual([{"view": "paths", "path": "sql-essentials"}, {"view": "exercises", "path": ""}, {"view": "exercises", "path": ""}, {"view": "exercises", "path": ""},
                          {"view": "exercises", "path": "a" * 40}], views)

    def test_the_language_can_be_switched_in_the_paths_view_and_the_open_path_stays_open(self):
        api = self.paths()
        self.language("en")
        self.open_paths(f"?path={api[0]['id']}")
        self.assertEqual(api[0]["title"]["en"], self.page.inner_text(".path h3 >> nth=0"))
        english = self.page.inner_text(".cat-intro")
        self.page.select_option("#langSel", "es")
        self.until(f"document.querySelector('.path h3').textContent === {json.dumps(api[0]['title']['es'])}", 5, "the Spanish title")
        self.assertNotEqual(english, self.page.inner_text(".cat-intro"))
        self.assertEqual([api[0]["id"]], self.open_card_ids())
        self.assertEqual(api[0]["summary"]["es"], self.page.inner_text(".path-sum >> nth=0"))
        self.assertEqual("Rutas", self.page.inner_text("[data-view='paths']"))


class PathsWithProgressInTheBrowser(PathsCase):
    fresh = True                                                                           # what the person has done is data: each test starts with none

    def seed(self, solved=(), attempted=()):
        for n, pid in enumerate(solved):
            self.handlers.history.history.record_attempt(PROFILE, {"problem_id": pid, "kind": "code", "attempted_at": f"2026-12-0{1 + n % 5} 10:0{n % 10}:00", "score": 100, "max": 100, "passed": 3, "total": 3})
        for n, pid in enumerate(attempted):
            self.handlers.history.history.record_attempt(PROFILE, {"problem_id": pid, "kind": "code", "attempted_at": f"2026-12-06 11:0{n % 10}:00", "score": 40, "max": 100, "passed": 1, "total": 3})

    def exercises_of(self, path_id):
        return next(p["exercises"] for p in self.paths() if p["id"] == path_id)

    def test_start_continue_and_completed_with_their_numbers_and_the_exercise_to_go_to(self):
        sql, containers, classic, streams = (self.exercises_of(i) for i in ("sql-essentials", "containers-in-production", "classic-structures", "streams-and-lambdas"))
        self.seed(solved=[sql[0], sql[1]] + containers + [classic[2], classic[3]], attempted=[sql[2]])
        self.language("en")
        self.open_paths()
        total = len(self.paths())
        self.assertIn(f"1 of {total} paths completed", self.page.inner_text("#catPaths .cat-count"))                    # only the containers path is all solved

        card = self.card("sql-essentials")                                                                              # two solved, one attempted: continue with the attempted one
        self.assertIn("2 of 7 solved", card.locator(".path-foot .muted").inner_text())
        self.assertEqual(f"/practice?p={sql[2]}", card.locator(".path-next").get_attribute("href"))
        self.assertTrue(card.locator(".path-next").inner_text().startswith("Continue:"))
        self.assertEqual(["width:28.57%", "width:14.29%"], [card.locator(".cat-bar i.s").get_attribute("style"), card.locator(".cat-bar i.a").get_attribute("style")])

        card = self.card("containers-in-production")                                                                    # all solved: completed, and no link
        self.assertEqual(1, self.page.locator(".path.done").count())
        self.assertIn("Path completed", card.inner_text())
        self.assertEqual(0, card.locator(".path-next").count())
        self.assertIn("4 of 4 solved", card.locator(".path-foot .muted").inner_text())

        card = self.card("classic-structures")                                                                          # the later ones are done but the first is not: the path's order wins
        self.assertEqual(f"/practice?p={classic[0]}", card.locator(".path-next").get_attribute("href"))
        self.assertTrue(card.locator(".path-next").inner_text().startswith("Continue:"))

        card = self.card("streams-and-lambdas")                                                                         # nothing done: start with the first
        self.assertEqual(f"/practice?p={streams[0]}", card.locator(".path-next").get_attribute("href"))
        self.assertTrue(card.locator(".path-next").inner_text().startswith("Start:"))

    def test_the_open_path_shows_the_state_and_the_best_score_of_each_step_in_order(self):
        sql = self.exercises_of("sql-essentials")
        self.seed(solved=[sql[0], sql[1]], attempted=[sql[2]])
        self.open_paths("?path=sql-essentials")
        rows = self.page.locator(".path.open .cat-row")
        self.assertEqual(len(sql), rows.count())
        classes = [rows.nth(i).get_attribute("class") for i in range(rows.count())]
        self.assertEqual(["solved", "solved", "attempted"] + ["new"] * (len(sql) - 3), [c.split("st-")[1] for c in classes])
        self.assertEqual(["100/100", "100/100", "40/100"], [rows.nth(i).locator(".cat-score").inner_text() for i in range(3)])
        self.assertEqual(0, rows.nth(3).locator(".cat-score").count())                                                  # not started: no score
        self.page.click(f".path.open .cat-row[data-id='{sql[3]}'] .cat-title")                                          # a step is a link to its exercise
        self.page.wait_for_url(f"**/practice?p={sql[3]}")

    def test_the_summary_of_the_page_and_the_exercises_view_agree_with_the_paths_view(self):
        sql = self.exercises_of("sql-essentials")
        self.seed(solved=sql)
        self.open_paths()
        self.assertEqual(f"{len(sql)} of {len(sql)} solved", self.page.inner_text(".path[data-path-id='sql-essentials'] .path-foot .muted"))
        self.assertIn(f"{len(sql)} of", self.page.inner_text("#catSum"))                                                # the summary card above the views counts them too
        self.catalog("?state=solved")
        self.assertEqual(set(sql), set(self.ids()))

    def test_a_path_of_your_own_is_listed_and_html_in_it_is_shown_as_text(self):
        folder = self.handlers.s.home / "paths"
        folder.mkdir(parents=True)
        title_en, summary_en = "<b>Mine</b> & <i>yours</i>", "<img src=x onerror=alert(1)> my own path"
        mine = [p["id"] for p in self.exercises()][:3]
        (folder / "zz-mine.json").write_text(json.dumps({"id": "zz-mine", "order": 9999, "title": {"es": "<b>Mía</b>", "en": title_en}, "summary": {"es": "x", "en": summary_en},
                                                         "exercises": mine}), encoding="utf-8")
        self.language("en")
        self.open_paths("?path=zz-mine")
        self.assertEqual("zz-mine", self.open_card_ids()[0])
        self.assertEqual(title_en, self.page.inner_text(".path.open h3"))
        self.assertEqual(summary_en, self.page.inner_text(".path.open .path-sum"))
        self.assertEqual(0, self.page.locator(".path.open h3 *, .path.open .path-sum *, #catPaths img").count())        # nothing in the texts became markup (the bars use <i>, so the texts are looked at)
        self.assertEqual(mine, self.js("Array.from(document.querySelectorAll('.path.open .cat-row')).map(r => r.dataset.id)"))
        self.assertEqual({"view": ["paths"], "path": ["zz-mine"]}, parse_qs(urlparse(self.page.url).query))


if __name__ == "__main__":
    import unittest
    unittest.main()
