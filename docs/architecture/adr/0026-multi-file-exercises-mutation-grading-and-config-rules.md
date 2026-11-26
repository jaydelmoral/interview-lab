# ADR-0026: Multi-file exercises, mutation grading and rule-based grading of configuration files

- **Status:** Accepted
- **Date:** 2026-11-25
- **Deciders:** Javier Morales Barrera, Claude

## Context
The owner wants microservices exercises that feel like an unfinished real project (complete the missing classes, write the unit tests) and a Docker/Kubernetes module with practical work. The product is local and stdlib-only, runs student code on the owner's machine and has no Docker or cluster to rely on.

## Decision
**Multi-file Java exercises.** A problem folder with `files/` and `"files": [{"name", "editable"}]` in `meta.json`. The submission sent to `/api/grade` is a JSON object `{file name: text}` for the editable files. The grader writes the given files from the problem folder, the student's files only under the names the exercise lists (anything else, including paths, is ignored and the given files cannot be replaced), the hidden `Harness.java` and its helpers, compiles them together and runs one JVM per hidden test, as for single files. The editor shows one tab per file (given files read-only) and stores a draft of all of them.

**Mutation grading for "write the tests".** A test of `meta.json` may carry `"overlay": "mutants/m1"`: a folder whose files replace given files (a deliberately broken `PricingService`). The student's tests must **pass** on the correct code (test `correct`) and **fail** on each variant; the harness reports a variant as caught when the student's `run()` throws. A test may say `"requires": "correct"`: variants only count when the correct code passes, so a suite that always fails cannot earn the mutant points. Each variant differs from the correct file by one line (checked by a test). JUnit is not added: the exercises use the helper `Check` of `grader/common/`, which keeps the product free of downloads; a JUnit-based exercise can come later.

**Rule-based grading of configuration files.** `language: "dockerfile" | "yaml"` with `"grader": "rules"`: the file is parsed (a Dockerfile reader and a YAML-subset reader in `domain/configfiles.py`, because the standard library has no YAML) and each test names a rule (non-root user, pinned image, probes, resource limits, no secret in the file, port publishing, healthcheck dependency...). A syntax problem is reported like a compile error with its line; the readers only ever raise `ConfigError` (a fuzz test checks it). Nothing is executed: no Docker, no cluster. Comments are not instructions, so commenting a fix out earns nothing.

**Modules.** Like SQL, the hands-on work lives in its own modules (`microservices-lab`, `containers-lab`) so a section is either exercises or questions; the multiple-choice Docker/Kubernetes questions are the module `containers`.

## Consequences
**Positive:** whole-project and test-writing exercises with objective grading; the exam machinery, attempts and history are reused unchanged; no new dependency; nothing from the submission runs outside the existing JVM grader.
**Negative / trade-offs:** the YAML reader covers a subset (block and simple flow styles, no anchors or complex keys) and says so with an error; rule-based grading checks what the file says, not that it would run; the free-practice page stays single-file Java; student Java code still runs with the owner's permissions (see `docs/SECURITY-MODEL.md`).

## Alternatives considered
- PyYAML: a third-party dependency for one module.
- Running `docker build` or `kubectl apply --dry-run`: needs Docker or a cluster and executes foreign input.
- A JUnit runner: heavier install for little gain over `Check` at this stage.

## Resumen (ES)
Ejercicios de varios archivos (el envío es un JSON con los archivos editables; el calificador solo escribe los nombres que el ejercicio lista), calificación por mutantes para "escribe las pruebas" (tus pruebas deben pasar con el código correcto y fallar con versiones rotas; los mutantes solo cuentan si el código correcto pasa) y calificación por reglas de archivos de configuración (Dockerfile, Compose, YAML de Kubernetes) con un lector de YAML propio. Nada se ejecuta fuera del calificador de Java existente.
