"""APPLICATION: use cases. Orchestrate domain rules and ports; contain no HTTP, no file paths and no JVM details."""
from __future__ import annotations

import base64
import hashlib
import json
import logging
import tempfile
import threading
import time
from pathlib import Path

from ..domain import analytics, assessment, diagnostics
from ..domain import exam as rules
from ..domain import guide as aids
from ..domain import profile
from .errors import Forbidden, InvalidRequest, NotFound, Unprocessable
from .ports import FetchError, GenerationError

log = logging.getLogger("interview_lab")
PROFILE = "local"          # single-user edition; every history row already carries a profile id


def _num(x, lo: float, hi: float, default=None):
    """Untrusted client number -> clamped float, or `default` when it is not a number."""
    if isinstance(x, bool) or not isinstance(x, (int, float)):
        return default
    return max(lo, min(hi, float(x)))


def _txt(x, n: int) -> str:
    return str(x if x is not None else "")[:n]


GRACE_SECONDS = 15.0       # network/auto-submit slack after a section's deadline, before it is closed "as it was left"
MAX_SECTIONS = 30


RECENT_EXAMS = 10                                           # how many past simulations count as "recently seen"


def _clean_config(cfg: dict) -> dict:
    """Untrusted exam preferences -> the types the domain rules expect. Wrong types fall back to defaults, never to a 500."""
    text = lambda v, default="": v if isinstance(v, str) else default    # noqa: E731
    counts = cfg.get("counts") if isinstance(cfg.get("counts"), dict) else {}
    return {"seniority": text(cfg.get("seniority")), "language": text(cfg.get("language")).strip().lower()[:20] or "java",
            "version": cfg.get("version") if isinstance(cfg.get("version"), (int, str)) and not isinstance(cfg.get("version"), bool) else None,
            "modules": [m for m in cfg["modules"] if isinstance(m, str)], "pace": text(cfg.get("pace"), "standard") or "standard",
            "banks": [b for b in (cfg.get("banks") if isinstance(cfg.get("banks"), list) else []) if isinstance(b, str)][:50],
            "counts": {k: min(v, 200) for k, v in counts.items() if isinstance(k, str) and isinstance(v, int) and not isinstance(v, bool)},
            "title": text(cfg.get("title")), "avoid_recent": cfg.get("avoid_recent") is not False}


def _digest(code: str) -> str:
    return hashlib.sha1(code.encode("utf-8", "replace")).hexdigest()


def _clean_section(x: dict) -> dict:
    pct = _num(x.get("pct"), 0, 100, 0.0)
    return {"module": _txt(x.get("module"), 30), "title": _txt(x.get("title") or x.get("module"), 80), "pct": round(pct, 2),
            "correct": int(_num(x.get("correct"), 0, 100000, 0)), "total": int(_num(x.get("total"), 0, 100000, 0)),
            "used_min": _num(x.get("used"), 0, 10000), "allotted_min": _num(x.get("allotted"), 0, 10000)}


def _clean_missed(m: dict) -> dict:
    tags = [_txt(t, 40) for t in (m.get("tags") if isinstance(m.get("tags"), list) else [])[:6] if isinstance(t, str)]
    return {"section": _txt(m.get("section"), 80), "question": _txt(m.get("q") or m.get("question"), 400),
            "expected": _txt(m.get("expected"), 400), "explanation": _txt(m.get("explanation"), 600), "tags": tags}


# ------------------------------------------------------------------ profile analysis
class AnalysisService:
    """Use case: understand a CV or a job description. Nothing is stored."""

    def __init__(self, pdf=None):
        self.pdf = pdf                                       # optional PdfExtractor port (text from PDF files)

    def analyze(self, text=None, filename: str = "", data_b64=None) -> dict:
        try:
            if data_b64 is not None:
                raw = base64.b64decode(data_b64, validate=True)
                name = filename.lower()
                if name.endswith(".docx"):
                    text = profile.docx_text(raw)
                elif name.endswith((".txt", ".md")):
                    text = raw.decode("utf-8", "replace")
                elif name.endswith(".pdf"):
                    if not self.pdf:
                        raise InvalidRequest("PDF support is not enabled; paste the text instead")
                    try:
                        text = self.pdf.extract(raw)
                    except FetchError as e:
                        raise InvalidRequest(str(e)) from e
                else:
                    raise InvalidRequest("unsupported file: use .txt, .md, .docx or .pdf (PDF needs pdftotext), or paste the text")
        except InvalidRequest:
            raise
        except Exception as e:
            raise InvalidRequest("could not read the file") from e
        if not isinstance(text, str) or not text.strip():
            raise InvalidRequest("no text to analyze")
        return profile.analyze(text)


