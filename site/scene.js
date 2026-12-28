/* The picture on the page and in the README banner: one boat, one gate, one person who decides.
   Everything is a function of the state passed to draw(), so the banner can be captured frame by frame. */
(function () {
  const NS = 'http://www.w3.org/2000/svg';
  const C = { white: '#F4FBFA', lead: '#FFC83D', shut: '#F0563A', you: '#8FE0CF', water: '#0A444B', wave: '#135F67', ink: '#0B2E33', post: '#C9E4E0' };
  const H = 330, DECK = 226, SURFACE = 244;

  function el(parent, tag, attrs, text) {
    const n = document.createElementNS(NS, tag);
    for (const k in attrs) n.setAttribute(k, attrs[k]);
    if (text != null) n.textContent = text;
    parent.appendChild(n);
    return n;
  }

  window.CrewScene = function (svg, labels) {
    let W = 0, p = {};
    const lerp = (a, b, t) => a + (b - a) * t;

    function layout(width) {
      const small = width < 700;
      W = small ? 420 : Math.max(900, Math.min(1500, width));
      svg.setAttribute('viewBox', `0 0 ${W} ${H}`);
      svg.classList.toggle('small', small);
      svg.textContent = '';
      const s = small ? 0.66 : 1;
      p = { s, small, gate: small ? W * 0.62 : Math.min(W * 0.6, W - 512), len: 300 * s };
      p.start = small ? 6 : W * 0.05;
      p.before = p.gate - p.len - 14;
      p.after = small ? p.before + 58 : p.gate + 38;

      // gate post and lamp stand behind the boat
      el(svg, 'rect', { x: p.gate - 5, y: 76, width: 10, height: 200, rx: 5, fill: C.post });
      p.lamp = el(svg, 'circle', { cx: p.gate, cy: 66, r: 25 });
      p.sign = el(svg, 'path', { fill: 'none', 'stroke-width': 6.5, 'stroke-linecap': 'round', 'stroke-linejoin': 'round' });
      el(svg, 'text', { x: p.gate, y: 26, 'text-anchor': 'middle', class: 'lab' }, labels.gate);

      // the person who decides
      const yx = W - (small ? 56 : 92);
      el(svg, 'rect', { x: yx - (small ? 40 : 62), y: 214, width: 200, height: 16, rx: 5, fill: C.post });
      for (const d of [-14, 24]) el(svg, 'rect', { x: yx + d, y: 228, width: 9, height: 60, fill: C.post });
      p.arm = el(svg, 'path', { stroke: C.you, 'stroke-width': 13, 'stroke-linecap': 'round', fill: 'none' });
      el(svg, 'path', { d: `M${yx} 202V142`, stroke: C.you, 'stroke-width': 25, 'stroke-linecap': 'round' });
      el(svg, 'circle', { cx: yx, cy: 104, r: 17, fill: C.you });
      el(svg, 'text', { x: yx, y: 70, 'text-anchor': 'middle', class: 'lab' }, labels.you);
      p.yx = yx;

      p.boat = el(svg, 'g', {});
      const b = p.boat;
      p.crates = labels.items.map((name, i) => {
        const g = el(b, 'g', {});
        const x = 212 + i * 41;
        const box = el(g, 'rect', { x, y: DECK - 40, width: 36, height: 38, rx: 4 });
        const t = el(g, 'text', { x: x + 18, y: DECK - 15, 'text-anchor': 'middle', class: 'crate' }, name);
        return { box, t };
      });
      p.cox = el(b, 'path', { d: `M36 ${DECK - 16}V${DECK - 54}`, stroke: C.lead, 'stroke-width': 22, 'stroke-linecap': 'round' });
      el(b, 'circle', { cx: 36, cy: DECK - 88, r: 15, fill: C.lead });
      p.rowers = [80, 125, 170].map((x) => ({
        x,
        body: el(b, 'path', { stroke: C.white, 'stroke-width': 22, 'stroke-linecap': 'round' }),
        head: el(b, 'circle', { r: 15, fill: C.white }),
      }));
      el(b, 'path', { d: `M4 ${DECK}H300C290 ${DECK + 26} 270 ${DECK + 32} 246 ${DECK + 32}H58C30 ${DECK + 32} 12 ${DECK + 24} 4 ${DECK}Z`, fill: C.white });
      p.oars = p.rowers.map(() => el(b, 'path', { stroke: C.lead, 'stroke-width': 6, 'stroke-linecap': 'round', fill: 'none' }));
      p.leadLab = el(b, 'text', { x: 36, y: DECK - 116, 'text-anchor': 'middle', class: 'lab in' }, labels.lead);
      p.workLab = el(b, 'text', { x: 150, y: DECK - 116, 'text-anchor': 'middle', class: 'lab in' }, labels.workers);

      // the board that stops the boat, then the water in front of everything
      p.board = el(svg, 'rect', { x: p.gate - 11, width: 22, height: 112, rx: 4, fill: C.shut });
      p.water = el(svg, 'path', { fill: C.water });
      p.wave = el(svg, 'path', { fill: 'none', stroke: C.wave, 'stroke-width': 5, 'stroke-linecap': 'round' });
    }

    /* x: 0 start, 1 at the gate, 2 at the dock. gate: 0 shut, 1 open. stroke: rowing phase in turns.
       crates: per item 'ok' | 'empty' | 'gone'. pass: true | false | null (not judged yet) */
    function draw(st) {
      const pos = st.x <= 1 ? lerp(p.start, p.before, st.x) : lerp(p.before, p.after, st.x - 1);
      const bob = Math.sin(st.time * 2.1) * 1.6;
      p.boat.setAttribute('transform', `translate(${pos} ${(1 - p.s) * DECK + bob}) scale(${p.s})`);
      const a = st.stroke * Math.PI * 2;
      p.rowers.forEach((r, i) => {
        const lean = 13 + 10 * Math.cos(a);
        r.body.setAttribute('d', `M${r.x} ${DECK - 16}L${r.x + lean} ${DECK - 53}`);
        r.head.setAttribute('cx', r.x + lean * 1.65);
        r.head.setAttribute('cy', DECK - 87 + Math.abs(lean) * 0.12);
        const bx = r.x - 26 + 26 * Math.cos(a), by = DECK + 38 + 9 * Math.sin(a);
        p.oars[i].setAttribute('d', `M${r.x + lean * 0.8 + 6} ${DECK - 26}L${bx} ${by}`);
      });
      st.crates.forEach((c, i) => {
        const { box, t } = p.crates[i];
        box.setAttribute('fill', c === 'ok' ? C.lead : 'none');
        box.setAttribute('stroke', c === 'ok' ? C.lead : C.shut);
        box.setAttribute('stroke-width', 3.5);
        box.setAttribute('stroke-dasharray', c === 'gone' ? '5 6' : 'none');
        t.setAttribute('fill', c === 'ok' ? C.ink : C.white);
        t.setAttribute('opacity', c === 'gone' ? 0 : 1);
      });
      p.board.setAttribute('y', lerp(146, 262, st.gate));
      const g = p.gate;
      p.lamp.setAttribute('fill', st.pass == null ? C.post : st.pass ? C.white : C.shut);
      p.sign.setAttribute('stroke', st.pass ? C.water : C.white);
      p.sign.setAttribute('d', st.pass == null ? '' : st.pass ? `M${g - 10} 67l7 8 13-16` : `M${g - 8} 58l16 16M${g + 8} 58l-16 16`);
      const up = Math.max(0, Math.min(1, (st.x - 1.55) / 0.45));
      p.arm.setAttribute('d', `M${p.yx - 6} 144L${p.yx - lerp(24, 40, up)} ${lerp(182, 98, up)}`);
      let d = `M0 ${H}V${SURFACE}`, w = '';
      const n = Math.ceil(W / 60);
      for (let i = 0; i < n; i++) d += `q15 ${i % 2 ? 7 : -7} 30 0t30 0`;
      p.water.setAttribute('d', d + `V${H}Z`);
      const drift = (st.time * 14) % 120;
      for (let i = -1; i < W / 120 + 1; i++) w += `M${i * 120 + drift} 284h44M${i * 120 + 66 - drift} 308h30`;
      p.wave.setAttribute('d', w);
    }
    return { layout, draw };
  };
})();
