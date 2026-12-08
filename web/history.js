addStrings({
  es: {
    eyebrow: 'Historial', title: 'Tu progreso en el tiempo', sub: 'Todo se guarda en tu equipo (SQLite). Aquí ves tendencias, módulos débiles y cada simulacro anterior.',
    emptyT: 'Aún no hay historial', emptyP: 'Termina un simulacro o envía un ejercicio de código y aquí aparecerán tus estadísticas.', emptyCta: 'Crear un simulacro',
    kRuns: 'Simulacros terminados', kAvg: 'Promedio global', kBest: 'Mejor resultado', kLast: 'Último resultado', kTime: 'Tiempo practicado', kAttempts: 'Envíos de código y quiz', kStreak: 'Racha de días', kDays: 'días activos',
    vsPrev: 'vs. los 3 anteriores', first: 'primer simulacro', min: 'min', days: n => (n === 1 ? '1 día' : n + ' días'),
    trend: 'Resultado global por simulacro', modules: 'Evolución por módulo (los más débiles primero)', runsN: n => (n === 1 ? '1 vez' : n + ' veces'),
    avg: 'prom.', last: 'último', weak: 'Temas que más fallas', reviewTopic: t => `Repasar: ${t}`, weakNone: 'Aún no hay preguntas falladas registradas.', times: n => (n === 1 ? '1 vez' : n + ' veces'),
    time: 'Tiempo usado vs. asignado, por módulo', code: 'Práctica de código y quiz', problem: 'Ejercicio', attempts: 'Intentos', best: 'Mejor', now: 'Último', improved: 'Cambio',
    recent: 'Simulacros recientes', abandoned: 'Abandonado', abandonedNote: n => (n === 1 ? '1 simulacro terminado sin ningún envío no cuenta en el promedio ni en la mejor marca.' : n + ' simulacros terminados sin ningún envío no cuentan en el promedio ni en la mejor marca.'), date: 'Fecha', exam: 'Simulacro', result: 'Resultado', sections: 'Secciones', passed: 'aprobadas', detail: 'Detalle', hide: 'Ocultar',
    missed: 'Preguntas falladas en este simulacro', noMissed: 'No hay preguntas falladas registradas.', expected: 'Respuesta correcta', loading: 'Cargando…',
    onlyExam: 'Reporte de un solo simulacro: se muestran solo sus intentos.', allHistory: 'Ver todo el histórico', noRunsExam: 'Este simulacro aún no tiene intentos terminados.',
    hAsm: (n, p) => `Evaluación · ${n === 1 ? '1 tarea' : n + ' tareas'}, ${p}`, hPr: {rising: 'creciente', easy: 'fácil', medium: 'media', hard: 'difícil'}, hAsmTime: (u, m) => `${u}/${m} min`,
    hAsmBonus: b => `bono +${b}`, hAsmEarly: 'terminó antes', hAsmInt: (s, p) => `${s === 1 ? '1 cambio de pestaña' : s + ' cambios de pestaña'} · ${p === 1 ? '1 pegado grande' : p + ' pegados grandes'}`, hAsmIntOff: 'integridad apagada',
    calTitle: n => `Actividad · últimas ${n} semanas`, calActive: n => (n === 1 ? '1 día activo' : n + ' días activos'), calStreak: s => `racha actual: ${s}`, calBest: s => `mejor racha: ${s}`,
    calDayN: n => (n === 0 ? 'Sin actividad' : n === 1 ? '1 actividad' : n + ' actividades'), calLess: 'Menos', calMore: 'Más',
    calHelp: 'Cada cuadro es un día. Un ejercicio enviado o un simulacro terminado cuenta uno; un simulacro terminado sin enviar nada no cuenta.'
  },
  en: {
    eyebrow: 'History', title: 'Your progress over time', sub: 'Everything is stored on your machine (SQLite). Here you see trends, weak modules and every past simulation.',
    emptyT: 'No history yet', emptyP: 'Finish a simulation or submit a coding exercise and your statistics will show up here.', emptyCta: 'Build a simulation',
    kRuns: 'Simulations finished', kAvg: 'Overall average', kBest: 'Best result', kLast: 'Latest result', kTime: 'Practice time', kAttempts: 'Code and quiz submissions', kStreak: 'Day streak', kDays: 'active days',
    vsPrev: 'vs. the previous 3', first: 'first simulation', min: 'min', days: n => (n === 1 ? '1 day' : n + ' days'),
    trend: 'Overall result per simulation', modules: 'Evolution by module (weakest first)', runsN: n => (n === 1 ? '1 time' : n + ' times'),
    avg: 'avg', last: 'latest', weak: 'Topics you miss most', reviewTopic: t => `Review: ${t}`, weakNone: 'No missed questions recorded yet.', times: n => (n === 1 ? '1 time' : n + ' times'),
    time: 'Time used vs. allotted, by module', code: 'Code and quiz practice', problem: 'Exercise', attempts: 'Attempts', best: 'Best', now: 'Latest', improved: 'Change',
    recent: 'Recent simulations', abandoned: 'Abandoned', abandonedNote: n => (n === 1 ? '1 simulation finished without sending anything does not count in the average or the best mark.' : n + ' simulations finished without sending anything do not count in the average or the best mark.'), date: 'Date', exam: 'Simulation', result: 'Result', sections: 'Sections', passed: 'passed', detail: 'Details', hide: 'Hide',
    missed: 'Questions missed in this simulation', noMissed: 'No missed questions recorded.', expected: 'Correct answer', loading: 'Loading…',
    onlyExam: 'Report of a single simulation: only its attempts are shown.', allHistory: 'See the whole history', noRunsExam: 'This simulation has no finished attempts yet.',
    hAsm: (n, p) => `Assessment · ${n === 1 ? '1 task' : n + ' tasks'}, ${p}`, hPr: {rising: 'rising', easy: 'easy', medium: 'medium', hard: 'hard'}, hAsmTime: (u, m) => `${u}/${m} min`,
    hAsmBonus: b => `bonus +${b}`, hAsmEarly: 'finished early', hAsmInt: (s, p) => `${s === 1 ? '1 tab switch' : s + ' tab switches'} · ${p === 1 ? '1 large paste' : p + ' large pastes'}`, hAsmIntOff: 'integrity off',
    calTitle: n => `Activity · last ${n} weeks`, calActive: n => (n === 1 ? '1 active day' : n + ' active days'), calStreak: s => `current streak: ${s}`, calBest: s => `longest streak: ${s}`,
    calDayN: n => (n === 0 ? 'No activity' : n === 1 ? '1 activity' : n + ' activities'), calLess: 'Less', calMore: 'More',
    calHelp: 'Each square is a day. A submitted exercise or a finished simulation counts one; a simulation finished with nothing sent does not count.'
  }
});

