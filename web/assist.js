/* Code assist for the Monaco editor (spec 0008, ADR-0030; errors and imports: spec 0009, ADR-0031): suggestions after a dot and while typing a
   name, parameter hints, hover and templates, for Java; the compiler's errors underlined while typing, and the imports that fix an unknown
   class. The knowledge comes from POST /api/assist (the JDK's own compiler, in a helper process on the server); the templates and the
   keywords are local, so they are there even when the service is not. Everything fails silently: without Monaco, without the service, or
   with the switch in the editor settings off, the editor is the plain one.

   EditorKit.attach() binds the open editor: Assist.bind(monaco, editor, {enabled(), file(), files()}), where files() is the list of
   Java files of the exercise [{name, text}] (the open one with what is typed now, the others, and the classes the grader adds) and file()
   the name of the open one. The providers are registered once, and answer only for the models that were bound. */
const Assist = (() => {
  const OWNER = 'ilab-assist', PAUSE_MS = 900;       // the underlines come after a pause in the typing
  const ctxOf = new WeakMap();          // editor model -> its context
  const live = new WeakMap();           // editor model -> {timer, ac, version, fixes, typed, retried}: the underlines of this model
  let registered = false, off = false, last = null, lastEditor = null, lastMonaco = null, lastWake = 0;

  const TEMPLATES = [
    ['sout', 'System.out.println($0);', 'System.out.println(…)'],
    ['souf', 'System.out.printf("${1:%d}%n"${2});$0', 'System.out.printf(…)'],
    ['fori', 'for (int ${1:i} = 0; ${1:i} < ${2:n}; ${1:i}++) {\n\t$0\n}', 'for (int i = 0; i < n; i++)'],
    ['forr', 'for (int ${1:i} = ${2:n} - 1; ${1:i} >= 0; ${1:i}--) {\n\t$0\n}', 'for (int i = n - 1; i >= 0; i--)'],
    ['foreach', 'for (${1:var} ${2:item} : ${3:items}) {\n\t$0\n}', 'for (var item : items)'],
    ['while', 'while (${1:condition}) {\n\t$0\n}', 'while (…)'],
    ['ifelse', 'if (${1:condition}) {\n\t$2\n} else {\n\t$0\n}', 'if (…) { } else { }'],
    ['trycatch', 'try {\n\t$1\n} catch (${2:Exception} ${3:e}) {\n\t$0\n}', 'try { } catch (…) { }'],
    ['main', 'public static void main(String[] args) {\n\t$0\n}', 'public static void main(…)'],
    ['psvm', 'public static void main(String[] args) {\n\t$0\n}', 'public static void main(…)']
  ];
  const KEYWORDS = ('abstract assert boolean break byte case catch char class continue default do double else enum extends final finally float for if ' +
    'implements import instanceof int interface long new null package private protected public record return short static super switch synchronized ' +
    'this throw throws try var void volatile while yield true false').split(' ');

  const sleep = ms => new Promise(r => setTimeout(r, ms));
  const esc$ = s => String(s).replace(/[$\\}]/g, '\\$&');            // inside a snippet

  /* One request. null = no answer (service off, busy, slow, cancelled, any error): the caller carries on without it. With `raw` a skipped
     answer ({skipped}) is returned as it is, for the caller that wants to try again. */
  async function call(body, token, raw){
    const ac = new AbortController();
    const sub = token && token.onCancellationRequested ? token.onCancellationRequested(() => ac.abort()) : null;
    const timer = setTimeout(() => ac.abort(), 1500);
    try {
      const r = await fetch('/api/assist', {method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(body), signal: ac.signal});
      if (!r.ok) return null;
      const d = await r.json();
      if (d.available === false) { off = true; return null; }      // the service is off on this server: stop asking until the page is reloaded
      return d.skipped && !raw ? null : d;
    } catch (e) { return null; }
    finally { clearTimeout(timer); if (sub && sub.dispose) sub.dispose(); }
  }

  function ask(model, position, op, token){
    const ctx = ctxOf.get(model);
    if (!ctx || off || !ctx.enabled()) return Promise.resolve(null);
    const files = ctx.files(), file = ctx.file();
    if (!files || !files.length || !file) return Promise.resolve(null);
    return call({op, language: 'java', files, file, offset: model.getOffsetAt(position)}, token);
  }

  /* Starts the helper while the person is still reading the statement, so that the first dot is already fast. */
  function wake(){
    if (!last || off || !last.enabled() || Date.now() - lastWake < 60000) return;
    const files = last.files(), file = last.file();
    if (!files || !files.length || !file) return;
    lastWake = Date.now();
    call({op: 'complete', language: 'java', files, file, offset: 0});
  }

  function toItem(monaco, it, range, hasParen, model){
    const K = monaco.languages.CompletionItemKind, R = monaco.languages.CompletionItemInsertTextRule;
    const kinds = {method: K.Method, field: K.Field, constant: K.Constant, variable: K.Variable, parameter: K.Variable, class: K.Class,
      interface: K.Interface, enum: K.Enum, record: K.Struct, package: K.Module};
    const kind = it.kind in kinds ? kinds[it.kind] : K.Text;          // not `|| K.Text`: Method is 0
    const item = {label: {label: it.label, detail: it.kind === 'method' ? (it.sig || '') + (it.ovl ? ' (+' + it.ovl + ')' : '') : '', description: it.ret || ''},
      kind, insertText: it.label, range, filterText: it.label, sortText: it.rank + it.label.toLowerCase()};
    if (it.kind === 'method' && !hasParen) {                          // an existing `(` after the word is kept as it is
      if (it.args) { item.insertText = esc$(it.label) + '($0)'; item.insertTextRules = R.InsertAsSnippet; item.command = {id: 'editor.action.triggerParameterHints', title: ''}; }
      else item.insertText = it.label + '()';
    }
    if (it.imp && it.edit) {                                          // a standard class that is not imported yet: accepting it adds the import
      const p = model.getPositionAt(it.edit.offset);
      item.additionalTextEdits = [{range: new monaco.Range(p.lineNumber, p.column, p.lineNumber, p.column), text: it.edit.text}];
    }
    return item;
  }

  /* Templates and keywords: local, instant. */
  function local(monaco, range){
    const K = monaco.languages.CompletionItemKind, R = monaco.languages.CompletionItemInsertTextRule;
    return TEMPLATES.map(t => ({label: {label: t[0], description: t[2]}, kind: K.Snippet, insertText: t[1], insertTextRules: R.InsertAsSnippet, range, sortText: '8' + t[0]}))
      .concat(KEYWORDS.map(k => ({label: k, kind: K.Keyword, insertText: k, range, sortText: '9' + k})));
  }

  /* What the editor itself would offer with no provider: the words already in the file (used when the service gives no answer). */
  function words(monaco, model, skip, range){
    const seen = new Set(), out = [], re = /[A-Za-z_$][\w$]{2,}/g, text = model.getValue();
    let m;
    while ((m = re.exec(text)) && out.length < 300) {
      if (m[0] !== skip && !seen.has(m[0])) { seen.add(m[0]); out.push({label: m[0], kind: monaco.languages.CompletionItemKind.Text, insertText: m[0], range, sortText: '7' + m[0]}); }
    }
    return out;
  }

  /* ------------------------------------------------------------ errors while typing (spec 0009) */
  const stateOf = model => {
    let s = live.get(model);
    if (!s) { s = {timer: 0, ac: null, version: -1, fixes: new Map(), typed: false, retried: false}; live.set(model, s); }
    return s;
  };
  const rangeKey = m => [m.startLineNumber, m.startColumn, m.endLineNumber, m.endColumn].join(':');

  /* No underlines, no request in flight, nothing waiting: the switch went off, a file was loaded, or a Run showed its own markers. */
  function clearErrors(monaco, model){
    if (!model || model.isDisposed()) return;
    const s = stateOf(model);
    clearTimeout(s.timer);
    if (s.ac) { s.ac.abort(); s.ac = null; }
    s.fixes = new Map(); s.version = -1;
    monaco.editor.setModelMarkers(model, OWNER, []);
  }

  /* The text changed. What was only loaded (a file opened, a tab switched, Reset) is not typing: it shows nothing until the next edit, so
     that a starter with unfinished parts does not light up on open. */
  function changed(monaco, editor, e){
    const model = editor.getModel();
    if (!model || !ctxOf.has(model)) return;
    if (e && e.isFlush) { clearErrors(monaco, model); stateOf(model).typed = false; return; }
    stateOf(model).typed = true;
    schedule(monaco, editor);
  }

  function schedule(monaco, editor){
    const model = editor.getModel(), ctx = model && ctxOf.get(model);
    if (!ctx) return;
    const s = stateOf(model);
    clearTimeout(s.timer);
    if (s.ac) { s.ac.abort(); s.ac = null; }
    if (off || !ctx.enabled()) { clearErrors(monaco, model); return; }
    s.retried = false;
    s.timer = setTimeout(() => errors(monaco, editor), PAUSE_MS);
  }

  async function errors(monaco, editor){
    const model = editor.getModel(), ctx = model && ctxOf.get(model);
    if (!ctx || model.isDisposed() || off || !ctx.enabled()) return;
    const files = ctx.files(), file = ctx.file();
    if (!files || !files.length || !file) return;
    const s = stateOf(model), version = model.getVersionId(), ac = new AbortController();
    s.ac = ac;
    const token = {onCancellationRequested: cb => { ac.signal.addEventListener('abort', cb); return {dispose: () => ac.signal.removeEventListener('abort', cb)}; }};
    const d = await call({op: 'diagnostics', language: 'java', files, file}, token, true);
    if (s.ac !== ac) return;                                          // a newer request took over, or everything was cleared
    s.ac = null;
    if (model.isDisposed() || model.getVersionId() !== version || !ctx.enabled()) return;      // the text changed meanwhile: its own request is on the way
    if (!d) return;                                                   // no answer: the underlines stay as they are
    if (d.skipped) {                                                  // the helper was busy: once more
      if (!s.retried) { s.retried = true; s.timer = setTimeout(() => errors(monaco, editor), 600); }
      return;
    }
    if (Array.isArray(d.diagnostics)) show(monaco, model, d.diagnostics, version);
  }

  function show(monaco, model, list, version){
    const s = stateOf(model), fixes = new Map();
    const markers = list.map(x => {
      const a = model.getPositionAt(x.start), b = model.getPositionAt(Math.max(x.end, x.start + 1));
      const m = {severity: monaco.MarkerSeverity.Error, message: x.msg, source: 'javac',
        startLineNumber: a.lineNumber, startColumn: a.column, endLineNumber: b.lineNumber, endColumn: b.column};
      if (x.fixes && x.fixes.length) fixes.set(rangeKey(m), x.fixes);
      return m;
    });
    s.fixes = fixes; s.version = version;                             // the fixes are offered only while the text is the one that was analysed
    monaco.editor.setModelMarkers(model, OWNER, markers);
  }

  function register(monaco){
    if (registered) return;
    registered = true;
    monaco.languages.registerCompletionItemProvider('java', {
      triggerCharacters: ['.'],
      provideCompletionItems: async (model, position, context, token) => {
        const ctx = ctxOf.get(model);
        if (!ctx || !ctx.enabled()) return {suggestions: []};
        await sleep(40);                                              // a short pause: typing on cancels this request before it is sent
        if (token.isCancellationRequested) return {suggestions: []};
        const w = model.getWordUntilPosition(position), ln = position.lineNumber;
        const range = new monaco.Range(ln, w.startColumn, ln, w.endColumn);
        const before = model.getValueInRange(new monaco.Range(ln, 1, ln, w.startColumn)).replace(/\s+$/, '');
        const afterDot = before.endsWith('.') && !before.endsWith('..');
        const hasParen = model.getValueInRange(new monaco.Range(ln, w.endColumn, ln, w.endColumn + 1)) === '(';
        const d = await ask(model, position, 'complete', token);
        if (token.isCancellationRequested) return {suggestions: []};
        let out = d && d.items ? d.items.map(it => toItem(monaco, it, range, hasParen, model)) : (afterDot ? [] : words(monaco, model, w.word, range));
        if (!afterDot && !(d && d.inCode === false)) out = out.concat(local(monaco, range));
        return {suggestions: out};
      }
    });
    monaco.languages.registerSignatureHelpProvider('java', {
      signatureHelpTriggerCharacters: ['(', ','], signatureHelpRetriggerCharacters: [','],
      provideSignatureHelp: async (model, position, token) => {
        const d = await ask(model, position, 'signature', token);
        if (!d || !d.signatures || !d.signatures.length) return null;
        const signatures = d.signatures.map(s => {
          let label = s.name + '(';
          const parameters = s.params.map((p, i) => { const start = label.length; label += p; const r = {label: [start, label.length]}; if (i < s.params.length - 1) label += ', '; return r; });
          return {label: label + ')' + (s.ret ? ': ' + s.ret : ''), parameters};
        });
        const active = Math.min(d.active || 0, signatures.length - 1), params = d.signatures[active].params;
        const varargs = params.length && params[params.length - 1].includes('...');
        return {value: {signatures, activeSignature: active, activeParameter: varargs ? Math.min(d.param, params.length - 1) : d.param}, dispose() {}};
      }
    });
    monaco.languages.registerHoverProvider('java', {
      provideHover: async (model, position, token) => {
        const d = await ask(model, position, 'hover', token), h = d && d.hover;
        if (!h || !h.text) return null;
        const s = model.getPositionAt(h.start), e = model.getPositionAt(h.end);
        return {range: new monaco.Range(s.lineNumber, s.column, e.lineNumber, e.column),
          contents: [{value: '```java\n' + h.text + '\n```'}].concat(h.from ? [{value: '`' + h.from + '`'}] : [])};
      }
    });
    monaco.languages.registerCodeActionProvider('java', {
      provideCodeActions: (model, range, context) => {
        const s = live.get(model), none = {actions: [], dispose() {}};
        if (!s || !ctxOf.has(model) || s.version !== model.getVersionId() || !s.fixes.size) return none;
        const actions = [];
        for (const mk of context.markers || []) {
          (s.fixes.get(rangeKey(mk)) || []).forEach((fx, i) => {
            const p = model.getPositionAt(fx.offset);
            actions.push({title: 'Import ' + fx.fqn, kind: 'quickfix', diagnostics: [mk], isPreferred: i === 0,
              edit: {edits: [{resource: model.uri, versionId: model.getVersionId(), textEdit: {range: new monaco.Range(p.lineNumber, p.column, p.lineNumber, p.column), text: fx.text}}]}});
          });
        }
        return {actions, dispose() {}};
      }
    }, {providedCodeActionKinds: ['quickfix']});
  }

  function bind(monaco, editor, ctx){
    register(monaco);
    ctxOf.set(editor.getModel(), ctx);
    last = ctx; lastEditor = editor; lastMonaco = monaco;
    editor.onDidChangeModelContent(e => changed(monaco, editor, e));
    wake();
  }

  /* The switch in the settings changed. Off: the underlines go at once. On: the helper is woken, and if the person had already typed the
     text is checked again after the pause. */
  function sync(on){
    if (!lastEditor || !lastMonaco) return;
    const model = lastEditor.getModel();
    if (!model || model.isDisposed()) return;
    if (!on) { clearErrors(lastMonaco, model); return; }
    wake();
    if (stateOf(model).typed) schedule(lastMonaco, lastEditor);
  }

  /* A Run showed the grader's own markers for its compile errors: ours would draw the same error twice. */
  function clear(){
    if (lastEditor && lastMonaco) clearErrors(lastMonaco, lastEditor.getModel());
  }

  return {bind, wake, sync, clear};
})();
