# Spec 0003: Business-case SQL practice and Java certification questions

- **Status:** Done, with the exceptions listed below (2026-11-25)
- **Date:** 2026-11-25
- **Owner:** Javier Morales Barrera

## Context
The SQL module is five multiple-choice questions per bank: nobody writes SQL. The owner wants lesson-plus-exercise practice on business schemas (sales, employees, products), run for real, with an optional MySQL/MariaDB container for advanced queries. The "Predict the output (Java)" module asks the user to type a result; the owner wants certification-style multiple choice for Java 17, 21 and 25.

## Goals
1. SQL practice: a short lesson, an exercise, a SQL editor, **Run** (shows the result table) and **Submit** (graded).
2. Two engines behind one port: SQLite by default, MariaDB in a container as an option.
3. A new Java certification module with multiple-choice questions for Java 17, 21 and 25.

## Non-goals
No DDL or data-changing exercises in the first release (read-only queries only). No copying of lessons or exercises from Coddy or any other platform; the screenshot is a reference for the *format* (lesson, example, exercise). No official exam questions or "dumps".

## Decisions
**SQL engine**
- Port `SqlEngine.run(schema_id, query, dataset) -> rows | error`. Adapters: `SqliteEngine` (stdlib `sqlite3`, default, no setup) and `MariaDbEngine` (optional).
- `SqliteEngine`: a fresh in-memory database per execution, loaded from the exercise's seed script; an *authorizer* allows only `SELECT` and reads (no `ATTACH`, `PRAGMA`, `load_extension`, writes); a progress handler stops the query after 2 s; one statement only; at most 200 rows returned.
- `MariaDbEngine`: the stdlib has no MySQL driver and the product is stdlib-only, so queries go through `docker exec <container> mariadb --batch` with a read-only user, `max_statement_time`, no network for the container, memory and CPU limits. It is started by `docker compose --profile mariadb up`; without it, the exercises marked `engine: mariadb` are simply not offered. It is validated in CI (a service container) and on the owner's machine; this server has no Docker.
- Exercises are dialect-neutral by default and run on both; those needing MySQL/MariaDB-only features carry `engine: mariadb`.
- **Hidden second dataset.** Each exercise has a visible dataset and a hidden one with different rows. A submission passes only if its result equals the expected result on both, so hard-coded answers fail.
- Result comparison: same columns and same rows; order matters only when the exercise asks for an order.

**SQL content (original schemas and data, synthetic)**
Three business schemas: *shop* (customers, products, orders, order_items), *hr* (employees, departments, salaries), *support* (tickets, agents, customers). First release: 24 exercises across levels (selection and filtering, joins, grouping and HAVING, subqueries, CASE including `CASE` in `ORDER BY`, CTEs, window functions), each with a lesson card (concept, example, TL;DR), expected output, solution and explanation. A new item type `sql` is added to the exam model; the SQL module can mix `sql` items and the existing multiple-choice ones.

**Java certification module**
- New module `java-cert` ("Java certification, 17 / 21 / 25"). The old `java-trivia` stays available as legacy practice but is no longer in the default module list.
- Single-answer and multiple-answer ("choose two") questions with a code snippet, 4–5 plausible options (the length-bias validator applies), explanation, official source (JLS, JDK documentation, JEP) and `min_java` so the form's Java version filters them.
- First release: about 60 questions (20 per version). Topics by version are listed from the official release notes before writing: 17 (records, sealed classes, switch expressions, text blocks, pattern matching for `instanceof`), 21 (record patterns, pattern matching for `switch`, sequenced collections, virtual threads), 25 (the features finalized in that release, taken from the JDK 25 release notes).
- Questions whose answer depends on running code are verified on the JVM. This server has JDK 21: JDK 25 questions stay `draft` and flagged *unverified* until a JDK 25 is available; they are not offered by default until then.

## Acceptance criteria
1. *Given* an SQL exercise, *when* I press Run with a valid query, *then* I see the result table; with an invalid one, the engine's message, without a stack trace.
2. *Given* a query with `DROP`, `ATTACH`, `PRAGMA` or two statements, *then* it is rejected with a clear message and nothing changes.
3. *Given* `SELECT * FROM a CROSS JOIN a CROSS JOIN a ...` that would run too long, *then* it stops within about 2 s with a timeout message and the server stays responsive.
4. *Given* a query that hard-codes the visible answer, *when* I submit, *then* it fails on the hidden dataset.
5. *Given* the MariaDB profile is not running, *then* no `engine: mariadb` exercise is offered and nothing errors.
6. *Given* every SQL exercise, *then* its reference solution passes on both datasets in SQLite (and on MariaDB in CI when applicable) and a wrong solution fails.
7. *Given* the form with Java 17 selected, *then* no question with `min_java` 21 or 25 appears.
8. *Given* `tools/validate_bank.py --strict-quality`, *then* the new questions pass, and every question names an official source.

