/* The catalog (spec 0013, ADR-0035): every exercise with the person's own state, search, filters and sort.
   The page joins two reads that already exist, /api/problems (what there is) and /api/progress (what the person did). It writes nothing to the
   server, and the view (search, filters, sort) lives in the address, so a reload, the back button or a bookmark brings the same list back.
   Spec 0015 adds a card with today's challenge, picked by the server (GET /api/daily); the page only writes it down, in its language. */
addStrings({
  es: {
    eyebrow: 'Catálogo', title: 'Todos los ejercicios', sub: 'Busca, filtra y ordena. Cada ejercicio muestra cómo vas: nuevo, intentado o resuelto, con tu mejor puntaje.',
    loading: 'Cargando…', loadErr: 'No se pudo cargar el catálogo', noProgress: 'No se pudo leer tu progreso: los ejercicios se muestran sin estado.',
    sumLine: (s, n) => `${s} de ${n} resueltos`, sumMore: (a, w) => `${a === 1 ? '1 intentado' : a + ' intentados'} · ${w === 1 ? '1 nuevo' : w + ' nuevos'}`,
    barLabel: (s, a, w) => `${s} resueltos, ${a} intentados, ${w} nuevos`, cont: 'Continuar:',
    searchPh: 'Buscar por título, tema o módulo…', search: 'Buscar', module: 'Módulo', allMods: 'Todos los módulos', difficulty: 'Dificultad', anyDiff: 'Toda dificultad',
    mCoding: 'Programación', mSql: 'SQL', mMicro: 'Microservicios', mContainers: 'Docker y Kubernetes', mOther: 'Otros', mMine: 'Mis problemas',
    dEasy: 'Fácil', dMedium: 'Media', dHard: 'Difícil',
    state: 'Estado', stAll: 'Todos', stNew: 'Nuevos', stAttempted: 'Intentados', stSolved: 'Resueltos', rNew: 'Nuevo', rAttempted: 'Intentado', rSolved: 'Resuelto',
    sortBy: 'Ordenar por', sortSuggested: 'Orden sugerido', sortTitle: 'Título (A–Z)', sortDifficulty: 'De fácil a difícil', sortTime: 'Más cortos primero',
    sortRecent: 'Recién practicados', sortOldest: 'Sin practicar primero',
    topics: 'Temas frecuentes', clear: 'Limpiar filtros', showing: (n, t) => `Mostrando ${n} de ${t}`,
    noneT: 'Ningún ejercicio coincide', noneP: 'Prueba con otra búsqueda o quita algún filtro.', min: 'min', attemptsN: n => (n === 1 ? '1 envío' : n + ' envíos'),
    viewsLabel: 'Vista', viewExercises: 'Ejercicios', viewPaths: 'Rutas',
    pathsIntro: 'Una ruta es una lista de ejercicios de un tema, ordenados de lo fácil a lo difícil. Sigue el orden o salta entre ellos: nada se bloquea.',
    pathsSum: (d, n) => `${d} de ${n} rutas completadas`, pathCount: n => (n === 1 ? '1 ejercicio' : n + ' ejercicios'),
    pathStart: 'Empezar:', pathNext: 'Seguir:', pathDone: '✓ Ruta completada', pathShow: 'Ver ejercicios', pathHide: 'Ocultar ejercicios',
    dailyT: 'Reto de hoy', dailyStart: 'Empezar el reto', dailyContinue: 'Seguir el reto', dailySolved: '✓ Resuelto hoy', dailySee: 'Ver el ejercicio', dailyWhy: 'Por qué hoy:',
    dailyDone: 'Buen trabajo. Mañana habrá otro reto.',
    rRetake: 'lo intentaste y todavía no lo resuelves.', rEasy: 'de lo que te falta, es de lo más fácil para empezar.',
    rWeak: (m, a) => `tu módulo más débil en simulacros es ${m}${a === null ? '' : ` (promedio ${a} %)`}.`, rTopics: ts => `Incluye temas que has fallado: ${ts.join(', ')}.`,
    streakOn: n => `Racha de ${n === 1 ? '1 día' : n + ' días'}: hoy ya cuenta.`, streakKeep: n => `Racha de ${n === 1 ? '1 día' : n + ' días'}: practica hoy para mantenerla.`,
    streakNone: 'Sin racha todavía: practica hoy para empezarla.'
  },
  en: {
    eyebrow: 'Catalog', title: 'Every exercise', sub: 'Search, filter and sort. Each exercise shows how you are doing: new, attempted or solved, with your best score.',
    loading: 'Loading…', loadErr: 'The catalog could not be loaded', noProgress: 'Your progress could not be read: the exercises are shown without a state.',
    sumLine: (s, n) => `${s} of ${n} solved`, sumMore: (a, w) => `${a} attempted · ${w} new`,
    barLabel: (s, a, w) => `${s} solved, ${a} attempted, ${w} new`, cont: 'Continue:',
    searchPh: 'Search by title, topic or module…', search: 'Search', module: 'Module', allMods: 'All modules', difficulty: 'Difficulty', anyDiff: 'Any difficulty',
    mCoding: 'Coding', mSql: 'SQL', mMicro: 'Microservices', mContainers: 'Docker and Kubernetes', mOther: 'Other', mMine: 'My problems',
    dEasy: 'Easy', dMedium: 'Medium', dHard: 'Hard',
    state: 'State', stAll: 'All', stNew: 'New', stAttempted: 'Attempted', stSolved: 'Solved', rNew: 'New', rAttempted: 'Attempted', rSolved: 'Solved',
    sortBy: 'Sort by', sortSuggested: 'Suggested order', sortTitle: 'Title (A–Z)', sortDifficulty: 'Easy to hard', sortTime: 'Shortest first',
    sortRecent: 'Latest practised', sortOldest: 'Never practised first',
    topics: 'Frequent topics', clear: 'Clear filters', showing: (n, t) => `Showing ${n} of ${t}`,
    noneT: 'No exercise matches', noneP: 'Try another search or remove a filter.', min: 'min', attemptsN: n => (n === 1 ? '1 submission' : n + ' submissions'),
    viewsLabel: 'View', viewExercises: 'Exercises', viewPaths: 'Paths',
    pathsIntro: 'A path is a list of exercises about one topic, from easier to harder. Follow the order or skip around: nothing is locked.',
    pathsSum: (d, n) => `${d} of ${n} paths completed`, pathCount: n => (n === 1 ? '1 exercise' : n + ' exercises'),
    pathStart: 'Start:', pathNext: 'Continue:', pathDone: '✓ Path completed', pathShow: 'Show exercises', pathHide: 'Hide exercises',
    dailyT: "Today's challenge", dailyStart: 'Start the challenge', dailyContinue: 'Continue the challenge', dailySolved: '✓ Solved today', dailySee: 'See the exercise', dailyWhy: 'Why today:',
    dailyDone: 'Nice work. There will be another challenge tomorrow.',
    rRetake: 'you tried it and have not solved it yet.', rEasy: 'among what you have left, it is one of the easiest to start with.',
    rWeak: (m, a) => `your weakest module in simulations is ${m}${a === null ? '' : ` (average ${a} %)`}.`, rTopics: ts => `It includes topics you have missed: ${ts.join(', ')}.`,
    streakOn: n => `${n === 1 ? '1-day' : n + '-day'} streak: today already counts.`, streakKeep: n => `${n === 1 ? '1-day' : n + '-day'} streak: practise today to keep it.`,
    streakNone: 'No streak yet: practise today to start one.'
  }
});

