# Spec 0021: A new exercise, *Raffle Ticket Rules*: write lambdas and return them from methods

- **Status:** Requested by the owner on 2026-12-15 (chat, with a screenshot of a Java 8 challenge about lambda expressions on a coding-practice platform and his own solution: *"por ahora ando estudiando, de favor agrega este ejercicio de hacker rank a la pila de ejercicios"*). The written spec has not been reviewed by him; the defaults in *Open questions* are mine. Built and checked in a real browser (Chromium) on 2026-12-15.
- **Date:** 2026-12-15
- **Owner:** Javier Morales Barrera

## Context
The *Streams and lambdas* path has exercises that **use** a lambda (a filter, a comparator, a collector), but none where the student **writes** the lambda and **returns** it from a method, which is the first thing a Java 8 lambda challenge asks and the way a functional interface is explained. The owner is studying for interviews and met one such challenge: three methods that return a lambda for a functional interface (odd, prime, palindrome). He asked for it to be added to the pile of exercises.

## Goals
1. **One new exercise**, *Raffle Ticket Rules* (easy, 20 min), with the same format as the others: a statement in both languages, a signature, three graded hints, an approach, a reference solution, hidden tests by category and a sample test for the *Run* button, labelled with the platform where the idea was met.
2. **It is the first exercise of the *Streams and lambdas* path**, because writing a lambda comes before filtering with one.

## Non-goals
Reproducing the platform's statement, its template or its tests; the locked program that reads lines and prints words (the grader calls the methods directly, as in every other exercise); a theory card about lambdas; any change to another exercise (only the summary of the path now says *write lambdas of your own*); recording the owner's own solution in his history (that is his data, and nobody asked).

## Decisions
**The idea is the owner's, the wording is ours.** The content guidelines allow the idea of a task and forbid its statement, its examples and its tests, even translated; ADR-0039 and spec 0017 settled that an exercise written for this app may carry the platform in a `platform` label and nowhere else. So the exercise has its own setting (a community raffle that sorts ticket numbers with rules), its own names (`TicketRule`, `accepts`, `oddRule`, `primeRule`, `palindromeRule`), and its own examples and numbers (none of the original's). The platform's name is in `meta.json` only; dropping it is one line.

**The three rules are the point, not the program around them.** The original has a locked block that reads codes and prints words; here the hidden tests call `Solution.oddRule().accepts(n)` and the like, as every other exercise calls its methods.

**The interface is given in the template** (as in the original and as the `Sale` record of *Revenue by Region*), so the student writes and returns lambdas instead of declaring an interface. The guide mentions that the JDK has `IntPredicate`, with the same shape.

**The behaviour that the original leaves open is written in the statement**, because a hidden test may only ask for what the statement says: `0` and negative even numbers are even and `-3` is odd; nothing below `2` is prime; no negative number is a palindrome; a rule keeps no state; tickets reach `Integer.MAX_VALUE` and a rule must answer at once there.

