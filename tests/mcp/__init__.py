"""Tests of the MCP server (spec 0018, `mcp-server/`).

Two kinds. The ones that need only the standard library (the client, the prompts, the command line) always run, on any Python the app runs on: they hold the part that
decides what the server may do. The ones that speak MCP (views, contract, no-leak, read-only tour) need Python 3.11 or later and the SDK (`pip install -e mcp-server`);
without them they are skipped, unless `ILAB_MCP_REQUIRED=1` (the CI job `mcp` sets it), in which case a missing SDK is a failure and not a skip."""
import importlib.util
import os
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "mcp-server" / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))                      # the package is tested from the source tree: no install is needed for the client, the prompts or the command line

REQUIRED = os.environ.get("ILAB_MCP_REQUIRED") == "1"


def sdk_problem():
    """Why the SDK-based tests cannot run here, or None when they can."""
    if sys.version_info < (3, 11):
        return f"the MCP server needs Python 3.11 or later (this is {sys.version_info.major}.{sys.version_info.minor})"
    if importlib.util.find_spec("mcp") is None or importlib.util.find_spec("typing_extensions") is None:
        return "the MCP SDK is not installed (pip install -e mcp-server)"
    return None


def require_sdk():
    """Call from `setUpModule`: skips the module without the SDK, or fails it when the SDK is required (CI)."""
    why = sdk_problem()
    if why is None:
        return
    if REQUIRED:
        raise AssertionError(f"ILAB_MCP_REQUIRED=1 but {why}")
    raise unittest.SkipTest(why)
