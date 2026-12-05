/* Code assist for the Monaco editor (spec 0008, ADR-0030): suggestions after a dot and while typing a name, parameter hints, hover and
   templates, for Java. The knowledge comes from POST /api/assist (the JDK's own compiler, in a helper process on the server); the
   templates and the keywords are local, so they are there even when the service is not. Everything fails silently: without Monaco,
   without the service, or with the switch in the editor settings off, the editor is the plain one.

   EditorKit.attach() binds the open editor: Assist.bind(monaco, editor, {enabled(), file(), files()}), where files() is the list of
   Java files of the exercise [{name, text}] (the open one with what is typed now) and file() the name of the open one. The providers
   are registered once, and answer only for the models that were bound. */
const Assist = (() => {
  const ctxOf = new WeakMap();          // editor model -> its context
  let registered = false, off = false, last = null, lastWake = 0;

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

  /* One request. null = no answer (service off, busy, slow, cancelled, any error): the caller carries on without it. */
  async function call(body, token){
    const ac = new AbortController();
    const sub = token && token.onCancellationRequested ? token.onCancellationRequested(() => ac.abort()) : null;
    const timer = setTimeout(() => ac.abort(), 1500);
    try {
      const r = await fetch('/api/assist', {method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(body), signal: ac.signal});
      if (!r.ok) return null;
      const d = await r.json();
      if (d.available === false) { off = true; return null; }      // the service is off on this server: stop asking until the page is reloaded
      return d.skipped ? null : d;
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

  function toItem(monaco, it, range, hasParen){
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
        let out = d && d.items ? d.items.map(it => toItem(monaco, it, range, hasParen)) : (afterDot ? [] : words(monaco, model, w.word, range));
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
  }

  function bind(monaco, editor, ctx){
    register(monaco);
    ctxOf.set(editor.getModel(), ctx);
    last = ctx;
    wake();
  }

  return {bind, wake};
})();
