# interview-lab-mcp

A **read-only** [MCP](https://modelcontextprotocol.io) server that plugs your own [Interview Lab](https://github.com/jaydelmoral/interview-lab) into the assistant you already use (Claude, Cursor, VS Code, ...). Practise in Interview Lab; ask your assistant for a hint, a review of what you submitted, an explanation of a concept or a plan for your week, and it can *see* the exercise and how you are doing.

It never gets the solutions. It cannot run code, change anything or reach any other computer.

## What leaves your computer

Whatever a tool returns becomes part of your conversation with the model provider you chose (Anthropic, OpenAI, a model on your own machine...). That includes **the code you submitted** and **your progress**. To keep your code out, start the server with `--no-code` (or `ILAB_MCP_SHARE_CODE=0`): the assistant then sees results and scores, not code. This package has no telemetry and talks only to your Interview Lab.

## Install and connect

You need Interview Lab running on your computer (`python3 server.py`, or the container) and Python 3.11 or later for this package. [uv](https://docs.astral.sh/uv/) runs it without installing anything.

It is not on PyPI yet. Until it is, run it straight from the repository:

```
uvx --from "git+https://github.com/jaydelmoral/interview-lab#subdirectory=mcp-server" interview-lab-mcp --check
```

`--check` says whether your Interview Lab answers, then exits. Claude Code:

```
claude mcp add interview-lab -- uvx --from "git+https://github.com/jaydelmoral/interview-lab#subdirectory=mcp-server" interview-lab-mcp
```

Any client that reads an `mcp.json`:

```json
{ "mcpServers": { "interview-lab": { "command": "uvx",
  "args": ["--from", "git+https://github.com/jaydelmoral/interview-lab#subdirectory=mcp-server", "interview-lab-mcp"] } } }
```

Configuration (environment variables): `ILAB_URL` (default `http://127.0.0.1:8765`; only this computer is accepted, an SSH tunnel's end counts), `ILAB_MCP_TIMEOUT` (seconds, 10), `ILAB_MCP_SHARE_CODE` (`0` keeps your code out).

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

Full guide, security model and troubleshooting: [docs/MCP.md](https://github.com/jaydelmoral/interview-lab/blob/main/docs/MCP.md). Licence: AGPL-3.0, see the repository.
