/* The general coding assessment (spec 0006, ADR-0028): the pre-screen, the runner and the report.

   exam.js hands over to this file when the exam has template "assessment". The SERVER owns what matters (the clock, the drafts, the grading
   and the score); this page only shows it and sends: the code of the open task every few seconds, the integrity counters, and "finish".
   Progress that must survive a reload (which task is open, the best score of each, the warnings already shown, the counters) is kept in
   this browser under `assess:<exam id>`. */
addStrings({
  es: {
    asTitle: 'Evaluación general de código', asTask: 'Tarea', asTasksLbl: 'Tareas',
    asTier1: 'fácil', asTier2: 'fácil+', asTier3: 'media', asTier4: 'difícil',
    asPr_rising: 'creciente', asPr_easy: 'fácil', asPr_medium: 'media', asPr_hard: 'difícil',
    asSummary: (n, p, m) => `${n === 1 ? '1 tarea' : n + ' tareas'} · dificultad ${p} · Java · ${m} min en total`, asSub: (p, m) => `dificultad ${p} · Java · ${m} min`,
    asRulesH: 'Reglas',
    asRule1: m => `Un solo reloj de ${m} minutos para todas las tareas. Empieza al pulsar «Comenzar» y no se detiene si recargas o cierras la página.`,
    asRule2: 'Puedes pasar de una tarea a otra cuando quieras. Tu código se guarda solo, cada pocos segundos.',
    asRule3: '«Ejecutar» prueba tu código con tus propias entradas y no cuenta. «Enviar» lo corre contra las pruebas ocultas; de cada tarea cuenta tu mejor envío.',
    asRule4: 'Durante la evaluación no hay pistas, teoría ni solución.',
    asRule5: 'Al terminar (porque se acabó el tiempo o porque terminas tú), si en una tarea escribiste algo que no enviaste, ese último código se califica una vez; de cada tarea se queda la mejor versión.',
    asRule6: 'Recibes un puntaje de 0 a 600. Cada tarea pesa según su nivel y terminar antes suma hasta 30 puntos de bono. Es una fórmula propia de Interview Lab, no la de ningún proveedor; la verás explicada en tu reporte.',
    asRecH: 'Qué se registra', asRecSwitch: 'Registrar cambios de pestaña y pegados grandes',
    asRecOn: 'Solo se cuentan dos cosas: cuántas veces la página pierde el foco (y por cuánto tiempo) y cuántas veces pegas 200 caracteres o más. No se guarda ningún texto, nada sale de tu equipo y no cambia tu puntaje: solo aparece en tu reporte.',
    asRecOff: 'Apagado: no se registra nada de esto.', asRecLocked: 'Se eligió al empezar y no se puede cambiar mientras corre el reloj.',
    asChipsH: 'Las tareas',
    asPracH: 'Practica el editor, sin reloj', asPracP: 'Una tarea al azar para que pruebes el editor, «Ejecutar» y «Enviar» antes de empezar. No cuenta, no se guarda y el reloj no corre.',
    asPracLevel: 'Dificultad de la práctica', asLvEasy: 'Fácil', asLvMedium: 'Media', asLvHard: 'Difícil', asPracGo: 'Elegir una tarea de práctica', asPracAnother: 'Otra tarea',
    asPracNone: 'No hay otra tarea de práctica de esa dificultad.', asPracBadge: 'Práctica · no cuenta ni se guarda',
    asBegin: m => `Comenzar: el reloj de ${m} min empieza ya`, asResume: 'Continuar donde iba', asFresh: 'Empezar de nuevo', asSeeReport: 'Ver el reporte final',
    asResumeNote: 'Tienes una evaluación en curso: el reloj no se detuvo.', asDoneNote: 'Ya terminaste esta evaluación.',
    asFinish: 'Terminar evaluación', asFinishAsk: n => (n ? `${n === 1 ? 'Una tarea sin enviar' : n + ' tareas sin enviar'}: se calificará su último código guardado. ¿Terminar ahora?` : '¿Terminar ahora? Terminar antes del tiempo suma bono.'),
    asFinishYes: 'Sí, terminar y calificar', asKeepGoing: 'Seguir trabajando', asDismiss: 'Cerrar aviso',
    asWarn10: 'Quedan 10 minutos. Lo que no envíes se califica al final con tu último código guardado.', asWarn5: 'Quedan 5 minutos. Envía lo que ya funcione: de cada tarea cuenta tu mejor envío.',
    asNew: 'Sin abrir', asProg: 'En curso', asSent: p => `Enviada · ${p} %`,
    asGrading: 'Calificando tu código…', asGradingNote: 'Se califica una vez lo último que guardaste en cada tarea; puede tardar unos segundos.', asTimeUp: 'Se acabó el tiempo.',
    asFinishFail: 'No se pudo cerrar la evaluación', asRetry: 'Reintentar',
    asScoreLbl: 'Puntaje', asOutOf: '/ 600', asBase: (b, x) => `Base ${b} + bono ${x}`, asPassOk: 'Por encima de la línea de aprobado (360)', asPassNo: 'Por debajo de la línea de aprobado (360)',
    asKTasks: 'Tareas enviadas', asKTests: 'Pruebas superadas', asKTime: 'Tiempo usado', asMin: 'min', asOf: 'de',
    asByTask: 'Por tarea', asCol: ['Tarea', 'Nivel', 'Pruebas', 'Puntos', 'Resultado', 'Peso', 'Aporta'], asNoSubmit: 'sin enviar', asDraftGraded: 'sin enviar: se calificó tu último código guardado',
    asByCat: 'Por categoría', asNoCat: 'Sin categorías: no se calificó ninguna prueba.',
    asTimeH: 'Tiempo y bono', asTimeLine: (u, m) => `Usaste ${u} de ${m} minutos.`, asBonusYes: b => `Bono por terminar antes: +${b} de 30 posibles.`,
    asBonusNoTime: 'Sin bono: se acabó el tiempo.', asBonusNoTasks: 'Sin bono: terminaste antes, pero faltaban tareas por enviar.',
    asIntH: 'Integridad (solo informativa)', asIntSwitches: (n, t) => `${n === 1 ? '1 cambio' : n + ' cambios'} de pestaña o de ventana (${t} fuera de la página)`,
    asIntPastes: (n, c, m) => `${n === 1 ? '1 pegado' : n + ' pegados'} de 200 caracteres o más (${c} en total; el mayor, ${m})`, asIntNone: 'No se registró ningún cambio de pestaña ni pegado grande.',
    asIntOff: 'No se registró nada: lo apagaste en la pantalla previa.', asIntNote: 'Solo cuenta: no cambia tu puntaje y no se guardó ningún texto.',
    asFixH: 'Qué reforzar', asFixNone: 'Nada por debajo del 80 %: buen trabajo.', asFixTask: 'Esta tarea quedó por debajo del 60 %. Practícala en «Práctica libre» y vuelve a intentarla.',
    asFixSent: 'No enviaste esta tarea. Aunque sea parcial, enviar suma: cada prueba superada cuenta.', asFixDraft: 'No la enviaste: se calificó tu último código guardado al terminar. Envía antes de que se acabe el tiempo para ver el resultado y poder corregirlo.',
    asHowH: 'Cómo se calcula tu puntaje',
    asHow0: 'Es una fórmula propia de Interview Lab. No es la de CodeSignal ni la de ningún otro proveedor: esas no son públicas.',
    asHow1: 'Cada tarea pesa según su nivel: fácil 1, fácil+ 2, media 3, difícil 4.',
    asHow2: 'De cada tarea cuenta la fracción de puntos de pruebas que superaste (crédito parcial).',
    asHow3: 'Base = 570 × Σ(peso × fracción) ÷ Σ(pesos).',
    asHow4: 'Bono = 30 × (tiempo que sobró ÷ tiempo total) × (base ÷ 570), solo si pulsaste «Terminar» con un envío en cada tarea: terminar antes premia un buen resultado, no uno vacío.',
    asHow5: 'Puntaje = base + bono, redondeado, con máximo 600. Desde 360 (60 %) se considera aprobado.',
    asHow6: 'El puntaje es relativo al perfil que elegiste: una evaluación fácil perfecta y una creciente perfecta llegan las dos a 600; por eso el reporte siempre muestra el perfil y el número de tareas.',
    asReport: 'Reporte final', asRetake: 'Repetir esta evaluación', asAnother: 'Crear otra evaluación', asHistory: 'Ver mi historial'
  },
  en: {
    asTitle: 'General coding assessment', asTask: 'Task', asTasksLbl: 'Tasks',
    asTier1: 'easy', asTier2: 'easy+', asTier3: 'medium', asTier4: 'hard',
    asPr_rising: 'rising', asPr_easy: 'easy', asPr_medium: 'medium', asPr_hard: 'hard',
    asSummary: (n, p, m) => `${n === 1 ? '1 task' : n + ' tasks'} · ${p} difficulty · Java · ${m} min in total`, asSub: (p, m) => `${p} difficulty · Java · ${m} min`,
    asRulesH: 'Rules',
    asRule1: m => `One clock of ${m} minutes for all the tasks. It starts when you press “Start” and does not stop if you reload or close the page.`,
    asRule2: 'You can move from one task to another whenever you like. Your code saves itself every few seconds.',
    asRule3: '“Run” tries your code with your own inputs and does not count. “Submit” runs it against the hidden tests; for each task your best submission counts.',
    asRule4: 'During the assessment there are no hints, theory or solution.',
    asRule5: 'When it ends (the time ran out or you finished), if you wrote something in a task and did not submit it, that last code is graded once; each task keeps its best version.',
    asRule6: 'You get a score from 0 to 600. Each task weighs its level and finishing early adds up to 30 bonus points. It is Interview Lab’s own formula, not any provider’s; you will see it explained in your report.',
    asRecH: 'What is recorded', asRecSwitch: 'Record tab switches and large pastes',
    asRecOn: 'Only two things are counted: how many times the page loses focus (and for how long) and how many times you paste 200 characters or more. No text is stored, nothing leaves your computer and it does not change your score: it only shows in your report.',
    asRecOff: 'Off: none of this is recorded.', asRecLocked: 'Chosen when you started; it cannot change while the clock runs.',
    asChipsH: 'The tasks',
    asPracH: 'Try the editor, with no clock', asPracP: 'A random task so you can try the editor, “Run” and “Submit” before you start. It does not count, nothing is saved and the clock does not run.',
    asPracLevel: 'Practice difficulty', asLvEasy: 'Easy', asLvMedium: 'Medium', asLvHard: 'Hard', asPracGo: 'Pick a practice task', asPracAnother: 'Another task',
    asPracNone: 'There is no other practice task of that difficulty.', asPracBadge: 'Practice · not counted, not saved',
    asBegin: m => `Start: the ${m}-minute clock begins now`, asResume: 'Resume where I left off', asFresh: 'Start over', asSeeReport: 'See the final report',
    asResumeNote: 'You have an assessment in progress: the clock did not stop.', asDoneNote: 'You already finished this assessment.',
    asFinish: 'Finish assessment', asFinishAsk: n => (n ? `${n === 1 ? 'One task is not submitted: its' : n + ' tasks are not submitted: their'} last saved code will be graded. Finish now?` : 'Finish now? Finishing before the time is up adds a bonus.'),
    asFinishYes: 'Yes, finish and grade', asKeepGoing: 'Keep working', asDismiss: 'Close notice',
    asWarn10: '10 minutes left. Whatever you do not submit is graded at the end with your last saved code.', asWarn5: '5 minutes left. Submit what already works: your best submission counts for each task.',
    asNew: 'Not opened', asProg: 'In progress', asSent: p => `Submitted · ${p} %`,
    asGrading: 'Grading your code…', asGradingNote: 'The last thing you saved in each task is graded once; it can take a few seconds.', asTimeUp: 'Time is up.',
    asFinishFail: 'The assessment could not be closed', asRetry: 'Retry',
    asScoreLbl: 'Score', asOutOf: '/ 600', asBase: (b, x) => `Base ${b} + bonus ${x}`, asPassOk: 'Above the pass line (360)', asPassNo: 'Below the pass line (360)',
    asKTasks: 'Tasks submitted', asKTests: 'Tests passed', asKTime: 'Time used', asMin: 'min', asOf: 'of',
    asByTask: 'By task', asCol: ['Task', 'Level', 'Tests', 'Points', 'Result', 'Weight', 'Adds'], asNoSubmit: 'not submitted', asDraftGraded: 'not submitted: your last saved code was graded',
    asByCat: 'By category', asNoCat: 'No categories: no test was graded.',
    asTimeH: 'Time and bonus', asTimeLine: (u, m) => `You used ${u} of ${m} minutes.`, asBonusYes: b => `Bonus for finishing early: +${b} of 30 possible.`,
    asBonusNoTime: 'No bonus: the time ran out.', asBonusNoTasks: 'No bonus: you finished early, but some tasks had no submission.',
    asIntH: 'Integrity (informational only)', asIntSwitches: (n, t) => `${n === 1 ? '1 tab or window switch' : n + ' tab or window switches'} (${t} away from the page)`,
    asIntPastes: (n, c, m) => `${n === 1 ? '1 paste' : n + ' pastes'} of 200 characters or more (${c} in total; the largest, ${m})`, asIntNone: 'No tab switch or large paste was recorded.',
    asIntOff: 'Nothing was recorded: you turned it off in the pre-screen.', asIntNote: 'It only counts: it does not change your score and no text was stored.',
    asFixH: 'What to reinforce', asFixNone: 'Nothing under 80 %: good work.', asFixTask: 'This task ended under 60 %. Practise it in “Free practice” and try it again.',
    asFixSent: 'You did not submit this task. Even a partial one adds up: every test passed counts.', asFixDraft: 'You did not submit it: your last saved code was graded at the end. Submit before the time runs out to see the result and fix it.',
    asHowH: 'How your score is calculated',
    asHow0: 'It is Interview Lab’s own formula. It is not CodeSignal’s nor any other provider’s: those are not public.',
    asHow1: 'Each task weighs its level: easy 1, easy+ 2, medium 3, hard 4.',
    asHow2: 'Each task counts the fraction of test points you passed (partial credit).',
    asHow3: 'Base = 570 × Σ(weight × fraction) ÷ Σ(weights).',
    asHow4: 'Bonus = 30 × (time left ÷ total time) × (base ÷ 570), only if you pressed “Finish” with a submission in every task: finishing early rewards a good result, not an empty one.',
    asHow5: 'Score = base + bonus, rounded, at most 600. From 360 (60 %) it counts as a pass.',
    asHow6: 'The score is relative to the profile you chose: a perfect easy assessment and a perfect rising one both reach 600; that is why the report always shows the profile and the number of tasks.',
    asReport: 'Final report', asRetake: 'Retake this assessment', asAnother: 'Build another assessment', asHistory: 'See my history'
  }
});

