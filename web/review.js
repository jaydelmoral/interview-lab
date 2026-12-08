/* Review what I missed (spec 0016): the questions the person missed in their simulations, gathered across all of them (GET /api/review), and a way to the
   exercises attempted and not solved (the catalog already lists them). The page writes nothing to the server; the view (section, topic, missed more than once)
   lives in the address, so a reload, the back button or a bookmark brings the same list back. */
addStrings({
  es: {
    eyebrow: 'Repasar', title: 'Repasa lo que fallaste', sub: 'Las preguntas de tus simulacros que has fallado, juntas: las que fallas una y otra vez salen primero. Abre una para ver la respuesta y la explicación.',
    loading: 'Cargando…', loadErr: 'No se pudo cargar tu repaso',
    sumQ: n => (n === 1 ? '1 pregunta para repasar' : n + ' preguntas para repasar'), sumRep: n => (n === 1 ? '1 la fallaste en más de un simulacro' : n + ' las fallaste en más de un simulacro'),
    sumEx: n => (n === 1 ? '1 ejercicio sin resolver' : n + ' ejercicios sin resolver'),
    exT: 'Ejercicios sin resolver', exN: n => (n === 1 ? '1 ejercicio que intentaste y todavía no resuelves.' : n + ' ejercicios que intentaste y todavía no resuelves.'),
    exNone: 'No tienes ejercicios intentados sin resolver.', exGo: 'Verlos en el catálogo',
    section: 'Sección', allSections: 'Todas las secciones', topics: 'Temas frecuentes', repeated: 'Falladas más de una vez', clear: 'Limpiar filtros', showing: (n, t) => `Mostrando ${n} de ${t}`,
    noneT: 'Ninguna pregunta coincide', noneP: 'Prueba con otro filtro o quítalos.', capped: (n, t) => `son las ${n} más falladas de ${t}`,
    emptyT: 'Aún no hay preguntas falladas', emptyP: 'Cuando termines un simulacro, las preguntas que falles aparecerán aquí para repasarlas.', emptyCta: 'Crear un simulacro',
    times: n => `fallada ${n} veces`, last: d => `última vez: ${d}`, answer: 'Respuesta correcta', why: 'Explicación', noWhy: 'Esta pregunta no tiene explicación.',
    practice: 'Practicar', practiceN: (t, n) => `${t} · ${n === 1 ? '1 ejercicio' : n + ' ejercicios'}`
  },
  en: {
    eyebrow: 'Review', title: 'Review what you missed', sub: 'The questions you have missed in your simulations, together: the ones you keep missing come first. Open one to see the answer and the explanation.',
    loading: 'Loading…', loadErr: 'Your review could not be loaded',
    sumQ: n => (n === 1 ? '1 question to review' : n + ' questions to review'), sumRep: n => (n === 1 ? '1 missed in more than one simulation' : n + ' missed in more than one simulation'),
    sumEx: n => (n === 1 ? '1 unsolved exercise' : n + ' unsolved exercises'),
    exT: 'Unsolved exercises', exN: n => (n === 1 ? '1 exercise you tried and have not solved yet.' : n + ' exercises you tried and have not solved yet.'),
    exNone: 'You have no attempted exercise left unsolved.', exGo: 'See them in the catalog',
    section: 'Section', allSections: 'All sections', topics: 'Frequent topics', repeated: 'Missed more than once', clear: 'Clear filters', showing: (n, t) => `Showing ${n} of ${t}`,
    noneT: 'No question matches', noneP: 'Try another filter or remove them.', capped: (n, t) => `the ${n} most missed of ${t}`,
    emptyT: 'No missed questions yet', emptyP: 'When you finish a simulation, the questions you miss will show up here to review.', emptyCta: 'Build a simulation',
    times: n => `missed ${n} times`, last: d => `last time: ${d}`, answer: 'Correct answer', why: 'Explanation', noWhy: 'This question has no explanation.',
    practice: 'Practise', practiceN: (t, n) => `${t} · ${n === 1 ? '1 exercise' : n + ' exercises'}`
  }
});