# ------------------------------------------------------------------ exams
class ExamService:
    def __init__(self, catalog, exams, attempts, history=None, problems=None, clock=time.time, grade_code=None, max_code=50_000):
        self.catalog, self.exams, self.history = catalog, exams, history
        self.attempts, self.problems = attempts, problems     # attempt state lives on the server: every exam call needs an attempt id
        self.grade_code, self.max_code = grade_code, max_code  # grade_code(problem id, code, lang) -> report: grades a draft when an assessment ends
        self.clock = clock                                    # the server's clock is the only one that counts; injectable for tests
        self._lock = threading.Lock()                         # serializes read-modify-write of attempt state

    def modules(self, lang: str, fetch_enabled: bool, ai_enabled: bool) -> dict:
        counts = self.catalog.counts()
        return {"modules": [{"id": m, "title": rules.pick(rules.TITLES[m], lang), "count": counts.get(m, 0)} for m in rules.MODULE_ORDER],
                "coming": [{"id": "ai", "title": "IA / LLMs"}], "fetch": fetch_enabled, "ai": ai_enabled}

    def _recent_keys(self) -> list:
        """What the last simulations already showed, newest first (the builders prefer problems that were not)."""
        return [{rules.item_key(ref) for s in e.get("sections", []) for ref in s.get("items", []) if isinstance(ref, dict) and "t" in ref} for e in self.exams.list()[:RECENT_EXAMS]]

    def plan_assessment(self, profile, tasks, minutes=None) -> dict:
        """What the builder shows before creating: the tiers, the default clock and the time allowance of each tier."""
        try:
            return assessment.plan(profile, tasks, minutes) | {"tier_minutes": [assessment.TIER_MINUTES[t] for t in (1, 2, 3, 4)]}
        except ValueError as e:
            raise InvalidRequest(str(e))

    def _create_assessment(self, cfg: dict, lang: str) -> dict:
        """The general coding assessment (spec 0006): one coding section of 1 to 6 tasks under one clock."""
        language = cfg.get("language").strip().lower() if isinstance(cfg.get("language"), str) and cfg["language"].strip() else "java"
        if language != "java":
            raise InvalidRequest("assessments are Java-only for now")
        pl = self.plan_assessment(cfg["profile"] if cfg.get("profile") is not None else "rising", cfg["tasks"] if cfg.get("tasks") is not None else 4, cfg.get("minutes"))   # a missing value is the default
        version = cfg.get("version")
        config = {"language": "java", "title": cfg.get("title") if isinstance(cfg.get("title"), str) else "",
                  "version": int(version) if isinstance(version, (int, str)) and not isinstance(version, bool) and str(version).isdigit() else None}
        try:
            exam = assessment.build_exam(pl, config, self.catalog.candidates(), seen=self._recent_keys(), lang=lang)
        except assessment.PoolTooSmall as e:
            level = {"jr": ("junior", "júnior"), "mid": ("mid-level", "de nivel medio"), "sr": ("senior", "sénior")}[e.level]
            text = {"es": f"Solo hay {e.have} problema(s) {level[1]} disponible(s) y esa evaluación necesita {e.need}: pide {e.have} o menos, o cambia la dificultad.",
                    "en": f"Only {e.have} {level[0]} problem(s) are available and that assessment needs {e.need}: ask for {e.have} or fewer, or change the difficulty."}
            raise Unprocessable("not enough problems for that assessment", {"notes": [{"module": "coding", "text": text["en" if lang == "en" else "es"]}], "available": e.have})
        self.exams.save(exam)
        return rules.public_exam(exam, self.catalog.resolve, lang)

    def create(self, cfg: dict, lang: str) -> dict:
        if cfg.get("template") == "assessment":
            return self._create_assessment(cfg, lang)
        if not isinstance(cfg.get("modules"), list) or not cfg["modules"]:
            raise InvalidRequest("choose at least one module")
        config = _clean_config(cfg)
        recent = self._recent_keys() if config["avoid_recent"] else []
        exam = rules.build(config, self.catalog.candidates(), seen=recent)
        if not exam["sections"]:
            raise Unprocessable("nothing to build with those filters",
                                {"notes": [{"module": n["module"], "text": rules.pick(n, lang)} for n in exam["notes"]]})
        self.exams.save(exam)
        return rules.public_exam(exam, self.catalog.resolve, lang)

    def _load(self, exam_id: str) -> dict:
        exam = self.exams.load(exam_id)
        if not exam:
            raise NotFound("exam not found")
        return exam

    def get_public(self, exam_id: str, lang: str) -> dict:
        return rules.public_exam(self._load(exam_id), self.catalog.resolve, lang)

    # ---- attempts: the server keeps what it graded, so the final result never depends on client-reported scores
    @staticmethod
    def _attempt(attempt) -> str:
        """The attempt id of an exam call. It is mandatory: without it the server could not keep the clock or grade anything itself."""
        if not rules.valid_attempt(attempt):
            raise InvalidRequest("a valid attempt id is required")
        return attempt

    def _state(self, exam_id: str, attempt: str) -> dict:
        state = self.attempts.load(exam_id, attempt) or {}
        for k, empty in (("sections", {}), ("code", {}), ("finished", None), ("started", {}), ("closed", {}), ("draft", {}),
                          ("code_draft", {}), ("code_last", {}), ("options", {}), ("integrity", None), ("submitted", None), ("done", {})):
            state.setdefault(k, empty)                       # section number -> value; older files may lack the timing parts
        return state

    @staticmethod
    def _deadline(exam: dict, state: dict, idx: int):
        """Server time at which the section ends, or None if it was never started."""
        start = state["started"].get(str(idx))
        return None if start is None else start + exam["sections"][idx]["minutes"] * 60

    def _open_section(self, exam: dict, state: dict, idx: int) -> float:
        """Deadline of a section that must be running (started, not closed, within the grace period); else InvalidRequest."""
        deadline = self._deadline(exam, state, idx)
        if str(idx) in state["closed"]:
            raise InvalidRequest("this section is already closed")
        if deadline is None:
            raise InvalidRequest("section not started")
        if self.clock() > deadline + GRACE_SECONDS:
            raise InvalidRequest("the time for this section is over")
        return deadline

    @staticmethod
    def _closing_time(state: dict, key: str, deadline: float, now: float) -> float:
        """When a section stops counting as work: when the person last completed it, else now; never after its deadline."""
        return min(state["done"].get(key, now), now, deadline)

    def complete_section(self, exam_id: str, idx, attempt) -> dict:
        """The person says they are done with a section (spec 0007). It is not closed: it stays editable until its time is over, the person
        closes it, or the simulation ends. Asking again just moves the moment of the last completion."""
        exam = self._load(exam_id)
        attempt = self._attempt(attempt)
        if not isinstance(idx, int) or isinstance(idx, bool) or not 0 <= idx < len(exam["sections"]):
            raise InvalidRequest("invalid request")
        if assessment.is_assessment(exam):
            raise InvalidRequest("an assessment is finished as a whole")
        with self._lock:
            state = self._state(exam["id"], attempt)
            if state["finished"]:
                raise InvalidRequest("this attempt is already finished")
            self._open_section(exam, state, idx)               # started, not closed and not out of time
            state["done"][str(idx)] = self.clock()
            self.attempts.save(exam["id"], attempt, state)
            return self._section_view(exam, state, idx)

    def progress(self, exam_id: str, attempt) -> dict:
        """The state of every section of an attempt, from the server's clock and what it holds (the menu of a simulation is built from this)."""
        exam = self._load(exam_id)
        attempt = self._attempt(attempt)
        with self._lock:
            state = self._state(exam["id"], attempt)
            return {"finished": bool(state["finished"]), "sections": [self._section_view(exam, state, i) for i in range(len(exam["sections"]))]}

    def _section_view(self, exam: dict, state: dict, idx: int) -> dict:
        """`new` (never opened), `open` (being worked on), `done` (completed, still editable) or `closed` (final: `reason` says whether the time ran out)."""
        section, key, now = exam["sections"][idx], str(idx), self.clock()
        out = {"section": idx, "minutes": section["minutes"], "state": "new", "remaining_ms": None, "used_min": self._used_minutes(exam, state, idx)}
        start = state["started"].get(key)
        if start is None:
            return out
        deadline = start + section["minutes"] * 60
        closed_at = state["closed"].get(key)
        if closed_at is not None or now >= deadline:
            out |= {"state": "closed", "remaining_ms": 0, "reason": "closed" if closed_at is not None and closed_at < deadline - 1 else "time"}
            if rules.is_code_section(section):                  # code is graded as it is submitted: the best of each exercise is already known
                res = rules.code_result(section, state["code"], self._points(section))
                out["pct"] = round(100 * res["score"] / res["max"]) if res["max"] else 0
            elif key in state["sections"]:
                rep = state["sections"][key]
                out["pct"] = round(100 * rep["score"] / rep["max"]) if rep.get("max") else 0
            return out                                          # a question section nobody graded yet has no `pct`: the page closes it
        out |= {"state": "done" if key in state["done"] else "open", "remaining_ms": max(0, int((deadline - now) * 1000))}
        return out

    def start_section(self, exam_id: str, idx, attempt, integrity=None) -> dict:
        """Starts the clock of a section (once: asking again after a reload returns the same deadline) and says how much time is left.
        `expired` means time is up (or the section was already closed): the caller must close it with /section."""
        exam = self._load(exam_id)
        attempt = self._attempt(attempt)
        if not isinstance(idx, int) or isinstance(idx, bool) or not 0 <= idx < len(exam["sections"]):
            raise InvalidRequest("invalid request")
        with self._lock:
            state = self._state(exam["id"], attempt)
            if state["finished"]:
                raise InvalidRequest("this attempt is already finished")
            now = self.clock()
            if str(idx) not in state["started"]:
                state["started"][str(idx)] = now
                if assessment.is_assessment(exam):             # chosen once, in the pre-screen: on unless the person turned it off
                    state["options"]["integrity"] = integrity is not False
                self.attempts.save(exam["id"], attempt, state)
            deadline = self._deadline(exam, state, idx)
            closed = str(idx) in state["closed"]
            out = {"section": idx, "minutes": exam["sections"][idx]["minutes"], "remaining_ms": max(0, int((deadline - now) * 1000)),
                   "expired": closed or now >= deadline, "closed": closed}
            if assessment.is_assessment(exam):
                out["integrity"] = bool(state["options"].get("integrity"))
            return out

    def save_answers(self, exam_id: str, idx, answers, attempt) -> dict:
        """Keeps the latest answers of a running section on the server: if the time runs out, the section is graded with them."""
        exam = self._load(exam_id)
        attempt = self._attempt(attempt)
        if not isinstance(idx, int) or isinstance(idx, bool) or not 0 <= idx < len(exam["sections"]) or not isinstance(answers, dict):
            raise InvalidRequest("invalid request")
        with self._lock:
            state = self._state(exam["id"], attempt)
            if state["finished"]:
                raise InvalidRequest("this attempt is already finished")
            self._open_section(exam, state, idx)
            state["draft"][str(idx)] = rules.clean_answers(exam["sections"][idx], answers)
            self.attempts.save(exam["id"], attempt, state)
        return {"saved": True}

    def save_code(self, exam_id: str, idx, problem, code, attempt) -> dict:
        """Keeps the latest code of one task of a running section on the server, so that whatever was written is graded when time ends."""
        exam = self._load(exam_id)
        attempt = self._attempt(attempt)
        if (not isinstance(idx, int) or isinstance(idx, bool) or not 0 <= idx < len(exam["sections"]) or not isinstance(problem, str)
                or not isinstance(code, str) or len(code) > self.max_code):
            raise InvalidRequest("invalid request")
        ref = next((r for r in exam["sections"][idx]["items"] if r.get("t") == "code" and r.get("id") == problem), None)
        if not ref:
            raise InvalidRequest("that exercise is not part of this section")
        with self._lock:
            state = self._state(exam["id"], attempt)
            if state["finished"]:
                raise InvalidRequest("this attempt is already finished")
            self._open_section(exam, state, idx)
            state["code_draft"][rules.item_key(ref)] = code
            self.attempts.save(exam["id"], attempt, state)
        return {"saved": True}

    def record_integrity(self, exam_id: str, attempt, counters) -> dict:
        """The informational counters of an assessment (tab switches, large pastes). Counters only grow; nothing the person wrote is stored here."""
        exam = self._load(exam_id)
        attempt = self._attempt(attempt)
        if not assessment.is_assessment(exam):
            raise InvalidRequest("only an assessment records this")
        with self._lock:
            state = self._state(exam["id"], attempt)
            if state["finished"] or not state["options"].get("integrity"):
                return {"saved": False}                        # switched off in the pre-screen (or over): nothing is recorded
            state["integrity"] = assessment.merge_integrity(state["integrity"], assessment.clean_integrity(counters))
            self.attempts.save(exam["id"], attempt, state)
        return {"saved": True}

    def _grade(self, exam: dict, idx: int, answers: dict, lang: str) -> dict:
        report = rules.grade_section(exam, idx, answers, self.catalog.resolve, lang)
        report["weak"] = rules.weak_tags(report["items"])
        return report

    def grade_section(self, exam_id: str, idx, answers, lang: str, attempt) -> dict:
        exam = self._load(exam_id)
        if not isinstance(idx, int) or isinstance(idx, bool) or not 0 <= idx < len(exam["sections"]) or not isinstance(answers, dict):
            raise InvalidRequest("invalid request")
        attempt = self._attempt(attempt)
        answers = rules.clean_answers(exam["sections"][idx], answers)      # what is graded is also stored: keep only what grading understands
        with self._lock:
            state = self._state(exam["id"], attempt)
            key = str(idx)
            if state["finished"]:
                raise InvalidRequest("this attempt is already finished")
            if key in state["sections"]:                     # graded once per section and attempt: asking again returns the first report
                return state["sections"][key]
            deadline = self._deadline(exam, state, idx)
            if deadline is None:
                raise InvalidRequest("section not started")
            now = self.clock()
            if now > deadline + GRACE_SECONDS:               # too late to trust what the browser says now: close the section as it was left
                answers = state["draft"].get(key, {})
            report = state["sections"][key] = self._grade(exam, idx, answers, lang) | {"answers": answers}   # the page shows exactly what was graded
            state["closed"][key] = self._closing_time(state, key, deadline, now)
            self.attempts.save(exam["id"], attempt, state)
            return report

    def code_target(self, exam_id, attempt, problem):
        """Checks a code submission that claims to belong to an exam attempt. Returns (exam id, attempt, item key, section index),
        or None when it is plain free practice (neither an exam nor an attempt is named). Naming only one of them is an error."""
        if exam_id is None and attempt is None:
            return None
        attempt = self._attempt(attempt)
        if not isinstance(exam_id, str):
            raise InvalidRequest("an attempt belongs to an exam")
        exam = self._load(exam_id)
        found = [(i, r) for i, s in enumerate(exam["sections"]) for r in s["items"] if r["t"] == "code" and r.get("id") == problem]
        if not found:
            raise InvalidRequest("that exercise is not part of this exam")
        with self._lock:
            state = self._state(exam["id"], attempt)
            if state["finished"]:
                raise InvalidRequest("this attempt is already finished")
            self._open_section(exam, state, found[0][0])      # the exercise's section must be running: no grading after time is up
        return exam["id"], attempt, rules.item_key(found[0][1]), found[0][0]

    @staticmethod
    def _keep_best(state: dict, key: str, report: dict) -> None:
        """Keeps the best graded score of an exercise, with the points it earned in each category."""
        prev = state["code"].get(key)
        if prev and report["score"] <= prev["score"]:
            return
        tests = report.get("tests") or []
        cats: dict = {}
        for t in tests:
            c = cats.setdefault(_txt(t.get("category"), 40), {"got": 0, "max": 0})
            pts = int(_num(t.get("points"), 0, 100000, 0))
            c["max"] += pts
            c["got"] += pts if t.get("passed") else 0
        state["code"][key] = {"score": int(report["score"]), "max": int(report["max"]), "passed": sum(1 for t in tests if t.get("passed")), "total": len(tests), "cats": cats}

    def record_code(self, target: tuple, report: dict, code=None) -> None:
        """Keeps the best graded score of each exercise of the attempt (and which code was the last one submitted)."""
        exam_id, attempt, key, idx = target
        with self._lock:
            state = self._state(exam_id, attempt)
            if state["finished"] or str(idx) in state["closed"]:
                return                                        # a grade that lands after its section was closed is not counted
            if isinstance(code, str):
                state["code_last"][key] = _digest(code)
            self._keep_best(state, key, report)
            self.attempts.save(exam_id, attempt, state)

    def _starter(self, pid: str) -> str:
        """The template the editor starts with ("" when the problem has none, or the problems are not known here)."""
        found = self.problems.public(pid, "en") if self.problems and hasattr(self.problems, "public") else None
        return (found or {}).get("starter") or ""

    def _grade_pending_drafts(self, exam: dict, attempt: str, lang: str) -> None:
        """Assessment: the code the person wrote and never submitted (or changed after its last submission) is graded once, from the drafts
        the server holds, and the task keeps the best of all its graded versions. The JVM runs outside the lock."""
        if not self.grade_code:
            return
        section = exam["sections"][0]
        with self._lock:
            state = self._state(exam["id"], attempt)
            if state["finished"]:
                return
            state["submitted"] = list(state["code"])           # what was really submitted: the bonus depends on it, not on the drafts graded now
            self.attempts.save(exam["id"], attempt, state)
            pending = [(ref, rules.item_key(ref), state["code_draft"][rules.item_key(ref)]) for ref in section["items"]
                       if rules.item_key(ref) in state["code_draft"] and _digest(state["code_draft"][rules.item_key(ref)]) != state["code_last"].get(rules.item_key(ref))]
        pending = [x for x in pending if x[2].strip() and not assessment.same_code(x[2], self._starter(x[0]["id"]))]   # the untouched template (or a blank editor) is no work: it earns nothing
        for ref, key, code in pending:
            try:
                report = self.grade_code(ref["id"], code, lang)
            except Exception:                                  # noqa: BLE001 - one task that cannot be graded must not lose the others
                log.exception("could not grade the saved code of %s", ref.get("id"))
                continue
            with self._lock:
                state = self._state(exam["id"], attempt)
                if state["finished"]:
                    return
                state["code_last"][key] = _digest(code)
                self._keep_best(state, key, report)
                self.attempts.save(exam["id"], attempt, state)

    def _assess(self, exam: dict, state: dict, lang: str, early) -> dict:
        """The result of an assessment from what the server holds: per task, the score, the categories, the time and the integrity counters."""
        section = exam["sections"][0]
        points = self._points(section)
        submitted = set(state["submitted"] if state["submitted"] is not None else state["code"])
        tasks, cats, passed, total = [], {}, 0, 0
        for ref in section["items"]:
            key, (available, n) = rules.item_key(ref), points.get(ref.get("id"), (0, 0))
            best = state["code"].get(key)
            earned = min(best["score"], available) if best else 0
            item = rules.public_item(exam["id"], ref, self.catalog.resolve(ref), lang)
            tasks.append({"id": ref.get("id"), "title": (item or {}).get("title", ref.get("id")), "tier": ref.get("tier", 3), "earned": earned, "available": available,
                          "passed": best["passed"] if best else 0, "total": n, "submitted": key in submitted})
            passed, total = passed + (best["passed"] if best else 0), total + n
            for name, c in (best or {}).get("cats", {}).items():
                a = cats.setdefault(name, {"got": 0, "max": 0})
                a["got"], a["max"] = a["got"] + c["got"], a["max"] + c["max"]
        now, deadline = self.clock(), self._deadline(exam, state, 0)
        left = max(0.0, (deadline - now) / 60) if deadline is not None else 0.0
        result = assessment.score(tasks, section["minutes"], left, bool(early) and deadline is not None and now < deadline)
        for t, r in zip(tasks, result["tasks"]):
            t["fraction"], t["weighted"] = r["fraction"], r["weighted"]
        cfg = exam["config"]
        on = bool(state["options"].get("integrity"))
        return {"score": result["score"], "max": assessment.SCALE, "base": result["base"], "bonus": result["bonus"], "bonus_eligible": result["bonus_eligible"], "weighted": result["weighted"],
                "pass_line": assessment.PASS_LINE, "profile": cfg.get("profile"), "tasks_count": cfg.get("tasks"), "tasks": tasks, "categories": cats, "passed": passed, "total": total,
                "minutes": section["minutes"], "used_min": self._used_minutes(exam, state, 0), "finished_early": result["bonus_eligible"] or (bool(early) and deadline is not None and now < deadline),
                "integrity_on": on, "integrity": state["integrity"] if on else None}

    def _points(self, section: dict) -> dict:
        """problem id -> (max points, number of tests), from the problem definitions."""
        out = {}
        for ref in section["items"]:
            meta = self.problems.meta(ref.get("id")) if self.problems else None
            tests = (meta or {}).get("tests") or []
            out[ref.get("id")] = (sum(t.get("points", 0) for t in tests), len(tests))
        return out

    def finish(self, exam_id: str, sections, attempt, lang: str = "es", early=None) -> dict:
        """The client only says WHICH sections it finished; scores, totals, missed questions and the time used
        come from what the server graded and timed. Finishing twice returns the stored result, so a retry is harmless."""
        exam = self._load(exam_id)
        attempt = self._attempt(attempt)
        n = len(exam["sections"])
        if (not isinstance(sections, list) or not 0 < len(sections) <= MAX_SECTIONS
                or not all(isinstance(x, dict) and isinstance(x.get("section"), int) and not isinstance(x["section"], bool) and 0 <= x["section"] < n for x in sections)
                or len({x["section"] for x in sections}) != len(sections)):
            raise InvalidRequest("invalid request")
        if assessment.is_assessment(exam):
            self._grade_pending_drafts(exam, attempt, lang)    # whatever was written and never submitted counts: graded first, outside the lock
        assessed = None
        with self._lock:
            state = self._state(exam["id"], attempt)
            if state["finished"]:
                return state["finished"]
            secs, missed, engaged = [], [], False             # engaged: at least one answer or one code submission in the whole simulation
            for x in sorted(sections, key=lambda x: x["section"]):
                section = exam["sections"][x["section"]]
                key, deadline = str(x["section"]), self._deadline(exam, state, x["section"])
                if deadline is not None and key not in state["closed"]:
                    state["closed"][key] = self._closing_time(state, key, deadline, self.clock())   # finishing closes any section still open (e.g. a code section)
                title = _txt(x.get("title"), 80) or rules.pick(section["title"], lang)
                if rules.is_code_section(section):
                    res = rules.code_result(section, state["code"], self._points(section))
                    engaged = engaged or any(rules.item_key(ref) in state["code"] for ref in section["items"])
                    if assessment.is_assessment(exam):          # the percentage of an assessment is its weighted fraction, so the history agrees with the score
                        assessed = self._assess(exam, state, lang, early)
                        res = {"score": round(assessed["weighted"] * 10000), "max": 10000, "correct": assessed["passed"], "total": assessed["total"]}
                else:                                        # never graded = nothing answered
                    report = state["sections"].get(str(x["section"])) or rules.grade_section(      # never closed: grade what the server holds
                        exam, x["section"], state["draft"].get(str(x["section"]), {}), self.catalog.resolve, lang)
                    res = {"score": report["score"], "max": report["max"], "correct": report["score"], "total": report["max"]}
                    given = report.get("answers") if isinstance(report.get("answers"), dict) else state["draft"].get(str(x["section"]), {})
                    engaged = engaged or any(v not in (None, "", [], {}) for v in given.values())
                    if deadline is not None:                      # a section never opened was never seen: its questions are not "missed" topics
                        missed += rules.missed_items(exam, x["section"], report, self.catalog.resolve, title, lang)
                pct = 100.0 * res["score"] / res["max"] if res["max"] else 0.0
                secs.append({"module": section["module"], "title": title, "score": round(pct), "max": 100, "pct": round(pct, 1),
                             "correct": res["correct"], "total": res["total"], "allotted": section["minutes"],
                             "used": self._used_minutes(exam, state, x["section"])})
            state["finished"] = self._store_run(exam, secs, missed, abandoned=not engaged, assessed=assessed)
            self.attempts.save(exam["id"], attempt, state)
            return state["finished"]

    def _used_minutes(self, exam: dict, state: dict, idx: int) -> float:
        """Time spent in a section by the server's clock: from its start to its close (or to now/the deadline if never closed)."""
        start = state["started"].get(str(idx))
        if start is None:
            return 0.0
        end = state["closed"].get(str(idx)) or self._closing_time(state, str(idx), start + exam["sections"][idx]["minutes"] * 60, self.clock())
        return round(max(0.0, end - start) / 60, 1)

    def _store_run(self, exam: dict, sections: list, missed, abandoned: bool = False, assessed=None) -> dict:
        now = time.strftime("%Y-%m-%d %H:%M:%S")
        rec = {"exam": exam["id"], "when": now, "score": sum(x["score"] for x in sections),
               "max": sum(x["max"] for x in sections),
               "sections": [{"module": str(x.get("module", ""))[:30], "score": x["score"], "max": x["max"]} for x in sections]}
        self.exams.record_result(rec)
        self._record_history(exam, now, sections, missed, abandoned, assessed)
        return rec | ({"assessment": assessed} if assessed else {})

    def _record_history(self, exam: dict, now: str, sections: list, missed, abandoned: bool = False, assessed=None) -> None:
        """Best effort: the long-term history must never break finishing an exam."""
        if not self.history:
            return
        try:
            secs = [_clean_section(x) for x in sections[:30]]
            cfg = exam.get("config") or {}
            self.history.record_run(PROFILE, {
                "exam_id": exam["id"], "finished_at": now, "title": exam.get("title"), "seniority": cfg.get("seniority"),
                "language": cfg.get("language"), "version": cfg.get("version"), "total_minutes": exam.get("total_minutes"),
                "overall_pct": round(sum(s["pct"] for s in secs) / len(secs), 2) if secs else 0.0,
                "used_minutes": round(sum(s["used_min"] or 0 for s in secs), 2), "sections": secs, "abandoned": abandoned,
                **({"scale_score": assessed["score"], "assessment": {k: assessed[k] for k in ("profile", "tasks_count", "minutes", "used_min", "bonus", "finished_early", "integrity_on", "integrity")}
                    | {"tiers": [t["tier"] for t in assessed["tasks"]]}} if assessed else {}),
                "missed": [_clean_missed(m) for m in (missed if isinstance(missed, list) else [])[:200] if isinstance(m, dict)]})
        except Exception:                                    # noqa: BLE001 - deliberate: log and move on
            log.exception("could not record exam history")

    def list(self) -> list:
        results = self.exams.last_results()
        rows = []
        for e in self.exams.list():
            r = results.get(e["id"])
            rows.append({"id": e["id"], "created": e["created"], "title": e.get("title", ""), "config": e["config"],
                         "total_minutes": e["total_minutes"],
                         "last": {"score": r["score"], "max": r["max"], "when": r["when"]} if r else None})
        return rows


