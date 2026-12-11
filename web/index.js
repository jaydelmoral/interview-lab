/* Free practice: pick a problem, practice in learn mode (hints, theory, solution) or interview mode (a clock, no aids). The editor, Run, Submit and
   the console are the shared workspace (workspace.js); this page owns the problem list, the mode, the clock and the list of attempts. */
const I18N = {
  es: {
    catalog: '← Catálogo', start: 'Iniciar prueba', restart: 'Reiniciar tiempo', timeUp: 'Se acabó el tiempo: envía lo que tengas.', attempts: 'Tus intentos',
    modeLearn: 'Aprender', modeInterview: 'Entrevista', modeLearnTip: 'Con pistas, teoría y solución; sin reloj', modeInterviewTip: 'Con reloj y sin ayudas, como la prueba real',
    quizIntro: 'Escribe exactamente lo que imprimirá cada fragmento, o el nombre de la excepción si lanza una. Sin ejecutar nada, como en una llamada técnica. Si imprime varias líneas, escribe una por línea.',
    yourAnswer: 'Tu respuesta', verify: 'Verificar respuestas', verifying: 'Verificando…', right: 'Correcto.', expected: 'Esperado:',
    quizSum: (s, m, p) => `${s}/${m} correctas (${p}%). Las falladas son tu lista de estudio.`, err: 'Error',
    mCoding: 'Programación', mSql: 'SQL', mContainers: 'Docker y Kubernetes', mMicro: 'Microservicios', mOther: 'Otros', mine: 'Mis problemas', hintsN: n => (n === 1 ? '1 pista' : n + ' pistas'), locale: 'es-MX'
  },
  en: {
    catalog: '← Catalog', start: 'Start test', restart: 'Restart timer', timeUp: 'Time is up: submit what you have.', attempts: 'Your attempts',
    modeLearn: 'Learn', modeInterview: 'Interview', modeLearnTip: 'With hints, theory and solution; no clock', modeInterviewTip: 'With a clock and no aids, like the real test',
    quizIntro: 'Write exactly what each snippet will print, or the name of the exception if it throws one. Run nothing, as in a technical call. If it prints several lines, write one per line.',
    yourAnswer: 'Your answer', verify: 'Check answers', verifying: 'Checking…', right: 'Correct.', expected: 'Expected:',
    quizSum: (s, m, p) => `${s}/${m} correct (${p}%). The ones you missed are your study list.`, err: 'Error',
    mCoding: 'Coding', mSql: 'SQL', mContainers: 'Docker and Kubernetes', mMicro: 'Microservices', mOther: 'Other', mine: 'My problems', hintsN: n => (n === 1 ? '1 hint' : n + ' hints'), locale: 'en-US'
  }
};
addStrings(I18N);
let LIST = [], problem = null, WS = null, timerId = null, endAt = null, mode = store('wsMode') === 'interview' ? 'interview' : 'learn', loadSeq = 0, hints = 0;
const MODULES = {coding: 'mCoding', 'sql-lab': 'mSql', 'containers-lab': 'mContainers', 'microservices-lab': 'mMicro'};

function applyLang(){
  document.documentElement.lang = lang;
  $('catLink').textContent = T('catalog');
  $('modeLearn').textContent = T('modeLearn'); $('modeInterview').textContent = T('modeInterview');
  $('modeLearn').title = T('modeLearnTip'); $('modeInterview').title = T('modeInterviewTip');
  $('startBtn').textContent = timerId ? T('restart') : T('start');
  if (LIST.length) drawList($('sel').value);                                                         // the labels carry words of the page's language
}
function drawMode(){
  $('modeLearn').classList.toggle('on', mode === 'learn'); $('modeInterview').classList.toggle('on', mode === 'interview');
  $('modeLearn').setAttribute('aria-pressed', mode === 'learn'); $('modeInterview').setAttribute('aria-pressed', mode === 'interview');
  $('timer').style.display = $('startBtn').style.display = mode === 'interview' && problem && problem.kind !== 'quiz' ? '' : 'none';
  if (mode === 'learn') stopTimer();
}
function setMode(m){
  mode = m; store('wsMode', m); drawMode();
  if (WS) WS.setMode(m);
}

/* The drop-down: a group per module, and inside each, the exercises from easy to hard and, within a level, from the shortest to the longest (spec 0017). */
const SEL_BUTTON = '<button type="button"><selectedcontent></selectedcontent></button>';          // where the browser lets the page draw the select, its closed face shows the chosen option as it is (dot included); elsewhere the parser drops it
function drawList(keep){
  const opt = p => `<option value="${esc(p.id)}">${exLabelHtml(p)}</option>`;                        // escaped inside; the symbol is a span that the stylesheet can draw as a dot
  const groups = {};
  LIST.forEach(p => { const k = p.source === 'user' ? 'mine' : (MODULES[p.module] || 'mOther'); (groups[k] || (groups[k] = [])).push(p); });
  const order = ['mCoding', 'mSql', 'mMicro', 'mContainers', 'mOther', 'mine'].filter(k => groups[k]);
  $('sel').innerHTML = SEL_BUTTON + order.map(k => `<optgroup label="${esc(T(k))}">${groups[k].sort(exOrder).map(opt).join('')}</optgroup>`).join('');
  if (keep) $('sel').value = keep;
}
async function loadList(keep){
  LIST = await api('/api/problems');
  const list = LIST;
  drawList();
  $('sel').onchange = () => loadProblem($('sel').value);
  const wanted = new URLSearchParams(location.search).get('p');
  const ok = id => id && list.some(p => p.id === id);
  const id = ok(wanted) ? wanted : ok(keep) ? keep : ok(store('last')) ? store('last') : list[0].id;
  $('sel').value = id; loadProblem(id);
}

