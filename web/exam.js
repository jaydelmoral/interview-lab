addStrings({
  es: {
    sections: 'Secciones', minutes: 'min', total: 'Tiempo total', begin: 'Comenzar', resume: 'Continuar donde iba', fresh: 'Empezar de nuevo', config: 'Configuración',
    finishSec: 'Terminar sección', finishConfirm: 'Terminar esta sección ahora?', timeUp: 'Se acabó el tiempo de la sección.', next: 'Siguiente sección', seeReport: 'Ver reporte final',
    results: 'Resultado de la sección', yourAnswer: 'Tu respuesta', check: 'Corregir', expected: 'Esperado', right: 'Correcto', wrong: 'Incorrecto', show: 'Mostrar respuesta',
    know: 'Lo sabía', dont: 'No lo sabía', submit: 'Enviar y calificar', reset: 'Restaurar plantilla', resetConfirm: '¿Borrar tu código y restaurar la plantilla?', running: 'Compilando y ejecutando pruebas…',
    noCompile: 'No compiló.', why: 'Por qué falló', how: 'Cómo mejorar', best: 'Mejor puntaje', problem: 'Ejercicio', loading: 'Cargando…',
    reportTitle: 'Reporte final', overall: 'Resultado global', perSection: 'Por sección', weak: 'Temas a reforzar', none: 'Sin temas débiles detectados.', review: 'Repasa', good: 'Bien',
    retake: 'Repetir este simulacro', another: 'Crear otro simulacro', notes: 'Avisos', notFound: 'No se encontró ese simulacro.', quizHint: 'Escribe exactamente lo que imprimirá el fragmento, o el nombre de la excepción.',
    run: 'Ejecutar', runWait: 'Ejecutando…', yourQuery: 'Resultado de tu consulta', nRows: n => (n === 1 ? '1 fila' : n + ' filas'), cut: 'Se muestran solo las primeras filas.', noRun: 'La consulta no se pudo ejecutar.', noRead: 'El archivo no se pudo leer.', lesson: 'Lección', tablesT: 'Tablas de datos', sampleRows: 'Primeras filas', multiHint: 'Elige todas las correctas', singleHint: 'Elige una', score: 'Puntaje', expand: 'Ampliar editor', collapse: 'Mostrar enunciado', fontSmaller: 'Letra más pequeña', fontLarger: 'Letra más grande', split: 'Cambiar el ancho del enunciado',
    unverified: 'Sin verificar', unverifiedHint: 'Esta pregunta trata una función de una versión de Java que aún no se pudo ejecutar para comprobar la respuesta: contrástala con las fuentes.', draft: 'Borrador', draftHint: 'Pregunta escrita con IA, aún sin revisión humana: contrástala con las fuentes antes de fiarte.', sourcesLbl: 'Fuentes',
    saveFail: 'No se pudo guardar este simulacro en el historial. El reporte de abajo está completo; puedes reintentar el guardado.', saveRetry: 'Reintentar guardado', saveBusy: 'Guardando…', saveOk: 'Guardado en el historial.'
  },
  en: {
    sections: 'Sections', minutes: 'min', total: 'Total time', begin: 'Start', resume: 'Resume where I left off', fresh: 'Start over', config: 'Settings',
    finishSec: 'Finish section', finishConfirm: 'Finish this section now?', timeUp: 'Section time is up.', next: 'Next section', seeReport: 'See final report',
    results: 'Section result', yourAnswer: 'Your answer', check: 'Check', expected: 'Expected', right: 'Correct', wrong: 'Incorrect', show: 'Show answer',
    know: 'I knew it', dont: 'I did not know it', submit: 'Submit and grade', reset: 'Restore template', resetConfirm: 'Delete your code and restore the template?', running: 'Compiling and running tests…',
    noCompile: 'It did not compile.', why: 'Why it failed', how: 'How to improve', best: 'Best score', problem: 'Exercise', loading: 'Loading…',
    reportTitle: 'Final report', overall: 'Overall result', perSection: 'By section', weak: 'Topics to reinforce', none: 'No weak topics detected.', review: 'Review', good: 'Good',
    retake: 'Retake this simulation', another: 'Create another simulation', notes: 'Notes', notFound: 'That simulation was not found.', quizHint: 'Write exactly what the snippet prints, or the exception name.',
    run: 'Run', runWait: 'Running…', yourQuery: 'Your query result', nRows: n => (n === 1 ? '1 row' : n + ' rows'), cut: 'Only the first rows are shown.', noRun: 'The query could not run.', noRead: 'The file could not be read.', lesson: 'Lesson', tablesT: 'Data tables', sampleRows: 'First rows', multiHint: 'Pick all correct answers', singleHint: 'Pick one', score: 'Score', expand: 'Expand editor', collapse: 'Show statement', fontSmaller: 'Smaller font', fontLarger: 'Larger font', split: 'Resize the statement',
    unverified: 'Unverified', unverifiedHint: 'This question is about a feature of a Java version the answer could not be run against: check it against the sources.', draft: 'Draft', draftHint: 'AI-written question not yet reviewed by a human: check it against the sources before relying on it.', sourcesLbl: 'Sources',
    saveFail: 'This simulation could not be saved to the history. The report below is complete; you can retry saving.', saveRetry: 'Retry saving', saveBusy: 'Saving…', saveOk: 'Saved to the history.'
  }
});

