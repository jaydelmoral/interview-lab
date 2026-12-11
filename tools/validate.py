#!/usr/bin/env python3
"""Validate problems: structure, bilingual statements, content lint, and (optionally) run the reference solution.
Valida problemas: estructura, enunciados bilingües, lint de contenido y ejecución de la solución de referencia.

    python3 tools/validate.py                     # every built-in problem + your workspace problems
    python3 tools/validate.py my-problem-id       # just one
    python3 tools/validate.py --no-run            # skip the JVM (structure + lint only)

Exit code 1 if there is any ERROR. WARNINGS (brands, missing translation) do not fail the run.
"""
import json
import os
import re
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "grader"))
sys.path.insert(0, str(ROOT))
import grade as G  # noqa: E402
from interview_lab.domain import guide as aids  # noqa: E402

BRANDS = json.loads((ROOT / "tools" / "brands.json").read_text())
EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
PHONE = re.compile(r"(?<!\d)\+?\d[\d\s().-]{8,}\d(?!\d)")
REQUIRED = ["id", "title", "time_limit_min", "tags"]
CODE_REQUIRED = ["tests"]
TEST_KEYS = ["id", "category", "title", "points", "fail_why", "fail_how"]


def blocks(md: str):
    """Top-level blocks of a statement: code fences count as one block; the rest is split on blank lines."""
    out, cur, fence = [], [], False
    for line in md.splitlines():
        if line.startswith("```"):
            cur.append(line)
            if fence:
                out.append("\n".join(cur)); cur = []
            fence = not fence
            continue
        if fence:
            cur.append(line)
        elif line.strip() == "":
            if cur:
                out.append("\n".join(cur)); cur = []
        else:
            cur.append(line)
    if cur:
        out.append("\n".join(cur))
    return out


def lint_text(name, text, allow, problems):
    low = text.lower()
    for brand, sector in BRANDS["brands"].items():
        if brand in allow:
            continue
        if re.search(r"(?<![a-z0-9])" + re.escape(brand) + r"(?![a-z0-9])", low):
            problems.append(("WARN", f"{name}: mentions the brand '{brand}'. Use the sector instead -> {sector}"))
    for plat in BRANDS["platforms"]:
        if plat in allow:
            continue
        if plat in low:
            problems.append(("WARN", f"{name}: mentions the platform '{plat}'. Do not copy statements from other platforms; write your own wording."))
    if EMAIL.search(text):
        problems.append(("WARN", f"{name}: contains something that looks like an email address."))
    if "phone" not in allow and PHONE.search(text):          # `lint_allow: ["phone"]` for an exercise whose big numbers are data (an overflow example)
        problems.append(("WARN", f"{name}: contains something that looks like a phone number."))


