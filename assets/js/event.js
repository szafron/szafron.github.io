/* Event display drawn behind the page header.
   A hard scattering at the vertex, collinear radiation collimated into jets
   (amber) and soft radiation at wide angles (blue): the three kinds of modes
   that soft-collinear effective theory separates.
   On the home page a new event appears every few seconds; elsewhere one
   event is drawn once. */
(function () {
  "use strict";
  var canvas = document.getElementById("event");
  if (!canvas || !canvas.getContext) return;
  var ctx = canvas.getContext("2d");
  var animated = canvas.dataset.mode === "live" &&
    !window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var seed = canvas.dataset.seed ? parseInt(canvas.dataset.seed, 10) : (Date.now() & 0xffffff);
  var W = 0, H = 0, ev = null, start = 0, raf = 0, onscreen = true;

  function rng() {            // mulberry32
    seed |= 0; seed = (seed + 0x6d2b79f5) | 0;
    var t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  }
  function gauss() { var u = 0; while (!u) u = rng(); return Math.sqrt(-2 * Math.log(u)) * Math.cos(6.283185307 * rng()); }
  function between(a, b) { return a + rng() * (b - a); }

  function geometry() {
    var narrow = W < 760;
    var hero = canvas.dataset.mode === "live";
    var R, cx, cy;
    if (hero) {
      R = narrow ? Math.min(W * 0.36, 130) : Math.min(H * 0.36, W * 0.24);
      cx = narrow ? W * 0.5 : W * 0.72;
      cy = narrow ? H - R * 1.42 - 34 : H * 0.5;
    } else {
      R = narrow ? W * 0.3 : Math.min(H * 0.5, W * 0.17);
      cx = narrow ? W * 0.92 : W * 0.84;
      cy = narrow ? H * 0.98 : H * 0.56;
    }
    return { cx: cx, cy: cy, R: R };
  }

  // A charged track in a solenoid field is an arc of a circle through the vertex.
  function track(g, phi, rc, q, maxTurn) {
    var pts = [], k = q / rc, ds = Math.max(2, g.R / 90), s = 0, x = 0, y = 0;
    var smax = Math.abs(maxTurn / k);
    while (s <= smax) {
      x = (Math.sin(phi + k * s) - Math.sin(phi)) / k;
      y = -(Math.cos(phi + k * s) - Math.cos(phi)) / k;
      pts.push(x, y);
      if (x * x + y * y > g.R * g.R) break;
      s += ds;
    }
    return { pts: pts, len: s };
  }

  function makeEvent() {
    var g = geometry(), tracks = [], towers = [], i, j;
    var njet = rng() < 0.3 ? 3 : 2;
    var axes = [between(0, 6.283)];
    axes.push(axes[0] + Math.PI + gauss() * (njet === 3 ? 0.55 : 0.16));
    if (njet === 3) axes.push(axes[0] + (rng() < 0.5 ? 1 : -1) * between(1.2, 2.0));
    for (j = 0; j < axes.length; j++) {
      var n = Math.round(between(11, 19)) - (j === 2 ? 5 : 0);
      for (i = 0; i < n; i++) {
        var wide = rng() < 0.22;
        var phi = axes[j] + gauss() * (wide ? 0.17 : 0.055);
        var rc = g.R * between(2.2, 26);
        var tr = track(g, phi, rc, rng() < 0.5 ? 1 : -1, 1.4);
        tr.kind = "c"; tr.w = wide ? 1 : between(1.2, 2); tr.a = wide ? 0.55 : between(0.6, 1);
        tracks.push(tr);
      }
      var nt = 9;
      for (i = 0; i < nt; i++) {
        var d = (i - (nt - 1) / 2) * 0.045;
        var hgt = Math.exp(-d * d / 0.006) * between(0.55, 1) * (j === 2 ? 0.5 : 1);
        if (hgt > 0.04) towers.push({ phi: axes[j] + d, h: hgt, kind: "c" });
      }
    }
    for (i = 0; i < 46; i++) {
      var st = track(g, between(0, 6.283), g.R * between(0.16, 0.95), rng() < 0.5 ? 1 : -1, between(2.4, 5.6));
      st.kind = "s"; st.w = 1; st.a = between(0.3, 0.75);
      tracks.push(st);
    }
    for (i = 0; i < 26; i++) towers.push({ phi: between(0, 6.283), h: between(0.02, 0.11), kind: "s" });
    return { g: g, tracks: tracks, towers: towers };
  }

  function draw(progress, alpha) {
    var g = ev.g, i, j, t;
    ctx.clearRect(0, 0, W, H);
    ctx.save();
    ctx.translate(g.cx, g.cy);
    ctx.globalAlpha = 1;
    // detector layers
    ctx.lineWidth = 1;
    for (i = 1; i <= 4; i++) {
      ctx.strokeStyle = "rgba(190,210,235," + (i === 4 ? 0.2 : 0.085) + ")";
      ctx.beginPath(); ctx.arc(0, 0, g.R * i / 4, 0, 6.283185307); ctx.stroke();
    }
    ctx.strokeStyle = "rgba(190,210,235,0.12)";
    ctx.beginPath(); ctx.arc(0, 0, g.R * 1.42, 0, 6.283185307); ctx.stroke();

    ctx.globalAlpha = alpha;
    ctx.lineCap = "round"; ctx.lineJoin = "round";
    var reach = progress * g.R * 1.9;
    for (i = 0; i < ev.tracks.length; i++) {
      t = ev.tracks[i];
      var frac = Math.min(1, reach / t.len), n = Math.max(2, Math.floor(frac * t.pts.length / 2));
      ctx.strokeStyle = t.kind === "c" ? "rgba(246,180,62," + t.a + ")" : "rgba(134,180,255," + t.a + ")";
      ctx.lineWidth = t.w;
      ctx.beginPath(); ctx.moveTo(0, 0);
      for (j = 0; j < n; j++) ctx.lineTo(t.pts[2 * j], t.pts[2 * j + 1]);
      ctx.stroke();
    }
    // calorimeter deposits appear once the particles arrive
    var cal = Math.max(0, Math.min(1, (progress - 0.5) / 0.4));
    if (cal > 0) {
      for (i = 0; i < ev.towers.length; i++) {
        t = ev.towers[i];
        var r0 = g.R * 1.03, r1 = r0 + g.R * 0.37 * t.h * cal, dphi = 0.019;
        ctx.fillStyle = t.kind === "c" ? "rgba(246,180,62,0.9)" : "rgba(134,180,255,0.6)";
        ctx.beginPath();
        ctx.arc(0, 0, r0, t.phi - dphi, t.phi + dphi);
        ctx.arc(0, 0, r1, t.phi + dphi, t.phi - dphi, true);
        ctx.closePath(); ctx.fill();
      }
    }
    // the hard scattering
    var glow = ctx.createRadialGradient(0, 0, 0, 0, 0, g.R * 0.16);
    glow.addColorStop(0, "rgba(255,255,255,0.85)");
    glow.addColorStop(0.25, "rgba(255,236,200,0.28)");
    glow.addColorStop(1, "rgba(255,236,200,0)");
    ctx.fillStyle = glow; ctx.beginPath(); ctx.arc(0, 0, g.R * 0.16, 0, 6.283185307); ctx.fill();
    ctx.fillStyle = "#fff"; ctx.beginPath(); ctx.arc(0, 0, 2.6, 0, 6.283185307); ctx.fill();
    ctx.restore();
  }

  var GROW = 1900, HOLD = 7600, FADE = 900;
  function frame(now) {
    raf = 0;
    if (!ev) return;
    var t = now - start;
    if (t < GROW) { var p = t / GROW; draw(1 - Math.pow(1 - p, 3), 1); }
    else if (t < HOLD) { if (!ev.settled) { draw(1, 1); ev.settled = true; } }
    else if (t < HOLD + FADE) { draw(1, 1 - (t - HOLD) / FADE); }
    else { ev = makeEvent(); start = now; }
    if (onscreen && !document.hidden) raf = requestAnimationFrame(frame);
  }
  function resume() { if (animated && !raf && onscreen && !document.hidden) raf = requestAnimationFrame(frame); }

  function resize() {
    var box = canvas.getBoundingClientRect(), dpr = Math.min(window.devicePixelRatio || 1, 2);
    if (Math.round(box.width) === W && Math.round(box.height) === H) return;
    W = Math.round(box.width); H = Math.round(box.height);
    canvas.width = W * dpr; canvas.height = H * dpr;
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ev = makeEvent(); start = performance.now();
    if (animated) resume(); else draw(1, 1);
  }

  var pending = 0;
  window.addEventListener("resize", function () { clearTimeout(pending); pending = setTimeout(resize, 120); });
  document.addEventListener("visibilitychange", resume);
  if ("IntersectionObserver" in window) {
    new IntersectionObserver(function (e) { onscreen = e[0].isIntersecting; resume(); }).observe(canvas);
  }
  resize();
})();