const params = new URLSearchParams(location.search);
const EID = params.get('id');
let secStart = 0;
let EXAM = null, idx = -1, RESULTS = [], WEAK = {}, endAt = 0, tick = null, answers = {}, codeBest = {}, codeIdx = 0, problemCache = {}, stmtMode = store('stmtMode') === 'es' ? 'es' : 'en', hoverOn = !!store('hoverOn');
let open = false;        // true while the current section is being answered; false once it is closed
let runSaved = false;    // true once this attempt is stored in the history (persisted, so a reload cannot store it twice)
let attemptId = null;    // random id of this attempt (mandatory): the server keeps the clock and what it grades under it
const newAttemptId = () => [...crypto.getRandomValues(new Uint8Array(16))].map(b => b.toString(16).padStart(2, '0')).join('');
const withAttempt = o => ({...o, attempt: attemptId});
const progKey = () => 'exam:' + EID;
/* Progress survives a reload. A closed section is saved as "continue with the next one" (no deadline, no answers),
   so reloading can neither redo it nor look at its answers again; idx === sections.length means "go to the report". */
function saveProg(){
  store(progKey(), open || idx < 0
    ? {idx, RESULTS, WEAK, endAt, answers, codeBest, sent: runSaved, attempt: attemptId}
    : {idx: idx + 1, RESULTS, WEAK, endAt: 0, answers: {}, codeBest: {}, sent: runSaved, attempt: attemptId});
}

/* Both Finish buttons (the one in the sticky bar and the one after the last question) share one state. */
function setFinishDisabled(v){ document.querySelectorAll('#finishBtn, .finishBtn2').forEach(b => { b.disabled = v; }); }

function fatal(msg){ $('fatal').style.display = ''; $('fatal').textContent = msg; }

async function load(){
  try { EXAM = await api('/api/exams/' + encodeURIComponent(EID) + '?lang=' + lang); }
  catch (e) { return fatal(T('notFound')); }
  document.title = EXAM.title ? EXAM.title + ' · Interview Lab' : 'Interview Lab';
  showStart();
}

function modeLabel(c){ return `${c.seniority.toUpperCase()} · ${c.language}${c.version ? (c.language === 'java' ? ' ' + c.version : ' 3.' + c.version) : ''}`; }
function showStart(){
  $('runner').style.display = 'none'; $('report').style.display = 'none';
  const prog = store(progKey());
  const canResume = !!prog && typeof prog.attempt === 'string' && Number.isInteger(prog.idx) && prog.idx >= 0 && prog.idx <= EXAM.sections.length;
  const complete = canResume && prog.idx === EXAM.sections.length;   // every section is closed: only the report is left
  if (complete) { RESULTS = prog.RESULTS || []; WEAK = prog.WEAK || {}; runSaved = !!prog.sent; attemptId = prog.attempt; saveRun(); }   // make sure the run reaches the history even if the report is never opened
  const rows = EXAM.sections.map((s, i) => `<div class="item"><div><b>${i + 1}. ${esc(s.title)}</b> <span class="muted">· ${s.items.length}</span></div><span class="muted">${s.minutes} ${esc(T('minutes'))}</span></div>`).join('');
  $('start').style.display = '';
  $('start').innerHTML = `<h2>${esc(T('config'))}</h2>${EXAM.title ? '<h3>' + esc(EXAM.title) + '</h3>' : ''}<p class="muted">${esc(modeLabel(EXAM.config))} · ${esc(T('total'))}: <b>${EXAM.total_minutes} ${esc(T('minutes'))}</b></p>
    <div class="list">${rows}</div>
    ${EXAM.notes.length ? `<div class="note"><b>${esc(T('notes'))}:</b> ${esc(EXAM.notes.map(n => n.text).join(' '))}</div>` : ''}
    <div class="row"><button class="primary" id="beginBtn">${esc(complete ? T('seeReport') : canResume ? T('resume') : T('begin'))}</button>${canResume ? `<button id="freshBtn">${esc(T('fresh'))}</button>` : ''}</div>`;
  $('beginBtn').onclick = () => {
    if (!canResume) { RESULTS = []; WEAK = {}; runSaved = false; attemptId = newAttemptId(); return startSection(0); }
    RESULTS = prog.RESULTS || []; WEAK = prog.WEAK || {}; runSaved = !!prog.sent; attemptId = prog.attempt;
    if (complete) showReport(); else startSection(prog.idx, prog);
  };
  if (canResume) $('freshBtn').onclick = () => { store(progKey(), null); RESULTS = []; WEAK = {}; runSaved = false; attemptId = newAttemptId(); epoch++; saving = null; startSection(0); };
}

function drawSteps(){
  $('steps').innerHTML = EXAM.sections.map((s, i) => `<span class="${i === idx ? 'cur' : (RESULTS[i] ? 'done' : '')}">${i + 1}. ${esc(s.title)}</span>`).join('');
}

