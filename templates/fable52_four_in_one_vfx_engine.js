/* 总裁陛下 EP27 · Tesla × SpaceX deal-collapse VFX engine
 * Deterministic: every pixel is a pure function of window.setTime(t). No clocks, no Math.random.
 * Transparency contract
 *   opening / finale ............ fully transparent except the lower-side cards + subtitle pill
 *   stage A / stage B ........... opaque obsidian stage, host circle (1680,490,r159.5) punched to alpha 0
 *   cinema cutaways ............. only side HUD glass + a <=0.42 bottom vignette; the live video shows through
 */
(() => {
  "use strict";
  const D = window.__EP27_DATA__, IMAGES = window.EP27_IMAGES;
  const $ = id => document.getElementById(id);
  const $$ = sel => Array.from(document.querySelectorAll(sel));
  const W = 1920, H = 1080, TAU = Math.PI * 2, RAD = Math.PI / 180;
  const CX = D.portal.cx, CY = D.portal.cy, PUNCH = D.portal.punch_r || D.portal.d / 2 + 1.5;
  const world = $("world");
  const bg = $("bg").getContext("2d"), fx = $("fx").getContext("2d");
  window.__ENABLE_COVER_HOOK_BANNER__ ??= true;      // the compositor may set false to detach the hook

  /* ── maths ── */
  const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
  const lerp = (a, b, u) => a + (b - a) * u;
  const frac = x => x - Math.floor(x);
  const smooth = x => { const u = clamp(x); return u * u * (3 - 2 * u); };
  const outCubic = x => 1 - Math.pow(1 - clamp(x), 3);
  const inCubic = x => Math.pow(clamp(x), 3);
  const outExpo = x => { const u = clamp(x); return u >= 1 ? 1 : 1 - Math.pow(2, -10 * u); };
  const outBack = x => { const u = clamp(x) - 1, c = 1.9; return 1 + (c + 1) * u * u * u + c * u * u; };
  const seg = (t, start, dur) => clamp((t - start) / dur);
  const win = (t, a, b, f = .22) => smooth(Math.min((t - a) / f, (b - t) / f));
  const hash = n => frac(Math.sin(n * 127.1 + 311.7) * 43758.5453);
  const fmt = new Intl.NumberFormat("en-US");

  /* ── timeline: every beat hangs off the voice track ── */
  const T = {a1: D.stage_a_in, a2: D.a2_in, c1: D.c1_in, c1m: D.c1_mid, c1o: D.c1_out, c2: D.c2_in, c2m: D.c2_mid, c2o: D.c2_out,
             vote: D.debate_t, voteOut: D.vote_out, seal: D.stamp_t, end: D.total_dur};
  const C = D.clauses;
  const find = key => C.find(c => c.t.includes(key));
  const cue = (key, fallback) => { const c = find(key); return c ? c.s : fallback; };
  const say = (key, word, fallback) => {            // moment a given word is spoken inside a clause
    const c = find(key); if (!c) return fallback;
    const k = c.t.indexOf(word); return k < 0 ? c.s : c.ct[k];
  };
  const Q = {
    yellow:   cue("黄了", 3.76),
    file:     cue("白纸黑字", 8.68),
    dissolve: say("原地解散", "原地", 11.9),
    tslaVal:  say("估值等条款", "估值", 13.7),
    tslaSay:  cue("估值等条款", 13.12),
    spcxPrice: say("价格没谈拢", "价格", 16.4),
    plunge0:  cue("盘前跳水", 17.54),
    plunge:   say("盘前跳水", "跳水", 18.3),
    near10:   say("盘前跳水", "近", 18.6),
    evap:     cue("蒸发约", 19.46),
    deal34:   say("3.4万亿", "3.4", 23.5),
    allStock: cue("全股票合并", 25.06),
    t20:      say("持股约两成", "两成", 32.0),
    t20in:    cue("持股约两成", 30.4),
    t46:      say("四成六", "四成六", 34.2),
    t46in:    cue("四成六", 32.8),
    classB:   cue("一股十票", 35.22),
    ten:      say("一股十票", "十票", 35.9),
    v83:      say("八成投票权", "八成", 37.7),
    onePct:   cue("每差1个", 39.02),
    b340:     say("三百多亿", "三百", 41.4),
    conflict: say("利益冲突", "利益", 44.0),
    recuse:   cue("不参与", 44.8),
    board:    cue("独立董事", 46.72),
    gap:      say("独立董事", "估值", 48.0),
    lock:     say("松口", "松口", 49.6),
    vote1:    say("特斯拉打", "打", 53.7),
    vote1in:  cue("特斯拉打", 52.3),
    vote2:    say("SpaceX打", "打", 55.8),
    vote2in:  cue("SpaceX打", 54.34),
    follow:   cue("点个关注", 56.68),
  };

  /* ── DOM helpers ── */
  function show(el, opacity) { const o = clamp(opacity); el.hidden = o <= 0.001; el.style.opacity = o.toFixed(4); }
  function pose(el, opacity, transform) { show(el, opacity); el.style.transform = transform; }
  function text(el, s) { if (el.textContent !== s) el.textContent = s; }

  /* ── real SEC paper: page instances + multiply highlighter anchored to measured word boxes (scan px) ── */
  const HL = {
    tsla_term:  {doc: "tsla", x: 329,  x2: 570,  y: 2403, y2: 2428, c: "amber"},  // "terminated discussions"
    tsla_diss:  {doc: "tsla", x: 1151, x2: 1560, y: 2403, y2: 2428, c: "amber"},  // "Special Committee has been dissolved"
    tsla_val:   {doc: "tsla", x: 1642, x2: 1909, y: 2373, y2: 2398, c: "amber"},  // "with respect to valuation."
    spcx_disc:  {doc: "spcx", x: 1251, x2: 1523, y: 2477, y2: 2502, c: "crim"},   // "discontinue its evaluation"
    spcx_diss:  {doc: "spcx", x: 241,  x2: 628,  y: 2507, y2: 2532, c: "crim"},   // "has dissolved the special committee."
    spcx_price: {doc: "spcx", x: 432,  x2: 663,  y: 2477, y2: 2502, c: "crim"},   // "price and other terms."
  };
  const pages = [], pageOf = {}, marks = {};
  for (const crop of $$(".crop[data-doc]")) {
    const page = document.createElement("div"); page.className = "page";
    const img = new Image(); img.dataset.photo = crop.dataset.doc; img.alt = crop.dataset.doc.toUpperCase() + " Form 8-K, 7 Dec 2026";
    page.append(img);
    for (const [key, h] of Object.entries(HL)) {
      if (h.doc !== crop.dataset.doc) continue;
      const box = "left:" + (h.x - 6) + "px;top:" + (h.y - 5) + "px;width:" + (h.x2 - h.x + 12) + "px;height:" + (h.y2 - h.y + 10) + "px";
      const fill = document.createElement("i"); fill.className = "hl " + h.c; fill.style.cssText = box;
      const glow = document.createElement("i"); glow.className = "hlg " + h.c; glow.style.cssText = box;
      const nib = document.createElement("i"); nib.className = "nib";
      nib.style.cssText = "left:" + (h.x - 8) + "px;top:" + (h.y - 8) + "px;height:" + (h.y2 - h.y + 16) + "px";
      page.append(fill, glow, nib);
      (marks[key] ||= []).push({fill, glow, nib, w: h.x2 - h.x + 12});
    }
    crop.prepend(page);
    const o = {crop, page, w: 0, h: 0, rect: crop.dataset.rect ? crop.dataset.rect.split(",").map(Number) : null};
    pages.push(o); if (crop.id) pageOf[crop.id] = o;
  }
  /* show scan columns [x, x+w] across the crop, with scan row yc on its vertical centre */
  function setRect(o, x, yc, w) {
    const s = o.w / w;
    o.page.style.transform = "translate(" + (-x * s).toFixed(2) + "px," + (o.h / 2 - yc * s).toFixed(2) + "px) scale(" + s.toFixed(5) + ")";
  }
  function mark(key, p, t) {
    for (const m of marks[key] || []) {
      m.fill.style.transform = "scaleX(" + p.toFixed(4) + ")";
      m.glow.style.opacity = p >= 1 ? (.5 + .3 * Math.sin(t * 5.2)).toFixed(3) : "0";
      m.nib.style.opacity = p > 0 && p < 1 ? "1" : "0";
      m.nib.style.transform = "translateX(" + (m.w * p).toFixed(1) + "px)";
    }
  }

  /* ── real photographs: data-fit="sx,sy,sw" maps that source strip onto the frame width ── */
  const fits = [];
  for (const ph of $$(".ph[data-fit]")) {
    const img = new Image(); img.dataset.photo = ph.dataset.photo; img.alt = ph.dataset.photo;
    ph.append(img);
    const [sx, sy, sw] = ph.dataset.fit.split(",").map(Number);
    fits.push({ph, img, sx, sy, sw});
  }
  function zoom(holder, k, ox = 50, oy = 50) {
    const img = holder.querySelector("img");
    img.style.transformOrigin = ox + "% " + oy + "%"; img.style.transform = "scale(" + k.toFixed(4) + ")";
  }

  /* ── generated vectors ── */
  const NS = "http://www.w3.org/2000/svg";
  const svgEl = (parent, tag, attrs) => { const e = document.createElementNS(NS, tag); for (const k in attrs) e.setAttribute(k, attrs[k]); parent.append(e); return e; };
  const pathD = pts => pts.map(([x, y], i) => (i ? "L" : "M") + x.toFixed(1) + " " + y.toFixed(1)).join(" ");

  // deal-fracture crack between the two clause panels
  const crack = {main: [], forks: [], pts: []};
  (function buildCrack() {
    const svg = $("crack"), n = 34;
    for (let i = 0; i <= n; i++) {
      const x = 1419 * i / n, edge = Math.min(1, i / 3, (n - i) / 3);
      crack.pts.push([x, 65 + (hash(i * 3.7 + 1) - .5) * 52 * edge + (i % 2 ? 9 : -9) * edge]);
    }
    const d = pathD(crack.pts);
    for (const cls of ["glow", "mid", "core"]) crack.main.push(svgEl(svg, "path", {class: cls, d, pathLength: 1}));
    for (let k = 0; k < 9; k++) {
      const i = 3 + Math.floor(hash(k * 9.1 + 4) * (n - 6)), [x, y] = crack.pts[i], dir = k % 2 ? 1 : -1;
      const p1 = [x + 26 + hash(k) * 30, y + dir * (20 + hash(k + 20) * 22)], p2 = [p1[0] + 16 + hash(k + 40) * 34, p1[1] + dir * (10 + hash(k + 60) * 26)];
      const fd = pathD([[x, y], p1, p2]);
      crack.forks.push({at: i / n, els: ["mid", "core"].map(cls => svgEl(svg, "path", {class: cls, d: fd, pathLength: 1}))});
    }
  })();
  function crackHead(p) {            // stage coordinates of the travelling crack tip
    const f = clamp(p) * (crack.pts.length - 1), i = Math.min(crack.pts.length - 2, Math.floor(f)), u = f - i;
    return [56 + lerp(crack.pts[i][0], crack.pts[i + 1][0], u), 582 + lerp(crack.pts[i][1], crack.pts[i + 1][1], u)];
  }

  // illustrative pre-market gap-down (labelled 走势示意 on the card): flat at prior close, then about -10%
  const mkt = [];
  (function buildChart() {
    const n = 72;
    for (let i = 0; i < n; i++) {
      const u = i / (n - 1), j = (hash(i * 5.3) - .5);
      let y;
      if (u < .5) y = 24 + j * 7 + 3 * Math.sin(u * 46);
      else if (u < .66) { const k = (u - .5) / .16; y = lerp(25, 104, k * k * (3 - 2 * k)) + j * 8; }
      else y = 103 + j * 9 + 4 * Math.sin(u * 38) - 7 * (u - .66) / .34;
      mkt.push([u * 400, y]);
    }
    $("mkt-line").setAttribute("d", pathD(mkt));
    $("mkt-area").setAttribute("d", pathD(mkt) + " L400 122 L0 122 Z");
  })();

  // swap-ratio precision ruler
  (function buildRuler() {
    const svg = $("ruler-svg");
    for (let i = 0; i <= 40; i++) {
      const x = 452 * (.12 + .76 * i / 40), major = i % 20 === 0, mid = i % 5 === 0;
      svgEl(svg, "line", {x1: x, x2: x, y1: major ? 4 : mid ? 16 : 24, y2: 52, stroke: major ? "#fff3c9" : "#f3deb0", "stroke-opacity": major ? 1 : mid ? .75 : .4, "stroke-width": major ? 3 : 1.5});
    }
    svgEl(svg, "line", {x1: 452 * .12, x2: 452 * .88, y1: 52, y2: 52, stroke: "#ffcf6b", "stroke-width": 2});
  })();

  /* ── canvas primitives ── */
  function glow(c, x, y, r, rgb, a) {
    const g = c.createRadialGradient(x, y, 0, x, y, r);
    g.addColorStop(0, "rgba(" + rgb + "," + a + ")"); g.addColorStop(1, "rgba(" + rgb + ",0)");
    c.fillStyle = g; c.fillRect(x - r, y - r, r * 2, r * 2);
  }
  function shock(x, y, t, t0, dur, R, rgb, width = 4) {         // live canvas shockwave
    const p = (t - t0) / dur; if (p <= 0 || p >= 1) return;
    const e = outCubic(p);
    fx.save(); fx.strokeStyle = "rgb(" + rgb + ")"; fx.shadowColor = "rgb(" + rgb + ")"; fx.shadowBlur = 22;
    for (const [k, a] of [[1, 1], [.68, .55], [.4, .3]]) {
      fx.globalAlpha = a * (1 - p) * (1 - p); fx.lineWidth = width * (1 - p) + .8;
      fx.beginPath(); fx.arc(x, y, Math.max(1, R * e * k), 0, TAU); fx.stroke();
    }
    fx.restore();
  }
  function sparks(x, y, t, t0, dur, n, seed, rgb, speed = 460) { // molten sparks with gravity
    const dt = t - t0, p = dt / dur; if (p <= 0 || p >= 1) return;
    fx.save(); fx.lineCap = "round"; fx.shadowColor = "rgb(" + rgb + ")"; fx.shadowBlur = 10;
    for (let i = 0; i < n; i++) {
      const a = hash(seed + i * 1.37) * TAU, v = speed * (.3 + .7 * hash(seed + i * 7.3)), drag = 1 - .45 * p;
      const px = x + Math.cos(a) * v * dt * drag, py = y + Math.sin(a) * v * dt * drag + 320 * dt * dt;
      const qx = px - Math.cos(a) * v * .028, qy = py - (Math.sin(a) * v + 640 * dt) * .028;
      fx.globalAlpha = (1 - p) * (.5 + .5 * hash(seed + i));
      fx.strokeStyle = i % 3 ? "rgb(" + rgb + ")" : "#fff6d8"; fx.lineWidth = 1.4 + 2.2 * hash(seed + i * 3.1) * (1 - p);
      fx.beginPath(); fx.moveTo(qx, qy); fx.lineTo(px, py); fx.stroke();
    }
    fx.restore();
  }
  const clock = t => { const s = Math.max(0, t), m = Math.floor(s / 60); return "T+" + String(m).padStart(2, "0") + ":" + (s - m * 60).toFixed(2).padStart(5, "0"); };

  /* ── stage backdrop: obsidian carbon weave, molten glows, orbital telemetry ── */
  let carbon = null;
  function buildCarbon() {
    const pc = document.createElement("canvas"); pc.width = pc.height = 16;
    const p = pc.getContext("2d");
    p.fillStyle = "#08090c"; p.fillRect(0, 0, 16, 16);
    for (const [x, y, flip] of [[0, 0, 0], [8, 8, 0], [8, 0, 1], [0, 8, 1]]) {
      const g = flip ? p.createLinearGradient(x, y + 8, x + 8, y) : p.createLinearGradient(x, y, x + 8, y + 8);
      g.addColorStop(0, "#1b1d24"); g.addColorStop(.5, "#0d0e13"); g.addColorStop(1, "#15171d");
      p.fillStyle = g; p.fillRect(x + .5, y + .5, 7, 7);
    }
    carbon = bg.createPattern(pc, "repeat");
  }
  function backdrop(t, warm) {
    const base = bg.createLinearGradient(0, 0, W, H);
    base.addColorStop(0, "#07080b"); base.addColorStop(.52, "#0c0e13"); base.addColorStop(1, "#050608");
    bg.fillStyle = base; bg.fillRect(0, 0, W, H);
    bg.globalAlpha = .5; bg.fillStyle = carbon; bg.fillRect(0, 0, W, H); bg.globalAlpha = 1;
    glow(bg, 150, 1060, 980, "255,160,40", .13 + .03 * Math.sin(t * .9));
    glow(bg, CX, CY - 20, 660, warm ? "255,150,40" : "255,50,30", .17 + .04 * Math.sin(t * 1.3 + 1));
    glow(bg, 760, -120, 800, "255,226,170", .07);
    // slow diagonal specular sweep across the carbon
    const sx = lerp(-700, W + 700, frac(t / 9.5)), sw = bg.createLinearGradient(sx - 300, 0, sx + 300, 0);
    sw.addColorStop(0, "rgba(255,255,255,0)"); sw.addColorStop(.5, "rgba(255,240,210,.045)"); sw.addColorStop(1, "rgba(255,255,255,0)");
    bg.save(); bg.transform(1, 0, -.35, 1, 0, 0); bg.fillStyle = sw; bg.fillRect(-400, 0, W + 1200, H); bg.restore();
    // orbital tracks + satellites
    bg.save(); bg.translate(1210, 1290); bg.rotate(-.19); bg.lineWidth = 1.2;
    [[1560, 640, .05, 0], [1260, 500, -.07, 2.1], [980, 372, .095, 4.2]].forEach(([rx, ry, w, ph], k) => {
      bg.strokeStyle = "rgba(255,214,130," + (.075 - k * .012) + ")";
      bg.beginPath(); bg.ellipse(0, 0, rx, ry, 0, 0, TAU); bg.stroke();
      const a = -Math.PI / 2 + ph + t * w;
      for (let i = 0; i < 14; i++) {
        const b = a - i * .012 * Math.sign(w);
        bg.fillStyle = "rgba(255,226,160," + (.9 * (1 - i / 14)) + ")";
        bg.beginPath(); bg.arc(Math.cos(b) * rx, Math.sin(b) * ry, 3 - i * .16, 0, TAU); bg.fill();
      }
    });
    bg.restore();
    // hairline engineering grid
    bg.strokeStyle = "rgba(255,255,255,.028)"; bg.lineWidth = 1; bg.beginPath();
    for (let x = 56; x < W; x += 118) { bg.moveTo(x + .5, 0); bg.lineTo(x + .5, H); }
    for (let y = 22; y < H; y += 118) { bg.moveTo(0, y + .5); bg.lineTo(W, y + .5); }
    bg.stroke();
    // rising embers
    for (let i = 0; i < 46; i++) {
      const life = frac(hash(i) + t * (.03 + .035 * hash(i + 50)));
      const x = W * hash(i * 2.3) + 26 * Math.sin(t * .6 + i), y = H + 20 - life * (H + 60);
      bg.globalAlpha = Math.sin(life * Math.PI) * (.25 + .5 * hash(i + 9));
      bg.fillStyle = i % 4 ? "#ffcf6b" : "#ff5a3c";
      bg.beginPath(); bg.arc(x, y, .8 + 1.9 * hash(i + 3), 0, TAU); bg.fill();
    }
    bg.globalAlpha = 1;
    // stage / host column divider
    const dv = bg.createLinearGradient(0, 100, 0, 904);
    dv.addColorStop(0, "rgba(255,207,107,0)"); dv.addColorStop(.5, "rgba(255,207,107,.3)"); dv.addColorStop(1, "rgba(255,207,107,0)");
    bg.fillStyle = dv; bg.fillRect(1496, 100, 1, 804);
  }

  /* ── host portal: everything here lives at r >= 160; the punch below guarantees alpha 0 inside ── */
  function portal(t, born) {
    const a = smooth(born / .3);
    fx.save(); fx.globalAlpha = a;
    const sh = fx.createRadialGradient(CX, CY, 160, CX, CY, 226);
    sh.addColorStop(0, "rgba(0,0,0,.62)"); sh.addColorStop(1, "rgba(0,0,0,0)");
    fx.fillStyle = sh; fx.beginPath(); fx.arc(CX, CY, 226, 0, TAU); fx.arc(CX, CY, 160, 0, TAU, true); fx.fill();
    // champagne-gold specular ring, r 160..165
    const ring = fx.createConicGradient(t * .32, CX, CY);
    [[0, "#fff8e2"], [.07, "#f3deb0"], [.19, "#a97b33"], [.31, "#fbeecb"], [.44, "#8a6527"], [.56, "#f6e2b3"], [.66, "#ffffff"], [.78, "#c59a4c"], [.9, "#e9cf96"], [1, "#fff8e2"]]
      .forEach(([o, c]) => ring.addColorStop(o, c));
    fx.strokeStyle = ring; fx.lineWidth = 5; fx.beginPath(); fx.arc(CX, CY, 162.5, 0, TAU); fx.stroke();
    fx.strokeStyle = "rgba(255,246,214,.5)"; fx.lineWidth = 1; fx.beginPath(); fx.arc(CX, CY, 169.5, 0, TAU); fx.stroke();
    // telemetry ticks
    for (let i = 0; i < 72; i++) {
      const th = i * TAU / 72, major = i % 6 === 0;
      fx.strokeStyle = major ? "rgba(255,207,107,.95)" : "rgba(243,222,176,.42)"; fx.lineWidth = major ? 2 : 1;
      fx.beginPath(); fx.moveTo(CX + Math.cos(th) * 174, CY + Math.sin(th) * 174);
      fx.lineTo(CX + Math.cos(th) * (major ? 183 : 179), CY + Math.sin(th) * (major ? 183 : 179)); fx.stroke();
    }
    // orbiting satellite on the tick ring
    for (let i = 0; i < 16; i++) {
      const th = t * .9 - i * .035;
      fx.fillStyle = "rgba(255,240,200," + (1 - i / 16) + ")";
      fx.beginPath(); fx.arc(CX + Math.cos(th) * 178.5, CY + Math.sin(th) * 178.5, 3.2 - i * .17, 0, TAU); fx.fill();
    }
    // episode-progress gauge arching over the portal
    const a0 = 205 * RAD, a1 = 335 * RAD, prog = clamp(t / T.end);
    fx.lineCap = "round"; fx.lineWidth = 4; fx.strokeStyle = "rgba(255,255,255,.14)";
    fx.beginPath(); fx.arc(CX, CY, 196, a0, a1); fx.stroke();
    const pg = fx.createLinearGradient(CX - 180, 0, CX + 180, 0);
    pg.addColorStop(0, "#c8872a"); pg.addColorStop(.6, "#ffcf6b"); pg.addColorStop(1, "#fff6d8");
    fx.strokeStyle = pg; fx.shadowColor = "#ffb030"; fx.shadowBlur = 12;
    fx.beginPath(); fx.arc(CX, CY, 196, a0, lerp(a0, a1, prog)); fx.stroke();
    const ha = lerp(a0, a1, prog);
    fx.fillStyle = "#fffbe6"; fx.beginPath(); fx.arc(CX + Math.cos(ha) * 196, CY + Math.sin(ha) * 196, 5, 0, TAU); fx.fill();
    fx.shadowBlur = 0;
    fx.font = "600 17px 'SF Mono', Menlo, monospace"; fx.textAlign = "center"; fx.fillStyle = "rgba(255,236,190,.92)";
    fx.fillText(clock(t), CX, 262);
    fx.font = "600 13px 'Avenir Next Condensed','DIN Alternate',sans-serif"; fx.fillStyle = "rgba(255,207,107,.85)";
    fx.fillText("L I V E  ·  N A I T A N G  D E S K", CX, 238);
    // voice-telemetry bars between badge and readouts would crowd the pill; keep the lower column to the DOM readouts
    fx.restore();
  }
  function punch() {
    for (const c of [bg, fx]) {
      c.save(); c.globalCompositeOperation = "destination-out"; c.globalAlpha = 1; c.shadowBlur = 0;
      c.beginPath(); c.arc(CX, CY, PUNCH, 0, TAU); c.fillStyle = "#fff"; c.fill(); c.restore();
    }
  }

  /* ── cinema cutaway dressing: bottom-only vignette (<= .42), corner brackets, mission clock ── */
  function cinema(t, age) {
    const g = bg.createLinearGradient(0, 964, 0, H);
    g.addColorStop(0, "rgba(4,5,7,0)"); g.addColorStop(1, "rgba(4,5,7,.42)");
    bg.fillStyle = g; bg.fillRect(0, 964, W, 116);
    bg.strokeStyle = "rgba(255,214,130,.85)"; bg.lineWidth = 2.5; bg.lineCap = "square";
    for (const [x, y, dx, dy] of [[1892, 28, -1, 1], [28, 922, 1, -1], [1892, 922, -1, -1]]) {
      bg.beginPath(); bg.moveTo(x + dx * 46, y); bg.lineTo(x, y); bg.lineTo(x, y + dy * 46); bg.stroke();
    }
    bg.font = "600 17px 'SF Mono', Menlo, monospace"; bg.textAlign = "right";
    bg.lineWidth = 4; bg.strokeStyle = "rgba(0,0,0,.6)"; bg.strokeText(clock(t), 1872, 66);
    bg.fillStyle = "rgba(255,236,190,.95)"; bg.fillText(clock(t), 1872, 66);
    // molten light-streak wipes through on every cut
    const p = age / .5;
    if (p > 0 && p < 1) {
      const x = lerp(-120, W + 120, outCubic(p));
      fx.save(); fx.globalAlpha = (1 - p) * .42; fx.transform(1, 0, -.28, 1, 0, 0);   // never above the .42 vignette ceiling
      const s = fx.createLinearGradient(x - 70, 0, x + 6, 0);
      s.addColorStop(0, "rgba(255,180,60,0)"); s.addColorStop(.85, "rgba(255,214,130,.55)"); s.addColorStop(1, "rgba(255,250,235,1)");
      fx.fillStyle = s; fx.fillRect(x - 70, 0, 76, H); fx.restore();
    }
  }

  /* ── cover hook banner: -7.5 deg dry-brush fly-white stroke, hard-clipped to y >= 680 ── */
  const BW = 1000, BH = 220;
  let banner = null;
  function buildBanner() {
    banner = document.createElement("canvas"); banner.width = BW; banner.height = BH;
    const b = banner.getContext("2d"), x0 = 50, x1 = 950, yT = 54, yB = 166;
    // brush body with a loaded left heel and a frayed right tail
    b.beginPath(); b.moveTo(x0 + 16, yT + 6);
    for (let i = 1; i <= 60; i++) b.lineTo(lerp(x0 + 16, x1 - 30, i / 60), yT + (hash(i * 3.1) - .5) * 7 + 2.5 * Math.sin(i * .7));
    for (let j = 0; j <= 9; j++) { const y = lerp(yT, yB, j / 9); b.lineTo(j % 2 ? x1 - 46 - hash(j + 70) * 40 : x1 - 4 - hash(j + 80) * 16, y); }
    for (let i = 60; i >= 1; i--) b.lineTo(lerp(x0 + 10, x1 - 30, i / 60), yB + (hash(i * 4.7) - .5) * 8 + 2.5 * Math.sin(i * .5));
    b.quadraticCurveTo(x0 - 16, yB - 6, x0 - 8, (yT + yB) / 2); b.quadraticCurveTo(x0 - 12, yT + 2, x0 + 16, yT + 6);
    b.closePath();
    const body = b.createLinearGradient(x0, 0, x1, 0);
    body.addColorStop(0, "#b50f1c"); body.addColorStop(.28, "#ff3b24"); body.addColorStop(.62, "#e01a2b"); body.addColorStop(1, "#8f0b17");
    b.fillStyle = body; b.fill();
    b.globalCompositeOperation = "source-atop";
    const shade = b.createLinearGradient(0, yT, 0, yB);
    shade.addColorStop(0, "rgba(255,170,110,.42)"); shade.addColorStop(.42, "rgba(255,90,60,0)"); shade.addColorStop(1, "rgba(50,0,8,.5)");
    b.fillStyle = shade; b.fillRect(0, 0, BW, BH);
    // molten-gold dry streaks riding the bristles
    for (let i = 0; i < 16; i++) {
      const y = i < 8 ? yT + 3 + hash(i + 5) * 16 : yB - 3 - hash(i + 5) * 16, xs = x0 + hash(i * 2.9) * 420, len = 180 + hash(i * 6.1) * 420;
      const g = b.createLinearGradient(xs, 0, xs + len, 0);
      g.addColorStop(0, "rgba(255,207,107,0)"); g.addColorStop(.3, "rgba(255,236,170,.95)"); g.addColorStop(1, "rgba(255,170,40,0)");
      b.strokeStyle = g; b.lineWidth = 1.2 + hash(i + 31) * 3; b.beginPath(); b.moveTo(xs, y); b.lineTo(xs + len, y + (hash(i + 9) - .5) * 3); b.stroke();
    }
    // fly-white (飞白): bristles running dry toward the tail
    b.globalCompositeOperation = "destination-out"; b.lineCap = "round";
    for (let i = 0; i < 84; i++) {
      const y = yT + 2 + (yB - yT - 4) * hash(i * 1.7 + 2), start = lerp(x0 + 330, x1 - 20, Math.pow(hash(i * 2.3 + 8), .55)), len = 60 + hash(i * 5.9) * 380;
      b.globalAlpha = .3 + .65 * hash(i + 44); b.lineWidth = .8 + hash(i * 8.3) * 2.8;
      b.beginPath(); b.moveTo(start, y); b.lineTo(Math.min(x1 + 10, start + len), y + (hash(i + 13) - .5) * 2.4); b.stroke();
    }
    for (let i = 0; i < 26; i++) {                                // sparse skips near the heel
      const y = yT + 2 + (yB - yT - 4) * hash(i * 4.1 + 90), start = x0 + 30 + hash(i * 3.3 + 60) * 300;
      b.globalAlpha = .25 + .4 * hash(i + 120); b.lineWidth = .7 + hash(i + 140) * 1.4;
      b.beginPath(); b.moveTo(start, y); b.lineTo(start + 30 + hash(i + 160) * 120, y); b.stroke();
    }
    b.globalAlpha = 1; b.globalCompositeOperation = "source-over";
    for (let i = 0; i < 22; i++) {                                // ink flecks thrown off the tail
      b.fillStyle = i % 4 ? "#e01a2b" : "#ffcf6b"; b.globalAlpha = .55 + .4 * hash(i + 200);
      b.beginPath(); b.arc(x1 - 60 + hash(i * 2.2 + 210) * 96, yT - 2 + hash(i * 3.6 + 220) * (yB - yT + 4), .9 + hash(i + 230) * 3, 0, TAU); b.fill();
    }
    b.globalAlpha = 1;
    // lettering: molten gold + pure white, crimson-black impact outline, forward shear
    const parts = [["3.4万亿合并", "gold"], [" · ", "white"], ["突然黄了！", "white"]];
    let size = 72, total = 0;
    const family = "'Noto Sans CJK SC','Noto Sans SC','PingFang SC','Hiragino Sans GB',sans-serif";
    for (let pass = 0; pass < 2; pass++) {
      b.font = "900 " + size + "px " + family;
      total = parts.reduce((s, [str]) => s + b.measureText(str).width, 0);
      if (total > 836) size = Math.floor(size * 836 / total); else break;
    }
    b.font = "900 " + size + "px " + family; b.textBaseline = "middle"; b.textAlign = "left"; b.lineJoin = "round";
    const mid = (yT + yB) / 2 + 2;
    b.setTransform(1, 0, -.13, 1, .13 * mid, 0);
    let x = (BW - total) / 2 + 4;
    for (const [str, tone] of parts) {
      b.strokeStyle = "#1f0105"; b.lineWidth = 13; b.strokeText(str, x, mid);
      b.strokeStyle = "rgba(120,6,16,.9)"; b.lineWidth = 5; b.strokeText(str, x, mid);
      if (tone === "gold") {
        const g = b.createLinearGradient(0, mid - size * .5, 0, mid + size * .5);
        g.addColorStop(0, "#fffbe6"); g.addColorStop(.36, "#ffd978"); g.addColorStop(.6, "#f59f1c"); g.addColorStop(.84, "#ffe9a6"); g.addColorStop(1, "#d08a2a");
        b.fillStyle = g;
      } else b.fillStyle = "#ffffff";
      b.fillText(str, x, mid);
      x += b.measureText(str).width;
    }
    b.setTransform(1, 0, 0, 1, 0, 0);
  }
  function hook(t) {
    if (window.__ENABLE_COVER_HOOK_BANNER__ === false) return;
    const a = D.hook_in, z = D.hook_out;
    if (t < a || t >= z - .03) return;                              // fully retracted before hook_out
    const pin = outCubic((t - a) / .34), pout = inCubic(seg(t, z - .34, .28));
    const xa = -BW / 2 + BW * pout, xb = -BW / 2 + BW * pin;
    fx.save();
    fx.beginPath(); fx.rect(0, 680, W, 400); fx.clip();             // never above the collarbone line
    fx.translate(960, 806); fx.rotate(-7.5 * RAD);
    const k = 1 + .03 * (1 - outCubic((t - a) / .5)); fx.scale(k, k);
    fx.save(); fx.beginPath(); fx.rect(xa, -BH / 2, Math.max(0, xb - xa), BH); fx.clip();
    fx.drawImage(banner, -BW / 2, -BH / 2);
    // specular glint travelling down the stroke
    const gx = lerp(-BW / 2, BW / 2, seg(t, a + .42, .7));
    if (t > a + .42 && t < a + 1.12) {
      fx.globalCompositeOperation = "source-atop";
      const gl = fx.createLinearGradient(gx - 70, 0, gx + 70, 0);
      gl.addColorStop(0, "rgba(255,255,255,0)"); gl.addColorStop(.5, "rgba(255,250,225,.55)"); gl.addColorStop(1, "rgba(255,255,255,0)");
      fx.fillStyle = gl; fx.fillRect(gx - 70, -56, 140, 112);
    }
    fx.restore();
    // white-hot brush tip while sweeping in / retracting
    const tip = pin < 1 ? xb : pout > 0 ? xa : null;
    if (tip !== null && tip > -BW / 2 + 40 && tip < BW / 2 - 40) {
      const tg = fx.createLinearGradient(tip - 26, 0, tip + 26, 0);
      tg.addColorStop(0, "rgba(255,200,90,0)"); tg.addColorStop(.5, "rgba(255,252,236,.95)"); tg.addColorStop(1, "rgba(255,200,90,0)");
      fx.fillStyle = tg; fx.fillRect(tip - 26, -54, 52, 108);
    }
    fx.restore();
  }

  /* ───────────────────────── scenes ───────────────────────── */
  const KF = {            // page-viewer keyframes: [centre x, centre y, visible width] in scan px
    tsla: [[1100, 1090, 2200], [1100, 700, 1640], [1100, 2240, 2040]],
    spcx: [[1100, 1090, 2200], [1100, 730, 1640], [1100, 2330, 2040]],
  };
  function highlights(t) {
    mark("tsla_term", seg(t, Q.file + .05, .55), t);
    mark("spcx_disc", seg(t, Q.file + .5, .55), t);
    mark("tsla_diss", seg(t, T.a2 - .6, .45), t);
    mark("spcx_diss", seg(t, T.a2 - .42, .4), t);
    mark("tsla_val", seg(t, Q.tslaVal - .12, .6), t);
    mark("spcx_price", t >= T.c1 ? seg(t, Q.spcxPrice - .14, .5) : seg(t, T.c1 - .95, .55), t);
  }

  function sceneA1(t, age) {
    const out = 1 - seg(t, T.a2 - .2, .2);
    pose($("hd-a1"), outCubic(age / .45) * out, "translateY(" + (-14 * (1 - outCubic(age / .45))) + "px)");
    ["tsla", "spcx"].forEach((doc, i) => {
      const p = outCubic((age - i * .12) / .7), dir = i ? -1 : 1;
      const ry = dir * (6 + 24 * (1 - p)) + 1.1 * Math.sin(t * .7 + i * 2), rx = 2.4 - 1.4 * p + .5 * Math.sin(t * .5 + i);
      pose($("doc-" + doc), p * out, "translate3d(" + (-dir * 70 * (1 - p)) + "px," + (30 * (1 - p)) + "px,0) rotateY(" + ry.toFixed(3) + "deg) rotateX(" + rx.toFixed(3) + "deg) scale(" + (.93 + .07 * p - .03 * (1 - out)) + ")");
      // letterhead -> registrant block -> Item 8.01, then a slow push-in
      const k = KF[doc], u1 = smooth((age - .45 - i * .08) / 1.0), u2 = smooth((age - 2.5 - i * .08) / 1.05), push = clamp((age - 3.5) / 2.4);
      const cx = lerp(lerp(k[0][0], k[1][0], u1), k[2][0], u2), cy = lerp(lerp(k[0][1], k[1][1], u1), k[2][1], u2);
      const w = lerp(lerp(k[0][2], k[1][2], u1), k[2][2], u2) - 40 * push;
      // the viewer owns the whole card until the loupes need the lower half
      const o = pageOf["pv-" + doc];
      o.h = lerp(586, 300, smooth(seg(t, Q.file - .6 + i * .42, .4)));    // lands exactly as that card's first loupe pops
      o.crop.style.height = o.h.toFixed(1) + "px";
      setRect(o, cx - w / 2, cy, w);
      const scan = o.crop.querySelector(".scan");
      scan.style.transform = "translateY(" + (frac(age / 1.7 + i * .35) * (o.h + 74) - 74).toFixed(1) + "px)";
      scan.style.opacity = (1 - smooth((age - 3.4) / .5)).toFixed(3);
      const l1 = seg(t, Q.file - .2 + i * .42, .42), l2 = seg(t, T.a2 - .82 + i * .16, .4);
      pose($("lp-" + doc + "-1"), l1 * 3, "translateY(" + (16 * (1 - outBack(l1))) + "px) scale(" + (.9 + .1 * outBack(l1)) + ")");
      pose($("lp-" + doc + "-2"), l2 * 3, "translateY(" + (16 * (1 - outBack(l2))) + "px) scale(" + (.9 + .1 * outBack(l2)) + ")");
    });
    shock(403, 557, t, T.a1 + .1, .7, 520, "255,207,107", 3);
    shock(1128, 557, t, T.a1 + .22, .7, 520, "255,90,60", 3);
    sparks(410, 624, t, Q.file + .1, .6, 14, 3, "255,190,60", 300);
    sparks(1135, 624, t, Q.file + .55, .6, 14, 23, "255,90,50", 300);
  }

  function sceneA2(t, age) {
    pose($("hd-a2"), outCubic(age / .4), "translateY(" + (-14 * (1 - outCubic(age / .4))) + "px)");
    const ts = Q.dissolve - .06, sp = seg(t, ts, .2), hit = ts + .18;
    const shake = t > hit ? Math.max(0, 1 - (t - hit) / .32) : 0, jx = Math.sin(t * 96) * 6 * shake, jy = Math.cos(t * 83) * 4 * shake;
    ["tsla", "spcx"].forEach((doc, i) => {
      const p = outCubic((age - i * .08) / .4);
      pose($("ev-" + doc), p, "translate(" + jx.toFixed(2) + "px," + (jy - 18 * (1 - p)).toFixed(2) + "px)");
    });
    pose($("stamp-diss"), sp > 0 ? Math.min(1, sp * 2.5) : 0,
      "translate(-50%,-50%) rotate(" + (-8 + 7 * (1 - outCubic(sp))) + "deg) scale(" + (1 + 1.7 * (1 - outCubic(sp))) + ")");
    shock(765, 292, t, hit, .75, 460, "255,70,40", 6);
    sparks(765, 292, t, hit, .85, 30, 51, "255,150,60", 560);
    // divergence panels: scanning dim -> ignite on the voice
    const igT = smooth(seg(t, Q.tslaSay - .15, .35)), igS = smooth(seg(t, T.c1 - 1.3, .35)), split = smooth(seg(t, T.c1 - .85, .5));
    [["tsla", igT, -1], ["spcx", igS, 1]].forEach(([doc, ig, dir], i) => {
      const p = outCubic((age - .15 - i * .1) / .5), el = $("pn-" + doc);
      pose(el, p * (.4 + .6 * ig), "translate(" + (dir * 10 * split + jx * .5).toFixed(2) + "px," + (dir * 7 * split + 22 * (1 - p)).toFixed(2) + "px) rotate(" + (dir * .42 * split).toFixed(3) + "deg)");
      el.style.borderColor = "rgba(" + (dir < 0 ? "255,207,107," : "255,110,80,") + (.2 + .65 * ig) + ")";
    });
    // SVG deal-fracture crack races between the two wordings
    const cp = outCubic(seg(t, T.c1 - 1.5, .95));
    for (const el of crack.main) el.style.strokeDashoffset = (1 - cp).toFixed(4);
    for (const f of crack.forks) { const fp = outCubic(clamp((cp - f.at) / .12)); for (const el of f.els) el.style.strokeDashoffset = (1 - fp).toFixed(4); }
    $("crack").style.opacity = cp > 0 ? "1" : "0";
    if (cp > 0 && cp < 1) {
      const [hx, hy] = crackHead(cp);
      fx.save(); glow(fx, hx, hy, 70, "255,220,150", .9); fx.restore();
      sparks(hx, hy, t, t - .12, .5, 8, Math.floor(cp * 40), "255,170,70", 380);
    }
    const vp = seg(t, T.c1 - .7, .3);
    pose($("vs"), vp * 3, "scale(" + (outBack(vp) * (1 + .05 * Math.sin(t * 7))).toFixed(4) + ")");
    shock(765, 647, t, T.c1 - .62, .6, 380, "255,207,107", 5);
  }

  function cut1a(t, age, sc) {
    const out = 1 - seg(t, sc.b - .2, .2);
    const p = outCubic(age / .45);
    pose($("c1a-doc"), p * out, "translateX(" + (-46 * (1 - p)) + "px)");
    const q = outCubic(seg(t, Q.plunge0 - .32, .45));
    pose($("c1a-mkt"), q * out, "translateX(" + (46 * (1 - q)) + "px)");
    // the gap-down lands on the word 跳水
    const cp = t < Q.plunge ? .55 * seg(t, Q.plunge0 - .12, Q.plunge - Q.plunge0 + .12) : .55 + .45 * seg(t, Q.plunge, .65);
    $("mkt-clip-rect").setAttribute("width", (400 * cp).toFixed(2));
    const f = cp * (mkt.length - 1), i = Math.min(mkt.length - 2, Math.floor(f)), u = f - i;
    const box = $("mkt-chart"), dot = $("mkt-dot");
    dot.style.transform = "translate(" + (lerp(mkt[i][0], mkt[i + 1][0], u) / 400 * box.clientWidth).toFixed(1) + "px," + (lerp(mkt[i][1], mkt[i + 1][1], u) / 122 * box.clientHeight).toFixed(1) + "px)";
    dot.style.opacity = cp > 0 ? "1" : "0";
    const dp = seg(t, Q.near10 - .1, .3);
    pose($("mkt-drop"), dp * 3, "scale(" + outBack(dp).toFixed(4) + ")");
    text($("mkt-num"), "~" + fmt.format(Math.round(1500 * outExpo(seg(t, Q.evap + .12, 1.0)) / 10) * 10));
    shock(1624, 712, t, Q.plunge + .12, .6, 140, "255,70,40", 4);
    sparks(1680, 742, t, Q.plunge + .12, .6, 14, 77, "255,90,50", 300);
    shock(1700, 820, t, Q.evap + 1.05, .5, 150, "255,90,60", 3);
  }

  function cut1b(t, age) {
    const p = outCubic(age / .45);
    pose($("c1b-deal"), p, "translateX(" + (-46 * (1 - p)) + "px)");
    text($("deal-num"), (3.4 * outExpo(seg(t, Q.deal34 - .4, .9))).toFixed(1));
    const lp = seg(t, Q.allStock - .12, .35);
    pose($("deal-line"), lp, "translateX(" + (-14 * (1 - outCubic(lp))) + "px)");
    const ts = Q.allStock + .82, sp = seg(t, ts, .18);
    pose($("deal-stamp"), sp > 0 ? Math.min(1, sp * 2.5) : 0, "rotate(" + (-10 + 8 * (1 - outCubic(sp))) + "deg) scale(" + (1 + 1.6 * (1 - outCubic(sp))) + ")");
    shock(440, 812, t, ts + .16, .6, 150, "255,70,40", 4);
    sparks(440, 812, t, ts + .16, .6, 16, 91, "255,150,60", 340);
    // the clamp lets go: Starship and Tesla drift apart
    const pair = $("c1b-pair"), q = seg(age, .18, .5);
    pose(pair, q * 2.5, "translateX(" + (46 * (1 - outCubic(q))) + "px)");
    const tu = Q.allStock + .12, u = outCubic(seg(t, tu, .75)), tension = t < tu ? Math.sin(t * 60) * 1.4 * seg(t, tu - .5, .5) : 0;
    $("th-tsla").style.transform = "translate(" + (-14 * u + tension).toFixed(2) + "px," + (12 * u).toFixed(2) + "px) rotate(" + (-5 * u).toFixed(3) + "deg)";
    $("th-spcx").style.transform = "translate(" + (14 * u - tension).toFixed(2) + "px," + (-12 * u).toFixed(2) + "px) rotate(" + (5 * u).toFixed(3) + "deg)";
    zoom($("th-tsla"), 1 + .05 * age / 6, 40, 60); zoom($("th-spcx"), 1 + .05 * age / 6, 45, 45);
    pose($("clamp"), 1 - seg(t, tu, .3), "scale(" + (1 + .9 * seg(t, tu, .3)) + ") rotate(" + (24 * seg(t, tu, .3)) + "deg)");
    const bp = seg(t, tu + .08, .3);
    for (const el of $$("#bolt path")) el.style.strokeDashoffset = (1 - bp).toFixed(4);
    const cap = seg(t, tu + .45, .35);
    pose($("pair-cap"), cap, "translateY(" + (10 * (1 - outCubic(cap))) + "px)");
    shock(1624, 694, t, tu, .65, 170, "255,207,107", 4);
    sparks(1624, 694, t, tu, .7, 22, 61, "255,190,70", 420);
  }

  function sceneB(t, age) {
    pose($("hd-b"), outCubic(age / .45), "translateY(" + (-14 * (1 - outCubic(age / .45))) + "px)");
    const f1 = win(t, Q.t20in - .12, Q.t46in - .1, .3), f2 = smooth(seg(t, Q.t46in - .1, .3));
    [["tsla", -1, f1], ["spcx", 1, f2]].forEach(([k, dir, f], i) => {
      const p = outCubic((age - .08 - i * .14) / .65), el = $("eq-" + k);
      pose(el, p, "translate(" + (dir * 60 * (1 - p)) + "px," + (-6 * f) + "px) scale(" + (.95 + .05 * p + .018 * f) + ")");
      el.style.borderColor = "rgba(255,214,130," + (.22 + .7 * f) + ")";
      zoom(el.querySelector(".ph"), 1.02 + .07 * age / 8.2, k === "tsla" ? 36 : 50, k === "tsla" ? 62 : 45);
    });
    const np = seg(age, .22, .5);
    pose($("nexus"), np * 3, "scale(" + outBack(np).toFixed(4) + ")");
    zoom($("nexus"), 1.03 + .04 * age / 8.2, 50, 45);
    show($("nexus-cap"), seg(age, .5, .35)); show($("nexus-top"), seg(age, .5, .35));
    // counters stay masked ("~??") until the voice starts each clause, and land on the spoken number
    const r20 = seg(t, Q.t20in + .15, Math.max(.5, Q.t20 - Q.t20in)), r46 = seg(t, Q.t46in + .15, Math.max(.5, Q.t46 - Q.t46in + .05));
    const v20 = 20 * outCubic(r20), v46 = 46.1 * outCubic(r46);
    text($("eq-n-tsla"), r20 > 0 ? "~" + Math.round(v20) : "~??"); text($("eq-n-spcx"), r46 > 0 ? "~" + v46.toFixed(1) : "~??");
    $("eq-n-tsla").parentElement.style.opacity = r20 > 0 ? "1" : ".42"; $("eq-n-spcx").parentElement.style.opacity = r46 > 0 ? "1" : ".42";
    $("eq-tsla").querySelector(".slab p").style.opacity = seg(t, Q.t20in + .15, .3).toFixed(3);
    $("eq-spcx").querySelector(".slab p").style.opacity = seg(t, Q.t46in + .15, .3).toFixed(3);
    const bp = outCubic(seg(age, .45, .6));
    pose($("bars"), bp, "translateY(" + (26 * (1 - bp)) + "px)");
    $("bar-tsla").style.width = (v20 / 60 * 100).toFixed(3) + "%"; $("bar-spcx").style.width = (v46 / 60 * 100).toFixed(3) + "%";
    text($("bar-v-tsla"), r20 > 0 ? "~" + Math.round(v20) + "%" : "—"); text($("bar-v-spcx"), r46 > 0 ? "~" + v46.toFixed(1) + "%" : "—");
    $("eq-foot").style.opacity = seg(t, Q.t46in + .3, .4).toFixed(3);
    // golden control conduits: thin to Tesla (20%), heavy to SpaceX (46.1%)
    const live = smooth(seg(age, .7, .5));
    if (live > 0) {
      fx.save(); fx.lineCap = "round";
      for (const [xa, xb, wd, share] of [[603, 490, 7, v20 / 20], [927, 1041, 17, v46 / 46.1]]) {
        const tube = fx.createLinearGradient(xa, 0, xb, 0);
        tube.addColorStop(0, "rgba(255,207,107,.5)"); tube.addColorStop(1, "rgba(255,150,40,.12)");
        fx.globalAlpha = live; fx.strokeStyle = tube; fx.lineWidth = wd;
        fx.beginPath(); fx.moveTo(xa, 412); fx.lineTo(xb, 412); fx.stroke();
        fx.shadowColor = "#ffb030"; fx.shadowBlur = 14;
        for (let i = 0; i < 7; i++) {
          const u = frac(t * .85 + i / 7), x = lerp(xa, xb, u);
          fx.globalAlpha = live * Math.sin(u * Math.PI) * (.35 + .65 * share);
          fx.fillStyle = "#fff6d8"; fx.beginPath(); fx.ellipse(x, 412 + Math.sin(u * 9 + i) * wd * .22, 9, wd * .2 + 1.2, 0, 0, TAU); fx.fill();
        }
        fx.shadowBlur = 0;
      }
      // stake arcs wrapped round the nexus: 20% of a half-turn on the Tesla side, 46.1% on the SpaceX side
      fx.globalAlpha = live; fx.lineWidth = 6;
      fx.strokeStyle = "rgba(255,255,255,.12)";
      fx.beginPath(); fx.arc(765, 412, 140, 100 * RAD, 260 * RAD); fx.stroke();
      fx.beginPath(); fx.arc(765, 412, 140, -80 * RAD, 80 * RAD); fx.stroke();
      fx.shadowColor = "#ffb030"; fx.shadowBlur = 12;
      fx.strokeStyle = "#ffcf6b"; fx.beginPath(); fx.arc(765, 412, 140, (180 - 80 * v20 / 100) * RAD, (180 + 80 * v20 / 100) * RAD); fx.stroke();
      fx.strokeStyle = "#ff8a3c"; fx.beginPath(); fx.arc(765, 412, 140, (-80 * v46 / 100) * RAD, (80 * v46 / 100) * RAD); fx.stroke();
      fx.shadowBlur = 0; fx.lineWidth = 1.2;
      for (let i = 0; i < 48; i++) {
        const th = i * TAU / 48 + t * .08; fx.strokeStyle = "rgba(243,222,176," + (i % 4 ? .28 : .7) + ")";
        fx.beginPath(); fx.moveTo(765 + Math.cos(th) * 150, 412 + Math.sin(th) * 150); fx.lineTo(765 + Math.cos(th) * (i % 4 ? 155 : 159), 412 + Math.sin(th) * (i % 4 ? 155 : 159)); fx.stroke();
      }
      fx.restore();
    }
    for (const [id, when, rgb] of [["bar-tsla", Q.t20 + .2, "255,207,107"], ["bar-spcx", Q.t46 + .25, "255,120,60"]]) {
      const r = $(id).getBoundingClientRect();
      shock(r.right, r.top + r.height / 2, t, when, .6, 150, rgb, 4);
      sparks(r.right, r.top + r.height / 2, t, when, .6, 14, r.right, rgb, 320);
    }
    shock(765, 412, t, T.c1o + .3, .8, 330, "255,207,107", 4);
  }

  function cut2a(t, age, sc) {
    const out = 1 - seg(t, sc.b - .2, .2);
    const p = outCubic(age / .45);
    pose($("c2a-vote"), p * out, "translateX(" + (-46 * (1 - p)) + "px)");
    const lit = Math.max(1, Math.round(10 * seg(t, Q.classB + .3, Math.max(.3, Q.ten + .3 - Q.classB - .3))));
    $$("#pips i").forEach((el, i) => el.classList.toggle("on", i < lit));
    text($("vote-n"), String(lit));
    const rv = 83.7 * outExpo(seg(t, Q.v83 - .5, 1.0));
    $("ring-arc").setAttribute("stroke-dasharray", rv.toFixed(2) + " 100"); $("ring-arc").style.opacity = rv > .4 ? "1" : "0";
    text($("ring-num"), rv.toFixed(1));
    show($("c2a-vote").querySelector(".ringrow"), .22 + .78 * seg(t, Q.v83 - .7, .35));
    shock(136, 796, t, Q.v83 + .5, .6, 150, "255,207,107", 4);
    const q = outCubic(seg(t, Q.onePct - .32, .45));
    pose($("c2a-swing"), q * out, "translateX(" + (46 * (1 - q)) + "px)");
    // needle hunts between -1% and +1%
    const sw = Math.sin((t - Q.onePct) * 3.3) * Math.min(1, Math.max(0, t - Q.onePct + .3));
    $("needle").style.transform = "translateX(" + (sw * .38 * $("ruler").clientWidth).toFixed(1) + "px)";
    text($("swing-num"), String(Math.round(340 * outExpo(seg(t, Q.b340 - .3, .85)))));
    shock(1716, 764, t, Q.b340 + .55, .6, 140, "255,207,107", 4);
    sparks(1716, 764, t, Q.b340 + .55, .6, 16, 33, "255,190,70", 320);
  }

  function cut2b(t, age) {
    const p = outCubic(age / .45);
    pose($("c2b-musk"), p, "translateX(" + (-46 * (1 - p)) + "px)");
    zoom($("c2b-musk").querySelector(".av"), 1.04, 50, 45);
    const rp = seg(t, Q.recuse + .1, .2);
    $("seats").querySelector(".me").classList.toggle("out", t >= Q.recuse + .1);
    pose($("recuse"), rp > 0 ? Math.min(1, rp * 2.5) : 0, "rotate(" + (9 - 6 * (1 - outCubic(rp))) + "deg) scale(" + (1 + 1.5 * (1 - outCubic(rp))) + ")");
    const l2 = seg(t, Q.recuse - .05, .35);
    pose($("musk-l2"), l2, "translateX(" + (-14 * (1 - outCubic(l2))) + "px)");
    shock(482, 754, t, Q.recuse + .28, .55, 150, "255,70,40", 4);
    const q = outCubic(seg(t, Q.board - .32, .45));
    pose($("c2b-board"), q, "translateX(" + (46 * (1 - q)) + "px)");
    // the valuation gap pries the two committees apart
    const g = smooth(seg(t, Q.gap - .25, .8));
    $("bd-tsla").style.transform = "translateX(" + (22 * (1 - g)).toFixed(2) + "px)";
    $("bd-spcx").style.transform = "translateX(" + (-22 * (1 - g)).toFixed(2) + "px)";
    show($("gap"), g); $("gap-lab").style.transform = "scale(" + (.8 + .2 * g + .04 * Math.sin(t * 6) * g).toFixed(4) + ")";
    const lk = seg(t, Math.min(Q.lock - .25, T.c2o - 1.0), .3);
    pose($("lock-line"), lk * 3, "scale(" + (.9 + .1 * outBack(lk)).toFixed(4) + ")");
    shock(1614, 719, t, Q.gap + .5, .6, 150, "255,70,40", 4);
  }

  const SCENES = [
    {id: "stage-a1", a: T.a1,  b: T.a2,  stage: true,  born: T.a1,  run: sceneA1},
    {id: "stage-a2", a: T.a2,  b: T.c1,  stage: true,  born: T.a1,  run: sceneA2},
    {id: "cut-1a",   a: T.c1,  b: T.c1m, stage: false, run: cut1a},
    {id: "cut-1b",   a: T.c1m, b: T.c1o, stage: false, run: cut1b},
    {id: "stage-b",  a: T.c1o, b: T.c2,  stage: true,  born: T.c1o, warm: true, run: sceneB},
    {id: "cut-2a",   a: T.c2,  b: T.c2m, stage: false, run: cut2a},
    {id: "cut-2b",   a: T.c2m, b: T.c2o, stage: false, run: cut2b},
  ];
  for (const s of SCENES) s.el = $(s.id);
  const TELE = {
    a: ["FILED", "2026-12-07", "FORM", "8-K × 2", "ITEM", "8.01 OTHER EVENTS"],
    b: ["TSLA", "同股同权 · 1股1票", "SPCX", "B类股 · 1股10票", "SOURCE", "FCC / SEC 披露"],
  };

  /* ── opening + finale furniture (all outside the host's x 580-1340 column) ── */
  function furniture(t) {
    show($("mast"), smooth(seg(t, D.hook_out + .08, .3)));
    const ip = win(t, D.hook_out + .1, T.a1 - .1, .22);
    pose($("intro-card"), ip, "translateX(" + (-40 * (1 - outCubic(seg(t, D.hook_out + .1, .4)))) + "px)");
    const sp = seg(t, Q.yellow - .04, .18);
    pose($("intro-stamp"), sp > 0 ? Math.min(1, sp * 2.5) : 0, "rotate(" + (-11 + 8 * (1 - outCubic(sp))) + "deg) scale(" + (1 + 1.7 * (1 - outCubic(sp))) + ")");
    if (ip > 0) { shock(462, 772, t, Q.yellow + .12, .55, 170, "255,70,40", 4); sparks(462, 772, t, Q.yellow + .12, .6, 16, 5, "255,150,60", 300); }

    const vp = win(t, T.vote, T.voteOut, .25);
    show($("votes"), vp);
    if (vp > 0) {
      [["vote-1", -1, win(t, Q.vote1in, Q.vote2in, .25), Q.vote1, 316], ["vote-2", 1, win(t, Q.vote2in, Q.follow, .25), Q.vote2, 1604]].forEach(([id, dir, f, hit, x], i) => {
        const el = $(id), p = outCubic(seg(t, T.vote + i * .12, .45));
        el.style.transform = "translateX(" + (dir * 50 * (1 - p)).toFixed(2) + "px)";
        el.style.boxShadow = f > 0 ? "inset 0 1.5px 0 rgba(255,255,255,.66),inset 0 -1.5px 0 rgba(255,205,120,.34),inset 0 0 " + (46 * f).toFixed(1) + "px rgba(255,186,60," + (.34 * f).toFixed(3) + "),0 6px 14px rgba(0,0,0,.34)" : "";
        el.querySelector(".go").style.transform = "scale(" + (1 + .12 * f).toFixed(4) + ")";
        el.style.opacity = p.toFixed(3);
        el.style.borderColor = "rgba(255,214,130," + (.22 + .75 * f) + ")";
        zoom(el.querySelector(".ph"), 1.02 + .05 * seg(t, T.vote, 7), i ? 45 : 40, i ? 45 : 60);
        shock(x, 740, t, hit, .55, 150, "255,207,107", 4);
      });
    }
    const zp = seg(t, T.seal, .26);
    pose($("seal"), zp > 0 ? Math.min(1, zp * 2.2) : 0, "scale(" + (1 + .28 * (1 - outCubic(zp))) + ")");
    $("seal").querySelector(".chop").style.transform = "rotate(" + (-9 - 30 * (1 - outCubic(zp))) + "deg) scale(" + (1 + .8 * (1 - outCubic(zp))) + ")";
    shock(144, 722, t, T.seal + .2, .6, 150, "255,207,107", 4);
    sparks(144, 722, t, T.seal + .2, .6, 14, 17, "255,200,90", 260);
  }

  /* ── word-level karaoke: sung chars pour molten gold, the live char flares ── */
  const pill = $("karaoke");
  const glyphs = C.map(c => Array.from(c.t, ch => { const s = document.createElement("span"); s.textContent = ch; return s; }));
  let shown = -1;
  function karaoke(t) {
    const i = C.findIndex(c => t >= c.s && t < c.e);
    pill.hidden = i < 0;
    if (i < 0) { shown = -1; return; }
    if (shown !== i) { pill.replaceChildren(...glyphs[i]); shown = i; }
    const ct = C[i].ct, spans = glyphs[i];
    let live = -1;                                                  // silent glyphs share the next spoken glyph's timestamp
    for (let k = 0; k < ct.length; k++) if (t >= ct[k]) live = k;
    spans.forEach((el, k) => { el.className = k < live ? "sung" : k === live ? "now" : ""; });
  }

  /* ── deterministic seek ── */
  window.setTime = function (time) {
    const t = Math.max(0, +time || 0);
    bg.clearRect(0, 0, W, H); fx.clearRect(0, 0, W, H);
    const k = SCENES.findIndex(s => t >= s.a && t < s.b), sc = SCENES[k];
    world.hidden = !sc;
    world.classList.toggle("windowed", !!(sc && sc.stage));
    SCENES.forEach((s, i) => { s.el.hidden = i !== k; });
    $("portal-kit").hidden = !(sc && sc.stage);
    document.body.style.setProperty("--sheen", (150 - 260 * frac(t * .11)).toFixed(2) + "%");
    highlights(t);
    if (sc) {
      const age = t - sc.a;
      if (sc.stage) {
        backdrop(t, !!sc.warm);
        const rows = sc.warm ? TELE.b : TELE.a;
        ["tk1", "tv1", "tk2", "tv2", "tk3", "tv3"].forEach((id, i) => text($(id), rows[i]));
        const pa = smooth((t - sc.born) / .3);
        $("portal-badge").style.opacity = pa.toFixed(3); $("tele").style.opacity = pa.toFixed(3);
        $("portal-badge").querySelector(".live").style.opacity = (.55 + .45 * Math.sin(t * 5)).toFixed(3);
        sc.run(t, age, sc);
        portal(t, t - sc.born);
      } else {
        cinema(t, age);
        sc.run(t, age, sc);
      }
    }
    hook(t);
    furniture(t);
    karaoke(t);
    // Last word on every stage frame: physically erase the host circle from both backing stores.
    if (sc && sc.stage) punch();
    // Let Chromium commit filtered layers before the caller captures this seek.
    return new Promise(done => requestAnimationFrame(() => requestAnimationFrame(done)));
  };

  async function init() {
    // one Blob URL per real asset so every crop of the same scan shares a single decode
    const urls = {};
    for (const [key, uri] of Object.entries(IMAGES)) {
      const comma = uri.indexOf(","), mime = uri.slice(5, uri.indexOf(";")), bin = atob(uri.slice(comma + 1));
      const bytes = new Uint8Array(bin.length);
      for (let i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
      urls[key] = URL.createObjectURL(new Blob([bytes], {type: mime}));
    }
    const imgs = $$("img[data-photo]");
    await Promise.all(imgs.map(img => { img.src = urls[img.dataset.photo]; return img.decode(); }));
    if (document.fonts && document.fonts.ready) await document.fonts.ready;
    // measure every frame once with all scenes laid out
    const concealed = $$("[hidden]"); concealed.forEach(el => { el.hidden = false; });
    for (const o of pages) { o.w = o.crop.clientWidth; o.h = o.crop.clientHeight; if (o.rect) setRect(o, o.rect[0], o.rect[1], o.rect[2]); }
    for (const f of fits) {
      const s = f.ph.clientWidth / f.sw;
      f.img.style.width = (f.img.naturalWidth * s).toFixed(2) + "px";
      f.img.style.left = (-f.sx * s).toFixed(2) + "px"; f.img.style.top = (-f.sy * s).toFixed(2) + "px";
    }
    concealed.forEach(el => { el.hidden = true; });
    buildCarbon(); buildBanner();
    await window.setTime(0);
    window.__ready = true;
  }
  init();
})();
