# HTTP API

Internal API used by the pages. JSON in, JSON out. All `POST`/`DELETE` requests need `Content-Type: application/json` (for `POST`) and a same-origin `Origin` header (see [ADR-0008](architecture/adr/0008-same-origin-guard.md)).
`lang` (`es` | `en`) can be sent as a query parameter (GET) or in the body (POST); it localizes explanations and feedback.

Errors: `{"error": "message", ...details}` with status `400` invalid request, `403` forbidden origin/host or feature disabled, `404` not found, `413` too large, `415` wrong content type, `422` valid request that cannot be fulfilled, `500` unexpected.

## Pages and assets
| Method | Path | Notes |
|---|---|---|
| GET | `/`, `/practice`, `/exam?id=…` | HTML pages |
| GET | `/common.js`, `/common.css`, `/theme.js`, `/editor.js`, `/brand/<file>`, `/vendor/monaco/vs/...` (only if installed) | static assets |
| GET | `/api/brand` | name, tagline, logo files (replaceable white-label) |

## Catalog and analysis
| Method | Path | Body → Response |
|---|---|---|
| POST | `/api/analyze` | `{text}` or `{filename, data(base64)}` (`.txt`/`.md`/`.docx`, ≤ 4.5 MB) → `{language, version, seniority, years, modules[{id,score,hits}], coming[], language_counts}`. Nothing is stored. |
| GET | `/api/modules` | → `{modules[{id,title,count}], coming[], fetch, ai, generator}` |