async function startSection(i, saved){
  // The SERVER owns the clock: it fixes the deadline the first time a section starts and reports what is left, so reloading
  // cannot buy more time.
  let left, over;
  try { const st = await post('/api/exams/' + encodeURIComponent(EXAM.id) + '/start', {section: i, attempt: attemptId}); left = st.remaining_ms; over = st.expired; }
  catch (e) { return fatal(e.message); }
  idx = i; open = true; codeIdx = 0;
  answers = (saved && saved.answers) || {}; codeBest = (saved && saved.codeBest) || {};   // restored when resuming this same section
  hideTip();
  const sec = EXAM.sections[idx], isCode = sec.items.length && sec.items[0].type === 'code';
  $('start').style.display = 'none'; $('report').style.display = 'none'; $('runner').style.display = '';
  document.body.classList.toggle('coding', !!isCode);
  $('finishBtn').textContent = T('finishSec'); setFinishDisabled(false);
  $('secTitle').textContent = sec.title;
  drawSteps();
  endAt = Date.now() + left;
  secStart = endAt - sec.minutes * 60000;   // reconstructed from the deadline, so it survives a page reload
  saveProg();
  clearInterval(tick);
  $('timer').textContent = fmtTime(left);
  if (over) {                               // time ran out while the page was closed: close the section as it was left and carry on
    if (!isCode) renderQuestions();
    return finishSection(true);
  }
  tick = setInterval(() => {
    const remaining = endAt - Date.now();
    $('timer').textContent = fmtTime(remaining); $('timer').classList.toggle('low', remaining < 120000);
    if (remaining <= 0) { clearInterval(tick); finishSection(true); }
  }, 500);
  if (isCode) renderCode(); else { renderQuestions(); pushDraft(); }
}

/* ---------------- question sections ---------------- */
function renderQuestions(results){
  const sec = EXAM.sections[idx], byKey = {};
  (results ? results.items : []).forEach(r => byKey[r.key] = r);
  $('body').innerHTML = '<div class="card">' + sec.items.map((it, n) => {
    const r = byKey[it.key], lock = results ? 'disabled' : '';
    const badge = (it.type === 'mcq' && it.review && it.review !== 'reviewed' ? ` <span class="chip" title="${esc(T('draftHint'))}">${esc(T('draft'))}</span>` : '') + (it.unverified ? ` <span class="chip" title="${esc(T('unverifiedHint'))}">${esc(T('unverified'))}</span>` : '');
    let h = `<div class="q" data-key="${esc(it.key)}"><div class="cat">${n + 1}. ${esc(it.topic || '')}${badge}</div>`;
    if (it.type === 'mcq') {
      h += `<p><b>${esc(it.q)}</b> <span class="muted">(${esc(T(it.multi ? 'multiHint' : 'singleHint'))})</span></p>` + (it.code ? `<pre class="qcode"><code>${esc(it.code)}</code></pre>` : '') + it.options.map((o, k) => {
        const cls = r ? ((r.expected_index || []).includes(k) ? 'right' : (answers[it.key] && [].concat(answers[it.key]).includes(k) ? 'wrong' : '')) : '';
        const chk = [].concat(answers[it.key] === undefined ? [] : answers[it.key]).includes(k) ? 'checked' : '';
        return `<label class="opt ${cls}"><input type="${it.multi ? 'checkbox' : 'radio'}" name="${esc(it.key)}" value="${k}" ${chk} ${lock}><span>${esc(o)}</span></label>`;
      }).join('');
    } else if (it.type === 'output') {
      h += `<p class="muted">${esc(T('quizHint'))}</p><pre class="qcode"><code>${esc(it.code)}</code></pre><textarea class="qans" style="min-height:56px;height:56px" spellcheck="false" ${lock}>${esc(answers[it.key] || '')}</textarea>`;
    } else {
      h += `<p><b>${esc(it.q)}</b></p><button class="showA" ${lock}>${esc(T('show'))}</button><div class="faceA muted" style="display:${results ? 'block' : 'none'};margin:8px 0">${esc(it.a)}</div>
        <div class="row selfr" style="display:${results ? 'none' : 'none'}"><label><input type="radio" name="${esc(it.key)}" value="know"> ${esc(T('know'))}</label><label><input type="radio" name="${esc(it.key)}" value="dont"> ${esc(T('dont'))}</label></div>`;
    }
    if (r) h += `<div class="qres ${r.correct ? 'ok' : 'err'}">${r.correct ? '✅ ' + esc(T('right')) : '❌ ' + esc(T('wrong'))}${r.correct ? '' : ' — ' + esc(T('expected')) + ': <code>' + esc(r.expected).replace(/\n/g, ' ⏎ ') + '</code>'}${r.explanation ? '<br>' + esc(r.explanation) : ''}${(r.sources || []).length ? '<br><span class="muted">' + esc(T('sourcesLbl')) + ': ' + r.sources.map(s => `<a href="${esc(safeUrl(s.url))}" target="_blank" rel="noopener noreferrer">${esc(s.title)}</a>`).join(' · ') + '</span>' : ''}</div>`;
    return h + '</div>';
  }).join('') + (results ? `<div class="row"><b>${esc(T('score'))}: ${results.score}/${results.max}</b></div>` : `<div class="row" style="justify-content:flex-end"><button class="finishBtn2">${esc(T('finishSec'))}</button></div>`) + '</div>';
  if (!results) {
    const f2 = $('body').querySelector('.finishBtn2'); if (f2) f2.onclick = () => finishSection(false);
    const reveal = btn => { const q = btn.closest('.q'); q.querySelector('.faceA').style.display = 'block'; q.querySelector('.selfr').style.display = 'flex'; btn.disabled = true; };
    $('body').querySelectorAll('.showA').forEach(btn => {
      btn.onclick = () => reveal(btn);
      // a self-assessment already chosen (restored after a reload) shows its card open with that choice marked
      const q = btn.closest('.q'), pick = answers[q.dataset.key];
      if (pick === 'know' || pick === 'dont') { reveal(btn); const r = q.querySelector(`input[value="${pick}"]`); if (r) r.checked = true; }
    });
  }
}
function collectAnswers(){
  const out = {};
  $('body').querySelectorAll('.q').forEach(q => {
    const key = q.dataset.key, ta = q.querySelector('textarea.qans');
    if (ta) { out[key] = ta.value; return; }
    const inputs = [...q.querySelectorAll('input')], checked = inputs.filter(i => i.checked);
    if (!inputs.length) return;
    if (inputs[0].type === 'checkbox') out[key] = checked.map(i => Number(i.value));
    else if (checked.length) out[key] = inputs[0].value === 'know' || inputs[0].value === 'dont' ? checked[0].value : Number(checked[0].value);
  });
  return out;
}

