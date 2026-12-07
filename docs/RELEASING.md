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

## The screenshots of the README
`docs/img/editor-*.png` are generated from the real app, so they are never out of date: with the tools of the browser tests (see [INSTALL](INSTALL.md)) run `python3 -m tests.e2e.screenshots` and commit the result when the editor changes.