const Assessment = (() => {
  const WARN_AT = [10, 5];              // minutes left at which a notice appears, once each
  const SAVE_MS = 3000;                 // the code of the open task reaches the server at most this long after it changes
  const EVENTS_MS = 2000;               // and so do the integrity counters
  const PASTE_MIN = 200;                // a paste of at least this many characters is counted
  const AWAY_MIN = 300;                 // a loss of focus shorter than this (ms) is not a switch
  const PRACTICE_LEVEL = {easy: 'jr', medium: 'mid', hard: 'sr'};
  const JSON_H = {'Content-Type': 'application/json'};
  const zero = () => ({switches: 0, away_ms: 0, pastes: 0, paste_chars: 0, paste_max: 0});

  let X = null, env = null, attempt = null, phase = null;          // phase: null | 'running' | 'finishing' | 'done'
  let cur = 0, opened = {}, best = {}, warned = {}, integOn = true, integ = zero();
  let endAt = 0, tick = null, WSA = null, mountSeq = 0, hooked = false;
  let pool = null, pracWS = null, pracId = null, practiced = new Set();
  const pending = {};                    // task id -> the latest code that has not been sent yet
  const inflight = new Set();            // submissions being graded right now: finishing waits for them
  let saveTimer = null, saveChain = Promise.resolve(), eventsTimer = null, awaySince = 0, listening = false;

  const key = () => 'assess:' + X.id;
  const draftOf = id => key() + ':' + id;
  const base = () => '/api/exams/' + encodeURIComponent(X.id);
  const tasks = () => X.sections[0].items;
  const newAttempt = () => [...crypto.getRandomValues(new Uint8Array(16))].map(b => b.toString(16).padStart(2, '0')).join('');
  const forget = k => { try { localStorage.removeItem(k); } catch (e) { /* private mode: nothing to remove */ } };
  const tierText = t => T('asTier' + t);
  const profileText = p => T('asPr_' + p);
  const round1 = x => Math.round(x * 10) / 10;
  const clearDrafts = () => { tasks().forEach(t => forget(draftOf(t.id))); practiced.forEach(id => forget('assess-practice:' + id)); practiced = new Set(); };
  function saveProg(){ store(key(), {attempt, phase, cur, opened, best, warned, integOn, integ}); }

  const is = exam => !!exam && !!exam.config && exam.config.template === 'assessment';

  /* ---------------------------------------------------------------- the pre-screen */
  function start(exam, e){
    X = exam; env = e; hookPage();
    const prog = store(key());
    const known = prog && typeof prog.attempt === 'string' && ['running', 'finishing', 'done'].includes(prog.phase) ? prog : null;
    const cfg = X.config, min = X.total_minutes;
    $('runner').style.display = 'none'; $('report').style.display = 'none'; $('start').style.display = '';
    document.body.classList.remove('coding');
    const chips = tasks().map((t, i) => `<span class="chip a-tier t${t.tier}">${i + 1} · ${esc(tierText(t.tier))}</span>`).join('');
    const buttons = known
      ? `<button class="primary lg" id="asBeginBtn">${esc(known.phase === 'done' ? T('asSeeReport') : T('asResume'))}</button><button id="asFreshBtn">${esc(T('asFresh'))}</button>`
      : `<button class="primary lg" id="asBeginBtn">${esc(T('asBegin')(min))}</button>`;
    $('start').innerHTML = `<h2>${esc(X.title || T('asTitle'))}</h2><p class="muted">${esc(T('asSummary')(cfg.tasks, profileText(cfg.profile), min))}</p>
      ${known ? `<div class="note">${esc(known.phase === 'done' ? T('asDoneNote') : T('asResumeNote'))}</div>` : ''}
      <div class="a-pre">
        <div class="panel"><h4>${esc(T('asRulesH'))}</h4><ul class="a-rules"><li>${esc(T('asRule1')(min))}</li><li>${esc(T('asRule2'))}</li><li>${esc(T('asRule3'))}</li><li>${esc(T('asRule4'))}</li><li>${esc(T('asRule5'))}</li><li>${esc(T('asRule6'))}</li></ul></div>
        <div class="panel"><h4>${esc(T('asChipsH'))}</h4><div class="chips">${chips}</div>
          <h4 style="margin-top:22px">${esc(T('asRecH'))}</h4>
          <label class="a-switch"><input type="checkbox" id="asInteg" ${known && known.integOn === false ? '' : 'checked'} ${known ? 'disabled' : ''}> <span>${esc(T('asRecSwitch'))}</span></label>
          <p class="muted" id="asRecNote"></p>${known ? `<p class="muted">${esc(T('asRecLocked'))}</p>` : ''}</div>
      </div>
      <div class="row">${buttons}</div>
      <div class="a-practice"><h3>${esc(T('asPracH'))}</h3><p class="muted">${esc(T('asPracP'))}</p>
        <div class="row"><label class="muted" for="asPLevel">${esc(T('asPracLevel'))}</label>
          <select id="asPLevel"><option value="easy">${esc(T('asLvEasy'))}</option><option value="medium">${esc(T('asLvMedium'))}</option><option value="hard">${esc(T('asLvHard'))}</option></select>
          <button id="asPGo">${esc(T('asPracGo'))}</button><button id="asPAgain" style="display:none">${esc(T('asPracAnother'))}</button><span class="muted" id="asPMsg" role="status"></span></div>
        <div id="asPractice"></div></div>`;
    const note = () => { $('asRecNote').textContent = $('asInteg').checked ? T('asRecOn') : T('asRecOff'); };
    $('asInteg').onchange = note; note();
    const savedLevel = store('asPracticeLevel'); if (['easy', 'medium', 'hard'].includes(savedLevel)) $('asPLevel').value = savedLevel;
    $('asPLevel').onchange = () => store('asPracticeLevel', $('asPLevel').value);
    $('asPGo').onclick = () => practice(false);
    $('asPAgain').onclick = () => practice(true);
    $('asBeginBtn').onclick = () => {
      endPractice();
      if (known && known.phase === 'done') { attempt = known.attempt; phase = 'done'; return finish(true, true); }
      if (known) { attempt = known.attempt; cur = Number.isInteger(known.cur) && known.cur >= 0 && known.cur < tasks().length ? known.cur : 0; opened = known.opened || {}; best = known.best || {};
        warned = known.warned || {}; integOn = known.integOn !== false; integ = Object.assign(zero(), known.integ || {}); }
      else { clearDrafts(); attempt = newAttempt(); cur = 0; opened = {}; best = {}; warned = {}; integOn = $('asInteg').checked; integ = zero(); }
      enter();
    };
    if (known) $('asFreshBtn').onclick = () => { endPractice(); forget(key()); clearDrafts(); start(X, env); };
  }

  /* The practice task: drawn at random from the problems of the chosen difficulty (never one of the assessment's own tasks), graded but kept nowhere. */
  async function practice(another){
    $('asPMsg').textContent = '';
    try {
      if (!pool) { const mine = new Set(tasks().map(t => t.id)); pool = (await api('/api/problems')).filter(p => p.kind === 'code' && p.language === 'java' && !p.multi && p.module === 'coding' && !mine.has(p.id)); }
    } catch (e) { $('asPMsg').textContent = e.message; return; }
    const level = PRACTICE_LEVEL[$('asPLevel').value];
    const cands = pool.filter(p => p.level === level && p.id !== pracId);
    if (!cands.length) { $('asPMsg').textContent = T('asPracNone'); return; }
    const pick = cands[Math.floor(Math.random() * cands.length)];
    $('asPGo').disabled = $('asPAgain').disabled = true;
    let p; try { p = await env.problemFor(pick.id); } catch (e) { $('asPMsg').textContent = e.message; $('asPGo').disabled = $('asPAgain').disabled = false; return; }
    endPractice(); pracId = p.id; practiced.add(p.id);
    const host = $('asPractice');
    host.innerHTML = `<p class="muted a-badge">${esc(T('asPracBadge'))}</p><div id="asPracHost" style="--ws-top:110px"></div>`;
    pracWS = Workspace.mount($('asPracHost'), {problem: p, mode: 'exam', draftKey: 'assess-practice:' + p.id, submit: code => post('/api/grade', {problem: p.id, code, lang, dry: true})});
    $('asPAgain').style.display = ''; $('asPGo').disabled = $('asPAgain').disabled = false;
    host.scrollIntoView({behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth', block: 'start'});
    if (another) $('asPMsg').textContent = '';
  }
  function endPractice(){ if (pracWS) { pracWS.destroy(); pracWS = null; } if ($('asPractice')) $('asPractice').innerHTML = ''; practiced.forEach(id => forget('assess-practice:' + id)); }

  /* ---------------------------------------------------------------- entering the runner */
  async function enter(){
    let st;
    try { st = await post(base() + '/start', {section: 0, attempt, integrity: integOn}); }
    catch (e) { if (/already finished/.test(e.message)) return finish(true, true); return env.fatal(e.message); }
    integOn = st.integrity !== false;                        // the server fixed this when the clock started: it wins
    endAt = Date.now() + st.remaining_ms;
    WARN_AT.forEach(m => { if (st.remaining_ms <= m * 60000) warned[m] = true; });   // crossed while the page was closed: not announced again
    phase = 'running'; saveProg();
    if (st.expired) return finish(true);
    drawRunner(); startClock(); listen();
  }

  function drawRunner(){
    hideTip();
    $('start').style.display = 'none'; $('report').style.display = 'none'; $('runner').style.display = '';
    $('steps').parentElement.style.display = 'none';          // one section: nothing to step through
    document.body.classList.add('coding');
    $('secTitle').textContent = X.title || T('asTitle');
    $('finishBtn').textContent = T('asFinish'); $('finishBtn').disabled = false; $('finishBtn').onclick = askFinish;
    $('body').innerHTML = `<div class="a-toasts" id="asToasts"></div><div class="a-tabs" id="asTabs" role="tablist" aria-label="${esc(T('asTasksLbl'))}"></div><div id="wsHost"></div>`;
    $('asTabs').onclick = e => { const b = e.target.closest('[data-i]'); if (b) go(Number(b.dataset.i)); };
    drawTabs(); mountTask();
  }

  function stateOf(t){ return best[t.key] ? 'done' : opened[t.key] ? 'prog' : 'new'; }
  function drawTabs(){
    const el = $('asTabs'); if (!el) return;
    el.innerHTML = tasks().map((t, i) => {
      const st = stateOf(t), b = best[t.key];
      const text = st === 'done' ? '✓ ' + T('asSent')(Math.round(100 * b.score / Math.max(1, b.max))) : st === 'prog' ? '✎ ' + T('asProg') : '○ ' + T('asNew');
      return `<button type="button" role="tab" class="a-tab st-${st}${i === cur ? ' on' : ''}" data-i="${i}" aria-selected="${i === cur}"><span class="a-t">${esc(T('asTask'))} ${i + 1} · <span class="a-tier t${t.tier}">${esc(tierText(t.tier))}</span></span><span class="a-st">${esc(text)}</span></button>`;
    }).join('');
    fit();
  }
  /* The workspace fills what is left of the screen below the tabs, wherever they wrapped to. */
  function fit(){ const h = $('wsHost'); if (h) h.style.setProperty('--ws-top', Math.round(h.getBoundingClientRect().top + window.scrollY + 14) + 'px'); }   // also called when a notice comes or goes

  function go(i){
    if (i === cur || phase !== 'running') return;
    cur = i; saveProg(); mountTask();
    drawTabs();
  }

  async function mountTask(){
    const t = tasks()[cur], mine = ++mountSeq;
    if (WSA) { WSA.destroy(); WSA = null; flush(false); }    // what was written in the task being left reaches the server now
    const host = $('wsHost'); if (!host) return;
    host.innerHTML = Workspace.skeleton(); fit();
    let p; try { p = await env.problemFor(t.id); } catch (e) { return env.fatal(e.message); }
    if (mine !== mountSeq || phase !== 'running') return;
    opened[t.key] = true; saveProg(); drawTabs();
    WSA = Workspace.mount($('wsHost'), {
      problem: p, mode: 'exam', draftKey: draftOf(t.id),
      onCode: code => queueCode(t, code),
      onPaste: n => paste(n),
      submit: code => submit(t, p, code)
    });
  }

  /* ---------------------------------------------------------------- Submit, autosave, integrity */
  async function submit(t, p, code){
    const job = post('/api/grade', {problem: p.id, code, lang, exam: X.id, attempt});
    inflight.add(job);
    try {
      const r = await job;
      recordBest(t.key, r); drawTabs();
      return r;
    } finally { inflight.delete(job); }
  }
  function recordBest(k, r){
    const prev = best[k];
    if (prev && r.score <= prev.score) return;               // the best graded version of the task is the one that counts
    best[k] = {score: r.score, max: r.max, passed: r.tests.filter(x => x.passed).length, total: r.tests.length};
    if (phase === 'running') saveProg();
  }

  function queueCode(t, code){
    if (phase !== 'running') return;
    pending[t.id] = code;
    if (!saveTimer) saveTimer = setTimeout(() => flush(false), SAVE_MS);
  }
  /* One request at a time and in order, so an older draft can never overwrite a newer one on the server. */
  function flush(keepalive){
    clearTimeout(saveTimer); saveTimer = null;
    Object.keys(pending).forEach(id => {
      const code = pending[id]; delete pending[id];
      saveChain = saveChain.then(() => api(base() + '/code', {method: 'POST', headers: JSON_H, body: JSON.stringify({section: 0, problem: id, code, attempt}), keepalive})).catch(() => {});
    });
    return saveChain;
  }

  function paste(n){
    if (phase !== 'running' || !integOn || n < PASTE_MIN) return;
    integ.pastes++; integ.paste_chars += n; integ.paste_max = Math.max(integ.paste_max, n); countersChanged();
  }
  function countersChanged(){ saveProg(); clearTimeout(eventsTimer); eventsTimer = setTimeout(() => sendCounters(false), EVENTS_MS); }
  function sendCounters(keepalive){
    clearTimeout(eventsTimer); eventsTimer = null;
    if (!integOn) return Promise.resolve();
    return api(base() + '/events', {method: 'POST', headers: JSON_H, body: JSON.stringify({attempt, counters: integ}), keepalive}).catch(() => {});
  }
  /* A switch is the page being away (another tab, another window, minimized) for a moment. Blur and visibility both fire for one tab switch: one state, one count. */
  const away = () => { if (!awaySince) awaySince = Date.now(); };
  const back = () => { if (!awaySince) return; const ms = Date.now() - awaySince; awaySince = 0; if (ms >= AWAY_MIN) { integ.switches++; integ.away_ms += ms; countersChanged(); } };
  const onVisibility = () => { if (document.hidden) away(); else if (document.hasFocus()) back(); };
  function listen(){
    if (!integOn || listening) return;
    listening = true; addEventListener('blur', away); addEventListener('focus', back); document.addEventListener('visibilitychange', onVisibility);
  }
  function unlisten(){
    if (!listening) return;
    back(); listening = false; removeEventListener('blur', away); removeEventListener('focus', back); document.removeEventListener('visibilitychange', onVisibility);
  }
  function hookPage(){
    if (hooked) return; hooked = true;
    addEventListener('pagehide', () => { if (phase === 'running') { flush(true); sendCounters(true); } });   // do not lose the last lines when the tab closes
    addEventListener('resize', fit);
    document.addEventListener('visibilitychange', () => { if (!document.hidden) clockStep(); });   // a hidden tab's timers are slowed down: look at the clock as soon as it is back
  }

  /* ---------------------------------------------------------------- the clock, the notices, finishing */
  function clockStep(){
    if (phase !== 'running') return;
    const left = endAt - Date.now();
    $('timer').textContent = fmtTime(left); $('timer').classList.toggle('low', left < 5 * 60000);
    WARN_AT.forEach(m => { if (left > 0 && left <= m * 60000 && !warned[m]) { warned[m] = true; saveProg(); toast(T('asWarn' + m)); } });
    if (left <= 0) finish(true);
  }
  function startClock(){ clearInterval(tick); clockStep(); tick = setInterval(clockStep, 500); }

  function toast(text, actions){
    const box = $('asToasts'); if (!box) return null;
    const el = document.createElement('div');
    el.className = 'a-toast' + (actions ? ' ask' : ''); el.setAttribute('role', actions ? 'alertdialog' : 'status');
    el.innerHTML = `<span>${esc(text)}</span><span class="row">${(actions || []).map((a, i) => `<button type="button" data-a="${i}" class="${a.primary ? 'primary' : ''}">${esc(a.label)}</button>`).join('')}${actions ? '' : `<button type="button" class="a-x" aria-label="${esc(T('asDismiss'))}">×</button>`}</span>`;
    const drop = () => { el.remove(); fit(); };
    box.appendChild(el); fit();
    const x = el.querySelector('.a-x'); if (x) x.onclick = drop;
    (actions || []).forEach((a, i) => { el.querySelector(`[data-a="${i}"]`).onclick = () => { drop(); a.run(); }; });
    if (!actions) setTimeout(drop, 20000);
    return el;
  }
  function askFinish(){
    if (phase !== 'running' || document.querySelector('.a-toast.ask')) return;
    const unsent = tasks().filter(t => !best[t.key]).length;
    toast(T('asFinishAsk')(unsent), [{label: T('asFinishYes'), primary: true, run: () => finish(false)}, {label: T('asKeepGoing'), run: () => {}}]);
  }

  /* `auto`: the time ran out (no bonus); `recover`: the page only needs the stored result of an attempt that is already over. */
  async function finish(auto, recover){
    if (phase === 'finishing' && !recover) return;
    clearInterval(tick); unlisten();
    document.querySelectorAll('.a-toast').forEach(n => n.remove());
    if (!recover) { phase = 'finishing'; saveProg(); }
    $('runner').style.display = 'none'; $('start').style.display = 'none'; $('report').style.display = '';
    document.body.classList.remove('coding'); window.scrollTo(0, 0);
    $('report').innerHTML = `<div class="card a-grading" aria-busy="true"><h3>${esc(auto && !recover ? T('asTimeUp') + ' ' : '')}${esc(T('asGrading'))}</h3><p class="muted">${esc(T('asGradingNote'))}</p><div class="skel" style="height:10px;width:60%"></div></div>`;
    if (!recover) {
      if (WSA) { WSA.destroy(); WSA = null; }                // its last words reach the queue first
      await flush(false);
      await Promise.allSettled([...inflight]);               // a submission sent in time still counts
      await sendCounters(false);
    }
    let res;
    try { res = await post(base() + '/finish', {sections: [{section: 0, title: X.sections[0].title}], attempt, lang, early: !auto && !recover}); }
    catch (e) {
      $('report').innerHTML = `<div class="card err"><b>${esc(T('asFinishFail'))}.</b> ${esc(e.message)}<div class="row"><button class="primary" id="asRetryBtn">${esc(T('asRetry'))}</button></div></div>`;
      $('asRetryBtn').onclick = () => finish(auto, true);
      return;
    }
    phase = 'done'; saveProg(); clearDrafts();
    showReport(res.assessment);
  }

  /* ---------------------------------------------------------------- the report */
  const CATS = {'Problem solving': ['catPS', 'tipPS'], 'Reliability': ['catRel', 'tipRel'], 'Language knowledge': ['catLang', 'tipLang']};
  const dur = ms => { const s = Math.round(ms / 1000); return s < 60 ? s + ' s' : Math.floor(s / 60) + ' min ' + (s % 60) + ' s'; };

  function reportHtml(a){
    const pct = Math.round(100 * a.score / a.max), lv = levelOf(pct);
    const sent = a.tasks.filter(t => t.submitted).length;
    const rows = a.tasks.map((t, i) => { const f = Math.round(100 * t.fraction);
      return `<tr><td>${i + 1}. <b>${esc(t.title)}</b>${t.submitted ? '' : `<br><span class="muted">${esc(T(t.earned > 0 ? 'asDraftGraded' : 'asNoSubmit'))}</span>`}</td><td><span class="a-tier t${t.tier}">${esc(tierText(t.tier))}</span></td>
        <td class="a-num">${t.passed}/${t.total}</td><td class="a-num">${t.earned}/${t.available}</td><td>${dashBar(f)}<span class="muted a-f">${f} %</span></td><td class="a-num">×${t.tier}</td><td class="a-num">+${round1(t.weighted)}</td></tr>`; }).join('');
    const cats = Object.entries(a.categories || {}).filter(([, v]) => v.max > 0).map(([name, v]) => { const p = Math.round(100 * v.got / v.max), info = CATS[name];
      return `<div class="hrow a-cat"><span class="n">${esc(info ? T(info[0]) : name)}</span>${dashBar(p)}<span class="p t-${levelOf(p)}">${p} %</span></div>`; }).join('') || `<p class="muted">${esc(T('asNoCat'))}</p>`;
    const fix = [];
    a.tasks.forEach((t, i) => {
      const label = T('asTask') + ' ' + (i + 1) + ' · ' + t.title, f = Math.round(100 * t.fraction);          // plain text: esc() is applied where it is printed
      if (!t.submitted && t.fraction < 1) fix.push(t.earned > 0 ? {pr: 'mid', label: `${label} · ${f} %`, tip: T('asFixDraft')} : {pr: 'hi', label, tip: T('asFixSent')});
      else if (t.fraction < 0.6) fix.push({pr: 'hi', label: `${label} · ${f} %`, tip: T('asFixTask')});
    });
    Object.entries(a.categories || {}).forEach(([name, v]) => { const p = v.max ? Math.round(100 * v.got / v.max) : 100, info = CATS[name]; if (p < 80 && info) fix.push({pr: p < 60 ? 'hi' : 'mid', label: `${T(info[0])} · ${p} %`, tip: T(info[1])}); });
    const prLabel = {hi: T('dPrio'), mid: T('dReinf'), lo: T('dWatch')}, rank = {hi: 0, mid: 1, lo: 2};
    fix.sort((x, y) => rank[x.pr] - rank[y.pr]);                 // the priorities first (a stable sort: the tasks keep their order)
    const fixHtml = fix.length ? fix.slice(0, 8).map(w => `<div class="opp"><span class="pr pr-${w.pr}">${esc(prLabel[w.pr])}</span><div><b>${esc(w.label)}</b><span class="tip">${esc(w.tip)}</span></div></div>`).join('') : `<p class="muted">${esc(T('asFixNone'))}</p>`;
    const bonus = a.bonus_eligible ? T('asBonusYes')(round1(a.bonus)) : a.finished_early ? T('asBonusNoTasks') : T('asBonusNoTime');
    const g = a.integrity || zero();
    const integHtml = !a.integrity_on ? `<p class="muted">${esc(T('asIntOff'))}</p>`
      : (g.switches || g.pastes) ? `<ul class="a-rules">${g.switches ? `<li>${esc(T('asIntSwitches')(g.switches, dur(g.away_ms)))}</li>` : ''}${g.pastes ? `<li>${esc(T('asIntPastes')(g.pastes, g.paste_chars, g.paste_max))}</li>` : ''}</ul><p class="muted">${esc(T('asIntNote'))}</p>`
      : `<p>${esc(T('asIntNone'))}</p><p class="muted">${esc(T('asIntNote'))}</p>`;
    return `<div id="saveNote" class="noprint"></div><div class="section-head" style="margin:8px auto 26px"><span class="eyebrow">${esc(T('asReport'))}</span></div>
      <div class="dash"><div class="dash-top"><div><h3>${esc(X.title || T('asTitle'))}<span class="sub">· ${esc(T('asSub')(profileText(a.profile), a.minutes))}</span></h3></div>
        <span class="badge">${esc(a.score >= a.pass_line ? T('asPassOk') : T('asPassNo'))}</span></div>
      <div class="dash-body no-radar">
        <div class="panel kpi"><div class="v t-${lv}">${a.score}<small>${esc(T('asOutOf'))}</small></div><div class="l">${esc(T('asScoreLbl'))} · ${esc(T('asBase')(round1(a.base), round1(a.bonus)))}</div></div>
        <div class="panel kpi"><div class="v">${sent}<small>${esc(T('asOf'))} ${a.tasks.length}</small></div><div class="l">${esc(T('asKTasks'))}</div></div>
        <div class="panel kpi"><div class="v">${a.passed}<small>${esc(T('asOf'))} ${a.total}</small></div><div class="l">${esc(T('asKTests'))}</div></div>
        <div class="panel kpi"><div class="v">${round1(a.used_min)}<small>/ ${a.minutes} ${esc(T('asMin'))}</small></div><div class="l">${esc(T('asKTime'))}</div></div>
        <div class="panel s12"><h4>${esc(T('asByTask'))}</h4><div class="a-scroll"><table class="tbl a-table"><thead><tr>${T('asCol').map(c => `<th>${esc(c)}</th>`).join('')}</tr></thead><tbody>${rows}</tbody></table></div></div>
        <div class="panel s6"><h4>${esc(T('asByCat'))}</h4>${cats}</div>
        <div class="panel s6"><h4>${esc(T('asTimeH'))}</h4><p>${esc(T('asTimeLine')(round1(a.used_min), a.minutes))}</p><p>${esc(bonus)}</p></div>
        <div class="panel s6"><h4>${esc(T('asFixH'))}</h4>${fixHtml}</div>
        <div class="panel s6"><h4>${esc(T('asIntH'))}</h4>${integHtml}</div>
        <div class="panel s12"><details id="asHow"><summary><b>${esc(T('asHowH'))}</b></summary><p class="muted">${esc(T('asHow0'))}</p><ul class="a-rules">${[1, 2, 3, 4, 5, 6].map(n => `<li>${esc(T('asHow' + n))}</li>`).join('')}</ul></details></div>
      </div></div>
      <div class="row noprint" style="justify-content:center;margin-top:24px"><button class="primary lg" id="retakeBtn">${esc(T('asRetake'))}</button><a class="btn lg" href="/">${esc(T('asAnother'))}</a><a class="btn lg" href="/history?exam=${encodeURIComponent(X.id)}">${esc(T('asHistory'))}</a><button class="lg" id="printBtn">${esc(T('dPrint'))}</button></div>`;
  }
  function showReport(a){
    hideTip(); window.scrollTo(0, 0);
    if (!a) { $('report').innerHTML = `<div class="card err">${esc(T('asFinishFail'))}.</div>`; return; }
    $('report').innerHTML = reportHtml(a);
    $('retakeBtn').onclick = () => { forget(key()); clearDrafts(); location.reload(); };     // a new attempt starts from the pre-screen
    $('printBtn').onclick = () => window.print();
  }

  return {is, start};
})();
