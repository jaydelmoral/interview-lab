# Spec 0019: Publish the MCP server: PyPI and the official MCP Registry

- **Status:** **Built on 2026-12-11** (the workflow, the checks, the metadata, the lock and the documentation; see *Result*). **Nothing has been published:** what leaves the repository still needs his own action or his word, as below, and criteria 1 to 4 and 7 are open until then. Approved by the owner on 2026-12-11. Written on 2026-12-11 at the owner's request ("write the specs for the MCP"). Every step that leaves this repository (an account, an upload, a registry entry, a tag) needs his own action or his word first: see *What this needs from the owner*. The facts about PyPI and the registry were read on 2026-12-10/11 and must be read again before building.
- **Date:** 2026-12-11
- **Owner:** Javier Morales Barrera

## Context
After spec 0018 the MCP server works from a checkout: `pip install ./mcp-server`. To reach other people it has to be installable in one line, and findable by the people and the tools that look for MCP servers. Two places matter today: **PyPI** (where `uvx` and `pip` install from) and the **official MCP Registry** (a catalogue of metadata that clients and directories read; it does not host code).

On 2026-12-11 the names `interview-lab-mcp`, `interview-lab`, `interview-lab-mcp-server` and `ilab-mcp` were all free on PyPI (a plain lookup of each answered 404).

## Goals
1. `interview-lab-mcp` on **PyPI**, built and uploaded by CI from a tag, with **trusted publishing** (the workflow proves who it is to PyPI; no token is stored anywhere).
2. An entry in the **official MCP Registry**, `io.github.jaydelmoral/interview-lab`, created by the same release and checked for agreeing with the package.
3. **One-line installs, tried on a clean machine** from the published package: `uvx interview-lab-mcp`, `pipx run interview-lab-mcp` and `pip install interview-lab-mcp`, for Claude Code and Claude Desktop (and the JSON that Cursor and VS Code read).
4. **A release process for the package**, written down and tested like the app's (`docs/RELEASING.md`): version, notes, tag, checks, what to do when one fails.
5. The **container image of the app** (GHCR) public and linked from the guide, because the server needs the app running.

