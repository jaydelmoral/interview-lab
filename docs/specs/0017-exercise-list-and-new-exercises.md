# Spec 0017: The lists of exercises with a traffic light, ordered by difficulty and time, with the platform where the idea was seen; and four new exercises

- **Status:** Requested by the owner on 2026-12-10 (chat: four exercises he met in a general coding assessment and did not finish, with the brief in a document; and, for the list, "a traffic light of difficulty, ordered by difficulty and estimated time, and a legend of the platform where they were found, something like *[Green - Easy] Name of the exercise - LeetCode*"). The written spec has not been reviewed by him; the defaults in *Open questions* are mine. Built, and checked in a real browser (Chromium, spec 0010); merged to `main` on 2026-12-10, after the owner chose to publish the platform label as it is (see *Open questions* 2).
- **Date:** 2026-12-10
- **Owner:** Javier Morales Barrera

## Context
The drop-down of the practice page lists the 56 exercises of a module in the order the files happen to have, saying only the title and the minutes. To choose what to practise today the person has to open each one to learn how hard it is, and nothing says where an idea was seen. At the same time the owner met four tasks in a real assessment, did not finish them, and wants to practise them with the same tools as the rest.

## Goals
1. **A traffic light in every list of exercises**: green for easy, yellow for medium, red for hard, grey for what has no level (the quiz), written as a symbol *and* in words so that the colour is never the only thing, in the language of the page.
2. **One order everywhere**: inside each module, from easy to hard and, within a level, from the shortest to the longest (then by id, so that ties are always the same). The catalog's *Suggested order* is the drop-down's order.
3. **A legend with the platform where the idea was seen**, after the name: `[🟢 Verde - Fácil] Nombre · 20 min - CodeSignal`. Exercises written for this app say *Original*; an exercise of the person's own says nothing unless they wrote a platform.
4. **Four new exercises**, with the same format as the others (statement in both languages, signature, constraints, examples, three graded hints, a reference solution and hidden tests by category): *Validate Arithmetic Results* (easy, 15 min), *Command History Expansion* (medium, 25 min), *Brightest Point on the Street* (medium, 30 min), *Diagonal Bounce Until Corner* (hard, 35 min), and a path that puts them in order.

## Non-goals
A filter by platform or by colour (the catalog's search already finds the platform's name, and *difficulty* is already a filter); coloured text inside the native drop-down (a browser does not allow it: the colour is a symbol); changing the difficulty of any existing exercise; the platform of the existing exercises (they say *Original*); showing the platform in the statement or the hints (it is a label of the list); reproducing the text of any assessment.

## Decisions
**The label is one line of plain text**, because a native `<option>` cannot be coloured: `[<symbol> <colour> - <level>] <title> · <minutes> min - <legend>`. The symbols are 🟢 🟡 🔴 ⚪; the words come in Spanish and English (*Verde - Fácil*, *Green - Easy*). The quiz has no time and the label says so, as before.

**The order lives in one function of the common script (`exOrder`)**, used by the drop-down and by the catalog's suggested order: difficulty, then `time_limit_min`, then id. No list is sorted on the server: the endpoint keeps the order of the files, and the pages order what they show. The drop-down is now drawn from a kept list, so a change of language draws it again (the words of the label change) and keeps the chosen exercise.

**The platform is metadata, `platform` in `meta.json`** (a short text, tidied and cut to 40 characters; anything that is not a text is no label). `GET /api/problems` carries it. The page writes the legend `platform`, else *Original* for what ships, else nothing for the person's own exercises. The validator, which warns when a statement names a platform, does not look at this field (it is a label, not content), and `lint_allow` may now say `phone` for an exercise whose large numbers are data (exercise 1 needs ten-digit values to show an overflow).

**The four exercises stand on their own wording.** They are the idea of each task written for this app, with a different setting and their own examples and tests; they do not reproduce an assessment's text. The platform's name appears only in the label. Two corrections to the brief, both written down: in exercise 1 the brief said that 1,000,000,000 + 1,000,000,000 overflows an `int`, but 2,000,000,000 fits (the limit is 2,147,483,647), so the range is now ±2,000,000,000 and the overflow test uses 2,000,000,000 + 2,000,000,000; and the reference of exercise 4 keeps its visited states in one flat array instead of a three-dimensional one.

**The four are on one path** (*Coding assessment warm-up*), easy to hard, because the validator requires every built-in exercise to be on a path and because practising them in that order is the point.

## Acceptance criteria
1. Every option of the drop-down reads `[<symbol> <colour> - <level>] <title> · <n> min - <legend>` in the language of the page; the quiz has no minutes; the traffic light is green, yellow, red or grey as the difficulty says; an unknown difficulty is grey.
2. Inside each group the options go from easy to hard, from the shortest to the longest within a level, and by id on a tie; the groups keep their order.
3. The four new exercises say *CodeSignal*, the others *Original*, an exercise of the person's own says nothing, or its platform when it has one; a value that is not a text is no platform.
4. A change of language draws the drop-down again in the new language and the chosen exercise stays chosen; choosing from it still loads the exercise.
5. The catalog's rows and the card of today's challenge say the same light and legend, its *Suggested order* is the drop-down's, and its search finds an exercise by the platform's name.
6. `GET /api/problems` has `platform` (a text) in every entry; the validator does not warn about the field and still warns when a statement names a platform.
7. The four exercises compile with their reference solutions and pass every hidden test (`tools/validate.py`), their *Run* works on their examples (typed inputs of `char[]`, `long[]`, `String[]`, `int[][]`), they have a statement in both languages and three hints, and they are on one path from easy to hard.
8. Exercise 1's tests include values that really overflow an `int`, and a solution that adds in `int` fails them.
9. Nothing breaks: every earlier test passes and every page keeps working under the strict Content-Security-Policy.

