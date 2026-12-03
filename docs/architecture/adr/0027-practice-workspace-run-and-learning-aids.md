# ADR-0027: Practice workspace: Run on typed inputs, learning aids as authored content, abandoned runs

- **Status:** Accepted
- **Date:** 2026-12-02
- **Deciders:** Javier Morales Barrera, Claude

## Context
The practice screen had one button, "Submit and grade", and no way to try code on the statement's example, see what the program printed, get a tip or read the theory. The owner wants it to feel like the technical assessments he receives (a Run on the examples with a console, hidden tests on Submit, hints, an explained solution) without copying any platform, without accounts and without leaving the machine. The simulations share the same code editor. Two reports also showed a flaw in the history: a simulation finished without sending anything counted as 0 % and lowered the average.

## Decision
- **One workspace for every code problem** (`web/workspace.js`), used by the practice page and by the simulations: statement and aids on the left, editor and a console (test cases, result, program output) on the right, resizable panels, editor settings, shortcuts. The page supplies only what differs (how to submit, the mode).
- **Run is not Submit.** `POST /api/run` runs *typed inputs*: the statement's examples or cases the student wrote. Nothing is stored, nothing counts, and it is the only call that returns what the program printed (a Submit never does: a student could print the hidden inputs).
  - Problems that are one method of a class declare it in `meta.json` (`io`: method, parameters, return type) and list `examples`. A generic `grader/common/Playground.java` reads each input as a JSON literal, converts it to the parameter types **by reflection** (numbers, `boolean`, `char`, `String`, arrays, `List`/`Set`/`Map`, `Optional`, enums), calls the method of the student's class and prints the result in a canonical form. The method name comes from `meta.json`, never from the request, and the inputs are parsed as data, not evaluated. Sets and maps are compared without order; `io.unordered` also ignores the order of lists for problems that say so.
  - Problems without `io` (classes with state, trees, generics) run their *sample tests* (`"sample": true`, or the test called `example`) through the same harness as Submit.
  - Each case runs in its own JVM with the same limits as a test (time, memory, process group), so a loop in one case does not hide the others. The protocol lines carry a random per-run token so the program's own prints cannot be mistaken for them; a line the program prints that looks like a verdict stays program output (the runner's own `RESULT` line is the last one).
- **The runner reports more**: `FAIL` (an assertion did not hold) is told apart from `ERROR` (the code threw), a test has a `status` (`passed`, `failed`, `timeout`, `error`, `not_run`) and the peak heap of its JVM (`mem_kb`, an upper bound). Compile errors are parsed into `{file, line, message}` so the page can point at the line. `Harness.java` files are unchanged.
- **Learning aids are authored content, not a model call.** `problems/<id>/guide.json` has 2 to 4 hints (a nudge, the approach, the key step without the code), an explained approach, the complexity and the theory cards it uses; the reference code is the `reference/` folder that already ships. Theory cards live in `bank/theory/<id>.json` (idea, when to use it, traps, sources and an example that compiles and prints what the card says: the validator and a test run it). Everything is bilingual and starts as `review: draft`. Hints are fetched one at a time, so the page knows how many were used; the solution sits behind an explicit confirmation.
- **Two modes.** *Learn* (default; aids on, no clock) and *Interview* (a clock; theory, hints and solution locked). Simulations are always interview mode: Run is there, the aids are not.
- **Abandoned runs.** `exam_runs.abandoned` (migration v2): the server marks a simulation as abandoned when it was finished with no answer and no code submission in any section. It is listed in the history but not counted in averages, best marks, trends, weak topics or streaks. The migration keeps every row; legacy runs with 0 % and no correct answer in any section are marked, the rest stay as they were.
- A **tutor port** (an optional AI tutor that reads the student's code) is *not* part of this decision: the aids are the deterministic base it would sit on.

## Consequences
**Positive:** the student can test without spending a submission, sees the error with its line and what the program printed, and learns while practicing; the same component serves practice and simulations, so improvements land in both; the content is checked by machines (examples run on the reference solution, theory examples compile); the history stops punishing an abandoned simulation.
**Negative / trade-offs:** reflection supports the types JSON can express (a problem that takes a tree or a custom class has sample tests only); a typed input is text the student must write correctly (the page explains what is wrong); the authored aids cost writing time per problem (the validator warns about the ones still missing); the peak-heap figure is an upper bound, not an exact measurement; running a case costs one JVM start (about 0.3 s).
**Security:** Run executes the student's code like Submit, with the same limits and the same "damage control, not a sandbox" boundary (SECURITY.md). It adds no new capability; its output is capped (60 lines, 4 000 characters). The aid endpoints read fixed folders with validated ids.

## Alternatives considered
- Standard input and output like a judge program: it asks the author to rewrite every problem as a program that parses text; reflection keeps the existing method-style problems.
- An embedded interpreter in the page for the examples: it would not be the JVM the grader uses.
- Calling a model for hints from the start: cost, privacy and non-determinism before the basics exist; it stays a later, optional adapter.
- Counting an abandoned simulation as 0 %: it punishes opening and closing a simulation by mistake and hides real progress.

## Resumen (ES)
Una sola pantalla de trabajo para todos los problemas de código: enunciado y ayudas a la izquierda; editor y consola a la derecha. **Ejecutar** prueba tu código con los ejemplos del enunciado o con tus propias entradas (escritas como JSON y convertidas por reflexión al tipo de cada parámetro), sin gastar un envío ni guardar nada, y es lo único que devuelve lo que tu código imprimió. **Enviar** sigue igual. Las pistas, la teoría y la solución son contenido escrito a mano (no una llamada a un modelo); en modo Entrevista se bloquean. Un simulacro terminado sin enviar nada se marca como abandonado y ya no baja el promedio.
