# Spec 0011: Release 1.1: a changelog, a published container image and the screenshots of the editor

- **Status:** Scope approved by the owner on 2026-12-04 (chat: "do 1 to 4", on the list of ideas that followed the publication of spec 0008: "a release v1.1 with notes, a published Docker image and a GIF in the README"). The written spec was not reviewed by him before building. Built, and the workflow checked by a build-only run in CI (both platforms, with the editor, nothing published); merged to `main` on 2026-12-07 with his OK ("yes to both"). **Creating the tag, and with it the public image and the Release, waits for his word.**
- **Date:** 2026-12-04
- **Owner:** Javier Morales Barrera

## Context
The project has a version number and nothing else of a release: no tags, no changelog, no way to run it without cloning the repository and building the image yourself, and a README whose pictures show the landing page and the report but not the editor, which is what most changed. Since 1.0 the app gained the practice workspace, the assessment, free section order, SQL and microservices practice, the code assist with live errors and imports, and browser tests.

## Goals
1. **A changelog** written for the people who use the app, and the **GitHub Release** of a version carries its notes.
2. **A published container image** for `linux/amd64` and `linux/arm64`, with the editor included, that runs with one `docker run`.
3. **A release process that cannot go wrong quietly:** a tag that does not match the code, or a version without notes, is refused before anything is published.
4. **Pictures of the editor in the README**, generated from the real app so that they never go out of date.

## Non-goals
Publishing anything in this batch: the tag (and so the image and the Release) is created only when the owner says so; a GIF (the screenshots are generated and reproducible, a GIF would need a tool that the project does not have, and can be added later); automatic versioning from commit messages; publishing to another registry; signing the image; a site or a landing page for the project.

## Decisions
They are the ones of [ADR-0033](../architecture/adr/0033-releases-are-tags-published-by-ci.md): a release is a tag and CI publishes; the notes are `CHANGELOG.md`, guarded by `tools/release_notes.py`; GitHub Container Registry, two platforms, the editor included (`ARG INSTALL_EDITOR`); least privilege per job; the workflow is tested by a build without publishing; making the package public is the owner's one-time step. Version **1.1.0** (new features since 1.0, nothing that breaks). The screenshots are made by `python3 -m tests.e2e.screenshots`, the tool of the browser tests, in the dark theme, without the toolbar of the page.

## Acceptance criteria
1. *Given* `CHANGELOG.md`, *then* it has a section for the version of the code (`1.1.0`), and a test fails when the version is raised without one.
2. *Given* a tag that does not match `interview_lab.__version__`, a section that is missing or empty, or a date that is not a real one, *then* `tools/release_notes.py` exits with an error and prints nothing, and the workflow stops in its first job.
3. *Given* a run without a tag (a manual run, or, while the workflow is being tested, a push of a branch it lists temporarily), *then* the workflow builds the image for both platforms with the editor and publishes nothing and creates no Release.
4. *Given* a tag `vX.Y.Z` that matches, *then* the image is pushed with the tags `X.Y.Z`, `X.Y` and `latest` (a pre-release tag gets only its own) and the Release is created with the notes, in that order.
5. *Given* the Dockerfile, *then* a normal build (`docker build .`, the compose file, the CI smoke test) is unchanged, and `--build-arg INSTALL_EDITOR=1` adds Monaco.
6. *Given* the README, *then* both languages show the editor's three pictures and the one-line `docker run` of the published image, with the same security flags as the compose file.
7. *Given* a change to the editor, *then* the pictures are regenerated with one command.
8. *Given* `docs/RELEASING.md`, *then* a person who has never done it can cut a release, test the workflow and recover from a failed one.

## Verification
`tests/test_release_notes.py` (the parsing, every refusal, the real changelog against the real version, the command line). The workflow: a push of the batch's branch, listed in the workflow only while it was tested and removed before the merge, ran it without a tag, so both platforms were built, with the editor, in CI; the first real tag is the final test of the publishing half, which is why it waits for the owner. The pictures are looked at in the generated files. The normal CI (`test`, `docker`, `mariadb`, `e2e`) must stay green.

## Security and content rules
No secret is added: the workflow uses the automatic token, and each job gets only the permissions it needs (the workflow starts with none). The image runs exactly as before (non-root, read-only filesystem, no capabilities); the only new download at build time is Monaco, pinned and hash-verified. The pictures show only the exercise text of the app. The package visibility is changed by the owner by hand, because it cannot be undone.

## Open questions
Two things for the owner, neither of which blocks building: the date of the release (the changelog says 2026-12-05, to be set to the day the tag is created), and the moment to make the package public (after checking the image).

## Resumen (ES)
Este lote prepara la **versión 1.1.0** sin publicar nada todavía: un `CHANGELOG.md` escrito para quien usa la app, un flujo de GitHub Actions que con una etiqueta `vX.Y.Z` sube la **imagen de Docker** (Intel/AMD y Mac con chip Apple, con el editor incluido) a `ghcr.io/jaydelmoral/interview-lab` y crea el **Release** con esas notas, y una herramienta que se niega a publicar si la etiqueta no coincide con la versión del código o si faltan notas con fecha. Sin etiqueta, el flujo solo construye la imagen para probarse. El README muestra ahora tres imágenes del editor (generadas con el app real, en tema oscuro) y el `docker run` de una línea. **Crear la etiqueta, y con ella publicar la imagen y el Release, espera tu palabra**; después, hacer pública la imagen es un paso tuyo en la web de GitHub, porque no se puede deshacer.