/* ---------------- code sections ---------------- */
async function problemFor(id){
  if (!problemCache[id]) problemCache[id] = await api('/api/problems/' + encodeURIComponent(id) + '?lang=' + lang);
  return problemCache[id];
}
async function renderCode(){
  const sec = EXAM.sections[idx], it = sec.items[codeIdx];
  $('body').innerHTML = `<div class="card"><p class="muted">${esc(T('loading'))}</p></div>`;
  let p; try { p = await problemFor(it.id); } catch (e) { return fatal(e.message); }
  const isSql = p.language === 'sql';
  const langName = {sql: 'SQL', yaml: 'YAML', dockerfile: 'Dockerfile'}[p.language] || 'Java';
  const tabs = sec.items.map((x, i) => `<button data-i="${i}" class="${i === codeIdx ? 'primary' : ''}">${esc(T('problem'))} ${i + 1}${codeBest[x.key] ? ' · ' + Math.round(100 * codeBest[x.key].score / codeBest[x.key].max) + '%' : ''}</button>`).join(' ');
  $('body').innerHTML = `<div class="card"><div class="row" style="margin-top:0">${tabs}</div></div>
    <div class="codeide" id="ide"><div class="card statement">
      <div class="row" style="margin:0 0 10px"><button id="trBtn"></button><label id="hoverLbl" class="muted"><input type="checkbox" id="hoverChk" style="width:auto"> <span id="hoverTxt"></span></label></div>
      <div id="stmt"></div>${isSql ? '<details class="fold sqlpane" open><summary><h3>' + esc(T('lesson')) + '</h3></summary><div id="lesson"></div></details><details class="fold sqlpane" open><summary><h3>' + esc(T('tablesT')) + '</h3></summary><div id="tables"></div></details>' : ''}</div>
    <div class="splitter" id="splitter" role="separator" aria-orientation="vertical" tabindex="0" aria-label="${esc(T('split'))}"></div>
    <div class="editorcol"><div class="card"><div class="row toolbar"><span class="muted">${langName}</span><span class="sp"></span>
      <button id="fontDn" aria-label="${esc(T('fontSmaller'))}">A−</button><button id="fontUp" aria-label="${esc(T('fontLarger'))}">A+</button><button id="expandBtn"></button></div>
      ${p.files ? '<div class="row ftabs" id="ftabs"></div>' : ''}
      <textarea id="code" spellcheck="false" autocapitalize="off" autocomplete="off" autocorrect="off" aria-label="code"></textarea>
      <div class="row">${isSql ? `<button id="runBtn">${esc(T('run'))}</button>` : ''}<button class="primary" id="submitBtn">${esc(T('submit'))}</button><button id="resetBtn">${esc(T('reset'))}</button><span class="muted" id="status"></span></div></div>
      <div id="runOut"></div><div id="result"></div></div></div>`;
  $('body').querySelectorAll('[data-i]').forEach(b => b.onclick = () => { saveDraft(); codeIdx = Number(b.dataset.i); renderCode(); });
  const drawStmt = () => {
    renderStatementInto($('stmt'), p, stmtMode, hoverOn);
    $('trBtn').textContent = stmtMode === 'es' ? T('original') : T('translate'); $('trBtn').disabled = !p.statement_es; $('trBtn').title = p.statement_es ? '' : T('noTr');
    $('hoverLbl').style.display = (stmtMode === 'en' && p.statement_es) ? '' : 'none'; $('hoverTxt').textContent = T('hover'); $('hoverChk').checked = hoverOn;
    if (isSql) { renderStatementInto($('lesson'), {statement: p.lesson || '', statement_es: p.lesson_es}, stmtMode, false); $('tables').innerHTML = (p.tables || []).map(sqlTable).join(''); }
  };
  drawStmt();
  $('trBtn').onclick = () => { stmtMode = stmtMode === 'es' ? 'en' : 'es'; store('stmtMode', stmtMode); hideTip(); drawStmt(); };
  $('hoverChk').onchange = () => { hoverOn = $('hoverChk').checked; store('hoverOn', hoverOn); drawStmt(); };
  MF = null;
  if (p.files) {                                  // a small project: tabs, given files are read-only, the others are saved and sent together
    let saved = null; try { saved = JSON.parse(store('draft:' + p.id)); } catch (e) { saved = null; }
    const buffers = {}; p.files.forEach(f => { buffers[f.name] = f.editable && saved && typeof saved[f.name] === 'string' ? saved[f.name] : f.content; });
    MF = {buffers, files: p.files, current: (p.files.find(f => f.editable) || p.files[0]).name};
    $('code').value = buffers[MF.current];
  } else $('code').value = store('draft:' + p.id) || p.starter;
  $('code').addEventListener('keydown', e => { if (e.key === 'Tab') { e.preventDefault(); const t = e.target, s = t.selectionStart; t.value = t.value.slice(0, s) + '    ' + t.value.slice(t.selectionEnd); t.selectionStart = t.selectionEnd = s + 4; } });
  $('code').addEventListener('input', saveDraft);
  /* IDE layout: draggable splitter, expandable editor, font size. All preferences are per browser (localStorage). */
  const ide = $('ide');
  let fs = Math.min(24, Math.max(11, Number(store('editorFont')) || 14)), monacoEditor = null;
  const applyFont = () => { if (monacoEditor) monacoEditor.updateOptions({fontSize: fs}); $('code').style.fontSize = fs + 'px'; store('editorFont', fs); };
  $('fontUp').onclick = () => { fs = Math.min(24, fs + 1); applyFont(); };
  $('fontDn').onclick = () => { fs = Math.max(11, fs - 1); applyFont(); };
  const drawExpand = () => { $('expandBtn').textContent = ide.classList.contains('xl') ? T('collapse') : T('expand'); };
  if (store('ideXl')) ide.classList.add('xl');
  drawExpand();
  $('expandBtn').onclick = () => { ide.classList.toggle('xl'); store('ideXl', ide.classList.contains('xl')); drawExpand(); };
  const setW = w => { const max = ide.clientWidth - 360; ide.style.setProperty('--stmt-w', Math.max(240, Math.min(max, w)) + 'px'); };
  const savedW = Number(store('ideStmtW')); if (savedW) setW(savedW);
  $('splitter').onpointerdown = e => {
    e.preventDefault(); $('splitter').setPointerCapture(e.pointerId);
    const move = ev => setW(ev.clientX - ide.getBoundingClientRect().left);
    const up = () => { $('splitter').removeEventListener('pointermove', move); $('splitter').removeEventListener('pointerup', up); store('ideStmtW', parseInt(getComputedStyle(ide).getPropertyValue('--stmt-w')) || 0); };
    $('splitter').addEventListener('pointermove', move); $('splitter').addEventListener('pointerup', up);
  };
  $('splitter').onkeydown = e => { if (e.key !== 'ArrowLeft' && e.key !== 'ArrowRight') return; e.preventDefault();
    const cur = $('ide').firstElementChild.getBoundingClientRect().width; setW(cur + (e.key === 'ArrowRight' ? 24 : -24)); store('ideStmtW', Math.round($('ide').firstElementChild.getBoundingClientRect().width)); };
  if (isSql) $('runBtn').onclick = async () => {
    saveDraft(); $('runBtn').disabled = true; $('status').textContent = T('runWait');
    try { showRun(await post('/api/sql/run', {problem: p.id, query: $('code').value})); $('status').textContent = ''; }
    catch (e) { $('status').textContent = T('err') + ': ' + e.message; }
    $('runBtn').disabled = false;
  };
  const drawTabs = () => { if (MF) $('ftabs').innerHTML = MF.files.map(f => `<button type="button" data-f="${esc(f.name)}" class="${f.name === MF.current ? 'primary' : ''}">${f.editable ? '' : '🔒 '}${esc(f.name)}</button>`).join(' '); };
  showFile = name => {                              // switch the visible file; the editor keeps one buffer per file
    const f = MF.files.find(x => x.name === name); if (!f) return;
    MF.buffers[MF.current] = $('code').value; MF.current = name; $('code').value = MF.buffers[name];
    $('code').readOnly = !f.editable; if (monacoEditor) monacoEditor.updateOptions({readOnly: !f.editable});
    drawTabs(); saveDraft();
  };
  if (MF) { drawTabs(); $('ftabs').onclick = e => { const b = e.target.closest('button[data-f]'); if (b) showFile(b.dataset.f); }; $('code').readOnly = !MF.files.find(f => f.name === MF.current).editable; }
  EditorKit.attach($('code'), p.language || 'java').then(ed => { monacoEditor = ed; if (MF && ed) ed.updateOptions({readOnly: !MF.files.find(f => f.name === MF.current).editable}); applyFont(); });   // optional Monaco; silently stays a textarea if not installed
  applyFont();
  $('resetBtn').onclick = () => { if (!confirm(T('resetConfirm'))) return; if (MF) { p.files.forEach(f => { MF.buffers[f.name] = f.content; }); showFile(MF.current); } else $('code').value = p.starter; };
  $('submitBtn').onclick = async () => {
    saveDraft(); $('submitBtn').disabled = true; $('status').textContent = T('running');
    try { grading = post('/api/grade', withAttempt({problem: p.id, code: codeText(), lang, exam: EXAM.id})); const r = await grading; recordCode(it.key, r); showCodeResult(r); $('status').textContent = ''; drawSteps(); const tb = $('body').querySelector('[data-i="' + codeIdx + '"]'); if (tb) tb.textContent = T('problem') + ' ' + (codeIdx + 1) + ' · ' + Math.round(100 * codeBest[it.key].score / codeBest[it.key].max) + '%'; }
    catch (e) { $('status').textContent = T('err') + ': ' + e.message; }
    grading = null; $('submitBtn').disabled = false;
  };
}
let grading = null;      // the code submission being graded right now, if any: closing the section waits for it
/* The server keeps the latest answers too (debounced), so a section whose time ran out is graded as it was left. */
let draftTimer = null, draftQueue = Promise.resolve();
function sendDraft(keepalive){
  if (!open) return;
  const body = JSON.stringify({section: idx, answers, attempt: attemptId});
  // one request at a time and in order, so an older answer sheet can never overwrite a newer one on the server
  draftQueue = draftQueue.then(() => api('/api/exams/' + encodeURIComponent(EXAM.id) + '/answers', {method: 'POST', headers: {'Content-Type': 'application/json'}, body, keepalive})).catch(() => {});
}
function pushDraft(){ clearTimeout(draftTimer); draftTimer = setTimeout(() => { draftTimer = null; sendDraft(false); }, 500); }
addEventListener('pagehide', () => { if (draftTimer) { clearTimeout(draftTimer); draftTimer = null; sendDraft(true); } });   // do not lose the last change when the tab closes
let MF = null, showFile = null;        // MF: the open multi-file exercise {buffers, files, current}
/* What is saved and sent for the open code exercise: its text, or for a small project a JSON object with the files that can be edited. */
function codeText(){
  if (!MF) return $('code').value;
  MF.buffers[MF.current] = $('code').value;
  const out = {}; MF.files.filter(f => f.editable).forEach(f => { out[f.name] = MF.buffers[f.name]; });
  return JSON.stringify(out);
}
function saveDraft(){ const c = $('code'); const it = EXAM.sections[idx].items[codeIdx]; if (c && it) store('draft:' + it.id, MF ? codeText() : c.value); }
function recordCode(key, r){
  const prev = codeBest[key];
  if (prev && r.score <= prev.score) return;
  const cats = {};
  r.tests.forEach(t => { const c = cats[t.category] || (cats[t.category] = {p: 0, n: 0}); c.n++; if (t.passed) c.p++; });
  codeBest[key] = {score: r.score, max: r.max, passed: r.tests.filter(t => t.passed).length, total: r.tests.length, cats};
  if (open) saveProg();               // a grade that lands after the section was closed must not overwrite its saved state
}
/* SQL helpers: the tables of the exercise's dataset, and the output of the Run button */
function sqlTable(t){
  const rows = t.sample && t.sample.rows ? t.sample.rows : [];
  return `<div class="sqltbl"><b>${esc(t.name)}</b> <span class="muted">${t.columns.map(c => esc(c.name) + ' <i>' + esc(c.type) + '</i>').join(' · ')}</span>
    ${rows.length ? `<table class="tbl"><thead><tr>${t.sample.columns.map(c => '<th>' + esc(c) + '</th>').join('')}</tr></thead><tbody>${rows.map(r => '<tr>' + r.map(v => '<td>' + esc(v === null ? 'NULL' : v) + '</td>').join('') + '</tr>').join('')}</tbody></table>` : ''}</div>`;
}
function showRun(r){
  if (!r.ok) { $('runOut').innerHTML = `<div class="card"><p><b>${esc(T('noRun'))}</b></p><div class="errbox">${esc(r.error)}</div></div>`; return; }
  $('runOut').innerHTML = `<div class="card"><h3>${esc(T('yourQuery'))} <span class="muted">· ${esc(T('nRows')(r.rows.length))} · ${r.ms} ms</span></h3>
    <div class="sqlout"><table class="tbl"><thead><tr>${r.columns.map(c => '<th>' + esc(c) + '</th>').join('')}</tr></thead><tbody>${r.rows.map(row => '<tr>' + row.map(v => '<td>' + (v === null ? '<i class="muted">NULL</i>' : esc(v)) + '</td>').join('') + '</tr>').join('')}</tbody></table></div>
    ${r.truncated ? `<p class="muted">${esc(T('cut'))}</p>` : ''}</div>`;
}
function showCodeResult(r){
  const pct = Math.round(100 * r.score / r.max);
  let h = `<div class="card"><h2>${esc(T('score'))}</h2><div style="font-size:26px;font-weight:800">${r.score}/${r.max} · ${pct}%</div>`;
  if (!r.compile.ok) h += `<p><b>${esc(T(r.problem && /^sql-/.test(r.problem) ? 'noRun' : r.problem && /^ctr-/.test(r.problem) ? 'noRead' : 'noCompile'))}</b></p><div class="errbox">${esc(r.compile.message)}</div>`;
  h += '<ul class="tests" style="margin-top:12px">' + r.tests.map(t => `<li class="${t.passed ? 'pass' : 'fail'}"><span class="muted">${esc(t.category)} · +${t.points} pts · ${t.ms} ms</span><br>${t.passed ? '✅' : '❌'} ${esc(t.title)}
    ${t.passed ? '' : `<div class="why"><span class="muted">${esc(t.detail)}</span><b>${esc(T('why'))}</b>${esc(t.fail_why)}<b>${esc(T('how'))}</b>${esc(t.fail_how)}</div>`}</li>`).join('') + '</ul></div>';
  $('result').innerHTML = h;
}

