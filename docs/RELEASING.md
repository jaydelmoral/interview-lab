# Releasing

A release is a **tag** `vX.Y.Z`. The tag makes GitHub Actions (`.github/workflows/release.yml`) publish the container image to GitHub Container Registry and create the GitHub Release with the notes of `CHANGELOG.md`. Nothing is published from a laptop. The reasons are in [ADR-0033](architecture/adr/0033-releases-are-tags-published-by-ci.md) and [spec 0011](specs/0011-release-1-1.md).

## Cutting a release
1. **`main` is ready:** everything merged and the CI of `main` green.
2. **`CHANGELOG.md`:** a section for the new version with its date, `## [1.2.0] - YYYY-MM-DD`, and the notes: what a person who uses the app would want to know, grouped as *Added*, *Changed*, *Fixed* or *Security*. While a version is in progress its date can be `unreleased`; a release needs a real one.
3. **`interview_lab/__init__.py`:** `__version__ = "1.2.0"`. The tests (`tests/test_release_notes.py`) fail when the version of the code has no notes, and the first job of the workflow refuses a tag that does not match the code or a section without a date, **before anything is published**.
4. **Commit and push** both changes, then tag that commit and push the tag:
   ```bash
   git tag -a v1.2.0 -m "Interview Lab 1.2.0"
   git push origin v1.2.0
   ```
5. **Watch the run** (Actions → *release*): `notes` → `image` (linux/amd64 and linux/arm64; the arm64 half is emulated and takes the longest) → `release`.
6. **Check the result:** the Release page has the notes, and `docker run ghcr.io/jaydelmoral/interview-lab:1.2.0` starts the app (see the quick start of the README).

## What a tag publishes
- **The image** `ghcr.io/jaydelmoral/interview-lab` with the tags `1.2.0`, `1.2` and `latest`, built for `linux/amd64` and `linux/arm64`, **with the editor** (`--build-arg INSTALL_EDITOR=1`: Monaco, pinned and hash-verified by `tools/fetch_monaco.py`, so that the suggestions, underlines and imports are there). A pre-release tag such as `v1.2.0-rc.1` gets only its own tag, never `latest`, and its Release is marked as a pre-release.
- **The GitHub Release** `Interview Lab 1.2.0`, with the notes of the changelog.

## One-time setup (the owner, in the GitHub web UI)
- **Make the package public.** The first push creates the package **private**. Open the repository → *Packages* → `interview-lab` → *Package settings* → *Change visibility* → *Public*. A public package cannot be made private again, so check the image first (`docker pull` it while it is still private, logged in to `ghcr.io`). The repository link is set by the image's `org.opencontainers.image.source` label.

## Testing the workflow without publishing
Without a tag the workflow **only builds** the image for both platforms: no push, no Release. Run it from Actions → *release* → *Run workflow*. That is how the workflow itself is tested. (To test a change to the workflow before it is merged, list your branch under `on.push.branches` for the time of the test, and remove it before the merge.)

## When something goes wrong
- **It failed in `notes`** (version mismatch, no notes, no date): nothing was published. Fix the commit, delete the tag (`git push origin :refs/tags/v1.2.0`, `git tag -d v1.2.0`) and tag again.
- **It failed in `image`:** nothing was pushed (the push is the last step of the build). Same as above.
- **It failed in `release`, after the image was pushed:** create the Release by hand from the tag with the notes of the changelog; do not move the tag.
- **A published version has a bug:** do not rewrite or delete it, publish `1.2.1` (and move `latest` by publishing it).

## The MCP package (`interview-lab-mcp`, tags `mcp-vX.Y.Z`)
The package has its own version, changelog and tags (spec 0019, ADR-0041). A tag `mcp-v0.1.0` runs `.github/workflows/release-mcp.yml`: `checks` → `publish-pypi` (waits for your approval) → `publish-registry`. The app's `v*` tags never run it and these never run the app's. Every release needs your word for the tag and your approval of the upload; the first one also needed the setup below, done once (`0.1.0` went out on 2026-12-14).

### One-time setup (the owner, on the web)
1. **PyPI and TestPyPI accounts**, each with two-factor authentication (they are two separate sites and accounts).
2. **A pending trusted publisher** on each (Account settings → Publishing → *Add a new pending publisher*): project `interview-lab-mcp`, owner `jaydelmoral`, repository `interview-lab`, workflow `release-mcp.yml`, environment `pypi` on PyPI and `testpypi` on TestPyPI. A pending publisher does **not reserve** the name: do the first upload soon after creating it.
3. **Two environments in the repository** (Settings → Environments): `pypi`, with **Required reviewers = you** and *Deployment branches and tags* limited to the tag pattern `mcp-v*` (so that no branch can ever upload to the real index); and `testpypi`, with no rule. The workflow can only *name* the environment: the rule that makes the upload wait for you is this setting, and nothing in the repository can check that it is on. If the job ever runs without waiting, this is what is missing.
4. **The licence of the package** confirmed before the first upload (it is `AGPL-3.0-only`, as the app, with the commercial licence; a file that PyPI shows forever).

