# ADR-0033: Releases are tags, published by CI: the image on GitHub Container Registry, the notes from the changelog

- **Status:** Accepted
- **Date:** 2026-12-04
- **Deciders:** Javier Morales Barrera, Claude

## Context
The project had a version (`1.0.0` in `interview_lab/__init__.py`) and no releases: no tags, no changelog, no way to run it without cloning the repository and building the image. Between 1.0 and today it gained the practice workspace, the assessment, free section order, SQL, microservices, the code assist with its live errors and imports, and browser tests. A person who finds the repository should be able to see what a version contains and run it with one command, on a Linux box or on an Apple-silicon Mac.

## Decision
- **A release is a tag `vX.Y.Z`** (Semantic Versioning: new features raise the minor number, fixes the patch). The tag is the only thing a person does by hand; **GitHub Actions publishes everything**, from a clean checkout, with the repository's own token. Nothing is built or pushed from a laptop, so a release is reproducible and nobody's credentials are involved.
- **The notes are `CHANGELOG.md`** (Keep a Changelog), written for the person who uses the app. `tools/release_notes.py` reads the section of the version and **refuses** when the tag does not match `interview_lab.__version__`, when the section is missing or empty, or when its date is not a real one (`unreleased` is for work in progress). That check is the first job of the workflow, so a bad tag fails **before** anything is published, and a unit test (and the CI of every push) fails as soon as the version of the code is raised without notes.
- **The image goes to GitHub Container Registry** (`ghcr.io/jaydelmoral/interview-lab`), with the tags `1.2.0`, `1.2` and `latest` (a pre-release such as `1.2.0-rc.1` gets only its own tag). GHCR needs no extra account, is free for a public repository, authenticates with the workflow's token and is linked to the repository by the image's `org.opencontainers.image.source` label.
- **For `linux/amd64` and `linux/arm64`.** The person on a recent Mac would otherwise run an amd64 image under emulation, which is slow and sometimes breaks. QEMU builds the arm64 half in CI; it is the slowest part of the workflow and worth it.
- **The published image includes the editor.** The app keeps its plain text box without Monaco, but the editor with its code assist is the best part of the practice screen, and "setup-time install, never from the web" (ADR-0019, ADR-0020) is exactly what `docker build` is. The Dockerfile has `ARG INSTALL_EDITOR=0` (a local build needs no extra network) and the release workflow passes `1`; the download is pinned and hash-verified by `tools/fetch_monaco.py`, as everywhere else.
- **Least privilege, per job:** `notes` can read the repository, `image` can read it and write packages, and only `release` can write contents (the Release). The workflow starts with no permissions at all.
- **The workflow is tested without publishing.** Without a tag it only builds both platforms (no login, no push, no Release); a manual run does that (and so does a push to a branch that the workflow lists temporarily while the workflow itself is being changed, which is how it was first tested).
- **Making the package public is a human step, once.** GHCR creates a package private and the change to public cannot be undone; it is documented in `docs/RELEASING.md` and left to the owner.

## Consequences
**Positive:** anyone can run a version with one `docker run`; the page of a release says what changed, in words written for users; a release cannot go out without notes or with the wrong version; nothing depends on a laptop; the process is documented, small and the same every time.
**Negative / trade-offs:** the changelog has to be written (the tests remind the author, nothing writes it); the arm64 build under QEMU takes minutes; a published image tag is never moved (a bug is fixed with the next patch version); the third-party actions are pinned by major version, not by commit (a supply-chain trade-off that can be tightened later); the image carries the editor (about 18 MB more), and a person who wants it without can build with `INSTALL_EDITOR=0`.
**Security:** the workflow gets no secret other than the automatic token, each job only the permissions it needs, and the image runs exactly as the compose file and the CI smoke test do (non-root user, read-only filesystem, no capabilities); the only new download at build time is Monaco, pinned and hash-verified.

## Alternatives considered
- **Docker Hub:** the best-known registry, but it needs an account and stored credentials as repository secrets, and has pull limits.
- **Releasing by hand from a laptop:** quick once, impossible to reproduce, and it puts a registry credential on a personal machine.
- **Automatic versioning from commit messages** (release-please, semantic-release): good for a team with a convention; here it would add a convention and a bot for a project with one owner.
- **An amd64-only image:** simpler and faster to build, but wrong for the Macs the owner and many users have.
- **No editor in the image:** the smallest image, but it would hide the feature a person is most likely to come for.

## Resumen (ES)
Una versión es una **etiqueta** `vX.Y.Z` y **la publica el CI**: construye la imagen de Docker para Intel/AMD y para Mac con chip Apple, la sube a GitHub Container Registry (`ghcr.io/jaydelmoral/interview-lab`, con las etiquetas `1.2.0`, `1.2` y `latest`) y crea el Release de GitHub con las notas de `CHANGELOG.md`. Una herramienta revisa antes de publicar nada que la etiqueta coincida con la versión del código y que haya notas con fecha, y una prueba avisa en cuanto alguien sube la versión sin escribirlas. La imagen incluye el editor Monaco (se baja al construir, fijado y con hash). Cada trabajo del flujo tiene solo los permisos que necesita y el flujo se prueba construyendo sin publicar. Volver pública la imagen la primera vez es un paso manual tuyo, porque no se puede deshacer.
