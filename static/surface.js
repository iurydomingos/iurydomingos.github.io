/* Cabecalho: familia associada do catenoide e do helicoide.
   X_t = cos(t) * helicoide + sen(t) * catenoide. t = 90 graus: catenoide; t = 0: helicoide.
   Toda X_t e minima e isometrica as demais. Cada pagina traz seu angulo em data-angle; ao trocar
   de pagina, a superficie parte do angulo anterior e se deforma ate o novo. */
(() => {
  const DURATION = 2600;                       // tempo da deformacao, em milissegundos
  const canvas = document.getElementById('surface'), g = canvas.getContext('2d');
  const target = +canvas.dataset.angle, N = 80, M = 26, H = 1.45;
  const BG = [9, 51, 60], FRONT = [128, 204, 204], BACK = [237, 184, 92];
  const ca = Math.cos(.42), sa = Math.sin(.42), cb = Math.cos(.35), sb = Math.sin(.35);   // posicao do observador
  const L = [-.45, -.7, .55].map(x => x / Math.hypot(.45, .7, .55));
  const P = new Float64Array((N + 1) * (M + 1) * 3), order = Array.from({length: N * M}, (_, i) => i), depth = new Float64Array(N * M);
  const trig = Array.from({length: N + 1}, (_, i) => { const u = -Math.PI + 2 * Math.PI * i / N; return [u, Math.cos(u), Math.sin(u)]; });
  const hyp = Array.from({length: M + 1}, (_, j) => { const v = -H + 2 * H * j / M; return [v, Math.cosh(v), Math.sinh(v)]; });
  let W, B, D, angle = target, frame = 0;

  function draw(deg) {
    const t = deg * Math.PI / 180, c = Math.cos(t), s = Math.sin(t);
    const phone = W < 600, scale = B * (phone ? .27 : .31) * (1 - .12 * c);
    const cx = phone ? W - 62 : Math.min(W - 190, W / 2 + 330), cy = B / 2;
    let k = 0;
    for (let i = 0; i <= N; i++) for (let j = 0; j <= M; j++) {
      const [u, cu, su] = trig[i], [v, ch, sh] = hyp[j];
      const x0 = c * sh * su + s * ch * cu, y0 = -c * sh * cu + s * ch * su, z0 = c * u + s * v;
      const x = cb * x0 - sb * y0, y1 = sb * x0 + cb * y0;
      P[k++] = x; P[k++] = ca * y1 - sa * z0; P[k++] = sa * y1 + ca * z0;
    }
    const at = (i, j) => 3 * (i * (M + 1) + j);
    for (let q = 0; q < N * M; q++) { const i = q / M | 0, j = q % M; depth[q] = P[at(i, j) + 1] + P[at(i + 1, j) + 1] + P[at(i + 1, j + 1) + 1] + P[at(i, j + 1) + 1]; }
    order.sort((a, b) => depth[b] - depth[a]);
    g.setTransform(D, 0, 0, D, 0, 0); g.clearRect(0, 0, W, B); g.lineWidth = .6; g.lineJoin = 'round';
    for (const q of order) {
      const i = q / M | 0, j = q % M, a = at(i, j), b = at(i + 1, j), e = at(i + 1, j + 1), d = at(i, j + 1);
      const p0 = P[e] - P[a], p1 = P[e + 1] - P[a + 1], p2 = P[e + 2] - P[a + 2], r0 = P[d] - P[b], r1 = P[d + 1] - P[b + 1], r2 = P[d + 2] - P[b + 2];
      let n0 = p1 * r2 - p2 * r1, n1 = p2 * r0 - p0 * r2, n2 = p0 * r1 - p1 * r0;
      const front = n1 < 0, l = (front ? 1 : -1) / (Math.hypot(n0, n1, n2) || 1);
      const m = .16 + .84 * Math.max(0, l * (n0 * L[0] + n1 * L[1] + n2 * L[2])), C = front ? FRONT : BACK;
      const mix = f => 'rgb(' + BG.map((x, h) => Math.round(x + (C[h] - x) * f)).join() + ')';
      g.beginPath();
      g.moveTo(cx + scale * P[a], cy - scale * P[a + 2]); g.lineTo(cx + scale * P[b], cy - scale * P[b + 2]);
      g.lineTo(cx + scale * P[e], cy - scale * P[e + 2]); g.lineTo(cx + scale * P[d], cy - scale * P[d + 2]); g.closePath();
      g.fillStyle = mix(m); g.strokeStyle = mix(m * .5); g.fill(); g.stroke();
    }
    angle = deg;
  }
  function size() {
    const r = canvas.getBoundingClientRect(); W = r.width; B = r.height; D = Math.min(devicePixelRatio || 1, 2);
    canvas.width = Math.round(W * D); canvas.height = Math.round(B * D); draw(angle);
  }
  const keep = v => { try { sessionStorage.setItem('surface', v); } catch {} };
  let from = null; try { from = sessionStorage.getItem('surface'); } catch {}
  from = from === null || isNaN(from) ? target : +from;
  if (matchMedia('(prefers-reduced-motion: reduce)').matches) from = target;
  angle = from; size(); keep(from);
  new ResizeObserver(size).observe(canvas);
  function run() {
    const a = angle, t0 = performance.now(); cancelAnimationFrame(frame);
    if (a === target) return keep(target);
    const step = now => {
      const x = Math.min(1, Math.max(0, (now - t0) / DURATION)), e = x * x * x * (x * (6 * x - 15) + 10);
      draw(x < 1 ? a + (target - a) * e : target); keep(angle);        // se a pessoa sair no meio, a proxima pagina continua daqui
      if (x < 1) frame = requestAnimationFrame(step);
    };
    frame = requestAnimationFrame(step);
  }
  run();
  // botao Voltar: a pagina reaparece da memoria e continua a partir do ultimo angulo visto
  addEventListener('pageshow', ev => { if (ev.persisted) { try { angle = +sessionStorage.getItem('surface'); } catch {} draw(angle); run(); } });
})();
