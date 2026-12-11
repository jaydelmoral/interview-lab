# Spec 0005: Practice workspace (phase 1): Run vs Submit, typed inputs, hints, theory, modes

- **Status:** Phase 1 built and checked in a real browser (2026-12-02); merged to `main` on 2026-12-04 at the owner's request. Phase 2 was built as spec 0006; phase 3 waits for the owner's approval.
- **Date:** 2026-12-02
- **Owner:** Javier Morales Barrera

## Context
The practice page was a statement, the names of the hidden tests, a plain editor and one button, "Submit and grade". The student could not try code on the statement's example, saw no console output, got no tips, no theory and no solution after giving up. SQL exercises had Run and a lesson, but only inside simulations. The owner wants the practice and the simulations to feel like the technical assessments companies send (CodeSignal, HackerRank, LeetCode): same patterns of experience, none of their identity, everything local. His prompt (three phases) is the source of this spec; phase 1 is this document, phases 2 and 3 are at the end.

## Goals (phase 1)
1. **Run vs Submit.** *Run* tries the code on the statement's examples and on inputs the student writes, shows expected vs obtained with the differences marked, what the program printed and the compile or runtime error with its line; it is not scored and not stored. *Submit* runs the hidden tests as before.
2. **One workspace** for every code problem, in practice and in simulations: statement on the left, editor on the right, a console under it (test cases, result, output), resizable and collapsible, with editor settings and keyboard shortcuts.
3. **Assistance while practicing** (learn mode): progressive hints, theory cards, and an explained solution behind a confirmation. Interview mode locks them and shows a clock.
4. **A structured statement**: difficulty, signature, constraints and examples with explanations.
5. **A richer result**: per-test status (passed, failed, timeout, error), points per category, time and memory, a verdict (*Accepted* or *n of m tests*), locked rows for the hidden tests before the first submit.
6. The four findings of the review: the menu marked "Home" inside a simulation; a simulation finished without sending anything counted as 0 % and lowered the average and the best mark; the practice page showed "…" and an empty editor while loading; there was no way to test without spending a submission.

## Non-goals (phase 1)
An AI tutor. Python and JavaScript graders (the selector is prepared, Java only). Vim or Emacs keys (they need an extra vendored library; the autocomplete switch is there). Standard input for Java problems. Accounts, telemetry, any network call. Copying hints, editorials or text from any platform (`docs/CONTENT-GUIDELINES.md`).

## Decisions
The reasoning is in [ADR-0027](../architecture/adr/0027-practice-workspace-run-and-learning-aids.md). In short:
- `POST /api/run` runs typed inputs through a generic `Playground` (JSON literals, converted by reflection to the parameter types, one JVM per case, same limits as a test). A problem that is one method declares `io` and `examples` in `meta.json`; the others run their sample tests (`"sample": true`, or the test called `example`).
- The program's own output is returned only by Run, never by Submit.
- The runner tells `FAIL` from `ERROR`, reports a `status` per test and the peak heap of its JVM; compile errors come with `{file, line, message}`.
- Aids are authored files: `problems/<id>/guide.json` and `bank/theory/<id>.json`, bilingual, `review: draft`, validated and executed by `tools/validate.py`.
- `exam_runs.abandoned` (migration v2) marks a simulation finished with no answer and no submission; it is listed but not counted.
- Learn is the default mode; simulations are always interview mode (Run yes, aids no).