/* ---- pure rules: cleaning what the server sends and what the address says, and the filters (the browser tests call them with data of their own) ---- */
const RV_MAX_SECTION = 120, RV_MAX_TOPIC = 60, RV_TOP_TOPICS = 10, RV_PRACTICE = 2;
const RV_DEFAULT = {section: '', topic: '', repeated: false};
const RV_DAY = /^\d{4}-\d{2}-\d{2}$/;

/* The questions as the page uses them: only well-formed ones survive, with their texts as texts. */
const rvClean = list => (Array.isArray(list) ? list : []).filter(q => q && typeof q.question === 'string' && q.question).map(q => ({
  section: typeof q.section === 'string' ? q.section : '', question: q.question, expected: typeof q.expected === 'string' ? q.expected : '',
  explanation: typeof q.explanation === 'string' ? q.explanation : '', tags: (Array.isArray(q.tags) ? q.tags : []).filter(t => typeof t === 'string' && t),
  times: Number.isInteger(q.times) && q.times > 0 ? q.times : 1, last: typeof q.last_seen === 'string' && RV_DAY.test(q.last_seen) ? q.last_seen : ''
}));
/* A view from anything (the address): only known shapes survive; `repeated` is on only for true or '1'. */
function rvSane(o){
  const v = {...RV_DEFAULT};
  if (!o || typeof o !== 'object') return v;
  if (typeof o.section === 'string') v.section = o.section.slice(0, RV_MAX_SECTION);
  if (typeof o.topic === 'string') v.topic = o.topic.slice(0, RV_MAX_TOPIC);
  v.repeated = o.repeated === true || o.repeated === '1';
  return v;
}
const rvMatches = (q, v) => (!v.section || q.section === v.section) && (!v.topic || q.tags.includes(v.topic)) && (!v.repeated || q.times > 1);
const rvSelect = (list, v) => list.filter(q => rvMatches(q, v));
const rvIsDefault = v => v.section === RV_DEFAULT.section && v.topic === RV_DEFAULT.topic && v.repeated === RV_DEFAULT.repeated;
/* The topics that appear among the questions, the most frequent first (and by name when they tie). */
function rvTopics(list){
  const count = {};
  for (const q of list) for (const t of new Set(q.tags)) count[t] = (count[t] || 0) + 1;
  return Object.keys(count).sort((a, b) => count[b] - count[a] || a.localeCompare(b));
}

/* ---- the view lives in the address ---- */
function rvRead(){ return rvSane(Object.fromEntries(new URLSearchParams(location.search))); }
function rvWrite(){
  const q = new URLSearchParams();
  if (view.section) q.set('section', view.section);
  if (view.topic) q.set('topic', view.topic);
  if (view.repeated) q.set('repeated', '1');
  const s = q.toString();
  try { history.replaceState(null, '', location.pathname + (s ? '?' + s : '')); } catch (e) { /* the address is a convenience */ }
}

/* ---- the page ---- */
let QS = [], TOTAL = 0, SECTIONS = [], TOPICS = [], ATTEMPTED = null, TAG_EX = null, view = {...RV_DEFAULT}, READY = false;

function shell(){
  $('root').innerHTML = `<div class="card rv-sum" id="rvSum"></div><section class="card rv-ex" id="rvEx" aria-labelledby="rvExT" hidden></section>
    <div id="rvBody"><div class="card rv-ctl"><div class="rv-fields"><select id="rvSection"></select>
      <div class="chips" id="rvFlags" role="group"></div><button type="button" id="rvClear"></button></div></div>
    <div class="rv-topics" id="rvTopics"></div>
    <div class="muted rv-count" id="rvCount" role="status" aria-live="polite"></div>
    <div id="rvList"></div></div><div id="rvEmpty" hidden></div>`;
  $('rvFlags').innerHTML = '<button type="button" class="chip" id="rvRepeated" aria-pressed="false"></button>';
  $('rvSection').onchange = () => { view.section = $('rvSection').value; render(); };
  $('rvRepeated').onclick = () => { view.repeated = !view.repeated; render(); };
  $('rvTopics').onclick = e => { const b = e.target.closest('[data-topic]'); if (b) toggleTopic(b.dataset.topic); };
  $('rvList').onclick = e => {
    const b = e.target.closest('[data-topic]');
    if (b) { toggleTopic(b.dataset.topic); focusTopic(); return; }
    if (e.target.closest('#rvClear2')) clearAll();
  };
  $('rvClear').onclick = clearAll;
}
function toggleTopic(t){ view.topic = view.topic === t ? '' : t; render(); }
function clearAll(){ view = {...RV_DEFAULT}; syncControls(); render(); $('rvSection').focus(); }
function focusTopic(){ const b = $('rvTopics').querySelector('[aria-pressed="true"]'); (b || $('rvSection')).focus(); }
function syncControls(){ $('rvSection').value = view.section; }