## Exams
| Method | Path | Body → Response |
|---|---|---|
| POST | `/api/exams` | `{seniority: jr\|mid\|sr, language, version, modules[], pace: tight\|standard\|relaxed, banks[], counts{module:n}, title}` → public exam (no answers). `400` no modules; `422` nothing to build (with `notes`). With `template: "assessment"` it builds a **general coding assessment** ([ADR-0028](architecture/adr/0028-general-coding-assessment.md)) instead: `{template: "assessment", language: "java", tasks: 1..6 (default 4), profile: rising\|easy\|medium\|hard (default rising), minutes?: 15..180 (default: the sum of the tiers' allowances, 70 for the default), title?}` → an exam with one `coding` section whose items carry a `tier` (1 to 4) and `config {template, profile, tasks, tiers[], minutes}`. `400` for a bad `tasks`, `profile` or `minutes` or a language other than Java; `422` when a level has fewer problems than the tasks asked (`notes` says how many it can make). |
| GET | `/api/exams` | → list with config, total minutes and last result |
| GET | `/api/assessment/plan?tasks=&profile=&minutes=` | → `{profile, tasks, tiers[], default_minutes, minutes, tier_minutes[10, 15, 20, 25]}`: what the builder shows before creating (the numbers live in one place, `domain/assessment.py`). `400` when a value is out of range |
| GET | `/api/exams/{id}` | → public exam |
| GET | `/api/exams/{id}/progress?attempt=` | → `{finished, sections[{section, minutes, state: new\|open\|done\|closed, remaining_ms (null when never opened), used_min, reason? (closed: `time` or `closed`), pct? (closed, when known)}]}`: the state of every section of an attempt, from the server's clock ([ADR-0029](architecture/adr/0029-free-section-order-completed-and-closed-sections.md)). `done` is *completed but still open*; a closed question section nobody graded yet has no `pct`. An attempt the server has never seen has every section `new`. `400` without a valid attempt, `404` unknown exam |
| POST | `/api/exams/{id}/section` | `{section: index, answers{key: value}, attempt}` → `{score, max, items[{key, correct, expected, explanation, expected_index?, tags}], weak[]}`. `attempt` (32 hex chars) is mandatory (`400` without it). Each section is graded once per attempt: asking again returns the first report; `400` after the attempt is finished or if the section was not started. It is the call that **closes** a section (a completed one included, stamped at the moment it was completed). Late (after deadline + 15 s) it is graded with the last autosaved answers instead of the ones sent. Values: MCQ = displayed option index (or list), output = text, flashcard = `"know"`/`"dont"`. |
| POST | `/api/exams/{id}/start` | `{section: index, attempt}` → `{section, minutes, remaining_ms, expired, closed}` (plus `integrity: bool` for an assessment). Starts the section's server clock once (asking again returns the same deadline). For an assessment the body may carry `integrity: false` to switch the integrity counters off; the choice is fixed the first time the clock starts. `expired: true` means time is up or the section is already closed: close it with `/section`. `400` without a valid attempt. |
| POST | `/api/exams/{id}/complete` | `{section, attempt}` → the section's `{section, minutes, state: "done", remaining_ms, used_min}`. The person says they are done with a section: it is **not closed**, it stays editable (`answers`, `grade` and `start` keep working) until its time is over, it is closed with `/section` or the attempt is finished. Asking again moves the moment of the completion (the time used ends there). `400` if the section was not started, is closed or out of time (deadline + 15 s), the attempt is finished, the index is invalid or the exam is an assessment |
| POST | `/api/exams/{id}/answers` | `{section: index, answers, attempt}` → `{saved: true}`. Autosave of a running section; `400` if it was not started, is closed, or its time is over (deadline + 15 s). If time runs out, the section is graded with the last saved answers. |
| POST | `/api/exams/{id}/finish` | `{attempt, sections[{section: index, title?}], lang?}` → stored result `{exam, when, score, max, sections[], assessment?}`. For an assessment the body may carry `early: true` (the person pressed *Finish*; it counts only if the server's clock says there was time left) and the unsent drafts are graded once first; `assessment` is `{score, max: 600, base, bonus, bonus_eligible, weighted, pass_line: 360, profile, tasks_count, tasks[{id, title, tier, earned, available, passed, total, submitted, fraction, weighted}], categories{name: {got, max}}, passed, total, minutes, used_min, finished_early, integrity_on, integrity: {switches, away_ms, pastes, paste_chars, paste_max} \| null}`. `attempt` is mandatory (`400` without it). Scores, totals, missed questions and time used are computed from what the server graded and timed (client values are ignored), and finishing twice returns the stored result without recording another run; every opened section is closed as it was left (a completed one is graded from the saved answers) and a section never opened counts 0 % and adds nothing to the missed topics ([ADR-0021](architecture/adr/0021-server-side-exam-attempts.md)). |
| POST | `/api/exams/{id}/code` | `{section, problem, code (≤ 50 KB), attempt}` → `{saved: true}`. Autosave of one task of a running section (an assessment); `400` if the task is not in that section, the section was not started, is closed or its time is over (deadline + 15 s). At the end the draft is graded once if it was never submitted or changed after its last submission (a draft equal to the starter template, or blank, is not graded) and the task keeps the best of all its graded versions |
| POST | `/api/exams/{id}/events` | `{attempt, counters {switches, away_ms, pastes, paste_chars, paste_max}}` → `{saved: bool}`. The integrity counters of an assessment: whole numbers, clamped, anything else dropped, and they only grow (a late message never lowers them). `{saved: false}` when the person switched them off or the attempt is over. No text is ever sent or stored. `400` for an exam that is not an assessment |

Public item shapes: `code {key,type,id,title,minutes}`, `output {key,type,topic,code}`, `mcq {key,type,q,options[],multi}`, `flash {key,type,q,a}`.

## Memory banks
| Method | Path | Body → Response |
|---|---|---|
| GET | `/api/banks` | → `[{id,title,created,items,sources[]}]` |
| POST | `/api/banks` | `{title, urls[] (≤5), notes}` → `{id, title, items, sources[], errors[], warnings[], generator}`. `403` if fetching disabled; `422` if nothing could be built. |
| DELETE | `/api/banks/{id}` | → `{deleted}` |

## Free practice
| Method | Path | Body → Response |
|---|---|---|
| GET | `/api/problems` | → list of problems and the quiz (`id`, `title`, `module`, `level`, `difficulty`, `kind`, `language`, `tags`, ...) |
| GET | `/api/problems/{id}` | → statement (EN and ES), starter code, test names; or quiz questions. SQL exercises add `language: "sql"`, `lesson`/`lesson_es` and `tables` (name, columns and sample rows of their dataset); code problems also carry `difficulty` (`easy|medium|hard`, from `difficulty` or the level), `languages`, `constraints[]`, `examples[{input[], output, explanation}]`, `io {method, returns, params[{name, type, desc}], desc, unordered}` when the problem is one method, `can_run`, and `aids {hints, editorial, review, concepts[{id, title}]}` (how many hints exist and which theory cards apply: no text is revealed); multi-file exercises add `files` (`name`, `editable`, `content`) and their `/api/grade` `code` is a JSON object `{file name: text}` of the editable files; "fix the file" exercises have `language` `dockerfile` or `yaml` |
| POST | `/api/sql/run` | `{problem, query}` → the query on the **visible** data of an SQL exercise, nothing graded or stored: `{ok: true, columns, rows (≤ 200), truncated, ms}` or `{ok: false, error}`; `400` if the problem is not an SQL exercise. Only `SELECT` runs (see ADR-0025) |
| POST | `/api/run` | `{problem, code, cases?}` → the **Run** button: `{mode: "cases"\|"tests", compile {ok, message, errors[{file, line, message}]}, results[{id, title, status, ms, mem_kb?, input[], expected, output, stdout, stdout_cut, error?, error_kind? (`input` or `exception`), line? (the student's line where the code threw), trace?[{line, text}] (up to 12 frames of the exception; `line` is set for the student's own frames), detail?}], run: true}`. `cases` is `[{input: [one JSON literal per parameter], expected?: literal}]` (1 to 8, each text ≤ 2000 characters); without `cases` the statement's examples run. `status` is `passed`, `failed`, `timeout`, `error`, `not_run` or `ran` (no expected output, so no verdict). Problems without `io` run their sample tests (`mode: "tests"`). Nothing is stored. `400` if the problem has nothing to run, the code is too long or a case is malformed |
| GET | `/api/problems/{id}/hints/{n}` | → `{n, total, text}`, one hint at a time (`404` outside `1..total` or without a guide) |
| GET | `/api/problems/{id}/solution` | → `{approach, complexity, files[{name, code}], review}` (`404` without an explained solution) |
| GET | `/api/theory` | → `[{id, title, tldr, review}]` |
| GET | `/api/theory/{id}` | → a theory card with `when`, `body`, `example {code, output, note}`, `complexity`, `traps`, `sources` and `problems[{id, title, language}]` that use it (`404` unknown, `400` malformed id) |
| POST | `/api/grade` | `{problem, code (≤ 50 KB), exam?, attempt?, dry?}` (`dry: true` is the practice task of an assessment: graded like any submission but kept nowhere, so it takes no exam and no attempt (`400` if it names one) and works for single-file Java problems; free practice sends neither; for an exam both are required and the best score of the exercise is kept for that attempt; `400` if only one is sent, or if the exercise is not in the exam, its section is not running, or its time is over) → report `{score, max, compile {ok, message, errors[{file, line, message}]}, tests[{id,title,category,points,passed,status,ms,mem_kb?,detail,fail_why,fail_how}]}` (`status`: `passed`, `failed`, `timeout`, `error` (the code threw), `not_run`; the program's own output is never returned here) |
| POST | `/api/quiz` | `{problem, answers{id: text}}` → `{score, max, results[]}` |
| POST | `/api/assist` | `{op, language: "java", files[{name: "Name.java", text}], file, offset}` → code assist for the editor (spec 0008). `op` is `complete` (the suggestions at `offset`, a position in UTF-16 units), `signature` (the overloads of the call being typed) or `hover` (what is under `offset`). Answers: `complete` → `{available, items[{label, kind (method, field, constant, variable, parameter, class, interface, enum, record), sig?, ret?, rank, ovl?, args?}], inCode?}` (`inCode: false`: the cursor is in a comment or a string; overloads of one method are one item, `ovl` counts the others, `args` says whether any takes arguments; `ret` is the type, or the package of a class); `signature` → `{available, signatures[{name, params[], ret}], active, param}`; `hover` → `{available, hover?: {text, from?, start, end}}`. `available: false` means the service is off (`ILAB_ASSIST=0`, or no JDK): the page stops asking. `skipped` (`busy`, `timeout`, `crash`, `resting`, `unavailable`, `error`) means it could not answer this time and the editor carries on as before. Only Java is served; at most 8 files of 50 KB each (and the usual 100 KB body: `413` above it); `400` for another language, a bad file name, an offset outside the text or a file that was not sent. The text is analysed by the JDK's own compiler in a helper process and never compiled to disk, loaded or run; nothing is stored or logged |

## Runtimes / Entornos instalados
| Method | Path | Description |
|---|---|---|
| GET | `/api/runtimes` | Read-only list of languages/tools detected on this machine (`id`, `installed`, `version`, `grader`, `install_hint`). The web app cannot install anything; use `python3 install.py` at setup time (ADR-0019). |

## History and analytics / Historial
| Method | Path | Description |
|---|---|---|
| GET | `/history` | History page (dashboard) |
| GET | `/api/history` | Aggregated analytics for the local profile: `kpis` (`abandoned`: simulations finished without sending anything, listed in `recent` with `abandoned: true` but left out of every average, best mark, trend and weak topic), `trend`, `modules` (weakest first), `weak_tags`, `code`, `recent` |
| GET | `/api/history/runs/{id}` | One finished exam with its sections and missed questions |