## Non-goals
Packaging the app itself for PyPI; an npm, NuGet or MCPB package (Anthropic's documentation says the directory no longer takes `.mcpb` files: the server goes inside a plugin, spec 0020); a container image of the MCP server; telemetry; automatic updates; a hosted server.

## Decisions
**D1. Names.** PyPI: `interview-lab-mcp`. Command: `interview-lab-mcp`. Registry: `io.github.jaydelmoral/interview-lab` (the registry's rule for names that come from GitHub: `io.github.<user>/<server>`, proven by logging in as that user). If a name is taken by the time we publish, the fallback is `interview-lab-mcp-server`.

**D2. Versions and tags of its own.** The package starts at `0.1.0` and is versioned apart from the app (`v1.1.0` is still waiting for the owner's word). Its tags are `mcp-v0.1.0`, so that the app's release workflow, which reacts to `v*`, does not fire. `mcp-server/CHANGELOG.md` has the notes, and a test (the same idea as `tests/test_release_notes.py`) fails when the version in `pyproject.toml`, in `server.json` and in the changelog do not agree, or when the version has no notes.

**D3. A release workflow of its own (`release-mcp.yml`)**, triggered by `mcp-v*`:
- `checks`: the `tests/mcp` suite, the build (sdist and wheel), `twine check`, `pip-audit` on the dependencies, and the agreement of the three versions.
- `publish-pypi`: needs `checks`; runs in a GitHub *environment* named `pypi` that **requires the owner's approval**; uploads with trusted publishing (`id-token: write`, the PyPA action).
- `publish-registry`: needs `publish-pypi`; logs in to the registry from the workflow (the registry documents GitHub OIDC for this; to be checked) and runs `mcp-publisher publish`.
- The first release is **rehearsed on TestPyPI** (same workflow, different target) and the registry step is done by hand once, to see the real answers before automating them.

**D4. `server.json` lives in `mcp-server/`** (name, description, version, a `pypi` package with `stdio` transport, and the environment variables `ILAB_URL` and `ILAB_MCP_SHARE_CODE` described), and the README of the package carries the line `mcp-name: io.github.jaydelmoral/interview-lab`, which is how the registry verifies that the PyPI package is ours. A test keeps the name and the version in `server.json`, `pyproject.toml` and the README in agreement.

**D5. The package's face on PyPI:** a README for a stranger (what it is, a three-line quick start, a link to the guide and to the app's install page), classifiers (Python 3.11 and later, *Development Status :: 4 - Beta*, the licence), project URLs (repository, issues, changelog, security policy), `requires-python >= 3.11`, and the dependency `mcp>=2,<3`.

**D6. Supply chain.** A lock file for CI with hashes, `pip-audit` in the checks and on a schedule, Dependabot for `mcp-server/`. The workflow stores no secret. The `pypi` environment's approval and 2FA on the owner's accounts are the controls that matter.

**D7. The app has to be running, so the guide says how:** the Docker one-liner of the app (its image on GHCR made public: the step the owner has pending on the web) and `python3 server.py`; and what to expect when the app is not there (`--check`, the error that says how to start it).

**D8. Security policy.** `SECURITY.md` says how to report a problem in the package, and which versions are supported (the latest `0.x`).

## Acceptance criteria
1. **Rehearsal on TestPyPI:** the workflow built from a test tag uploads; a clean virtual environment installs the package from it; `interview-lab-mcp --version` and `--check` (against a running app) work.
2. **PyPI:** the real release exists; on a clean machine `uvx interview-lab-mcp --version` works; the project page shows the README, the links and the licence; no token exists in the repository's secrets.
3. **Registry:** the entry validates, is found by name through the registry's own search, and its package and version are the ones on PyPI; the `mcp-name` line is in the published README.
4. **Recipes:** each recipe in `docs/MCP.md` is run again from the *published* package on a clean machine (a new container or user account) for Claude Code and Claude Desktop, with the result written in *Result*.
5. **Release process:** `docs/RELEASING.md` has the package's section; the agreement test and the checks pass; a failed check publishes nothing.
6. **Supply chain:** the lock, `pip-audit` and Dependabot are in place and green.
7. The container image of the app is public and the guide's `docker run` line works for someone who has never logged in to GitHub.

## Verification
- **Tests:** the agreement of versions and names; the package's metadata (name, classifiers, `requires-python`, the entry point, the README line); `server.json` against the registry's schema (the schema is downloaded in CI, not copied).
- **CI:** the workflow's `checks` run on every pull request that touches `mcp-server/` (without the publish jobs).
- **By hand:** the rehearsal, the real release and the clean-machine recipes, each with its transcript.
- **Mutation check:** a version changed in one place only; the `mcp-name` line removed; a dependency with a known advisory added (the audit must fail); the `pypi` environment's approval removed from the workflow (a test reads the workflow).

## What this needs from the owner
These are his, and nothing here can be done for him:
1. A **PyPI account** (and one on TestPyPI), with two-factor authentication, and a *pending publisher* for `interview-lab-mcp` pointing at this repository and workflow. Creating accounts and setting passwords and codes is his; the workflow does the rest.
2. To **log in to the registry himself** with his GitHub account (a code he types in his own browser) the first time.
3. To decide the **licence of the package** (default: as the app, AGPL-3.0 with the commercial licence).
4. To make the **GHCR package public** (a button on GitHub's web).
5. His **word for each tag** (`mcp-v0.1.0` and every later one), as for `v1.1.0`.

## Security and content rules
No secret is stored: not a PyPI token, not a registry token. The workflow can only publish the package of this repository, under an environment that asks for the owner's approval. The README and metadata that PyPI shows say plainly what the package reads and where it goes (D6 of spec 0018), and that it never sends anything except to the app's loopback URL.

## Result (2026-12-11)
Built as written, except what only the owner can do. **Nothing has been uploaded, tagged or registered**, and criteria 1 to 4 and 7 stay open until he does his part (*What this needs from the owner*).
- **Built:** `.github/workflows/release-mcp.yml` (`checks` on every push, pull request that touches the package and every Monday; `publish-testpypi` from a manual run; `publish-pypi` for a pushed `mcp-v*` tag, in the environment `pypi`; `publish-registry` after it), `mcp-server/CHANGELOG.md` and `tools/release_notes.py --package mcp-server` (own version, own notes, own error message), the package's metadata (classifiers, URLs, licence files, what the sdist holds), a README for strangers with the `mcp-name:` line, `mcp-server/server.json`, a toolchain locked with hashes (`requirements-ci.in` and `.txt`), `.github/dependabot.yml`, `tools/mcp_package_checks.py` (what the wheel and the sdist hold; `server.json` against the registry's schema), the `tests/mcp` suite able to run against an installed package (`ILAB_MCP_INSTALLED=1`), a package section in `docs/RELEASING.md`, the paragraph in `SECURITY.md`, ADR-0041 and the changelog.
- **Tests (new):** 31 in `tests/test_mcp_package_checks.py` (each check accepts a good archive and refuses each kind of bad one, built by the test on purpose; the agreement of versions, names, variables, Pythons, licence copies and the *not on PyPI yet* notice), 24 in `tests/test_release_mcp_workflow.py` (the workflow, Dependabot and the lock read as text, and as YAML when PyYAML is there), 4 in `tests/test_release_notes.py` (the package's notes), 1 in `tests/mcp/test_main.py` (which copy of the package is under test). The full suite passes; its counts are those of the CI.
- **Tried for real here:** the sdist and the wheel were built with the locked toolchain and checked by `tools/mcp_package_checks.py`; `twine check --strict` passes; `server.json` is valid against the registry's own schema, downloaded; the 114 tests of `tests/mcp` pass both from the source tree and against the wheel installed in a clean environment; `pip install --require-hashes -r requirements-ci.txt` installs the whole lock and `pip-audit` finds nothing in it (and fails on a known-vulnerable pin, tried once by hand); the identity that the workflow asks cosign to check was read from the real certificate of the publisher's release (`.../registry/.github/workflows/release.yml@refs/tags/v1.8.26`) instead of being copied from the documentation; the commit behind each pinned action was resolved with a script against the GitHub API.
- **Mutation check:** 47 deliberate breakages, each with green baselines (the versions changed in one place only; the `mcp-name` line, the notice and the date out of step; the CI matrix; the `pypi` environment's approval removed; an identity given to the checks; an action pinned to a moving tag, the registry publisher to `latest`, its signature not verified; the toolchain installed without hashes; a step added to the upload job; skipping existing files on the real index; publishing for every push or without waiting for the checks; `pull_request_target`; write access by default; the tag pattern widened; a secret; an expression pasted into a shell line; Dependabot not watching the package; a package without hashes; the lock source without `mcp`; fifteen mutations of the checks themselves and of `release_notes.py`; and five of the real build): all detected, none alive, the files restored byte for byte. One mutation, as first written (removing `license-files`), was an *equivalent* mutant, since hatchling packages `LICENSE*` and `NOTICE*` by default; it now points `license-files` at nothing, which changes the wheel, and is detected.
- **What the tests found (and are fixed):** the package claimed Python 3.14 in its classifiers while CI ran 3.11 to 3.13 (3.14 joined the matrix, and a test keeps them equal); hatchling puts the ignore file in the sdist (the checker allows it as optional, not as required); the first version of the `latest` check also matched `ubuntu-latest`.
- **Not tried, and why:** the workflow has not run its publishing jobs (they need a tag or a manual run and the owner's accounts); `mcp-publisher`'s commands (`validate`, `login github-oidc`, `publish`) were written from the documentation and have not been run (the program was not downloaded here); that the `pypi` environment waits for the owner is a setting of the repository that no file can show (the test only reads that the job names the environment); the filter pattern of the tags is GitHub's glob, read by a test and proven by the first rehearsal.
- **Differences from the plan:** `checks` also run on every push and every Monday, not only on pull requests (a branch is pushed here, not opened as a pull request, and the weekly run is how a new release of the SDK that breaks the package is noticed); the registry step is in CI from the first release, and by hand it is the fallback, because the registry reads the README that PyPI serves, so it cannot be rehearsed by hand before PyPI has the package (`mcp-publisher validate` can); no GitHub Release is created for `mcp-v*` tags; the Python versions of the package and of the CI matrix agree (3.11 to 3.14).
- **Open for the owner:** PyPI and TestPyPI accounts with two-factor authentication and a pending publisher each; the two environments in the repository (`pypi` with him as required reviewer and only the tags `mcp-v*`); the licence decision before the first upload; the GHCR package made public; the rehearsal on TestPyPI; his word for `mcp-v0.1.0`; and, after the release, the recipes of `docs/MCP.md` run again from the published package.

## Open questions
Defaults of mine:
1. **Package licence:** the app's (AGPL-3.0 plus the commercial licence). A thin client run locally by the person who runs the app puts no network-use duty on anyone, and consistency avoids two regimes; some companies ban AGPL on principle, and the commercial licence is their way in. A permissive licence (MIT or Apache-2.0) would ease adoption at the cost of two regimes in one repository. His call, before anything is uploaded.
2. **Tags `mcp-v*`** rather than a separate repository for the package.
3. **Registry step in CI** from the first release, once it has been done by hand once.
4. **`0.x` for a while**: the protocol and the SDK are young, and a `1.0` should wait until a second revision of the protocol has been followed without breaking.

## Risks
- **The ecosystem moves.** The protocol's stable revision is from July 2026 and the SDK's second major version is recent; the registry is a preview. Mitigation: pinned ranges, contract tests with the SDK's own client, the *read again before building* step, a small adapter.
- **The name is taken** between now and the upload. Mitigation: D1's fallback, and uploading the first version soon after approval.
- **An account is compromised.** Mitigation: two-factor authentication, trusted publishing (no token to steal), an approval gate on the environment.

## Resumen (ES)
Propuesta (**sin aprobar; depende de la 0018**): publicar `interview-lab-mcp` en **PyPI** y en el **registro oficial de MCP** para que cualquiera lo instale con una línea (`uvx interview-lab-mcp`). La publicación la hace un flujo de CI con **publicación de confianza** (sin guardar ningún token) y con una aprobación tuya en un entorno de GitHub; primero se ensaya en TestPyPI. Lleva su propio número de versión (`0.1.0`) y sus propias etiquetas (`mcp-v0.1.0`, para no confundirlas con `v1.1.0`, que sigue esperando tu palabra), un `server.json` y la línea `mcp-name:` en el README, y pruebas que vigilan que versiones y nombres coincidan. Cada receta de la guía se repite desde el paquete publicado en una máquina limpia. **Lo que solo tú puedes hacer:** crear tu cuenta de PyPI (y TestPyPI) con verificación en dos pasos y declarar el publicador, iniciar sesión tú mismo en el registro con GitHub, decidir la licencia del paquete (por omisión, la de la app), volver público el paquete de GHCR y dar tu palabra para cada etiqueta. Hoy los nombres `interview-lab-mcp` e `interview-lab` están libres en PyPI.
