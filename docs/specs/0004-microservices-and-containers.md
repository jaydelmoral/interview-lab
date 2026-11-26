# Spec 0004: Microservices project exercises and a Docker / Kubernetes module

- **Status:** Done, with the deviations listed below (2026-11-25)
- **Date:** 2026-11-25
- **Owner:** Javier Morales Barrera

## Context
The microservices module is only multiple choice. The owner wants exercises that feel like a real, unfinished project (complete the missing parts, write unit tests), and a new Docker / Kubernetes module with practical work and multiple choice on the most used commands and the key concepts of each level.

## Goals
1. Microservices: multi-file coding exercises on an incomplete mini project, including one about writing unit tests.
2. A new module `containers` ("Docker / Kubernetes") with multiple choice on commands and concepts by level, plus "fix the file" exercises graded by local rules.

## Non-goals
No real cluster and no running of the user's containers. No Spring or other external framework: the exercises are plain Java with the same architecture a real service has (ports and adapters), so they run on any machine with a JDK.

## Decisions
**Microservices project exercises**
- The editor gets file tabs (Monaco with several models). Given files are read-only, files to complete are editable; the grader compiles everything and runs hidden tests, one JVM per test, as the current Java grader does.
- First three exercises:
  1. *Orders service*: complete `OrderService` (validation, an idempotency key, the repository port) against provided interfaces.
  2. *Resilient client*: implement retry with exponential backoff and a circuit breaker state machine (closed, open, half-open) with an injected clock.
  3. *Write the unit tests*: given `PricingService`, write tests for it. Graded by **mutation**: the student's tests must pass on the correct implementation and fail on at least a stated share of deliberately broken variants.
- Test runner: hidden tests use a tiny assertion helper (about 40 lines, no dependency). The "write the tests" exercise uses JUnit 5 console, downloaded by the installer with a SHA-256 check like the other runtimes (EPL-2.0, not vendored). If that proves too heavy, the exercise uses the same helper and says so.
- Statements, class names and data are original and set in generic business sectors.

**Docker / Kubernetes module**
- Module id `containers`, added to the module list, titles (ES and EN), the landing and the form.
- Multiple choice, tagged `docker` or `k8s` and by level: *commands* ("which command lists stopped containers", "what does this `docker run` do", `kubectl get / describe / logs -f / exec / rollout undo / apply`, namespaces and contexts) and *concepts per level* (junior: image vs container, volumes, ports, layers; mid: multi-stage builds, networks, compose, requests and limits, probes, ConfigMap and Secret; senior: rollout strategies, HPA, affinity and taints, RBAC, network policies, PV/PVC, security contexts, supply-chain basics). First release: about 60 questions. Topics that overlap the CKA/CKAD questions of the certification pack are not duplicated here.
- "Fix the file" exercises: the student edits a Dockerfile, a compose file or a Kubernetes manifest. Grading is **local and static**: Dockerfile lines are parsed; YAML is read by a small purpose-built subset reader (the stdlib has no YAML, and the product stays stdlib-only), and each exercise lists rules as checks over the parsed structure (non-root user, pinned image tag instead of `latest`, readiness and liveness probes, resource limits, no secrets in plain environment variables, correct port mapping). First release: 4 exercises (2 Docker, 2 Kubernetes). Feedback names each failed rule.

## Acceptance criteria
1. *Given* the orders exercise, *when* I submit a correct solution, *then* all hidden tests pass; a solution that ignores the idempotency key fails the matching test.
2. *Given* the circuit-breaker exercise, *then* the tests control time through the injected clock and never sleep.
3. *Given* the unit-test exercise, *then* a student suite that checks nothing passes the correct code but kills no mutants and scores low; a thorough suite scores high.
4. *Given* a multi-file exercise, *then* each file shows in its own tab, given files cannot be edited and edits persist across tabs and reloads.
5. *Given* the `containers` module is selected, *then* the simulation mixes multiple choice and fix-the-file items, in the chosen section order.
6. *Given* a Kubernetes manifest with `latest` and no probes, *when* I submit it unchanged, *then* the feedback lists those failed rules; after fixing them it passes.
7. *Given* malformed YAML from the student, *then* the grader reports a clear parse error and never raises.
8. *Given* each exercise, *then* a reference solution passes and a wrong one fails (`tools/validate.py`); every multiple-choice question passes `--strict-quality` and names a source.

## Verification
Hidden tests and mutants validated on the JVM here; unit tests for the YAML subset reader (valid, invalid, edge cases); the owner tries one exercise of each kind in his browser.

## Security and content rules
Student code is compiled and run by the existing Java grader with its current limits (a new test covers the multi-file path: file names validated, no path traversal). Nothing is executed for the container exercises. Content is original, with official sources and the non-affiliation note; Docker and Kubernetes are trademarks of their owners.

## Open questions
None blocking (JUnit: decided against it for now, see below).

## Result (2026-11-25)
Branch `lote-4-microservicios-contenedores`. Decisions, recorded in [ADR-0026](../architecture/adr/0026-multi-file-exercises-mutation-grading-and-config-rules.md):
- **Own modules**, as with SQL: `microservices-lab` (3 multi-file exercises), `containers-lab` (4 "fix the file" exercises) and `containers` (multiple choice), instead of one mixed `containers` module, because a section is either exercises or questions.
- **No JUnit**: the exercises use the helper `Check`; "write the tests" is graded by mutation with seven one-line variants, and mutant points count only when the student's tests pass on the correct code (so a suite that always fails earns nothing). A JUnit exercise can follow.
- Multi-file editing: tabs, given files read-only, the submission is a JSON object of the editable files; the grader writes only the names the exercise lists.
- YAML subset reader written in `domain/configfiles.py` (no new dependency); rules: pinned images, non-root, probes, resources, plain secrets, published database ports, healthcheck dependency, restart policy, multi-stage builds.
- Content: 48 multiple-choice questions, **not ~60**: 12 free in `bank/questions/containers.json` (junior) and 36 in the private pack `packs/interview-lab-containers`; three questions were replaced because they overlapped the CKA/CKAD pack. All `draft`, none reviewed by a person.
- Verified here: 222+ tests, `tools/validate.py` (56 problems), `tools/validate_bank.py --strict-quality` for the new files, and the owner's Chrome (dark theme, 2560 px wide): the multi-file tabs (read-only file, editable file), the mutation exercise scoring 100/100 with all seven variants caught, and a Dockerfile exercise scoring 100/100.
- **Not verified:** the Kubernetes and Compose exercises in the browser (they use the same screen as the Dockerfile one and are covered by tests); the multi-file screen on a phone; the `ms-001` and `ms-002` exercises in a browser (covered by grader tests); JUnit-style exercises (not built).

## Resumen (ES)
Microservicios: ejercicios con varios archivos sobre un mini proyecto incompleto: completar un servicio de pedidos, un cliente con reintentos y circuit breaker, y uno donde tú escribes las pruebas unitarias (se califica con "mutantes": tus pruebas deben pasar con el código correcto y fallar con versiones rotas). Nuevo módulo Docker/Kubernetes: unas 60 preguntas de opción múltiple (comandos y conceptos por nivel) y 4 ejercicios de "arreglar el archivo" (Dockerfile, compose, YAML de Kubernetes) calificados con reglas locales, sin necesitar Docker ni clúster.