function labels(){
  const opt = (v, t) => `<option value="${esc(v)}">${esc(t)}</option>`;
  $('rvSection').innerHTML = opt('', T('allSections')) + SECTIONS.map(s => opt(s, s)).join('');
  $('rvSection').setAttribute('aria-label', T('section'));
  $('rvFlags').setAttribute('aria-label', T('repeated'));
  $('rvClear').textContent = T('clear');
  syncControls();
}

function renderSummary(){
  const repeated = QS.filter(q => q.times > 1).length;
  const parts = [`<b>${esc(T('sumQ')(QS.length))}</b>`, QS.length ? `<span class="muted">${esc(T('sumRep')(repeated))}</span>` : '', ATTEMPTED === null ? '' : `<span class="muted">${esc(T('sumEx')(ATTEMPTED))}</span>`];
  $('rvSum').innerHTML = parts.filter(Boolean).join(' ');
  const box = $('rvEx');
  box.hidden = ATTEMPTED === null;                                                                      // without the progress there is nothing to say about exercises
  if (ATTEMPTED === null) { box.innerHTML = ''; return; }
  box.innerHTML = `<div><h2 class="rv-ex-t" id="rvExT">${esc(T('exT'))}</h2><p class="rv-ex-p">${esc(ATTEMPTED ? T('exN')(ATTEMPTED) : T('exNone'))}</p></div>`
    + (ATTEMPTED ? `<a class="btn primary" id="rvExGo" href="/catalog?state=attempted&amp;sort=recent">${esc(T('exGo'))}</a>` : '');
}

/* One question: a card that opens to its answer and explanation; its topics filter the list, and a topic that has exercises offers them. */
function cardHtml(q, dates){
  const day = q.last ? dates.format(new Date(q.last + 'T00:00:00Z')) : '';
  const meta = [q.times > 1 ? T('times')(q.times) : '', day ? T('last')(day) : ''].filter(Boolean).join(' · ');
  const tags = q.tags.map(t => `<button type="button" class="chip tag${t === view.topic ? ' hit' : ''}" data-topic="${esc(t)}">${esc(t)}</button>`).join('');
  const practice = TAG_EX ? q.tags.filter(t => TAG_EX.get(t)).slice(0, RV_PRACTICE).map(t =>
    `<a class="rv-go" href="/catalog?topic=${encodeURIComponent(t)}">${esc(T('practice'))}: ${esc(T('practiceN')(t, TAG_EX.get(t)))}</a>`).join('') : '';
  return `<details class="rv"><summary><span class="rv-q"><span class="rv-sec">${esc(q.section)}</span>${esc(q.question)}</span><span class="rv-meta${q.times > 1 ? ' rep' : ''}">${esc(meta)}</span></summary>
    <div class="rv-body"><p class="rv-a"><b>${esc(T('answer'))}:</b> ${esc(q.expected)}</p><p class="rv-e"><b>${esc(T('why'))}:</b> ${esc(q.explanation || T('noWhy'))}</p>
      ${tags ? `<div class="rv-tags">${tags}</div>` : ''}${practice ? `<div class="rv-practice">${practice}</div>` : ''}</div></details>`;
}

function renderTopics(){
  const top = TOPICS.slice(0, RV_TOP_TOPICS), items = !view.topic || top.includes(view.topic) ? top : top.concat([view.topic]);
  $('rvTopics').innerHTML = items.length ? `<span class="muted">${esc(T('topics'))}:</span>` + items.map(t =>
    `<button type="button" class="chip tag${t === view.topic ? ' hit' : ''}" data-topic="${esc(t)}" aria-pressed="${t === view.topic}">${esc(t)}</button>`).join('') : '';
}