**Seven hidden tests**, one per kind of mistake: `small` (the statement's examples and a repeated question; it is the sample test of *Run*), `odd_edges` (negatives, zero, the limits of `int`; the remainder is `-1`, not `1`), `prime_edges` (0, 1, 2, squares of primes, products of two primes), `palindrome_edges` (one digit, trailing zeros, a first and last digit that match, negatives), `bulk` (the three rules on whole ranges, against counts that were computed apart: 1000 odd numbers from -999 to 1000, 17 984 primes below 200 000, 1 199 palindromes from 0 to 199 999), `large` (primes and composites near `Integer.MAX_VALUE`, where `i * i` in `int` overflows and a loop to `n` or `n / 2` does not end in time) and `lambda` (a static check, `->` or `::`: a lambda or a method reference, not an anonymous class).

**The exercise is first on the path.** A path never goes down in difficulty; this one is easy, like the three that follow it.

## Acceptance criteria
1. `GET /api/problems` lists it as easy, 20 minutes, coding, Java, with the platform *HackerRank*, and with its statement in both languages.
2. Its reference solution passes the seven hidden tests (200 of 200); its template fails all seven, and the message of the first six says that a method returns `null`.
3. Each plausible mistake in *Verification* fails the test written for it, and four other correct ways of writing the three rules (the owner's own style among them) still score 200 of 200: the tests do not ask for one way of writing them.
4. The platform's name is in the label and in no text of the exercise, and none of the original's identifiers is used.
5. It is the first exercise of *Streams and lambdas*; the path is still a ramp, every built-in exercise is on a path, and `tools/validate.py` shows no error and no warning.
6. *Run* has a sample test that is the statement's examples, never a hidden edge case.
7. Nothing else breaks: every earlier test passes.

## Verification
- **Python:** the facts of the exercise, its files, the three hints in both languages, the categories of its tests, the single sample test, the label and the absence of the platform's name and of the original's identifiers in its texts, and its place on the path.
- **`tools/validate.py`:** compiles the reference solution and runs it against the hidden tests; the paths check.
- **The expectations of the hidden tests are checked apart from the reference:** every `askAll(...)` line of the harness and the three counts of `bulk` are evaluated with a few lines of Python of their own, so the tests and the reference cannot share a mistake (93 expectations, 0 wrong).
- **Mutation check of the hidden tests:** 22 wrong solutions (the remainder compared with 1 or with 0, an inverted rule, no guard below 2, 1 as a prime, `<` instead of `<=`, a loop to `n`, a loop to `n / 2`, `int` overflow, only the first primes tried, 2 rejected, the sign ignored in the prime and in the palindrome, only the first and the last digit compared, `==` on texts, trailing zeros dropped, an off-by-one loop, negatives accepted, a method that returns `null`, anonymous classes, a rule that goes wrong from the 41st question) and five correct ones (the owner's style, bit trick with method references and an arithmetic palindrome in `long`, the palindrome reversed in `int`, `Math.sqrt` as the bound, `BigInteger.isProbablePrime`).
- **The whole suite and the browser suite** (the catalog and the paths read the exercises from the server).

## Security and content rules
No new input, no new execution: the exercise runs in the same sandboxed JVM as every other. The statement, the examples, the names and the numbers are written for this app, in both languages; the owner and Claude are the authors (CC BY 4.0, like the rest). The platform's name is a label of where the idea was met, not content from there; the guidelines say so, and they warn about naming platforms and about proprietary tests (see *Open questions*).

## Result (2026-12-15)
Built as written.
- **Content:** `problems/029-raffle-ticket-rules` (statement in both languages, signature, a template that gives the interface, three hints, approach, complexity, a reference solution and seven hidden tests worth 200 points; `small` is the sample of *Run*), first in `bank/paths/streams-and-lambdas.json`, whose summary now starts with *write lambdas of your own*. `tools/validate.py`: 61 exercises, 11 paths, no errors and no warnings.
- **The expectations were checked apart from the reference:** the 93 values of the harness and its three counts, evaluated with a few lines of Python of their own: none wrong.
- **Mutation check of the hidden tests:** 22 wrong solutions and five correct ones, through the real grader. All 22 wrong ones fail, and fail the test written for them; the five correct ones (the owner's style, a bit trick with a method reference and an arithmetic palindrome in `long`, the palindrome reversed in `int`, `Math.sqrt` as the bound, `BigInteger.isProbablePrime`) score 200 of 200. One of my first mutants (a palindrome that lets the numbers from -9 to -1 through its guard) was equivalent to the reference, because `Integer.toString(-121)` is `-121`, which is never its own reverse; it was replaced by a real mistake (a single digit is not a palindrome). Two facts the check showed: a loop to `n / 2` is caught only by the time limit of `large`, which is why that test asks for five large primes (a loop that long takes several seconds for one of them here, and more than the limit for five on any machine); and reversing the digits in an `int` overflows but still answers right for every `int` (no non-palindrome is its own reverse modulo 2³²), so the exercise does not ask for a `long` there.
- **Tests:** 19 more in the Python suite (820 in all; 21 classes skipped without a browser), 3 more in the browser (116 in all). Three older tests pinned what the exercise changes and now say it: the number of Java practice exercises (29 → 30), the exercises that name a platform (the four of spec 0017 and this one), and, in the browser, the legend of the others (*Original*).
- **Mutation check of those tests:** 31 deliberate breakages of the exercise's files and of its path (the label, the level, the minutes, a test renamed, the sample mark, the lambda rule twice, an empty message, the licence and the origin, the platform's name in each of the five texts, a method renamed in the statement, the interface forgotten in the Spanish statement, the original's interface name, its sample number and its locked program, the harness calling another method, a signature that forgets a method, a reference without its interface, a hint deleted, the review status, the exercise second on the path and off it, each summary, and three edits of the reference and the harness that the Java tests must notice). Three survived the first time, and each was a gap in my tests, not in the exercise: a name was checked to appear *somewhere* in a statement, not in the specification that says what the method accepts or in the code block that shows the interface, and a broken harness was only visible to the Java tests. The checks were tightened and all 31 are detected. The files were restored byte for byte (checked by hash).
- **Looked at, in a real browser (Chromium):** the practice page in Spanish and in English with the statement, the template and the label of the list (*[🟢 Fácil] Raffle Ticket Rules · 20 min - HackerRank*); a Run on the template (it says that a method returns `null`), a Run on the reference (the sample test passes and nothing is recorded) and a Submit (*Accepted 200/200*, seven tests, recorded).

## Open questions
Defaults of mine, easy to change:
1. **The label says *HackerRank*.** The guidelines warn about naming a platform in an exercise, and whether to publish a label that says where an idea came from is the owner's call; on 2026-12-10 he chose to publish the labels of the four exercises of spec 0017 as they were, and this one follows that decision. It is one line in `meta.json`.
2. **The summary of the path now starts with *Write lambdas of your own*.** It is the only existing text that changed.
3. **No theory card about lambdas yet.** There is none in the bank, and the guide's approach says what a lambda and a functional interface are for; a card is a piece of work of its own.

## Resumen (ES)
Esta entrega agrega **un ejercicio nuevo**, *Reglas para boletos de rifa* (fácil, 20 min), basado en el reto de Java 8 sobre expresiones lambda que viste en HackerRank: tres métodos que **devuelven una lambda** (impar, primo, palíndromo) para una interfaz funcional. Está escrito con otras palabras, otro escenario (una rifa comunitaria), otros nombres y otros números, como pide la guía de contenido; el nombre de la plataforma solo aparece como etiqueta en el listado (`- HackerRank`) y se quita con una línea de `meta.json`. Tiene enunciado en español e inglés, tres pistas, solución de referencia y siete pruebas ocultas (ejemplos, impares con negativos, primos con 0, 1, 2 y cuadrados, palíndromos con ceros y negativos, un recorrido de rangos completos, números cerca de `Integer.MAX_VALUE` y que se usen lambdas). Es el **primero** de la ruta *Streams y lambdas*. Se comprobó con 22 soluciones equivocadas (todas detectadas) y 5 correctas de estilos distintos (todas pasan).
