/* Escala Web — "snap" language switch.
   The letters on screen crumble into dust that drifts away; the same dust then flies back
   and settles into the letters of the new language. One full-viewport canvas, pixels written
   straight into an ImageData buffer, so it stays smooth with ~20k particles on a phone.
   Only text inside the viewport takes part; everything else swaps instantly.
   Usage: Dust.snap(elements, swap) -> Promise. `swap()` must change the text. */
(function(){
const MAX = matchMedia('(pointer: coarse)').matches ? 9000 : 20000;
const OUT_MS = 1250, IN_MS = 1300, SWEEP = 0.45; // sweep: share of the time the left→right wave takes
const easeOut = t => 1 - Math.pow(1 - t, 3);
const easeInOut = t => t < .5 ? 4*t*t*t : 1 - Math.pow(-2*t + 2, 3) / 2;

/* split an element into per-letter spans so each glyph can be measured */
function split(el){
  const parts = el.textContent.split(/(\s+)/), out = [];
  el.textContent = '';
  parts.forEach(w => {
    if (!w) return;
    if (/^\s+$/.test(w)) { el.appendChild(document.createTextNode(w)); return; }
    const wrap = document.createElement('span'); wrap.style.whiteSpace = 'nowrap';
    for (const c of w) { const s = document.createElement('span'); s.textContent = c; s.style.display = 'inline-block'; wrap.appendChild(s); out.push(s); }
    el.appendChild(wrap);
  });
  return out;
}

/* paint every letter of `els` onto ctx (device px) and hide the real letters */
function paint(ctx, els, k){
  const spans = [];
  els.forEach(el => spans.push(...split(el)));
  const cache = new Map();
  spans.forEach(s => {
    const r = s.getBoundingClientRect();
    if (r.bottom < 0 || r.top > innerHeight || !r.width) { s.style.opacity = '0'; return; }
    let st = cache.get(s.parentNode.parentNode);
    if (!st) {
      const cs = getComputedStyle(s);
      let color = cs.webkitTextFillColor && cs.webkitTextFillColor !== cs.color && !/rgba\(.*,\s*0\)$/.test(cs.webkitTextFillColor) ? cs.webkitTextFillColor : cs.color;
      if (/rgba\(.*,\s*0\)$/.test(color) || color === 'transparent') color = '#f2f2f2';
      st = { font: `${cs.fontStyle} ${cs.fontWeight} ${parseFloat(cs.fontSize) * k}px ${cs.fontFamily}`, color, up: cs.textTransform === 'uppercase', low: cs.textTransform === 'lowercase' };
      cache.set(s.parentNode.parentNode, st);
    }
    let ch = s.textContent; if (st.up) ch = ch.toUpperCase(); else if (st.low) ch = ch.toLowerCase();
    ctx.font = st.font; ctx.fillStyle = st.color;
    const m = ctx.measureText(ch);
    const asc = m.fontBoundingBoxAscent || m.actualBoundingBoxAscent || parseFloat(st.font) * .8;
    const desc = m.fontBoundingBoxDescent || m.actualBoundingBoxDescent || parseFloat(st.font) * .2;
    const base = r.top * k + (r.height * k - (asc + desc)) / 2 + asc;
    ctx.fillText(ch, r.left * k, base);
    s.style.opacity = '0';
  });
}

/* sample the painted text into particles {x,y,c} in device px */
function sample(ctx, w, h, gapMin){
  const d = new Uint32Array(ctx.getImageData(0, 0, w, h).data.buffer);
  let n = 0;
  for (let i = 0; i < d.length; i += 3) if ((d[i] >>> 24) > 110) n++;
  const gap = Math.max(gapMin, Math.ceil(Math.sqrt(n * 3 / MAX)));
  const ps = [];
  for (let y = 0; y < h; y += gap) for (let x = 0; x < w; x += gap) {
    const v = d[y * w + x];
    if ((v >>> 24) > 110) ps.push({ x, y, c: (v & 0x00ffffff) });
  }
  return { ps, gap };
}

function snap(els, swap){
  const k = Math.min(devicePixelRatio || 1, 2);
  const W = Math.ceil(innerWidth * k), H = Math.ceil(innerHeight * k);
  const cv = document.createElement('canvas');
  cv.width = W; cv.height = H;
  cv.setAttribute('aria-hidden', 'true');
  cv.style.cssText = 'position:fixed;inset:0;width:100vw;height:100vh;pointer-events:none;z-index:110';
  const off = document.createElement('canvas'); off.width = W; off.height = H;
  const octx = off.getContext('2d', { willReadFrequently: true });
  const ctx = cv.getContext('2d');
  if (!ctx || !octx) { swap(); return Promise.resolve(); }
  const img = ctx.createImageData(W, H), buf = new Uint32Array(img.data.buffer);
  document.body.appendChild(cv);

  const plot = (x, y, s, rgb, a) => {
    if (a <= 0.02) return;
    const A = (a > 1 ? 255 : a * 255) << 24 >>> 0, px = (rgb | A) >>> 0;
    const x0 = x | 0, y0 = y | 0;
    if (x0 < 0 || y0 < 0 || x0 + s > W || y0 + s > H) return;
    for (let j = 0; j < s; j++) { const o = (y0 + j) * W + x0; for (let i = 0; i < s; i++) buf[o + i] = px; }
  };
  const frame = draw => new Promise(res => {
    const t0 = performance.now();
    const tick = now => {
      buf.fill(0);
      const done = draw(now - t0);
      ctx.putImageData(img, 0, 0);
      if (done) res(); else requestAnimationFrame(tick);
    };
    requestAnimationFrame(tick);
  });

  /* ── out: crumble left → right, drift up and to the right like ash in a breeze ── */
  paint(octx, els, k);
  const A = sample(octx, W, H, Math.max(1, Math.round(k)));
  const a = A.ps, sa = Math.max(1, A.gap);
  let minX = Infinity, maxX = -Infinity;
  a.forEach(p => { if (p.x < minX) minX = p.x; if (p.x > maxX) maxX = p.x; });
  const spanX = Math.max(1, maxX - minX), drift = 90 * k;
  a.forEach(p => {
    p.ox = p.x; p.oy = p.y;
    p.d = ((p.x - minX) / spanX) * SWEEP + Math.random() * .18;           // when it lets go
    p.l = .35 + Math.random() * .3;                                        // how long it lives
    p.vx = (.4 + Math.random()) * drift; p.vy = -(.2 + Math.random() * .9) * drift;
    p.w = Math.random() * 6.28; p.f = 1 + Math.random() * 3;               // wobble phase / freq
  });
  const outP = frame(ms => {
    const T = ms / OUT_MS;
    for (const p of a) {
      const t = (T - p.d) / p.l;
      if (t <= 0) { plot(p.ox, p.oy, sa, p.c, 1); continue; }
      const e = t > 1 ? 1 : t, q = e * e;
      p.x = p.ox + p.vx * q + Math.sin(p.w + e * p.f * 3) * 6 * k * e;
      p.y = p.oy + p.vy * q;
      plot(p.x, p.y, e < .6 ? sa : Math.max(1, sa - 1), p.c, 1 - easeOut(e));
    }
    return T >= 1;
  });

  /* ── in: the same dust comes back and settles into the new letters ── */
  return outP.then(() => {
    swap();
    const now = els.filter(el => el.isConnected && el.textContent.trim());
    octx.clearRect(0, 0, W, H);
    paint(octx, now, k);
    const B = sample(octx, W, H, Math.max(1, Math.round(k)));
    const b = B.ps, sb = Math.max(1, B.gap);
    let mn = Infinity, mx = -Infinity;
    b.forEach(p => { if (p.x < mn) mn = p.x; if (p.x > mx) mx = p.x; });
    const sx = Math.max(1, mx - mn);
    b.forEach((p, i) => {
      const src = a.length ? a[(Math.random() * a.length) | 0] : null;
      p.sx = src ? src.x + (Math.random() - .5) * 30 * k : p.x + (.5 + Math.random()) * drift;
      p.sy = src ? src.y + (Math.random() - .5) * 30 * k : p.y - (.3 + Math.random()) * drift;
      p.d = ((p.x - mn) / sx) * SWEEP + Math.random() * .15;
      p.l = .4 + Math.random() * .15;
      p.cv = (Math.random() - .5) * 60 * k;                                 // curve of the flight path
    });
    return frame(ms => {
      const T = ms / IN_MS;
      let settled = true;
      for (const p of b) {
        const t = (T - p.d) / p.l;
        if (t >= 1) { plot(p.x, p.y, sb, p.c, 1); continue; }
        settled = false;
        const e = t <= 0 ? 0 : easeInOut(t), arc = Math.sin(Math.PI * e) * p.cv;
        plot(p.sx + (p.x - p.sx) * e + arc, p.sy + (p.y - p.sy) * e - arc * .4, Math.max(1, sb - 1), p.c, t <= 0 ? .0 : Math.min(1, t * 2.2));
      }
      return settled || T > 1.6;
    }).then(() => {
      /* hand over from the pixel copy to the real, crisp text */
      now.forEach(el => { el.textContent = el.textContent; el.animate && el.animate([{ opacity: .4 }, { opacity: 1 }], { duration: 220, easing: 'ease-out' }); });
      const fade = cv.animate ? cv.animate([{ opacity: 1 }, { opacity: 0 }], { duration: 220, easing: 'ease-out', fill: 'forwards' }).finished : Promise.resolve();
      return fade.then(() => cv.remove());
    });
  }).catch(e => { cv.remove(); throw e; });
}

/* reduced motion: a plain, quick crossfade */
function fade(els, swap){
  if (!document.body.animate) { swap(); return Promise.resolve(); }
  return Promise.all(els.map(el => el.animate([{ opacity: 1 }, { opacity: 0 }], { duration: 140, easing: 'ease-in', fill: 'forwards' }).finished))
    .then(() => { swap(); els.forEach(el => { el.getAnimations().forEach(x => x.cancel()); el.animate([{ opacity: 0 }, { opacity: 1 }], { duration: 200, easing: 'ease-out' }); }); });
}

window.Dust = { snap, fade };
})();