def validate(pdir: Path, run: bool):
    issues = []
    err = lambda m: issues.append(("ERROR", m))  # noqa: E731
    try:
        meta = json.loads((pdir / "meta.json").read_text())
    except Exception as e:
        return [("ERROR", f"meta.json is not valid JSON: {e}")]
    for k in REQUIRED:
        if k not in meta:
            err(f"meta.json: missing '{k}'")
    if meta.get("id") != pdir.name:
        err(f"meta.json: id '{meta.get('id')}' must equal the folder name '{pdir.name}'")
    if not re.match(r"^[a-z0-9][a-z0-9-]{2,63}$", pdir.name):
        err("folder name must be 3-64 chars: lowercase letters, digits and hyphens")
    if not meta.get("license"):
        issues.append(("WARN", "meta.json: no 'license' (suggested: CC-BY-4.0 or the license you own for your content)"))
    allow = {a.lower() for a in meta.get("lint_allow", [])}

    # the `platform` label says where the idea was seen (spec 0017); it is not content copied from there, so it is not linted for platform names
    texts = {"meta.json": json.dumps({k: v for k, v in meta.items() if k != "platform"}, ensure_ascii=False, indent=2)}
    for f in ("problem.md", "problem.es.md", "starter.java", "Harness.java", "lesson.md", "lesson.es.md", "starter.sql", "solution.sql"):
        if (pdir / f).exists():
            texts[f] = (pdir / f).read_text()
    for f in (pdir / "reference").glob("*.java") if (pdir / "reference").is_dir() else []:
        texts["reference/" + f.name] = f.read_text()
    for name, text in texts.items():
        lint_text(f"{pdir.name}/{name}", text, allow, issues)

    if meta.get("kind") == "quiz":
        try:
            qs = json.loads((pdir / "quiz.json").read_text())
            for q in qs:
                for k in ("id", "topic", "code", "expected", "explanation"):
                    if k not in q:
                        err(f"quiz.json: question {q.get('id')} lacks '{k}'")
        except Exception as e:
            err(f"quiz.json invalid: {e}")
        return issues

    if meta.get("language") == "sql":
        return issues + validate_sql(pdir, meta, run and not issues_have_error(issues))
    if meta.get("grader") == "rules":
        return issues + validate_rules(pdir, meta, run and not issues_have_error(issues))
    for k in CODE_REQUIRED:
        if k not in meta:
            err(f"meta.json: missing '{k}'")
    multi = meta.get("files")
    for f in ("problem.md", "Harness.java") + (() if multi else ("starter.java",)):
        if not (pdir / f).exists():
            err(f"missing file {f}")
    if multi:
        for f in multi:
            if not (pdir / "files" / f["name"]).exists():
                err(f"missing files/{f['name']}")
            if f.get("editable") and not (pdir / "reference" / f["name"]).exists():
                err(f"missing reference/{f['name']} (your own correct version of the file to complete)")
        for t in meta.get("tests", []):
            if t.get("requires") and t["requires"] not in {x["id"] for x in meta["tests"]}:
                err(f"test '{t.get('id')}': requires an unknown test")
            if t.get("overlay") and not (pdir / t["overlay"]).is_dir():
                err(f"test '{t.get('id')}': overlay folder {t['overlay']} is missing")
    ref = sorted((pdir / "reference").glob("*.java")) if (pdir / "reference").is_dir() else []
    if not ref:
        err("missing reference/<Class>.java (your own correct solution, used to prove the tests are fair)")
    for t in meta.get("tests", []):
        for k in TEST_KEYS:
            if k not in t:
                err(f"test '{t.get('id')}': missing '{k}'")
        if "fail_why_en" not in t or "fail_how_en" not in t:
            issues.append(("WARN", f"test '{t.get('id')}': no fail_why_en/fail_how_en (English users will see the Spanish text)"))
    es = pdir / "problem.es.md"
    if not es.exists():
        issues.append(("WARN", "no problem.es.md: the 'translate to Spanish' help will be unavailable for this problem"))
    elif (pdir / "problem.md").exists():
        a, b = blocks((pdir / "problem.md").read_text()), blocks(es.read_text())
        if len(a) != len(b):
            issues.append(("WARN", f"problem.md has {len(a)} blocks and problem.es.md has {len(b)}: hover translation needs the same structure"))

    if run and not issues_have_error(issues) and ref:
        os.environ.setdefault("ILAB_HOME", str(Path(tempfile.gettempdir()) / "ilab-validate"))
        try:
            if multi:      # the reference and the starter are submissions too: JSON {file: text} (the starter is the files as given)
                tmpd = Path(tempfile.mkdtemp())
                ref_file, starter_file = tmpd / "ref.json", tmpd / "starter.json"
                ref_file.write_text(json.dumps({f["name"]: (pdir / "reference" / f["name"]).read_text() for f in multi if f.get("editable")}))
                starter_file.write_text("{}")
                ref = [ref_file]
            else:
                starter_file = pdir / "starter.java"
            rep = G.grade(pdir.name, ref[0], lang="en")
            if not rep["compile"]["ok"]:
                err("reference solution does not compile:\n" + rep["compile"]["message"])
            else:
                bad = [t for t in rep["tests"] if not t["passed"]]
                for t in bad:
                    err(f"reference solution fails test '{t['id']}': {t['detail']}")
            starter = G.grade(pdir.name, starter_file, lang="en")
            if starter["score"] == starter["max"]:
                err("the starter template already scores 100%: tests are too weak")
        except Exception as e:
            err(f"could not run the grader: {e}")
    return issues + validate_aids(pdir, meta, run and not issues_have_error(issues), ref)


