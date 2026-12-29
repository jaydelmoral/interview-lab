# User guide / Guía de uso

> **EN** — What Interview Lab is for, and how to use it step by step.
> **ES** — Para qué sirve Interview Lab y cómo usarlo paso a paso.

## What is it for? / ¿Para qué sirve?

**EN** — Interviews fail for predictable reasons: no IDE, time pressure, forgotten edge cases, unfamiliar question styles, and reading the statement too fast.
Interview Lab lets you rehearse exactly that. You describe the role (paste a job description or your CV), choose seniority, language and modules, and the app builds a **timed exam, section by section**, from a bank of coding exercises (hidden tests), output questions, and multiple-choice questions on SQL, QA (TDD/BDD), microservices, DevOps, architecture, security and Unix. At the end you get a report with the topics to reinforce.

**ES** — Las entrevistas fallan por razones previsibles: sin IDE, con prisa, casos borde olvidados, formatos de pregunta nuevos y leer el enunciado demasiado rápido.
Interview Lab te deja ensayar justo eso. Describes el puesto (pegas la vacante o tu CV), eliges seniority, lenguaje y módulos, y la app arma un **examen con temporizador por sección** con ejercicios de código (pruebas ocultas), preguntas de salida y preguntas de opción múltiple de SQL, QA (TDD/BDD), microservicios, DevOps, arquitectura, seguridad y Unix. Al final recibes un reporte con los temas por reforzar.

![Landing page](img/landing.jpg)

## 1. Create a simulation / Crear un simulacro

1. **Paste or upload** the job description or your CV (`.txt`, `.md`, `.docx`; for PDF copy and paste the text). Press **Analyze**. It runs locally; nothing is stored or sent.
2. **Check the detected values** (seniority, language and version, modules). They are only suggestions: change anything.
3. Pick a **pace** (tight −20 %, standard, relaxed +25 %) and, optionally, a name.
4. *(Optional)* **My bank**: paste up to 5 links or your own notes. They become multiple-choice questions and flashcards stored only in your workspace. Tick the banks you want to include.
5. Press **Create simulation**. You can retake any past simulation from *My simulations*.

Notes: coding exercises and "predict the output" are **Java-only** for now (Python and other languages get the conceptual modules). The AI module is marked *coming soon*.

### General coding assessment / Evaluación general de código
A different way to practise, like the assessments companies send: **a few coding tasks of rising difficulty under one clock**, with a score from 0 to 600.

1. On the home page, in the **General coding assessment** card, choose the **number of tasks** (1 to 6, default 4) and the **difficulty** (*rising*, the default, or all easy, medium or hard). The **clock adjusts by itself**: 4 rising tasks are 70 minutes, 2 medium tasks 40, 3 hard tasks 75. You can type your own time (15 to 180 minutes). Press **Create assessment**.
2. A **pre-screen** shows the rules, the duration, the language and what is recorded. You can **try the editor with a practice task**: a random one of the difficulty you pick (and a button for another one), with no clock; it does not count and nothing of it is saved. The clock starts only when you press **Start**.
3. During the assessment you can **move freely between the tasks**; each tab shows whether you have not opened it, are working on it, or have submitted it (with its best partial score). Your code is saved on its own every few seconds. *Run* tries your own inputs; *Submit* runs the hidden tests and the **best submission of each task counts**. There are no hints, theory or solution. A notice appears at **10 and at 5 minutes left**, once each.
4. When the time ends, or when you press **Finish assessment**, the last code you wrote in each task that you never submitted (or changed after submitting) is graded once, and each task keeps its best version. A task you only opened and left as the template earns nothing.
5. The **report** shows your score out of 600 with the profile and the number of tasks, the breakdown by task and by category, the time and the bonus, what to reinforce, and the integrity counters. *How your score is calculated* explains the formula: **it is Interview Lab's own** (CodeSignal and other providers do not publish theirs). In short: each task weighs its level (1 to 4); `base = 570 × Σ(weight × fraction) ÷ Σ(weights)`; up to 30 bonus points for finishing early *with a submission in every task*; 360 (60 %) is the pass line. The score is relative to the profile you chose, so compare like with like.

**Integrity information** is **on by default** and you can turn it off in the pre-screen. It only counts how many times the page lost focus (and for how long) and how many times you pasted 200 characters or more. **No text is stored**, nothing leaves your computer, and it never changes your score: it is shown in the report so you can see how you worked. In the history the assessment appears as *Assessment 482/600 · 4 tasks, rising*.

## 2. Take the exam / Resolver el examen

