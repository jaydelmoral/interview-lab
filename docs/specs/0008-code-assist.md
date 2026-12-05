# Spec 0008: Code assist in the editor: suggestions, parameter hints and hover for Java, on by default

- **Status:** Approved by the owner on 2026-12-04 ("go ahead", after reading it). Two decisions were his, answered in chat the same day: the engine (the JDK's own compiler, as recommended) and the default (**always on, with a checkbox to turn it off**). Being built.
- **Date:** 2026-12-04
- **Owner:** Javier Morales Barrera

## Context
Every code editor of the app (practice, simulations, the general coding assessment) is Monaco when it is installed (an optional step, `tools/fetch_monaco.py`) and a plain text box otherwise. Its ⚙ panel has an *Autocomplete* switch that is **off by default** ("interview mode"), and even when it is on, Java only gets the words already typed in the file: Monaco knows nothing about the JDK (JavaScript has its own vendored service). The owner wants the editor of the assessment platforms: after a dot, the methods of the real type; hints for the arguments; the type under the cursor.

A spike on 2026-12-04 (scratch code, not in the repo) tried the JDK's own compiler API, which the grader already requires. On half-written code it resolved the type of a `List<String>` parameter, of a `var` taken from a `stream()` chain, of a lambda parameter, of a class name (its static members), of a field of the person's own class and of an array, and it listed the variables in scope. Each request took 10 to 20 ms once the process was warm (about 1 s to start; about 400 MB peak, untuned). It did not yet list the fields and methods of the current class among the identifiers: the same API gives them with one more call, to be proved while building.

## Goals
1. Suggestions are **on by default** in every code editor (practice, simulations, assessment), with a **checkbox in ⚙** to turn them off; the choice is remembered.
2. **After a dot (Java):** the methods and fields of the real type of what is before the dot, with its generics filled in (`get(int) : String` on a `List<String>`), also through `var`, call chains, lambda parameters, a class name (its static members), arrays and the classes of the exercise's own files.
3. **While typing a name:** the variables and parameters in scope, the fields and methods of the current class and the types that are visible (`java.lang`, the imports, the exercise's classes).
4. **Parameter hints** when `(` or `,` is typed: the overloads, with the current argument marked.
5. **Hover:** the type of a variable, the signature of a method.
6. **Templates** (`sout`, `fori`, `foreach`, `main`, ...): instant, no server involved.
7. **Never in the way:** if the service is off, slow or broken, the editor behaves as it does today, silently; with the checkbox off there is no popup of any kind.

## Non-goals
Adding the `import` of a class that is not imported yet; Javadoc and the *names* of the parameters of JDK methods (the hints show types); notes about complexity; error underlines while typing (Run and Submit keep reporting compiler errors); suggestions for Python, SQL, YAML and Dockerfile beyond what Monaco does alone (words of the file; JavaScript keeps its own service); Vim or Emacs keys; going to a definition; making Monaco mandatory (without it the plain text box is unchanged).

## Decisions
**Engine: the JDK's compiler, in a helper process that stays alive.** It is already required by the grader, it resolves generics, `var`, chains and lambdas with the real rules instead of a copy of them, and it adds no dependency and no build step. Rejected: a hand-made dictionary of JDK classes with our own type inference (light, but wrong whenever generics or lambdas get involved) and a full language server such as Eclipse JDT LS (hundreds of MB, a WebSocket, a bundled front end: it breaks the "standard library, no build" character of the project). The helper reads the code as typed, half-written, and **only analyses it: it never compiles to disk, loads or runs the person's code.**

**The helper.** One Java file (`grader/assist/Assist.java`) started with `java` in source-file mode (no build step), one JSON line in and one out. It starts at the first request, serves one request at a time, restarts after a crash or a timeout (after three failures within a minute it rests for a minute) and ends after five idle minutes. It is started like the grader's JVM: clean environment, a temporary working directory, its own process group, a heap cap (192 MB) and a limit of 2 s per request. `ILAB_ASSIST=0` turns the service off (for shared installations); with no JDK it is off.

**Layers.** A port `CodeAssist`, an adapter `JavacAssist` (the process), a small `AssistService` that validates and limits; the handler stays thin. Nothing else changes.

**API.** `POST /api/assist {op, language, files: [{name, text}], file, offset}` with `op` = `complete`, `signature` or `hover`; the answer is `{available, ...}`, and `available: false` means the service is off (the page stops asking until it is reloaded). Only `java` is served. Limits: at most 8 files (the exercises have up to 5), each at most 50 KB (the existing code limit), names like `Name.java`, an `offset` inside the text, and the API's usual 100 KB body. The server keeps and logs nothing of what it receives.

**The page.** A new `web/assist.js` registers the Monaco providers once and answers only for the editor of the app. Requests go out after a short pause, are cancelled when they become stale and are ignored after 1.5 s; the other Java files of the exercise (also the read-only ones) travel with the open one. When a Java editor opens with suggestions on, one request wakes the helper so the first dot is already fast; until it is ready the editor behaves as today. Rules: the triggers are `.`, typing a name, `(` and `,`; nothing is offered inside comments or strings; members of the type itself come before inherited ones and `Object`'s; accepting a method inserts `name()` with the cursor between the parentheses when it takes arguments; **Tab** always accepts and **Enter** accepts only when it would change what was typed.

**The preference.** The checkbox keeps its place in ⚙. The old preference, `auto`, was off by default and the settings code saves the whole object whenever any setting changes, so saved copies say `auto: false` without anyone having chosen it. The new preference is called `assist`, **defaults to on**, and the old one is ignored. One place reads and writes the editor preferences (today `editor.js` and `workspace.js` each read them and carry their own copy of the defaults). Without Monaco the checkbox is disabled with a note. *Off* means the interview whiteboard of today: no popups, hints, hover or templates, not even the words of the file.

**Integrity.** Accepting a suggestion is not a paste: the assessment's counters do not change.

**Delivery.** Two commits, like spec 0006: the server side (helper, port, adapter, endpoint, tests), then the page (providers, preference, texts, docs). ADR-0030 records the engine; the "interview mode" line of ADR-0020 is marked as superseded.

## Acceptance criteria
1. *Given* a browser with no saved preferences, *when* I open a Java exercise, *then* ⚙ shows *Autocomplete* checked and the suggestions work. *Given* a saved `editorPrefs` with `auto: false` from an older version, *then* they are on as well.
2. *Given* the checkbox is unchecked, *when* I type a dot, a name or `(`, or hover a name, *then* nothing pops up; it stays off after a reload and in other exercises; checking it again turns it on at once.
3. *Given* `List<String> names`, *when* I type `names.`, *then* the list shows `add`, `get`, `size`, `stream`, ... with their signatures (`get(int) : String`), and typing `ge` narrows it.
4. *Given* a `var` taken from `counts.entrySet().stream()...collect(Collectors.toList())`, *then* its name and a dot show the `List` members with `String` filled in; *given* `names.forEach(n -> n.`, *then* the members of `String`.
5. *Given* `Collections.`, *then* its static members; *given* an `int[]`, *then* `length`; *given* `head.next.` on a class of the exercise, *then* its fields and methods, also the package-private ones.
6. *Given* an exercise with several Java files, *when* I type a dot on an object of a class defined in another file (also a read-only one), *then* its members are listed.
7. *Given* I type a name inside a method, *then* the variables and parameters in scope, the fields and methods of the class and the visible types are offered; inside a comment or a string, nothing.
8. *Given* I accept a method that takes arguments, *then* the cursor stays between the parentheses and the parameter hints open; one without arguments gives `name()` with the cursor after it. *Given* `Math.max(`, *then* the overloads appear and typing `,` moves the marked argument.
9. *Given* the cursor on a variable or on a method call, *when* I hover, *then* its type or its signature is shown.
10. *Given* `sout`, `fori`, `foreach` or `main` followed by **Tab**, *then* the template is expanded with the cursor where I type next.
11. *Given* the helper cannot start (no JDK, `ILAB_ASSIST=0`), is killed or is too slow, *then* I see no error, the editor behaves as today, and the next request tries again after a short pause (never, when the service is off).
12. *Given* five minutes without requests, *then* the helper ends, and the next suggestion starts it again.
13. *Given* code with a static initializer that writes a file or exits the program, *then* no operation ever runs it.
14. *Given* a request out of limits (another language, a file over 50 KB, more than 8 files, a bad file name, an offset outside the text), *then* the server answers with an error (400; 413 for an oversized body) and nothing reaches the helper.
15. *Given* the general coding assessment, *then* suggestions work there and accepting one changes no integrity counter.
16. *Given* no Monaco, *then* the plain box is unchanged, the checkbox is disabled with a note and no request is made; *given* a SQL, YAML or Dockerfile editor, *then* nothing is sent to the server.

## Verification
Server tests with the real helper whenever a JDK is present (a table of "code with the cursor marked, labels that must appear", plus the static-initializer and the limits cases) and with a fake helper for the process rules (start on demand, one at a time, timeout, restart and rest, idle end, `ILAB_ASSIST=0`). Page checks: the new texts in both languages, the default and the legacy `auto: false`, the providers registered once, the script served with the others. A check in the owner's Chrome against a copy of the server with an empty data folder: typing real code, looking at the popups and the hints, killing the helper while typing, measuring the round trip through the tunnel; screenshots. The existing tests stay untouched.

## Security and content rules
The only new input is the code and the file names the page already holds, validated as above. The helper analyses and never executes: the person's code is not compiled to disk, not loaded and not run, so nothing here adds a way to run code (the grader stays the only one). The helper gets the grader's clean environment (no tokens), a temporary directory and its own process group; a pathological input costs at most the time limit and a restart. Nothing leaves the machine and nothing the request carries is logged. Names and types are shown by Monaco as plain text. `docs/SECURITY-MODEL.md` gets the entry and `ILAB_ASSIST=0` is documented for shared installations. Documentation to update: both READMEs, `docs/INSTALL.md`, `docs/ROADMAP.md`, `docs/USER-GUIDE.md`, `docs/API.md`.

## Open questions
None that block. Defaults I chose, which you may change when you review: five idle minutes before the helper ends, a 192 MB heap cap and 2 s per request; **Enter** accepting only when it changes what was typed; the names of the templates; and the note under the checkbox: *"On by default: method suggestions, parameter hints and types on hover. Turn it off to practise on a plain whiteboard."*

## Resumen (ES)
El editor de código pasa a **sugerir como un IDE**: después de un punto, los métodos del tipo real (con genéricos, `var`, lambdas, clases estáticas y tus propias clases), variables y tipos al escribir un nombre, ayuda de parámetros al abrir `(`, el tipo al pasar el cursor y plantillas como `sout` o `fori`. Viene **encendido siempre por defecto, con una casilla en ⚙ para apagarlo** (apagado = la pizarra limpia de hoy). El motor es el propio compilador del JDK (el mismo que ya exige el calificador), en un proceso auxiliar que arranca al primer uso, se apaga solo tras cinco minutos sin uso y **nunca ejecuta tu código**, solo lo analiza; si falla, el editor queda como hoy y no avisa. La preferencia se guarda con un nombre nuevo (`assist`) para que nadie se quede con el «apagado» viejo que no eligió. Lo que no entra: auto-import, nombres de parámetros y Javadoc del JDK, notas de complejidad, errores subrayados al escribir y sugerencias para Python, SQL, YAML y Dockerfile más allá de las de Monaco.
