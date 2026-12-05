# Spec 0007: Free section order, completed sections and review (simulations)

- **Status:** Approved by the owner on 2026-12-04 (his request, and his two decisions answered in chat: "you decide" for the answers, "keeps running" for the clock). Built and checked in a real browser; merged to `main` on 2026-12-04 at the owner's request.
- **Date:** 2026-12-04
- **Owner:** Javier Morales Barrera

## Context
The start card of a simulation lists the sections in the order chosen when it was created. They run one after another, a finished section can never be visited again, and its right answers are shown the moment it ends. The owner asked for the opposite: start with the section he prefers, come back to the menu after each one, see which are completed, and, while a section still has time, **review and edit** what he answered.

## Goals
1. The start card becomes a **section menu**: every section with its state and its time, and **any section can be started in any order**, whatever the order chosen at creation.
2. Finishing a section **returns to the menu** and marks it **Completed**.
3. A completed section that still has time can be **reviewed and edited** (and completed again).
4. A question section can also be **closed by the person** (*Close and see answers*): it shows its right answers and explanations and cannot be edited any more.
5. The simulation ends with **Finish simulation** (any time, with a confirmation) or when every section is closed; the final report is the one of today.

## Non-goals
Pausing a clock, or a clock for the whole simulation; looking again at the results of a closed section (they are in the final report); changing the general coding assessment (one section, its own screens: spec 0006); reordering the sections when creating the simulation.

## Decisions
**States.** A section is *not started*, *in progress*, *completed* or *closed*.
- *Not started* → *in progress* when it is opened for the first time: the server's clock for that section starts then, once.
- *In progress* → *completed* when the person presses *Finish section*. A completed section stays open: it can be reopened, edited and completed again.
- *Closed* (final): its time is over, or the person closed it (question sections), or the simulation was finished.

**The clock keeps running (owner's decision).** The window of a section starts when it is first opened and ends after its allotted minutes, **wherever the person is**: it never restarts and never pauses, so leaving a section, reloading or closing the page gives no extra time. *Review and edit* exists while the window is open. The menu shows the minutes left of every opened section.

**The answers are not shown until the section closes (owner's decision: "you decide").** *Finish section* only marks the section completed, so it can still be edited. The right answers and explanations of a question section appear when it is closed by time, when the person presses **Close and see answers** (irreversible), or in the final report. Code sections have nothing to hide: every Submit already shows its tests; they close by time or when the simulation finishes.

**Grading.** A completed section is graded when it closes, from the answers the server already holds (the autosave of today, so closing the page loses nothing); code keeps the best graded submission of each exercise, as today.

**Finishing the simulation.** Every opened section is closed as it was left. A section **never opened counts 0 %** (a skipped section is not a free pass) and is listed as not started; its questions are not added to the topics to review, because they were never seen. A simulation with no answer and no code submission at all is *abandoned*, as before.

**Time used** by a section is measured by the server from its first opening to its last completion, or to its close.

**Resume.** The menu is rebuilt from the server (state and minutes left, `GET /api/exams/{id}/progress`) and from the browser (answers and scores), so reloading at any point loses nothing. Progress saved by the previous version of the page is read and migrated.

**API.** `POST /api/exams/{id}/complete {section, attempt}` marks a section completed (only while it is open; an assessment refuses it) and `GET /api/exams/{id}/progress?attempt=` returns the state of every section. Everything else (`start`, `answers`, `section`, `finish`, `grade`) keeps its contract.

## Acceptance criteria
1. *Given* a simulation created with sections A, B, C, *when* I open it, *then* the menu lists them with their minutes and I can start C first.
2. *Given* I finish section C, *then* I am back at the menu, C shows *Completed* with its minutes left and the others are unchanged.
3. *Given* C is completed and has time left, *when* I choose *Review and edit*, *then* I see my answers (or my code and scores) as I left them, I can change them and finish again, and its clock did not restart.
4. *Given* a completed question section, *when* I press *Close and see answers*, *then* I see the right answers and explanations, it is *Closed* and cannot be edited; *given* I never press it, *then* no answer was shown before the final report.
5. *Given* the time of a section runs out, whether I am inside it, in another section or away, *then* the menu shows it *Closed · time over* and it was graded as I left it.
6. *Given* I reload the page at any point, *then* the menu shows the same states and the same minutes left.
7. *Given* I press *Finish simulation* with a section never opened, *then* the confirmation says it counts 0 %, and the report lists it as not started at 0 %; its questions are not among the topics to review.
8. *Given* every section is completed or closed when I finish, *then* the report is the same as today's.
9. *Given* a general coding assessment, *then* nothing changes.
10. *Given* an attempt saved in this browser by the previous version, *then* it still opens and its finished sections show as closed.

## Verification
Server tests with the fake clock (the states, `complete`, `progress`, the time used, finishing with a section never opened, an assessment refusing `complete`) and the existing exam tests untouched; page checks (the texts exist in both languages); a check in the owner's Chrome against a copy of the server with an empty data folder, so that his workspace is not touched.

## Security and content rules
The new inputs are a section index and the attempt id, validated like the others. `progress` reveals only states and times (and the percentage of a section that is already closed), never an answer of an open section.

## Result (2026-12-04)
- **Built:** every goal and the ten criteria. Server: `done` flags, `POST /api/exams/{id}/complete`, `GET /api/exams/{id}/progress`, the closing moment of a completed section, a section never opened counting 0 % without adding missed topics. Page: the start card is the section menu (`web/exam.js`), with *Review and edit*, *Close and see answers*, *← Section menu* in the bar and *Finish simulation*; ADR-0029, `docs/API.md`, the user guide and the READMEs describe it.
- **Verified:** 12 new server tests with the fake clock (`tests/test_free_sections.py`: the states and any opening order, `complete` and what it refuses, a completed section staying editable with the same window, closing by time and by hand, the time used ending where it was completed, finishing with a section never opened, an abandoned run) and the existing exam tests untouched; page checks that both languages have the same texts. In the owner's Chrome, against a copy of the server with an empty data folder (his workspace was not touched): the menu, starting the middle section first, completing it and coming back, *Review and edit* with the answers as left and the clock not restarted, *← Section menu* keeping it completed, *Close and see answers* with its confirmation and the results view, a code section completed and reviewed, leaving a section in progress, a real time-out closing a section from the menu, a reload showing the same states, *Finish simulation* with two sections never opened (the confirmation says they count 0 %, the report lists them as not started and the history has no missed topics from them), progress saved by the previous version still opening, and the assessment unchanged.
- **Known limits:** a completed question section shows no percentage in the menu until it is closed; the results of a closed section are shown once (right after *Close and see answers*) and then live in the final report.

## Open questions
None. (The owner answered the two that mattered: when the answers are shown, and whether the clock keeps running.)

## Resumen (ES)
La pantalla de inicio del simulacro pasa a ser un **menú de secciones**: eliges con cuál empezar, sin importar el orden con que lo creaste; al terminar una sección regresas al menú y se marca **Completada**; mientras le quede tiempo puedes **revisarla y editarla**. Las respuestas correctas **no se muestran** al terminar una sección (para que puedas editarla): se ven si pulsas «Cerrar y ver respuestas» (ya no se puede editar), al acabarse su tiempo o en el reporte final. El **reloj de cada sección sigue corriendo** desde que la abres, aunque estés en otra. Al terminar el simulacro, una sección que nunca abriste cuenta como 0 %. La evaluación general de código no cambia.