function renderQuiz(){
  $('wsHost').style.display = 'none';
  const qc = $('quizCard'); qc.style.display = 'block';
  qc.innerHTML = '<h3>' + esc(problem.title) + '</h3><p>' + esc(T('quizIntro')) + '</p>' + problem.questions.map((q, i) => `<div class="q" data-id="${esc(q.id)}"><div class="cat">${i + 1}. ${esc(q.topic)}</div>
    <pre class="qcode"><code>${esc(q.code)}</code></pre>
    <textarea class="qans" spellcheck="false" autocapitalize="off" autocomplete="off" placeholder="${esc(T('yourAnswer'))}"></textarea><div class="qres"></div></div>`).join('')
    + `<div class="row"><button class="primary" id="quizBtn">${esc(T('verify'))}</button><span class="muted" id="quizStatus"></span></div>`;
  $('quizBtn').onclick = submitQuiz;
}

function pushHistory(pct, usedHints){
  const h = store('hist:' + problem.id) || [];
  h.push({when: new Date().toLocaleString(T('locale'), {dateStyle: 'short', timeStyle: 'short'}), pct, hints: usedHints || 0});
  store('hist:' + problem.id, h.slice(-20)); renderHistory();
}

async function submitQuiz(){
  const answers = {};
  document.querySelectorAll('#quizCard .q').forEach(d => { answers[d.dataset.id] = d.querySelector('.qans').value; });
  $('quizBtn').disabled = true; $('quizStatus').textContent = T('verifying');
  try {
    const r = await post('/api/quiz', {problem: problem.id, answers, lang});
    r.results.forEach(x => {
      const box = document.querySelector(`#quizCard .q[data-id="${x.id}"] .qres`);
      box.className = 'qres ' + (x.correct ? 'ok' : 'no');
      box.innerHTML = x.correct ? '✅ ' + esc(T('right')) + ' ' + esc(x.explanation)
        : '❌ ' + esc(T('expected')) + ' <code>' + esc(x.expected).replace(/\n/g, ' ⏎ ') + '</code><br>' + esc(x.explanation);
    });
    const pct = Math.round(100 * r.score / r.max);
    $('quizStatus').textContent = T('quizSum')(r.score, r.max, pct);
    pushHistory(pct, 0);
  } catch (e) { $('quizStatus').textContent = T('err') + ': ' + e.message; }
  $('quizBtn').disabled = false;
}

async function loadProblem(id){
  const mine = ++loadSeq;
  store('last', id);
  if (WS) { WS.destroy(); WS = null; }
  stopTimer(); hideTip();
  $('quizCard').style.display = 'none'; $('wsHost').style.display = ''; $('wsHost').innerHTML = Workspace.skeleton();
  let p;
  try { p = await api('/api/problems/' + encodeURIComponent(id) + '?lang=' + lang); }
  catch (e) { if (mine === loadSeq) $('wsHost').innerHTML = `<div class="card err">${esc(T('err'))}: ${esc(e.message)}</div>`; return; }
  if (mine !== loadSeq) return;                         // the person picked another problem while this one was loading
  problem = p; hints = 0;
  $('timer').textContent = String(p.time_limit_min).padStart(2, '0') + ':00'; $('timer').classList.remove('low');
  drawMode(); renderHistory();
  if (p.kind === 'quiz') { renderQuiz(); return; }
  WS = Workspace.mount($('wsHost'), {
    problem: p, mode,
    submit: async code => {
      const used = endAt ? Math.round((Date.now() - (endAt - p.time_limit_min * 60000)) / 1000) : null;
      const r = await post('/api/grade', {problem: p.id, code, lang});
      if (used !== null) r.used_s = used;
      pushHistory(r.max ? Math.round(100 * r.score / r.max) : 0, WS ? WS.hintsUsed() : 0);
      return r;
    },
    onModeChange: setMode
  });
}

function startTimer(){
  stopTimer();
  endAt = Date.now() + problem.time_limit_min * 60000;
  timerId = setInterval(() => {
    const left = Math.max(0, endAt - Date.now());
    $('timer').textContent = fmtTime(left);
    $('timer').classList.toggle('low', left < 120000);
    if (left === 0) { stopTimer(); $('timer').textContent = T('timeUp'); }
  }, 500);
  $('startBtn').textContent = T('restart');
}
function stopTimer(){ if (timerId) clearInterval(timerId); timerId = null; endAt = null; if ($('startBtn')) $('startBtn').textContent = T('start'); }

function renderHistory(){
  const h = (problem && store('hist:' + problem.id)) || [];
  const box = $('history');
  if (!h.length) { box.style.display = 'none'; return; }
  box.style.display = 'block';
  box.innerHTML = '<h2>' + esc(T('attempts')) + '</h2>' + h.map(x => `<span>${esc(x.when)} · ${x.pct}%${x.hints ? ' · ' + esc(T('hintsN')(x.hints)) : ''}</span>`).join('');
}

$('startBtn').onclick = startTimer;
$('modeLearn').onclick = () => setMode('learn');
$('modeInterview').onclick = () => setMode('interview');
renderChrome('practice', () => { applyLang(); loadList(problem && problem.id); }).then(() => { applyLang(); drawMode(); loadList(); });