/* ---- what the page knows ---- */
const GROUPS = ['coding', 'sql-lab', 'microservices-lab', 'containers-lab', 'other', 'mine'];    // the order of the practice page's drop-down
const KNOWN = GROUPS.slice(0, 4);
const GROUP_KEY = {coding: 'mCoding', 'sql-lab': 'mSql', 'microservices-lab': 'mMicro', 'containers-lab': 'mContainers', other: 'mOther', mine: 'mMine'};
const DIFFS = ['easy', 'medium', 'hard'];
const DIFF_KEY = {easy: 'dEasy', medium: 'dMedium', hard: 'dHard'};
const STATES = ['new', 'attempted', 'solved'];
const STATE_CHIP = {'': 'stAll', new: 'stNew', attempted: 'stAttempted', solved: 'stSolved'};
const STATE_ROW = {new: 'rNew', attempted: 'rAttempted', solved: 'rSolved'};
const GLYPH = {new: '○', attempted: '◐', solved: '✓'};
const SORTS = ['suggested', 'title', 'difficulty', 'time', 'recent', 'oldest'];
const SORT_KEY = {suggested: 'sortSuggested', title: 'sortTitle', difficulty: 'sortDifficulty', time: 'sortTime', recent: 'sortRecent', oldest: 'sortOldest'};
const FILTERS = {q: '', module: '', difficulty: '', state: '', topic: '', sort: 'suggested'};     // what *Clear filters* resets
const VIEWS = ['exercises', 'paths'];
const DEFAULT = {...FILTERS, view: 'exercises', path: ''};
const PATH_ID = /^[a-z0-9][a-z0-9-]{0,39}$/;
const MAX_Q = 80, MAX_TOPIC = 60, TOP_TOPICS = 10;

