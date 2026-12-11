# Changelog

All notable changes to Interview Lab. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the versions follow [Semantic Versioning](https://semver.org/). The notes of a version are the text of its GitHub Release (`tools/release_notes.py` reads them from here), and how a release is made is in [docs/RELEASING.md](docs/RELEASING.md).

## [Unreleased]

### Added
- **My submissions** (spec 0012, step 1 of phase 3): a tab on the practice page that lists every graded submission of the exercise, newest first, with its time, its result (*Accepted*, *X of Y tests*, *Did not compile*) and its points. Open one to read its code, load it back into the editor (it asks first) or copy it. Submissions made before the tab existed are listed too, with their result taken from your history. The **reference solution now unlocks after your first submission**. A progress summary of every exercise (new, attempted, solved, best score) is available to the catalog and the daily challenge that follow.
- **A catalog of the exercises** (spec 0013, step 2 of phase 3): a *Catalog* page, in the menu and as *← Catalog* on the practice page, with every exercise and how you are doing in it (*New*, *Attempted* or *Solved*, your best score, how many submissions, the date of the last one). **Search** by title, topic, module or difficulty (case and accents do not matter), **filter** by module, difficulty, state or topic (click a topic on a row), and **sort**, including *Never practised first*, the list of what you have not touched. Your choices stay in the address, so a reload, the back button or a bookmark brings the same list back, and **Continue** goes to the last exercise you opened. It only reads: nothing is written and the server has no new endpoint.
- **Preparation paths** (spec 0014, step 3 of phase 3): ten paths, each the exercises of one topic from easier to harder (maps and counting, arrays and searching, classic structures, streams, design and patterns, resilient services, three of SQL, and Docker and Kubernetes), and every exercise is on at least one. A **Paths** view in the catalog shows, for each path, its summary, how many exercises and minutes, a bar of what you have solved and attempted, and a button to the **next exercise** (*Start*, *Continue* or *Path completed*); open a card to see its exercises in order with your state and best score. Nothing is locked. The paths are JSON files (`bank/paths/`), you can add your own in `workspace/paths/`, and `tools/validate.py` checks them (every exercise exists and appears once, the difficulty never goes down, both languages, every built-in exercise on a path). New endpoint: `GET /api/paths`.
- **Today's challenge, the streak and an activity calendar** (spec 0015, step 4 of phase 3): a card at the top of the catalog suggests one exercise a day and says why: something you tried and have not solved, else one from the weakest module of your simulations, else the easiest you have left, with the topics you missed first. It is worked out from what you had done when the day began, so it does not change while you work; the button says *Start*, *Continue* or *Solved today*, and the card tells your streak and whether today already counts. The History gains a **calendar** of the last 26 weeks, Monday first, five levels of colour and the same facts in words (active days, current and longest streak). New endpoint: `GET /api/daily`; `GET /api/history` gains `activity` and `kpis.longest_streak` (nothing that was there changes). Nothing is stored.
- **Review what I missed** (spec 0016, step 5 of phase 3): a *Review* page (*Repasar* in the menu) that gathers the questions you missed in your simulations, from all of them: one card per question, the ones you keep missing first, with how many simulations missed it and the last time; open one for the correct answer and the explanation. Filters by section, by topic and *Missed more than once*, kept in the address. A card counts the exercises you tried and have not solved and takes you to them in the catalog, a topic that has exercises offers them, and each topic of *Topics you miss most* in the History links to its review. New endpoint: `GET /api/review`. Nothing is stored.
- **A traffic light in every list of exercises** (spec 0017): the drop-down of the practice page and the Catalog now say how hard each exercise is with a symbol and a word (🟢 Verde - Fácil, 🟡 Amarillo - Media, 🔴 Rojo - Difícil), its estimated time, and a **legend with the platform where the idea was seen** (*Original* for those written for this app): `[🟢 Verde - Fácil] Nombre · 20 min - CodeSignal`. They go from easy to hard and, within a level, from the shortest to the longest, in the drop-down and in the Catalog's *Suggested order*; changing the language draws the list again; the Catalog's search finds the platform's name. `GET /api/problems` gains `platform`; `meta.json` may carry it.
- **Four new exercises and a path** (spec 0017): *Validate Arithmetic Results* (easy), *Command History Expansion* (medium), *Brightest Point on the Street* (medium) and *Diagonal Bounce Until Corner* (hard), each with a statement in both languages, signature, constraints, examples, three hints, a reference solution and hidden tests, on the path *Coding assessment warm-up*.

### Changed
- The Catalog's *Suggested order* is now by module and, inside each, by difficulty and time (it used to follow the files).

### Fixed
- **The menu pushed the language and theme buttons out of view** between 901 and about 1190 px wide (it already did between 901 and 1057 px, and the new menu entry made the range longer): below 1200 px the menu now has a row of its own, and the sticky bars of the practice and exam pages follow the real height of the bar.

## [1.1.0] - 2026-12-05

### Added
- **A practice workspace** (spec 0005): the statement, a code editor and a console on one screen. **Run** tries your code on the statement's examples or on your own input and shows your program's output and its errors with their line, apart from **Submit**, which runs the hidden tests. *Learn* mode adds hints, theory cards and an explained solution; *Interview* mode locks them.
- **A general coding assessment** (spec 0006): four coding tasks under one clock that adjusts to their difficulty, autosave, a score from 0 to 600, and optional integrity information (tab switches and pastes) that you can see and turn off.
- **Free section order in simulations** (spec 0007): a menu of sections, in any order, with completed sections you can come back to review and edit while there is time.
- **Code assist for Java in the editor** (specs 0008 and 0009; needs the optional Monaco editor): the methods of the real type after a dot with their generics (also through `var`, lambdas and the exercise's other files), names in scope, parameter hints, hover, templates such as `sout` and `fori`, **compiler errors underlined while you type**, and **imports added for you**, either with the suggestion or with a quick fix. The JDK's own compiler does it in a helper process that only analyses your code and never runs it. It is on by default, with a checkbox in ⚙ to turn it off, and `ILAB_ASSIST=0` turns the service off.
- **Business-case SQL practice** (spec 0003): 24 exercises with hidden data, on SQLite, with MariaDB as an option in a container; and a Java certification-style module.
- **Microservices project exercises and a Docker / Kubernetes module** (spec 0004): small multi-file projects, a "write the tests" exercise graded with mutants, and Dockerfile, Compose and Kubernetes files checked by rules.
- **A usability batch and more variety** (specs 0001 and 0002): the report of any past simulation from *My simulations*, a larger editor, a timer that stays in view, questions that do not repeat across recent simulations, and ten more coding exercises.
- **A container image** on GitHub Container Registry, for `linux/amd64` and `linux/arm64`, with the editor included: `ghcr.io/jaydelmoral/interview-lab`.
- **Browser tests** of the editor (spec 0010): Chromium driven by Playwright against the real app, in their own CI job (a test-only dependency).

### Changed
- **Licence:** the code is AGPL-3.0 with additional attribution terms, and a commercial licence is available on request (ADR-0024). The free exercises and questions stay under CC BY 4.0.
- The free question bank was rewritten so that the right answer cannot be guessed from its length, and the validator measures it.

### Fixed
- A code submission made in time but graded after its section had closed counted as zero.
- A malformed question of your own, or an id or link of the wrong type, made a simulation fail with a server error.
- Saved answers are cleaned before they are stored.

## [1.0.0] - 2026-11-10

### Added
- The first version: a tailored exam builder with a timer per section, nine modules (coding, output quiz, SQL, QA, microservices, DevOps, architecture, security and Unix), a bilingual interface with Spanish help, a personal bank of links and notes, an optional AI question generator, and a hexagonal architecture with its ADRs and diagrams.
