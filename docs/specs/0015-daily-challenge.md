# Spec 0015: Today's challenge, the streak and the activity calendar (phase 3, step 4)

- **Status:** Scope approved by the owner on 2026-12-04 (chat: "do 1 to 4"; item 4 is phase 3 of his prompt of 2026-12-02: "Daily challenge and streak: one problem suggested each day according to my weak topics, and an activity calendar in History"). The written spec has not been reviewed by him; the defaults in *Open questions* are mine. "Review what I missed" is the next batch (spec 0016), so that each batch stays one thing. Built, and checked in a real browser (Chromium, spec 0010); merged to `main` on 2026-12-07 with his OK ("yes, push it, merge it and restart").
- **Date:** 2026-12-07
- **Owner:** Javier Morales Barrera

## Context
The catalog (spec 0013) and the paths (spec 0014) answer *what is there* and *in which order*. They do not answer *what should I practise today*, nor *am I being consistent*. The History page already has two facts that point there: a **streak** (a number) and the **topics you miss most** (a list). Neither reaches the practice side, and a streak as one number does not show a habit: a person cannot see the week they skipped, or that they practise every other day.

## Goals
1. **`GET /api/daily`**: one exercise suggested for today, **why** it was chosen, whether it is done today, and the streak.
2. **A "Today's challenge" card at the top of the catalog**: the exercise (title, module, difficulty, time), the reason in one sentence, the streak, and one button: *Start*, *Continue* or, once solved, *Solved today*.
3. **An activity calendar in History**: the last 26 weeks, one square per day, darker with more activity, with the same information as text (active days, current streak, longest streak). The History page is where the prompt asked for it.
4. **The data of the calendar** comes with `GET /api/history`, which gains an `activity` object and `kpis.longest_streak`. Nothing that is there changes.

## Non-goals
Reminders or notifications (the app never reaches out to the person); badges, points or rankings; **"review what I missed"** (spec 0016); a streak that needs the challenge itself (the streak stays what the History KPI already is: any activity); saving the challenge in a table; choosing the difficulty or the topic of the challenge; paging back through the calendar by month; changing the existing History KPIs or panels.

## Decisions
**The challenge is computed, not stored.** It is a pure function of the history *as it was at the start of today* (attempts and finished simulations from before today) and of the date. Consequences, all wanted: it does not change during the day (solving it does not make another one appear); it needs no new table, no migration and no clock job; the same history gives the same answer, so it is testable with plain data.

**The rules**, the first that applies. An exercise counts as *left* when it is not solved.
1. **Retake.** Some exercises were attempted and never solved. The challenge is one of those, the ones closest to solved first (best score over maximum), then the suggested order. Reason: `retake`.
2. **Weak module.** The simulations have modules (SQL, coding, DevOps…) with an average. Take the weakest module whose average is **below the passing line (60)** and that has exercises left; the challenge is one of those exercises, the easiest first, then the suggested order. The module of a simulation is matched to the module of the exercises by the same id, except three that differ and are mapped on purpose: `sql` → `sql-lab`, `microservices` → `microservices-lab`, `devops` → `containers-lab`. Reason: `weak_module`, with the module's title and average.
3. **Start easy.** Otherwise, the easiest exercises left, then the suggested order. An exercise with no difficulty (the quiz) comes after the others. Reason: `start_easy`.

**Topics you miss.** In each rule, an exercise whose tags include topics the person missed in simulations (the "topics you miss most" of History, weighted by how many times) goes first. The reason lists up to three of them (`topics`). Real tags of missed questions rarely match the tags of the exercises, which is why the module rule exists too.

**The day chooses.** The ranking of the rule that applied is cut to its first five; the day picks one: `ordinal(day) mod n`. The challenge therefore moves every day through what matters most, and a person who skips a day gets another one, not a reproach. With nothing left to solve there is no challenge (`challenge: null`) and the card is not shown.

**Done today.** From the attempts made *today* on that exercise: `solved` when one earned every point, `tried` when there is any, `pending` otherwise.

**The streak** is the existing one: consecutive days with any activity (an exercise submitted, a simulation finished with something sent), counted back from today, or from yesterday when today has none yet. `active_today` says whether today already counts, so the card can say "practise today to keep it".