/* ---- pure rules: the join, the search, the filters and the sorts (the browser tests call them with data of their own) ---- */
const norm = s => String(s == null ? '' : s).normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();
const groupOf = p => (p.source === 'user' ? 'mine' : KNOWN.includes(p.module) ? p.module : 'other');

/* One row per exercise: what the server lists, joined by id with the person's progress; no progress is `new`. `rank` keeps the suggested order: the practice
   page's drop-down, by module and inside each from easy to hard and from the shortest to the longest (spec 0017). */
function join(list, progress){
  const done = (progress && progress.exercises) || {};
  const place = new Map([...list].sort(exOrder).map((p, i) => [p, i]));
  return list.map(p => {
    const g = groupOf(p), pr = Object.prototype.hasOwnProperty.call(done, p.id) ? done[p.id] : null;
    return {p, g, pr, rank: GROUPS.indexOf(g) * 1e6 + place.get(p), state: pr && STATES.includes(pr.state) ? pr.state : 'new',
            tags: (Array.isArray(p.tags) ? p.tags : []).map(String), diff: DIFFS.includes(p.difficulty) ? p.difficulty : '', hay: ''};
  });
}
/* The text a search looks into, in the language of the page: title, topics, domain, module, difficulty. */
function reindex(rows){
  for (const r of rows) r.hay = norm([r.p.title, r.tags.join(' '), r.p.domain, r.p.id, T(GROUP_KEY[r.g]), r.diff ? T(DIFF_KEY[r.diff]) : '', exPlatform(r.p)].join(' '));
}
/* A view from anything (the address, the browser's memory): only known values survive. */
function sane(o){
  const v = {...DEFAULT};
  if (!o || typeof o !== 'object') return v;
  if (typeof o.q === 'string') v.q = o.q.slice(0, MAX_Q);
  if (GROUPS.includes(o.module)) v.module = o.module;
  if (DIFFS.includes(o.difficulty)) v.difficulty = o.difficulty;
  if (STATES.includes(o.state)) v.state = o.state;
  if (typeof o.topic === 'string') v.topic = o.topic.slice(0, MAX_TOPIC);
  if (SORTS.includes(o.sort)) v.sort = o.sort;
  if (VIEWS.includes(o.view)) v.view = o.view;
  if (typeof o.path === 'string' && PATH_ID.test(o.path)) v.path = o.path;
  return v;
}
const words = q => norm(q).split(/\s+/).filter(Boolean);
const matches = (r, v, ws) => (!v.module || r.g === v.module) && (!v.difficulty || r.diff === v.difficulty) && (!v.state || r.state === v.state)
  && (!v.topic || r.tags.includes(v.topic)) && ws.every(w => r.hay.includes(w));
