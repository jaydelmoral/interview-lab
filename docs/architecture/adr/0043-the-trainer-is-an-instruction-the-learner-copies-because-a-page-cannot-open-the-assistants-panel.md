# ADR-0043: The trainer is an instruction the learner copies, because a page cannot open the assistant's panel

- **Status:** Accepted (the owner approved publishing it as built on 2026-12-28)
- **Date:** 2026-12-19
- **Deciders:** Javier Morales Barrera (the wish, by voice), Claude (the design)

## Context
The owner wants a learner who pays for Claude to press a button in Interview Lab and get, in the same browser window, a tutor that sees the exercise and the code. The natural way is the side panel of the *Claude in Chrome* extension, which reads the active tab. The research of [spec 0023](../../specs/0023-trainer-mode.md) (2026-12-19) found that **no page can open it**: Anthropic documents only the toolbar icon; Chrome lets an extension open its side panel only from an extension's own user gesture; and there is no documented link, protocol, shortcut or external message. Anything else would be an invented identifier or protocol.

## Decision
- **A Tutor tab in the left pane of the practice page**, next to *Theory, Hints, Solution, My submissions*: it reuses the Learn/Interview lock of the other aids and it does not exist in a simulation (`mode: 'exam'` has no aids). It is the "button" of the wish.
- **The page gives the learner what to say, and the steps to open the panel with two clicks.** One pure function (`Workspace.tutorText`) builds an instruction from four fields (`id`, `title`, `language`, `difficulty`) and the page's language; it never touches the statement, the starter code, the hidden tests or the solution (a test reads the source and refuses any other field, and a browser test hands it an object full of secrets). The text is shown, read-only, before it is copied.
- **The one new capability is writing to the clipboard, on a click.** No request, no storage, no navigation, no telemetry: a static test forbids the words (`fetch`, `api(`, `post(`, `window.open`, `location`, `localStorage`, `store(`…) between the two markers of the tutor's code, and a browser test counts the requests between opening the tab and pressing the button (zero). Without a clipboard (an insecure address) the text is selected and the message says to press Ctrl/Cmd + C.
- **The page says plainly what travels and where:** what is written in the panel, and what the panel reads on the page (the code in the editor too), goes to Anthropic under the learner's own account, not through Interview Lab.
- **Other assistants use the same text:** it contains the id and a line that tells an assistant with the Interview Lab tools (the MCP server, [ADR-0040](0040-a-read-only-mcp-server-on-the-apps-own-api-and-a-solution-lock-on-the-server.md)) to read the statement with `get_exercise`. The MCP package does not change, so it needs no new version.
- **Opening something beside the page by a link is documented and not built:** the `claude://claude.ai/new?q=…` link of the desktop app (documented: prefilled, about 14 000 characters, the person sends it) and a pop-up of `claude.ai/new?q=…` (the web form is not documented at all). Both are the owner's to decide, because a link of ours would open another site, and neither can see the exercise's tab.

## Consequences
- **Positive:** it works today with what Anthropic documents; it adds no dependency, no network and no state; the instruction cannot leak the solution by construction and by test; the same text serves the panel, the Claude app and VS Code; the research is on record, with sources and a date, for whoever asks again.
- **Negative:** one paste more than the wish (the learner opens the panel and pastes); it depends on a paid plan and on an extension that Anthropic owns and may change (the three steps describe its toolbar icon: if that changes, the strings change, nothing else).
- **Risks:** the panel is renamed or moved (its documentation already calls it a Cowork session on some plans: the steps say "the Claude icon in the toolbar", which is what the help centre says); a learner pastes the instruction into an assistant that has no tools and no page access (the instruction still works as a coaching brief, it just cannot read the statement; the page says what the panel reads).

## Alternatives considered
- **A dialog instead of a tab.** The aids are tabs; a tab uses their lock, stays beside the exercise while the learner goes to the panel and needs no focus handling.
- **An extension of our own that opens the panel.** A new product to publish, review and keep working, and its panel would not be Claude's.
- **Guessing the extension's identifier to send it a message, or a hidden shortcut (Cmd+E, reported by a user).** Invented protocols break silently and are not documented by their owner.
- **Putting the statement and the code in the instruction.** The panel reads the tab by itself; an assistant with the tools reads them with `get_exercise`; and the code is the one thing that should not travel through a link (the length limit, the address bar, the history).
- **A chat with an API key or Ollama inside the app.** Discarded by the owner for now: the app would be calling a model.

## Resumen (ES)
No se puede abrir el panel de Claude en Chrome desde una página (no hay vía documentada). Por eso el «botón» es una pestaña **Tutor** (solo en modo *Aprender*) que muestra una instrucción con el id, el título, el lenguaje y la dificultad (nunca la solución ni las pruebas), la copia al portapapeles al pulsar y explica los pasos para abrir el panel. Sin red, sin telemetría, sin guardar nada. Los enlaces `claude://` y la ventana emergente quedan documentados, sin construir, para que Javier decida.
