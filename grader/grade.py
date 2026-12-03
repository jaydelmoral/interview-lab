#!/usr/bin/env python3
"""Interview Lab grader / Calificador de Interview Lab.

Usage / Uso:
    python3 grader/grade.py <problem-id> <solution.java> [--json] [--lang es|en]

Compiles the solution together with the problem's hidden Harness, runs every test in its own process
(with a time limit) and prints a report: what failed, why, and how to improve.
Compila la solución con el Harness oculto, ejecuta cada prueba en su propio proceso y entrega un reporte.

WARNING: the submitted code runs on this machine. Use the Docker image (see README) if you grade code you did not write.
"""
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HOME = Path(os.environ.get("ILAB_HOME", ROOT / "workspace")).resolve()
PROBLEM_DIRS = [ROOT / "problems", HOME / "problems"]  # built-in first, then yours
RUNS = HOME / "runs"
MAX_DETAIL = 400
MAX_OUTPUT = 200_000        # bytes kept from each output stream of the code under test; anything beyond is read and discarded
MAX_STDOUT_LINES, MAX_STDOUT_CHARS = 60, 4000     # what a Run shows of the program's own output


def problem_dir(problem_id: str) -> Path:
    for base in PROBLEM_DIRS:
        if (base / problem_id / "meta.json").exists():
            return base / problem_id
    raise FileNotFoundError(f"problem not found: {problem_id}")


def clean_env(tmp: Path) -> dict:
    """Minimal environment for the code under test: it must not see your tokens or API keys."""
    return {"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": str(tmp), "LANG": "C.UTF-8",
            "JAVA_TOOL_OPTIONS": "-Djava.io.tmpdir=" + str(tmp)}


def strip_comments(src: str) -> str:
    src = re.sub(r"/\*.*?\*/", "", src, flags=re.S)
    return re.sub(r"//[^\n]*", "", src)


def run_capped(cmd: list, timeout: float, cwd: Path, env: dict):
    """Runs `cmd` with a time limit and returns (returncode, stdout, stderr, timed_out).

    Two protections for the machine that runs the grader:
    - output is drained continuously but only MAX_OUTPUT bytes per stream are kept, so code that prints in an endless
      loop cannot exhaust the memory of the grader (it used to be buffered whole);
    - the code runs in its own process group, which is killed when the test ends, so processes started by the code
      under test do not outlive it.
    This is damage control, not a sandbox: the code still runs with your user's permissions (see SECURITY.md).
    """
    posix = os.name == "posix"
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, stdin=subprocess.DEVNULL, cwd=cwd, env=env,
                            start_new_session=posix)
    kept = (bytearray(), bytearray())

    def pump(stream, buf):
        try:
            while True:
                chunk = stream.read(65536)
                if not chunk:
                    return
                room = MAX_OUTPUT - len(buf)
                if room > 0:
                    buf += chunk[:room]
        except (OSError, ValueError):
            return

    pumps = [threading.Thread(target=pump, args=(stream, buf), daemon=True) for stream, buf in ((proc.stdout, kept[0]), (proc.stderr, kept[1]))]
    for t in pumps:
        t.start()
    timed_out = False
    try:
        proc.wait(timeout)
    except subprocess.TimeoutExpired:
        timed_out = True
    finally:
        if posix:
            try:
                os.killpg(proc.pid, signal.SIGKILL)       # the group created by start_new_session: the test and its children
            except (ProcessLookupError, PermissionError):
                pass
        else:
            proc.kill()
        proc.wait()
    for t in pumps:
        t.join(2)
    if not any(t.is_alive() for t in pumps):              # a detached grandchild may still hold a pipe: then leave it to the OS
        proc.stdout.close()
        proc.stderr.close()
    return proc.returncode, kept[0].decode("utf-8", "replace"), kept[1].decode("utf-8", "replace"), timed_out


def _without_jvm_notices(text: str) -> str:
    """The JVM announces JAVA_TOOL_OPTIONS on stderr; that line is ours (clean_env), not part of the candidate's output."""
    return "\n".join(ln for ln in text.splitlines() if not ln.startswith(("Picked up JAVA_TOOL_OPTIONS", "Picked up _JAVA_OPTIONS")))


