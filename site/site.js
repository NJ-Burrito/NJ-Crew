(function () {
  const data = JSON.parse(document.getElementById('data').textContent);
  const svg = document.getElementById('scene');
  const scene = CrewScene(svg, data.labels);
  window.sceneAt = (n) => { cancelAnimationFrame(raf); timers.forEach(clearTimeout); const S = [{ x: .35, gate: 0, stroke: .1, pass: null, crates: ['ok', 'empty'] }, { x: 1, gate: 0, stroke: .3, pass: false, crates: ['ok', 'empty'] }, { x: 1.1, gate: 1, stroke: .5, pass: true, crates: ['ok', 'ok'] }, { x: 2, gate: 1, stroke: 0, pass: true, crates: ['ok', 'ok'] }][n]; scene.draw({ ...S, time: 1.3 + n }); };
  window.sceneRaw = (s) => { cancelAnimationFrame(raf); timers.forEach(clearTimeout); scene.draw(s); };   // the README banner is captured frame by frame
  const still = matchMedia('(prefers-reduced-motion: reduce)');
  const boxes = [...document.querySelectorAll('.spoil input')];
  const verdict = document.getElementById('verdict'), answer = document.getElementById('answer');
  let x = 0, target = 1, gate = 0, stroke = 0, judged = false, touched = false, last = 0, raf = 0, seen = true, timers = [];

  const code = () => boxes.reduce((n, b) => n + (b.checked ? +b.value : 0), 0);
  const passes = () => code() === 0;

  function crates() {
    const n = code();
    return [n & 2 ? 'gone' : 'ok', n & 29 ? 'empty' : 'ok'];
  }
  function show() {
    verdict.textContent = passes() ? data.pass : data.fail;
    verdict.classList.toggle('shut', !passes());
    document.getElementById('face').classList.toggle('shut', !passes());
    answer.textContent = data.answers[code()].join('\n');
  }
  function paint(time) {
    scene.draw({ x, gate, stroke, time, crates: crates(), pass: judged ? passes() : null });
  }
  function settle() { x = passes() ? 2 : 1; gate = passes() ? 1 : 0; judged = true; stroke = 0.1; paint(0); }

  function frame(now) {
    const dt = Math.min(0.05, (now - last) / 1000 || 0); last = now;
    if (judged) target = passes() ? 2 : 1;
    const wantGate = judged && (passes() || x > 1.02) ? 1 : 0;   // never drop the board on the boat
    gate += Math.max(-dt * 2.4, Math.min(dt * 2.4, wantGate - gate));
    if (target < 2 || gate > 0.8) {
      const d = target - x, step = Math.sign(d) * Math.min(Math.abs(d), dt * Math.max(0.12, Math.min(0.5, Math.abs(d) * 1.4)));
      x += step;
      stroke += step ? Math.sign(step) * dt * 0.75 : 0;
    }
    if (!judged && x > 0.995) { judged = true; show(); }
    paint(now / 1000);
    raf = requestAnimationFrame(frame);
  }
  function run() {
    cancelAnimationFrame(raf);
    if (still.matches) { settle(); return; }
    if (seen && !document.hidden) { last = performance.now(); raf = requestAnimationFrame(frame); }
  }

  boxes.forEach((b) => b.addEventListener('change', () => {
    touched = true; timers.forEach(clearTimeout);
    judged = true; show();
    if (still.matches) settle();
  }));

  // On arrival the page plays the story once: a report with no evidence is stopped, then fixed, then let through.
  if (still.matches) boxes.forEach((b) => { b.checked = false; });
  else {
    boxes.forEach((b, i) => { b.checked = i === 0; });
    verdict.textContent = '…'; answer.textContent = ''; document.getElementById('face').classList.add('shut');
    timers.push(setTimeout(function fix() {
      if (touched) return;
      if (!judged) { timers.push(setTimeout(fix, 300)); return; }
      timers.push(setTimeout(() => { if (!touched) { boxes[0].checked = false; show(); } }, 3200));
    }, 1000));
  }

  let width = 0;
  function size() {
    const w = svg.clientWidth + svg.clientHeight * 1e4;
    if (w === width) return;
    width = w; scene.layout(w); still.matches ? settle() : paint(last / 1000);
  }
  addEventListener('resize', size);
  size();
  if (still.matches) show();
  new IntersectionObserver((e) => { seen = e[0].isIntersecting; run(); }).observe(svg);
  document.addEventListener('visibilitychange', run);
  still.addEventListener('change', () => { show(); run(); });

  const copy = document.getElementById('copy'), label = copy.textContent;
  copy.addEventListener('click', async () => {
    const text = document.getElementById('prompt');
    try { await navigator.clipboard.writeText(text.textContent); copy.textContent = data.copied; }
    catch { getSelection().selectAllChildren(text); }   // no clipboard permission: leave the text selected
    setTimeout(() => { copy.textContent = label; }, 2000);
  });
})();

/* the header: it knows which part of the page is on screen, and when the opening has gone by */
(function () {
  const root = document.documentElement, links = [...document.querySelectorAll('.nav .sec')], parts = links.map((a) => document.querySelector(a.getAttribute('href')));
  let due = false;
  const look = () => { due = false; root.classList.toggle('past', scrollY > 60); let at = -1; parts.forEach((p, i) => { const r = p && p.getBoundingClientRect(); if (r && r.top < innerHeight * .45 && r.bottom > innerHeight * .25) at = i; }); links.forEach((a, i) => { if (i === at) a.setAttribute('aria-current', 'true'); else a.removeAttribute('aria-current'); }); };
  addEventListener('scroll', () => { if (!due) { due = true; requestAnimationFrame(look); } }, { passive: true }); addEventListener('resize', look); look();
})();