let DATA = null, opened = false;
const EXAM = new URLSearchParams(location.search).get('exam');   // set when the page was opened from "My simulations": only that simulation's attempts
const lv = p => (p >= 80 ? 'strong' : p >= 60 ? 'mid' : 'weak');
const fmt = (x, d = 0) => (x == null ? '—' : Number(x).toFixed(d).replace(/\.0+$/, ''));
const arrow = d => (d == null ? '<span class="flat">—</span>' : d > 0.5 ? `<span class="up">▲ ${fmt(d)}</span>` : d < -0.5 ? `<span class="down">▼ ${fmt(Math.abs(d))}</span>` : '<span class="flat">＝ 0</span>');

/* ---- the activity calendar (spec 0015): pure functions; the browser tests call them with data of their own ---- */
const DAY_MS = 86400000, DAY_RE = /^\d{4}-\d{2}-\d{2}$/;
const calLevel = n => (n >= 7 ? 4 : n >= 4 ? 3 : n >= 2 ? 2 : n >= 1 ? 1 : 0);                      // none; 1; 2 to 3; 4 to 6; 7 or more
const calOk = a => !!a && typeof a === 'object' && DAY_RE.test(a.from) && DAY_RE.test(a.today) && !Number.isNaN(Date.parse(a.from + 'T00:00:00Z'))
  && Number.isInteger(a.weeks) && a.weeks >= 1 && a.weeks <= 60 && !!a.days && typeof a.days === 'object';