const dRank = r => (r.diff ? DIFFS.indexOf(r.diff) : DIFFS.length);
const lastOf = r => (r.pr && typeof r.pr.last === 'string' ? r.pr.last : '');             // 'YYYY-MM-DD HH:MM:SS' sorts as text; never submitted is ''
const CMP = {
  suggested: (a, b) => a.rank - b.rank,
  title: (a, b) => a.p.title.localeCompare(b.p.title, lang, {sensitivity: 'base'}) || a.rank - b.rank,
  difficulty: (a, b) => dRank(a) - dRank(b) || a.rank - b.rank,
  time: (a, b) => (a.p.time_limit_min || 0) - (b.p.time_limit_min || 0) || a.rank - b.rank,
  recent: (a, b) => (lastOf(a) < lastOf(b) ? 1 : lastOf(a) > lastOf(b) ? -1 : 0) || a.rank - b.rank,      // newest first; never submitted, last
  oldest: (a, b) => (lastOf(a) < lastOf(b) ? -1 : lastOf(a) > lastOf(b) ? 1 : 0) || a.rank - b.rank       // never submitted first, then the longest ago
};
function select(rows, v){
  const ws = words(v.q);
  return rows.filter(r => matches(r, v, ws)).sort(CMP[v.sort] || CMP.suggested);
}
const isDefault = v => Object.keys(FILTERS).every(k => v[k] === FILTERS[k]);

/* ---- the paths (spec 0014): the page joins them with the same rows. A path's rows are its exercises that exist, in the path's order. ---- */
const pick = o => (o && typeof o === 'object' ? o[lang] || o.es || o.en || '' : '');                // a text in both languages: the page's, else the other one
const fmtMin = m => (m >= 60 ? Math.floor(m / 60) + ' h' + (m % 60 ? ' ' + (m % 60) + ' min' : '') : m + ' min');
function pathStats(rows){
  const solved = rows.filter(r => r.state === 'solved').length, attempted = rows.filter(r => r.state === 'attempted').length;
  return {total: rows.length, solved, attempted, fresh: rows.length - solved - attempted, minutes: rows.reduce((a, r) => a + (r.p.time_limit_min || 0), 0),
          next: rows.find(r => r.state !== 'solved') || null,                                   // the first that is not solved: an attempted one comes before the later ones
          started: solved + attempted > 0};
}

/* ---- today's challenge (spec 0015): what the card shows, from the server's answer and the rows of the page. Anything unexpected is dropped, never drawn. ---- */
const KINDS = ['retake', 'weak_module', 'start_easy'], TODAY_STATES = ['pending', 'tried', 'solved'];
function dailyView(d, byId){
  const c = d && d.challenge;
  if (!c || typeof c.id !== 'string' || !byId.has(c.id)) return null;                          // no challenge, or an exercise this catalog does not list
  const r = c.reason && typeof c.reason === 'object' ? c.reason : {};
  return {row: byId.get(c.id), state: TODAY_STATES.includes(c.today) ? c.today : 'pending', kind: KINDS.includes(r.kind) ? r.kind : 'start_easy',
          module: typeof r.module === 'string' ? r.module : '', title: typeof r.title === 'string' ? r.title : '', avg: Number.isFinite(r.avg) ? Math.round(r.avg) : null,
          topics: Array.isArray(r.topics) ? r.topics.filter(x => typeof x === 'string').slice(0, 3) : [],
          streak: Number.isInteger(d.streak) && d.streak > 0 ? d.streak : 0, active: d.active_today === true};
}

/* ---- the view lives in the address; the last one is remembered for a visit with no query ---- */
function readView(){
  const q = new URLSearchParams(location.search);
  return sane(q.toString() ? Object.fromEntries(q) : store('catalogView'));
}
function writeView(){
  const q = new URLSearchParams();
  for (const k of Object.keys(DEFAULT)) if (view[k] !== DEFAULT[k]) q.set(k, view[k]);
  const s = q.toString();
  try { history.replaceState(null, '', location.pathname + (s ? '?' + s : '')); } catch (e) { /* the address is a convenience */ }
  store('catalogView', view);
}

/* ---- the page ---- */
let ROWS = [], TOP = [], PRESENT = new Set(), PATHS = [], BY_ID = new Map(), DAILY = null, view = {...DEFAULT}, READY = false, PROG_OK = true;

