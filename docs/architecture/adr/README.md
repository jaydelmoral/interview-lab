# Architecture Decision Records

An ADR captures one significant decision: its context, the decision, and the consequences. ADRs are numbered and immutable once accepted; a later ADR can *supersede* an earlier one.
Un ADR documenta una decisión significativa: contexto, decisión y consecuencias. Son inmutables una vez aceptados; uno nuevo puede reemplazar a uno anterior.

| # | Decision | Status |
|---|---|---|
| 0001 | [Record architecture decisions](0001-record-architecture-decisions.md) | Accepted |
| 0002 | [Local-first, single process, standard library only](0002-local-first-single-process.md) | Accepted |
| 0003 | [Hexagonal (ports and adapters) layering](0003-hexagonal-layering.md) | Accepted |
| 0004 | [Grade code in a JVM subprocess; harden with a container](0004-jvm-subprocess-grading-and-container-hardening.md) | Accepted |
| 0005 | [Content as data: folders, JSON, bilingual Markdown](0005-content-model.md) | Accepted |
| 0006 | [Offline, heuristic analysis of CVs and job descriptions](0006-offline-profile-analysis.md) | Accepted |
| 0007 | [An exam is a reproducible definition of references; answers stay on the server](0007-exam-as-reproducible-definition.md) | Accepted |
| 0008 | [Same-origin guard instead of authentication](0008-same-origin-guard.md) | Accepted |
| 0009 | [SSRF-safe link fetching for the personal bank](0009-ssrf-safe-link-fetching.md) | Accepted |
| 0010 | [JSON files for persistence](0010-json-files-for-persistence.md) | Accepted |
| 0011 | [Optional AI question generator behind a port, with the user's own key](0011-optional-ai-generator-port.md) | Accepted |
| 0012 | [Licensing: Apache-2.0 code, CC BY 4.0 content, reserved brand](0012-content-licensing-and-brand-policy.md) | Partly superseded by 0024 |
| 0013 | [Vanilla HTML/JS front end without a build step](0013-no-build-step-frontend.md) | Accepted |
| 0014 | [Section timers run in the browser](0014-client-side-section-timers.md) | Accepted |
| 0015 | [Design system with light/dark themes and one results dashboard](0015-ui-design-system-and-results-dashboard.md) | Accepted |
| 0016 | [No external contributions until a CLA; premium content in separate private repos](0016-contribution-policy-and-premium-content-separation.md) | Accepted |
| 0017 | [SQLite history and analytics, per profile](0017-sqlite-history-and-analytics.md) | Accepted |
| 0018 | [Content packs; mandatory sources and review status per question](0018-content-packs-and-question-provenance.md) | Accepted |
| 0019 | [Runtime registry, setup-time installer, optional local AI and PDF](0019-runtime-registry-installer-and-local-ai.md) | Accepted |
| 0020 | [Optional Monaco editor, pinned and hash-verified](0020-optional-monaco-editor-pinned-install.md) | Accepted |
| 0021 | [Server-side state per exam attempt](0021-server-side-exam-attempts.md) | Accepted |
| 0022 | [Isotype animated with the scroll, without libraries](0022-scroll-driven-isotype-without-libraries.md) | Accepted |
| 0023 | [Heading typeface hosted in the app; gold as the colour of action](0023-hosted-heading-typeface-and-gold-action-colour.md) | Accepted |
| 0024 | [AGPL-3.0 for the code, with a separate commercial licence](0024-agpl-with-commercial-licence.md) | Accepted |
| 0025 | [SQL practice: engines behind one interface, grading on visible and hidden data](0025-sql-practice-engines-and-hidden-data.md) | Accepted |
| 0026 | [Multi-file exercises, mutation grading and rule-based grading of configuration files](0026-multi-file-exercises-mutation-grading-and-config-rules.md) | Accepted |
| 0027 | [Practice workspace: Run on typed inputs, learning aids as authored content, abandoned runs](0027-practice-workspace-run-and-learning-aids.md) | Accepted |
| 0028 | [General coding assessment: one clock, autosaved drafts graded at the end, an original 0 to 600 score, informational integrity counters](0028-general-coding-assessment.md) | Accepted |
| 0029 | [Free section order: completed is not closed, each section's clock is a window, answers wait for the close](0029-free-section-order-completed-and-closed-sections.md) | Accepted |
| 0030 | [Code assist on the JDK's own compiler, in a helper process that only analyses; on by default](0030-code-assist-on-the-jdks-own-compiler.md) | Accepted |
| 0031 | [Live compiler errors and automatic imports, from the same helper](0031-live-errors-and-imports-from-the-same-helper.md) | Accepted |
| 0032 | [Browser tests with Playwright, optional locally and required in CI](0032-browser-tests-with-playwright.md) | Accepted |
| 0033 | [Releases are tags, published by CI: the image on GitHub Container Registry, the notes from the changelog](0033-releases-are-tags-published-by-ci.md) | Accepted |
| 0034 | ["My submissions" is read back from what the app already keeps, with a summary beside each new one](0034-my-submissions-from-what-the-app-already-keeps.md) | Accepted |
| 0035 | [The catalog joins two reads in the browser and keeps its view in the address](0035-the-catalog-joins-two-reads-in-the-browser-and-keeps-its-view-in-the-address.md) | Accepted |
| 0036 | [Preparation paths are content, served as data and joined with the progress in the browser](0036-preparation-paths-are-content-joined-with-the-progress-in-the-browser.md) | Accepted |
| 0037 | [Today's challenge is computed from the history as it was when the day began, and nothing is stored](0037-todays-challenge-is-computed-from-the-history-at-the-start-of-the-day.md) | Accepted |
| 0038 | [The review gathers what the history already stores, and the exercises are not listed twice](0038-the-review-gathers-what-the-history-already-stores.md) | Accepted |
| 0039 | [The lists say the difficulty with a traffic light, in one order, and the platform of an idea is a label](0039-the-lists-say-the-difficulty-with-a-traffic-light-and-the-platform-as-a-label.md) | Accepted |
| 0040 | [A read-only MCP server on the app's own API, and the explained solution locked on the server](0040-a-read-only-mcp-server-on-the-apps-own-api-and-a-solution-lock-on-the-server.md) | Accepted |
| 0041 | [The MCP package is released from tags of its own, with trusted publishing and an approval gate](0041-the-mcp-package-is-released-from-tags-of-its-own-with-trusted-publishing-and-an-approval-gate.md) | Accepted |
| 0042 | [The Claude Code plugin lives in this repository and is generated from the server's prompts](0042-the-claude-code-plugin-lives-in-this-repository-and-is-generated-from-the-servers-prompts.md) | Accepted |
| 0043 | [The trainer is an instruction the learner copies, because a page cannot open the assistant's panel](0043-the-trainer-is-an-instruction-the-learner-copies-because-a-page-cannot-open-the-assistants-panel.md) | Accepted |

## Template

```markdown
# ADR-NNNN: Title
- **Status:** Proposed | Accepted | Superseded by ADR-XXXX
- **Date:** YYYY-MM-DD
- **Deciders:** names

## Context
What forces are at play?

## Decision
What we will do.

## Consequences
**Positive** ... **Negative / trade-offs** ...

## Alternatives considered

## Resumen (ES)
Una o dos frases.
```