const isoDay = ms => new Date(ms).toISOString().slice(0, 10);
/* The columns of the grid: `weeks` weeks of 7 days, Monday first, from the Monday `from`. A day after `today` is `future`; the day of `today` is marked. */
function calGrid(a){
  const start = Date.parse(a.from + 'T00:00:00Z');
  return Array.from({length: a.weeks}, (_, w) => Array.from({length: 7}, (_, d) => {
    const date = isoDay(start + (w * 7 + d) * DAY_MS), n = Number.isInteger(a.days[date]) && a.days[date] > 0 ? a.days[date] : 0;
    return {date, n, level: calLevel(n), future: date > a.today, today: date === a.today};
  }));
}
/* Where a month name goes: above the first column whose Monday is in a new month; the first name is left out when the second one is too close to fit. */
function calMonths(cols){
  const out = [];
  cols.forEach((c, w) => { const m = c[0].date.slice(0, 7); if (!out.length || out[out.length - 1].month !== m) out.push({col: w, month: m, date: c[0].date}); });
  if (out.length > 1 && out[1].col < 3) out.shift();
  return out;
}
function calHtml(d){
  const a = d.activity;
  if (EXAM || !calOk(a)) return '';                                                                  // a single simulation's report has no attempts to count
  const cols = calGrid(a), k = d.kpis, active = Object.keys(a.days).length;
  const long = new Intl.DateTimeFormat(lang, {dateStyle: 'medium', timeZone: 'UTC'}), mon = new Intl.DateTimeFormat(lang, {month: 'short', timeZone: 'UTC'});
  const wd = new Intl.DateTimeFormat(lang, {weekday: 'narrow', timeZone: 'UTC'});
  const sum = `${T('calActive')(active)} · ${T('calStreak')(T('days')(k.streak_days || 0))} · ${T('calBest')(T('days')(k.longest_streak || 0))}`;
  const cell = c => `<i class="cal-day${c.level ? ' l' + c.level : ''}${c.today ? ' today' : ''}${c.future ? ' future' : ''}" data-date="${c.date}" data-n="${c.n}"`
    + `${c.future ? '' : ` title="${esc(long.format(new Date(c.date + 'T00:00:00Z')) + ' · ' + T('calDayN')(c.n))}"`}></i>`;
  const letters = [0, 1, 2, 3, 4, 5, 6].map(i => `<span>${i % 2 === 0 && i < 6 ? esc(wd.format(new Date(Date.UTC(2024, 0, 1 + i)))) : ''}</span>`).join('');   // Monday, Wednesday and Friday
  const months = calMonths(cols).map(m => `<span style="grid-column:${m.col + 1}">${esc(mon.format(new Date(m.date + 'T00:00:00Z')))}</span>`).join('');
  return `<div class="panel s12 cal-panel"><h4>${esc(T('calTitle')(a.weeks))}</h4><p class="cal-sum">${esc(sum)}</p>
    <div class="cal-scroll"><div class="cal" role="img" aria-label="${esc(sum)}"><div class="cal-wd" aria-hidden="true">${letters}</div>
      <div class="cal-main"><div class="cal-months" aria-hidden="true">${months}</div><div class="cal-grid">${cols.map(c => c.map(cell).join('')).join('')}</div></div></div></div>
    <div class="cal-legend" aria-hidden="true"><span>${esc(T('calLess'))}</span>${[0, 1, 2, 3, 4].map(l => `<i class="cal-day${l ? ' l' + l : ''}"></i>`).join('')}<span>${esc(T('calMore'))}</span></div>
    <p class="muted cal-help">${esc(T('calHelp'))}</p></div>`;
}

