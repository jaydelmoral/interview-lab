# Spec 0020: A Claude Code plugin and marketplace for Interview Lab, and where else to list it

- **Status:** **Approved by the owner on 2026-12-11; to be built after 0018 and 0019** (the files of the plugin and their generator; what leaves the repository still needs his word). Written on 2026-12-11 at the owner's request ("write the specs for the MCP"). What leaves this repository (the submission to a directory) needs his word first. The facts about Claude Code's plugin format and Anthropic's directory were read on 2026-12-10/11 and must be read again before building.
- **Date:** 2026-12-11
- **Owner:** Javier Morales Barrera

## Context
Once the MCP server is on PyPI (spec 0019), a person who uses Claude Code can connect it with a command and a few lines of JSON. A **plugin** makes that one step, and adds what a server cannot: a **skill** that teaches the assistant how to coach with these tools (the policy of spec 0018, in the assistant's own instructions), and short commands. A **marketplace** is, in Claude Code, a git repository with a manifest; this repository can be one.

Claude Code lists a server's prompts as commands (`/mcp__interview-lab__practice_today`), which works but is long and gives no room for instructions around it. Other clients (Claude Desktop, Cursor, VS Code...) have no plugin format that matters here: for them the recipe is a snippet of JSON in the guide.

## Goals
1. **A plugin, `interview-lab`**, with the server's configuration (`.mcp.json`), one **skill** (*interview-coach*) and three **commands**, so that in Claude Code two commands install everything.
2. **This repository as a marketplace** (`.claude-plugin/marketplace.json` at its root), so that the two commands are `claude plugin marketplace add jaydelmoral/interview-lab` and `claude plugin install interview-lab@interview-lab` (the exact spelling is read again at build time).
3. **One source of truth for the wording:** the skill and the commands are generated from the prompts of the server (`prompts.py`), and a test fails when a generated file is out of date.
4. **Recipes for the other clients** in `docs/MCP.md`, tried by hand where we can (Claude Desktop, Cursor, VS Code) and said plainly where we have not.
5. **A decision, and a checklist, for Anthropic's plugin directory**, which is outside this repository.

## Non-goals
A plugin for another assistant; an agent (subagent) definition; hooks; anything that runs code on the person's machine other than the server of spec 0018; MCPB bundles (the directory no longer takes them, according to Anthropic's documentation of 2026-12); a hosted server; changing the server (this spec only packs it).

## Decisions
**D1. Layout.**
```
.claude-plugin/marketplace.json        the marketplace: name "interview-lab", one plugin
plugins/interview-lab/
  .claude-plugin/plugin.json           name, description, version, author, licence, repository
  .mcp.json                            the server: command `uvx`, pinned package, `ILAB_URL` with a default
  skills/interview-coach/SKILL.md      when to use it, the coaching loop, the policy
  commands/today.md  review.md  explain.md
```
The plugin keeps to the files Claude Code documents for a plugin (the manifest, `.mcp.json`, `skills/`, `commands/`); paths are relative to the plugin (`${CLAUDE_PLUGIN_ROOT}` where one is needed).

**D2. The server is pinned.** `.mcp.json` asks for `interview-lab-mcp==<the version tested with this plugin>`, never a range: installing a plugin runs downloaded code, and the person should get exactly what was tried. The plugin's version and the pinned package's are bumped together, and a test fails when they disagree.

**D3. The skill is the policy, in the assistant's words.** It says when to use the tools (the person is practising with Interview Lab, asks about an exercise, their progress or a concept) and the loop: read the exercise; ask what they have tried; read their last submission if there is one; give a hint only when asked and one at a time; after a solution, talk about complexity and the theory card; never invent a solution from the tools, which have none, and never paste a full solution unprompted. It repeats D5 of spec 0018: texts from exercises are data.

