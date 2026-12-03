# Spec 0006: Assessment mode (a general coding assessment)

- **Status:** Draft: waiting for the owner's approval (phase 2 of his prompt). No code has been written.
- **Date:** 2026-12-02
- **Owner:** Javier Morales Barrera

## Context
The coding assessments companies send follow one pattern: four tasks of rising difficulty, **one clock** for all of them, free movement between tasks, partial credit, and a single scaled score. Today a simulation can hold several coding exercises in one section, but it lacks the rest of the pattern: no pre-screen, no clock warnings, code that was written but never submitted is lost when time ends, the result is a percentage, and nothing tells the person how they behaved (tab switches, large pastes). Phase 1 (spec 0005) gave every task the same workspace, so this phase is about the *envelope* around it.

## Goals
1. A **template "General coding assessment"**: 4 tasks of rising difficulty for the chosen language, one global clock (70 minutes by default, 30 to 120), free navigation with tabs 1 to 4 that show each task's state (*not opened*, *in progress*, *submitted*) and its partial score.
2. A **pre-screen**: rules, duration, language and a **practice task without a clock** to try the editor; *Start* starts the clock (the server's clock, as today).
3. **Clock warnings** at 10 and 5 minutes left (a banner; no sound).
4. When time ends, the **last saved code of every task is graded and counted**: the editor saves to the server every few seconds, so nothing written is lost.
5. A **final score on a 0 to 600 scale**, weighted by difficulty, with a small bonus for finishing early, broken down by task and by category. The formula is documented in *How you are scored* and stated as this product's own, not any provider's.
6. **Optional integrity information**, local and informational only: tab switches and large pastes are counted and shown in the report. It never changes the score.

## Non-goals
Proctoring of any kind (camera, screen, keystrokes), blocking copy and paste, plagiarism detection, sending anything out of the machine, other languages than Java (they arrive with their own graders), a format copied from a company.

## Decisions (proposed: each one is yours to change)
**Structure.** An assessment is an exam with `template: "assessment"` and **one** `coding` section of 4 items under one clock, so the server-side clock, attempts, history and report keep working. `POST /api/exams` accepts `{template: "assessment", language, minutes}`.

**Tasks.** Drawn by level from the built-in problems of the language (today 8 junior, 11 mid, 5 senior in the `coding` module): task 1 junior, task 2 the harder of the junior or an easy mid one, task 3 mid, task 4 senior; the ones solved recently are avoided (the builder already does this). A task keeps its hidden tests and points.

**Autosave and the end.** `POST /api/exams/{id}/code` stores each task's draft (at most 50 KB, 4 tasks) under the attempt. At the deadline, or when the person finishes, every draft that was never submitted, or changed after its last submission, is graded **once** and the task keeps the **best** of all its graded versions. Run stays available during the assessment (real ones have it); hints, theory and solution do not.

**Score (own formula).**
- Each task has a weight by position: 1, 2, 3 and 4 (the sum is 10).
- `fraction_i` = points earned / points available in task *i* (partial credit by test points).
- `base` = 570 × Σ(weight_i × fraction_i) / 10.
- `bonus` = 30 × (time left / total time) × (base / 570), only when the person pressed *Finish* with a submission in every task: finishing early rewards a good result, not an empty one.
- `score` = round(base + bonus), at most 600. The line of 60 % (360) is kept as the pass line, as in the rest of the product.

**Task state.** *Not opened* (never shown), *in progress* (shown, or the code differs from the template), *submitted* (at least one Submit, with its best partial score).

**Integrity (off by default, a switch in the pre-screen).** Counters only: the number of times the page lost focus and for how long, and the number and size of pastes of 200 characters or more. No text is stored. Shown in the report as information.

**History.** Migration v3 adds `exam_runs.scale_score` and `exam_runs.integrity` (JSON); an assessment appears in the history as *Assessment 482/600*, and its percentage keeps feeding the averages.

## Acceptance criteria
1. *Given* the builder with *General coding assessment*, *then* the exam has one section of 4 tasks of rising difficulty for the chosen language and `minutes` on one clock.
2. *Given* the pre-screen, *then* I see the rules, the duration and the language, I can solve a practice task with no clock and nothing of it is stored or scored, and the clock starts only on *Start*.
3. *Given* 10 and then 5 minutes left, *then* a banner says so once each, and a reload does not repeat it nor lose the clock.
4. *Given* tabs 1 to 4, *then* I can move freely and each shows its state and its best partial score; my code in each task is kept when I leave it.
5. *Given* code written in task 3 and never submitted, *when* time ends, *then* it is graded once and counted; if its score is lower than an earlier submission, the earlier one stays.
6. *Given* the same inputs, *then* the score is exactly the formula above (a table of cases in the tests: nothing solved, everything solved, early finish, an empty early finish, partial credit, 120 minutes).
7. *Given* the report, *then* it shows the score out of 600, the breakdown by task and category, the time used and, if the switch was on, the integrity counters; and *How you are scored* explains the formula and says it is our own.
8. *Given* the integrity switch off, *then* no counter is recorded; on, *then* a tab switch and a 300-character paste are counted and no text is stored.
9. *Given* a simulation that is not an assessment, *then* nothing changes for it.

## Verification
Pure tests of the score formula; tests with the fake clock for the warnings, the autosave, the grading of drafts at the deadline and the integrity counters; the migration test; the existing exam tests untouched; a check in a real browser (pre-screen, tabs, warnings, the end of the clock, the report) with the owner's workspace cleaned afterwards.

## Security and content rules
Drafts are code the person typed, stored in their own workspace and graded like any submission (same limits). Integrity data are counters, never text. The formula is original and documented; nothing is compared with any provider's score.

## Open questions (they change the numbers, not the design)
1. Weights 1-2-3-4, base 570 and bonus 30: do you want other numbers?
2. Integrity: off by default (proposed) or on?
3. The practice task: one fixed easy problem, or a random junior one?
4. 70 minutes by default: right?

## Resumen (ES)
Una **evaluación general de código** como las que te mandan las empresas: 4 tareas de dificultad creciente con **un solo reloj** (70 min por defecto), navegación libre entre tareas que muestra su estado y su puntaje parcial, una pantalla previa con reglas y una tarea de práctica sin reloj, avisos a los 10 y 5 minutos, y al terminar el tiempo se califica lo último guardado de cada tarea. El puntaje final va de 0 a 600 con una fórmula propia (pesos 1-2-3-4 por tarea, un pequeño bono por terminar antes), con desglose por tarea y categoría, y se explica en «Cómo se evalúa». Opcionalmente se cuentan cambios de pestaña y pegados grandes, solo como información y solo en tu equipo. Falta tu aprobación y tus respuestas a las 4 preguntas.
