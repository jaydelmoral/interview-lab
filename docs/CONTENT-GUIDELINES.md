# Content guidelines / Guía de contenido

**EN** — Read this before adding or publishing exercises. **You are responsible for the rights to the content you add.**
This guide is practical advice, not legal advice; when in doubt, ask a lawyer.

**ES** — Léela antes de agregar o publicar ejercicios. **Eres responsable de los derechos del contenido que agregues.**
Esta guía es orientación práctica, no asesoría legal; ante la duda, consulta a un abogado.

## 1. Write your own wording / Escribe con tus palabras
| Allowed / Permitido | Not allowed / No permitido |
|---|---|
| The *idea* (e.g. “find two items that add up to a value”, binary search, LRU cache). | Copying a statement, its examples, its test names or its datasets from a platform, book or course, even translated. |
| Your own story, names, numbers, class and method names. | Reusing the exact title + examples of a famous problem. |
| Telling a friend’s interview question **in your own words, with a different setting**. | Publishing questions from an interview you took under an NDA, or a company’s proprietary test. |

Platform terms of service usually forbid copying their content. Names of platforms in your exercises are flagged by `tools/validate.py`.
ES: las condiciones de uso de las plataformas suelen prohibir copiar su contenido. El validador avisa si las nombras.

**Where an idea was seen is a label, not content.** `meta.json` may carry `"platform": "CodeSignal"` (a short plain text): the lists show it after the name, so you can tell where you met the idea. The validator does not flag that field, and still flags a platform named in a statement, a hint or a test. The label does not make anything publishable: the wording, the setting, the examples and the tests must be yours, and questions from a proctored or confidential assessment must not be published (see the table above). If you would rather not say, leave the field out and the list says *Original*.
ES: **Dónde viste la idea es una etiqueta, no contenido.** `meta.json` puede llevar `"platform": "CodeSignal"` (un texto corto): los listados la muestran después del nombre para que sepas dónde conociste la idea. El validador no marca ese campo y sigue avisando si una plataforma aparece en un enunciado, una pista o una prueba. La etiqueta no vuelve publicable nada: la redacción, el escenario, los ejemplos y las pruebas deben ser tuyos, y no se publican preguntas de una evaluación supervisada o confidencial (ver la tabla de arriba). Si prefieres no decirlo, omite el campo y el listado dirá *Original*.

## 2. Convert companies to a sector / Convierte las empresas en un giro
Keep the *kind of business* (it helps the learner understand the domain) but drop the name.
Conserva el *tipo de negocio* (ayuda a entender el dominio) pero quita el nombre.

| Instead of / En vez de | Write / Escribe |
|---|---|
| American Airlines, Aeroméxico | airline / aerolínea |
| Amazon, Mercado Libre | e-commerce / comercio electrónico |
| BBVA, Santander | bank / banco |
| Telcel, AT&T | telecom / telecomunicaciones |
| Walmart, Oxxo | retail / comercio minorista |
| FedEx, DHL | logistics / logística |
| Netflix, Spotify | streaming |

`tools/brands.json` holds the list used by the validator; extend it freely. If a name is legitimately technical (e.g. “Oracle” as a SQL dialect),
allow it in that problem’s `meta.json` with `"lint_allow": ["oracle"]`. The same list accepts `"phone"` for an exercise whose long numbers are data (for example the values that make an `int` overflow).

Also change anything that could identify a company indirectly: internal system names, ticket numbers, people’s names, real product codes, real prices or volumes.
Cambia también lo que identifique a una empresa de forma indirecta: nombres de sistemas internos, números de ticket, nombres de personas, códigos de producto, precios o volúmenes reales.

## 3. Never include / Nunca incluyas
- Personal data (names, emails, phones, IDs) of anyone. / Datos personales de nadie.
- Secrets: tokens, keys, internal URLs. / Secretos: tokens, llaves, URLs internas.
- Confidential information of a current or former employer or client. / Información confidencial de un empleador o cliente, actual o anterior.
- Your own attempts from real tests (they live in `workspace/runs/`, which git ignores). / Tus intentos de pruebas reales (están en `workspace/runs/`, que git ignora).

## 4. Licenses / Licencias
Built-in content is CC BY 4.0 (`LICENSE-CONTENT.md`). Content you keep in your `workspace/` is yours. If you contribute it to this project, you license it as CC BY 4.0 (see `CONTRIBUTING.md`).
Set `author` and `license` in each `meta.json`.

## 5. Checklist before publishing / Lista antes de publicar
- [ ] My statement, examples, names and data are mine. / Mi enunciado, ejemplos, nombres y datos son míos.
- [ ] No company, platform or person is named. / No nombro empresas, plataformas ni personas.
- [ ] No NDA-covered or confidential material. / Nada cubierto por NDA ni confidencial.
- [ ] `python3 tools/validate.py` shows no warnings. / El validador no muestra avisos.
- [ ] EN and ES statements and feedback exist. / Existen enunciados y retroalimentación en EN y ES.