def theory_ids():
    """Ids of the built-in theory cards (and the ones in your workspace)."""
    ids = set()
    for base in (ROOT / "bank" / "theory", G.HOME / "theory"):
        if base.is_dir():
            ids |= {f.stem for f in base.glob("*.json")}
    return ids


def validate_aids(pdir: Path, meta: dict, run: bool, ref):
    """What a student gets while practicing: the structured statement (`io`, `constraints`, `examples`) and the guide (hints, theory, solution)."""
    issues = []
    err = lambda m: issues.append(("ERROR", m))  # noqa: E731
    warn = lambda m: issues.append(("WARN", m))  # noqa: E731
    io = meta.get("io")
    if io is not None:
        params = io.get("params") if isinstance(io, dict) else None
        if not isinstance(io, dict) or not isinstance(io.get("method"), str) or not isinstance(params, list) or not params \
                or not all(isinstance(x, dict) and x.get("name") and x.get("type") for x in params) or not io.get("returns"):
            err("io: needs `method`, `returns` and a list of `params` with name and type")
        elif meta.get("files"):
            err("io: only for a single method of one class, not for a multi-file exercise")
        else:
            examples = meta.get("examples")
            if not isinstance(examples, list) or not examples:
                warn("io without examples: the student has nothing to run until they type an input")
            else:
                for i, e in enumerate(examples, 1):
                    if not (isinstance(e, dict) and isinstance(e.get("input"), list) and len(e["input"]) == len(params) and all(isinstance(x, str) for x in e["input"]) and isinstance(e.get("output"), str)):
                        err(f"examples[{i}]: needs one text per parameter in `input` and a text `output`")
                    elif not aids.localized(e.get("explanation"), "es") or not aids.localized(e.get("explanation"), "en"):
                        warn(f"examples[{i}]: no explanation in both languages")
            cs = meta.get("constraints")
            if not isinstance(cs, dict) or not cs.get("es") or not cs.get("en") or len(cs["es"]) != len(cs["en"]):
                warn("io without constraints in both languages (same number of items)")
            if run and ref and not issues_have_error(issues) and isinstance(examples, list):
                try:
                    rep = G.play(pdir.name, ref[0], aids.default_cases(meta), "en")
                    if not rep["compile"]["ok"]:
                        err("examples: the reference does not compile")
                    for i, r in enumerate(rep["results"], 1):
                        if r["status"] != "passed":
                            err(f"examples[{i}]: the reference gives {r.get('output')!r} (status {r['status']}{', ' + r['error'] if r.get('error') else ''}), the example says {r.get('expected')!r}")
                except Exception as e:
                    err(f"could not run the examples: {e}")
    elif not aids.sample_test_ids(meta):                      # a multi-file exercise has no `io` either: its Run is its sample tests (spec 0005, amendment 2)
        warn("no `io` and no sample test (`\"sample\": true` on a test, or a test with id 'example'): the Run button has nothing to run")
    gf = pdir / "guide.json"
    if gf.exists():
        try:
            guide = json.loads(gf.read_text())
        except Exception as e:
            return issues + [("ERROR", f"guide.json is not valid JSON: {e}")]
        for m in aids.guide_errors(guide, theory_ids()):
            err("guide.json: " + m)
        allow = {a.lower() for a in meta.get("lint_allow", [])}
        lint_text(f"{pdir.name}/guide.json", json.dumps({k: v for k, v in guide.items() if k != "review"}, ensure_ascii=False), allow, issues)   # not the review stamp: its date looks like a phone number
    elif meta.get("module") == "coding":
        warn("no guide.json: this problem has no hints, theory or explained solution yet")
    return issues


