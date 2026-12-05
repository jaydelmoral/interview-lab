# Spec 0010: The editor's behaviour checked by a machine, in a real browser, in CI

- **Status:** Scope approved by the owner on 2026-12-04 (chat: "do 1 to 4", on the list of ideas that followed the publication of spec 0008; his "yes to everything" on 2026-12-04 also authorised installing Playwright and Chromium for it). The written spec was not reviewed by him before building. Built, and checked locally and in CI (the `e2e` job passed on its first run: https://github.com/jaydelmoral/interview-lab/actions/runs/47482797958); merged to `main` on 2026-12-04 at the owner's request.
- **Date:** 2026-12-04
- **Owner:** Javier Morales Barrera

## Context
The Python side of the project is covered by hundreds of tests, but the page (`web/*.js`, about 3,000 lines) has no JavaScript engine in the suite: the tests can only read its source. Everything that matters in the editor (suggestions, underlines, the quick fix, the imports, the checkbox) was verified by hand in the owner's Chrome, one screenshot at a time. That found real bugs that no source test could see (Monaco's `CompletionItemKind.Method` is `0`, so every method was shown as plain text; a file that was only loaded was treated as typing) and it will not scale: the next change to the editor can only be checked the same way, and the owner's Chrome is reachable only through one tunnel port.

## Goals
1. A **real browser** runs the real app (the real server, the real code assist helper, the real grader, a temporary data folder) and checks the behaviour that specs 0008 and 0009 promise.
2. It runs **in CI**, on every push, in its own job, and **it cannot pass by running nothing**.
3. It runs **on a developer's machine** with three commands, and is skipped (not failed) when a piece is missing.
4. A failing test says why: a page exception, a Content-Security-Policy violation, the markers on screen, and a screenshot.

## Non-goals
Replacing the manual check in the owner's Chrome for visual quality (spacing, colours, light and dark themes); testing every page (the first batch is the editor of the practice page: the simulations, the assessment and the history stay as they are and can follow); a second browser (Firefox, WebKit); screenshot comparison; making Playwright a dependency of the product (it is a test-time dependency only).

## Decisions
**Playwright for Python, driving Chromium.** It is the standard tool, it waits for the page by itself, it types with real key events (Monaco's suggestions react to them) and it installs its own browser, so nothing depends on what the machine has. Rejected: a small Chrome DevTools Protocol client written with the standard library (it would fit the "no dependencies" character, but it is a second thing to maintain and to debug, for a job a library does well) and Selenium (older, heavier, needs a separate driver).

**The product keeps no dependency.** Playwright lives in `tests/e2e/requirements.txt`; the application, the Docker image and the normal CI job do not install it.

**The app's own Content-Security-Policy stays on** (`script-src 'self'`). Playwright's `wait_for_function` evaluates a string in the page, which the policy forbids, so the harness polls `page.evaluate`, which is not subject to it. A CSP violation reported by the page fails the test: an inline script or an `eval` added to the app by mistake is caught here.

**One server and one Chromium per class, a new browser context per test** (so empty storage, no state shared). The server is the real one in a thread, on a free port, with a temporary home and the real grader; the helper JVM of the code assist is started before the page asks (the first dot of a freshly started helper is skipped by design, see spec 0008).

**Optional locally, required in CI.** Without Playwright, Chromium, the editor or a JDK the tests are skipped with the command that fixes it. With `ILAB_E2E_REQUIRED=1`, which the CI job sets, the same missing piece is an error.

**A separate CI job** (`e2e`): checkout, Java 21, Python 3.12, the pinned Monaco (`tools/fetch_monaco.py`, hash verified), Playwright and its Chromium (`playwright install --with-deps`), then the tests. The screenshots of the tests that failed are uploaded as an artifact.

**The first batch** is the checks that were done by hand: the twelve listed below.

## Acceptance criteria
1. *Given* an exercise just opened, *then* the checkbox is on, nothing is stored and nothing is underlined.
2. *Given* a file that is loaded (`setValue`), *then* nothing is underlined after the pause; *given* an edit, *then* the error is underlined.
3. *Given* an unknown variable, *then* the underline sits on it, with the compiler's message, and goes when it is fixed.
4. *Given* a dot typed with the keyboard on a `List<String>`, *then* the list shows `add (String)` first, and the rows have the **method** icon (the regression of `Method` being `0`).
5. *Given* `new ArrayL` typed, *then* `ArrayList` is offered with `java.util`, and **Enter** adds the import in alphabetical place.
6. *Given* an unknown `List`, *then* the quick fix offers *Import java.util.List*, applying it adds the line and the underline goes; *given* `Date`, *then* both packages are offered, `java.util` first.
7. *Given* the checkbox, *then* turning it off removes the underlines at once and typing shows none, and turning it on brings them back.
8. *Given* the choice stored as off and a reload, *then* the box is unchecked and neither underlines nor a suggestion list appear.
9. *Given* a Run with a compile error, *then* the grader's own marker replaces the live one, and typing brings the live one back and removes the grader's.
10. *Given* the exercise that uses `TreeNode`, *then* a correct solution is not underlined and `root.` suggests `left`, `right` and `val`; *given* the "write the tests" exercise, *then* `Check` is not underlined.
11. *Given* any test, *then* a page exception or a Content-Security-Policy violation fails it.
12. *Given* no Playwright, no Chromium, no Monaco or no JDK, *then* the tests are skipped; *given* `ILAB_E2E_REQUIRED=1`, *then* the same situation is an error.

## Verification
The tests themselves, run here against the real app and in the CI job. To know that they detect what they claim to, two past bugs were put back on purpose (the `|| K.Text` that made every method a plain word, and the check that treated a loaded file as typing), and the matching tests failed; a deliberate failure was used to check the screenshot. The normal suite, run without Playwright, shows them skipped, and with `ILAB_E2E_REQUIRED=1` it fails.

## Security and content rules
Nothing in the product changes. The tests start a server on `127.0.0.1` with a random port and a temporary folder that is removed afterwards, and a browser they own; they touch nothing of the user's data. Playwright and Chromium are downloaded by the person who runs the tests (or by the CI runner), into their own folders, never into the repository; `e2e-failures/` is git-ignored.

## Open questions
None that block. Choices of mine to review: Playwright pinned at 1.65.3; Chromium only; the twelve tests listed above as the first batch.

## Resumen (ES)
Hasta ahora el comportamiento del editor solo se comprobaba **a mano**, en tu Chrome, captura a captura; así aparecieron fallos reales (el icono de «método» perdido, una plantilla recién abierta en rojo). Este lote agrega **pruebas de navegador automáticas**: Chromium sin interfaz, dirigido por Playwright, abre la app real (servidor, ayudante del compilador y calificador de verdad) y comprueba doce comportamientos del editor. Corren en el CI, en un trabajo aparte que **no puede pasar sin ejecutar nada**, y en tu máquina con tres comandos; si falta una pieza se omiten. Playwright es solo para las pruebas: el producto no depende de él. La política de seguridad de la app queda activa durante las pruebas, así que un script en línea o un `eval` colado también las rompe. Lo que no entra: reemplazar tu revisión visual, otras páginas (simulacros, evaluación, historial) y otros navegadores.
