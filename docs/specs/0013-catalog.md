# Spec 0013: The catalog, every exercise with its state, search, filters and sort (phase 3, step 2)

- **Status:** Scope approved by the owner on 2026-12-04 (chat: "do 1 to 4"; item 4 is phase 3 of his prompt of 2026-12-02: "a list of problems with filters, search, sorting and status"). The written spec has not been reviewed by him; the defaults in *Open questions* are mine. Draft, building.
- **Date:** 2026-12-07
- **Owner:** Javier Morales Barrera

## Context
Today the only way to find an exercise is a drop-down with all of them (56 as of this spec: 24 coding, 24 SQL, 4 Docker and Kubernetes, 3 microservices, 1 quiz, plus whatever the person adds), grouped by module and in the order of the folders. It cannot be searched, it does not say which exercises the person has done, and it cannot answer the questions that decide what to practise next: *what have I not touched yet? what is easy and in SQL? where did I only get part of the points?* Spec 0012 added the other half, `GET /api/progress` (state, best score, number of submissions and last date per exercise). This step puts the two together on a page of their own, which the kits (step 3) and the daily challenge (step 4) will also live on.

## Goals
1. **A catalog page, `/catalog`**, with one row per exercise: title, module, difficulty, time limit, topics, and, from the person's own history, its **state** (*New*, *Attempted* or *Solved*), **best score**, number of submissions and date of the last one. The person's own problems appear too, marked as such.
2. **Search, filters and sort that combine**: a search box (title, topics, domain and module, ignoring case and accents), filters by module, difficulty, state and topic, and a sort (suggested order, title, difficulty, time, most recently practised, least recently practised).
3. **A progress summary** at the top: how many exercises are solved, attempted and new out of the total, and a **Continue** button to the exercise the practice page remembers.
4. **The view lives in the address**: the filters and the sort are in the URL, so a reload, the back button or a bookmark brings back the same list.
5. **Reaching it and coming back**: a *Catalog* link in the main navigation and a *← Catalog* link on the practice page; a row opens the exercise on the practice page. The practice page keeps its drop-down.

## Non-goals
The preparation kits and their progress (step 3); the daily challenge, the streak and the activity calendar (step 4); *review what I missed* (step 4); favourites, ratings, notes or tags edited by the person; a server-side search or pagination (a few hundred rows are filtered instantly in the page); changing how exercises are graded, stored or ordered; replacing the drop-down of the practice page.

## Decisions
**No new endpoint: the page joins the two reads it already has.** `GET /api/problems` (what exists) and `GET /api/progress` (what the person did) are both small and both already served; the page joins them by exercise id, and an exercise with no progress is *New*. A server-side catalog query would duplicate that join and make every keystroke a request.

**The state is the one of spec 0012**, not a new notion: *Solved* when some submission earned every point, *Attempted* when there are submissions and none did, *New* otherwise. The best score is shown as points over maximum (`300/300`). An exercise whose submissions have no matched result (old submissions that the history cannot match) is *Attempted* with no score.

**Filters are plain controls, and topics are chips.** Module, difficulty, state and sort are native selects and buttons, so the keyboard and screen readers work without extra code. The 121 distinct topics are too many for a list, so a topic is chosen by clicking it, either in a row or in a strip of the most frequent ones above the list; one topic filter at a time, shown as a removable chip, and the search box also matches topics.

**Order.** *Suggested* keeps the order of the practice page's drop-down (coding, SQL, microservices, Docker and Kubernetes, others, the person's own; inside each, the order of the folders). Every other sort is stable: ties keep the suggested order. *Most recently practised* puts exercises never submitted last; *least recently practised* puts them first, which is the list for *what have I not touched*.

**The address is the state.** `/catalog?q=hash&module=coding&difficulty=easy&state=new&topic=sorting&sort=recent`. Only known values are read from the address (a module that does not exist, a sort that is not in the list, are ignored), the search text is written back with the page's own text methods and never as HTML, and the last view is remembered in the browser for the next visit with no query (a convenience: the page works without it).

