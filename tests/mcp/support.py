"""Shared by the tests that speak MCP: the SDK's own client over stdio against the real command, and small readers of what comes back."""
import contextlib
import os
import sys

from tests.mcp import PYTHON_PATH


def strings(value):
    """Every text inside a JSON value (the values, not the keys)."""
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for v in value.values():
            yield from strings(v)
    elif isinstance(value, (list, tuple)):
        for v in value:
            yield from strings(v)


def keys(value):
    """Every key of every object inside a JSON value."""
    if isinstance(value, dict):
        for k, v in value.items():
            yield k
            yield from keys(v)
    elif isinstance(value, (list, tuple)):
        for v in value:
            yield from keys(v)


def flat(value) -> str:
    """All the text of a JSON value as one string with the spaces collapsed: what an assistant could read of it."""
    return " ".join(" ".join(strings(value)).split())


def result_text(result) -> str:
    """Everything a tool call said, whichever way: the structured part and the text blocks."""
    parts = [flat(result.structured_content)] if result.structured_content is not None else []
    parts += [" ".join(getattr(block, "text", "").split()) for block in result.content]
    return " ".join(parts)


@contextlib.asynccontextmanager
async def connected(url, *args, env=None):
    """The SDK's client, connected over stdio to `python -m interview_lab_mcp` as an assistant would run it (from the source tree, unless ILAB_MCP_INSTALLED=1)."""
    from mcp.client import Client
    from mcp.client.stdio import StdioServerParameters, stdio_client
    params = StdioServerParameters(command=sys.executable, args=["-m", "interview_lab_mcp", *args],
                                   env={"PYTHONPATH": PYTHON_PATH, "ILAB_URL": url, **(env or {})})
    with open(os.devnull, "w") as quiet:                                     # the server's own messages go to stderr: not needed here
        async with Client(stdio_client(params, errlog=quiet)) as client:
            yield client


@contextlib.asynccontextmanager
async def in_process(url, share_code=True):
    """The same server, without a second process: for the tests that need to change something inside it (a leak put there on purpose) or to run hundreds of calls."""
    from interview_lab_mcp import client as app_client
    from interview_lab_mcp.server import build_server
    from mcp.client import Client
    async with Client(build_server(app_client.AppClient(url), share_code)) as c:
        yield c


async def tour(c, only=None):
    """Calls every tool the way an assistant would, over the bank (or over the exercises in `only`), and returns what each call said as
    `[(label, exercise id or None, text, result)]`."""
    seen = []

    async def call(name, args, pid=None):
        r = await c.call_tool(name, args)
        seen.append((f"{name} {args}", pid, result_text(r), r))
        return r

    ids, offset = [], 0
    while offset is not None:
        page = (await call("list_exercises", {"limit": 100, "offset": offset})).structured_content
        ids += [e["id"] for e in page["exercises"]]
        offset = page["next_offset"]
    for pid in [i for i in ids if only is None or i in only]:
        for language in ("en", "es"):
            e = (await call("get_exercise", {"id": pid, "language": language}, pid)).structured_content
        for n in range(1, e["hints"] + 1):
            await call("get_hint", {"id": pid, "n": n}, pid)
        listed = (await call("get_submission", {"id": pid}, pid)).structured_content
        for sub in listed["submissions"][:1]:
            await call("get_submission", {"id": pid, "stamp": sub["stamp"]}, pid)
    cards = (await call("get_theory", {})).structured_content["cards"]
    for card in cards:
        await call("get_theory", {"id": card["id"]})
    for language in ("en", "es"):
        await call("list_paths", {"language": language})
    await call("my_progress", {})
    return seen
