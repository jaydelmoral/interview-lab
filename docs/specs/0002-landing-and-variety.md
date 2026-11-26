# Spec 0002: Landing layout and question variety

- **Status:** Done (2026-11-25)
- **Date:** 2026-11-25
- **Owner:** Javier Morales Barrera

## Context
Two problems. The landing sections ("How it is evaluated", "Why Interview Lab", "How it works", "Start now") do not share one rhythm, "Why Interview Lab" leaves large empty areas, and the page scrolls too much. And simulations repeat questions: `build()` ranks candidates by distance to the requested seniority and only shuffles *ties*, so the same exact-level items always win, and nothing remembers what was already shown. The bank itself is also small where it matters: 14 coding exercises and 20 output-quiz questions.

## Goals
1. Symmetric, compact landing sections, with less total scrolling.
2. Far fewer repeated items across consecutive simulations, until the bank is exhausted.
3. More coding exercises, including the three the owner supplied.

## Non-goals
No change to the Collaboration isotype animation, the palette (blue and gold, no pink) or the Outfit headings. No new libraries.

## Decisions
**Landing**
- One vertical rhythm for every section (`--section-y`), headings centred with the same max width, cards in equal-height grids (3 → 2 → 1 columns).
- "Why Interview Lab" becomes a compact grid of equal cards, with no blank column.
- "How it works" becomes a single horizontal strip of numbered steps (stacked on phones).
- Order: hero → How it works → How it is evaluated → Why Interview Lab → Start now.
- Target: total page height at 1440×900 at least 25 % lower than today (baseline measured first and written here).

**Variety**
- *Recently seen* = items of the profile's last 10 simulations, read from the stored exam definitions (no new storage). Retaking the same simulation does not count as new exposure.
- Ranking per module: unseen first; inside that, level tiers (exact level weight 1.0, ±1 level 0.5, ±2 levels 0.2) sampled with the exam seed; if fewer unseen items than needed, fill with the least recently seen.
- A checkbox in the create form, **Avoid recent questions** (on by default), turns the memory off.
- The seed rule is kept: an exam stays reproducible because its definition is stored.

**New coding exercises** (original statements, names and data; checked on the JVM with a reference solution that passes and a wrong solution that fails; none copied from another platform)
- *Stream filter, leading digit* — from a list of integers, keep the numbers whose first digit is 1.
- *Stream filter, even numbers* — keep the even numbers, order preserved.
- *Singleton Printer* — a class `Printer` with `getInstance()` and `print(String)`: one instance even under concurrent access, the string reaches standard output. Hidden tests: same reference from 100 threads, no public constructor, output captured.
- Seven more, spread over levels and topics (collections, strings, concurrency basics, design patterns), so that the pool for each seniority has at least 10.

## Acceptance criteria
1. *Given* 1440×900, *then* the four sections share padding and heading alignment, no card row has an empty column, and page height is ≥ 25 % lower than the baseline.
2. *Given* 390 px width, *then* there is no horizontal scroll and cards stack in one column.
3. *Given* a pool of 40 questions in a module and 8 asked, *when* 5 simulations are built one after another, *then* at least 90 % of the first 40 slots are different questions.
4. *Given* fewer unseen items than needed, *then* the simulation still fills its section, using the least recently seen items.
5. *Given* the same exam id and the same seen-set, *then* `build()` returns the same sections.
6. *Given* the option is off, *then* behaviour equals today's ranking.
7. *Given* the three supplied exercises, *then* each has a reference solution passing all hidden tests and at least one wrong solution failing.

## Verification
Python tests for 3–6 (fake clock, fake exam store); `tools/validate.py` for 7; the owner checks the landing in a real browser (light, dark, 1440 and 390 px); I measure page height before and after in Chrome.

## Security and content rules
Exercises are original wording; the validator keeps warning about brand and platform names. Premium content is untouched.

## Open questions
None blocking.

## Result (2026-11-25)
Branch `lote-2-variedad`; 162 tests pass; `tools/validate.py`: 25 problems, 0 errors, 0 warnings (every new reference solution passes, every starter fails; the Printer thread test also catches an unsynchronized lazy singleton in 8 of 8 runs).
- **Variety:** implemented as specified (last 10 simulations, unseen first, least recently seen to fill, level weights 1.0 / 0.5 / 0.2, `avoid_recent` switch and form checkbox). Criteria 3-6 are covered by `tests/test_lote2.py`; the old ranking tests now run with the switch off.
- **Exercises:** 015-024 added (coding exercises: 14 → 24; by level: jr 8, mid 11, sr 5).
- **Landing**, measured in the owner's Chrome (viewport 2560x1233; the 1440x900 resize did not change the reported viewport): page height 10,516 px → 7,677 px (-27 %). Changes: "How it works" moved right after the hero; one spacing variable for all sections; centred headings; "Why" became a 2x2 grid of equal cards (2,553 → 1,207 px) and lost its side list; the sample report shows its first rows only; the optional "extra material" card is folded; the list of simulations scrolls inside its card. Checked in light and dark themes, no horizontal scroll, no console errors. Not yet seen at 390 px (rules exist, nobody has seen them) nor with the scroll animation on a real phone.

## Resumen (ES)
Landing: mismo ritmo en todas las secciones, sin huecos en "Por qué Interview Lab", "Cómo funciona" en una sola franja y al menos 25 % menos scroll. Variedad: el simulacro evita lo que ya viste en tus últimos 10 simulacros (se puede apagar) y deja de elegir siempre las mismas preguntas del nivel exacto. Y se agregan 10 ejercicios de código nuevos, incluidos tus dos de Streams y el Singleton "Printer", redactados con enunciados y datos propios.