# ------------------------------------------------------------------ memory bank
class BankService:
    """Use case: turn links and notes into a personal question bank. Generation strategy is injected (offline or AI)."""
    MAX_URLS = 5

    def __init__(self, banks, fetcher, generator, fallback, allow_fetch: bool):
        self.banks, self.fetcher, self.generator, self.fallback, self.allow_fetch = banks, fetcher, generator, fallback, allow_fetch

    def list(self) -> list:
        return [{"id": b["id"], "title": b["title"], "created": b["created"], "items": len(b["items"]),
                 "sources": [{"url": s.get("url", ""), "title": s.get("title", "")} for s in b["sources"]]} for b in self.banks.list()]

    def delete(self, bank_id: str) -> None:
        if not self.banks.delete(bank_id):
            raise NotFound("bank not found")

    def create(self, title: str, urls: list, notes: str) -> dict:
        if urls and not self.allow_fetch:
            raise Forbidden("fetching links is disabled (ILAB_ALLOW_FETCH=0)")
        if not urls and not notes.strip():
            raise InvalidRequest("add at least one link or some notes")
        texts, errors = [], []
        for u in urls[:self.MAX_URLS]:
            try:
                t, text, heads = self.fetcher.fetch_text(u)
                texts.append((u, t or u, text, heads))
            except FetchError as e:
                errors.append({"url": u, "error": str(e)})
        if notes.strip():
            body = notes[:200_000]
            texts.append(("", "notes", body, [ln.strip("# ").strip() for ln in body.splitlines() if ln.startswith("#")][:6]))
        sources, items, warnings = [], [], []
        for url, t, text, heads in texts:
            try:
                new = self.generator.generate(t, text, heads)
            except GenerationError as e:
                warnings.append(f"{self.generator.name}: {e}; used the offline generator")
                new = self.fallback.generate(t, text, heads)
            sources.append({"url": url, "title": t, "chars": len(text), "items": len(new)})
            items += new
        seen, unique = set(), []
        for it in items:
            if it["id"] not in seen:
                seen.add(it["id"])
                unique.append(it)
        if not unique:
            raise Unprocessable("could not build questions from that material", {"errors": errors})
        bank = {"id": "b-" + hashlib.sha1((title + str(time.time())).encode()).hexdigest()[:8], "title": (title or "Mi banco")[:80],
                "created": time.strftime("%Y-%m-%d %H:%M:%S"), "sources": sources, "items": unique, "generator": self.generator.name}
        self.banks.save(bank)
        return {"id": bank["id"], "title": bank["title"], "items": len(unique), "sources": sources, "errors": errors, "warnings": warnings,
                "generator": self.generator.name}