### The rehearsal on TestPyPI (before the first release, and after any change to the workflow)
Actions → *release-mcp* → *Run workflow* → the branch you want, **target = testpypi**. It builds, checks and uploads to test.pypi.org. Then, in a clean virtual environment, download the wheel **alone** from TestPyPI and install it with its dependencies from the real index:
```bash
python3 -m venv /tmp/rehearsal
/tmp/rehearsal/bin/pip download --no-deps --only-binary=:all: --index-url https://test.pypi.org/simple/ --dest /tmp/rehearsal-wheel interview-lab-mcp==0.1.0
sha256sum /tmp/rehearsal-wheel/*.whl            # the same as on the file's page in TestPyPI
/tmp/rehearsal/bin/pip install --only-binary=:all: /tmp/rehearsal-wheel/interview_lab_mcp-0.1.0-py3-none-any.whl
/tmp/rehearsal/bin/interview-lab-mcp --version
/tmp/rehearsal/bin/interview-lab-mcp --check     # with the app running
```
Do not add `--extra-index-url https://pypi.org/simple/` to get the dependencies in the same command: anyone can upload any name to TestPyPI, and pip takes the highest version it finds in either index, so a package there with the name of a dependency could be installed instead of the real one.
TestPyPI never takes the same file twice, so the workflow skips what is there; to rehearse again with a change, raise the version.

### Cutting a release
1. **`main` is ready:** the CI of `main` and the *release-mcp* checks green, and the rehearsal done.
2. **The release commit**, in one commit, **on a branch from `main`** with its CI green and **not merged yet** (the documentation of `main` cannot say the package is on PyPI before it is, ADR-0041): the section of `mcp-server/CHANGELOG.md` gets its date (`## [0.1.0] - YYYY-MM-DD`, the day you tag: PyPI shows the upload in UTC, which can be the next day); `__version__` in `mcp-server/src/interview_lab_mcp/__init__.py`, the two versions in `mcp-server/server.json` (the entry and its package) and the version in the changelog agree; and, **for the first release only**, the notice *Not on PyPI yet* disappears from `mcp-server/README.md` and the sentence *not on PyPI yet* from `docs/MCP.md` (and the recipes there switch to the one-line forms). `tests/test_mcp_package_checks.py` fails when any of these disagree, or when the notice outlives the date, or the date comes without removing it.
3. **Tag that commit (the branch's, before any merge) and push the tag, once you have decided to publish:**
   ```bash
   git tag -a mcp-v0.1.0 -m "interview-lab-mcp 0.1.0"
   git push origin mcp-v0.1.0
   ```
4. **Watch the run** (Actions → *release-mcp*). `checks` first; then `publish-pypi` stops and asks you to **approve** it (the yellow *Review deployments* button); then `publish-registry`.
5. **Check the result:** `uvx interview-lab-mcp --version` on a machine that has never seen it; the project page on PyPI shows the README, the links and the licence; and the registry lists it: `curl "https://registry.modelcontextprotocol.io/v0.1/servers?search=io.github.jaydelmoral/interview-lab"`. Then run the recipes of `docs/MCP.md` again from the published package, in a clean user account, and write what happened in the *Result* of spec 0019.
6. **Merge the branch into `main`** (fast-forward) now that PyPI serves the version: the documentation of `main` then says what is true.

### The registry publisher
`publish-registry` downloads `mcp-publisher` at the exact version of `MCP_PUBLISHER_VERSION` in the workflow, verifies it with cosign against the identity of its own release workflow, and only then runs it (`validate`, `login github-oidc`, `publish`). **Never "the latest".** The registry is a preview, so this is the job most likely to need a change: when you try `mcp-publisher` by hand (for example `mcp-publisher validate` in `mcp-server/`), use the same version as the pin, and move the pin and your hand together. If the job fails after PyPI took the upload, run the same three commands by hand from `mcp-server/` (`mcp-publisher login github` opens a code you type in your browser): the package is already out, and re-running the failed job is also safe, because the registry takes a version only once.

### When something goes wrong
- **It failed in `checks`:** nothing was published. Fix the commit, delete the tag (`git push origin :refs/tags/mcp-v0.1.0`, `git tag -d mcp-v0.1.0`) and tag again.
- **It failed in `publish-pypi`:** if PyPI says the file exists, **it was published**: never try to replace it, publish `0.1.1`. If it failed before the upload (the trusted publisher is not set up, the environment name differs), fix the setting and re-run the failed job.
- **A published version is broken:** *yank* it on PyPI (it stays installable for whoever pinned it, and stops being chosen) and publish the next version. Do not delete files.
- **The weekly run is red:** a dependency has a known advisory, or a new release of a dependency broke the tests. Read the log, update the lock (`cd mcp-server && uv pip compile requirements-ci.in --generate-hashes --python-version 3.12 --python-platform linux -o requirements-ci.txt`, then read the diff) or the range in `pyproject.toml`, and release a patch if users are affected.

## The screenshots of the README
`docs/img/editor-*.png` are generated from the real app, so they are never out of date: with the tools of the browser tests (see [INSTALL](INSTALL.md)) run `python3 -m tests.e2e.screenshots` and commit the result when the editor changes.