def compile_java(workdir: Path, lang: str = "es"):
    code, out, err, timed_out = run_capped(["javac", "-g", "-d", str(workdir / "out")] + sorted(str(f) for f in workdir.glob("*.java")),      # -g: local names in exception messages
                                           60, workdir, clean_env(workdir))
    if timed_out:
        return False, ("The compiler took too long" if lang == "en" else "El compilador tardó demasiado")
    msg = _without_jvm_notices(err or out).strip().replace(str(workdir) + "/", "")
    return code == 0, msg


def program_output(out: str) -> dict:
    """What the code under test printed itself: stdout before our RESULT line (which starts with a line break of its own), cut to a size a page can show."""
    i = out.rfind("\nRESULT ")                            # the runner's own line is the last one: a line the program printed that looks like it stays program output
    text = out if i < 0 else out[:i]
    lines = _without_jvm_notices(text).split("\n") if text else []
    if lines and lines[-1] == "":
        lines.pop()                                       # the last line break is not an extra empty line
    shown = "\n".join(lines[:MAX_STDOUT_LINES])
    return {"stdout": shown[:MAX_STDOUT_CHARS], "stdout_cut": len(lines) > MAX_STDOUT_LINES or len(shown) > MAX_STDOUT_CHARS}


VERDICTS = {"PASS": "passed", "FAIL": "failed", "ERROR": "error"}   # FAIL: an assertion did not hold; ERROR: the code threw something else


def run_test(workdir: Path, test_id: str, timeout_ms: int, lang: str, capture: bool = False):
    """One test in its own JVM: {passed, status, ms, detail, mem_kb?}. With `capture` (a Run, never a Submit) it also carries what the program printed."""
    t0 = time.monotonic()
    _, out, err, timed_out = run_capped(
        ["java", "-Xmx256m", "-Xss1m", f"-Dilab.lang={lang}", "-cp", str(workdir / "out"), "Harness", test_id],
        timeout_ms / 1000, workdir, clean_env(workdir))
    ms = int((time.monotonic() - t0) * 1000)
    extra = program_output(out) if capture else {}
    if timed_out:
        return {"passed": False, "status": "timeout", "ms": ms,
                "detail": (f"TIMEOUT: exceeded {timeout_ms} ms" if lang == "en" else f"TIMEOUT: superó {timeout_ms} ms"), **extra}
    lines = out.splitlines()
    mem = next((int(ln[4:]) for ln in lines if ln.startswith("MEM ") and ln[4:].strip().lstrip("-").isdigit()), -1)
    memory = {"mem_kb": mem} if mem >= 0 else {}
    for line in reversed(lines):                                       # the runner prints its verdict last: an earlier "RESULT ..." line is the program's own text
        if line.startswith("RESULT "):
            parts = line.split(" ", 4)
            verdict = parts[3] if len(parts) > 3 else "FAIL"
            rest = parts[4] if len(parts) > 4 else ""
            where = re.search(r" \(at ([A-Za-z0-9_$]+\.java):(\d+)\)$", rest) if verdict == "ERROR" else None       # the student's line, when the code threw
            return {"passed": verdict == "PASS", "status": VERDICTS.get(verdict, "failed"), "ms": ms, "detail": rest[:MAX_DETAIL], **memory, **({"line": int(where.group(2))} if where else {}), **extra}
    msg = (_without_jvm_notices(err).strip()[:200] or ("no output" if lang == "en" else "sin salida"))
    return {"passed": False, "status": "error", "ms": ms,
            "detail": ("No result (did the JVM fail?): " if lang == "en" else "Sin resultado (¿falló la JVM?): ") + msg, **extra}