function shell(){
  $('root').innerHTML = `<div id="catNote"></div><div class="card cat-sum" id="catSum"></div>
    <section class="card cat-daily" id="catDaily" aria-labelledby="catDailyT" hidden></section>
    <div class="cat-views" id="catViews" role="group" hidden></div>
    <div id="catEx"><div class="card cat-ctl">
      <div class="cat-fields"><input id="catQ" type="search" autocomplete="off" spellcheck="false" maxlength="${MAX_Q}">
        <select id="catMod"></select><select id="catDiff"></select><select id="catSort"></select></div>
      <div class="cat-ctl-top"><div class="chips" id="catStates" role="group"></div><button type="button" id="catClear"></button></div>
    </div>
    <div class="cat-topics" id="catTopics"></div>
    <div class="muted cat-count" id="catCount" role="status" aria-live="polite"></div>
    <div id="catList"></div></div>
    <div id="catPaths" hidden></div>`;
  $('catViews').innerHTML = VIEWS.map(v => `<button type="button" class="chip" data-view="${v}"></button>`).join('');
  $('catViews').onclick = e => { const b = e.target.closest('[data-view]'); if (b) { view.view = b.dataset.view; if (view.view !== 'paths') view.path = ''; render(); } };
  $('catPaths').onclick = e => { const b = e.target.closest('[data-path]'); if (b) openPath(b.dataset.path); };
  $('catStates').innerHTML = ['', ...STATES].map(s => `<button type="button" class="chip" data-state="${s}"></button>`).join('');
  $('catQ').value = view.q;
  $('catQ').oninput = () => { view.q = $('catQ').value.slice(0, MAX_Q); render(); };
  $('catMod').onchange = () => { view.module = $('catMod').value; render(); };
  $('catDiff').onchange = () => { view.difficulty = $('catDiff').value; render(); };
  $('catSort').onchange = () => { view.sort = $('catSort').value; render(); };
  $('catStates').onclick = e => { const b = e.target.closest('[data-state]'); if (b) { view.state = b.dataset.state; render(); } };
  $('catTopics').onclick = e => { const b = e.target.closest('[data-topic]'); if (b) toggleTopic(b.dataset.topic); };
  $('catList').onclick = e => {
    const b = e.target.closest('[data-topic]');
    if (b) { toggleTopic(b.dataset.topic); focusTopic(); return; }
    if (e.target.closest('#catClear2')) clearAll();
  };
  $('catClear').onclick = clearAll;
}
function toggleTopic(t){ view.topic = view.topic === t ? '' : t; render(); }
function clearAll(){ view = {...view, ...FILTERS}; $('catQ').value = ''; syncControls(); render(); $('catQ').focus(); }
function focusTopic(){ const b = $('catTopics').querySelector('[aria-pressed="true"]'); (b || $('catQ')).focus(); }

/* The texts and the options of the controls, in the language of the page (they are drawn again when it changes). */
function labels(){
  $('catQ').placeholder = T('searchPh'); $('catQ').setAttribute('aria-label', T('search'));
  const opt = (v, t) => `<option value="${esc(v)}">${esc(t)}</option>`;
  $('catMod').innerHTML = opt('', T('allMods')) + GROUPS.filter(g => PRESENT.has(g)).map(g => opt(g, T(GROUP_KEY[g]))).join('');
  $('catDiff').innerHTML = opt('', T('anyDiff')) + DIFFS.map(d => opt(d, T(DIFF_KEY[d]))).join('');
  $('catSort').innerHTML = SORTS.map(s => opt(s, T(SORT_KEY[s]))).join('');
  $('catMod').setAttribute('aria-label', T('module')); $('catDiff').setAttribute('aria-label', T('difficulty')); $('catSort').setAttribute('aria-label', T('sortBy'));
  $('catStates').setAttribute('aria-label', T('state')); $('catClear').textContent = T('clear');
  $('catViews').setAttribute('aria-label', T('viewsLabel'));
  for (const b of $('catViews').querySelectorAll('[data-view]')) b.textContent = T(b.dataset.view === 'paths' ? 'viewPaths' : 'viewExercises');
  syncControls();
}
function syncControls(){ $('catMod').value = view.module; $('catDiff').value = view.difficulty; $('catSort').value = view.sort; }