/* ---------------- finishing ---------------- */
function timeUsed(sec, auto){
  const used = auto ? sec.minutes : Math.min(sec.minutes, Math.max(0, (Date.now() - secStart) / 60000));
  return {used: Math.round(used * 10) / 10, allotted: sec.minutes};
}
async function finishSection(auto){
  if (!auto && !confirm(T('finishConfirm'))) return;
  clearInterval(tick); setFinishDisabled(true); $('fatal').style.display = 'none';
  open = false;
  const sec = EXAM.sections[idx];
  let rec;
  if (sec.items.length && sec.items[0].type === 'code') {
    saveDraft();
    if (grading) { try { await grading; } catch (e) {} }   // a submission sent in time still counts: wait for its grade before closing the section
    let s = 0, m = 0, pass = 0, tot = 0; const cats = {};
    const bump = (c, p, n) => { const a = cats[c] || (cats[c] = {p: 0, n: 0}); a.p += p; a.n += n; };
    sec.items.forEach(it => { const b = codeBest[it.key]; if (!b) return; m += b.max; s += b.score; pass += b.passed; tot += b.total; Object.entries(b.cats).forEach(([c, v]) => bump(c, v.p, v.n)); });
    for (const it of sec.items) { if (!codeBest[it.key]) { try { const p = await problemFor(it.id); m += p.tests.reduce((a, t) => a + t.points, 0); tot += p.tests.length; p.tests.forEach(t => bump(t.category, 0, 1)); } catch (e) {} } }
    try { await post('/api/exams/' + encodeURIComponent(EXAM.id) + '/section', {section: idx, answers: {}, lang, attempt: attemptId}); } catch (e) {}   // closes it on the server's clock
    rec = {module: sec.module, title: sec.title, score: s, max: Math.max(m, 1), pct: m ? s / m : 0, weak: [], done: pass, total: tot, cats, missed: [], ...timeUsed(sec, auto)};
    RESULTS[idx] = rec;
    $('body').innerHTML = `<div class="card"><h3>${esc(T('results'))}</h3><p style="font-size:24px;font-weight:800">${s}/${rec.max} · ${Math.round(100 * rec.pct)}%</p></div>`;
  } else {
    const ans = collectAnswers();
    try {
      const rep = await post('/api/exams/' + encodeURIComponent(EXAM.id) + '/section', withAttempt({section: idx, answers: ans, lang}));
      answers = rep.answers || ans; renderQuestions(rep);    // show what the server graded (it may have used the saved answers if time was up)
      const byKey = {}; sec.items.forEach(i => { byKey[i.key] = i; });
      const missed = rep.items.filter(r => !r.correct).map(r => { const it = byKey[r.key] || {};
        return {section: sec.title, q: it.q || ((it.topic ? it.topic + ': ' : '') + String(it.code || '').split('\n')[0]), expected: r.expected, explanation: r.explanation, tags: r.tags || [], sources: r.sources || []}; });
      rec = {module: sec.module, title: sec.title, score: rep.score, max: Math.max(rep.max, 1), pct: rep.max ? rep.score / rep.max : 0, weak: rep.weak || [], done: rep.score, total: rep.max, cats: {}, missed, ...timeUsed(sec, auto)};
      RESULTS[idx] = rec; (rep.weak || []).forEach(w => { WEAK[w] = (WEAK[w] || 0) + 1; });
    } catch (e) { open = true; setFinishDisabled(false); return fatal(e.message); }   // the answers are still on screen: let the user retry
  }
  if (auto) $('secTitle').textContent = sec.title + ' — ' + T('timeUp');
  drawSteps(); saveProg();           // open is false: this stores "continue with the next section"
  const last = idx === EXAM.sections.length - 1;
  if (last) saveRun();               // the run reaches the history now, whether or not the report is opened
  const nb = document.createElement('div'); nb.className = 'row'; nb.innerHTML = `<button class="primary" id="nextBtn">${esc(last ? T('seeReport') : T('next'))}</button>`;
  $('body').appendChild(nb);
  $('nextBtn').onclick = () => { window.scrollTo(0, 0); if (last) showReport(); else startSection(idx + 1); };
}