def validate_theory(run: bool):
    """The theory cards: structure, both languages, official sources, and an example that compiles and prints what the card says."""
    out = []
    for base in (ROOT / "bank" / "theory", G.HOME / "theory"):
        if not base.is_dir():
            continue
        for f in sorted(base.glob("*.json")):
            issues = []
            try:
                card = json.loads(f.read_text())
            except Exception as e:
                out.append((f.stem, [("ERROR", f"not valid JSON: {e}")]))
                continue
            issues += [("ERROR", m) for m in aids.card_errors(card, f.stem)]
            if isinstance(card, dict):                           # the words of the card, not its source links (docs.oracle.com is a source, not a brand mention) or its review stamp
                lint_text(f"theory/{f.name}", json.dumps({k: v for k, v in card.items() if k not in ("sources", "review") and not (k == "example")} | ({"example_code": card["example"].get("code", "")} if isinstance(card.get("example"), dict) else {}), ensure_ascii=False), set(), issues)
            ex = card.get("example") if isinstance(card, dict) else None
            if run and not issues_have_error(issues) and isinstance(ex, dict):
                d = Path(tempfile.mkdtemp(prefix="ilab-card-"))
                (d / "Demo.java").write_text(ex["code"] + "\n")
                c = G.subprocess.run(["javac", "-d", str(d), str(d / "Demo.java")], capture_output=True, text=True)
                if c.returncode != 0:
                    issues.append(("ERROR", "the example does not compile: " + c.stderr[:200]))
                else:
                    r = G.subprocess.run(["java", "-cp", str(d), "Demo"], capture_output=True, text=True, timeout=30)
                    if r.stdout.rstrip("\n") != ex["output"]:
                        issues.append(("ERROR", f"the example prints {r.stdout.rstrip(chr(10))!r} and the card says {ex['output']!r}"))
            out.append((f.stem, issues))
    return out