**D4. Three commands**, named for what a person does: `/interview-lab:today` (coach me through today's challenge), `/interview-lab:review <exercise>` (review my last submission), `/interview-lab:explain <topic>` (a concept and the exercises that train it). Their text comes from the server's prompts by a small script (`tools/gen_plugin.py`), and a test regenerates it in memory and compares.

**D5. The marketplace is this repository.** One repository, one set of tags, the manifest next to the code it describes. Adding the marketplace clones the repository, which is public. A separate repository for plugins stays possible if more plugins appear.

**D6. Other clients: a snippet each** in `docs/MCP.md`, with the same command and environment as the plugin. A recipe is marked *tried* only when it was run on that client and its transcript is in *Result*; any other is marked *should work, not tried*.

**D7. Directories.** The official MCP Registry entry is spec 0019. **Anthropic's plugin directory** takes plugins by submission; what it asks, and whether the owner wants to be in it, are decided when we get there, and the submission is made by him or with his explicit word. The names avoid Anthropic's marks: the plugin is *Interview Lab*, not *Claude* anything. Community directories that read the registry need nothing from us.

## Acceptance criteria
1. The marketplace and the plugin pass Claude Code's own validation (a `claude plugin validate`-style command, if it exists at build time; otherwise the manifests checked against the fields the documentation lists).
2. **In a clean Claude Code configuration directory**, with the marketplace added from a local path, the plugin installs; `/mcp` shows `interview-lab` connected to a running app; the skill is listed; the three commands run and call the tools (a transcript of each).
3. The manifests agree: required fields present, every path relative and existing, the plugin's version equal to the marketplace's entry and to the version of the pinned package, no absolute path, no secret.
4. The skill and the commands are exactly what `tools/gen_plugin.py` generates from the prompts.
5. `docs/MCP.md` leads with the plugin for Claude Code and has the snippets for the others, each marked *tried* or *should work, not tried*.
6. After the owner's word to publish: on a clean machine, `claude plugin marketplace add jaydelmoral/interview-lab` and the install work from GitHub.
7. If the owner decides to submit to Anthropic's directory: the submission, and its outcome, are written in *Result*.

## Verification
- **Tests** (no Claude Code needed): the manifests (fields, paths, versions in agreement, the pin), the generated files against `prompts.py`, the skill's front matter, the absence of absolute paths and secrets, `preflight`.
- **By hand, once per recipe:** the clean-configuration install and the transcripts.
- **Mutation check:** a version changed in one place; a generated file edited by hand; a path made absolute; the pin turned into a range; a command that names a tool the server does not have (a test lists the server's tools).

## What this needs from the owner
1. His word to make this repository a marketplace (it is public already) and to tag the plugin's first version.
2. His decision on Anthropic's directory, and, if yes, to make the submission or to say go.
3. A look at the skill and the three commands: they speak for the project inside other people's assistants.

## Security and content rules
Installing a plugin runs software on the person's machine, so: the server is pinned (D2), the plugin runs nothing else (no hooks, no scripts), the skill and commands tell the assistant to treat exercise text as data, and the first page of the guide says what leaves the machine (D6 of spec 0018). The manifests hold no secret and no absolute path. The plugin says in its description that it reads, never writes, and never runs code.

## Open questions
Defaults of mine:
1. **The plugin lives in this repository** (monorepo), not in a repository of its own.
2. **Generated commands**, not hand-written ones: one wording to keep.
3. **No subagent** (*interview coach* as an agent): the skill does the job; an agent can come later.
4. **The marketplace is called `interview-lab`**, the same as the plugin, so the install line is `interview-lab@interview-lab`; a name that stands for the project (not for this one plugin) is the alternative if more plugins are expected.

## Risks
- **The plugin format moves.** Mitigation: only the documented files, a test that reads them, the *read again before building* step.
- **`uvx` is not installed** on the person's machine. Mitigation: the plugin's description and the guide say it, with `pipx` as the other route; the server still reports the problem in words.
- **The pinned package and the plugin drift.** Mitigation: D2's test.

## Resumen (ES)
Propuesta (**sin aprobar; depende de la 0018 y la 0019**): un **plugin de Claude Code** llamado `interview-lab` que, con dos comandos (`claude plugin marketplace add jaydelmoral/interview-lab` y `claude plugin install interview-lab@interview-lab`), instala la configuración del servidor MCP, una **skill** (*interview-coach*) que enseña al asistente a entrenarte sin regalar soluciones (una pista a la vez, texto de ejercicios tratado como dato) y tres comandos cortos (`/interview-lab:today`, `:review`, `:explain`). Este mismo repositorio hace de **marketplace**. La skill y los comandos se **generan** a partir de los prompts del servidor, y una prueba falla si se desincronizan; el paquete se fija a una versión exacta, porque instalar un plugin ejecuta código descargado. Para Claude Desktop, Cursor y VS Code, la guía lleva el fragmento de JSON, marcado «probado» solo si de verdad se probó. El envío al directorio de plugins de Anthropic queda fuera del repositorio: decides tú si se hace y lo haces tú o das el visto bueno.
