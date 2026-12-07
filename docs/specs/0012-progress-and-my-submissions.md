# Spec 0012: Progress per exercise and "My submissions" (phase 3, step 1)

- **Status:** Scope approved by the owner on 2026-12-04 (chat: "do 1 to 4"; item 4 is phase 3 of his prompt of 2026-12-02, which defines it). The written spec has not been reviewed by him; the defaults in *Open questions* are mine. Built, and checked in a real browser (Chromium, spec 0010); merged to `main` on 2026-12-07 with his OK ("yes to both").
- **Date:** 2026-12-04
- **Owner:** Javier Morales Barrera

## Context
Phase 3 of the owner's prompt asks for a catalog with each exercise's state and best score, a **My submissions** tab on the problem, preparation kits, and a daily challenge with a streak. All of it needs the same two things, which the app does not show today: *what happened* in each submission and *how far along* the person is in each exercise. The data is mostly there: every graded submission of the practice page is kept as a file, `workspace/runs/attempts/<exercise>/<YYYYMMDD-HHMMSS>.<ext>`, and its summary (points, tests passed) is in the SQLite history (`code_attempts`) and in `results.jsonl`. Nothing reads them back: after a reload the person sees an empty editor and no trace of the earlier attempts. This is step 1: the reading side and the tab that the catalog (step 2), the kits (3) and the daily challenge (4) will build on.

## Goals
1. **Progress per exercise**: its state (`solved` when some submission earned every point, `attempted`, or `new`), the best score, the number of submissions and the date of the last one, from what the app already keeps (`GET /api/progress`).
2. **A "My submissions" tab** on the practice page: every graded submission of the exercise, newest first, with the time, the result (*Accepted*, *X of Y tests*, *Did not compile*) and the points. Opening one shows its code; the person can **load it into the editor** (after a confirmation, because it replaces what is there) or copy it.
3. **The reference solution unlocks after the first graded submission**, as the owner asked (it stays locked in Interview mode, as today).
4. **Nothing of the past is lost**: submissions made before this version appear too, with their result matched from the history.

## Non-goals
The catalog page (step 2), the kits (step 3), the daily challenge, the streak and the calendar (step 4); the tab inside simulations and the assessment (code graded there goes through the same path, so those submissions are listed here too); comparing two submissions side by side; deleting submissions; the per-test details and timings of old submissions (they were never recorded); any change to how code is graded.

## Decisions
**No new store: the folder that already exists is the source of truth.** The code files stay where they are. From now on each graded submission also gets a small file next to its code, `<stamp>.report.json`, with its exact summary (points and maximum, tests passed and total, whether it compiled, the total time of the tests), so the result and the time shown are exact. A submission with no such file (all the past ones) takes its result from the SQLite history by time: the history stamps the moment grading *ended* and the file name the moment it *started*, so the match is the first unused record of the same exercise within the next two minutes. No migration, and nothing already stored is rewritten.

**States.** `accepted` when the score equals the maximum, `partial` when it is above zero but below it, `error` when the summary says it did not compile, `failed` otherwise. An exercise is `solved` when any submission is `accepted`, `attempted` when it has any, `new` otherwise; its best score is the highest one with its maximum.

**API (reading only).** `GET /api/progress` → `{exercises: {id: {state, best, max, attempts, last}}, solved, attempted}`. `GET /api/problems/{id}/submissions` → the list, newest first, at most 50: `{id, at, state, score, max, passed, total, ms, language}`. `GET /api/problems/{id}/submissions/{stamp}` → the same plus the `code`. Exercise ids and stamps are validated with their patterns, only files inside that exercise's attempts folder are read, and the code is returned as text for the page to show as text.

**The page.** The left panel of the practice page gets a fifth tab, **My submissions**, in both languages; the list loads when the tab opens and again after each submission. A row opens to show the code read-only, with **Load in the editor** (confirms first, like *Restore template*) and **Copy**. The tab does not exist in simulations and in the assessment. The *Solution* tab shows a short note instead of the solution until the list has at least one graded submission, and `GET /api/problems/{id}/submissions` is what it asks (the lock is a matter of the learning flow, like the Interview-mode lock; the app is single-user and local).

**Delivery.** Two commits like the previous batches: the server side (reading, the summary file, the endpoints, tests), then the page (tab, solution note, texts, browser tests) with ADR-0034 and the documents.

