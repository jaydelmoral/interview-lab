# ADR-0025: SQL practice: engines behind one interface, grading on visible and hidden data

- **Status:** Accepted
- **Date:** 2026-11-25
- **Deciders:** Javier Morales Barrera, Claude

## Context
The SQL module only had multiple-choice questions. The owner wants lesson-plus-exercise practice on business schemas (sales, employees, support), with a result table, and real MySQL/MariaDB for advanced queries. The product is local and stdlib-only; the code the student writes is executed, so it must be safe.

## Decision
- An SQL exercise is a **normal problem folder** with `language: "sql"` (module `sql-lab`): the exam model, the per-attempt server state, `/api/grade`, the sections and the history work unchanged. A `GraderRouter` sends each submission to the JVM grader or to the SQL grader by language.
- **Two engines behind one shape** (`run(seeds, query) -> {columns, rows, truncated, ms}` or `SqlError`): `SqliteEngine` (default, stdlib: in-memory database per execution, an authorizer that only allows reading, a progress handler that stops a query after 2 s, limits on value and statement length, 200 returned rows, one statement) and `MariaDbEngine` (optional: `docker exec` into a container with no published port on an internal network; the data is seeded as the administrator into a throw-away database, the student's query runs as a user with only `SELECT` on it and a `max_statement_time`, then the database is dropped). The stdlib has no MySQL driver and the product keeps no third-party Python dependency, hence `docker exec`. An exercise that names `engine: "mariadb"` is offered only while that engine answers.
- **Grading compares results, not text**: the reference `solution.sql` and the student's query run on the same data; same number of columns, same rows (order only when the exercise says `ordered`), column names ignored, numbers compared by value. Each exercise is graded on a **visible** dataset and on a **hidden** one with the same shape and other rows (`sqlsets/<name>/data.sql` and `data_hidden.sql`): a query that hard-codes the visible answer passes the first test and fails the second, and the feedback explains why without showing the hidden rows.
- Seeds are **dialect-neutral** (plain types, `INSERT ... VALUES`, dates as text); the exercises avoid SQLite-only and MariaDB-only functions, so the same reference solutions must give the same verdicts on both engines: `tools/validate.py` checks them on SQLite, and the CI job `mariadb` runs `tools/validate.py --sql-only` on a MariaDB container.
- `tools/validate.py` proves every exercise: the reference scores 100 %, the starter does not, the reference returns rows on both datasets and different ones, and a hard-coded answer fails the hidden test.
- Read-only for now: no exercises that change data.

## Consequences
**Positive:** no new infrastructure for the default case; the whole exam machinery is reused; safe by construction (reading only, bounded time and size); the hidden dataset makes the score meaningful.
**Negative / trade-offs:** SQLite is not MySQL (functions and edge cases differ), which the optional engine addresses; the MariaDB path is exercised by the CI job and by the owner's machine, not on the development server (no Docker there); `docker exec` per run is slower than in-process SQLite; the free-practice page is Java-only, SQL exercises run inside simulations.

## Alternatives considered
- A Python MySQL driver (PyMySQL): a third-party dependency for an optional feature.
- Running the student's SQL on a persistent database: state would leak between runs and attempts.
- Comparing query text: brittle and unfair; results are what matter.

## Resumen (ES)
Un ejercicio de SQL es un problema normal con `language: "sql"`, así que todo el sistema de simulacros funciona igual. Dos motores con la misma forma: SQLite (por defecto, sin instalar nada, solo lectura, con límite de tiempo) y MariaDB opcional en un contenedor sin puertos publicados. La calificación compara resultados (no texto) sobre datos visibles y sobre datos ocultos con otras filas, así no se puede "hacer trampa" fijando la respuesta del ejemplo.
