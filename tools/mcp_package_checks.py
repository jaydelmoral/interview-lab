#!/usr/bin/env python3
"""Checks of the MCP package that a release depends on (spec 0019). Standard library only, except `server-json`, which needs `jsonschema`.

    python3 tools/mcp_package_checks.py dist mcp-server/dist    # what was built: the wheel and the sdist hold what they should, and nothing else
    python3 tools/mcp_package_checks.py server-json             # mcp-server/server.json against the registry's own schema (downloaded, never copied here)
    python3 tools/mcp_package_checks.py server-json --schema FILE

Each check returns a list of problems and the command prints them, one per line; the exit code is 1 when there is any. The checks are written as functions of paths so that the
tests can feed them archives that are wrong on purpose: a check that cannot fail would be worth nothing."""
import email.parser
import json
import re
import sys
import tarfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PACKAGE_DIR = ROOT / "mcp-server"
MODULE_DIR = PACKAGE_DIR / "src" / "interview_lab_mcp"
NAME = "interview-lab-mcp"
MODULE = "interview_lab_mcp"
MCP_NAME = "io.github.jaydelmoral/interview-lab"             # the name in the registry; the README says it too, and that is how the registry knows the package is ours
RUNTIME_DEPENDENCIES = {"mcp", "typing-extensions"}          # what `pip install interview-lab-mcp` brings: nothing else
ENTRY_POINT = "interview-lab-mcp = interview_lab_mcp.__main__:main"
SDIST_FILES = {"PKG-INFO", "pyproject.toml", "README.md", "CHANGELOG.md", "LICENSE", "NOTICE"}
SDIST_OPTIONAL = {".gitignore"}                             # hatchling copies the ignore file it used: harmless, allowed, not required
MAX_WHEEL_BYTES = 300_000
SCHEMA_HOST = "https://static.modelcontextprotocol.io/schemas/"
MAX_SCHEMA_BYTES = 1_000_000


def package_version(module_dir: Path = MODULE_DIR) -> str:
    found = re.search(r'^__version__ = "([^"]+)"', (module_dir / "__init__.py").read_text(encoding="utf-8"), re.M)
    if not found:
        raise ValueError(f"{module_dir / '__init__.py'} has no __version__")
    return found.group(1)


def source_modules(module_dir: Path = MODULE_DIR) -> set:
    return {p.name for p in module_dir.glob("*.py")}


def _norm(name: str) -> str:
    return re.sub(r"[-_.]+", "-", name).lower()


def _metadata(text: str):
    """(headers, description) of a METADATA or PKG-INFO file."""
    msg = email.parser.Parser().parsestr(text)
    return msg, msg.get_payload()


def _metadata_problems(msg, description: str, version: str, where: str) -> list:
    out = []
    if msg.get("Name") != NAME:
        out.append(f"{where}: Name is {msg.get('Name')!r}, not {NAME!r}")
    if msg.get("Version") != version:
        out.append(f"{where}: Version is {msg.get('Version')!r}, the code says {version!r}")
    if f"mcp-name: {MCP_NAME}" not in description:
        out.append(f"{where}: the description (the README) has no `mcp-name: {MCP_NAME}` line: the registry could not tell that the package is ours")
    return out


def check_wheel(path: Path, version: str, modules: "set | None" = None) -> list:
    problems = []
    modules = source_modules() if modules is None else modules
    if path.name != f"{MODULE}-{version}-py3-none-any.whl":
        problems.append(f"the wheel is called {path.name}, expected {MODULE}-{version}-py3-none-any.whl")
    if path.stat().st_size > MAX_WHEEL_BYTES:
        problems.append(f"{path.name} is {path.stat().st_size} bytes: bigger than the {MAX_WHEEL_BYTES} it should ever be")
    try:
        with zipfile.ZipFile(path) as z:
            names = [n for n in z.namelist() if not n.endswith("/")]
            dist_info = f"{MODULE}-{version}.dist-info"
            for n in names:
                top = n.split("/")[0]
                if top not in (MODULE, dist_info):
                    problems.append(f"{path.name} holds {n!r}, which is neither the package nor its metadata")
                if "__pycache__" in n or n.endswith((".pyc", ".pyo")):
                    problems.append(f"{path.name} holds compiled files ({n})")
            found = {n.split("/", 1)[1] for n in names if n.startswith(MODULE + "/")}
            if found != modules:
                problems.append(f"the modules of the wheel differ from the source: missing {sorted(modules - found)}, extra {sorted(found - modules)}")
            for need in ("METADATA", "WHEEL", "RECORD", "entry_points.txt", "licenses/LICENSE", "licenses/NOTICE"):
                if f"{dist_info}/{need}" not in names:
                    problems.append(f"{path.name} has no {dist_info}/{need}")
            if f"{dist_info}/METADATA" in names:
                msg, description = _metadata(z.read(f"{dist_info}/METADATA").decode("utf-8"))
                problems += _metadata_problems(msg, description, version, f"{path.name} METADATA")
                if msg.get("Requires-Python") != ">=3.11":
                    problems.append(f"METADATA: Requires-Python is {msg.get('Requires-Python')!r}, expected '>=3.11'")
                if msg.get("License-Expression") != "AGPL-3.0-only":
                    problems.append(f"METADATA: License-Expression is {msg.get('License-Expression')!r}, expected 'AGPL-3.0-only'")
                deps = {_norm(re.split(r"[\s;<>=!~\[(]", d, maxsplit=1)[0]) for d in (msg.get_all("Requires-Dist") or []) if "extra ==" not in d}
                if deps != RUNTIME_DEPENDENCIES:
                    problems.append(f"METADATA: it installs {sorted(deps)}, expected exactly {sorted(RUNTIME_DEPENDENCIES)}")
                if not any(u.startswith("Documentation,") for u in (msg.get_all("Project-URL") or [])):
                    problems.append("METADATA: no Documentation URL")
            if f"{dist_info}/entry_points.txt" in names:
                text = z.read(f"{dist_info}/entry_points.txt").decode("utf-8")
                if "[console_scripts]" not in text or ENTRY_POINT not in text:
                    problems.append(f"entry_points.txt does not say `{ENTRY_POINT}`")
    except zipfile.BadZipFile:
        problems.append(f"{path.name} is not a zip file")
    return problems