def validate_sql(pdir: Path, meta: dict, run: bool):
    """SQL exercises: files, a dataset with visible and hidden rows, tests that are fair (the reference passes, the starter and a hard-coded
    answer do not). ILAB_VALIDATE_ENGINE=mariadb runs the same checks on the MariaDB container instead of SQLite."""
    issues = []
    err = lambda m: issues.append(("ERROR", m))  # noqa: E731
    for f in ("problem.md", "problem.es.md", "lesson.md", "lesson.es.md", "starter.sql", "solution.sql"):
        if not (pdir / f).exists():
            err(f"missing file {f}")
    ds = ROOT / "sqlsets" / str(meta.get("dataset"))
    for f in ("schema.sql", "data.sql", "data_hidden.sql"):
        if not (ds / f).is_file():
            err(f"dataset '{meta.get('dataset')}': missing {f}")
    for t in meta.get("tests", []):
        for k in TEST_KEYS:
            if k not in t:
                err(f"test '{t.get('id')}': missing '{k}'")
    if {t.get("id") for t in meta.get("tests", [])} < {"sample", "hidden"}:
        err("an SQL exercise needs the tests 'sample' and 'hidden'")
    for a, b in (("problem.md", "problem.es.md"), ("lesson.md", "lesson.es.md")):
        if (pdir / a).exists() and (pdir / b).exists() and len(blocks((pdir / a).read_text())) != len(blocks((pdir / b).read_text())):
            issues.append(("WARN", f"{a} and {b} have a different number of blocks"))
    if issues_have_error(issues) or not run:
        return issues
    sys.path.insert(0, str(ROOT))
    from interview_lab.adapters.fs_problems import FsProblems
    from interview_lab.adapters.sql_engines import MariaDbEngine, SqliteEngine, SqlError
    from interview_lab.adapters.sql_grader import SqlGrader, SqlSets
    name = os.environ.get("ILAB_VALIDATE_ENGINE", "sqlite")
    engine = MariaDbEngine() if name == "mariadb" else SqliteEngine()
    if meta.get("engine", "sqlite") != "sqlite" and meta.get("engine") != name:
        return issues                                           # an exercise for another engine: not checked here
    grader = SqlGrader(FsProblems(ROOT, Path(tempfile.gettempdir()) / "ilab-validate"), SqlSets(ROOT, Path(tempfile.gettempdir()) / "ilab-validate"), {meta.get("engine", "sqlite"): engine})
    try:
        ref = grader.grade(pdir.name, pdir / "solution.sql", lang="en")
        for t in ref["tests"]:
            if not t["passed"]:
                err(f"reference solution fails test '{t['id']}': {t['detail']}")
        if grader.grade(pdir.name, pdir / "starter.sql", lang="en")["score"] == ref["max"]:
            err("the starter template already scores 100%: tests are too weak")
        seeds = lambda hidden: grader.sets.seeds(meta["dataset"], hidden)   # noqa: E731
        solution = (pdir / "solution.sql").read_text()
        vis, hid = engine.run(seeds(False), solution), engine.run(seeds(True), solution)
        if not vis["rows"] or not hid["rows"]:
            err("the reference returns no rows on the visible or on the hidden data: the exercise proves nothing")
        elif vis["rows"] == hid["rows"]:
            err("the reference returns the same rows on the visible and the hidden data: hard-coding would pass")
        else:
            literal = " UNION ALL ".join("SELECT " + ", ".join(("'" + str(v).replace("'", "''") + "'") if isinstance(v, str) else str(v) for v in r) for r in vis["rows"])
            tmp = Path(tempfile.mkdtemp()) / "hardcoded.sql"
            tmp.write_text(literal)
            hard = {t["id"]: t["passed"] for t in grader.grade(pdir.name, tmp, lang="en")["tests"]}
            if hard.get("hidden"):
                err("a query that hard-codes the visible answer passes the hidden test")
    except SqlError as e:
        err(f"the exercise could not be run: {e}")
    except Exception as e:                                      # noqa: BLE001
        err(f"could not run the SQL grader: {e}")
    return issues


def validate_rules(pdir: Path, meta: dict, run: bool):
    """'Fix the file' exercises: the reference file passes every rule, the starter does not, and every test names a known rule."""
    issues = []
    err = lambda m: issues.append(("ERROR", m))  # noqa: E731
    sys.path.insert(0, str(ROOT))
    from interview_lab.adapters.config_grader import ConfigGrader
    from interview_lab.adapters.fs_problems import FsProblems
    from interview_lab.domain import configfiles
    for f in ("problem.md", "problem.es.md", meta.get("starter_file", "starter"), meta.get("reference_file", "solution")):
        if not (pdir / f).exists():
            err(f"missing file {f}")
    for t in meta.get("tests", []):
        for k in TEST_KEYS:
            if k not in t:
                err(f"test '{t.get('id')}': missing '{k}'")
        rule = (meta.get("rules") or {}).get(t.get("id"))
        if not rule or rule.get("rule") not in configfiles.RULES:
            err(f"test '{t.get('id')}': no known rule")
    if meta.get("format") not in ("dockerfile", "yaml"):
        err("format must be 'dockerfile' or 'yaml'")
    if issues_have_error(issues) or not run:
        return issues
    grader = ConfigGrader(FsProblems(ROOT, Path(tempfile.gettempdir()) / "ilab-validate"))
    ref = grader.grade(pdir.name, pdir / meta["reference_file"], lang="en")
    for t in ref["tests"]:
        if not t["passed"]:
            err(f"reference solution fails test '{t['id']}': {t['detail']}")
    if not ref["compile"]["ok"]:
        err("reference solution cannot be read: " + ref["compile"]["message"])
    starter = grader.grade(pdir.name, pdir / meta["starter_file"], lang="en")
    if starter["score"] == starter["max"]:
        err("the starter file already scores 100%: the rules are too weak")
    if starter["score"] > starter["max"] * 0.5:
        issues.append(("WARN", "the starter already scores more than half"))
    return issues


