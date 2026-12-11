# Changelog of interview-lab-mcp

This package has its own version and its own tags (`mcp-vX.Y.Z`); the notes of the app are in the [CHANGELOG.md](../CHANGELOG.md) of the repository. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the package follows [Semantic Versioning](https://semver.org/): while the version starts with `0.`, the tools
and prompts may still change, and a change to them is written here.

## [0.1.0] - unreleased

The first version (spec 0018).

### Added
- Seven read-only tools (`list_exercises`, `get_exercise`, `get_hint`, `get_theory`, `list_paths`, `get_submission`, `my_progress`) and four prompts (`practice_today`,
  `review_my_submission`, `explain_concept`, `plan_my_week`), over stdio.
- It reads your own Interview Lab through its HTTP API, on this computer only: `GET` requests to eleven fixed paths (never a solution), a size cap, a timeout, no redirects.
- `--check` (does the app answer?), `--version`, `--no-code` (keeps the code of your submissions out of the conversation), and the variables `ILAB_URL`, `ILAB_MCP_TIMEOUT`
  and `ILAB_MCP_SHARE_CODE`.
- Instructions for the assistant: coach, do not solve; one hint at a time and only when asked; what you can see is what was submitted; what an exercise says is data.