function spark(series){
  if (!series.length) return '';
  const w = 110, h = 30, n = series.length, x = i => (n === 1 ? w / 2 : 4 + i * (w - 8) / (n - 1)), y = v => h - 3 - (h - 6) * v / 100;
  const pts = series.map((v, i) => x(i).toFixed(1) + ',' + y(v).toFixed(1)).join(' ');
  return `<svg class="spark" viewBox="0 0 ${w} ${h}" aria-hidden="true"><line x1="0" x2="${w}" y1="${y(60)}" y2="${y(60)}" stroke="var(--line-strong)" stroke-dasharray="3 3"/>
    <polyline points="${pts}" fill="none" stroke="var(--accent)" stroke-width="2" stroke-linejoin="round"/><circle cx="${x(n - 1)}" cy="${y(series[n - 1])}" r="3" fill="var(--accent)"/></svg>`;
}
function trendChart(trend){
  const W = 760, H = 230, L = 36, R = 14, PT = 14, PB = 26, n = trend.length;
  const x = i => (n === 1 ? (L + W - R) / 2 : L + i * (W - L - R) / (n - 1)), y = v => PT + (H - PT - PB) * (1 - v / 100);
  const grid = [0, 25, 50, 75, 100].map(v => `<line x1="${L}" x2="${W - R}" y1="${y(v)}" y2="${y(v)}" stroke="var(--line)"/><text x="${L - 6}" y="${y(v) + 4}" text-anchor="end">${v}</text>`).join('');
  const pass = `<line x1="${L}" x2="${W - R}" y1="${y(60)}" y2="${y(60)}" stroke="var(--accent)" stroke-dasharray="4 4" opacity=".7"/>`;
  const line = n > 1 ? `<polyline points="${trend.map((t, i) => x(i).toFixed(1) + ',' + y(t.overall).toFixed(1)).join(' ')}" fill="none" stroke="var(--accent)" stroke-width="2.4" stroke-linejoin="round"/>` : '';
  const dots = trend.map((t, i) => `<circle cx="${x(i).toFixed(1)}" cy="${y(t.overall).toFixed(1)}" r="4.5" fill="var(--${lv(t.overall) === 'weak' ? 'bad' : lv(t.overall) === 'strong' ? 'ok' : 'accent'})"><title>${esc(t.when.slice(0, 16))} · ${esc(t.title)} · ${fmt(t.overall)}%</title></circle>`).join('');
  const lab = trend.length ? [0, n - 1].filter((v, i, a) => a.indexOf(v) === i).map(i => `<text x="${x(i)}" y="${H - 6}" text-anchor="${i === 0 && n > 1 ? 'start' : n === 1 ? 'middle' : 'end'}">${esc(trend[i].when.slice(0, 10))}</text>`).join('') : '';
  return `<svg class="chart" viewBox="0 0 ${W} ${H}" role="img" aria-label="${esc(T('trend'))}">${grid}${pass}${line}${dots}${lab}</svg>`;
}