function renderSummary(){
  const n = ROWS.length, s = ROWS.filter(r => r.state === 'solved').length, a = ROWS.filter(r => r.state === 'attempted').length, w = n - s - a;
  const pct = x => (n ? (100 * x / n).toFixed(2) : '0');
  const lr = ROWS.find(r => r.p.id === store('last'));
  $('catSum').innerHTML = `<div class="cat-sum-main"><div><b>${esc(T('sumLine')(s, n))}</b> <span class="muted">${esc(T('sumMore')(a, w))}</span></div>
    <div class="cat-bar" role="img" aria-label="${esc(T('barLabel')(s, a, w))}"><i class="s" style="width:${pct(s)}%"></i><i class="a" style="width:${pct(a)}%"></i></div></div>
    ${lr ? `<a class="btn primary" id="catCont" href="/practice?p=${encodeURIComponent(lr.p.id)}">${esc(T('cont'))} ${esc(lr.p.title)}</a>` : ''}`;
  $('catNote').innerHTML = PROG_OK ? '' : `<div class="note">${esc(T('noProgress'))}</div>`;
}

/* The line under the name of an exercise (spec 0017): its module, its traffic light (a dot and a word), its minutes and where the idea was seen. HTML, each piece escaped. */
function metaHtml(p, g){
  return [esc(T(GROUP_KEY[g])), exLightHtml(p), p.time_limit_min ? esc(p.time_limit_min + ' ' + T('min')) : '', esc(exLegend(p))].filter(Boolean).join(' · ');
}

/* The card of today's challenge: the exercise, why it was chosen, the streak and one button that says what is left to do. */
function renderDaily(){
  const box = $('catDaily'), v = dailyView(DAILY, BY_ID);
  box.hidden = !v;
  if (!v) { box.innerHTML = ''; return; }
  const p = v.row.p, href = '/practice?p=' + encodeURIComponent(p.id);
  const meta = metaHtml(p, v.row.g);
  const known = Object.prototype.hasOwnProperty.call(GROUP_KEY, v.module);                                       // an id that is a name of Object ("constructor") is not a module
  const label = known ? T(GROUP_KEY[v.module]) : v.title || T(GROUP_KEY[v.row.g]);                           // the module in the page's language when it is one the page knows
  const why = v.kind === 'weak_module' ? T('rWeak')(label, v.avg) : T(v.kind === 'retake' ? 'rRetake' : 'rEasy');
  const streak = v.streak ? T(v.active ? 'streakOn' : 'streakKeep')(v.streak) : T('streakNone');
  const act = v.state === 'solved' ? `<span class="path-done">${esc(T('dailySolved'))}</span><a class="btn" href="${href}">${esc(T('dailySee'))}</a>`
    : `<a class="btn primary" id="catDailyGo" href="${href}">${esc(T(v.state === 'tried' ? 'dailyContinue' : 'dailyStart'))}</a>`;
  const note = v.state === 'solved' ? esc(T('dailyDone'))                                                      // once solved, the reason it was chosen would read as a contradiction
    : `<b>${esc(T('dailyWhy'))}</b> ${esc(why)}${v.topics.length ? ' ' + esc(T('rTopics')(v.topics)) : ''}`;
  box.classList.toggle('done', v.state === 'solved');
  box.innerHTML = `<div class="cat-daily-head"><h2 class="cat-daily-t" id="catDailyT">${esc(T('dailyT'))}</h2><span class="muted cat-streak">${esc(streak)}</span></div>
    <div class="cat-daily-main"><div class="cat-daily-what"><a class="cat-daily-title" href="${href}">${esc(p.title)}</a><span class="cat-meta">${meta}</span>
      <p class="cat-why">${note}</p></div><div class="cat-daily-act">${act}</div></div>`;
}

