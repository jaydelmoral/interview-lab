# Roadmap

Done in 1.0 / Hecho en 1.0: tailored exam builder, section timers, 9 modules (coding, output quiz, SQL, QA, microservices, DevOps, architecture, security, Unix), bilingual UI with Spanish help, personal bank (links, notes), optional AI generator port, hexagonal architecture, ADRs and diagrams.

Next, in rough priority order / Siguiente, en orden aproximado:
- [ ] More content per module (today 5 questions each) and Python/JavaScript coding exercises with their own graders (the grader is behind a port). / Más contenido por módulo y ejercicios de código en Python/JavaScript.
- [x] Local AI question generator through Ollama (loopback-only, optional) — done, tested with qwen3.5:9b. / IA local con Ollama — hecho.
- [ ] AI / LLM module (prompting, RAG, evaluation questions). / Módulo de IA y LLMs.
- [ ] SQL exercises with a real local engine; PostgreSQL / MySQL / Oracle dialect differences. / Ejercicios de SQL con motor local.
- [ ] JUnit 5 + Mockito: write tests for a class, graded with mutants. Needs Maven. / JUnit con mutación.
- [ ] BDD / Cucumber and functional tests (Spring Boot Test, MockMvc / RestAssured). / BDD y pruebas funcionales.
- [ ] "Broken microservices": multi-file project that does not compile. / Microservicios rotos.
- [ ] Spoken-English practice (text first, voice later). / Práctica oral en inglés.
- [ ] Weakness dashboard across attempts (`workspace/runs`). / Panel de debilidades.
- [ ] Import / export an exercise or bank as a `.zip` from the UI. / Importar y exportar como `.zip`.
- [ ] Network-isolated grading inside Docker. / Calificación sin red.
- [x] PDF support for CV analysis through the system `pdftotext` (optional) — done. / PDF — hecho.
- [ ] Spaced repetition for personal-bank flashcards. / Repaso espaciado.
- [ ] Interview Lab inside the learner's own assistant: a read-only MCP server — built, spec 0018 and ADR-0040 —, its publication — built but not yet used, spec 0019 and ADR-0041: it waits for the owner's accounts and his word for the tag — and a Claude Code plugin — built, spec 0020 and ADR-0042: it works from the first release of the package and needs the owner's word to make the repository a marketplace —, approved by the owner on 2026-12-11. / Interview Lab dentro del asistente de cada persona: servidor MCP de solo lectura (construido), su publicación (construida, aún sin usar: espera tus cuentas y tu palabra para la etiqueta) y un plugin de Claude Code (construido: funciona desde la primera versión del paquete y necesita tu palabra para que el repositorio sea un marketplace; specs 0018 a 0020, aprobadas el 2026-12-11).

## Decisions and backlog added 2026-11-10 / Decisiones y pendientes (2026-11-10)

**Release scope / Alcance del primer release:** **local only**, single user on their own machine; each user is responsible for the data and software they load. No hosted service, no accounts, no personal-data processing by the project. A cloud edition is a later, separate refactor (see below). / Solo local; cada usuario es responsable de lo que carga e instala. La nube es un refactor posterior.

**MUST-HAVE (question bank) / Obligatorio:** every question carries a **source** (link to official documentation) and a **review status** (`draft` → `reviewed` + reviewer + date). The validator rejects questions without a source; unreviewed questions are flagged in the UI. A wrong grade destroys trust. / Cada pregunta con fuente oficial y estado de revisión; el validador rechaza las que no la tengan.

