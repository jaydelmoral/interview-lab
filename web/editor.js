/* Optional Monaco code editor (installed with tools/fetch_monaco.py). If it is not installed, or anything fails to load,
   the page keeps its plain <textarea>: nothing else in the app depends on it.

   The textarea stays in the DOM as the source of truth for the rest of the code: its `value` property is redirected to
   the editor, so existing code that reads or assigns textarea.value keeps working unchanged. */
const EditorKit = (() => {
  const BASE = '/vendor/monaco/vs';
  let loading = null, current = null, observer = null;

  function load(){
    if (loading) return loading;
    loading = new Promise((resolve, reject) => {          // a missing loader.js simply fires onerror: no probe request needed
      const s = document.createElement('script');
      s.src = BASE + '/loader.js';
      s.onload = () => { try { window.require.config({paths: {vs: BASE}}); window.require(['vs/editor/editor.main'], () => resolve(window.monaco), reject); } catch (e) { reject(e); } };
      s.onerror = reject;
      document.head.appendChild(s);
    }).catch(e => { console.info('Monaco not available, using the plain editor:', e && e.message ? e.message : e); return null; });
    return loading;
  }

  const prefs = () => { try { return JSON.parse(localStorage.getItem('editorPrefs')) || {}; } catch (e) { return {}; } };
  /* The editor follows the page theme unless the person chose one for the editor ("auto" = follow). */
  const themeName = () => { const t = prefs().theme; return (t === 'dark' || t === 'light' ? t : (document.documentElement.getAttribute('data-theme') || 'dark')) === 'dark' ? 'vs-dark' : 'vs'; };
  const behaviour = on => ({quickSuggestions: on, suggestOnTriggerCharacters: on, parameterHints: {enabled: on}, wordBasedSuggestions: on ? 'currentDocument' : 'off', tabCompletion: on ? 'on' : 'off',
    acceptSuggestionOnEnter: on ? 'on' : 'off', snippetSuggestions: on ? 'inline' : 'none', inlineSuggest: {enabled: false}, hover: {enabled: on}, lightbulb: {enabled: 'off'}});
  const langOf = l => ({java: 'java', python: 'python', javascript: 'javascript', sql: 'sql', shell: 'shell', yaml: 'yaml', dockerfile: 'dockerfile'}[l] || 'plaintext');

  /* Replace `textarea` by a Monaco editor. Interview mode: no autocompletion, no hints, like a plain whiteboard. */
  async function attach(textarea, language){
    const monaco = await load();
    if (!monaco || !textarea || !textarea.isConnected) return null;
    if (current) { try { current.dispose(); } catch (e) { /* already gone */ } current = null; }
    const host = document.createElement('div');
    host.className = 'monaco-host';
    textarea.parentNode.insertBefore(host, textarea);
    const initial = textarea.value;
    textarea.style.display = 'none';
    const pf = prefs();
    const editor = monaco.editor.create(host, {
      value: initial, language: langOf(language), theme: themeName(), automaticLayout: true, minimap: {enabled: false},
      fontSize: Number(pf.font) || 14, tabSize: Number(pf.tab) === 2 ? 2 : 4, insertSpaces: true, scrollBeyondLastLine: false, renderWhitespace: 'none',
      ...behaviour(!!pf.auto),                       // interview mode by default: no autocompletion, no hints, like a plain whiteboard
      ariaLabel: textarea.getAttribute('aria-label') || 'code'
    });
    Object.defineProperty(textarea, 'value', {configurable: true, get: () => editor.getValue(), set: v => editor.setValue(String(v == null ? '' : v))});
    editor.onDidChangeModelContent(() => textarea.dispatchEvent(new Event('input')));
    if (!observer) {
      observer = new MutationObserver(() => monaco.editor.setTheme(themeName()));
      observer.observe(document.documentElement, {attributes: true, attributeFilter: ['data-theme']});
    }
    current = editor;
    return editor;
  }

  /* Applies the editor preferences {font, tab, auto, theme} to the open editor (a textarea ignores what it cannot use). */
  function configure(pf){
    if (!current || !loading) return;
    loading.then(monaco => {
      if (!monaco || !current) return;
      current.updateOptions({fontSize: Number(pf.font) || 14, tabSize: Number(pf.tab) === 2 ? 2 : 4, ...behaviour(!!pf.auto)});
      monaco.editor.setTheme(themeName());
    });
  }
  /* Underlines compiler errors [{line, message}] in the open editor, and clears them on the next edit. */
  function mark(errors){
    if (!current || !window.monaco) return;
    const model = current.getModel();
    window.monaco.editor.setModelMarkers(model, 'ilab', (errors || []).map(e => ({severity: window.monaco.MarkerSeverity.Error, message: e.message, startLineNumber: e.line, startColumn: 1, endLineNumber: e.line, endColumn: model.getLineMaxColumn(Math.min(e.line, model.getLineCount())) })));
    if (errors && errors.length) { const d = current.onDidChangeModelContent(() => { window.monaco.editor.setModelMarkers(model, 'ilab', []); d.dispose(); }); }
  }
  /* Puts the cursor on a line of the open editor; returns false when there is no Monaco (the caller then uses its textarea). */
  function goTo(line){
    if (!current) return false;
    current.revealLineInCenter(line); current.setPosition({lineNumber: line, column: 1}); current.focus();
    return true;
  }

  return {attach, configure, mark, goTo, available: () => load().then(Boolean)};
})();