function render(){
  const d = DATA, k = d.kpis, k0 = d.kpis, root = $('root');
  const banner = EXAM ? `<div class="note" style="margin-bottom:16px">${esc(T('onlyExam'))} <a href="/history">${esc(T('allHistory'))}</a></div>` : '';
  if (!k.runs && !k.attempts) {
    root.innerHTML = banner + `<div class="card empty"><h3>${esc(T('emptyT'))}</h3><p class="muted">${esc(EXAM ? T('noRunsExam') : T('emptyP'))}</p><div class="row" style="justify-content:center"><a class="btn primary lg" href="/#crear">${esc(T('emptyCta'))}</a></div></div>`;
    return;
  }
  const kpi = (v, l, sub, cls = 's4') => `<div class="panel kpi ${cls}"><div class="v">${v}</div><div class="l">${esc(l)}${sub ? ' · ' + sub : ''}</div></div>`;
  const mods = d.modules.map(m => `<div class="mod-card"><b style="font-weight:500">${esc(m.title)}</b><span class="muted">${esc(T('runsN')(m.runs))}</span>${spark(m.series)}
      <span style="text-align:right;white-space:nowrap"><span class="t-${lv(m.avg)}">${T('avg')} ${fmt(m.avg)}%</span> · ${T('last')} ${fmt(m.last)}% ${arrow(m.delta)}</span></div>`).join('');
  const maxTag = Math.max(1, ...d.weak_tags.map(t => t.count));
  const weak = d.weak_tags.length ? d.weak_tags.map(t => `<div class="hrow" style="grid-template-columns:minmax(80px,1.2fr) 2fr auto"><a class="n" href="/review?topic=${encodeURIComponent(t.tag)}" title="${esc(T('reviewTopic')(t.tag))}">${esc(t.tag)}</a>
      <div class="bar lv-weak"><i style="width:${Math.round(100 * t.count / maxTag)}%"></i></div><span class="p muted">${esc(T('times')(t.count))}</span></div>`).join('') : `<p class="muted">${esc(T('weakNone'))}</p>`;
  const times = d.modules.filter(m => m.avg_allotted).map(m => { const f = Math.round(100 * (m.avg_used || 0) / m.avg_allotted);
    return `<div class="hrow" style="grid-template-columns:minmax(96px,1.3fr) 1.5fr auto"><span class="n">${esc(m.title)}</span><div class="bar"><i style="width:${Math.min(100, f)}%;background:${f >= 95 ? 'var(--warn)' : 'var(--accent-2)'}"></i></div><span class="p muted">${fmt(m.avg_used, 1)}/${fmt(m.avg_allotted, 1)} ${esc(T('min'))}</span></div>`; }).join('');
  const code = d.code.length ? `<table class="tbl"><thead><tr><th>${esc(T('problem'))}</th><th>${esc(T('attempts'))}</th><th>${esc(T('best'))}</th><th>${esc(T('now'))}</th><th>${esc(T('improved'))}</th></tr></thead><tbody>${d.code.map(p =>
      `<tr><td>${esc(p.problem)}</td><td>${p.attempts}</td><td class="t-${lv(p.best)}">${fmt(p.best)}%</td><td>${fmt(p.last)}%</td><td>${arrow(p.improved)}</td></tr>`).join('')}</tbody></table>` : '';
  const recent = d.recent.length ? `<table class="tbl"><thead><tr><th>${esc(T('date'))}</th><th>${esc(T('exam'))}</th><th>${esc(T('result'))}</th><th>${esc(T('sections'))}</th><th></th></tr></thead><tbody>${d.recent.map(r =>
      `<tr class="click" data-run="${r.id}"><td>${esc(r.finished_at.slice(0, 16))}</td><td>${esc(r.title)}<br><span class="muted">${r.assessment ? esc(T('hAsm')(r.assessment.tasks_count, T('hPr')[r.assessment.profile] || r.assessment.profile)) + ' · ' + esc(r.language || '') : esc((r.seniority || '').toUpperCase()) + ' ' + esc(r.language || '') + (r.version ? ' ' + r.version : '')}</span></td>
      <td class="${r.abandoned ? 'muted' : 't-' + lv(r.overall)}">${r.abandoned ? esc(T('abandoned')) : r.assessment && r.scale_score != null ? r.scale_score + '<span class="muted"> / 600</span>' : fmt(r.overall) + '%'}</td><td>${r.assessment ? esc(T('hAsmTime')(fmt(r.assessment.used_min, 1), r.assessment.minutes)) : r.sections_passed + '/' + r.sections_total + ' ' + esc(T('passed'))}</td><td class="muted">${esc(T('detail'))} ›</td></tr><tr class="det" data-for="${r.id}" style="display:none"><td colspan="5"></td></tr>`).join('')}</tbody></table>${k0.abandoned ? `<p class="muted">${esc(T('abandonedNote')(k0.abandoned))}</p>` : ''}` : '';
  root.innerHTML = banner + `<div class="dash"><div class="dash-body">
    ${kpi(k.runs, T('kRuns'), '')}${kpi(fmt(k.avg_overall) + '%', T('kAvg'), k.delta == null ? '' : arrow(k.delta) + ' <span class="muted">' + esc(T('vsPrev')) + '</span>')}
    ${kpi(fmt(k.best_overall) + '%', T('kBest'), '')}${kpi(fmt(k.last_overall) + '%', T('kLast'), '')}
    ${kpi(fmt(k.minutes_used) + '<small>' + esc(T('min')) + '</small>', T('kTime'), '')}${kpi(k.attempts, T('kAttempts'), '')}
    ${kpi(esc(T('days')(k.streak_days)), T('kStreak'), '<span class="muted">' + k.active_days + ' ' + esc(T('kDays')) + '</span>')}
    ${calHtml(d)}
    ${k.runs ? `<div class="panel s12"><h4>${esc(T('trend'))}</h4>${trendChart(d.trend)}</div>` : ''}
    ${mods ? `<div class="panel s7"><h4>${esc(T('modules'))}</h4>${mods}</div>` : ''}
    <div class="panel s5"><h4>${esc(T('weak'))}</h4>${weak}${times ? `<h4 style="margin-top:24px">${esc(T('time'))}</h4>${times}` : ''}</div>
    ${code ? `<div class="panel s12"><h4>${esc(T('code'))}</h4>${code}</div>` : ''}
    ${recent ? `<div class="panel s12"><h4>${esc(T('recent'))}</h4>${recent}</div>` : ''}
  </div></div>`;
  root.querySelectorAll('tr.click').forEach(tr => tr.onclick = () => toggleRun(tr.dataset.run));
  if (EXAM && !opened && d.recent.length) { opened = true; toggleRun(String(d.recent[0].id)); }   // the latest attempt opens on its own: what was missed
}