**Next / Siguiente**
- [x] SQLite history (`workspace/ilab.db`) with `profile_id` from day 1 — done, see ADR-0017. / Historial en SQLite — hecho.
- [x] Analytics dashboard (`/history`): trend, per module, weak topics, time used vs allotted, per-exercise progress — done. / Tablero de analítica — hecho.
- [x] Question bank: sources + review status mandatory (validator, ADR-0018); 276 senior/staff/principal questions written into a separate private pack (all `draft`, awaiting human review). / Banco con fuentes — hecho; falta la revisión humana.
- [ ] Human review pass of the draft questions (`tools/mark_reviewed.py`).
- [x] In-browser editor: **Monaco** (optional, pinned + hash-verified install; Java code assist from the JDK's own compiler, on by default with a checkbox to turn it off) — done, ADR-0020 and ADR-0030; errors underlined while typing and automatic imports (quick fix and with the suggestion) — done, spec 0009 and ADR-0031. / Editor Monaco — hecho; errores subrayados e imports automáticos — hecho.
- [x] Browser tests of the editor (Playwright and Chromium against the real app, in their own CI job) — done, spec 0010 and ADR-0032; the simulations, the assessment and the history can follow. / Pruebas de navegador del editor — hecho; falta cubrir simulacros, evaluación e historial.
- [x] Release process: a changelog, the container image (amd64 and arm64, with the editor) and the GitHub Release published by CI from a tag, README pictures of the editor — done and merged, spec 0011 and ADR-0033; the first tag (1.1.0) waits for the owner. / Proceso de release — construido; la primera etiqueta la decide el dueño.
- [x] Phase 3, step 1: **My submissions** tab (every graded submission with its result and code, load it back into the editor), progress per exercise (`/api/progress`), the solution unlocked by the first submission — done, spec 0012 and ADR-0034. / Fase 3, paso 1 — hecho.
- [x] Phase 3, step 2: the **Catalog** page (`/catalog`): every exercise with its state, best score, submissions and last date, search (ignoring case and accents), filters (module, difficulty, state, topic) and sort (including *never practised first*), the view kept in the address, a *Continue* button — done, spec 0013 and ADR-0035. / Fase 3, paso 2 — hecho.
- [x] Phase 3, step 3: **preparation paths** (`bank/paths/*.json`, ten ship; yours in `workspace/paths/`): the exercises of a topic from easier to harder, a *Paths* view in the catalog with the progress along each path and a button to the next exercise, checked by `tools/validate.py` (every exercise on a path, no repeats, the difficulty never goes down) — done, spec 0014 and ADR-0036. / Fase 3, paso 3 — hecho.
- [x] Phase 3, step 4: **today's challenge** (one exercise a day from the history: what you tried and did not solve, else your weakest module, else the easiest left; stable during the day), the **streak** on its card, and an **activity calendar** of 26 weeks in History — done, spec 0015 and ADR-0037. / Fase 3, paso 4 — reto de hoy, racha y calendario: hecho.
- [x] Phase 3, step 5: **review what I missed**: a *Review* page that gathers the questions missed in the simulations (the ones missed again and again first, with how many simulations missed them), a count of the exercises attempted and not solved with a link to the catalog, and a link from each weak topic of the History — done, spec 0016 and ADR-0038; the menu now has its own row below 1200 px. / Fase 3, paso 5 — hecho. Siguiente idea: estado de «ya repasada» y guardar el código de las preguntas que lo tienen (necesitan tabla y migración).
- [x] The lists of exercises with a traffic light of difficulty, one order (difficulty, then time) and the platform where the idea was seen, plus four new exercises on a *Coding assessment warm-up* path — done and merged, spec 0017 and ADR-0039. / Listados con semáforo, orden y plataforma, y cuatro ejercicios nuevos — hecho y fusionado.
- [ ] Editor follow-ups: go to definition, parameter names and Javadoc of the JDK's methods (from `src.zip` when it is installed), more quick fixes, removing unused imports, warnings behind their own switch. / Siguientes del editor.
- [x] *Run* (the statement's examples and your own input, with the program's output) vs *Submit* (hidden tests), see spec 0005 and ADR-0027 — done. A language picker is in place with Java only; Python and JavaScript need their own graders. / *Ejecutar* contra *Enviar* — hecho; el selector de lenguaje existe con Java.
- [x] Runtime registry + `python3 install.py` (confirmation, no shell, never from the web UI) and read-only detection in the app — done, ADR-0019. Next: a Python code grader that uses it. / Instalador — hecho; falta el calificador de Python.
- [ ] Document "desktop-first": no mobile work (real interviews use a laptop). / Diseñado para escritorio.
- [ ] Privacy notice in README: nothing leaves your machine; you are responsible for the CV and links you load. / Aviso de privacidad local.

**Later (cloud edition) / Después (nube)** — only after the local release works:
- [ ] ADR "local edition vs cloud edition", threat model and a design doc **before** any public exposure.
- [ ] Sandboxed code execution (containers, no network, non-root, CPU/memory/time limits, separate host from the data).
- [ ] Authentication: do **not** hand-roll. Preferred: a managed or self-hosted OIDC provider (e.g. Keycloak, Auth0, Cognito, Supabase Auth) with Google/GitHub sign-in, passkeys (WebAuthn) and TOTP; if passwords are stored, `argon2id`, email verification, rate limiting and lockout.
- [ ] Postgres migration (the SQLite schema already carries `profile_id`).
- [ ] Pricing model: monthly plan with included attempts + extra packs; cost budget (cloud + AI) and per-user quotas; payment through a processor (never handle card data).
- [ ] Privacy-law review (personal data in CVs) and terms of service before offering a hosted service.
- [ ] Licence strategy decided **before** publishing (see `docs/architecture/adr/0012` and the open-core discussion): premium question packs live in a separate private repo, never in the public history. DCO is not enough to dual-license later: **no external PRs until a CLA exists** (see ADR-0016).
