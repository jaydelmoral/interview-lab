"""ADAPTERS (SqlEngine port): run one read-only query against a freshly seeded database.

`SqliteEngine` is the default: standard library only, an in-memory database per execution, nothing to install.
`MariaDbEngine` is optional: it talks to a MariaDB container through `docker exec`, so the product keeps no third-party Python dependency.
Both return {"columns": [...], "rows": [[...]], "truncated": bool, "ms": int} or raise SqlError.
"""
from __future__ import annotations

import os
import secrets
import sqlite3
import subprocess
import time

from ..domain import sqlrules

MAX_QUERY = 20_000        # characters
MAX_ROWS = 200            # rows returned to the user; more are cut and flagged
TIMEOUT_S = 2.0


class SqlError(Exception):
    """A user-facing problem with a query (syntax, not allowed, too slow...). The message is safe to show."""


READ_ONLY_USER = "ilab_ro"           # MariaDB account the student's query runs as; docker/mariadb-init.sql creates it with no privileges
READ_ONLY_HOSTS = ("localhost", "%")   # one account per host pattern: the server may see the client as either

BLOCKED_FUNCTIONS = {"load_extension", "readfile", "writefile", "edit", "fts3_tokenizer"}


def _authorizer(action, arg1, arg2, dbname, source):
    """SQLite asks before every operation: only reading is allowed (SELECT, reading columns, plain functions, recursive CTEs)."""
    if action in (sqlite3.SQLITE_SELECT, sqlite3.SQLITE_READ, sqlite3.SQLITE_RECURSIVE):
        return sqlite3.SQLITE_OK
    if action == sqlite3.SQLITE_FUNCTION:
        return sqlite3.SQLITE_DENY if (arg2 or "").lower() in BLOCKED_FUNCTIONS else sqlite3.SQLITE_OK
    return sqlite3.SQLITE_DENY


def _cell(v):
    if isinstance(v, (bytes, bytearray)):
        return "<blob>"
    return v


class SqliteEngine:
    name = "sqlite"

    def available(self) -> bool:
        return True

    def run(self, seeds: list, query: str, max_rows: int = MAX_ROWS, timeout_s: float = TIMEOUT_S) -> dict:
        q = query.strip() if isinstance(query, str) else ""
        if not q:
            raise SqlError("the query is empty")
        if len(q) > MAX_QUERY:
            raise SqlError("the query is too long")
        if not sqlrules.single_statement(q):
            raise SqlError("only one statement at a time")
        conn = sqlite3.connect(":memory:", isolation_level=None)
        try:
            for script in seeds:                                   # our own scripts: trusted, loaded before the guards go up
                conn.executescript(script)
            if hasattr(conn, "setlimit"):                          # Python 3.11+: bound what a single value or statement may cost
                conn.setlimit(sqlite3.SQLITE_LIMIT_LENGTH, 1_000_000)
                conn.setlimit(sqlite3.SQLITE_LIMIT_SQL_LENGTH, MAX_QUERY + 100)
                conn.setlimit(sqlite3.SQLITE_LIMIT_COMPOUND_SELECT, 20)
                conn.setlimit(sqlite3.SQLITE_LIMIT_EXPR_DEPTH, 100)
            conn.execute("PRAGMA query_only = ON")
            conn.set_authorizer(_authorizer)
            started = time.monotonic()
            deadline = started + timeout_s
            conn.set_progress_handler(lambda: 1 if time.monotonic() > deadline else 0, 5000)
            cur = conn.execute(q)
            columns = [d[0] for d in (cur.description or [])]
            if not columns:
                raise SqlError("only SELECT queries are allowed")
            rows = cur.fetchmany(max_rows + 1)
            return {"columns": columns, "rows": [[_cell(x) for x in r] for r in rows[:max_rows]], "truncated": len(rows) > max_rows,
                    "ms": int((time.monotonic() - started) * 1000)}
        except SqlError:
            raise
        except sqlite3.Warning:
            raise SqlError("only one statement at a time")
        except sqlite3.DatabaseError as e:
            msg = str(e)
            if "interrupted" in msg:
                raise SqlError(f"the query took more than {timeout_s:g} seconds and was stopped")
            if "not authorized" in msg:
                raise SqlError("that operation is not allowed here: only SELECT queries can run")
            raise SqlError(msg)
        finally:
            conn.close()