def grade(problem_id: str, solution: Path, lang: str = "es", only=None, capture: bool = False):
    """Grades a submission. `only` (a set of test ids) runs just those tests, as the Run button does; `capture` adds the program's own output to each test."""
    lang = "en" if lang == "en" else "es"
    pdir = problem_dir(problem_id)
    meta = json.loads((pdir / "meta.json").read_text())
    source = solution.read_text()
    report = {"problem": problem_id, "title": meta["title"], "solution": str(solution), "lang": lang,
              "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"), "compile": {}, "tests": [], "score": 0, "max": 0}

    files = meta.get("files")           # multi-file exercise: the submission is a JSON object {file name: text} for the editable files
    submitted = {}
    if files:
        try:
            submitted = json.loads(source)
            if not isinstance(submitted, dict):
                submitted = {}
        except ValueError:
            submitted = {}
        names = {f["name"] for f in files}
        submitted = {k: v for k, v in submitted.items() if k in names and isinstance(v, str)}   # only the files the exercise lists: no other names, no paths

    def populate(work: Path, overlay: str = None):
        """Writes what gets compiled: the student's file(s), the given files, the hidden harness, our helpers, and (for a mutant) its overlay."""
        if files:
            for f in files:
                given = (pdir / "files" / f["name"]).read_text()
                (work / f["name"]).write_text(submitted.get(f["name"], given) if f.get("editable") else given)
        else:
            (work / (meta.get("class", "A") + ".java")).write_text(source)
        for name in meta.get("support", ["Harness.java"]):
            shutil.copy(pdir / name, work / name)
        for common in (ROOT / "grader" / "common").glob("*.java"):
            shutil.copy(common, work / common.name)
        if overlay:                       # a deliberately broken variant of a given file: the student's tests must notice it
            for f in sorted((pdir / overlay).glob("*.java")):
                shutil.copy(f, work / f.name)

    with tempfile.TemporaryDirectory(prefix="ilab-") as tmp:
        work = Path(tmp)
        populate(work)
        ok, msg = compile_java(work, lang)
        report["compile"] = {"ok": ok, "message": msg}
        clean = strip_comments(" ".join(submitted.values()) if files else source)
        static = meta.get("static_checks", {})
        verdicts = {}                      # test id -> passed, so that a test can require another one (mutants count only if the correct code passes)
        for t in meta["tests"]:
            if only is not None and t["id"] not in only:
                continue                                  # a Run: the other tests are not part of this report
            report["max"] += t["points"]
            why = t.get("fail_why_en") if lang == "en" and t.get("fail_why_en") else t["fail_why"]
            how = t.get("fail_how_en") if lang == "en" and t.get("fail_how_en") else t["fail_how"]
            entry = {"id": t["id"], "title": t["title"], "category": t["category"], "points": t["points"],
                     "fail_why": why, "fail_how": how}
            if t["id"] in static:
                rule = static[t["id"]]
                if isinstance(rule, str):
                    passed = bool(re.search(rule, clean))
                else:  # {"forbid": regex}: pasa si el patrón NO aparece
                    passed = not re.search(rule["forbid"], clean)
                entry.update(passed=passed, ms=0, detail=("static check of the source code" if lang == "en" else "chequeo estático del código fuente"))
            elif t.get("requires") and not verdicts.get(t["requires"]):
                entry.update(passed=False, status="not_run", ms=0, detail=("Not counted: your tests must first pass on the correct code" if lang == "en" else "No cuenta: primero tus pruebas deben pasar con el código correcto"))
            elif t.get("overlay"):
                with tempfile.TemporaryDirectory(prefix="ilab-mut-") as tmp2:
                    w2 = Path(tmp2)
                    populate(w2, t["overlay"])
                    ok2, msg2 = compile_java(w2, lang)
                    if not ok:
                        entry.update(passed=False, status="not_run", ms=0, detail=("Does not compile" if lang == "en" else "No compila"))
                    elif not ok2:
                        entry.update(passed=False, status="not_run", ms=0, detail=("The broken variant does not compile with your code: " if lang == "en" else "La variante rota no compila con tu código: ") + msg2[:200])
                    else:
                        entry.update(run_test(w2, t["id"], meta.get("timeout_ms", 3000), lang, capture))
            elif not ok:
                entry.update(passed=False, status="not_run", ms=0, detail=("Does not compile" if lang == "en" else "No compila"))
            else:
                entry.update(run_test(work, t["id"], meta.get("timeout_ms", 3000), lang, capture))
            entry.setdefault("status", "passed" if entry["passed"] else "failed")
            if capture:
                entry.setdefault("stdout", "")                 # same shape whether the test ran or not (it did not when the code does not compile)
                entry.setdefault("stdout_cut", False)
            verdicts[t["id"]] = entry["passed"]
            if entry["passed"]:
                report["score"] += t["points"]
            report["tests"].append(entry)
    return report