**The page.** A header like the other pages (eyebrow, title, one line), the summary card with a bar split in solved / attempted / new, the controls, the count (*Showing 18 of 56*), and the list. A row is a link; its tags are buttons that filter. No table markup that has to collapse: a row is a flexible block that wraps on a narrow screen, with the state first, because the state is what the person scans for. Empty list: a message and a *Clear filters* button. All texts in Spanish and English; the exercise's own title and topics come as stored and are escaped.

**Delivery.** Two commits like the previous batches: this spec, then the page with its tests, ADR-0035 and the documents.

## Acceptance criteria
1. *Given* the catalog opens, *then* every exercise of `/api/problems` is listed with its module, difficulty, time and topics, and the summary says how many are solved, attempted and new, and they add up to the total.
2. *Given* an exercise with submissions, *then* its row shows its state, its best score over the maximum, how many submissions and the date of the last one; *given* one without, *then* it is *New* and shows none of that.
3. *Given* I type in the search box, *then* only exercises whose title, topics, domain or module contain the text (ignoring case and accents) remain and the count says so.
4. *Given* I choose a module, a difficulty, a state or a topic, *then* only exercises that match all the choices remain.
5. *Given* each sort, *then* the list is ordered as the sort says and equal values keep the suggested order; *most recently practised* ends with the exercises never submitted and *least recently practised* starts with them.
6. *Given* any filter or sort, *then* the address carries it; reloading the page or opening that address shows the same list; a value in the address that the page does not know is ignored.
7. *Given* nothing matches, *then* the page says so and *Clear filters* brings the whole list back.
8. *Given* I click a row, *then* I land on the practice page with that exercise open, and the practice page has a link back to the catalog; *given* I click *Continue*, *then* the last exercise opens.
9. *Given* an exercise title or topic with HTML in it, *then* it is shown as text.
10. *Given* Spanish or English, *then* every text of the page exists in both.
11. *Given* the owner's real data, *then* nothing is written or changed: the page only reads.

## Verification
Source checks of the page (both languages have the same keys; the route and the script are served; the navigation and the practice page link to it) and of the server (the page is served with the same security headers as the others). Browser tests (spec 0010) against the real app: the list and the summary of a clean home; the search ignoring case and accents; each filter and their combination; each sort, including the exercises never submitted; the address after each change and its restoration after a reload; the empty state; a real submission to an exercise (the real grader and the real JVM) that turns its row to *Solved* with its score; a row opening the exercise; a title with HTML written as text. A screenshot of the real app, in the owner's language, for him to see.

## Security and content rules
Only reading. Values from the address are compared with fixed lists and used as text; exercise titles and topics are escaped when drawn; the links to exercises are built with the id encoded. No new storage, no new endpoint, no change to grading, to the hidden tests or to the history.

## Open questions
None that block. Defaults of mine: the page is called *Catalog* (*Catálogo*); one topic filter at a time; the six sorts; the strip of the ten most frequent topics; the state as the first thing in a row; the nav link next to *Free practice* instead of replacing it.

## Resumen (ES)
Segundo paso de la **Fase 3**. Hoy los ejercicios se eligen en una lista desplegable: no se puede buscar, no dice cuáles ya hiciste y no ayuda a decidir qué practicar. Este paso agrega la página **Catálogo** (`/catalog`): cada ejercicio con su módulo, dificultad, tiempo y temas, y con **tu estado** (nuevo, intentado o resuelto), tu mejor puntaje, cuántos envíos llevas y la fecha del último. Se puede **buscar** (sin importar mayúsculas ni acentos), **filtrar** por módulo, dificultad, estado y tema, y **ordenar** (sugerido, título, dificultad, tiempo, practicado más recientemente, practicado hace más tiempo; este último te muestra primero lo que nunca has tocado). Arriba ves cuántos llevas resueltos, intentados y nuevos, y un botón **Continuar** al último ejercicio. Los filtros quedan en la dirección de la página, así que al recargar o guardar el enlace vuelve la misma lista. Hay un enlace «Catálogo» en el menú y «← Catálogo» en la práctica. No se escribe nada de tus datos y no hay endpoints nuevos: la página junta lo que el servidor ya da. Lo que no entra: los kits de preparación (paso 3), el reto diario con racha y calendario y «repasar lo que fallé» (paso 4).
