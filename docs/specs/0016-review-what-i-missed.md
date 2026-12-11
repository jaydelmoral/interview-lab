# Spec 0016: Review what I missed, the questions of the simulations gathered in one page (phase 3, step 5)

- **Status:** Scope approved by the owner on 2026-12-04 (chat: "do 1 to 4"; item 4 is phase 3 of his prompt of 2026-12-02, and "review what I missed" is from his queue of 2026-11: *a "review what I missed" mode and a study plan from the history*). The written spec has not been reviewed by him; the defaults in *Open questions* are mine. Built, and checked in a real browser (Chromium, spec 0010); merged to `main` on 2026-12-10 with his OK ("push them all, please").
- **Date:** 2026-12-07
- **Owner:** Javier Morales Barrera

## Context
Two places already know what the person got wrong, and neither lets them *go over it*. The catalog (spec 0013) can list the exercises that were attempted and never solved. The History keeps, for each finished simulation, the questions missed in it with the correct answer and an explanation, but one simulation at a time, behind a click, and a question missed in three simulations appears three times in three places: the person cannot see that they **keep** missing it, which is exactly what is worth reviewing. The History also lists the topics most missed, as a bar, with nowhere to go from there.

## Goals
1. **`GET /api/review`**: the questions missed in finished simulations, **gathered across all of them**: one entry per question, with how many simulations missed it and when it was last missed, the ones missed most first.
2. **A *Review* page** (`/review`, *Repasar* in the menu): a summary (questions to review, how many were missed in more than one simulation, exercises attempted and not solved), a card that sends to those exercises in the catalog, and the questions as cards that open to show the correct answer and the explanation. Filters by section, by topic and *missed more than once*.
3. **The view lives in the address** (`?section=`, `?topic=`, `?repeated=1`), like the catalog, so a reload or a bookmark brings the same list back.
4. **A way in from the History**: each topic of *Topics you miss most* becomes a link to the review of that topic.
5. **A way out to practice**: when a topic of a question has exercises in the catalog, the card offers them (`/catalog?topic=<tag>`).

## Non-goals
Remembering what was reviewed (no new table: the list is always everything missed); spaced repetition; a quiz or a simulation made of the missed questions; deleting entries; the answer the person gave (it is not stored); the code of a question that has code (the history keeps the text of the question, not its snippet); a second list of exercises (the catalog already has it); changing the per-simulation detail of the History.

## Decisions
**Derived, nothing stored** (as in ADR-0037). The questions are already stored, one row per missed question per simulation. The server only gathers them.

**What "the same question" means.** The key is the section, the text of the question, the expected answer and the explanation, all four. Texts such as *What does this program print?* are used by many different questions, and it is the answer and the explanation that tell them apart; keying on the text alone would merge them and invent repeats. `times` is the number of **different simulations** that missed it (the same question twice in one simulation counts once), `last_seen` is the date of the latest of those, and `tags` is the union of the tags of its entries (at most six, in the order they were found).

**Which simulations.** The finished ones that sent something. A simulation finished with nothing sent is *Abandoned* in the History and does not count there, so its questions are not "missed" here either.

**Order and size.** `times` high to low, then `last_seen` newest first, then section and text, so the answer is always in the same order. At most 300 questions are sent (the history keeps at most 200 per simulation); `total` says how many there were.

**The response.**
```json
{"questions": [{"section": "SQL", "question": "…", "expected": "…", "explanation": "…", "tags": ["join"], "times": 3, "last_seen": "2026-12-05"}], "total": 32}
```
Texts are as stored. The page does not need the exam or the run: a question is a card by itself.

**Exercises are not repeated here.** The state of an exercise is defined once (ADR-0034) and the catalog already lists the attempted ones with their score and a link. The page reads `GET /api/progress` and `GET /api/problems` as the catalog does, only to **count** the exercises attempted and not solved and to know which topics have exercises; it links to `/catalog?state=attempted&sort=recent` for the list. If those two reads fail, the questions still show, without the exercise numbers and without practice links.

**The page.** A header like the other pages, a summary line, the exercises card, the controls, the count and the cards. A question card is a native `<details>`: closed, it shows the section, the question and, when `times` is more than 1, how many times (`×3`) and the last date; open, the correct answer, the explanation, its topics as buttons that filter the list, and the practice links. Controls: a section selector (the sections that appear), the topics most frequent among the questions as buttons, and a button *Missed more than once*, each with the count that follows the rest of the choices, and *Clear filters*. The view is kept in the address with the same cleaning as the catalog: a value that is not one of the known sections or topics is dropped, and nothing from the address is drawn as HTML.

**Where it lives.** A page of its own, with *Repasar* in the menu between *Catálogo* and *Historial*. The History's weak topics link to `/review?topic=<tag>`. The Home page is not touched.

