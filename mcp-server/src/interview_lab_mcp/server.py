"""The adapter (spec 0018, D3 and D4): registers the seven tools and the four prompts with the SDK, on top of the client and the views.

Every tool only reads. A tool is a few lines: ask the app (through the client, which can only GET what it is allowed to), shape the answer (views), return it. A failure
that was expected (the app is not running, an id that does not exist) becomes a `ToolError` whose message tells what to do; anything else is a bug and the SDK says so
without leaking its details."""
from __future__ import annotations

import inspect
import threading
from collections.abc import Callable
from typing import Annotated, Literal, TypeVar

from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp.shared.exceptions import MCPError
from mcp.types import INVALID_PARAMS, ToolAnnotations
from pydantic import Field

from . import __version__, client, prompts, views

T = TypeVar("T")
Language = Annotated[Literal["en", "es"], Field(description="Language of the texts: en (English, default) or es (Spanish). An exercise that is not translated comes in the other one.")]
READ_ONLY = dict(readOnlyHint=True, idempotentHint=True, destructiveHint=False, openWorldHint=False)


def describe(fn: Callable) -> str:
    """The description of a tool: its docstring, cleaned here on purpose. The SDK reads `__doc__` as it finds it, and Python 3.13 removes the indentation of a docstring when it
    compiles the file while 3.11 and 3.12 keep it, so without this the same source would describe a tool in two ways (and the golden files would hold for one of them)."""
    return inspect.cleandoc(fn.__doc__ or "")


def read_only_tool(server: MCPServer, title: str) -> Callable[[Callable], Callable]:
    """`@read_only_tool(server, "Title")`: registers a function as a tool that only reads, with its annotations and the description of `describe`."""
    def register(fn: Callable) -> Callable:
        return server.tool(title=title, description=describe(fn), annotations=ToolAnnotations(title=title, **READ_ONLY))(fn)
    return register