function rowHtml(r, o = {}){
  const p = r.p, pr = r.pr;
  const meta = metaHtml(p, r.g);
  const tags = o.tags === false ? '' : r.tags.slice(0, 6).map(t => `<button type="button" class="chip tag${t === view.topic ? ' hit' : ''}" data-topic="${esc(t)}">${esc(t)}</button>`).join('');
  const prog = pr ? `${pr.max ? `<span class="cat-score">${esc(pr.best + '/' + pr.max)}</span>` : ''}<span class="muted">${esc(T('attemptsN')(pr.attempts))} · ${esc(String(pr.last || '').slice(0, 10))}</span>` : '';
  return `<li class="cat-row st-${r.state}" data-id="${esc(p.id)}"><span class="cat-st ${r.state}">${GLYPH[r.state]} ${esc(T(STATE_ROW[r.state]))}</span>
    <div class="cat-main"><a class="cat-title" href="/practice?p=${encodeURIComponent(p.id)}">${o.n ? `<span class="cat-n">${o.n}.</span> ` : ''}${esc(p.title)}</a><span class="cat-meta">${meta}</span>
      ${tags ? `<span class="cat-tags">${tags}</span>` : ''}</div><div class="cat-prog">${prog}</div></li>`;
}

function renderStates(){
  const others = {...view, state: ''}, ws = words(view.q), base = ROWS.filter(r => matches(r, others, ws));        // the counts answer: how many, with the rest of my choices
  for (const b of $('catStates').querySelectorAll('[data-state]')) {
    const s = b.dataset.state, n = s ? base.filter(r => r.state === s).length : base.length;
    b.textContent = `${T(STATE_CHIP[s])} (${n})`; b.classList.toggle('hit', view.state === s); b.setAttribute('aria-pressed', String(view.state === s));
  }
}
function renderTopics(){
  const items = !view.topic || TOP.includes(view.topic) ? TOP : TOP.concat([view.topic]);
  $('catTopics').innerHTML = `<span class="muted">${esc(T('topics'))}:</span>` + items.map(t =>
    `<button type="button" class="chip tag${t === view.topic ? ' hit' : ''}" data-topic="${esc(t)}" aria-pressed="${t === view.topic}">${esc(t)}</button>`).join('');
}
/* The path cards: each with its facts, the bar of what is done and the next exercise; the open one lists its exercises in order. */
function pathHtml(x){
  const p = x.p, st = x.st, open = view.path === p.id, done = st.total > 0 && st.solved === st.total, pct = n => (st.total ? (100 * n / st.total).toFixed(2) : '0');
  return `<section class="path${open ? ' open' : ''}${done ? ' done' : ''}" data-path-id="${esc(p.id)}">
    <div class="path-head"><h3>${esc(pick(p.title))}</h3><span class="muted">${esc(T('pathCount')(st.total))} · ${esc(fmtMin(st.minutes))}</span></div>
    <p class="path-sum">${esc(pick(p.summary))}</p>
    <div class="cat-bar" role="img" aria-label="${esc(T('barLabel')(st.solved, st.attempted, st.fresh))}"><i class="s" style="width:${pct(st.solved)}%"></i><i class="a" style="width:${pct(st.attempted)}%"></i></div>
    <div class="path-foot"><span class="muted">${esc(T('sumLine')(st.solved, st.total))}</span><span class="path-act">
      ${st.next ? `<a class="btn primary path-next" href="/practice?p=${encodeURIComponent(st.next.p.id)}">${esc(T(st.started ? 'pathNext' : 'pathStart'))} ${esc(st.next.p.title)}</a>` : `<span class="path-done">${esc(T('pathDone'))}</span>`}
      <button type="button" class="path-toggle" data-path="${esc(p.id)}" aria-expanded="${open}"${open ? ` aria-controls="pl-${esc(p.id)}"` : ''}>${esc(T(open ? 'pathHide' : 'pathShow'))}</button></span></div>
    ${open ? `<ol class="cat-list path-list" id="pl-${esc(p.id)}">${x.rows.map((r, i) => rowHtml(r, {n: i + 1, tags: false})).join('')}</ol>` : ''}</section>`;
}
function renderPaths(){
  const cards = PATHS.map(p => { const rows = p.exercises.map(id => BY_ID.get(id)).filter(Boolean); return {p, rows, st: pathStats(rows)}; }).filter(x => x.rows.length);
  const done = cards.filter(x => x.st.solved === x.st.total).length;
  $('catPaths').innerHTML = `<p class="muted cat-intro">${esc(T('pathsIntro'))}</p>
    <div class="muted cat-count" role="status" aria-live="polite">${esc(T('pathsSum')(done, cards.length))}</div><div class="path-grid">${cards.map(pathHtml).join('')}</div>`;
}
function openPath(id){
  view.path = view.path === id ? '' : id; render();
  const b = $('catPaths').querySelector(`[data-path="${CSS.escape(id)}"]`); if (b) b.focus();                        // the keyboard stays on the button that was used
}