function render(){
  rvWrite();
  $('rvBody').hidden = !QS.length; $('rvEmpty').hidden = !!QS.length;
  if (!QS.length) {                                                                                       // nothing missed yet: say how it will fill (the controls stay, hidden)
    $('rvEmpty').innerHTML = `<div class="card empty"><h3>${esc(T('emptyT'))}</h3><p class="muted">${esc(T('emptyP'))}</p><div class="row" style="justify-content:center"><a class="btn primary lg" href="/#crear">${esc(T('emptyCta'))}</a></div></div>`;
    return;
  }
  const dates = new Intl.DateTimeFormat(lang, {dateStyle: 'medium', timeZone: 'UTC'});
  const rows = rvSelect(QS, view), repeatedBase = rvSelect(QS, {...view, repeated: false}).filter(q => q.times > 1).length;
  const b = $('rvRepeated');
  b.textContent = `${T('repeated')} (${repeatedBase})`; b.classList.toggle('hit', view.repeated); b.setAttribute('aria-pressed', String(view.repeated));
  $('rvClear').disabled = rvIsDefault(view);
  renderTopics();
  $('rvCount').textContent = T('showing')(rows.length, QS.length) + (TOTAL > QS.length ? ' · ' + T('capped')(QS.length, TOTAL) : '');
  $('rvList').innerHTML = rows.length ? rows.map(q => cardHtml(q, dates)).join('')
    : `<div class="card empty"><h3>${esc(T('noneT'))}</h3><p class="muted">${esc(T('noneP'))}</p><div class="row" style="justify-content:center"><button type="button" id="rvClear2">${esc(T('clear'))}</button></div></div>`;
}

function applyLang(){
  document.documentElement.lang = lang;
  document.title = 'Interview Lab · ' + T('eyebrow');
  document.querySelectorAll('[data-t]').forEach(el => { el.textContent = T(el.dataset.t); });
  if (!READY) { if ($('rvLoading')) $('rvLoading').textContent = T('loading'); return; }
  labels(); renderSummary(); render();
}

/* What was missed, and what the person did with the exercises (only to count the unsolved ones and to know which topics have exercises). */
async function load(){
  const [found, prog, list] = await Promise.all([api('/api/review'), api('/api/progress').catch(() => null), api('/api/problems').catch(() => null)]);
  QS = rvClean(found && found.questions);
  TOTAL = found && Number.isInteger(found.total) ? found.total : QS.length;
  SECTIONS = [...new Set(QS.map(q => q.section).filter(Boolean))].sort((a, b) => a.localeCompare(b));
  TOPICS = rvTopics(QS);
  const known = Array.isArray(list) ? new Set(list.map(p => p && p.id)) : null;
  ATTEMPTED = prog && prog.exercises && known ? Object.keys(prog.exercises).filter(id => known.has(id) && prog.exercises[id] && prog.exercises[id].state === 'attempted').length : null;
  TAG_EX = null;
  if (Array.isArray(list)) {
    TAG_EX = new Map();
    for (const p of list) for (const t of new Set(Array.isArray(p && p.tags) ? p.tags.filter(x => typeof x === 'string') : [])) TAG_EX.set(t, (TAG_EX.get(t) || 0) + 1);
  }
  if (view.section && !SECTIONS.includes(view.section)) view.section = '';                              // what the address names must exist
  if (view.topic && !TOPICS.includes(view.topic)) view.topic = '';
}

(async function init(){
  await renderChrome('review', applyLang);
  applyLang();
  view = rvRead();
  try { await load(); } catch (e) { $('root').innerHTML = `<div class="card err">${esc(T('loadErr'))}: ${esc(e.message)}</div>`; return; }
  shell(); READY = true; applyLang();
  addEventListener('pageshow', async e => {
    if (!e.persisted) return;
    try { await load(); labels(); renderSummary(); render(); } catch (err) { /* the page keeps what it had */ }
  });
})();