async function toggleRun(id){
  const row = document.querySelector(`tr.det[data-for="${id}"]`), cell = row.firstElementChild;
  if (row.style.display !== 'none') { row.style.display = 'none'; return; }
  row.style.display = ''; cell.innerHTML = `<span class="muted">${esc(T('loading'))}</span>`;
  try {
    const r = await api('/api/history/runs/' + encodeURIComponent(id));
    const secs = r.sections.map(s => `<div class="hrow" style="grid-template-columns:minmax(110px,1.2fr) 3fr auto"><span class="n">${esc(s.title || s.module)}</span><div class="bar lv-${lv(s.pct)}"><i style="width:${Math.min(100, s.pct)}%"></i></div><span class="p t-${lv(s.pct)}">${fmt(s.pct)}%</span></div>`).join('');
    const miss = r.missed.length ? r.missed.map(m => `<details class="miss"><summary>${esc(m.section)} — ${esc(m.question)}</summary><p class="why-txt"><b>${esc(T('expected'))}:</b> ${esc(m.expected)}</p>${m.explanation ? `<p class="why-txt">${esc(m.explanation)}</p>` : ''}</details>`).join('') : `<p class="muted">${esc(T('noMissed'))}</p>`;
    const a = r.assessment, ig = a && a.integrity_on ? a.integrity || {} : null;
    const how = a ? `<p class="muted" style="margin:0 0 10px">${[esc(T('hAsmTime')(fmt(a.used_min, 1), a.minutes)), a.bonus ? esc(T('hAsmBonus')(fmt(a.bonus, 1))) : '', a.finished_early ? esc(T('hAsmEarly')) : '',
      ig ? esc(T('hAsmInt')(ig.switches || 0, ig.pastes || 0)) : esc(T('hAsmIntOff'))].filter(Boolean).join(' · ')}</p>` : '';
    cell.innerHTML = `<div style="padding:10px 4px">${how}${secs}<h4 style="margin:18px 0 10px;font-size:12px;letter-spacing:.09em;text-transform:uppercase;color:var(--muted)">${esc(T('missed'))}</h4>${miss}</div>`;
  } catch (e) { cell.innerHTML = `<span class="err">${esc(e.message)}</span>`; }
}

function applyI18n(){
  document.querySelectorAll('[data-t]').forEach(el => { el.textContent = T(el.dataset.t); });
  if (DATA) render();
}
(async function init(){
  await renderChrome('history', applyI18n);
  try { DATA = await api('/api/history' + (EXAM ? '?exam=' + encodeURIComponent(EXAM) : '')); } catch (e) { $('root').innerHTML = `<div class="card err">${esc(e.message)}</div>`; }
  applyI18n();
})();
