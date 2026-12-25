// Árvore de Natal desenhada em canvas (24/12/2026), para as versões 4 a 6 da arte de Natal da Dra. Letícia.
// Pedido da Jessica: "verde com bolas vermelhas e douradas, laços vermelhos pequenos, laços dourados grandes e estrela
// dourada em cima". Nenhuma foto do banco gratuito tinha tudo isso; o desenho é feito aqui, sem IA.
// Uso: arvore(canvas, {w, h, cx, topo, base, meia, semente})  (topo = ponta da folhagem, base = fim da folhagem,
// meia = meia largura da folhagem na base; tudo em px do canvas)
function arvore(cv, o) {
  const S = 2, W = o.w, H = o.h;
  cv.width = W * S; cv.height = H * S; cv.style.width = W + 'px'; cv.style.height = H + 'px';
  const c = cv.getContext('2d'); c.scale(S, S);
  let s = o.semente || 7;
  const R = () => ((s = (s * 16807) % 2147483647) / 2147483647);
  const rr = (a, b) => a + (b - a) * R();
  const cx = o.cx, topo = o.topo, base = o.base, meia = o.meia, alt = base - topo;
  const esc = alt / 800;                       // tamanhos dos enfeites acompanham a altura
  const larg = y => 6 + meia * Math.pow(Math.max(0, (y - topo) / alt), 0.93);

  // luz quente atrás da árvore
  const gy = topo + alt * .55, gr = Math.min(meia * 1.9, cx - 1, W - cx - 1, gy - 1, H - gy - 1);  // sem corte na borda
  let g = c.createRadialGradient(cx, gy, 10, cx, gy, gr);
  g.addColorStop(0, 'rgba(244,222,160,.42)'); g.addColorStop(1, 'rgba(244,222,160,0)');
  c.fillStyle = g; c.fillRect(0, 0, W, H);

  // sombra no chão
  const yc = base + meia * .2 + 64 * esc;
  c.save(); c.translate(cx, yc); c.scale(1, .14);
  g = c.createRadialGradient(0, 0, 4, 0, 0, meia * 1.15);
  g.addColorStop(0, 'rgba(60,40,20,.42)'); g.addColorStop(1, 'rgba(60,40,20,0)');
  c.fillStyle = g; c.beginPath(); c.arc(0, 0, meia * 1.15, 0, 7); c.fill(); c.restore();

  // tronco e vaso de ouro
  const vt = base + meia * .17, vb = vt + 58 * esc, va = 74 * esc, vb2 = 58 * esc;
  c.fillStyle = '#3E2A1C'; c.fillRect(cx - 15 * esc, base - 30 * esc, 30 * esc, vt - base + 34 * esc);
  g = c.createLinearGradient(cx - va, 0, cx + va, 0);
  [[0, '#5E4718'], [.18, '#B8923F'], [.38, '#F4E6B8'], [.52, '#D9B96A'], [.78, '#8C6B2C'], [1, '#4A3510']]
    .forEach(([p, k]) => g.addColorStop(p, k));
  c.fillStyle = g; c.beginPath(); c.moveTo(cx - va, vt); c.lineTo(cx + va, vt); c.lineTo(cx + vb2, vb); c.lineTo(cx - vb2, vb); c.fill();
  c.fillStyle = 'rgba(255,246,210,.55)'; c.fillRect(cx - va, vt, va * 2, 3 * esc);
  c.fillStyle = 'rgba(74,53,16,.35)'; c.fillRect(cx - vb2, vb - 4 * esc, vb2 * 2, 4 * esc);

  // galho com agulhas
  function galho(x, y, ang, len, cor, lw) {
    c.strokeStyle = cor; c.lineWidth = lw; c.lineCap = 'round'; c.beginPath();
    const ex = x + Math.cos(ang) * len, ey = y + Math.sin(ang) * len;
    c.moveTo(x, y); c.lineTo(ex, ey);
    const passo = 3.2 * Math.max(.8, esc);
    for (let d = passo; d < len; d += passo) {
      const px = x + Math.cos(ang) * d, py = y + Math.sin(ang) * d, la = (9 + 4 * R()) * Math.max(.75, esc) * (1 - d / len * .35);
      for (const lado of [-1, 1]) {
        const a = ang + lado * (0.85 + rr(-.15, .15)) + .18;
        c.moveTo(px, py); c.lineTo(px + Math.cos(a) * la, py + Math.sin(a) * la);
      }
    }
    c.stroke();
  }
  const verde = (l, sat = 42) => `hsl(${142 + rr(-6, 6)},${sat + rr(-6, 6)}%,${l}%)`;

  // camadas da folhagem, da de baixo para a de cima
  const N = o.camadas || 7, camadas = [];
  for (let i = 0; i < N; i++) {
    const y0 = topo + alt * Math.pow(i / N, 1.12) - (i ? 26 * esc : 0);
    const y1 = topo + alt * Math.pow((i + 1) / N, 1.12);
    camadas.push([y0, y1]);
  }
  for (let i = N - 1; i >= 0; i--) {
    const [y0, y1] = camadas[i], h1 = larg(y1), h0 = Math.max(4, larg(y0) * .42), curva = h1 * .16;
    const borda = t => {                         // ponto na borda de baixo (curva da saia)
      const x = cx - h1 + 2 * h1 * t, y = y1 + curva * (1 - Math.pow(2 * t - 1, 2));
      return [x, y];
    };
    // sombra que esta camada joga na de baixo
    if (i < N - 1) {
      c.save(); c.filter = `blur(${12 * esc}px)`; c.fillStyle = 'rgba(3,14,7,.7)'; c.beginPath();
      const d = 34 * esc;
      c.moveTo(cx - h0, y0 + d); c.lineTo(cx + h0, y0 + d); c.lineTo(cx + h1 * 1.02, y1 + d);
      c.quadraticCurveTo(cx, y1 + curva * 2 + d * 1.4, cx - h1 * 1.02, y1 + d); c.fill(); c.restore();
    }
    // miolo escuro
    g = c.createLinearGradient(cx - h1, 0, cx + h1, 0);
    g.addColorStop(0, '#173F28'); g.addColorStop(.5, '#0F3220'); g.addColorStop(1, '#0A2416');
    c.fillStyle = g; c.beginPath(); c.moveTo(cx - h0, y0); c.lineTo(cx + h0, y0); c.lineTo(cx + h1, y1);
    c.quadraticCurveTo(cx, y1 + curva * 2, cx - h1, y1); c.fill();
    const area = (h0 + h1) * (y1 - y0), n = Math.round(area / (70 * esc * esc));
    const passa = (qtd, lmin, lmax, vmin) => {
      for (let k = 0; k < qtd; k++) {
        const v = vmin + (1 - vmin) * Math.pow(R(), .7);
        const y = y0 + (y1 - y0) * v, hw = h0 + (h1 - h0) * Math.pow(v, .85);
        const x = cx + rr(-1, 1) * hw * .95, dx = (x - cx) / Math.max(hw, 1);
        const ang = Math.atan2(.35 + .45 * R(), dx * 1.1 + rr(-.25, .25));
        const luz = .5 - dx * .5;                // luz da janela à esquerda
        const l = lmin + (lmax - lmin) * (luz * .55 + v * .45) + rr(-3, 3);
        galho(x, y, ang, (16 + 16 * R()) * esc, verde(l), 1.5 * Math.max(.8, esc));
      }
    };
    passa(n, 8, 19, 0);
    passa(Math.round(n * .5), 13, 27, .35);
    // pontas da saia (frente) e dos lados
    for (let t = 0; t <= 1.0001; t += 11 * esc / (2 * h1)) {
      const [x, y] = borda(t), dx = (x - cx) / h1;
      const ang = Math.atan2(.55 + .3 * R(), dx * 1.3 + rr(-.3, .3));
      const luz = .5 - dx * .5;
      galho(x + rr(-4, 4), y - rr(2, 10) * esc, ang, (22 + 16 * R()) * esc, verde(24 + 20 * luz + rr(-3, 4)), 1.6 * Math.max(.8, esc));
    }
    for (let k = 0; k < 14; k++) {
      const v = k / 13, y = y0 + (y1 - y0) * v, hw = h0 + (h1 - h0) * Math.pow(v, .85);
      for (const lado of [-1, 1]) {
        const ang = lado > 0 ? rr(.2, .7) : Math.PI - rr(.2, .7);
        galho(cx + lado * hw * .92, y, ang, (18 + 12 * R()) * esc, verde(lado < 0 ? 30 + rr(-3, 4) : 17 + rr(-3, 3)), 1.5 * Math.max(.8, esc));
      }
    }
    // brilho nas pontas do lado da luz
    for (let k = 0; k < n * .25; k++) {
      const v = .35 + .65 * R(), y = y0 + (y1 - y0) * v, hw = h0 + (h1 - h0) * Math.pow(v, .85);
      const x = cx - hw * rr(.15, .95);
      galho(x, y, Math.PI - rr(.3, .9), (10 + 8 * R()) * esc, `hsla(${100 + rr(-8, 8)},38%,${44 + rr(-4, 6)}%,.75)`, 1.2 * Math.max(.8, esc));
    }
  }

  const dentro = (x, y, folga) => {
    if (y < topo + 40 * esc || y > base - 8 * esc) return false;
    return Math.abs(x - cx) < larg(y) * folga;
  };

  // pisca-pisca quente
  for (let k = 0; k < 150; k++) {
    const y = topo + 30 * esc + (alt - 40 * esc) * Math.pow(R(), .8), x = cx + rr(-1, 1) * larg(y) * .9;
    g = c.createRadialGradient(x, y, 0, x, y, 9 * esc);
    g.addColorStop(0, 'rgba(255,250,225,.95)'); g.addColorStop(.25, 'rgba(255,214,130,.55)'); g.addColorStop(1, 'rgba(255,200,110,0)');
    c.fillStyle = g; c.beginPath(); c.arc(x, y, 9 * esc, 0, 7); c.fill();
  }

  // enfeites: posições sem sobreposição
  const ocupado = [];
  const livre = (x, y, r) => ocupado.every(([a, b, q]) => Math.hypot(a - x, b - y) > r + q + 4 * esc);
  const marca = (x, y, r) => ocupado.push([x, y, r]);

  function ouroLinear(x0, y0, x1, y1) {
    const q = c.createLinearGradient(x0, y0, x1, y1);
    [[0, '#4A3510'], [.2, '#A8822E'], [.42, '#E6C064'], [.52, '#FFF1C2'], [.64, '#D9AE4E'], [.84, '#8C6B2C'], [1, '#4A3510']]
      .forEach(([p, k]) => q.addColorStop(p, k));
    return q;
  }
  function vermelhoLinear(x0, y0, x1, y1) {
    const q = c.createLinearGradient(x0, y0, x1, y1);
    [[0, '#5C0710'], [.3, '#A8121E'], [.5, '#E0414A'], [.7, '#A8121E'], [1, '#5C0710']].forEach(([p, k]) => q.addColorStop(p, k));
    return q;
  }

  function bola(x, y, r, tipo) {
    c.save(); c.shadowColor = 'rgba(10,20,10,.55)'; c.shadowBlur = r * .7; c.shadowOffsetY = r * .3;
    const q = c.createRadialGradient(x - r * .35, y - r * .4, r * .06, x, y, r * 1.05);
    (tipo === 'v'
      ? [[0, '#FF9A9A'], [.16, '#E3323D'], [.55, '#A30F1A'], [1, '#4A030A']]
      : [[0, '#FFF7DA'], [.18, '#F2D78C'], [.5, '#C29A45'], [.82, '#7A5A20'], [1, '#463210']])
      .forEach(([p, k]) => q.addColorStop(p, k));
    c.fillStyle = q; c.beginPath(); c.arc(x, y, r, 0, 7); c.fill(); c.restore();
    c.save(); c.translate(x - r * .36, y - r * .42); c.rotate(-.6);
    c.fillStyle = 'rgba(255,255,255,.6)'; c.beginPath(); c.ellipse(0, 0, r * .22, r * .12, 0, 0, 7); c.fill(); c.restore();
    c.strokeStyle = tipo === 'v' ? 'rgba(255,170,120,.35)' : 'rgba(255,240,190,.45)'; c.lineWidth = r * .08;
    c.beginPath(); c.arc(x, y, r * .86, .2, 1.3); c.stroke();
    c.fillStyle = ouroLinear(x - r * .25, 0, x + r * .25, 0);
    c.fillRect(x - r * .24, y - r - r * .2, r * .48, r * .28);
    c.strokeStyle = '#8C6B2C'; c.lineWidth = 1.2; c.beginPath(); c.arc(x, y - r - r * .3, r * .12, Math.PI, 0); c.stroke();
  }

  function laco(x, y, sz, tipo, giro = 0) {
    const grad = tipo === 'o' ? ouroLinear : vermelhoLinear;
    const escuro = tipo === 'o' ? 'rgba(74,53,16,.5)' : 'rgba(50,4,8,.5)';
    c.save(); c.translate(x, y); c.rotate(giro);
    c.shadowColor = 'rgba(10,20,10,.5)'; c.shadowBlur = sz * .18; c.shadowOffsetY = sz * .08;
    for (const l of [-1, 1]) {                   // pontas da fita
      c.fillStyle = grad(l * sz * .05, 0, l * sz * .6, sz * 1.05);
      c.beginPath(); c.moveTo(l * -sz * .04, sz * .1);
      c.quadraticCurveTo(l * sz * .16, sz * .55, l * sz * .24, sz * 1.0);
      c.lineTo(l * sz * .38, sz * .88); c.lineTo(l * sz * .52, sz * 1.04);
      c.quadraticCurveTo(l * sz * .42, sz * .5, l * sz * .2, sz * .04); c.closePath(); c.fill();
    }
    for (const l of [-1, 1]) {                   // alças
      c.fillStyle = grad(0, -sz * .5, l * sz * 1.05, sz * .35);
      c.beginPath(); c.moveTo(0, 0);
      c.bezierCurveTo(l * sz * .5, -sz * .62, l * sz * 1.12, -sz * .46, l * sz * .98, sz * .04);
      c.bezierCurveTo(l * sz * .9, sz * .4, l * sz * .48, sz * .3, 0, 0); c.fill();
      c.shadowColor = 'transparent';
      const dobra = c.createLinearGradient(0, 0, l * sz * .8, 0);
      dobra.addColorStop(0, escuro); dobra.addColorStop(1, 'rgba(0,0,0,0)');
      c.fillStyle = dobra; c.beginPath(); c.moveTo(l * sz * .12, 0);
      c.bezierCurveTo(l * sz * .4, -sz * .2, l * sz * .72, -sz * .14, l * sz * .7, sz * .03);
      c.bezierCurveTo(l * sz * .6, sz * .14, l * sz * .36, sz * .1, l * sz * .12, 0); c.fill();
      c.strokeStyle = tipo === 'o' ? 'rgba(255,246,210,.7)' : 'rgba(255,150,150,.45)'; c.lineWidth = Math.max(1, sz * .025);
      c.beginPath(); c.moveTo(l * sz * .2, -sz * .14); c.bezierCurveTo(l * sz * .5, -sz * .46, l * sz * .9, -sz * .4, l * sz * .96, -sz * .1); c.stroke();
      c.shadowColor = 'rgba(10,20,10,.5)';
    }
    c.fillStyle = grad(-sz * .16, -sz * .16, sz * .16, sz * .16);   // nó
    c.beginPath(); c.roundRect(-sz * .15, -sz * .16, sz * .3, sz * .32, sz * .08); c.fill();
    c.restore();
  }

  // laços dourados grandes, em zigue-zague
  const grandes = o.lacosGrandes || 6;
  for (let k = 0; k < grandes; k++) {
    const v = .16 + .72 * (k / (grandes - 1)), y = topo + alt * v, lado = k % 2 ? 1 : -1;
    const x = cx + lado * larg(y) * rr(.3, .5), sz = (56 + 24 * v) * esc;
    marca(x, y + sz * .3, sz * .85);
    laco(x, y, sz, 'o', lado * rr(.04, .12));
  }
  // bolas e laços pequenos
  const pedidos = [];
  const fq = Math.min(1.1, Math.max(.6, esc * 1.05));   // árvore menor, menos enfeites
  for (let k = 0; k < Math.round(30 * fq); k++) pedidos.push('v');
  for (let k = 0; k < Math.round(26 * fq); k++) pedidos.push('o');
  for (let k = 0; k < Math.round(16 * fq); k++) pedidos.push('l');
  pedidos.sort(() => R() - .5);
  for (const tipo of pedidos) {
    for (let tent = 0; tent < 80; tent++) {
      const v = .1 + .88 * Math.pow(R(), .75), y = topo + alt * v, x = cx + rr(-1, 1) * larg(y) * .86;
      const r = tipo === 'l' ? 20 * esc : (11 + 12 * v + rr(-2, 3)) * esc;
      if (!dentro(x, y, .9) || !livre(x, y, r)) continue;
      marca(x, y, r);
      if (tipo === 'l') laco(x, y, (30 + rr(-3, 4)) * esc, 'v', rr(-.15, .15)); else bola(x, y, r, tipo);
      break;
    }
  }

  // estrela dourada no topo
  const re = (o.estrela || 82) * esc, ex = cx, ey = topo - re * .5;
  const er = Math.min(re * 2.6, ey - 1, ex - 1, W - ex - 1);
  g = c.createRadialGradient(ex, ey, re * .2, ex, ey, er);
  g.addColorStop(0, 'rgba(255,236,170,.75)'); g.addColorStop(.4, 'rgba(255,224,150,.25)'); g.addColorStop(1, 'rgba(255,224,150,0)');
  c.fillStyle = g; c.beginPath(); c.arc(ex, ey, er, 0, 7); c.fill();
  const pts = [];
  for (let k = 0; k < 10; k++) {
    const a = -Math.PI / 2 + k * Math.PI / 5, rad = k % 2 ? re * .44 : re;
    pts.push([ex + Math.cos(a) * rad, ey + Math.sin(a) * rad]);
  }
  c.save(); c.shadowColor = 'rgba(120,80,20,.45)'; c.shadowBlur = re * .25; c.shadowOffsetY = re * .06;
  c.fillStyle = '#B8923F'; c.beginPath(); pts.forEach(([x, y], k) => k ? c.lineTo(x, y) : c.moveTo(x, y)); c.closePath(); c.fill();
  c.restore();
  for (let k = 0; k < 10; k++) {                 // facetas: metade clara, metade escura
    const [ax, ay] = pts[k], [bx, by] = pts[(k + 1) % 10];
    const meio = Math.atan2((ay + by) / 2 - ey, (ax + bx) / 2 - ex);
    const luz = .5 + .5 * Math.cos(meio - (-2.3));
    const q = c.createLinearGradient(ex, ey, (ax + bx) / 2, (ay + by) / 2);
    if (luz > .5) { q.addColorStop(0, '#FFF8DE'); q.addColorStop(1, `hsl(43,${55 + 20 * luz}%,${52 + 22 * luz}%)`); }
    else { q.addColorStop(0, '#D9B96A'); q.addColorStop(1, `hsl(40,55%,${26 + 30 * luz}%)`); }
    c.fillStyle = q; c.beginPath(); c.moveTo(ex, ey); c.lineTo(ax, ay); c.lineTo(bx, by); c.closePath(); c.fill();
  }
  c.strokeStyle = 'rgba(255,246,210,.8)'; c.lineWidth = 1.2;
  c.beginPath(); pts.forEach(([x, y], k) => k ? c.lineTo(x, y) : c.moveTo(x, y)); c.closePath(); c.stroke();
  c.strokeStyle = 'rgba(255,255,255,.55)'; c.lineWidth = 1.4;  // brilho em cruz
  c.beginPath(); c.moveTo(ex - re * .62, ey - re * .62); c.lineTo(ex - re * .38, ey - re * .38);
  c.moveTo(pts[0][0], pts[0][1] - re * .28); c.lineTo(pts[0][0], pts[0][1] - re * .08); c.stroke();
}