function dashFromResults(){
  const secs = EXAM.sections.map((s, i) => { const r = RESULTS[i]; if (!r) return null;
    return {title: r.title || s.title, pct: Math.round(100 * r.pct), done: r.done || 0, total: r.total || 0, used: r.used || 0, allotted: r.allotted || s.minutes}; }).filter(Boolean);
  const done = RESULTS.filter(Boolean);
  const overall = secs.length ? Math.round(secs.reduce((a, s) => a + s.pct, 0) / secs.length) : 0;
  const weak = [];
  secs.filter(s => s.pct < PASS_LINE).forEach(s => weak.push({label: s.title, kind: 'section', pct: s.pct, tip: T('tipSection')}));
  const cats = {};
  done.forEach(r => Object.entries(r.cats || {}).forEach(([c, v]) => { const a = cats[c] || (cats[c] = {p: 0, n: 0}); a.p += v.p; a.n += v.n; }));
  const catInfo = {'Problem solving': ['catPS', 'tipPS'], 'Reliability': ['catRel', 'tipRel'], 'Language knowledge': ['catLang', 'tipLang']};
  Object.entries(cats).filter(([, v]) => v.n > 0).forEach(([c, v]) => { const pct = Math.round(100 * v.p / v.n), info = catInfo[c];
    if (pct < 80 && info) weak.push({label: (lang === 'es' ? 'Código · ' : 'Code · ') + T(info[0]), kind: 'skill', pct, tip: T(info[1])}); });
  Object.entries(WEAK).sort((a, b) => b[1] - a[1]).slice(0, 5).forEach(([tag, n]) => weak.push({label: tag, kind: 'tag', count: n, tip: T('tipTag')}));
  return {sample: false, title: EXAM.title || modeLabel(EXAM.config), subtitle: '· ' + EXAM.total_minutes + ' ' + T('minutes'), overall, sections: secs,
    weak: weak.slice(0, 6), missed: done.flatMap(r => r.missed || [])};
}
/* Stores the finished attempt in the history exactly once: concurrent callers share one request, and a success is
   remembered in the saved progress so a reload cannot send it again. Resolves to true when the run is stored. */