def run_case(work: Path, meta: dict, case: dict, lang: str, nonce: str) -> dict:
    """One typed input through `Playground` in its own JVM. Only lines carrying this run's nonce are ours; everything before them is the program's own output."""
    io, tag = meta["io"], f"@@{nonce}:"
    timeout_ms = max(int(meta.get("timeout_ms", 3000)), 3000)
    cmd = ["java", "-Xmx256m", "-Xss1m", f"-Dilab.lang={lang}", "-cp", str(work / "out"), "Playground", nonce, meta.get("class", "Solution"), io["method"],
           case.get("expected") or "", "1" if io.get("unordered") else "0", *case["input"]]
    t0 = time.monotonic()
    _, out, err, timed_out = run_capped(cmd, timeout_ms / 1000, work, clean_env(work))
    ms = int((time.monotonic() - t0) * 1000)
    i = out.find("\n" + tag)
    program = program_output(out[:i] + "\nRESULT x" if i >= 0 else out)         # the same cut as for a test: only what the program printed
    fields, trace = {}, []
    for ln in (out[i + 1:] if i >= 0 else "").splitlines():
        if ln.startswith(tag):
            kind, _, text = ln[len(tag):].partition(" ")
            if kind == "TRACE":                                      # the exception's frames: "<student's line or 0> Class.method (File.java:12)"
                n, _, frame = text.partition(" ")
                if n.isdigit() and len(trace) < 12:
                    trace.append({"line": int(n) or None, "text": frame[:200]})
            else:
                fields.setdefault(kind, text)
    res = {"input": case["input"], "expected": fields.get("EXPECTED", case.get("expected")), "output": fields.get("OUT"), "ms": ms, **program}
    if "TIME" in fields and fields["TIME"].isdigit():
        res["ms"] = int(fields["TIME"])
    if fields.get("MEM", "").lstrip("-").isdigit() and int(fields["MEM"]) >= 0:
        res["mem_kb"] = int(fields["MEM"])
    if timed_out:
        return res | {"status": "timeout", "error": (f"TIMEOUT: exceeded {timeout_ms} ms" if lang == "en" else f"TIMEOUT: superó {timeout_ms} ms")}
    if "ERR" in fields:
        kind, _, text = fields["ERR"].partition(" ")
        res |= {"status": "error", "error": text, "error_kind": "input" if kind == "INPUT" else "exception"}
        if fields.get("LINE", "").isdigit():
            res["line"] = int(fields["LINE"])
        if trace:
            res["trace"] = trace
        return res
    if "OUT" not in fields:
        msg = _without_jvm_notices(err).strip()[:200] or ("no output" if lang == "en" else "sin salida")
        return res | {"status": "error", "error_kind": "exception", "error": ("No result (did the JVM fail?): " if lang == "en" else "Sin resultado (¿falló la JVM?): ") + msg}
    if "MATCH" in fields:
        return res | {"status": "passed" if fields["MATCH"] == "true" else "failed"}
    return res | {"status": "ran"}                                   # no expected output was given: nothing to judge, only to show


def play(problem_id: str, solution: Path, cases: list, lang: str = "es") -> dict:
    """The Run button on typed inputs (the examples, or inputs the student wrote): compiles the submission and calls the method named in
    `meta["io"]` once per case, each in its own JVM. No hidden tests are involved: the student only sees what they typed."""
    lang = "en" if lang == "en" else "es"
    pdir = problem_dir(problem_id)
    meta = json.loads((pdir / "meta.json").read_text())
    report = {"problem": problem_id, "lang": lang, "mode": "cases", "compile": {}, "results": [], "timestamp": time.strftime("%Y-%m-%d %H:%M:%S")}
    nonce = os.urandom(8).hex()
    with tempfile.TemporaryDirectory(prefix="ilab-play-") as tmp:
        work = Path(tmp)
        (work / (meta.get("class", "A") + ".java")).write_text(solution.read_text())
        for name in meta.get("support", []):
            if not name.startswith("Harness"):
                shutil.copy(pdir / name, work / name)
        for common in (ROOT / "grader" / "common").glob("*.java"):
            shutil.copy(common, work / common.name)
        ok, msg = compile_java(work, lang)
        report["compile"] = {"ok": ok, "message": msg}
        for n, case in enumerate(cases, 1):
            base = {"id": f"case-{n}", "title": f"{'Case' if lang == 'en' else 'Caso'} {n}"}
            if not ok:
                report["results"].append(base | {"input": case["input"], "expected": case.get("expected"), "status": "not_run", "ms": 0, "stdout": "", "stdout_cut": False})
            else:
                report["results"].append(base | run_case(work, meta, case, lang, nonce))
    return report


