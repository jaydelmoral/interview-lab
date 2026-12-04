# ADR-0029: Free section order: completed is not closed, each section's clock is a window, answers wait for the close

- **Status:** Accepted
- **Date:** 2026-12-04
- **Deciders:** Javier Morales Barrera, Claude

## Context
A simulation ran its sections one after another in the order chosen when it was created. A finished section was graded at once, its right answers were shown, and it could never be visited again. The owner wants the opposite (spec 0007): to start with the section he prefers, to come back to a menu after each one, to see which are completed, and to **review and edit** a completed section while it still has time. Two of those wishes pull against each other: if a section can be edited again, its right answers cannot have been shown when it was finished.

## Decision
- **Four states per section, derived by the server.** *Not started* (never opened), *in progress* (opened), *completed* (the person pressed *Finish section*; still open) and *closed* (final). `GET /api/exams/{id}/progress?attempt=` returns the state of every section with the minutes left, the time used and, for a closed one, its percentage; the menu of the page is built from it, so a reload shows the same thing.
- **Completed is not closed.** `POST /api/exams/{id}/complete` only records the moment of the completion (`done[section]` in the attempt file). Saving answers, submitting code and opening the section again keep working, because the server's rules for those calls are about *closed* and *out of time*, not about *completed*. Re-completing moves the moment, so the time used ends where the person last stopped.
- **A section closes in three ways**, all of them through the call that already existed (`POST /section`, graded once per attempt): its time is over, the person closes it (**Close and see answers**, only for question sections, irreversible), or the simulation is finished. Closing a completed section stamps the moment of its completion, not the moment of the click, so ten idle minutes are not counted as work.
- **The clock is a window and keeps running** (owner's decision). It starts when a section is first opened and ends after its allotted minutes, wherever the person is; it never pauses or restarts. This is what the server already did (`started[section]` fixed once), so the change needs no new clock logic and cannot be gamed by leaving and coming back. *Pausing while outside* was rejected: it needs the server to track every entry and exit and invites disputes about a page that was closed.
- **Answers are deferred** (owner's decision: "you decide"). *Finish section* shows nothing; the right answers and explanations appear when the person presses *Close and see answers*, when the time ends, or in the final report. Code sections have nothing to hide (every Submit shows its tests): they close by time or when the simulation finishes.
- **Finishing the simulation** closes every opened section as it was left (completed ones are graded from the answers the server already holds, the autosave of ADR-0021) and counts a section **never opened as 0 %**. Its questions are not added to the missed topics (they were never seen) and it is listed as *not started* in the report. A simulation without a single answer or code submission is still *abandoned*.
- **The page keeps per-section memory** (`exam:<id>`, version 2: the answers and the best code scores of every section, and the results of the closed ones) and still reads the version-1 progress, one open section at a time, so a simulation half-done before the update continues.
- **Out of scope:** the general coding assessment (ADR-0028) has one section and its own screens; it refuses `complete`.

## Consequences
**Positive:** the person chooses the order and can double-check answers; nothing about the clock became trickier; no answer leaks before a section is final; the history keeps measuring time used by the server; an unfinished or skipped section is visible in the report instead of silently missing.
**Negative / trade-offs:** answers are no longer shown the moment a section is finished (the owner chose this; *Close and see answers* gives the old behaviour when wanted); because clocks keep running, opening every section early burns all their windows at once (the menu shows the minutes left so the cost is visible); a completed section that is never closed by hand is graded only at its time or at the end, so the menu shows no percentage for it until then; a skipped section lowers the average (0 %), which is deliberate.
**Security:** the new inputs are a section index and the attempt id, validated like the others; `progress` reveals states, times and the percentage of closed sections only, never an answer of an open one; `complete` refuses a closed or out-of-time section and a finished attempt.

## Alternatives considered
- Showing the answers when a section is finished and locking it afterwards (today's behaviour): it makes *review and edit* pointless.
- Pausing a section's clock while the person is elsewhere: more generous, but it needs enter and leave events on the server and cannot tell a paused page from an abandoned one.
- Keeping the sections in order and only adding a *back* button: it does not give the free choice that was asked for.
- Excluding the sections never opened from the report: it would reward skipping them.

## Resumen (ES)
La pantalla de inicio del simulacro es ahora un **menú de secciones**: eliges con cuál empezar, al terminar una vuelves al menú y la sección queda **Completada**; mientras le quede tiempo puedes **revisarla y editarla**. «Completada» no es «cerrada»: la sección sigue abierta y solo se cierra al acabarse su tiempo, al pulsar «Cerrar y ver respuestas» (las respuestas correctas solo se muestran entonces) o al terminar el simulacro. El reloj de cada sección sigue corriendo desde que la abres. Una sección que nunca abriste cuenta 0 % al terminar.