## Acceptance criteria
1. *Given* a problem with `io`, *when* I press Run, *then* the examples run and I see for each: verdict, my output next to the expected one with the differences marked, what my code printed; a compile error shows its line and message (and, with the optional Monaco editor, underlines the line).
2. *Given* Run with a case I wrote (and no expected output), *then* I see what my code returns and no verdict; with a malformed literal, *then* I am told which input and what is wrong, and the other cases still run.
3. *Given* Run, *then* no attempt, result line or exam score is stored; *given* Submit, *then* the report never carries the program's output.
4. *Given* a problem without `io` but with a sample test, *then* Run executes that test; *given* none, *then* the page says there is nothing to run and `POST /api/run` answers `400`.
5. *Given* a loop that never ends in one case, *then* that case ends as *Time limit exceeded* and the others still run.
6. *Given* Submit, *then* each test has a status, the peak memory, and the points add up per category; hidden tests show as locked rows before the first submit.
7. *Given* a problem with 3 hints, *then* they come one at a time (`1..3`, anything else is `404`), in my language; the solution needs a confirmation; theory cards open on demand.
8. *Given* Interview mode, *then* theory, hints and solution are locked and make no request; switching to Learn unlocks them without losing my code. *Given* a simulation, *then* Run exists and the aids do not.
9. *Given* a simulation finished without sending anything, *then* it is listed as *Abandoned* and does not change the average, best mark, trend, weak topics or streak; the migration keeps every stored run.
10. *Given* `tools/validate.py`, *then* every `io`/`examples` pair passes on the reference solution, every guide and card is valid and every theory example compiles and prints what its card says.
11. *Given* the simulation page, *then* no menu item is marked; *given* the practice page while the problem loads, *then* a skeleton shows instead of "…".

## Verification
Python tests (`tests/test_guide.py`: domain, API with the fake grader, the real JVM for Run, typed inputs, statuses, memory, every example on its reference solution, every theory example; `tests/test_history.py` and `tests/test_attempts.py`: abandoned runs and the migration), the validator, and a check in a real browser for 1, 2, 8 and 11 (desktop and narrow width, light and dark, keyboard on the tabs and the shortcuts).

## Security and content rules
Run executes the student's code exactly like Submit, with the same limits; it adds no new capability and its output is capped. The method that is called comes from `meta.json`, never from the request, and the inputs are parsed as data. Aid endpoints read fixed folders with validated ids. Content is original, bilingual, cites official sources and names no company or platform (the validator flags them).

## Result (2026-12-02)
- **Built:** everything in the goals except what is listed below. 15 Java problems (`001`–`005`, `007`, `008`, `010`, `011`, `013`–`016`, `019`, `021`) have `io`, `constraints`, `examples` (each proved on its reference solution); 24 Java problems have a `guide.json`; 17 theory cards (`big-o`, `hash-map`, `hash-set`, `sorting`, `binary-search`, `sliding-window`, `stack`, `dynamic-programming`, `prefix-suffix`, `streams`, `edge-cases`, `linked-hash-map`, `heap`, `recursion-trees`, `equals-hashcode`, `design-patterns`, `rate-limit-retry`); a sample test on the six design problems that had none. Every code problem reports a `difficulty` (its own, or from its level) and its `languages`.
- **Not done yet:** guides for the multi-file and SQL exercises (SQL keeps its lesson card); Vim/Emacs keys; Python and JavaScript. (The nine class-design problems have a guide too, with six more theory cards: linked-hash-map, heap, recursion-trees, equals-hashcode, design-patterns, rate-limit-retry.)
- **Verified:** the server side (tests, validator, the real JVM) and, on the owner's Chrome (2026-12-02), the practice page (Run on examples and on a custom case, expected vs obtained with the differences marked, compile error with its line and the underline in Monaco, Submit with points per category, time and memory, Theory / Hints / Solution, Interview mode and its locks, the settings panel, both splitters, expand, translation, Spanish and English, light and dark, a narrow window, SQL, multi-file, configuration, the output quiz and a class-design problem), a simulation (same editor, Run and Submit, no aids, finish and report) and the history page (abandoned simulations). That check found and fixed: a hint panel that fetched a theory card (a `toggle` handler shared by both), `*italics*` shown with their asterisks, and a console too small to show a result. The test data it created in the owner's workspace was removed (exactly the exams, attempts and rows it had made).

## Amendment 2 (2026-12-11): the exercises of several files can Run too
**Request (chat, with a screenshot of a simulation of the microservices lab):** on the screen where the exercises are done there must be two buttons: *Run*, which executes the code routines without sending anything, and *Submit*, which sends the whole exercise. The screenshot showed *Submit* and *Restore template* only.

**Cause.** A Run executes typed inputs (`io`, which only a single method of one class can declare) or, when there are none, the tests marked `"sample": true` (or the one called `example`). The three exercises of the microservices lab (`ms-001-orders-service`, `ms-002-circuit-breaker`, `ms-003-write-the-tests`) are several files, so they have no `io`, and none of their tests was marked as a sample: the server said `can_run: false` and the editor drew no Run. The validator's warning for "nothing to run" skipped the multi-file exercises on purpose, so nothing said so.