def build_server(app: client.AppClient, share_code: bool = True) -> MCPServer:
    server = MCPServer("interview-lab", title="Interview Lab", description="Your own Interview Lab: exercises, hints, theory, your submissions and progress. Read-only.",
                       instructions=prompts.INSTRUCTIONS, version=__version__)
    checked = threading.Event()

    def ask(what: Callable[[], T], missing: str | None = None) -> T:
        """Runs a reading of the app. The first time it also checks that this app is one the server knows how to read (and keeps asking until it is).
        `missing` is what to tell when the app says *not found*."""
        try:
            if not checked.is_set():
                app.check_version()
                checked.set()
            return what()
        except client.AppError as e:
            raise ToolError(missing if e.status == 404 and missing else f"Interview Lab answered an error ({e.status}): {e}") from None
        except client.ClientError as e:
            raise ToolError(str(e)) from None

    def tool(title: str) -> Callable[[Callable], Callable]:
        return read_only_tool(server, title)

    def exercise_id(value: str) -> str:
        if not client.is_id(value):
            raise ToolError(f"{value!r} is not an exercise id (they look like 001-seat-lookup). Use list_exercises to find ids.")
        return value

    # ------------------------------------------------------------------ tools
    @tool("List exercises")
    def list_exercises(
        module: Annotated[str | None, Field(description="Only this module (a module id such as coding, sql-lab, microservices-lab, containers-lab or java-cert). The answer lists the modules there are.")] = None,
        difficulty: Annotated[Literal["easy", "medium", "hard"] | None, Field(description="Only this difficulty.")] = None,
        state: Annotated[Literal["new", "attempted", "solved"] | None, Field(description="Only exercises the person has not tried (new), tried without solving (attempted) or solved.")] = None,
        topic: Annotated[str | None, Field(description="Only exercises with a tag that contains this text, such as hashmap or sorting.")] = None,
        query: Annotated[str | None, Field(description="Free text: every word must appear in the id, title, tags, module or platform.")] = None,
        limit: Annotated[int, Field(ge=1, le=views.MAX_LIMIT, description="How many to return (25 by default, at most 100).")] = views.DEFAULT_LIMIT,
        offset: Annotated[int, Field(ge=0, le=100_000, description="How many matches to skip: the `next_offset` of the previous answer, to read the next page. 0 by default.")] = 0,
    ) -> views.ExerciseList:
        """List Interview Lab exercises, easiest and shortest first, with the person's state in each one (new, attempted, solved) and their best score.
        Summaries only: use get_exercise to read one. Pages of at most 100: `next_offset` says where the next one starts. Never returns solutions."""
        problems, progress = ask(lambda: (app.get("/api/problems"), app.get("/api/progress")))
        return views.list_exercises(problems, progress, module=module, difficulty=difficulty, state=state, topic=topic, query=query, limit=limit, offset=offset)

    @tool("Read an exercise")
    def get_exercise(id: Annotated[str, Field(description="The exercise id, from list_exercises.")], language: Language = "en") -> views.Exercise:
        """Read one exercise: the statement, difficulty and time, the signature and examples, the starter code or the files already given, and the NAMES of the graded tests
        (never what they feed or expect). SQL exercises add the lesson and the visible tables; quizzes add their questions, never the answers.
        Does not return the solution, the text of the hints (use get_hint) or the hidden tests."""
        pid = exercise_id(id)
        problems, payload = ask(lambda: (app.get("/api/problems"), app.get(f"/api/problems/{pid}", language)), f"There is no exercise {pid!r}. Use list_exercises to find ids.")
        row = next((p for p in problems if isinstance(p, dict) and p.get("id") == pid), None) if isinstance(problems, list) else None
        return views.exercise(row, payload if isinstance(payload, dict) else {}, language)

    @tool("Get a hint")
    def get_hint(id: Annotated[str, Field(description="The exercise id.")], n: Annotated[int, Field(ge=1, le=20, description="Which hint, starting at 1. get_exercise says how many there are.")],
                 language: Language = "en") -> views.Hint:
        """Give one hint of an exercise: 1 is a nudge, the last is the key step without code. Hints are meant to be opened one at a time, in order:
        offer the next one only when the person asks. Does not return the solution."""
        pid = exercise_id(id)
        payload = ask(lambda: app.get(f"/api/problems/{pid}/hints/{n}", language),
                      f"Exercise {pid} has no hint number {n}: either the id is wrong or it has fewer hints. get_exercise says how many it has.")
        return views.hint(payload if isinstance(payload, dict) else {})

    @tool("Theory cards")
    def get_theory(id: Annotated[str | None, Field(description="A card id, from the list. Leave out to list the cards.")] = None, language: Language = "en") -> views.Theory:
        """Without an id: the theory cards (id, title, one-line summary). With an id: the card, with when to use it, the explanation, a runnable example, the cost,
        the common traps, official sources and the exercises that train it."""
        if id is None:
            return views.card_list(ask(lambda: app.get("/api/theory", language)))
        if not client.is_card(id):
            raise ToolError(f"{id!r} is not a card id (they look like big-o). Call get_theory without an id to list them.")
        payload = ask(lambda: app.get(f"/api/theory/{id}", language), f"There is no theory card {id!r}. Call get_theory without an id to list them.")
        return views.card(payload if isinstance(payload, dict) else {})

    @tool("Preparation paths")
    def list_paths(language: Language = "en") -> views.PathList:
        """The preparation paths (one topic each, from easier to harder) with the person's state in every exercise and the next one to do."""
        payload, problems, progress = ask(lambda: (app.get("/api/paths", language), app.get("/api/problems"), app.get("/api/progress")))
        return views.paths(payload, problems, progress, language)

    @tool("Read my submissions")
    def get_submission(id: Annotated[str, Field(description="The exercise id.")],
                       stamp: Annotated[str | None, Field(description="A submission's stamp, from the list this tool returns without it. Leave out to list them.")] = None) -> views.SubmissionResult:
        """What the person has submitted for an exercise. Without a stamp: their graded submissions, newest first, with the result and score of each.
        With a stamp: that submission's code. It is what was SUBMITTED, not what is in their editor now. The code is left out when the server runs with --no-code."""
        pid = exercise_id(id)
        if stamp is None:
            return views.submissions(pid, ask(lambda: app.get(f"/api/problems/{pid}/submissions"), f"There is no exercise {pid!r}. Use list_exercises to find ids.") or {})
        if not client.is_stamp(stamp):
            raise ToolError(f"{stamp!r} is not a submission stamp (they look like 20261204-200948). Call get_submission without a stamp to list them.")
        payload = ask(lambda: app.get(f"/api/problems/{pid}/submissions/{stamp}"), f"Exercise {pid} has no submission {stamp}. Call get_submission without a stamp to list them.")
        return views.submission(pid, payload if isinstance(payload, dict) else {}, share_code)

    @tool("My progress")
    def my_progress() -> views.Progress:
        """How the person is doing: exercises solved, attempted and new, overall and per module, the streak, and today's suggested challenge with why it was chosen."""
        problems, progress, daily = ask(lambda: (app.get("/api/problems"), app.get("/api/progress"), app.get("/api/daily")))
        return views.progress(problems, progress, daily if isinstance(daily, dict) else {})

    # ------------------------------------------------------------------ prompts
    @server.prompt(name="practice_today", title=prompts.BY_NAME["practice_today"].title, description=prompts.BY_NAME["practice_today"].description)
    def practice_today() -> str:
        return prompts.BY_NAME["practice_today"].render()

    @server.prompt(name="review_my_submission", title=prompts.BY_NAME["review_my_submission"].title, description=prompts.BY_NAME["review_my_submission"].description)
    def review_my_submission(exercise: Annotated[str, Field(description="The id of the exercise, from list_exercises")]) -> str:
        if not client.is_id(exercise):                                   # a prompt's error is a protocol error (a ToolError would only show as "Internal server error")
            raise MCPError(INVALID_PARAMS, f"{exercise!r} is not an exercise id (they look like 001-seat-lookup). Use list_exercises to find ids.")
        return prompts.BY_NAME["review_my_submission"].render(exercise=exercise)

    @server.prompt(name="explain_concept", title=prompts.BY_NAME["explain_concept"].title, description=prompts.BY_NAME["explain_concept"].description)
    def explain_concept(topic: Annotated[str, Field(description="What to explain, such as hash maps or binary search")]) -> str:
        return prompts.BY_NAME["explain_concept"].render(topic=topic)

    @server.prompt(name="plan_my_week", title=prompts.BY_NAME["plan_my_week"].title, description=prompts.BY_NAME["plan_my_week"].description)
    def plan_my_week() -> str:
        return prompts.BY_NAME["plan_my_week"].render()

    return server