**The response.**
```json
{"day": "2026-12-07", "streak": 3, "active_today": false,
 "challenge": {"id": "sql-001-vip-customers", "today": "pending",
               "reason": {"kind": "weak_module", "module": "sql-lab", "title": "SQL…", "avg": 0.0, "topics": []}}}
```
`reason.kind` is `retake`, `weak_module` or `start_easy`; `module`, `title` and `avg` only come with `weak_module`; `topics` is a list that may be empty. The server sends codes and facts, never sentences: the page writes the reason in its language. The page finds the title, difficulty and time of the exercise in `GET /api/problems`, as the catalog does.

**The calendar.** `GET /api/history` gains `activity: {today, from, weeks, days}`: `weeks` is 26, `from` is the Monday that starts the window (so the current week is the last column), `days` maps `YYYY-MM-DD` to the number of things done that day, only for days with some: **exercises submitted plus simulations finished** (a simulation finished with nothing sent does not count, as with the streak). It also gains `kpis.longest_streak`, the longest run of consecutive days with activity in the whole history. The page draws 26 columns by 7 rows, Monday first; the days after today in the current week are empty. Five levels: none, 1, 2 to 3, 4 to 6, 7 or more. Each square has a text with its date and count (the hover), the day of today is outlined, and above the grid a line says the same in words (active days, current streak, longest streak) so that no information is only a colour. The calendar is hidden in the report of a single simulation (`?exam=`), where attempts are left out, and while there is no history at all.

**Where it lives.** The card, on the catalog page (the practice side: the person is choosing what to do). The calendar, on the History page. The Home page is the "build a simulation" door and is not touched.

## Acceptance criteria
1. `GET /api/daily` answers `{day, streak, active_today, challenge}` and only reads (POST and DELETE are 404 or 405).
2. With no history the challenge is an exercise that is left, its reason is `start_easy`, and it is one of the five easiest.
3. With exercises attempted and not solved, the challenge is one of them and the reason is `retake`; solved ones are never chosen.
4. With nothing to retake and a simulation module below 60 that has exercises left, the challenge belongs to the weakest such module (`weak_module`, with its title and average); a module at or above 60 is ignored; the three mapped ids work; a weak module with no exercises left is skipped for the next one.
5. Inside each rule, exercises with missed topics go first, and `topics` names up to three of them, most missed first.
6. The challenge depends only on the history before today and on the date: two calls on one day agree; submitting anything today, or finishing a simulation today, does not change it; on consecutive days it walks through the first five of the ranking.
7. `today` is `solved`, `tried` or `pending` from today's attempts on that exercise (an attempt on another exercise does not count).
8. With every exercise solved, `challenge` is `null` and the page shows no card.
9. `streak` and `active_today` follow the rules of the History KPI; an unreadable history gives a challenge (as with no history) and a streak of 0, never an error.
10. `GET /api/history` has `activity` with `from` a Monday, 26 weeks, only days with activity, exercises submitted plus simulations finished (not the abandoned), only days inside the window; and `kpis.longest_streak`. Every earlier field is as it was.
11. The catalog shows the card: the title as a link to the exercise, module, difficulty and time, the reason in the page's language for each of the three kinds (with the topics when there are), the streak line for the three cases (kept today, to keep it, none), and the button for the three states; a solved challenge says there will be another tomorrow instead of repeating why it was chosen; the card is hidden with no challenge, when the request fails, or when the exercise is not in the catalog; the catalog does not break.
12. The History page draws 26 columns by 7 rows with Monday first, the right level and the title (date and count) on every square, today outlined, no square for days after today, a legend, the summary line, month names, and weekday letters, in Spanish and in English; it is not drawn in a single-simulation report or with no history.
13. The card and the calendar read well in the dark and the light themes, and nothing overflows the page at 1280 px.
14. All earlier tests keep passing, and every page keeps working under the strict Content-Security-Policy.

