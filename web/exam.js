addStrings({
  es: {
    sections: 'Secciones', minutes: 'min', total: 'Tiempo total', fresh: 'Empezar de nuevo', config: 'Configuración',
    finishSec: 'Terminar sección', timeUp: 'Se acabó el tiempo de la sección.', seeReport: 'Ver reporte final',
    menuHint: 'Elige con qué sección empezar. Puedes seguir el orden que quieras y, al terminar una sección, vuelves a este menú.',
    stNew: 'Sin empezar', stOpen: 'En curso', stDone: 'Completada', stClosed: 'Cerrada', stTime: 'Tiempo agotado', leftTime: t => `quedan ${t}`,
    btnStart: 'Empezar', btnContinue: 'Continuar', btnReview: 'Revisar y editar', btnCloseSee: 'Cerrar y ver respuestas', toMenu: '← Menú de secciones',
    closeAsk: 'Al cerrar esta sección ya no podrás editarla y verás sus respuestas correctas. ¿Cerrarla?', closeYes: 'Sí, cerrar y ver las respuestas', keepOn: 'No, seguir',
    finishSim: 'Terminar simulacro y ver el reporte', finishYes: 'Sí, terminar el simulacro',
    finishSimAsk: (nNew, nOpen) => `${nNew ? (nNew === 1 ? 'Una sección sin empezar contará 0 %. ' : nNew + ' secciones sin empezar contarán 0 %. ') : ''}${nOpen ? (nOpen === 1 ? 'Una sección abierta se cerrará como la dejaste. ' : nOpen + ' secciones abiertas se cerrarán como las dejaste. ') : ''}¿Terminar el simulacro?`,
    sectionDone: 'Sección completada ✓. Mientras le quede tiempo puedes revisarla y editarla desde este menú.', closing: 'Cerrando las secciones y calificando…', notStartedTag: 'sin empezar',
    attemptOver: 'Este intento ya se terminó.',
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
    sections: 'Sections', minutes: 'min', total: 'Total time', fresh: 'Start over', config: 'Settings',
    finishSec: 'Finish section', timeUp: 'Section time is up.', seeReport: 'See final report',
    menuHint: 'Pick the section to start with. You can follow any order and, when you finish a section, you come back to this menu.',
    stNew: 'Not started', stOpen: 'In progress', stDone: 'Completed', stClosed: 'Closed', stTime: 'Time is up', leftTime: t => `${t} left`,
    btnStart: 'Start', btnContinue: 'Continue', btnReview: 'Review and edit', btnCloseSee: 'Close and see answers', toMenu: '← Section menu',
    closeAsk: 'Once closed you cannot edit this section any more and you will see its right answers. Close it?', closeYes: 'Yes, close it and show the answers', keepOn: 'No, keep going',
    finishSim: 'Finish simulation and see the report', finishYes: 'Yes, finish the simulation',
    finishSimAsk: (nNew, nOpen) => `${nNew ? (nNew === 1 ? 'One section not started will count 0 %. ' : nNew + ' sections not started will count 0 %. ') : ''}${nOpen ? (nOpen === 1 ? 'One open section will be closed as you left it. ' : nOpen + ' open sections will be closed as you left them. ') : ''}Finish the simulation?`,
    sectionDone: 'Section completed ✓. While it has time left you can review and edit it from this menu.', closing: 'Closing the sections and grading…', notStartedTag: 'not started',
    attemptOver: 'This attempt is already finished.',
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
let EXAM = null, idx = -1, RESULTS = [], WEAK = {}, endAt = 0, tick = null, menuTick = null, answers = {}, codeBest = {}, codeIdx = 0, problemCache = {}, stmtMode = store('stmtMode') === 'es' ? 'es' : 'en', hoverOn = !!store('hoverOn');
let ANS = {}, CB = {}, REPS = {};   // the answers and the best code scores of each section (by section number); the reports of the sections closed in this page
let PROG = [], progAt = 0;        // what the server says about every section (spec 0007) and when this page asked
let open = false;        // true while a section is on the screen being worked on
let runSaved = false;    // true once this attempt is stored in the history (persisted, so a reload cannot store it twice)
let reportPending = false;   // every section is closed and the result is complete: only the final report is left
let attemptId = null;    // random id of this attempt (mandatory): the server keeps the clock and what it grades under it; created the first time a section opens
const newAttemptId = () => [...crypto.getRandomValues(new Uint8Array(16))].map(b => b.toString(16).padStart(2, '0')).join('');
const withAttempt = o => ({...o, attempt: attemptId});
const progKey = () => 'exam:' + EID;
const isCode = sec => !!sec.items.length && sec.items[0].type === 'code';
const examApi = path => '/api/exams/' + encodeURIComponent(EXAM.id) + path;
/* Progress survives a reload. The clocks, which sections are completed or closed and the grades live on the server; the browser keeps what it needs to
   show them again: the attempt, the results of the closed sections and the answers and code scores of every section. */
function saveProg(){
  store(progKey(), {v: 2, attempt: attemptId, RESULTS, WEAK, ANS, CB, sent: runSaved, report: reportPending});
}
/* What an earlier version of this page saved (one section at a time, `idx`) is read as if it had been saved by this one. */
function hydrate(){
  const p = store(progKey());
  if (!p || typeof p.attempt !== 'string') return;
  attemptId = p.attempt; RESULTS = Array.isArray(p.RESULTS) ? p.RESULTS : []; WEAK = p.WEAK || {}; runSaved = !!p.sent;
  if (p.v === 2) { ANS = p.ANS || {}; CB = p.CB || {}; reportPending = !!p.report; return; }
  reportPending = Number.isInteger(p.idx) && p.idx === EXAM.sections.length;
  if (Number.isInteger(p.idx) && p.idx >= 0 && p.idx < EXAM.sections.length && p.endAt) { ANS[p.idx] = p.answers || {}; CB[p.idx] = p.codeBest || {}; }
}

/* Both Finish buttons (the one in the sticky bar and the one after the last question) share one state. */
function setFinishDisabled(v){ document.querySelectorAll('#finishBtn, .finishBtn2').forEach(b => { b.disabled = v; }); }

function fatal(msg){ $('fatal').style.display = ''; $('fatal').textContent = msg; }

async function load(){
  try { EXAM = await api('/api/exams/' + encodeURIComponent(EID) + '?lang=' + lang); }
  catch (e) { return fatal(T('notFound')); }
  document.title = EXAM.title ? EXAM.title + ' · Interview Lab' : 'Interview Lab';
  hydrate();
  showMenu();
}

function modeLabel(c){ return `${c.seniority.toUpperCase()} · ${c.language}${c.version ? (c.language === 'java' ? ' ' + c.version : ' 3.' + c.version) : ''}`; }

/* ---------------- the section menu (spec 0007): every section with its state, in any order ---------------- */
function menuHtml(finished){
  const rows = EXAM.sections.map((s, i) => {
    const p = PROG[i] || {state: 'new'}, r = RESULTS[i], pct = p.pct != null ? p.pct : (r ? Math.round(100 * r.pct) : null);
    let chip, info = '', btns = '';
    if (p.state === 'new') {
      chip = `<span class="chip st-new">${esc(T('stNew'))}</span>`; info = s.minutes + ' ' + esc(T('minutes'));
      if (!finished) btns = `<button data-act="start" data-i="${i}">${esc(T('btnStart'))}</button>`;
    } else if (p.state === 'open') {
      chip = `<span class="chip st-open">${esc(T('stOpen'))}</span>`; info = `<span data-left="${i}"></span>`;
      if (!finished) btns = `<button data-act="continue" data-i="${i}">${esc(T('btnContinue'))}</button>`;
    } else if (p.state === 'done') {
      chip = `<span class="chip st-done">✓ ${esc(T('stDone'))}</span>`; info = `<span data-left="${i}"></span>`;
      if (!finished) btns = `<button data-act="review" data-i="${i}">${esc(T('btnReview'))}</button>` + (isCode(s) ? '' : `<button data-act="close" data-i="${i}">${esc(T('btnCloseSee'))}</button>`);
    } else {
      chip = `<span class="chip ${p.reason === 'time' ? 'st-time' : 'st-closed'}">${esc(T(p.reason === 'time' ? 'stTime' : 'stClosed'))}</span>`; info = pct != null ? pct + ' %' : '';
    }
    return `<div class="item"><div><b>${i + 1}. ${esc(s.title)}</b> <span class="muted">· ${s.items.length}</span><br>${chip}<span class="muted">${info}</span></div><div class="row" style="margin:0">${btns}</div></div>`;
  }).join('');
  const allSet = PROG.length && PROG.every(p => p.state === 'done' || p.state === 'closed');
  const main = reportPending || finished ? `<button class="primary" data-act="report">${esc(T('seeReport'))}</button>`
    : `<button class="${allSet ? 'primary' : ''}" data-act="finish">${esc(T('finishSim'))}</button>`;
  return `<h2>${esc(T('config'))}</h2>${EXAM.title ? '<h3>' + esc(EXAM.title) + '</h3>' : ''}<p class="muted">${esc(modeLabel(EXAM.config))} · ${esc(T('total'))}: <b>${EXAM.total_minutes} ${esc(T('minutes'))}</b></p>
    <p class="muted">${esc(finished ? T('attemptOver') : T('menuHint'))}</p><div id="menuNote"></div><div class="list">${rows}</div>
    ${EXAM.notes.length ? `<div class="note"><b>${esc(T('notes'))}:</b> ${esc(EXAM.notes.map(n => n.text).join(' '))}</div>` : ''}
    <div id="menuAsk"></div><div class="row">${main}${attemptId ? `<button data-act="fresh">${esc(T('fresh'))}</button>` : ''}</div>`;
}
function setNote(text){ const el = $('menuNote'); if (el) el.innerHTML = text ? `<div class="note ok">${esc(text)}</div>` : ''; }
function updateMenuTimes(){
  let over = false;
  document.querySelectorAll('[data-left]').forEach(el => {
    const p = PROG[Number(el.dataset.left)], left = p ? p.remaining_ms - (Date.now() - progAt) : 0;
    el.textContent = T('leftTime')(fmtTime(left));
    if (left <= 0) over = true;
  });
  if (over) { clearInterval(menuTick); showMenu(T('timeUp')); }     // a time is over: the menu asks the server again, which closes that section
}
async function showMenu(note){
  if (Assessment.is(EXAM)) return Assessment.start(EXAM, {problemFor, fatal});   // a general coding assessment has its own pre-screen, runner and report (assessment.js)
  hideTip(); clearInterval(tick); clearInterval(menuTick);
  open = false; idx = -1;
  document.body.classList.remove('coding'); $('runner').style.display = 'none'; $('report').style.display = 'none'; $('fatal').style.display = 'none'; $('start').style.display = '';
  let finished = false;
  if (attemptId) {
    try { const out = await api(examApi('/progress?attempt=' + attemptId)); PROG = out.sections; finished = out.finished; }
    catch (e) { return fatal(e.message); }
  } else PROG = EXAM.sections.map((s, i) => ({section: i, state: 'new', minutes: s.minutes, remaining_ms: null, used_min: 0}));
  progAt = Date.now();
  if (!finished) for (const p of PROG) {                          // a section whose time ran out while this page was elsewhere is graded now, as it was left
    if (p.state === 'closed' && !RESULTS[p.section]) { try { await closeSection(p.section, true); } catch (e) { return fatal(e.message); } }
  }
  RESULTS.forEach((r, i) => { if (r && PROG[i] && PROG[i].state !== 'new') r.used = PROG[i].used_min; });
  if (!finished && !reportPending && PROG.length && PROG.every((p, i) => p.state === 'closed' && RESULTS[i])) { reportPending = true; saveProg(); }   // every section is closed: the simulation is over
  if (reportPending && !runSaved) saveRun();                      // make sure the run reaches the history even if the report is never opened
  $('start').innerHTML = menuHtml(finished); setNote(note);
  updateMenuTimes(); menuTick = setInterval(updateMenuTimes, 1000);
}
$('start').addEventListener('click', e => {
  const b = e.target.closest('[data-act]'); if (!b) return;
  const i = Number(b.dataset.i), act = b.dataset.act;
  if (act === 'start' || act === 'continue' || act === 'review') return openSection(i);
  if (act === 'close') return askClose(i);
  if (act === 'closeYes') return closeAndSee(i);
  if (act === 'finish') return askFinishSim();
  if (act === 'finishYes') return finishSimulation();
  if (act === 'askNo') { $('menuAsk').innerHTML = ''; return; }
  if (act === 'report') return showReport();
  if (act === 'fresh') return startOver();
});
function askClose(i){
  $('menuAsk').innerHTML = `<div class="note"><b>${i + 1}. ${esc(EXAM.sections[i].title)}</b> — ${esc(T('closeAsk'))}<div class="row"><button class="primary" data-act="closeYes" data-i="${i}">${esc(T('closeYes'))}</button><button data-act="askNo">${esc(T('keepOn'))}</button></div></div>`;
}
function askFinishSim(){
  const nNew = PROG.filter(p => p.state === 'new').length, nOpen = PROG.filter(p => p.state === 'open' || p.state === 'done').length;
  $('menuAsk').innerHTML = `<div class="note">${esc(T('finishSimAsk')(nNew, nOpen))}<div class="row"><button class="primary" data-act="finishYes">${esc(T('finishYes'))}</button><button data-act="askNo">${esc(T('keepOn'))}</button></div></div>`;
}
function startOver(){
  store(progKey(), null); RESULTS = []; WEAK = {}; ANS = {}; CB = {}; REPS = {}; runSaved = false; reportPending = false; attemptId = null; epoch++; saving = null;
  showMenu();
}

/* ---------------- one section on the screen ---------------- */
function drawSteps(){
  $('steps').innerHTML = EXAM.sections.map((s, i) => { const st = (PROG[i] || {}).state;
    return `<span class="${i === idx ? 'cur' : (st === 'done' || st === 'closed' ? 'done' : '')}">${i + 1}. ${esc(s.title)}</span>`; }).join('');
}

async function openSection(i){
  if (!attemptId) { attemptId = newAttemptId(); saveProg(); }
  // The SERVER owns the clock: it fixes the deadline the first time a section opens and reports what is left, so reloading, leaving or coming back
  // cannot buy more time.
  let left, over;
  try { const st = await post(examApi('/start'), {section: i, attempt: attemptId}); left = st.remaining_ms; over = st.expired; }
  catch (e) { return fatal(e.message); }
  if (over) { try { await closeSection(i, true); } catch (e) { return fatal(e.message); } return showMenu(T('timeUp')); }
  idx = i; open = true; codeIdx = 0; clearInterval(menuTick);
  answers = ANS[i] || (ANS[i] = {}); codeBest = CB[i] || (CB[i] = {});
  if (PROG[i] && PROG[i].state === 'new') PROG[i].state = 'open';
  hideTip();
  const sec = EXAM.sections[idx], code = isCode(sec);
  $('start').style.display = 'none'; $('report').style.display = 'none'; $('runner').style.display = '';
  document.body.classList.toggle('coding', code);
  $('steps').parentElement.style.display = '';
  $('finishBtn').style.display = ''; $('finishBtn').textContent = T('finishSec'); setFinishDisabled(false);
  $('menuBtn').style.display = ''; $('menuBtn').textContent = T('toMenu'); $('timer').style.display = '';
  $('secTitle').textContent = sec.title;
  drawSteps();
  endAt = Date.now() + left;
  saveProg();
  clearInterval(tick);
  $('timer').textContent = fmtTime(left); $('timer').classList.toggle('low', left < 120000);
  tick = setInterval(() => {
    const remaining = endAt - Date.now();
    $('timer').textContent = fmtTime(remaining); $('timer').classList.toggle('low', remaining < 120000);
    if (remaining <= 0) { clearInterval(tick); timeUp(); }
  }, 500);
  if (code) renderCode(); else { renderQuestions(); pushDraft(); }
}
/* Takes what is on the screen into memory and sends it to the server: the answers of a question section, the code of a code section. */
async function leaveWork(){
  if (!open) return;
  clearInterval(tick);
  if (isCode(EXAM.sections[idx])) {
    saveDraft();
    if (grading) { try { await grading; } catch (e) {} }     // a submission sent in time still counts: wait for its grade
    if (WS) { WS.destroy(); WS = null; }
  } else {
    answers = ANS[idx] = collectAnswers();
    clearTimeout(draftTimer); draftTimer = null;
    await sendDraft(false);
  }
  open = false; saveProg();
}
/* The person is done with the section: it is marked completed and the menu comes back. It is NOT closed: it can be reviewed and edited while its time lasts. */
async function completeSection(){
  if (!open) return;
  const i = idx;
  setFinishDisabled(true);
  await leaveWork();
  try { await post(examApi('/complete'), withAttempt({section: i})); }
  catch (e) {                                                  // most likely its time ran out meanwhile: the menu shows the real state
    await showMenu();
    if (PROG[i] && PROG[i].state === 'closed') return setNote(T('timeUp'));
    return fatal(e.message);
  }
  showMenu(T('sectionDone'));
}
/* Back to the menu without finishing: the section stays as it was (a completed one stays completed), and its clock keeps running. */
async function leaveSection(){
  if (!open) return showMenu();
  const i = idx, wasDone = !!PROG[i] && PROG[i].state === 'done';
  await leaveWork();
  if (wasDone) { try { await post(examApi('/complete'), withAttempt({section: i})); } catch (e) { /* its time ran out: the menu closes it */ } }
  showMenu();
}
async function timeUp(){
  const i = idx;
  await leaveWork();
  try { await closeSection(i, true); } catch (e) { return fatal(e.message); }
  showMenu(T('timeUp'));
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
    const f2 = $('body').querySelector('.finishBtn2'); if (f2) f2.onclick = () => completeSection();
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
let WS = null;            // the open workspace of a code section (workspace.js)
async function renderCode(){
  const sec = EXAM.sections[idx], it = sec.items[codeIdx];
  if (WS) { WS.destroy(); WS = null; }
  $('body').innerHTML = `<div class="card"><p class="muted">${esc(T('loading'))}</p></div>`;
  let p; try { p = await problemFor(it.id); } catch (e) { return fatal(e.message); }
  const tabs = sec.items.map((x, i) => `<button data-i="${i}" class="${i === codeIdx ? 'primary' : ''}">${esc(T('problem'))} ${i + 1}${codeBest[x.key] ? ' · ' + Math.round(100 * codeBest[x.key].score / codeBest[x.key].max) + '%' : ''}</button>`).join(' ');
  $('body').innerHTML = `<div class="card"><div class="row" style="margin-top:0">${tabs}</div></div><div id="wsHost" style="--ws-top:330px"></div>`;
  $('body').querySelectorAll('[data-i]').forEach(b => b.onclick = () => { saveDraft(); codeIdx = Number(b.dataset.i); renderCode(); });
  WS = Workspace.mount($('wsHost'), {                       // a simulation: Run is there, hints, theory and solution are not
    problem: p, mode: 'exam',
    submit: async code => {
      grading = post('/api/grade', withAttempt({problem: p.id, code, lang, exam: EXAM.id}));
      try {
        const r = await grading; recordCode(it.key, r); drawSteps();
        const tb = $('body').querySelector('[data-i="' + codeIdx + '"]'); if (tb) tb.textContent = T('problem') + ' ' + (codeIdx + 1) + ' · ' + Math.round(100 * codeBest[it.key].score / codeBest[it.key].max) + '%';
        return r;
      } finally { grading = null; }
    }
  });
}
let grading = null;      // the code submission being graded right now, if any: closing the section waits for it
/* The server keeps the latest answers too (debounced), so a section whose time ran out is graded as it was left. */
let draftTimer = null, draftQueue = Promise.resolve();
function sendDraft(keepalive){
  if (!open) return draftQueue;
  const body = JSON.stringify({section: idx, answers, attempt: attemptId});
  // one request at a time and in order, so an older answer sheet can never overwrite a newer one on the server
  draftQueue = draftQueue.then(() => api(examApi('/answers'), {method: 'POST', headers: {'Content-Type': 'application/json'}, body, keepalive})).catch(() => {});
  return draftQueue;
}
function pushDraft(){ clearTimeout(draftTimer); draftTimer = setTimeout(() => { draftTimer = null; sendDraft(false); }, 500); }
addEventListener('pagehide', () => { if (draftTimer) { clearTimeout(draftTimer); draftTimer = null; sendDraft(true); } });   // do not lose the last change when the tab closes
/* What is saved for the open code exercise is the workspace's business (its draft in this browser); the exam only asks it to save now. */
function saveDraft(){ if (WS) WS.persist(); }
function recordCode(key, r){
  const prev = codeBest[key];
  if (prev && r.score <= prev.score) return;
  const cats = {};
  r.tests.forEach(t => { const c = cats[t.category] || (cats[t.category] = {p: 0, n: 0}); c.n++; if (t.passed) c.p++; });
  codeBest[key] = {score: r.score, max: r.max, passed: r.tests.filter(t => t.passed).length, total: r.tests.length, cats};
  if (open) saveProg();               // a grade that lands after the section was closed must not overwrite its saved state
}
/* ---------------- closing a section and finishing the simulation ---------------- */
/* The result of a code section, from the best graded submission of each exercise (the ones never submitted count 0 of their points). */
async function codeRec(i, sec){
  let s = 0, m = 0, pass = 0, tot = 0; const cats = {}, best = CB[i] || {};
  const bump = (c, p, n) => { const a = cats[c] || (cats[c] = {p: 0, n: 0}); a.p += p; a.n += n; };
  sec.items.forEach(it => { const b = best[it.key]; if (!b) return; m += b.max; s += b.score; pass += b.passed; tot += b.total; Object.entries(b.cats).forEach(([c, v]) => bump(c, v.p, v.n)); });
  for (const it of sec.items) { if (!best[it.key]) { try { const p = await problemFor(it.id); m += p.tests.reduce((a, t) => a + t.points, 0); tot += p.tests.length; p.tests.forEach(t => bump(t.category, 0, 1)); } catch (e) {} } }
  return {module: sec.module, title: sec.title, score: s, max: Math.max(m, 1), pct: m ? s / m : 0, weak: [], done: pass, total: tot, cats, missed: []};
}
function questionRec(sec, rep){
  const byKey = {}; sec.items.forEach(i => { byKey[i.key] = i; });
  const missed = rep.items.filter(r => !r.correct).map(r => { const it = byKey[r.key] || {};
    return {section: sec.title, q: it.q || ((it.topic ? it.topic + ': ' : '') + String(it.code || '').split('\n')[0]), expected: r.expected, explanation: r.explanation, tags: r.tags || [], sources: r.sources || []}; });
  return {module: sec.module, title: sec.title, score: rep.score, max: Math.max(rep.max, 1), pct: rep.max ? rep.score / rep.max : 0, weak: rep.weak || [], done: rep.score, total: rep.max, cats: {}, missed};
}
/* Closes a section on the server (graded once: asking again returns the first report) and keeps its result. `auto`: its time ran out. */
async function closeSection(i, auto){
  if (RESULTS[i]) return {rec: RESULTS[i], rep: REPS[i] || null};
  const sec = EXAM.sections[i];
  let rec, rep = null;
  if (isCode(sec)) {
    rec = await codeRec(i, sec);
    try { await post(examApi('/section'), {section: i, answers: {}, lang, attempt: attemptId}); } catch (e) {}   // closes it on the server's clock
  } else {
    rep = await post(examApi('/section'), withAttempt({section: i, answers: ANS[i] || {}, lang}));
    ANS[i] = rep.answers || ANS[i] || {};                        // show what the server graded (it used the saved answers if time was up)
    rec = questionRec(sec, rep);
    (rep.weak || []).forEach(w => { WEAK[w] = (WEAK[w] || 0) + 1; });
    REPS[i] = rep;
  }
  const p = PROG[i];
  rec.allotted = sec.minutes; rec.used = auto ? sec.minutes : ((p && p.used_min) || 0);
  RESULTS[i] = rec; saveProg();
  return {rec, rep};
}
/* "Close and see answers": the section is closed for good and its right answers and explanations are shown. */
async function closeAndSee(i){
  let out;
  try { out = await closeSection(i, false); } catch (e) { return fatal(e.message); }
  if (!out.rep) return showMenu();                              // closed before and the page no longer holds its report: the final report has it
  const sec = EXAM.sections[i];
  idx = i; answers = ANS[i] || {}; open = false; clearInterval(menuTick); clearInterval(tick);
  $('start').style.display = 'none'; $('report').style.display = 'none'; $('runner').style.display = '';
  document.body.classList.remove('coding'); $('steps').parentElement.style.display = 'none';
  $('secTitle').textContent = sec.title + ' — ' + T('results'); $('timer').style.display = 'none'; $('finishBtn').style.display = 'none';
  $('menuBtn').style.display = ''; $('menuBtn').textContent = T('toMenu');
  window.scrollTo(0, 0);
  renderQuestions(out.rep);
}
const zeroRec = (i) => { const s = EXAM.sections[i]; return {module: s.module, title: s.title, score: 0, max: 1, pct: 0, weak: [], done: 0, total: s.items.length, cats: {}, missed: [], used: 0, allotted: s.minutes, notStarted: true}; };
/* Every opened section is closed as it was left and a section never opened counts 0 %: then the final report. */
async function finishSimulation(){
  clearInterval(menuTick);
  if (!attemptId) { attemptId = newAttemptId(); saveProg(); }
  $('start').innerHTML = `<div class="a-grading" aria-busy="true"><h3>${esc(T('closing'))}</h3><div class="skel" style="height:10px;width:60%"></div></div>`;
  try {
    for (let i = 0; i < EXAM.sections.length; i++) {
      if (RESULTS[i]) continue;
      if (!PROG[i] || PROG[i].state === 'new') RESULTS[i] = zeroRec(i);
      else await closeSection(i, false);
    }
    const out = await api(examApi('/progress?attempt=' + attemptId));          // the time used of each section is measured by the server
    out.sections.forEach((p, i) => { if (RESULTS[i] && p.state !== 'new') RESULTS[i].used = p.used_min; });
  } catch (e) { await showMenu(); return fatal(e.message); }
  reportPending = true; saveProg();
  showReport();
}

function dashFromResults(){
  const secs = EXAM.sections.map((s, i) => { const r = RESULTS[i]; if (!r) return null;
    return {title: (r.title || s.title) + (r.notStarted ? ' · ' + T('notStartedTag') : ''), pct: Math.round(100 * r.pct), done: r.done || 0, total: r.total || 0, used: r.used || 0, allotted: r.allotted || s.minutes}; }).filter(Boolean);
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
const onAnswer = () => { if (open && !$('body').querySelector('#code')) { answers = ANS[idx] = collectAnswers(); saveProg(); pushDraft(); } };
$('body').addEventListener('change', onAnswer);
$('body').addEventListener('input', onAnswer);
$('finishBtn').onclick = () => completeSection();
$('menuBtn').onclick = () => (open ? leaveSection() : showMenu());
(async function init(){
  await renderChrome('exam', () => { location.reload(); });          // no menu item is marked: a simulation is not the home page
  if (!EID) return fatal(T('notFound'));
  load();
})();
