# Spec 0001: Usability batch

- **Status:** Done (2026-11-25)
- **Date:** 2026-11-25
- **Owner:** Javier Morales Barrera

## Context
Feedback after several real simulations: "My simulations" only offers *Retake*, so there is no way to review what was missed in each one from that list; sections always run in a fixed order; the code editor is a small frame; the timer scrolls away in long question sections; *Finish* exists only at the top.

## Goals
1. Open a report of what was missed, per simulation, from "My simulations".
2. Choose the order of the sections when creating a simulation.
3. A large, IDE-like coding area.
4. The timer is always visible while scrolling a section.
5. A second *Finish* button at the end of a question section.

## Non-goals
No change to scoring, to the server-side attempt model (ADR-0021) or to the history schema. No new editor engine (Monaco stays). No copying of code, layout assets or branding from other platforms: they are only a reference for what a good coding screen feels like.

## Decisions
- **Report link.** Each item of "My simulations" that has at least one finished run gets a **View report** button beside *Retake*. It opens `/history?exam=<id>`: the existing history page filtered to that simulation, with the latest run's *missed questions* detail already expanded. The history page and `/api/history` already hold everything; only a filter by exam id is added. `exam` is validated against the exam-id pattern; an unknown id shows the empty state.
- **Section order.** The module list of the create form becomes sortable (drag handle plus *up / down* buttons, so keyboard and touch work). `config.modules` keeps the order given; `build()` stops forcing `MODULE_ORDER` (unknown modules are dropped, duplicates removed). The default order in the form is today's `MODULE_ORDER`. A retake keeps the stored order, because an exam is a stored definition.
- **Coding layout.** On wide screens: statement on the left (about 38 %), editor on the right filling the viewport height (min 480 px), console and test results under the editor, a draggable splitter between them. On narrow screens: stacked, editor at least 70 % of the viewport height. Extras: font size `A− / A+` (remembered in `localStorage`), and an *expand editor* toggle that hides the statement.
- **Sticky bar.** The timer and the Finish button live in a bar with `position: sticky; top: 0`, opaque background and a visible bottom border, compact on small screens. Same element on every section type.
- **Second Finish.** Question sections repeat the Finish button after the last question. Both buttons share one handler and one disabled state, including the "grading in progress" guard added for the S1 audit finding.

## Acceptance criteria
1. *Given* a simulation with a finished run, *when* I open "My simulations", *then* it shows **View report**; *given* one never finished, *then* the button is absent.
2. *Given* `/history?exam=<id>`, *when* the page loads, *then* only that simulation's runs are listed and the latest one shows its missed questions with the correct answer and explanation.
3. *Given* I pick Architecture, Coding, SQL in that order, *when* the simulation is created and started, *then* sections run in exactly that order, and a retake keeps it.
4. *Given* `build()` receives `["architecture","coding","sql"]`, *then* `sections` are in that order; an unknown module is ignored without error.
5. *Given* a 1440×900 window, *when* I open a coding exercise, *then* the editor is at least 600 px tall and the statement stays visible beside it; *given* a 390 px phone, *then* nothing overflows horizontally.
6. *Given* a section with 10+ questions, *when* I scroll to the last one, *then* the timer and Finish are still on screen.
7. *Given* the last question of a section, *when* I press the bottom Finish, *then* it behaves exactly like the top one; pressing *Submit and grade* and then Finish immediately leaves the exercise with its score, not 0 (audit S1).

## Verification
- Python tests: `build()` order (4), the history filter (2), unknown exam id (2).
- Static checks: the JS and HTML keep passing the strict CSP (`script-src 'self'`, no inline scripts).
- Manual in a real browser, by the owner and recorded in this spec: criteria 1, 3, 5, 6, 7, light and dark theme, ES and EN.

## Security and content rules
The only new input is the `exam` query parameter (validated). No new execution.

## Open questions
None blocking.

## Result (2026-11-25)
Built on branch `lote-1-usabilidad`; 153 tests pass (7 new in `tests/test_lote1.py`). Checked in the owner's real Chrome (via the local tunnel, 2560x1233, light theme, Spanish): criteria 1, 2, 3, 6, 7 and the IDE layout (splitter, font size, expand) pass, including dragging and the arrow buttons of the section order, the sticky bar at the top of a 3,600 px question section, the second Finish button, and criterion 7 (code submitted and the section finished at once keeps its 325/325 score). Not yet checked by a person on a phone (390 px) or in the dark theme: the rules exist (`@media (max-width:900px)`), but nobody has seen them. Editor height: 100vh minus 440 px (at least 500 px) so the Submit row stays reachable.

## Resumen (ES)
Cinco mejoras de uso: botón "Ver reporte" en cada simulacro que ya hiciste (abre el histórico filtrado con lo que fallaste), elegir el orden de las secciones al crear el simulacro (arrastrar o con botones subir/bajar), una zona de código grande tipo IDE con panel de enunciado a un lado, temporizador y botón Terminar siempre visibles al hacer scroll, y un segundo botón Terminar al final de las preguntas. No cambia cómo se califica ni la base de datos.