def validate_paths(root=ROOT, home=None):
    """The preparation paths (spec 0014): the strict check of each file against the real exercises, and every built-in exercise on at least one path.
    `root` and `home` are the repository and the person's folder (the tests pass temporary ones)."""
    from interview_lab.adapters.fs_problems import FsProblems
    from interview_lab.domain import paths as rules
    home = G.HOME if home is None else Path(home)
    known = {p["id"]: p for p in FsProblems(root, home).list_summaries()}
    out, used = [], set()
    for base in (root / "bank" / "paths", home / "paths"):
        if not base.is_dir():
            continue
        for f in sorted(base.glob("*.json")):
            try:
                raw = json.loads(f.read_text(encoding="utf-8"))
            except Exception as e:
                out.append((f.stem, [("ERROR", f"not valid JSON: {e}")]))
                continue
            out.append((f.stem, [("ERROR", m) for m in rules.path_errors(raw, f.stem, known)]))
            if base == root / "bank" / "paths" and isinstance(raw, dict) and isinstance(raw.get("exercises"), list):
                used.update(x for x in raw["exercises"] if isinstance(x, str))
    orphans = sorted(i for i, p in known.items() if p["source"] == "builtin" and i not in used)
    if orphans:
        out.append(("(every built-in exercise)", [("ERROR", f"{len(orphans)} exercises are on no path, add them to one: " + ", ".join(orphans))]))
    return out


def issues_have_error(issues):
    return any(level == "ERROR" for level, _ in issues)


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    run = "--no-run" not in sys.argv
    if run and "--sql-only" not in sys.argv and not (G.shutil.which("javac") and G.shutil.which("java")):
        print("JDK 21 not found: running with --no-run")
        run = False
    dirs = []
    for base in G.PROBLEM_DIRS:
        if base.is_dir():
            dirs += [d for d in sorted(base.iterdir()) if (d / "meta.json").exists()]
    if "--sql-only" in sys.argv:                      # for the MariaDB job: only the SQL exercises
        dirs = [d for d in dirs if json.loads((d / "meta.json").read_text()).get("language") == "sql"]
    if args:
        dirs = [d for d in dirs if d.name in args]
        if not dirs:
            print("no matching problem")
            return 2
    errors = warns = 0
    for d in dirs:
        issues = validate(d, run)
        e = sum(1 for lv, _ in issues if lv == "ERROR")
        w = sum(1 for lv, _ in issues if lv == "WARN")
        errors += e; warns += w
        print(f"{'FAIL' if e else 'ok  '} {d.name}" + (f"  ({e} errors, {w} warnings)" if issues else ""))
        for lv, msg in issues:
            print(f"     {lv}: {msg}")
    if not args and "--sql-only" not in sys.argv:
        cards = validate_theory(run)
        for name, issues in cards:
            e = sum(1 for lv, _ in issues if lv == "ERROR")
            errors += e; warns += sum(1 for lv, _ in issues if lv == "WARN")
            print(f"{'FAIL' if e else 'ok  '} theory/{name}" + (f"  ({len(issues)} issues)" if issues else ""))
            for lv, msg in issues:
                print(f"     {lv}: {msg}")
        print(f"\n{len(cards)} theory cards")
        found = validate_paths()
        for name, issues in found:
            e = sum(1 for lv, _ in issues if lv == "ERROR")
            errors += e
            print(f"{'FAIL' if e else 'ok  '} paths/{name}" + (f"  ({len(issues)} issues)" if issues else ""))
            for lv, msg in issues:
                print(f"     {lv}: {msg}")
        print(f"\n{sum(1 for n, _ in found if not n.startswith('('))} paths")
    print(f"\n{len(dirs)} problems, {errors} errors, {warns} warnings")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
