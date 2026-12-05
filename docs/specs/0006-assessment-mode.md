# Spec 0006: Assessment mode (a general coding assessment)

- **Status:** Approved by the owner on 2026-12-03 (the scoring numbers included). Built and checked in a real browser; merged to `main` on 2026-12-04 at the owner's request.
- **Date:** 2026-12-02
- **Owner:** Javier Morales Barrera

## Context
The coding assessments companies send follow one pattern: a few tasks of rising difficulty, **one clock** for all of them, free movement between tasks, partial credit, and a single scaled score. Today a simulation can hold several coding exercises in one section, but it lacks the rest of the pattern: no pre-screen, no clock warnings, code that was written but never submitted is lost when time ends, the result is a percentage, and nothing tells the person how they behaved (tab switches, large pastes). Phase 1 (spec 0005) gave every task the same workspace, so this phase is about the *envelope* around it.

## Goals
1. A **template "General coding assessment"** with its own builder: the number of tasks (1 to 6, 4 by default) and a difficulty profile (*rising*, the default, *easy*, *medium* or *hard*). One global clock whose default **adjusts to the tasks chosen** (70 minutes for the default four rising tasks) and that the person can edit (15 to 180). Free navigation with tabs that show each task's state (*not opened*, *in progress*, *submitted*) and its partial score.
2. A **pre-screen**: rules, duration, language, what is recorded, and a **practice task without a clock**, drawn at random from the difficulty the person picks (with a button to draw another). *Start* starts the clock (the server's clock, as today).
3. **Clock warnings** at 10 and 5 minutes left (a banner; no sound).
4. When time ends, the **last saved code of every task is graded and counted**: the editor saves to the server every few seconds, so nothing written is lost.
5. A **final score on a 0 to 600 scale**, weighted by difficulty, with a small bonus for finishing early, broken down by task and by category. The formula is documented in *How you are scored* and stated as this product's own, not any provider's (CodeSignal does not publish its weights).
6. **Integrity information**, local and informational only, **on by default** with a switch to turn it off in the pre-screen: tab switches and large pastes are counted and shown in the report. It never changes the score.

## Non-goals
Proctoring of any kind (camera, screen, keystrokes), blocking copy and paste, plagiarism detection, sending anything out of the machine, other languages than Java (they arrive with their own graders), a format copied from a company.

## Decisions
**Structure.** An assessment is an exam with `template: "assessment"` and **one** `coding` section under one clock, so the server-side clock, attempts, history and report keep working. `POST /api/exams` accepts `{template: "assessment", language, tasks: 1..6, profile: "rising"|"easy"|"medium"|"hard", minutes?}`.

**Tiers, tasks and the clock.** A task has a tier from 1 to 4 (1 easy, 2 easy-plus, 3 medium, 4 hard) and a time allowance: **10, 15, 20 and 25 minutes**. The profile gives the tiers: *easy* all 1, *medium* all 3, *hard* all 4; *rising* with N tasks is `1 + floor(4 × i / N)` for i = 0 to N-1 (N = 4 gives 1, 2, 3, 4; N = 1 gives a medium task). The default clock is the sum of the allowances: **4 rising tasks = 10 + 15 + 20 + 25 = 70 minutes**, 2 medium tasks = 40, 3 hard tasks = 75. The person may edit it (15 to 180). Tiers 1 and 2 draw from the junior problems (tier 2 prefers the longer one), tier 3 from the mid ones, tier 4 from the senior ones (today 8, 11 and 5 problems of the `coding` module); the ones solved recently are avoided, and the builder says so when a pool is smaller than the number asked.

**Autosave and the end.** `POST /api/exams/{id}/code` stores each task's draft (at most 50 KB per task) under the attempt. At the deadline, or when the person finishes, every draft that was never submitted, or changed after its last submission, is graded **once** and the task keeps the **best** of all its graded versions. A draft that is only the template (or blank) is not graded: opening a task is not work and must not earn the template's default return values. Run stays available during the assessment (real ones have it); hints, theory and solution do not.

**Score (our own formula).**
- A task weighs its tier: 1, 2, 3 or 4.
- `fraction_i` = points earned / points available in task *i* (partial credit by test points).
- `base` = 570 × Σ(weight_i × fraction_i) / Σ(weight_i).
- `bonus` = 30 × (time left / total time) × (base / 570), only when the person pressed *Finish* with a submission in every task: finishing early rewards a good result, not an empty one.
- `score` = round(base + bonus), at most 600. The line of 60 % (360) is the pass line, as in the rest of the product.
- The score is relative to the profile chosen (a perfect easy assessment and a perfect rising one both reach 600), so the report and the history always show the profile and the number of tasks next to it.

**Task state.** *Not opened* (never shown), *in progress* (shown, or the code differs from the template), *submitted* (at least one Submit, with its best partial score).

**Integrity (on by default; the pre-screen says what is recorded and has a switch to turn it off).** Counters only: the number of times the page lost focus and for how long, and the number and size of pastes of 200 characters or more. No text is stored.

**Practice task.** Not part of the exam: no clock, no stored attempt, no score. Drawn at random from the problems of the difficulty the person picks (easy by default), never one of the assessment's own tasks (it would give them away).

**History.** Migration v3 adds `exam_runs.scale_score` and one `exam_runs.assessment` column (a small JSON with the profile, the tiers, the clock, the time used, the bonus, whether it was finished early and the integrity switch and counters: no code, no text); an assessment appears in the history as *Assessment 482/600 · 4 tasks, rising*, and its percentage keeps feeding the averages.

## Acceptance criteria
1. *Given* the builder with *General coding assessment* and its defaults, *then* the exam has one section of 4 tasks of rising difficulty on one clock of 70 minutes.
2. *Given* 2 medium tasks, *then* the default clock is 40 minutes; *given* 3 hard tasks, 75; *given* I type 55, *then* the exam uses 55; below 15 or above 180 is refused.
3. *Given* a pool smaller than the number of tasks asked, *then* the builder says how many it can make instead of repeating a problem.
4. *Given* the pre-screen, *then* I see the rules, the duration, the language and what is recorded; I can pick the practice difficulty, draw another practice task, solve it with no clock, and nothing of it is stored or scored; the clock starts only on *Start*.
5. *Given* 10 and then 5 minutes left, *then* a banner says so once each, and a reload does not repeat it nor lose the clock.
6. *Given* the tabs, *then* I can move freely and each shows its state and its best partial score; my code in each task is kept when I leave it.
7. *Given* code written in a task and never submitted, *when* time ends, *then* it is graded once and counted; if its score is lower than an earlier submission, the earlier one stays.
8. *Given* the same inputs, *then* the score is exactly the formula above (a table of cases in the tests: nothing solved, everything solved, early finish, an empty early finish, partial credit, an easy profile, 120 minutes).
9. *Given* the report, *then* it shows the score out of 600 with its profile, the breakdown by task and category, the time used and the integrity counters; and *How you are scored* explains the formula and says it is our own.
10. *Given* the integrity switch left on (the default), *then* a tab switch and a 300-character paste are counted and no text is stored; switched off, *then* nothing is recorded.
11. *Given* a simulation that is not an assessment, *then* nothing changes for it.

## Verification
Pure tests of the tiers, the clock and the score formula; tests with the fake clock for the warnings, the autosave, the grading of drafts at the deadline and the integrity counters; the migration test; the existing exam tests untouched; a check in a real browser (builder, pre-screen, tabs, warnings, the end of the clock, the report) with the owner's workspace cleaned afterwards.

## Security and content rules
Drafts are code the person typed, stored in their own workspace and graded like any submission (same limits). Integrity data are counters, never text. The formula is original and documented; nothing is compared with any provider's score.

## Result (2026-12-03)
- **Built:** every goal and the eleven criteria. Server: `domain/assessment.py` (tiers, clock, picking, score, counters), `ExamService` (plan, create, autosave, integrity, grading of drafts, `finish`), `GET /api/assessment/plan`, `POST /api/exams/{id}/code` and `/events`, `finish.early`, `grade {dry}`, migration v3. Pages: `web/assessment.js` (pre-screen, runner, report), the builder card on the home page, the *Assessment 482/600* line in the history, two hooks in the workspace (`onCode`, `onPaste`). ADR-0028 records the decisions; `docs/API.md` and the user guide describe it.
- **Differences from the text above, found while building:** (1) the history keeps one `assessment` JSON column next to `scale_score` instead of an `integrity` column (the integrity switch and counters are part of that JSON); (2) a draft equal to the template, or blank, is not graded (caught in the browser: a task that was only opened would have earned the template's default return values); (3) the practice task never draws one of the assessment's own tasks; (4) the notices of 10 and 5 minutes sit in the page flow under the clock bar (a floating banner covered the task tabs) and the finish confirmation is an in-page bar, not a browser dialog.
- **Verified:** automated tests for the tiers, the clock and the score as tables (including nothing solved, everything solved, early finish, an empty early finish, partial credit, an easy profile and a 120-minute clock), the API with a fake clock and a scripted grader (autosave, the end, best version kept, the template not graded, the bonus rules, the integrity counters and the switch, the dry grade, the history), the migration, and the pages (the script is served and loaded before `exam.js`, both languages have the same texts, nothing runs inline); the existing exam tests were not touched. In the owner's Chrome, against a copy of the server with an empty data folder so that his workspace was never touched: the builder (30 / 40 / 75 / 20 / 60 minutes for 2 rising, 2 medium, 3 hard, 1 rising and 6 easy tasks; a typed 55 kept until the selection changes), the pre-screen and its practice task (graded, nothing stored), the runner (tabs with their state and best score, code kept when leaving a task, autosave reaching the server, Submit, a 301-character paste and a focus loss counted, no text kept), the notices at 10 and 5 minutes once each and **not repeated after a reload**, finishing early and the end of the clock (the unsent draft graded, no bonus), the report, the stored report after a reload, the history, a regular simulation unchanged, and the home page in English. Not exercised in a browser: a really narrow window (the page refused to resize; the layout relies on the existing breakpoints) and the dark theme of the new screens (they use only the existing colour tokens).
- **Known limits:** Java only; the `coding` module has 8 junior, 11 mid and 5 senior problems, so a *hard* assessment of 6 tasks is refused with a clear message; integrity counters are informational and can over- or under-count.

## Open questions
None. (The owner approved the scoring numbers on 2026-12-03. The formula is ours; CodeSignal's weights are not public, their support pages only say that each question can weigh differently, so there is nothing to copy.)

## Decided by the owner (2026-12-02)
Integrity on by default. The practice task at random with a difficulty chosen by the person. The default of 70 minutes kept, adjusting to the number of tasks and the difficulty.

## Resumen (ES)
Una **evaluación general de código** como las que te mandan las empresas: eliges cuántas tareas (1 a 6) y su dificultad (creciente por defecto, fácil, media o difícil); hay **un solo reloj** cuyo valor por defecto se ajusta a lo elegido (4 tareas crecientes = 70 min; 2 medias = 40; 3 difíciles = 75) y que puedes editar. Antes de empezar, una pantalla previa con reglas, lo que se registra y una **tarea de práctica sin reloj** al azar con la dificultad que elijas. Avisos a los 10 y 5 minutos; al terminar el tiempo se califica lo último guardado de cada tarea. El puntaje va de 0 a 600 con una fórmula propia (cada tarea pesa su nivel de 1 a 4, y un bono de hasta 30 por terminar antes), con desglose por tarea y categoría y explicado en «Cómo se evalúa». La **integridad** (cambios de pestaña y pegados grandes, solo informativo y en tu equipo) viene **encendida por defecto**, con un interruptor para apagarla. Los números del puntaje fueron aprobados por el dueño del producto (2026-12-03).