**What changed**
- The scenarios of each statement are marked as samples: `ms-001` `total` and `idempotent`; `ms-002` `closed`, `opens` and `halfopen_success` (the three states its example shows); `ms-003` `correct` (your tests on the correct code). The edge cases, the validation, the concurrency and the seven broken versions that make up the grade of `ms-003` run only on Submit, as before.
- `tools/validate.py` now warns when any Java exercise, of one file or of several, has neither `io` nor a sample test, and a test fails if any Java code exercise of the bank cannot Run.
- No code of the page or of the server changed: the editor already drew Run when the exercise says it can run, and `POST /api/run` already took the files of a multi-file exercise (`run.json`).

**Run and Submit, as they were** (said here because the request puts them side by side): *Run* executes the samples with the program's own output, counts for nothing and records nothing; *Submit* grades every test and counts (in a simulation the best grade of each exercise, shown in its tab as `· 15%`) and is recorded.

**Acceptance criteria added**
14. Every Java code exercise of the bank can Run.
15. In the practice page and in a simulation, an exercise of several files shows *Run* before *Submit*. Run shows its sample tests and none of the others, and leaves no submission, no attempt and no grade in the tab; Submit shows every test, records the attempt and puts the grade in the tab.

**Verification:** `tests/test_run_multifile.py` (the whole bank, the samples of the lab, the validator, the API with the fake grader, the real JVM on the reference solutions and on a starter) and `tests/e2e/test_run_button.py` (the practice page and a simulation, in Chromium).

**Result (2026-12-11):** built as written; the tests and the mutation check are in the changelog entry of the commit. A multi-file exercise has no typed inputs (*Run* shows the samples of the statement and says so under the *Test cases* tab).

## Next phases (not started: they wait for the owner's approval)
- **Phase 2, assessment mode** (a general coding assessment): four tasks of rising difficulty under one clock (70 minutes by default), free navigation between tasks with their state, a pre-screen with the rules and a practice task, warnings at 10 and 5 minutes, the last saved code sent when time ends, a final score on a scale (for example 0 to 600) weighted by difficulty with a small early-finish bonus (own formula, documented as such), and optional integrity information (tab switches, large pastes), all local.
- **Phase 3, catalog and progress**: a list of problems with filters, search, sorting and status; tabs for the description, *My submissions* and the reference solution (locked until a first submit); preparation paths by topic with their progress; a daily challenge, a streak and an activity calendar.

## Resumen (ES)
La pantalla de práctica y la de los simulacros comparten ahora un mismo espacio de trabajo: enunciado y ayudas a la izquierda; editor y consola a la derecha, con paneles que se pueden redimensionar. **Ejecutar** (`Ctrl/Cmd + '`) prueba tu código con los ejemplos del enunciado y con entradas tuyas, muestra lo esperado junto a lo obtenido con las diferencias marcadas, lo que imprimió tu código y los errores con su línea, sin gastar un envío. **Enviar** (`Ctrl/Cmd + Enter`) corre las pruebas ocultas y muestra estado por prueba, puntos por categoría, tiempo y memoria. En modo **Aprender** hay pistas, teoría y solución; en **Entrevista** se bloquean y corre el reloj. Un simulacro terminado sin enviar nada se marca como abandonado y ya no baja el promedio. Ya lo probé en tu Chrome; falta tu revisión. Las fases 2 (modo evaluación) y 3 (catálogo y progreso) esperan tu visto bueno.

**Enmienda 2 (2026-12-11):** los tres ejercicios del laboratorio de microservicios (varios archivos) no tenían botón **Ejecutar** porque ninguna de sus pruebas estaba marcada como muestra. Ahora lo tienen: **Ejecutar** corre las pruebas de muestra del enunciado (con lo que imprimió tu código), no cuenta ni se guarda; **Enviar** corre todas las pruebas y es lo único que registra una calificación. El validador pide algo que ejecutar a todo ejercicio de Java.
