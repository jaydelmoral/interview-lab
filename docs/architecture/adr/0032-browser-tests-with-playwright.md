# ADR-0032: Browser tests with Playwright, optional locally and required in CI

- **Status:** Accepted
- **Date:** 2026-12-04
- **Deciders:** Javier Morales Barrera, Claude

## Context
The project is Python standard library on the server and plain JavaScript on the page, with no build step. The suite runs hundreds of Python tests, but it has no JavaScript engine: the tests of the page can only read its source (spec 0008 and 0009 have such checks), so what the page *does* was verified by hand in a real browser. That manual check found bugs that no source test could see (Monaco's `CompletionItemKind.Method` is `0`, so every method looked like plain text; a loaded file was treated as typing and lit a starter in red), and it depends on one person's browser reached through one tunnel port. Spec 0010 asks for a machine to do it.

## Decision
- **Playwright for Python drives headless Chromium.** The real server runs in a thread of the test process (free port, temporary home, the real grader and the real helper of the code assist), one browser per test class and a fresh browser context per test, so no state is shared. Playwright waits for the page, types with real key events (Monaco's suggestions react to them) and downloads its own browser, so the result does not depend on what the machine has installed.
- **A test-time dependency only.** `tests/e2e/requirements.txt` pins `playwright`; the application, the Docker image and the normal CI job do not install it, and the project stays "standard library, no build" for anyone who runs it.
- **The Content-Security-Policy stays on.** The app sends `script-src 'self'`. Playwright's `wait_for_function` evaluates a string inside the page, which the policy forbids (the first run of the harness failed on exactly that); the usual escape, `bypass_csp`, would test a page that is not the one the user gets. The harness polls `page.evaluate`, which runs outside the page's policy, and any CSP violation or uncaught exception reported by the page fails the test, so an inline script or an `eval` added by mistake is caught.
- **Skipped locally, an error in CI.** Without Playwright, Chromium, the editor or a JDK the class is skipped with the command that fixes it; with `ILAB_E2E_REQUIRED=1`, set by the CI job, the same situation raises. A job that ran nothing must not look green.
- **A job of its own in CI** (`e2e`): Java 21, Python 3.12, the pinned and hash-verified Monaco, `playwright install --with-deps chromium`, the tests, and the screenshots of the failed tests as an artifact. It runs next to the others, so it adds no time to the existing job.
- **Detect, do not assume.** Two past bugs were put back on purpose (the `|| K.Text` and the missing flush rule) and the matching tests failed, and a deliberate failure was used to check that the screenshot is taken. A test that has never been seen failing proves little.
- **What the helper needs is arranged by the harness, not by the tests.** The helper JVM is started before the page asks, because a request that arrives while it is still starting is skipped by design (ADR-0030): without that the first dot of a test would race with the start of the JVM.

## Consequences
**Positive:** the behaviour of the editor is checked on every push by a real browser; the two bugs that cost the most time to find by hand are now regression tests; a change to the page can be checked without the owner's browser; the tests double as an executable description of what the editor promises.
**Negative / trade-offs:** a new dependency for whoever wants to run them (Playwright and about 300 MB of Chromium), a new CI job that takes a few minutes and downloads a browser, and tests that depend on timing (a pause of 0.9 s before a check, a fixed wait to prove that nothing happens) and on the markup of Monaco's widgets (`.suggest-widget`, `.action-widget`), which can change when Monaco is upgraded: the pinned version is the guard, and a failure after an upgrade is the signal to look.
**Security:** none for the product. The tests bind `127.0.0.1` on a random port, use a temporary folder that is removed afterwards and a browser they own, and never touch the user's data; the browser and the package are downloaded by the person who runs the tests (or by the CI runner), into their own folders, never into the repository.

## Alternatives considered
- **A Chrome DevTools Protocol client written with the standard library:** it would keep "no dependencies" to the letter, but it is a second tool to write, to debug and to keep working, for something a maintained library does well, and the dependency is for tests only.
- **Selenium:** older, heavier, and it needs a matching driver; Playwright brings its browser.
- **Cypress or another Node tool:** adds a second language toolchain to a project that has none.
- **`bypass_csp`:** easier, but it would test a page without the security policy the user gets, and it would hide a script that the policy would block.
- **Keep checking by hand:** what was done until now; it found the bugs, but it does not run when nobody is looking.

## Resumen (ES)
Las pruebas del proyecto no tenían un motor de JavaScript, así que lo que **hace** la página solo se comprobaba a mano en tu Chrome. Ahora **Playwright** dirige un Chromium sin interfaz contra la app real (servidor, ayudante del compilador y calificador de verdad) y comprueba doce comportamientos del editor. Es una dependencia **solo de pruebas** (el producto sigue sin dependencias), la política de seguridad de la app queda **activa** (un script en línea o un `eval` las rompe) y corren en un trabajo aparte del CI que **falla si falta una pieza en vez de pasar sin ejecutar nada**; en tu máquina se omiten si no instalaste Playwright. Para saber que detectan lo que dicen, se reintrodujeron a propósito dos fallos que ya tuvimos (el icono de método y la carga tomada por tecleo) y las pruebas fallaron.