## Multiple-choice questions: sources and review (mandatory) / Preguntas de opción múltiple: fuentes y revisión (obligatorio)
Every question in `bank/questions/*.json` (and in any content pack) must carry:
```json
"sources": [{"title": "PostgreSQL: Transaction isolation", "url": "https://www.postgresql.org/docs/current/transaction-iso.html"}],
"review":  {"status": "draft", "author": "who wrote it", "date": "2026-11-10"}
```
- Cite **official documentation** (or the standard/RFC) that supports the facts; never copy question wording from interview sites, books or courses.
- New questions start as `draft`. After a person checks the answer against the sources: `python3 tools/mark_reviewed.py --file bank/questions/sql.json --ids sql-001 --reviewer "Name"`.
- `python3 tools/validate_bank.py` fails on missing sources or review data; add `--online` to check that the links answer.
- **Wrong options must be plausible and as long as the right one.** If the right option stands out by its length, people score without knowing the subject. `tools/validate_bank.py` prints, per file, how often the right option is the longest (chance is 25 % with four options); `--strict-quality` fails above 35 % and `--quality-details` lists the questions. Write each wrong option from a real, common mistake. / **Las opciones incorrectas deben ser creíbles y tan largas como la correcta**; el validador lo mide por archivo.
- **Certification topics.** You may write original questions about the topics a certification program publishes, and name the program to say what a question practises. Never copy or recall real exam questions, dumps, books or courses, never use the program's logo, and never call the content "official". / Puedes escribir preguntas originales sobre los temas que publica un programa de certificación y nombrarlo; nunca copies ni recuerdes preguntas reales, ni uses su logotipo, ni lo llames "oficial".
- Levels: `jr`, `mid`, `sr`, `staff`, `principal`. Premium or large banks go in a **content pack** (`packs/`, see `packs/README.md`), never in `bank/`.

## Examples, hints, theory and solutions (learning aids) / Ejemplos, pistas, teoría y soluciones
Every aid is **your own writing**, in both languages, and starts as `review: draft` until a person reviews it. `python3 tools/validate.py` checks the structure and **runs** them.

| File | What it holds | Rules |
|---|---|---|
| `meta.json` → `io`, `examples`, `constraints` | The signature of the method the student writes (`io.method`, `io.params[{name, type}]`, `io.returns`), the statement's examples as **JSON literals** (`input`: one text per parameter, `output`, `explanation`) and the constraints in both languages | Only for a single method of one class (no state, no custom types). The validator runs every example on the reference solution and it must pass. `io.unordered: true` ignores the order of the result (groups, any valid pair). Constraints must be true of the hidden tests. |
| `meta.json` → `tests[].sample: true` | The test the Run button executes when there is no `io` | Pick the basic scenario that the statement shows; never a hidden edge case. **Every Java exercise needs `io` or at least one sample test, also an exercise of several files** (which cannot have `io`): without one it has no Run button, and the validator warns. |
| `meta.json` → `support`, `assist_common` | The classes the grader puts next to the student's code: `support` lists files of the exercise folder (default `["Harness.java"]`), `assist_common` names helpers of `grader/common/` (such as `Check.java`) | When the statement says a class is "already defined for you", list it here so the editor does not underline it as unknown and can suggest its members: the editor gets every one of these files except `Harness.java` as read-only context (`assist_files`). Plain file names only. A test checks that the reference solution of every exercise has no editor error. |
| `problems/<id>/guide.json` | `hints` (2 to 4 levels), `approach`, `complexity`, `concepts` (theory card ids), `review` | Level 1 is a nudge, level 2 the idea, the last one the key step **without the code**. Never paste the solution into a hint: it lives in `approach` and in `reference/`. Both languages, same meaning. |
| `bank/theory/<id>.json` | A concept card: `title`, `tldr`, `when`, `body` (a few short paragraphs), an `example` (a complete `class Demo` and the exact `output` it prints), `complexity`, `traps`, `sources` | Original wording; official sources (JDK documentation, the JLS) or a standard algorithms text. The example is compiled and run on the JDK. Cards of yours go in `workspace/theory/`. |
| `bank/paths/<id>.json` | A preparation path: `id` (the file name), `order`, `title` and `summary` in both languages, and `exercises`, 3 to 30 exercise ids in the order to practise them | Original wording. A path is a ramp: the difficulty never goes down along it. Every exercise exists and appears once, and every built-in exercise is on at least one path. `python3 tools/validate.py` checks it; yours go in `workspace/paths/` and are checked the same way. |

Do not copy a hint, an editorial or a theory text from a platform or a course. / No copies pistas, explicaciones ni teoría de una plataforma o curso.