class MariaDbEngine:
    """Runs the seed as the container's administrator into a throw-away database, the user's query as a SELECT-only user, then drops it.

    The container is started with `docker compose --profile mariadb up -d` (see docker-compose.yml and docs/INSTALL.md); this class
    only needs the `docker` command and the container name (ILAB_MARIADB_CONTAINER). Not exercised on the development server
    (no Docker there): it is validated by the CI job `mariadb` and on the owner's machine.
    """
    name = "mariadb"

    def __init__(self, container: str | None = None, run=subprocess.run):
        self.container = container or os.environ.get("ILAB_MARIADB_CONTAINER", "ilab-mariadb")
        self._run = run

    def _exec(self, args: list, stdin: str, timeout: float):
        return self._run(["docker", "exec", "-i", self.container, "mariadb", *args], input=stdin, capture_output=True, text=True, timeout=timeout)

    def available(self) -> bool:
        """True when the server answers and the read-only user exists (the container was created with docker/mariadb-init.sql).

        The image first starts a temporary server, runs the init script on it, stops it and starts the real one. A bare `SELECT 1` was
        answered by that temporary server before the init script had created the user (the first CI run of the `mariadb` job failed that
        way), so this asks for the user the script creates. It stays on the socket, the path `run()` uses: over TCP the 11.4+ client
        verifies the server certificate by default, one more thing that could make a healthy container look unavailable."""
        try:
            r = self._exec(["-uroot", "-N", "-e", f"SELECT COUNT(*) FROM mysql.user WHERE user='{READ_ONLY_USER}'"], "", 10)
        except (OSError, subprocess.SubprocessError):
            return False
        return r.returncode == 0 and r.stdout.strip() == str(len(READ_ONLY_HOSTS))

    def run(self, seeds: list, query: str, max_rows: int = MAX_ROWS, timeout_s: float = TIMEOUT_S) -> dict:
        q = query.strip() if isinstance(query, str) else ""
        if not q:
            raise SqlError("the query is empty")
        if len(q) > MAX_QUERY:
            raise SqlError("the query is too long")
        if not sqlrules.single_statement(q):
            raise SqlError("only one statement at a time")
        db = "ilab_" + secrets.token_hex(6)
        started = time.monotonic()
        try:
            grants = "".join(f"GRANT SELECT ON `{db}`.* TO '{READ_ONLY_USER}'@'{host}';\n" for host in READ_ONLY_HOSTS)
            setup = f"CREATE DATABASE `{db}`;\nUSE `{db}`;\n" + "\n".join(seeds) + "\n" + grants
            done = self._exec(["-uroot", "--batch"], setup, 30)
            if done.returncode != 0:
                raise SqlError("the MariaDB container could not prepare the data: " + done.stderr.strip()[:200])
            script = f"SET SESSION max_statement_time={timeout_s:g};\n{q}\n"
            res = self._exec([f"-u{READ_ONLY_USER}", f"-D{db}", "--batch"], script, timeout_s + 8)
            if res.returncode != 0:
                msg = res.stderr.strip().splitlines()[-1] if res.stderr.strip() else "the query failed"
                raise SqlError(msg[:300])
            lines = res.stdout.splitlines()
            if not lines:
                raise SqlError("only SELECT queries are allowed")
            columns = lines[0].split("\t")
            body = [[None if c == "NULL" else c.replace("\\t", "\t").replace("\\n", "\n") for c in ln.split("\t")] for ln in lines[1:]]
            return {"columns": columns, "rows": body[:max_rows], "truncated": len(body) > max_rows, "ms": int((time.monotonic() - started) * 1000)}
        except (OSError, subprocess.TimeoutExpired) as e:
            raise SqlError("the MariaDB container did not answer: " + e.__class__.__name__)
        finally:
            try:
                self._exec(["-uroot"], f"DROP DATABASE IF EXISTS `{db}`;\n", 15)
            except (OSError, subprocess.SubprocessError):
                pass