## Acceptance criteria
1. *Given* an exercise never submitted, *then* the tab says so, and the *Solution* tab says that it unlocks after a submission.
2. *Given* I submit, *then* a new row appears at the top with the time, the result and the points, and the *Solution* tab unlocks.
3. *Given* several submissions, *then* they are listed newest first, each as *Accepted*, *X of Y tests* or *Did not compile*, with its points.
4. *Given* I open a submission, *then* I read its code and can load it into the editor after confirming, or copy it; loading it changes nothing else.
5. *Given* submissions made before this version (a code file without a summary file), *then* they appear with the result matched from the history, and when none matches, with the code and no result.
6. *Given* `GET /api/progress`, *then* every exercise the person has submitted has its state, best score, attempts and last date, and an exercise never submitted is `new`.
7. *Given* an exercise id or a stamp that is not valid or does not exist, *then* the answer is a 404 and nothing outside the attempts folder is read.
8. *Given* a simulation or the assessment, *then* the tab does not appear.
9. *Given* Spanish or English, *then* every new text exists in both.
10. *Given* the owner's real data, *then* nothing is modified or migrated: only new submissions add their summary file.

## Verification
Server tests with a temporary workspace: attempt files with and without summary files, the history match (two submissions within two minutes, each record used once, none within range), every state, the order, the limit, the endpoints and their 404s and the traversal attempts (`../`, absolute paths, stamps with dots), `progress` over several exercises including quiz and SQL ones, and a new submission writing its summary. Page checks of the sources, and browser tests (spec 0010): an exercise with nothing submitted, a real submission through the grader and the new row, opening a submission and loading it into the editor, the *Solution* tab unlocking. A check in the owner's Chrome against a copy of the server with a copy of his attempts folder, never his real data.

## Security and content rules
Only reading, plus one small file written beside each new submission's code (the folder and the way of naming it already exist). The reading validates ids and stamps against fixed patterns and never builds a path from anything else; the code is text and the page shows it as text (no HTML); nothing leaves the machine. No change to grading, to the hidden tests or to the stored history.

## Result (2026-12-05)
- **Built:** every goal and the ten criteria. Server: `domain/submissions.py` (the states, the matching of old submissions to the history, the progress), `application/submissions.py` (`SubmissionService`), the summary file written beside each new submission, and the three endpoints. Page: the tab (list, an open row with its code, *Load in the editor* with its confirmation, *Copy*), the note that locks the *Solution* tab until the first submission, texts in both languages and styles. ADR-0034, `docs/API.md`, the user guide, the roadmap and the changelog.
- **Verified:** 15 server tests (the rules as tables, the service over a temporary folder with and without summary files, the matching, the limit of fifty, every way of asking for something that is not there, the endpoints with a real grading through the fake grader), 8 page checks and 4 browser tests with the real grader and the real JVM (an empty tab and a locked solution; a submission listed as *Accepted* with its code; loading it into the editor asks first and replaces the code; the solution unlocks). In a screenshot taken from the real app: three submissions of one exercise (*Accepted* 300/300, *Did not compile*, *1 of 5 tests*), one open with its code.
- **Found while building:** the first version of the tab reused the class `ws-st`, which the console already uses for the status of each test case, so it restyled the console; a browser test that counted one accepted chip and found seven caught it, and the new class is `ws-sub-st`, with a test. The browser tests of a class share one server, so a test that expected an empty tab ran after others that had submitted: a class whose tests depend on data now gets a server of its own per test (`fresh`).
- **Known limits:** a multi-file submission is listed and can be copied but not loaded; at most fifty are listed; the result of an old submission is matched by time (two minutes) and has no execution time; two old submissions of one exercise within two minutes of each other are matched in order.

## Open questions
None that block. Defaults of mine: at most 50 submissions listed; the state names; no side-by-side comparison yet; the confirmation before loading a submission into the editor; the two-minute window for matching old submissions to the history.

## Resumen (ES)
Primer paso de la **Fase 3** de tu prompt. Hoy la app guarda el código de cada envío de práctica y su resumen, pero no lo muestra: al recargar no queda rastro en pantalla. Este paso agrega el **progreso por ejercicio** (nuevo, intentado o resuelto; mejor puntaje; número de envíos; último envío) y la pestaña **«Mis envíos»** en la pantalla de práctica: cada envío con su hora, su resultado («Aceptado», «X de Y pruebas», «No compiló») y sus puntos; al abrir uno ves su código y puedes cargarlo en el editor (con confirmación) o copiarlo. **La solución de referencia se desbloquea tras el primer envío**, como pediste. No se pierde nada del pasado: los envíos anteriores aparecen con su resultado tomado del historial, y no se modifica ni migra nada de tus datos. Sobre esto se construirán el catálogo con filtros (paso 2), los kits de preparación (3) y el reto diario con racha (4). Lo que no entra: comparar envíos, borrarlos y los envíos hechos dentro de simulacros.