# ------------------------------------------------------------------ free practice
class PracticeService:
    """Use cases of the free-practice screen: list/get problems, grade code on the JVM, grade the output quiz."""

    def __init__(self, problems, grader, results, attempts_dir: Path, max_code: int, history=None, sql=None, guides=None):
        self.problems, self.grader, self.results, self.history = problems, grader, results, history
        self.sql = sql                                      # the SQL grader: runs queries for the Run button and describes the tables
        self.guides = guides                                # GuideService: what the page may offer to learn from (hints, theory, solution)
        self.attempts_dir, self.max_code, self._lock = Path(attempts_dir), max_code, threading.Lock()   # one grading at a time

    def list(self) -> list:
        return self.problems.list_summaries()

    def get(self, pid: str, lang: str) -> dict:
        p = self.problems.public(pid, lang)
        if not p:
            raise NotFound("not found")
        if p.get("language") == "sql" and self.sql:
            p["tables"] = self.sql.describe(pid)
        meta = self.problems.meta(pid) or {}
        if p.get("kind", "code") == "code":
            p["can_run"] = aids.can_run(meta)                # Java problems with a sample test get a Run button; SQL has its own
            if self.guides:
                p["aids"] = self.guides.aids(pid, meta, lang)
        return p

    def run_code(self, pid, code, lang: str, cases=None) -> dict:
        """The Run button for code. Nothing is stored and nothing counts.

        Problems that declare `io` run typed inputs: the examples of the statement, or `cases` the student wrote (one JSON literal per parameter,
        optionally with the output they expect). The others run their sample tests."""
        meta = self.problems.meta(pid) if isinstance(pid, str) else None
        if not meta or not aids.can_run(meta):
            raise InvalidRequest("this problem cannot be run")
        if not isinstance(code, str) or len(code) > self.max_code:
            raise InvalidRequest("invalid code")
        play = aids.can_play(meta)
        if cases is not None and not play:
            raise InvalidRequest("this problem does not take typed inputs")
        if play:
            try:
                typed = aids.clean_cases(cases if cases is not None else aids.default_cases(meta), meta)
            except ValueError as e:
                raise InvalidRequest(str(e))
        with self._lock, tempfile.TemporaryDirectory(prefix="ilab-run-") as tmp:      # same one-at-a-time rule as grading; the file is not kept
            path = Path(tmp) / ("run.json" if meta.get("files") else "run.java")
            path.write_text(code)
            if play:
                report = self.grader.play(pid, path, typed, lang)
            else:
                report = self.grader.grade(pid, path, lang, only=set(aids.sample_test_ids(meta)), capture=True)
                report = {"problem": pid, "lang": lang, "mode": "tests", "compile": report["compile"], "timestamp": report.get("timestamp", ""),
                          "results": [{"id": t["id"], "title": t["title"], "status": t.get("status", "passed" if t["passed"] else "failed"), "ms": t.get("ms", 0), "detail": t.get("detail", ""),
                                       "stdout": t.get("stdout", ""), "stdout_cut": t.get("stdout_cut", False), **({"mem_kb": t["mem_kb"]} if "mem_kb" in t else {}), **({"line": t["line"]} if "line" in t else {})} for t in report["tests"]]}
        report["compile"] = report["compile"] | {"errors": diagnostics.parse_javac(report["compile"].get("message", ""))}
        return report | {"run": True}

    def run_sql(self, pid, query) -> dict:
        """The Run button: the query on the visible data, nothing graded or stored."""
        meta = self.problems.meta(pid) if isinstance(pid, str) else None
        if not meta or meta.get("language") != "sql" or not isinstance(query, str) or not self.sql:
            raise InvalidRequest("invalid request")
        return self.sql.run(pid, query)

    def grade_dry(self, pid, code, lang: str) -> dict:
        """A Submit that is only an exercise of the editor (the practice task of an assessment): graded like any, kept nowhere."""
        meta = self.problems.meta(pid) if isinstance(pid, str) else None
        if (not meta or meta.get("kind", "code") != "code" or meta.get("language", "java") != "java" or meta.get("files") or meta.get("grader") == "rules"
                or not isinstance(code, str) or len(code) > self.max_code):
            raise InvalidRequest("invalid code")
        with self._lock, tempfile.TemporaryDirectory(prefix="ilab-dry-") as tmp:
            path = Path(tmp) / "dry.java"
            path.write_text(code)
            report = self.grader.grade(pid, path, lang)
        report.pop("solution", None)
        report["compile"] = report["compile"] | {"errors": diagnostics.parse_javac(report["compile"].get("message", ""))}
        return report

    def _kind(self, pid: str) -> str:
        m = self.problems.meta(pid)
        if not m:
            raise InvalidRequest("unknown problem")
        return m.get("kind", "code")

    def _log(self, report: dict, kind: str = "code") -> None:
        self.results.append({k: report[k] for k in ("timestamp", "problem", "score", "max")})
        if not self.history:
            return
        try:
            tests = report.get("tests")
            self.history.record_attempt(PROFILE, {"problem_id": report["problem"], "kind": kind, "attempted_at": report["timestamp"],
                                                  "score": report["score"], "max": report["max"],
                                                  "passed": sum(1 for t in tests if t.get("passed")) if tests is not None else report["score"],
                                                  "total": len(tests) if tests is not None else report["max"]})
        except Exception:                                    # noqa: BLE001
            log.exception("could not record attempt history")

    def grade_quiz(self, pid: str, answers, lang: str) -> dict:
        if self._kind(pid) != "quiz" or not isinstance(answers, dict):
            raise InvalidRequest("invalid request")
        results, right, qs = [], 0, self.problems.quiz_questions(pid)
        for q in qs:
            given = answers.get(q["id"], "")
            ok = rules.normalize(given) == rules.normalize(q["expected"])
            right += ok
            expl = q.get("explanation_en") if lang == "en" and q.get("explanation_en") else q["explanation"]
            results.append({"id": q["id"], "correct": ok, "given": given, "expected": q["expected"], "explanation": expl})
        report = {"problem": pid, "score": right, "max": len(qs), "results": results, "timestamp": time.strftime("%Y-%m-%d %H:%M:%S")}
        self._log(report, "quiz")
        return report

    def grade_code(self, pid: str, code, lang: str) -> dict:
        if self._kind(pid) != "code" or not isinstance(code, str) or len(code) > self.max_code:
            raise InvalidRequest("invalid code")
        folder = self.attempts_dir / pid
        folder.mkdir(parents=True, exist_ok=True)
        with self._lock:                                     # the file is written under the lock: two submissions never share a name
            stamp, n = time.strftime("%Y%m%d-%H%M%S"), 1
            meta = self.problems.meta(pid) or {}
            ext = ".sql" if meta.get("language") == "sql" else ".json" if meta.get("files") else ".txt" if meta.get("grader") == "rules" else ".java"
            path = folder / (stamp + ext)
            while path.exists():                             # same problem twice within one second
                n += 1
                path = folder / f"{stamp}-{n}{ext}"
            path.write_text(code)
            report = self.grader.grade(pid, path, lang)
        self._log(report)
        self._keep_summary(path, report)
        if isinstance(report.get("compile"), dict):
            report["compile"] = report["compile"] | {"errors": diagnostics.parse_javac(report["compile"].get("message", ""))}
        return report

    @staticmethod
    def _keep_summary(path: Path, report: dict) -> None:
        """What the grading said, beside the code (spec 0012): the exact result and time for the list of submissions. Older submissions have none."""
        try:
            tests = report.get("tests")
            summary = {"at": report.get("timestamp"), "score": report["score"], "max": report["max"],
                       "passed": sum(1 for t in tests if t.get("passed")) if tests is not None else report["score"],
                       "total": len(tests) if tests is not None else report["max"],
                       "compiled": bool((report.get("compile") or {}).get("ok", True)),
                       "ms": sum(int(t.get("ms") or 0) for t in tests) if tests else None}
            path.with_name(path.stem + ".report.json").write_text(json.dumps(summary))
        except Exception:                                    # noqa: BLE001: a summary is a convenience, never a reason to fail a grading
            log.exception("could not keep the summary of a submission")