## Acceptance criteria
1. `GET /api/review` answers `{questions, total}` and only reads (POST and DELETE are 404 or 405).
2. A question missed in two simulations is one entry with `times: 2` and the date of the latest; the same text with another answer or another explanation is another entry; a question missed twice in the same simulation counts once for that simulation.
3. The order is `times` high to low, then `last_seen` newest first, then section and text; at most 300 are sent and `total` counts all.
4. A simulation finished with nothing sent is left out; `tags` is the union, at most six, in the order found.
5. With no history the answer is `{questions: [], total: 0}`; an unreadable history is not an error.
6. The page shows the summary with its three numbers; the exercises card says how many are attempted and not solved and links to the catalog (and says there are none when there are none); each question is a card that opens to its answer and explanation, with `×n` and the last date when `n` is more than 1.
7. The filters (section, topic, *missed more than once*) combine, their counts follow the rest of the choices, they live in the address, a value that is not valid is dropped, and *Clear filters* resets them; with no match there is an empty state with that button; with no questions at all, an empty state that says how they appear.
8. A topic button on a card filters the list; the practice link appears only for a topic that has exercises in the catalog, and goes to `/catalog?topic=<tag>`.
9. A failed read of the progress or of the exercises does not hide the questions; a failed read of the questions says so.
10. Each topic of the History's *Topics you miss most* links to `/review?topic=<tag>` (encoded).
11. The menu has *Repasar* in both languages and marks it on this page; every text of the page exists in Spanish and in English; what comes from the history is escaped, and links are encoded.
12. The page reads well in the dark and the light themes and nothing overflows at 1280 px, and a narrow screen does not break the cards.
13. All earlier tests keep passing, and every page keeps working under the strict Content-Security-Policy.

## Verification
- **Domain and service (Python):** gathering, the key, `times`, the order, the cap, the abandoned, the tags, with plain data.
- **Endpoint:** over the real server with simulations seeded through the history.
- **Page source:** texts in both languages, escaping, encoding, the address cleaning, the failure paths, the styles, the menu, the History link.
- **In a real browser (Chromium, spec 0010):** the cards and their opening, each filter and the combination, the address, the empty states, a topic button, the practice link, language and theme, overflow, the History link.
- **Mutation check:** break the code on purpose, one rule at a time, and see a test fail (green baseline first).
- **A read-only look at the real server** after the restart.

## Security and content rules
Read only: nothing is written and nothing leaves the machine. The texts are the person's own history, but they were built from banks and, in a simulation made from a CV, possibly from generated or fetched text: they are escaped like every dynamic text and never drawn as markup. The section and the topic of the address are only compared with the lists that exist and used as text; the links encode their values.

## Result (2026-12-08)
Built as written, plus one fix that adding the menu entry made necessary.
- **Server:** `domain/review.py` (the gathering, pure), `application/review.py` (the use case) and `GET /api/review`.
- **Pages:** `web/review.html` and `web/review.js` (the pure `rvClean`, `rvSane`, `rvMatches`, `rvSelect` and `rvTopics`, then the page), the menu entry in `web/common.js`, the topic links of the History in `web/history.js`, and the styles in `web/common.css`, which use only the colours of the theme.
- **The menu.** Measuring the new entry showed that the app bar already overflowed the page between 901 and 1057 px (the language and theme buttons were pushed out of view) and that a seventh entry stretched that range to about 1190 px, longer in English. Below 1200 px the menu now has a row of its own, and the bar publishes its real height as `--appbar-h` for the sticky bars (62 px on a wide screen, as before). See ADR-0038.
- **Tests:** 39 more in the Python suite (620 in all; 11 skipped without a browser) and 21 more in the browser (90 in all).
- **Checked on a real history, read only:** keying a question on its text alone would have invented repeats (texts such as *What does this program print?* belong to many different questions); keying on the four texts does not. That is why the key is the four texts.
- **Mutation check:** 56 deliberate breakages of the code (the key, the abandoned simulations, the count of simulations, the order and the cap, the tags, each filter and the address, the escaping and the encoding, the exercises card, the failed reads, the empty state, the History link, the menu, the sticky offset and the styles), all 56 detected. The first run left one alive (a tag written twice in a question counted twice, and the test case did not change the order); the case now does.
- **Review:** reading my own work I fixed three things before they shipped: the empty state replaced the controls, which would have broken a language switch; the topic links of the History did not look like links (they now have a dotted underline and a description); and a test read the sticky offset before the observer had answered.
- **Left as non-goals:** a *reviewed* state, spaced repetition, a quiz made of the missed questions, the code of the questions that have it (the history does not store it). A *reviewed* state and the code are the next ideas: both need a table or a migration.

## Open questions
Defaults of mine, easy to change:
1. **One entry per question across simulations**, not one list per simulation: that is what shows what is *kept* being missed.
2. **There is no "reviewed" state.** The History records what was missed, not what was later answered right, so a question the person has since mastered stays on the list; the order (most missed first) and the last date are what help. A state needs a table; it can come later.
3. **The code of a question is not shown**, because it is not stored: a question such as *What does this program print?* shows its answer and explanation without the snippet. Storing it is a change to the history, with a migration, for a later batch.
4. **At most 300 questions.** The History keeps at most 200 per simulation; with a few simulations this is never reached.
5. **The key is the four texts together**, so a small edit of an explanation in the bank makes the same question two entries. That is rare and harmless.

## Resumen (ES)
Esta entrega reúne en una sola página, **Repasar**, las preguntas de simulacros que has fallado. `GET /api/review` junta lo que el historial ya guarda: una entrada por pregunta (misma sección, texto, respuesta y explicación), con **cuántos simulacros la fallaron** y la última fecha, las más falladas primero; los simulacros terminados sin enviar nada no cuentan. La página muestra un resumen, una tarjeta que lleva a los ejercicios intentados y sin resolver (que ya lista el Catálogo) y las preguntas como tarjetas que se abren para ver la respuesta correcta y la explicación; con filtros por sección, por tema y «falladas más de una vez», guardados en la dirección. En Historial, cada tema de «Temas que más fallas» enlaza a su repaso, y en cada pregunta, si el tema tiene ejercicios, hay un enlace para practicarlos. No se guarda nada nuevo. Límites que quedan dichos: no hay estado de «ya repasada» y no se muestra el código de las preguntas que lo tienen (el historial no lo guarda).
