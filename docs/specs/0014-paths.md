# Spec 0014: Preparation paths, the exercises of a topic in order, with their progress (phase 3, step 3)

- **Status:** Scope approved by the owner on 2026-12-04 (chat: "do 1 to 4"; item 4 is phase 3 of his prompt of 2026-12-02: "preparation paths by topic with their progress"). The written spec has not been reviewed by him; the defaults in *Open questions* are mine, and so are the ten paths that ship: they are data, and he can change them. Draft, building.
- **Date:** 2026-12-07
- **Owner:** Javier Morales Barrera

## Context
The catalog (spec 0013) answers *what is there and what have I done*. It does not answer *what should I do first*: a person preparing for an interview with SQL windows, or with microservices, has to read 56 titles to guess an order. A **path** is that answer written down by someone who knows the exercises: the ones about one topic, from easier to harder, with the progress of the person along it and a button to the next one.

## Goals
1. **Paths as content.** One JSON file per path, `bank/paths/<id>.json`, with a title and a summary in both languages and the ordered ids of its exercises. The person can add their own in `$ILAB_HOME/paths/`, like their own theory cards. **Ten paths ship**, and every built-in exercise is on at least one of them.
2. **`GET /api/paths`** serves them, cleaned: the exercises that do not exist are left out, a path with none is left out, one bad file does not break the others.
3. **A *Paths* view on the catalog page**, next to the list of exercises. Each path is a card with its title and summary, how many exercises and how long they take, a bar of what is solved, attempted and new, and **one button to the next exercise**: the first one in the path's order that is not solved (*Start* when nothing is done, *Continue* when something is, *Path completed* when all are solved). A card opens to show its exercises in order, each with its state and best score.
4. **The view lives in the address**, like the rest of the catalog: `?view=paths` and `?path=<id>` (the open path).
5. **The authors' rules are checked by machines**: every exercise of a path exists, none twice, the difficulty never goes down along a path, both languages exist, and no built-in exercise is left out of every path. They run in the unit tests and in `tools/validate.py`, which the CI runs.

## Non-goals
Locking exercises until the previous one is solved (a path is a suggestion, never a gate); the person's own paths from the page (a file in the home folder is enough for now); theory cards, quiz questions or simulations as steps of a path; a "next in this path" on the practice page; certificates, badges or streaks (step 4); ordering the paths by what the person needs; changing the exercises.

## Decisions
**Content as data, like the theory cards.** `bank/paths/<id>.json`, and `$ILAB_HOME/paths/<id>.json` for the person's own; a built-in path wins over one of the person's with the same id; a malformed file is skipped. The file:
```json
{"id": "sql-essentials", "order": 70,
 "title": {"es": "…", "en": "…"}, "summary": {"es": "…", "en": "…"},
 "exercises": ["sql-001-vip-customers", "sql-002-top-office-products", "…"]}
```
`order` (0 to 10000) sorts the paths; ties go by id. A path has 3 to 30 exercises. Ids are those of the exercises, built-in or the person's own.

**The server serves the content; the page joins it with the progress.** `GET /api/paths` → `{paths: [{id, order, title: {es, en}, summary: {es, en}, exercises: [ids]}]}`, both languages in the payload so that the page changes language without asking again. The state of each exercise still comes from `GET /api/progress` (spec 0012) and the facts of each exercise from `GET /api/problems`, joined in the browser as in ADR-0035. The server does not compute progress per path.

**A path is a ramp.** The validator requires that the difficulty (easy, medium, hard) of the exercises never goes down along a path; an exercise with no difficulty (the quiz) is not compared. It is what makes a path different from a tag: it says *in this order*.

**The next exercise** is the first one, in the path's order, whose state is not *solved*. An attempted exercise therefore comes before the later ones: the person finishes what was started. When all are solved there is no next one and the card says so.

**The ten paths** (each exercise of the 56 is on at least one):
| Path | Exercises |
|---|---|
| Maps, sets and counting | 002, 003, 021, 019, 011, 004, 006 |
| Arrays, sorting and searching | 001, 013, 008, 005 |
| Classic data structures and algorithms | 007, 014, 009, 012, 010 |
| Streams and lambdas | 015, 016, 013, 018, 019, 101 |
| Object-oriented design and patterns | 022, 017, 023, 006, 020 |
| Resilient services and microservices | ms-001, ms-003, 024, ms-002, 020 |
| SQL essentials: filter, sort and group | sql-001, 002, 011, 018, 003, 019, 012 |
| SQL: joins and aggregates | sql-004, 005, 014, 020, 021, 022, 006, 015, 009, 024 |
| Advanced SQL: windows, CTEs and subqueries | sql-013, 010, 007, 016, 017, 023, 008 |
| Docker and Kubernetes in production | ctr-001, 004, 003, 002 |