## Verification
- **Python:** the platform rule, the field in the list, the facts and files of the four exercises, the absence of platform names in their texts, the path.
- **Page source:** the words in both languages, the shape of the label, the comparator, the use in the three pages, no name clash with the other scripts.
- **In a real browser (Chromium, spec 0010):** the pure functions with data of their own, the whole drop-down against what the API says in both languages, the order property, the language switch, the catalog, and the reference solutions of the four exercises run through the real grader.
- **The bank:** `tools/validate.py` runs each reference solution against its hidden tests; the paths check says every exercise is on one.
- **Mutation check** of the rules.

## Security and content rules
The label is text from `meta.json` (the person's own files included) and is escaped where it is drawn; the statement texts are written for this app. The platform's name is a label of where an idea was met, not content from there; the content guidelines say so, and that questions from a proctored or confidential assessment are not published.

## Result (2026-12-10)
Built as written.
- **Lists:** the shared helpers in `web/common.js` (`exLight`, `exLegend`, `exOrder`, `exLabel`…), the practice page's drop-down drawn from a kept list (it is drawn again when the language changes), the catalog's suggested order, rows, search and the card of today's challenge.
- **Server:** `platform_label` in `domain/guide.py` and the `platform` field of `GET /api/problems`; the validator ignores the `platform` field and accepts `lint_allow: ["phone"]`.
- **Content:** four exercises under `problems/025` to `028` (statement in both languages, signature, constraints, examples, three hints, reference solution, hidden tests by category) and the path `coding-assessment-warmup`. `tools/validate.py` compiles each reference solution and runs it against its hidden tests: 60 exercises, 11 paths, no errors and no warnings. *Run* works on their examples in the real app.
- **Tests:** 27 more in the Python suite (647 in all; 13 skipped without a browser) and 9 more in the browser (99 in all). Two older tests had to change: the count of practice exercises, and the test of the shortage of senior problems for an assessment, which can no longer happen with the real catalog (six senior problems, at most six tasks), so it now limits the pool and checks the answer.
- **Mutation check:** 21 deliberate breakages (the rule of the label, the field, the validator, the comparator, the lights, the legend, the escaping, the redraw, the catalog), all detected. One looked alive because my script took a syntax error for a pass; it was replaced by a valid mutation, which is detected.
- **Corrections to the brief, written down:** exercise 1's overflow (2,000,000,000 fits in an `int`, so the range is ±2,000,000,000), and exercise 4's reference keeps its states in one flat array.
- **Published (2026-12-10):** the owner was told that the guidelines warn against naming platforms and against publishing proprietary tests, that the wording is original and that the name is only a label, and was offered three ways: everything as it is, only the lists (keeping the four exercises on his machine), or everything without the platform's name. He chose to publish all of it as it is (see *Open questions* 2 and ADR-0039).

## Open questions
Defaults of mine, easy to change:
1. **The legend of the exercises written for this app is *Original*** (not *Interview Lab*): it says what it is, not who made it.
2. **The new exercises name *CodeSignal*** as asked. The guidelines of this project say not to publish questions from a proprietary test and warn when a platform is named in an exercise; the wording here is original and the name is only a label, but whether to *publish* a label that says an idea came from a particular assessment is the owner's call, and it is one line in each `meta.json`. **Decided on 2026-12-10: published as it is.**
3. **The colour is also written as a word** (*Verde*, *Green*) next to the symbol, so that it can be read without seeing the colour.
4. **Ties are broken by id**, not by title: it is the same in both languages and it keeps the order in which the exercises were written.

## Resumen (ES)
Esta entrega mejora **los listados de ejercicios** y agrega **cuatro ejercicios nuevos**. En el selector de práctica y en el Catálogo cada ejercicio muestra un **semáforo** (🟢 fácil, 🟡 media, 🔴 difícil, ⚪ sin nivel) escrito también en palabras, el tiempo estimado y una **leyenda con la plataforma** donde se vio la idea (`[🟢 Verde - Fácil] Nombre · 20 min - CodeSignal`; los escritos para esta aplicación dicen «Original»). El orden es el mismo en todas partes: por módulo, y dentro de cada uno **de fácil a difícil y de menor a mayor tiempo**. Los cuatro ejercicios (validar resultados de operaciones, historial de comandos con `!n`, punto más iluminado de la calle y rebotes en diagonal hasta una esquina) tienen enunciado en español e inglés, firma, restricciones, ejemplos, tres pistas, solución de referencia y pruebas ocultas, y están en una ruta de fácil a difícil. Dos correcciones al encargo: en el ejercicio 1, 1 000 000 000 + 1 000 000 000 sí cabe en un `int`, así que el rango pasó a ±2 000 000 000 para que el desbordamiento sea real; y la solución del ejercicio 4 guarda los estados en un arreglo plano.
