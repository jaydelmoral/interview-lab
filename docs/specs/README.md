# Specs (light spec-driven development)

Every medium or large change starts as a short spec in this folder. A spec is approved by the product owner **before** code is written; the code, the tests and the ADR (when a design decision is made) follow from it.

**Flow:** spec (Draft) → owner approves (Approved) → tests derived from the acceptance criteria → code → ADR if a decision was made → spec marked Done with the commit range.

Small fixes (a typo, a one-line bug) do not need a spec.

## Template
1. **Context** — what hurts today, in two or three sentences.
2. **Goals / Non-goals** — what this batch delivers and what it deliberately does not.
3. **Decisions** — choices already made, with the reason.
4. **Acceptance criteria** — Given / When / Then, each one checkable by a test or a manual step.
5. **Verification** — automated tests, manual browser check, measurements.
6. **Security and content rules** — new inputs, new execution, licensing and premium separation.
7. **Open questions** — only what still blocks.
8. **Resumen (ES)** — a short summary so the owner can approve in Spanish.

## Batches

| Spec | Batch | Status |
|---|---|---|
| [0001](0001-usability-batch.md) | Usability: report from "My simulations", section order, large editor, sticky timer, second Finish button | Done |
| [0002](0002-landing-and-variety.md) | Landing layout and question variety (no repeats), new coding exercises | Done |
| [0003](0003-sql-practice-and-java-certification.md) | Business-case SQL practice (SQLite, optional MariaDB) and Java 17/21/25 certification questions | Done* |
| [0004](0004-microservices-and-containers.md) | Microservices project exercises and a Docker / Kubernetes module | Done* |
| [0005](0005-guided-practice.md) | Practice workspace (phase 1): Run vs Submit, typed inputs, hints, theory, modes, abandoned runs | Done, checked in a browser (merged 2026-12-04; amended 2026-12-11: every Java exercise can Run) |
| [0006](0006-assessment-mode.md) | Assessment mode (phase 2): four tasks, one clock, scaled score, optional integrity information | Done, checked in a browser (merged 2026-12-04) |
| [0007](0007-free-section-order.md) | Free section order: a section menu, completed sections, review and edit while there is time | Done, checked in a browser (merged 2026-12-04) |
| [0008](0008-code-assist.md) | Code assist: Java suggestions after a dot, parameter hints and hover from the JDK's own compiler, on by default with a checkbox | Done, checked in a browser (merged 2026-12-04) |
| [0009](0009-live-errors-and-imports.md) | Live compiler errors underlined while typing, and automatic imports (with the suggestion and as a quick fix), in the Java editor | Done, checked in a browser (merged 2026-12-04) |
| [0010](0010-browser-tests.md) | The editor's behaviour checked by a machine: Playwright and Chromium against the real app, in its own CI job | Done, checked in CI (merged 2026-12-04) |
| [0011](0011-release-1-1.md) | Release 1.1: a changelog, a container image published by CI, the screenshots of the editor; the tag itself waits for the owner | Done, checked in CI (merged 2026-12-07); the tag waits for the owner |
| [0012](0012-progress-and-my-submissions.md) | Phase 3, step 1: progress per exercise (new / attempted / solved, best score) and a "My submissions" tab with the code of each submission; the solution unlocks after the first one | Done, checked in a browser (merged 2026-12-07) |
| [0013](0013-catalog.md) | Phase 3, step 2: the catalog page, every exercise with its state and best score, search, filters (module, difficulty, state, topic) and sort, kept in the address | Done, checked in a browser (merged 2026-12-07) |
| [0014](0014-paths.md) | Phase 3, step 3: ten preparation paths (the exercises of a topic in order, easier to harder) with their progress and a button to the next exercise, as a view of the catalog | Done, checked in a browser (merged 2026-12-07) |
| [0015](0015-daily-challenge.md) | Phase 3, step 4: today's challenge (one exercise a day, from the history), the streak, and a 26-week activity calendar in History | Done, checked in a browser (merged 2026-12-07) |
| [0016](0016-review-what-i-missed.md) | Phase 3, step 5: review what I missed, the questions missed in the simulations gathered in one page (how many simulations missed each), with filters, and a way in from the History | Done, checked in a browser (merged 2026-12-10) |
| [0017](0017-exercise-list-and-new-exercises.md) | The lists of exercises with a traffic light, ordered by difficulty and time, with the platform where the idea was seen; and four new exercises | Done, checked in a browser (merged 2026-12-10); amended 2026-12-11: no colour name, dots in the page's palette |
| [0018](0018-mcp-server.md) | Interview Lab in the learner's own assistant: a read-only MCP server (`interview-lab-mcp`, stdio, a thin client of the HTTP API) and the solution locked on the server until the first submission | **Accepted and built** (2026-12-11) |
| [0019](0019-publish-mcp-server.md) | Publish the MCP server on PyPI and in the official MCP Registry (trusted publishing, its own versions and tags) | **Published** 2026-12-14 (`interview-lab-mcp` 0.1.0 on PyPI and in the official MCP Registry; open: the recipes run inside the assistants and the public container image) |
| [0020](0020-claude-code-plugin.md) | A Claude Code plugin and marketplace (a skill, three commands, the server pinned) and where else to list it | **Built** 2026-12-11 (files, generator, tests; nothing run in Claude Code yet); the package it pins is on PyPI since 2026-12-14, and the owner's word makes the repository a marketplace |
| [0021](0021-raffle-ticket-rules-exercise.md) | A new exercise, *Raffle Ticket Rules*: write lambdas and return them from methods (odd, prime, palindrome), first on the *Streams and lambdas* path | **Built** 2026-12-15 (requested in chat by the owner; checked with 22 wrong and 5 correct solutions) |
| [0022](0022-lambdas-and-streams-exercise-set.md) | Ten exercises on lambdas and streams, loaded from the owner's set (methods that return lambdas, a map of lambdas, `Predicate` and `Function` pipelines, grouping and sorting streams), all on the *Streams and lambdas* path | **Built** 2026-12-18 (requested in chat by the owner; checked with 91 wrong and 32 correct solutions) |
| [0023](0023-trainer-mode.md) | Trainer mode: a **Tutor** tab (Learn mode only) that copies an instruction for the learner's own Claude and says how to open its side panel in Chrome; the research on whether a page can open that panel (it cannot: nothing is documented) and the alternatives, not built | **Built** 2026-12-19 and published 2026-12-28 (requested by voice by the owner, who approved publishing it as built; the pop-up of the web form is still his to try) |

Order of work: 0001 → 0002 → 0003 → 0004 → 0005 → 0006 → 0007 → 0008 → 0009 → 0010 → 0011 → 0012 → 0013 → 0014 → 0015 → 0016 → 0017 → 0018 → 0019 → 0020 (the last three were approved by the owner on 2026-12-11 and are built one lote at a time) → 0021 (asked for by the owner in chat on 2026-12-15: one exercise) → 0022 (asked for by the owner in chat on 2026-12-18: a set of ten exercises) → 0023 (asked for by the owner by voice on 2026-12-19: the trainer mode). Each batch ends merged to `main` only after its acceptance criteria pass and the owner has seen it in a real browser.