- The first screen is a **section menu**: every section with its state (*not started*, *in progress*, *completed*, *closed*) and the minutes it has. **Start with the one you prefer**, whatever order you chose when creating the simulation, and when you finish a section you come back to this menu to pick the next one. *← Section menu* in the top bar takes you back at any moment.
- Each **section has its own timer**: coding = each exercise's own limit; questions = 1.5 min each (1 min for output questions). It starts the first time you open the section and **keeps running** until its minutes are over, even while you work in another section; the menu shows the minutes left.
- **Coding sections:** read the statement, write code (with the optional editor you get suggestions for Java, see *Code assist* below; `Tab` inserts spaces), press **Submit and grade**. You see which hidden tests failed, why, and how to improve; you can resubmit. The best score per exercise counts.
- **Question sections:** answer and press **Finish section**: the section is marked **✓ Completed** and you go back to the menu. It is **not closed**: while it still has time you can press **Review and edit** to double-check your answers and change them. The right answers are **not shown yet**, so you can still edit: press **Close and see answers** (it cannot be undone) when you want to see them, or wait: they appear when the section's time ends and in the final report.
- **Finish simulation** (any time, with a confirmation) closes every section you opened as you left it, counts a section you **never opened as 0 %**, and shows the final report. When every section is closed (by time or by you) the simulation is over by itself: the menu offers the final report and the run is stored in your history.
- **Flashcards** (from your bank): reveal the answer, then rate yourself *I knew it / I did not*.
- If a section's time ends, it is closed and graded as you left it (the menu shows *Time is up*). The clock is kept by the server: reloading, leaving the section or reopening the page does not give extra time, and if the time ran out while the page was closed the section is closed as you left it.
- You can close or reload the page and **resume** where you were: the menu shows the same states and minutes left, and your marked answers and coding scores are kept. A closed section stays closed. The run is stored in your history when you finish the simulation, even if you never open the final report. If saving to the history fails, the report shows a notice with a **Retry saving** button. A simulation left half-done by an older version of the page still opens: its finished sections show as closed. One left half-done by a version older than 2026-11-10 cannot be resumed: it starts over.

![Exam with hover translation](img/exam-hover-translation.jpg)

### Spanish help for English statements / Ayuda en español
Statements are in English like real interviews, but misreading them is a common cause of failure.
- **🌐 Convertir al español para mayor ayuda** shows the whole statement in Spanish (and back).
- **Traducir al pasar el cursor** keeps the English text and shows the Spanish paragraph in a pop-up when you hover (tap on touch screens).

## 3. Read your report / Leer el reporte

![Final report](img/final-report.jpg)

The report is a dashboard (the landing page shows an *illustrative example* of it before you start, so you know how you will be scored):

- **Overall result**: the mean of the section scores. Each section is 0–100 %; **60 % or more passes**, 80 % or more is *solid*.
- **KPIs**: sections passed, time used versus allotted, correct answers (hidden tests for code, questions for the rest).
- **Per-section bars** with the 60 % line, **time per section**, and a **radar profile** by module.
- **Opportunity areas**, ordered by priority: sections under 60 %, code categories under 80 % (problem solving, reliability, language knowledge) and the topics of the questions you missed.
- **Questions to review**: each missed question with the right answer and the explanation.
- **Save as PDF** prints the dashboard in a light, ink-friendly style.

![Dashboard sample on the landing page](img/dashboard-sample.jpg)

Use *Retake this simulation* or create another one focused on the weak topics.

### Light and dark mode / Modo claro y oscuro
The button next to the language selector switches between light and dark mode (it follows your system until you choose). The matching Collaboration logo is shown automatically.

### History / Historial
The **History** page (top menu) keeps every finished simulation and every code/quiz submission in a local SQLite file (`workspace/ilab.db`): overall trend, evolution per module (weakest first), the topics you miss most, time used vs allotted, per-exercise progress, and each past simulation with its missed questions. A **calendar of activity** shows the last 26 weeks, Monday first, one square per day: the darker it is, the more you did (an exercise submitted or a simulation finished with something sent counts one), with your current and longest streak written below it. Each topic of *Topics you miss most* is a link to the **review** of that topic. It starts filling as soon as you finish your first simulation.

## 4. Free practice / Práctica libre
Start from the **Catalog** (top menu, and *← Catalog* on the practice page). It lists every exercise with how you are doing in it: its state (*New*, *Attempted* or *Solved*), your best score, how many times you submitted and when you last did. **Search** by title, topic, module or difficulty (case and accents do not matter, and every word must match), **filter** by module, difficulty, state or topic (click a topic on any row, or one of the frequent topics above the list), and **sort** by the suggested order, title, difficulty, time, *Latest practised* or *Never practised first*, which is the list for *what have I not touched*. The numbers on the state buttons say how many you would get with the rest of your choices. Your choices stay in the address of the page, so a reload, the back button or a bookmark brings the same list back; *Clear filters* starts over. **Continue** goes to the last exercise you opened, and a click anywhere on a row opens its exercise.

