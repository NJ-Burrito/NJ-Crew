/* The canal lock: a crew rows its report to a gate. The keeper opens only when every crate carries a light (its evidence); past the gate, a person decides.
   Printed parts on one stage of 1536 x 1024. Everything is a function of the state passed to draw(), so the banner can be captured frame by frame. */
(function () {
  const SIZE = {boat:[1474,290],lead:[363,661],arm:[333,285],lit:[310,426],empty:[308,402],gateL:[377,589],gateR:[371,515],lamp:[274,589],no:[537,331],yes:[541,343],you:[335,865],r1:[419,437],r2:[443,427],r3:[402,437],o1:[1294,184],o2:[1297,193],o3:[1291,179]};
  const lerp = (a, b, t) => a + (b - a) * t, cl = (t) => Math.min(1, Math.max(0, t)), io = (t) => t * t * (3 - 2 * t);
  const base = new URL('art/', document.currentScript.src).href;

  window.CrewScene = function (root, labels) {
    root.textContent = '';
    const stage = document.createElement('div'); stage.className = 'lock'; root.appendChild(stage);
    const add = (name, k, parent = stage, cls = '') => {
      const n = document.createElement('img'), [w, h] = SIZE[name] || [1536, 1024];
      n.src = `${base}${name}.webp`; n.alt = ''; n.draggable = false; n.className = `p ${cls || name}`; n.width = w; n.height = h; n.style.width = `${w * k}px`; n.style.height = `${h * k}px`; parent.appendChild(n); return n;
    };
    const box = (cls, parent = stage) => { const n = document.createElement('div'); n.className = `p ${cls}`; parent.appendChild(n); return n; };
    const tag = (cls, text, parent) => { const n = box(`tag ${cls}`, parent); n.textContent = text; return n; };
    const put = (n, x, y, r = 0, sx = 1, sy = sx) => { n.style.transform = `translate(${x.toFixed(2)}px,${y.toFixed(2)}px) rotate(${r.toFixed(2)}deg) scale(${sx.toFixed(4)},${sy.toFixed(4)})`; };

    add('lock', 1, stage, 'back');
    const glints = [0, 1].map((i) => { const n = add('glints', 1, stage, `glint g${i}`); n.width = 1536; n.height = 374; n.style.height = '374px'; return n; });
    const you = add('you', .29), youTag = tag('t-you', labels.you);
    const L = add('gateL', .815), R = add('gateR', .85), lamp = add('lamp', .47), glow = box('glow');
    const no = add('no', .62), yes = add('yes', .62), keepTag = tag('t-gate', labels.gate);
    put(you, 1262, 372); put(youTag, 1240, 330); put(lamp, 1398, -12); put(glow, 1292, -56); put(keepTag, 902, 290);

    // the boat, in its own units (one unit = one pixel of the stage at full size)
    const boat = box('boat'), K = .56;
    const mirror = add('boat', K, boat, 'mirror');
    add('boat', K, boat, 'hull');
    const arm = add('arm', .44, boat), lead = add('lead', .44, boat);   // the far arm: it comes out from behind the coat, at the shoulder
    const spots = [250, 392, 534];
    const bodies = spots.map((x, i) => add(`r${i + 1}`, .4, boat, 'row'));
    const crates = labels.items.map((name, i) => { const g = box('crate', boat); const ok = add('lit', .31, g), bad = add('empty', .31, g), t = tag('t-item', name, g); g.style.transform = `translate(${628 + i * 82}px,${i ? -80 : -70}px)`; return { g, ok, bad, t }; });
    add('boat', K, boat, 'front');
    const oars = spots.map((x, i) => add(`o${i + 1}`, .4, boat, 'oar'));
    const leadTag = tag('t-lead', labels.lead, boat), workTag = tag('t-work', labels.workers, boat);
    put(mirror, 0, 262, 0, 1, -.55); put(leadTag, 24, -268); put(workTag, 372, -170);
    let k = 1;

    function layout() {
      const w = root.clientWidth, h = root.clientHeight; k = Math.max(w / 1536, h / 1024);
      const small = w < 700, spare = 1536 * k - w;                       // a phone sees part of the stage and follows the boat
      stage.dataset.small = small; stage.style.setProperty('--k', k); stage.spare = spare;
    }

    /* x: 0 start, 1 at the gate, 2 at the dock. gate: 0 shut, 1 open. stroke: rowing phase in turns.
       crates: per item 'ok' | 'empty' | 'gone'. pass: true | false | null (not judged yet) */
    function draw(st) {
      const t = st.time, near = cl(st.x), far = io(cl(st.x - 1)), bob = Math.sin(t * 1.7) * 3, s = lerp(1.06, .6, far);
      const bx = lerp(lerp(-760, 108, near), 918, far), by = lerp(716, 640, far) + bob * s;
      put(boat, bx, by, Math.sin(t * 1.7 + 1) * .5, s);
      const a = st.stroke * Math.PI * 2, pull = Math.cos(a), dip = Math.sin(a);
      bodies.forEach((n, i) => { const d = Math.sin(t * 1.9 + i * 1.3) * .5; put(n, spots[i] - 84, -128 + Math.abs(pull) * 2, 5 + 7 * pull + d); });
      oars.forEach((n, i) => put(n, spots[i] - 74 + 16 * pull, -26 - 5 * dip, 19 + 8 * dip - 3 * pull));
      const cheer = st.pass === true ? 1 : 0, scold = st.pass === false ? 1 : 0;
      put(lead, 6, -222, Math.sin(t * 1.2) * .8 + 1.5 * pull * (st.x < .995 ? 1 : 0));
      put(arm, 112, -202, cheer ? -14 + Math.sin(t * 7) * 7 : scold ? 11 + Math.sin(t * 2) * 3 : 3 + 6 * pull);
      st.crates.forEach((c, i) => { const q = crates[i]; q.ok.style.opacity = c === 'ok' ? 1 : 0; q.bad.style.opacity = c === 'empty' ? 1 : 0; q.g.dataset.is = c; });
      // the two leaves swing away from us: they narrow towards their hinges
      const g = io(st.gate);
      put(L, 880, 316, 0, lerp(1, .13, g), 1); put(R, 1138, 358, 0, lerp(1, .13, g), 1); R.style.transformOrigin = '100% 0';
      no.style.opacity = st.pass === true ? 0 : 1; yes.style.opacity = st.pass === true ? 1 : 0;
      put(no, 568, 156, scold ? Math.sin(t * 9) * 1.6 : Math.sin(t * 1.1) * .8); put(yes, 566, 150 + Math.abs(Math.sin(t * 4.2)) * 7, 0);
      you.style.opacity = youTag.style.opacity = cl(g * 2.4 - .6); put(you, 1262, 372, far * Math.sin(t * 3) * 1.2);
      glow.style.opacity = .55 + .3 * Math.sin(t * 5) * Math.sin(t * 2.3);
      glints.forEach((n, i) => { n.style.opacity = Math.max(0, Math.sin(t * 1.4 + i * Math.PI)) * .75; put(n, i ? Math.sin(t * .8) * 14 : -Math.sin(t * .7) * 14, 650, 0, i ? -1 : 1, 1); });
      const want = stage.spare > 0 ? cl((bx + 420 * s - (root.clientWidth / k) / 2) / (1536 - root.clientWidth / k)) : 0;
      stage.style.transform = `translate(${(-stage.spare * want).toFixed(1)}px,${root.dataset.low ? (root.clientHeight - 1024 * k).toFixed(1) : 0}px) scale(${k})`;
    }
    layout();
    return { layout, draw };
  };
})();
