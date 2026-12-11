# interview-lab-mcp

<!-- mcp-name: io.github.jaydelmoral/interview-lab -->

A **read-only** [MCP](https://modelcontextprotocol.io) server that plugs your own [Interview Lab](https://github.com/jaydelmoral/interview-lab) into the assistant you already use (Claude, Cursor, VS Code, any client of the protocol). You practise in Interview Lab; you ask the assistant for a hint, a review of what you submitted, an explanation of a concept or a plan for your week, and it can *see* the exercise and how you are doing.

It never gets the solutions. It cannot run code, change anything or reach any other computer.

## Quick start

Interview Lab has to be running on your computer ([install it](https://github.com/jaydelmoral/interview-lab/blob/main/docs/INSTALL.md): `python3 server.py`, or the container). This package needs Python 3.11 or later; [uv](https://docs.astral.sh/uv/) runs it without installing anything.

> **Not on PyPI yet.** Until the first release, the commands below do not find it there. Run it straight from the repository instead: `uvx --from "git+https://github.com/jaydelmoral/interview-lab#subdirectory=mcp-server" interview-lab-mcp --check`, and the same `--from "git+..."` before `interview-lab-mcp` in the client settings. (This note is removed by the release commit; a test keeps it in step with the changelog.)

```
uvx interview-lab-mcp --check
claude mcp add interview-lab -- uvx interview-lab-mcp
```

`--check` says whether your Interview Lab answers and what it found, then exits. The second line connects it to Claude Code. Any client that reads an `mcp.json` (Claude Desktop, Cursor, ...):

```json
{ "mcpServers": { "interview-lab": { "command": "uvx", "args": ["interview-lab-mcp"] } } }
```

`pipx run interview-lab-mcp` and `pip install interview-lab-mcp` work too.

## What leaves your computer

Whatever a tool returns becomes part of your conversation with the model provider you chose (Anthropic, OpenAI, a model on your own machine...). That includes **the code you submitted** and **your progress**. To keep your code out of it, start the server with `--no-code` (or set `ILAB_MCP_SHARE_CODE=0`): the assistant then sees results and scores, not code. Nothing is sent unless you connect an assistant; the package has **no telemetry** and sends nothing anywhere itself. It only talks to your Interview Lab, on this computer.

## Settings

Environment variables: `ILAB_URL` (default `http://127.0.0.1:8765`; only this computer is accepted, and the end of an SSH tunnel counts as this computer), `ILAB_MCP_TIMEOUT` (seconds to wait for the app, 10 by default) and `ILAB_MCP_SHARE_CODE` (`0` keeps the code of your submissions out).

## What the assistant can do

| Tool | What it gives |
|---|---|
| `list_exercises` | the bank, easiest first, with your state in each |
| `get_exercise` | a statement, signature, examples, starter code, the *names* of the graded tests |
| `get_hint` | one hint at a time |
| `get_theory` | the theory cards |
| `list_paths` | the preparation paths and the next exercise of each |
| `get_submission` | what you submitted and how it went |
| `my_progress` | solved, tried, new; your streak; today's challenge |

and four prompts: `practice_today`, `review_my_submission`, `explain_concept`, `plan_my_week`.

The solution of an exercise opens in the app after your first submission, and **the app enforces that for every client**: the server cannot fetch it, and the app would not give it.

## More

The full guide, the security model and troubleshooting are in [docs/MCP.md](https://github.com/jaydelmoral/interview-lab/blob/main/docs/MCP.md). What changed in each version: [CHANGELOG](https://github.com/jaydelmoral/interview-lab/blob/main/mcp-server/CHANGELOG.md). To report a security problem: [SECURITY.md](https://github.com/jaydelmoral/interview-lab/blob/main/SECURITY.md).

Licence: AGPL-3.0-only with the additional terms of the `NOTICE` file, or a [commercial licence](https://github.com/jaydelmoral/interview-lab/blob/main/LICENSE-COMMERCIAL.md); the same as Interview Lab.