The **Paths** button of the Catalog shows the ten **preparation paths**: the exercises of one topic (maps and counting, arrays, classic structures, streams, design, resilient services, three of SQL, Docker and Kubernetes), from easier to harder. Each card has its summary, how many exercises and minutes, a bar of what you have solved and attempted, and a button to the **next exercise**: the first one in the path's order that you have not solved (*Start*, *Continue*, or *Path completed*). Open a card to see its exercises in order with your state and best score. Nothing is locked: a path is a suggestion, and you can go to any exercise of it.

At the top of the Catalog, **Today's challenge** suggests one exercise a day and says why in one sentence. It looks for, in this order: an exercise you tried and have not solved; else one from the weakest module of your simulations (an average below 60), the easiest first; else the easiest ones you have left. Topics you missed in simulations go first, and the day chooses among the first five, so it is another exercise each day. It is decided from what you had done when the day began, so it does not change while you work: if you solve it, the card says *Solved today* instead of offering another one. The card also tells your **streak**: the consecutive days with any activity, and whether today already counts.

**Review** (menu *Repasar*) gathers the questions you have missed in your simulations, from all of them: one card per question, the ones you keep missing first, with how many simulations missed it and when it was last. Open a card to see the correct answer and the explanation. You can filter by section, by topic or by *Missed more than once*, and the view stays in the address. Where a topic has exercises, the card offers them (in the Catalog). A card at the top counts the exercises you tried and have not solved and takes you to them in the Catalog. A simulation finished with nothing sent does not count. The History keeps what you missed, not what you later answered right, so a question you have mastered stays on the list; the questions that have a code snippet show their answer and explanation, without the snippet.