TXT = {
    "es": {"result": "Resultado", "score": "Puntaje", "compile": "Error de compilación",
           "compile_hint": "Una solución que no compila vale 0. Lee el primer error: indica línea y causa.",
           "tests": "Pruebas", "detail": "Detalle", "failed": "En qué fallaste y cómo mejorar", "why": "Por qué falló",
           "how": "Cómo mejorar", "allok": "Todo pasó",
           "next": "Ahora explica tu solución en voz alta, en inglés, en 60 segundos: qué hace, su complejidad (Big O) y qué casos borde cubriste."},
    "en": {"result": "Result", "score": "Score", "compile": "Compilation error",
           "compile_hint": "A solution that does not compile scores 0. Read the first error: it gives the line and the cause.",
           "tests": "Tests", "detail": "Detail", "failed": "What failed and how to improve", "why": "Why it failed",
           "how": "How to improve", "allok": "Everything passed",
           "next": "Now explain your solution out loud, in 60 seconds: what it does, its complexity (Big O) and which edge cases you covered."},
}


def to_markdown(r) -> str:
    x = TXT[r.get("lang", "es")]
    pct = round(100 * r["score"] / r["max"]) if r["max"] else 0
    out = [f"# {x['result']}: {r['title']}", "", f"**{x['score']}: {r['score']}/{r['max']} ({pct}%)**", ""]
    if not r["compile"]["ok"]:
        out += [f"## {x['compile']}", "```", r["compile"]["message"], "```", "", x["compile_hint"], ""]
    out += [f"## {x['tests']}", ""]
    for t in r["tests"]:
        mark = "✅" if t["passed"] else "❌"
        out.append(f"- {mark} **{t['category']}** · {t['title']} (+{t['points']} pts, {t['ms']} ms)")
        if not t["passed"]:
            out.append(f"  - {x['detail']}: {t['detail']}")
    failed = [t for t in r["tests"] if not t["passed"]]
    if failed:
        out += ["", f"## {x['failed']}", ""]
        for t in failed:
            out += [f"### ❌ {t['title']}", f"- **{x['why']}:** {t['fail_why']}", f"- **{x['how']}:** {t['fail_how']}", ""]
    else:
        out += ["", f"## {x['allok']}", x["next"], ""]
    return "\n".join(out)


def main():
    argv = sys.argv[1:]
    lang = "es"
    if "--lang" in argv:
        i = argv.index("--lang")
        lang = argv[i + 1] if i + 1 < len(argv) else "es"
        del argv[i:i + 2]
    args = [a for a in argv if not a.startswith("--")]
    if len(args) != 2:
        print(__doc__)
        sys.exit(2)
    if not shutil.which("javac") or not shutil.which("java"):
        print("ERROR: JDK not found (javac/java). Install JDK 21 or use Docker. / No hay JDK 21: instálalo o usa Docker.")
        sys.exit(3)
    report = grade(args[0], Path(args[1]), lang=lang)
    RUNS.mkdir(parents=True, exist_ok=True)
    with open(RUNS / "results.jsonl", "a") as f:
        f.write(json.dumps({k: report[k] for k in ("timestamp", "problem", "score", "max")}) + "\n")
    print(json.dumps(report, ensure_ascii=False, indent=2) if "--json" in sys.argv else to_markdown(report))


if __name__ == "__main__":
    main()
