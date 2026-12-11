# ADR-0039: The lists say the difficulty with a traffic light, in one order, and the platform of an idea is a label

- **Status:** Accepted
- **Date:** 2026-12-10
- **Deciders:** Javier Morales Barrera, Claude

## Context
Choosing what to practise meant opening exercises: the drop-down of the practice page listed the title and the minutes of 56 exercises in the order of the files, and the catalog's *Suggested order* was that same order. The owner asked for a traffic light of difficulty, an order by difficulty and estimated time, and a legend of the platform where each idea was found. Four new exercises came with the request, met in a real general coding assessment and reconstructed from memory.

Two constraints shaped the answer. A native `<option>` cannot be coloured, and the project's own content guidelines say that platform names in an exercise are flagged by the validator and that questions from a proprietary test or an interview under an NDA are not published.

## Decision
- **The label is one line of plain text**: `[🟢 Verde - Fácil] Name · 20 min - Platform`. The colour is a symbol *and* a word, so that nobody depends on seeing it, and the words follow the language of the page. An exercise with no level (the quiz) is grey and has no minutes, as before.
- **One comparator orders every list**: difficulty, then the estimated minutes, then the id. It lives in the common script (`exOrder`) and is used by the drop-down and by the catalog's suggested order, so the catalog's promise ("the order of the practice page's drop-down") stays true. The server does not sort: the endpoint keeps the order of the files and the pages order what they show; sorting there would have changed the tie-breaks that the daily challenge, the paths and the tests read from the list order.
- **The drop-down is drawn from a kept list**, not once at load, so a change of language writes the words of the label again and keeps the chosen exercise (it used to keep the old words of the group names too).
- **The platform is a label in `meta.json`**, `platform`, a short plain text that is tidied and cut (anything else is no label). It is shown after the name; what ships and has none says *Original*, the person's own exercises say nothing unless they name one. The validator does not read this field as a platform quoted in the content, and still warns when a statement, a hint or a test names one; `lint_allow` may also say `phone` for an exercise whose large numbers are data.
- **The four exercises are written for this app.** The idea of each task, with a setting, examples and tests of their own and none of an assessment's text; the platform's name is only in the label. Two corrections to the brief were made and recorded: the overflow of exercise 1 needed values up to ±2,000,000,000 (the sum 1,000,000,000 + 1,000,000,000 fits in an `int`), and exercise 4 keeps its states in one flat array. They are on a path of their own (*Coding assessment warm-up*), because every built-in exercise must be on a path and that order is the point.
- **Publishing the label was the owner's decision**, taken on 2026-12-10. The guidelines warn about naming platforms and about publishing proprietary tests; the wording here is original and the name is only a label, and he chose to publish it as it is. Dropping the name is a one-line change in each `meta.json`.

## Consequences
**Positive:** what to practise can be chosen from the list; one order everywhere; the colour is never the only signal; the platform is data, searchable in the catalog, with no change to any statement; the four exercises are practised with the same tools (Run, hints, hidden tests) as the rest.
**Negative / trade-offs:** the labels are longer (about 70 characters) and the closed drop-down shows them cut; emoji render differently on each system; the legend *Original* repeats on 56 lines; the suggested order of the catalog changed for everybody (it used to follow the files); the new field of `meta.json` is one more thing to keep honest.
**Security:** the label is text from files that the person may have written and is escaped where it is drawn; no new endpoint, no new input; the Content-Security-Policy is unchanged.

## Alternatives considered
- **Coloured text in a custom drop-down:** it could colour the words, but replaces a native control (keyboard, mobile, accessibility) for a cosmetic gain; a symbol and a word do the job.
- **Sort on the server:** one place, but it changes what other consumers read from the order, and the page would still need the comparator for the person's own exercises added later.
- **Writing the platform in each statement:** it is what the guidelines forbid, and it would put the name in the text people read.
- **Only the four new exercises with a legend:** the lists would be uneven; *Original* is a fact about the others, and it gives the legend a meaning.
- **Not naming the platform at all:** the safest, and the default if the owner prefers it; but he asked for it.

## Resumen (ES)
Los listados dicen la dificultad con un **semáforo** (🟢🟡🔴, y ⚪ para lo que no tiene nivel), siempre acompañado de la palabra (*Verde - Fácil*), porque una opción nativa de un selector no puede llevar color. Todos los listados usan **un solo orden** (dificultad, tiempo estimado, id), que vive en una función de `common.js`; el servidor no ordena, para no alterar lo que otras partes leen del orden de la lista. El selector se dibuja desde una lista guardada, así que al cambiar de idioma se reescribe sin perder el ejercicio elegido. La **plataforma es una etiqueta** (`platform` en `meta.json`), no contenido: lo que se entrega sin ella dice «Original». Los cuatro ejercicios nuevos están escritos con palabras propias (la idea, con entorno, ejemplos y pruebas propios) y van en una ruta de fácil a difícil. Se corrigieron dos cosas del encargo (el rango del desbordamiento y la solución del ejercicio 4). **Publicar la etiqueta con el nombre de la plataforma fue decisión del dueño** (2026-12-10): la guía de contenido advierte contra nombrar plataformas y contra publicar pruebas propietarias; la redacción es propia y el nombre es solo una etiqueta, y él eligió publicarla tal cual. Quitar el nombre es un cambio de una línea en cada `meta.json`.
