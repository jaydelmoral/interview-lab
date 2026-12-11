"""The command: `interview-lab-mcp` serves on stdio, `--check` says whether the app answers, `--version` says the version (spec 0018, D7).

On stdio **stdout is the protocol**: only the SDK writes to it. Everything this file says to a person goes to stderr (or, for `--check` and `--version`, which do not
speak the protocol, to stdout)."""
from __future__ import annotations

import argparse
import os
import sys

from . import __version__, client

FALSE = ("0", "false", "no", "off")


def _env_bool(name: str, default: bool = True) -> bool:
    v = os.environ.get(name)
    return default if v is None or not v.strip() else v.strip().lower() not in FALSE


def settings(env=os.environ) -> tuple[str, float]:
    """`(url, timeout)` from ILAB_URL and ILAB_MCP_TIMEOUT, or ValueError with a message for the person."""
    url = client.check_url(env.get("ILAB_URL") or client.DEFAULT_URL)
    raw = (env.get("ILAB_MCP_TIMEOUT") or "").strip()
    if not raw:
        return url, client.DEFAULT_TIMEOUT
    try:
        timeout = float(raw)
    except ValueError:
        raise ValueError(f"ILAB_MCP_TIMEOUT must be a number of seconds, not {raw!r}") from None
    if not 0.5 <= timeout <= 120:
        raise ValueError("ILAB_MCP_TIMEOUT must be between 0.5 and 120 seconds")
    return url, timeout


def check(app: client.AppClient, share_code: bool, out=sys.stdout) -> int:
    """What `--check` prints: whether the app answers, what it is and a few numbers. 0 when all is well, 1 when something needs doing."""
    print(f"interview-lab-mcp {__version__}", file=out)
    try:
        version = app.check_version()
        problems = app.get("/api/problems")
        progress = app.get("/api/progress")
    except client.ClientError as e:
        print(f"app: {app.base}  ->  NOT READY: {e}", file=out)
        return 1
    n = len(problems) if isinstance(problems, list) else 0
    print(f"app: {app.base}  ->  Interview Lab {version.get('app', '?')} (api {version['api']})", file=out)
    print(f"exercises: {n}   solved: {progress.get('solved', 0) if isinstance(progress, dict) else 0}   tried: {progress.get('attempted', 0) if isinstance(progress, dict) else 0}", file=out)
    print("code of submissions: " + ("shared with the assistant (use --no-code, or ILAB_MCP_SHARE_CODE=0, to keep it out)" if share_code else "NOT shared (--no-code)"), file=out)
    print("OK", file=out)
    return 0


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="interview-lab-mcp", description="A read-only MCP server (stdio) for your own Interview Lab. Configure it with ILAB_URL (default "
                                     f"{client.DEFAULT_URL}), ILAB_MCP_TIMEOUT (seconds) and ILAB_MCP_SHARE_CODE (0 keeps your submitted code out).")
    parser.add_argument("--check", action="store_true", help="say whether the app answers and what it found, then exit")
    parser.add_argument("--version", action="store_true", help="print the version and exit")
    parser.add_argument("--no-code", action="store_true", help="never return the code of your submissions (only their results)")
    args = parser.parse_args(argv)
    if args.version:
        print(f"interview-lab-mcp {__version__}")
        return 0
    try:
        url, timeout = settings()
    except ValueError as e:
        print(f"interview-lab-mcp: {e}", file=sys.stderr)
        return 2
    share_code = not args.no_code and _env_bool("ILAB_MCP_SHARE_CODE")
    app = client.AppClient(url, timeout)
    if args.check:
        return check(app, share_code)
    from .server import build_server                       # the SDK is imported only to serve: --version and --check work without waiting for it
    print(f"interview-lab-mcp {__version__} serving on stdio; app at {app.base}" + ("" if share_code else "; submitted code is NOT shared"), file=sys.stderr)
    build_server(app, share_code).run("stdio")
    return 0


if __name__ == "__main__":
    sys.exit(main())