function render(){
  const a = document.activeElement, kept = a && a.closest && a.closest('#catTopics') && a.dataset ? a.dataset.topic : null;        // keep the keyboard where it was
  writeView();
  const inPaths = view.view === 'paths';
  $('catViews').hidden = !PATHS.length; $('catEx').hidden = inPaths; $('catPaths').hidden = !inPaths;
  for (const b of $('catViews').querySelectorAll('[data-view]')) { const on = (b.dataset.view === 'paths') === inPaths; b.classList.toggle('hit', on); b.setAttribute('aria-pressed', String(on)); }
  if (inPaths) { renderPaths(); return; }
  const rows = select(ROWS, view);
  renderStates(); renderTopics();
  $('catClear').disabled = isDefault(view);
  $('catCount').textContent = T('showing')(rows.length, ROWS.length);
  $('catList').innerHTML = rows.length ? `<ol class="cat-list">${rows.map(rowHtml).join('')}</ol>`
    : `<div class="card empty"><h3>${esc(T('noneT'))}</h3><p class="muted">${esc(T('noneP'))}</p><div class="row" style="justify-content:center"><button type="button" id="catClear2">${esc(T('clear'))}</button></div></div>`;
  if (kept !== null) { const b = [...$('catTopics').querySelectorAll('[data-topic]')].find(x => x.dataset.topic === kept); if (b) b.focus(); }
}

function applyLang(){
  document.documentElement.lang = lang;
  document.title = 'Interview Lab · ' + T('eyebrow');
  document.querySelectorAll('[data-t]').forEach(el => { el.textContent = T(el.dataset.t); });
  if (!READY) { if ($('catLoading')) $('catLoading').textContent = T('loading'); return; }
  reindex(ROWS); labels(); renderSummary(); renderDaily(); render();
}

/* What exists and what the person did, read again whenever the page comes back from the browser's memory (the person may have solved something). */
async function load(){
  const [list, prog, found, today] = await Promise.all([api('/api/problems'), api('/api/progress').catch(() => null), api('/api/paths').catch(() => null),
                                                         api('/api/daily').catch(() => null)]);
  PROG_OK = !!prog;
  DAILY = today;                                                                                              // the card is a convenience: without it the page is as it was
  ROWS = join(list, prog);
  BY_ID = new Map(ROWS.map(r => [r.p.id, r]));
  PATHS = (found && Array.isArray(found.paths) ? found.paths : []).filter(p => p && typeof p.id === 'string' && Array.isArray(p.exercises) && p.exercises.some(id => BY_ID.has(id)));
  PRESENT = new Set(ROWS.map(r => r.g));
  const count = {};
  for (const r of ROWS) for (const t of new Set(r.tags)) count[t] = (count[t] || 0) + 1;
  TOP = Object.keys(count).sort((x, y) => count[y] - count[x] || x.localeCompare(y)).slice(0, TOP_TOPICS);
  if (view.module && !PRESENT.has(view.module)) view.module = '';
  if (view.topic && !count[view.topic]) view.topic = '';
  if (view.path && !PATHS.some(p => p.id === view.path)) view.path = '';                                  // an unknown path is ignored
  if (view.path) view.view = 'paths';                                                                       // a path in the address is the paths view
  if (view.view === 'paths' && !PATHS.length) view.view = 'exercises';                                      // and with no paths there is only the list
}

(async function init(){
  await renderChrome('catalog', applyLang);
  applyLang();
  view = readView();
  try { await load(); } catch (e) { $('root').innerHTML = `<div class="card err">${esc(T('loadErr'))}: ${esc(e.message)}</div>`; return; }
  shell(); READY = true; applyLang();
  addEventListener('pageshow', async e => {
    if (!e.persisted) return;
    try { await load(); reindex(ROWS); renderSummary(); renderDaily(); render(); } catch (err) { /* the page keeps what it had */ }
  });
})();