# ------------------------------------------------------------------ learning aids
class GuideService:
    """Use cases of the learning aids: a problem's hints and solution, and the theory cards. Pure reading: nothing is stored here."""

    def __init__(self, problems, theory, submissions):
        self.problems, self.theory, self.submissions = problems, theory, submissions

    def _card_title(self, cid: str, lang: str) -> str:
        card = self.theory.get(cid)
        return aids.localized(card["title"], lang) if card else cid

    def aids(self, pid: str, meta: dict, lang: str) -> dict:
        """What a page may know before the student asks: how many hints exist, which cards apply, whether there is an explained solution (`editorial`). No text is revealed."""
        g = self.problems.guide(pid)
        cards = aids.concepts_for(meta, g, set(self.theory.ids()))
        return {"hints": len(g["hints"]) if g else 0, "editorial": bool(g and g["approach"]), "review": g["review"] if g else None,
                "concepts": [{"id": c, "title": self._card_title(c, lang)} for c in cards]}

    def hint(self, pid: str, n: int, lang: str) -> dict:
        g = self.problems.guide(pid) if isinstance(pid, str) else None
        if not g or not isinstance(n, int) or not 1 <= n <= len(g["hints"]):
            raise NotFound("not found")
        return {"n": n, "total": len(g["hints"]), "text": aids.localized(g["hints"][n - 1], lang)}

    def solution(self, pid: str, lang: str) -> dict:
        """The explained solution and the reference code. Locked until the person has a graded submission of the exercise (spec 0018, D2): *the solution
        unlocks after your first submission* is a rule of the application, not of one page, so that everything that talks to the app keeps it. An exercise
        with no explained solution is not found, before or after: there is nothing to lock."""
        g = self.problems.guide(pid) if isinstance(pid, str) else None
        if not g or not g["approach"]:
            raise NotFound("not found")
        if not self.submissions.has_submission(pid):
            raise Forbidden("locked", {"reason": "no_submission"})
        return {"approach": aids.localized(g["approach"], lang), "complexity": aids.localized(g["complexity"], lang), "files": self.problems.reference_files(pid), "review": g["review"]}

    def cards(self, lang: str) -> list:
        out = []
        for cid in self.theory.ids():
            card = self.theory.get(cid)
            if card:
                out.append({"id": cid, "title": aids.localized(card["title"], lang), "tldr": aids.localized(card["tldr"], lang), "review": card["review"]})
        return out

    def card(self, cid, lang: str) -> dict:
        if not isinstance(cid, str) or not aids.ID_RE.match(cid):
            raise InvalidRequest("invalid card id")
        card = self.theory.get(cid)
        if not card:
            raise NotFound("not found")
        known = set(self.theory.ids())
        using = []
        for s in self.problems.list_summaries():
            if s.get("kind", "code") == "code" and cid in aids.concepts_for({"tags": s.get("tags")}, self.problems.guide(s["id"]), known):
                using.append({"id": s["id"], "title": s["title"], "language": s.get("language", "java")})
        return aids.public_card(card, lang, using)


# ------------------------------------------------------------------ history and analytics
class HistoryService:
    """Use cases of the History screen: analytics over every finished exam and code attempt of the (local) profile."""

    def __init__(self, history):
        self.history = history

    def overview(self, exam_id=None) -> dict:
        """The whole dashboard, or, with `exam_id`, the same dashboard restricted to the finished runs of that one simulation
        (code attempts are not tied to a simulation, so they are left out of that view)."""
        runs, attempts = self.history.runs(PROFILE, with_details=True), self.history.attempts(PROFILE)
        if exam_id:
            runs, attempts = [r for r in runs if r["exam_id"] == exam_id], []
        return analytics.summarize(runs, attempts)

    def run(self, run_id) -> dict:
        r = self.history.run(PROFILE, run_id) if isinstance(run_id, int) else None
        if not r:
            raise NotFound("run not found")
        return r