let saving = null, epoch = 0;        // epoch changes on "start over", so a late answer for the old attempt is ignored
function saveRun(){
  if (runSaved) return Promise.resolve(true);
  if (saving) return saving;
  const mine = epoch, done = RESULTS.map((r, i) => r && {...r, section: i}).filter(Boolean);   // the server needs to know WHICH sections were finished
  saving = post('/api/exams/' + encodeURIComponent(EXAM.id) + '/finish', withAttempt({
    sections: done.map(r => ({section: r.section, module: r.module, title: r.title, score: Math.round(r.pct * 100), max: 100, pct: Math.round(r.pct * 1000) / 10, correct: r.done, total: r.total, used: r.used, allotted: r.allotted})),
    lang}))
    .then(() => { if (mine !== epoch) return false; runSaved = true; if (store(progKey())) saveProg(); return true; })
    .catch(() => false)
    .finally(() => { saving = null; });
  return saving;
}
function drawSaveNote(state){
  const el = $('saveNote'); if (!el) return;
  if (state === 'ok') { el.innerHTML = `<div class="note ok">${esc(T('saveOk'))}</div>`; return; }
  if (state === 'busy') { el.querySelector('button').disabled = true; el.querySelector('button').textContent = T('saveBusy'); return; }
  el.innerHTML = `<div class="note err"><b>${esc(T('saveFail'))}</b><div class="row"><button id="saveRetryBtn">${esc(T('saveRetry'))}</button></div></div>`;
  $('saveRetryBtn').onclick = async () => {       // retries only the save: the report stays as painted
    drawSaveNote('busy');
    if (await saveRun()) { store(progKey(), null); drawSaveNote('ok'); } else drawSaveNote('fail');
  };
}
let reportShown = false;
async function showReport(){
  if (reportShown) return;           // a double click must not paint the report twice
  reportShown = true;
  hideTip(); window.scrollTo(0, 0);
  clearInterval(tick); document.body.classList.remove('coding'); $('runner').style.display = 'none'; $('start').style.display = 'none'; $('report').style.display = '';
  $('report').innerHTML = `<div id="saveNote" class="noprint"></div><div class="section-head" style="margin:8px auto 26px"><span class="eyebrow">${esc(T('reportTitle'))}</span></div>` + renderDashboard(dashFromResults()) +
    `<div class="row noprint" style="justify-content:center;margin-top:24px"><button class="primary lg" id="retakeBtn">${esc(T('retake'))}</button><a class="btn lg" href="/">${esc(T('another'))}</a><button class="lg" id="printBtn">${esc(T('dPrint'))}</button></div>`;
  // retaking discards the saved progress, so it waits until the run is safely in the history
  $('retakeBtn').onclick = async () => { if (!await saveRun()) return drawSaveNote('fail'); store(progKey(), null); location.reload(); };
  $('printBtn').onclick = () => window.print();
  if (await saveRun()) store(progKey(), null); else drawSaveNote('fail');   // progress is kept on failure so a reload can retry
}

// Persist marked answers as they change, so a reload in the middle of a question section loses nothing
const onAnswer = () => { if (open && !$('body').querySelector('#code')) { answers = collectAnswers(); saveProg(); pushDraft(); } };
$('body').addEventListener('change', onAnswer);
$('body').addEventListener('input', onAnswer);
$('finishBtn').onclick = () => finishSection(false);
(async function init(){
  await renderChrome('home', () => { location.reload(); });
  if (!EID) return fatal(T('notFound'));
  load();
})();