def check_sdist(path: Path, version: str, modules: "set | None" = None) -> list:
    problems = []
    modules = source_modules() if modules is None else modules
    if path.name != f"{MODULE}-{version}.tar.gz":
        problems.append(f"the sdist is called {path.name}, expected {MODULE}-{version}.tar.gz")
    top = f"{MODULE}-{version}"
    try:
        with tarfile.open(path, "r:gz") as t:
            files = [m.name for m in t.getmembers() if m.isfile()]
            required = {f"{top}/{f}" for f in SDIST_FILES} | {f"{top}/src/{MODULE}/{m}" for m in modules}
            allowed = required | {f"{top}/{f}" for f in SDIST_OPTIONAL}
            for n in files:
                if n not in allowed:
                    problems.append(f"{path.name} holds {n!r}, which should not be in it")
            for n in sorted(required - set(files)):
                problems.append(f"{path.name} is missing {n!r}")
            if f"{top}/PKG-INFO" in files:
                msg, description = _metadata(t.extractfile(f"{top}/PKG-INFO").read().decode("utf-8"))
                problems += _metadata_problems(msg, description, version, f"{path.name} PKG-INFO")
    except (tarfile.TarError, OSError) as e:
        problems.append(f"{path.name} cannot be read: {e}")
    return problems


def check_dist_dir(dist: Path, version: str, modules: "set | None" = None) -> list:
    wheels, sdists = sorted(dist.glob("*.whl")), sorted(dist.glob("*.tar.gz"))
    problems = []
    if len(wheels) != 1 or len(sdists) != 1:
        problems.append(f"{dist} should hold exactly one wheel and one sdist, it holds {[p.name for p in wheels + sdists]}")
    for w in wheels:
        problems += check_wheel(w, version, modules)
    for s in sdists:
        problems += check_sdist(s, version, modules)
    return problems


def check_server_json(doc: dict, schema: dict) -> list:
    """Problems of `server.json` according to the registry's own JSON schema (needs `jsonschema`)."""
    from jsonschema import Draft202012Validator
    return [f"server.json{''.join('/' + str(p) for p in e.absolute_path)}: {e.message}" for e in sorted(Draft202012Validator(schema).iter_errors(doc), key=lambda e: list(map(str, e.absolute_path)))]


def fetch_schema(url: str) -> dict:
    import urllib.request
    if not url.startswith(SCHEMA_HOST):
        raise ValueError(f"the schema of server.json should come from {SCHEMA_HOST}, not from {url!r}")
    with urllib.request.urlopen(url, timeout=30) as r:
        raw = r.read(MAX_SCHEMA_BYTES + 1)
    if len(raw) > MAX_SCHEMA_BYTES:
        raise ValueError("the schema is bigger than it should ever be")
    return json.loads(raw)


def main(argv: list) -> int:
    try:
        if len(argv) == 2 and argv[0] == "dist":
            problems = check_dist_dir(Path(argv[1]), package_version())
            ok = f"{argv[1]}: the wheel and the sdist of {NAME} {package_version()} hold what they should"
        elif argv[:1] == ["server-json"] and (len(argv) == 1 or (len(argv) == 3 and argv[1] == "--schema")):
            doc = json.loads((PACKAGE_DIR / "server.json").read_text(encoding="utf-8"))
            schema = json.loads(Path(argv[2]).read_text(encoding="utf-8")) if len(argv) == 3 else fetch_schema(str(doc.get("$schema", "")))
            problems = check_server_json(doc, schema)
            ok = f"mcp-server/server.json is valid against {doc.get('$schema') if len(argv) == 1 else argv[2]}"
        else:
            print(__doc__, file=sys.stderr)
            return 2
    except ImportError:
        print("the server-json check needs the `jsonschema` package (pip install jsonschema)", file=sys.stderr)
        return 3
    except (OSError, ValueError) as e:
        print(f"mcp package checks: {e}", file=sys.stderr)
        return 1
    for p in problems:
        print(p)
    if not problems:
        print(ok)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