## Verification
- **Domain and service (Python):** the three rules, the tie-breaks, the alias table, the day rotation, the stability within a day, the states of today, and the streak, with plain data and a fixed date. The calendar and the longest streak in `analytics`.
- **Endpoint:** over the real server with a history seeded for today (`GET` only, the other methods refused).
- **Page source:** what the card and the calendar contain and which endpoints the pages read (the Python suite has no JavaScript engine).
- **In a real browser (Chromium, spec 0010):** the card for each state and reason, its language and theme, the calendar's squares against seeded days, the pure functions of the calendar with data of their own.
- **Mutation check:** break the code on purpose, one rule at a time, and see a test fail (with a green baseline, as in 0013 and 0014).
- **A read-only look at the real server** after the restart: the same numbers as before, plus the new card and the calendar.

## Security and content rules
Read only: no table, no file, no setting is written, and nothing leaves the machine. The exercise id of the card comes from the server's own list and is still encoded in the link; every text from data is escaped; the reason is a code that the page maps to its own sentences, so a module title is the only free text and it is escaped. Dates are strings the server made; the page never parses a date from the person.

## Result (2026-12-07)
Built as written.
- **Server:** `domain/daily.py` (the rules and the day's pick, pure), `application/daily.py` (the use case, with a clock that tests can replace) and `GET /api/daily`. `domain/analytics.py` gains `active_days`, `longest_streak` and `activity`, and the History overview gains `activity` and `kpis.longest_streak`; the streak, the active days and the calendar now come from one function.
- **Pages:** the card in `web/catalog.js` (the pure `dailyView`, then `renderDaily`), the calendar in `web/history.js` (the pure `calLevel`, `calOk`, `calGrid`, `calMonths`, then `calHtml`) and their styles in `web/common.css`, which use only the colours of the theme.
- **Tests:** 64 more in the Python suite (581 in all; 9 skipped without a browser) and 23 more in the browser (69 in all).
- **Checked in a real browser** with a history invented for the purpose: the card for each reason and each state, in Spanish and English, dark and light; the calendar with its levels, months, weekday letters, today, the days after today and the legend; no console error and nothing that breaks the Content-Security-Policy.
- **Mutation check:** 60 deliberate breakages of the code (each rule and tie-break of the challenge, its stability within the day, the states of today, the streak, the window, the levels and the escaping of the calendar, the failed reads, the styles that hide the future days), all 60 detected. The first run left one alive: the days after today were drawn as empty squares and no test looked at how they looked; a test does now.
- **Review:** reading my own diff, and then the first screenshots, I fixed four things: the card's region had no accessible name; a module id that is also the name of a property of `Object` (`constructor`) would have been taken for a known module in the lookup of its label (it now has a test); an import was out of order; and a solved challenge went on saying *you have not solved it yet* beside its check mark, so it now says there will be another one tomorrow.
- **Left as non-goals:** reminders, badges, a streak of the challenge itself, saving the challenge (so no *skip* and no list of past challenges), paging the calendar. *Review what I missed* is spec 0016.

## Open questions
Defaults of mine, easy to change:
1. **The challenge rotates among the five best candidates** instead of always being the best one. Always the best would make the card say the same thing every day until it is done.
2. **The streak is any activity**, not "the challenge was solved". The card does not punish skipping the suggestion.
3. **26 weeks** in the calendar (half a year), without paging. A full year is wider and, for a long time, mostly empty.
4. **A submission and a finished simulation weigh the same** in a day's count: one each.
5. **Only three module ids are mapped** between simulations and exercises. A fourth is one line in `EXERCISE_MODULE`.
6. **The quiz can be a challenge**, and ranks after the exercises that have a difficulty.

## Resumen (ES)
Esta entrega agrega el **reto de hoy**, la **racha** y el **calendario de actividad**. `GET /api/daily` propone un ejercicio por día; no se guarda: se calcula con tu historial *hasta el inicio de hoy*, así que no cambia durante el día aunque lo resuelvas. Regla: primero los que intentaste y no resolviste; si no hay, tu módulo más débil en simulacros (promedio menor a 60) con ejercicios pendientes; si no, los más fáciles que te faltan. Los temas que has fallado van primero, y el día elige entre los cinco mejores. En el Catálogo aparece una tarjeta con el ejercicio, el porqué, tu racha y un botón (Empezar, Seguir o Resuelto hoy). En Historial aparece un calendario de 26 semanas, lunes primero, con cinco niveles de color y el mismo dato en texto. La racha sigue siendo cualquier actividad. «Repasar lo que fallé» es el lote siguiente (0016).