**The page.** The catalog page gets two buttons under its summary, *Exercises* and *Paths*, a pressed state like the state buttons; the view and the open path are in the address; the buttons do not exist when the server has no paths. The summary card of the page stays on both views. A card is a block with its facts, a bar and two controls: the *next* link, and a button that opens or closes the list (`aria-expanded`); one path is open at a time. The rows of the list are those of the catalog (state first, title as the link, facts and score) numbered by their position, without topic buttons. Texts in both languages; the titles and summaries come from content and are escaped.

**Delivery.** Two commits like the previous batches: this spec, then the content, the server, the page, the tests and the documents (ADR-0036).

## Acceptance criteria
1. *Given* the shipped content, *then* `GET /api/paths` returns ten paths, sorted by `order`, each with both languages and its exercises, and every exercise exists.
2. *Given* a path file that is not JSON, not an object, with no title or with no valid exercise, *then* it is left out and the others are served; *given* an exercise id that does not exist or a repeated one, *then* it is left out of the path.
3. *Given* a path of the person's own in the home folder, *then* it is served; *given* one with the id of a built-in path, *then* the built-in one wins.
4. *Given* the shipped paths, *then* the validator finds no error: ids exist, no repeats, the difficulty never goes down, both languages, 3 to 30 exercises, no unknown field, and every built-in exercise is on at least one path.
5. *Given* the *Paths* view, *then* each path shows its title, summary, number of exercises, minutes, a bar and numbers that agree with the states of its exercises.
6. *Given* a path with nothing done, *then* its button says *Start* and leads to its first exercise; *given* some done, *Continue* and the first one not solved (an attempted one before the later ones); *given* all solved, *Path completed* and no link.
7. *Given* I open a path, *then* its exercises are listed in order, numbered, each with its state and best score and a link to the exercise; opening another closes the first.
8. *Given* the address, *then* `view=paths` and `path=<id>` restore the view and the open path after a reload; an unknown path or view is ignored; a `path` alone opens the *Paths* view.
9. *Given* the server has no paths, *then* the page has no *Paths* button and shows the exercises.
10. *Given* Spanish or English, *then* every text exists in both, and a title with HTML in it is shown as text.
11. *Given* the owner's real data, *then* nothing is written: the page only reads, and the server adds one endpoint that reads a folder.

## Verification
Unit tests of the domain (cleaning, the strict check, the public shape), of the adapter over temporary folders (built-in over own, malformed, order, size limit), of the service (unknown and repeated ids, empty paths), of the endpoint, and of the shipped content against the real exercises (the rules of criterion 4, including that no exercise is orphaned). The validator in `tools/validate.py`. Source checks of the page (both languages, escaping, the address, only reading). Browser tests (spec 0010) with the real server: the ten paths and their numbers from a seeded history; *Start*, *Continue* and *Path completed*; the attempted exercise before the later ones; opening and closing; the address and its cleaning; no paths; a path with HTML in its title. Breaking the code on purpose, one piece at a time, to see that a test fails. A screenshot of the real app.

## Security and content rules
A fixed folder and a fixed name pattern (`<id>.json`); a file larger than 20 KB is skipped; ids are checked against the patterns of the exercises; texts are cut to their limits; nothing is executed. The page escapes everything that comes from content and encodes ids in links. The paths are original content under the same licence as the free exercises (CC BY 4.0), written for this project. Premium packs may add their own paths later; ids of exercises that are not installed are simply left out.

## Open questions
None that block. Defaults of mine: the ten paths and their order; three exercises at least; one path open at a time; the *Start* / *Continue* wording; no lock.

## Resumen (ES)
Tercer paso de la **Fase 3**: las **rutas de preparación por tema, con su progreso**. Una ruta es una lista de ejercicios de un tema, de lo fácil a lo difícil, que responde a «¿qué hago primero?». Cada ruta es un archivo JSON (`bank/paths/<id>.json`, y las tuyas en `workspace/paths/`) con su título y resumen en español e inglés. **Vienen diez rutas** (mapas y conteo; arreglos y búsqueda; estructuras clásicas; streams; diseño y patrones; servicios resilientes; SQL esencial; SQL con joins; SQL avanzado con ventanas; Docker y Kubernetes) y cada uno de los 56 ejercicios está en al menos una. En la página del **Catálogo** aparece la vista **Rutas**: cada ruta con su resumen, cuántos ejercicios y minutos, una barra de resueltos / intentados / nuevos y **un botón al siguiente ejercicio** (el primero que no has resuelto: «Empezar», «Seguir» o «Ruta completada»); al abrirla ves sus ejercicios en orden con tu estado y tu mejor puntaje. Nada se bloquea: es una sugerencia, no una puerta. La vista y la ruta abierta quedan en la dirección de la página. Las reglas de quien escribe rutas las revisa una máquina: los ejercicios existen, sin repetir, la dificultad nunca baja a lo largo de la ruta, los dos idiomas, y ningún ejercicio queda fuera de todas. Solo se lee: no se escribe nada de tus datos. Lo que no entra: rutas propias desde la página, teoría o simulacros como pasos, y «siguiente de la ruta» en la pantalla de práctica.