*Free practice* (top menu) opens any exercise (code, SQL, configuration files or the output quiz) without building an exam. The list of exercises says, for each one, how hard it is with a **traffic light**, a green, gold or red dot and the word (*Easy*, *Medium*, *Hard*; the dots are drawn in the colours of the page where your browser lets a page draw a drop-down, as Chrome and Edge do, and are the system's emoji in the others), its estimated time and **where the idea was seen** (*Original* for those written for this app, or a platform such as CodeSignal), for example `[🟢 Easy] Booked Seat Lookup · 20 min - Original`. Inside each group they go from easy to hard and, within a level, from the shortest to the longest; the Catalog uses the same order and the same words, and its search finds an exercise by the name of the platform. Pick the **mode** at the top:
- **Learn** (default): no clock. The *Theory*, *Hints* and *Solution* tabs are open. Hints appear one at a time (each reveals a little more); the solution opens **after your first submission of the exercise** (the app keeps that rule itself, for every client, not only the page) and asks for confirmation first.
- **Interview**: a clock and no aids, like the real test. The aid tabs (*Theory*, *Hints*, *Solution* and *Tutor*) are locked.

The screen has the statement on the left (with its signature, constraints and examples) and the editor on the right, with a console under it. The panels can be resized; **⚙** has the font, tab size, theme and the **Autocomplete** checkbox (on by default).
- **My submissions:** a tab on the left lists every graded submission of the exercise, newest first, with its time, its result (*Accepted*, *X of Y tests*, *Did not compile*) and its points. Open one to read its code, **load it in the editor** (it asks first, because it replaces what is there) or copy it. Submissions made before this tab existed are listed too, with their result taken from your history. **The reference solution unlocks after your first submission** (and stays locked in Interview mode).
- **Trainer mode / Modo entrenador** (*Tutor* tab, Learn mode only; [spec 0023](specs/0023-trainer-mode.md)). **EN** — If you have a paid Claude plan and the Claude in Chrome extension, the *Tutor* tab gets you a tutor in the same window, in three steps: (1) press **Copy instruction** (the text is shown first: it carries the exercise's id, title, language and difficulty, **never** the solution or the hidden tests); (2) click the Claude icon in Chrome's toolbar (if it is hidden: the puzzle-piece menu, then the pin next to Claude), and the side panel opens beside the page and reads it, your code included; (3) paste and send. A web page **cannot** open that panel for you (Anthropic documents no way, and Chrome only lets an extension open its own panel), so that click is yours. What you write in the panel, and what it reads on the page, goes to Anthropic under your account: **Interview Lab sends nothing**, makes no request and keeps nothing for this; the only thing the button does is write to your clipboard. In *Interview* mode the tab is locked, and in a simulation or an assessment it does not exist. With the Claude app, Claude Code or VS Code you can paste the same text after connecting the MCP server (see [MCP.md](MCP.md)). **ES** — Si tienes un plan de pago de Claude y la extensión de Claude en Chrome, la pestaña *Tutor* te da un tutor en la misma ventana, en tres pasos: (1) pulsa **Copiar instrucción** (el texto se muestra antes: lleva el id, el título, el lenguaje y la dificultad del ejercicio, **nunca** la solución ni las pruebas ocultas); (2) haz clic en el icono de Claude de la barra de Chrome (si está oculto: el menú del rompecabezas y la chincheta junto a Claude), y el panel lateral se abre junto a la página y la lee, con tu código; (3) pega y envía. Una página **no puede** abrir ese panel por ti (Anthropic no documenta ninguna vía y Chrome solo deja que una extensión abra su propio panel), así que ese clic es tuyo. Lo que escribas en el panel y lo que lea de la página va a Anthropic con tu cuenta: **Interview Lab no envía nada**, no hace ninguna petición ni guarda nada; el botón solo escribe en tu portapapeles. En modo *Entrevista* la pestaña está bloqueada y en un simulacro o una evaluación no existe.
- **Code assist (Java, with the optional editor):** type a dot and the methods of the real type appear with their types (`get(int) : String` on a `List<String>`), also through `var`, call chains, lambda parameters, `Math.`, arrays and the classes of the exercise's other files; typing a name offers your variables, parameters, fields, methods and the visible types; `(` and `,` show the overloads with the argument you are typing; hovering a name shows its type or signature; `sout`, `fori`, `foreach`, `main` and a few more expand with **Tab**. **Enter** accepts a suggestion only when it changes what you typed. Nothing is offered inside comments or strings. **Errors are underlined** a moment after you stop typing (hover for the compiler's message; a file you only opened shows nothing until you type, and the syntax errors come first, alone). A class from the standard library that you did not import yet is offered as you type it, and accepting it **adds its `import`** in alphabetical place; on an unknown class such as `List`, the light bulb or **Ctrl+.** offers *Import java.util.List* (with every candidate when the name exists in several packages, such as `Date`). It works in the general coding assessment too, and accepting a suggestion is not a paste. It is computed by the JDK's compiler on this machine, which only analyses your code and never runs it; the first suggestion after a long pause takes about a second. Uncheck **Autocomplete** to practise on a plain whiteboard (no popups, hints, hover or underlines): the choice is remembered. After **Run** reports compile errors, its own line markers replace the underlines until you type again.
- **Run** (`Ctrl/Cmd + '`) tries your code on the statement's examples and on cases you add yourself (write each value as JSON: `[1,2,3]`, `"text"`, `true`). It shows what your code returned next to what was expected, what it printed and any error with its line: a banner above the cases says what happened (*2 of 3 cases passed*, or the first error with a link to its line), and every compile error, exception (with its stack trace), timeout or invalid input also goes to the **Console** tab, which opens by itself; the line is underlined in the editor. It does not count as an attempt. Without an expected output there is no verdict: you only see the result. An exercise of several files (the microservices lab) has no cases to type: its **Run** executes the sample tests of the statement (*3 of 3 cases passed*), with what your code printed; the others wait for **Submit**.
- **Submit** (`Ctrl/Cmd + Enter`) runs the hidden tests and scores you: a locked list becomes the verdict (*Accepted* or *n of m tests*), points per category, time and memory.

In a simulation the editor is the same and **Run** is available, but there are no hints, theory or solution.

*Abandoned simulations:* a simulation finished without sending anything is listed in the History as *Abandoned* and does not lower your average or your best mark.

## 5. Add your own exercises / Agregar tus ejercicios
```bash
python3 tools/new_problem.py my-exercise "My Title" --domain retail
python3 tools/validate.py my-exercise
```
Your exercise appears in the selectors under *My problems*. To add your own **preparation path**, put a file `workspace/paths/<id>.json` with a title and a summary in both languages and the ids of the exercises in order (the format is in the content guidelines); it appears in the *Paths* view of the Catalog. Read the [content guidelines](CONTENT-GUIDELINES.md) first: write your own wording and use a business **sector** instead of real company names. You are responsible for the rights of what you add.

## 6. Your data / Tus datos
Everything lives in `workspace/` (git-ignored): `problems/`, `banks/`, `exams/`, `exam-attempts/` (what the server grades and times during an exam) and `runs/` (attempts and scores). Delete the folder to delete your history.