## Verification
Python tests for 1–5 and 7 using the throwaway server helpers; `tools/validate.py` extended to run every exercise's reference and wrong solutions; a CI job for MariaDB; the owner tries three exercises and the container on his Mac and records it here.

## Security and content rules
User SQL is executed code: the authorizer, timeout, row cap and read-only user are mandatory, and a test covers each. Seeds and lessons are original. Certification questions follow `docs/CONTENT-GUIDELINES.md`: public topics only, own wording, official sources, no logos, an explicit non-affiliation note. Premium content stays outside this repository.

## Open questions
None blocking (MariaDB was chosen as the container image: compatible syntax, simpler licensing).

## Result (2026-11-25)
Branch `lote-3-sql-java-cert`. Decisions that differ from the draft:
- SQL exercises live in their **own module** `sql-lab` (not mixed into the multiple-choice `sql` module): a section is either an exercise section or a question section. Decision recorded in [ADR-0025](../architecture/adr/0025-sql-practice-engines-and-hidden-data.md).
- An SQL exercise is a normal problem (`language: "sql"`), so scoring, attempts, history and sections are the existing ones; the free-practice page stays Java-only.
- 24 exercises (jr 7, mid 9, sr 8) over the datasets `shop`, `hr` and `support`, all dialect-neutral (no exercise needs `engine: "mariadb"` yet).
- Java certification: module `java-cert`, **37 questions**: 12 free in `bank/questions/java-cert.json` (6 for Java 17, 6 for 21, snippets compiled and run in `tests/test_javacert.py`) and 25 in the private pack `packs/interview-lab-java-cert` (Java 17: 10, Java 21: 8, Java 25: 7). 30 answers come from compiling with `javac --release N` and running on JDK 21; the 7 for Java 25 are flagged `unverified` (no JDK 25 here) and are not in the free set. Fewer than the draft's 60: quality over count; more can be added with the same generator.
- Verified here: 27 SQL tests, the 5 java-cert tests, the browser check in the owner's Chrome (lesson, tables, Run, Submit = 100/100).
- **Not verified here:** the MariaDB engine against a real container (only against a fake `docker exec` in `tests/test_sql.py`); it runs in the new CI job `mariadb` and on the owner's machine. Mobile and dark theme of the SQL screen.
- **Update 2026-11-27, first run of the `mariadb` job on GitHub (MariaDB 11):** exercises 008-024 passed on the real server (joins, grouping, subqueries, CTEs and window functions, so the dialect-neutral claim holds there); 001-007 failed for a reason outside the exercises. The `mariadb` image first starts a temporary server that listens on its socket only, runs the init script on it, stops it and starts the real one; the job's wait loop (`SELECT 1` over the socket) was answered by the temporary server, so 001-002 found no read-only user yet and 003-007 found no server during the restart. The loop now waits for the real server (`@@skip_networking = 0`: the image starts the temporary one with `--skip-networking`) and for the read-only user, over the socket as the app does; `MariaDbEngine.available()` now requires that user (with tests); and the job prints the container log when it fails. Asking over TCP was considered and dropped: the client verifies the server certificate by default from MariaDB 11.4, which the image's own `healthcheck.sh` switches off with `--skip-ssl --skip-ssl-verify-server-cert`. **Confirmed on 2026-12-03:** the run for commit 05e572c passed the three jobs (`test`, `docker`, `mariadb`): the 24 exercises pass on MariaDB 11, 001-007 included.

## Resumen (ES)
SQL con lección + ejercicio + editor + botón Ejecutar (ves la tabla) + Enviar (se califica), sobre tablas de negocio (ventas, empleados, soporte), 24 ejercicios iniciales. Funciona sin instalar nada con SQLite; si quieres MySQL/MariaDB, se activa un contenedor opcional. Cada ejercicio se prueba con datos ocultos distintos para que no se pueda "hacer trampa", y las consultas peligrosas o muy lentas se bloquean. El módulo "Predice la salida" se reemplaza por uno de preguntas de opción múltiple para Java 17, 21 y 25 (unas 60); las de Java 25 quedan marcadas como sin verificar hasta contar con un JDK 25.
