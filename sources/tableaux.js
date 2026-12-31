// Dessins 2D des tableaux (icône + titre), partagés par la veille et la fin de la vidéo du site.
export const CYAN = '#8fe9ff', BLANC = '#eefcff', ORANGE = '#f47a1f';
const cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const lisse = (a, b, x) => { const t = cl((x - a) / (b - a)); return t * t * (3 - 2 * t); };

// Trace un chemin en le « dessinant » progressivement
function trait(c, pts, p, ferme) {
  const P = ferme ? [...pts, pts[0]] : pts; let L = 0; const seg = [];
  for (let i = 1; i < P.length; i++) { const l = Math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1]); seg.push(l); L += l; }
  let r = L * cl(p); if (r <= 0) return;
  c.beginPath(); c.moveTo(...P[0]);
  for (let i = 1; i < P.length && r > 0; i++) { const k = Math.min(1, r / (seg[i - 1] || 1)); c.lineTo(P[i - 1][0] + (P[i][0] - P[i - 1][0]) * k, P[i - 1][1] + (P[i][1] - P[i - 1][1]) * k); r -= seg[i - 1]; }
  if (ferme && p >= 1) c.closePath(); c.stroke();
}
function rrect(x, y, w, h, r) { const o = [], q = (cx, cy, a) => { for (let i = 0; i <= 8; i++) { const t = a + i / 8 * Math.PI / 2; o.push([cx + r * Math.cos(t), cy + r * Math.sin(t)]); } };
  q(x + w - r, y + r, -Math.PI / 2); q(x + w - r, y + h - r, 0); q(x + r, y + h - r, Math.PI / 2); q(x + r, y + r, Math.PI); return o; }
const cercle = (x, y, r, a = 0, b = Math.PI * 2, n = 64) => Array.from({ length: n + 1 }, (_, i) => [x + r * Math.cos(a + (b - a) * i / n), y + r * Math.sin(a + (b - a) * i / n)]);

// Icônes : repère 1000 x 1000, p = apparition 0..1, t = secondes
const ICONES = {
  tolki(c, p, t) {
    trait(c, rrect(330, 330, 270, 560, 46), p, true); trait(c, [[395, 330], [395, 110]], p * 1.4 - .4);
    trait(c, rrect(385, 400, 160, 120, 14), p * 1.5 - .5, true);
    for (let i = 0; i < 4; i++) trait(c, [[400, 590 + i * 34], [530, 590 + i * 34]], p * 2 - 1);
    trait(c, cercle(465, 790, 42), p * 1.6 - .6, true);
    for (let i = 0; i < 3; i++) { const ph = (t * .55 + i / 3) % 1; c.save(); c.globalAlpha *= lisse(.5, 1, p) * Math.sin(Math.PI * ph); trait(c, cercle(560, 250, 110 + ph * 250, -.75, .55), 1); c.restore(); }
  },
  kiosk(c, p, t) {
    trait(c, rrect(110, 200, 780, 600, 50), p, true); trait(c, rrect(165, 255, 670, 490, 14), p * 1.4 - .4, true);
    const k = p * 1.8 - .8; trait(c, rrect(390, 470, 220, 180, 22), k, true); trait(c, [[430, 470], [430, 410], ...cercle(500, 410, 70, Math.PI, Math.PI * 2, 24), [570, 410], [570, 470]], k);
    c.save(); c.globalAlpha *= lisse(.7, 1, p); c.beginPath(); c.arc(500, 548, 17, 0, 7); c.fill(); trait(c, [[500, 560], [500, 598]], 1);
    const y = 275 + ((t * .3) % 1) * 450; c.globalAlpha *= .35; trait(c, [[185, y], [815, y]], 1); c.restore();
  },
  telios(c, p, t) {
    const pos = [[90, 160], [90, 590], [760, 160], [760, 590]];
    trait(c, rrect(385, 250, 230, 440, 40), p, true); trait(c, [[465, 640], [535, 640]], p * 2 - 1);
    pos.forEach(([x, y], i) => { trait(c, rrect(x, y, 150, 260, 26), p * 1.6 - .3 - i * .08, true); trait(c, [[x + 55, y + 228], [x + 95, y + 228]], p * 2 - 1);
      const g = x < 400, a = [g ? x + 150 : x, y + 130], b = [g ? 385 : 615, y < 400 ? 370 : 570], m = (a[0] + b[0]) / 2, L = [a, [m, a[1]], [m, b[1]], b];
      c.save(); c.globalAlpha *= .75; trait(c, L, p * 2 - 1); c.restore();
      if (p > .95) { const d = [Math.abs(m - a[0]), Math.abs(b[1] - a[1]), Math.abs(b[0] - m)]; let r = ((t * .5 + i * .25) % 1) * (d[0] + d[1] + d[2]), j = 0; while (j < 2 && r > d[j]) { r -= d[j]; j++; } const u = d[j] ? r / d[j] : 0;
        c.beginPath(); c.arc(L[j][0] + (L[j + 1][0] - L[j][0]) * u, L[j][1] + (L[j + 1][1] - L[j][1]) * u, 13, 0, 7); c.fill(); } });
    trait(c, [[445, 470], [485, 512], [560, 425]], p * 2 - 1);
  },
  iot(c, p, t) {
    const N = [[500, 500, 88], [200, 270, 58], [520, 130, 44], [820, 290, 62], [840, 690, 46], [480, 870, 58], [170, 690, 48]];
    const E = [[0, 1], [0, 2], [0, 3], [0, 4], [0, 5], [0, 6], [1, 2], [3, 4], [5, 6]];
    E.forEach(([a, b], i) => { const A = N[a], B = N[b], d = Math.hypot(B[0] - A[0], B[1] - A[1]), ux = (B[0] - A[0]) / d, uy = (B[1] - A[1]) / d;
      const s = [A[0] + ux * A[2], A[1] + uy * A[2]], e = [B[0] - ux * B[2], B[1] - uy * B[2]]; trait(c, [s, e], p * 1.7 - .5 - i * .02);
      if (p > .95) { const u = (t * .45 + i * .37) % 1; c.beginPath(); c.arc(s[0] + (e[0] - s[0]) * u, s[1] + (e[1] - s[1]) * u, 12, 0, 7); c.fill(); } });
    N.forEach(([x, y, r], i) => { trait(c, cercle(x, y, r), p * 1.4 - i * .05, true); if (!i) { c.save(); c.globalAlpha *= lisse(.6, 1, p) * (.6 + .4 * Math.sin(t * 2.5)); c.beginPath(); c.arc(x, y, 34, 0, 7); c.fill(); c.restore(); } });
  },
  ia(c, p, t) {
    trait(c, rrect(300, 300, 400, 400, 30), p, true); trait(c, rrect(355, 355, 290, 290, 14), p * 1.4 - .4, true);
    for (let k = 0; k < 4; k++) { c.save(); c.translate(500, 500); c.rotate(k * Math.PI / 2);
      for (let i = 0; i < 5; i++) { const x = -140 + i * 70, o = (i - 2) * 46, y = -390 + Math.abs(i - 2) * 26; trait(c, [[x, -200], [x, -262], [x + o, -262 - Math.abs(o) * .5], [x + o, y]], p * 1.8 - .7);
        c.save(); c.globalAlpha *= lisse(.8, 1, p); trait(c, cercle(x + o, y - 13, 13), 1, true); const u = (t * .6 + i * .21 + k * .13) % 1; c.globalAlpha *= Math.sin(Math.PI * u); c.beginPath(); c.arc(x, -200 - u * 62, 10, 0, 7); c.fill(); c.restore(); } c.restore(); }
    c.save(); c.globalAlpha *= lisse(.5, 1, p); c.font = '800 170px Nunito'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('IA', 500, 510); c.restore();
  },
};

export const SCENES = [
  { id: 'tolki', titre: 'TOLKI-SYSTEM', sous: 'Le Push-to-Talk de vos équipes' },
  { id: 'kiosk', titre: 'MOBI-KIOSK', sous: 'Vos appareils Android sécurisés' },
  { id: 'telios', titre: 'TELIOS', sous: 'Parc mobile : sécuriser et prouver' },
  { id: 'iot', titre: 'IOT & DONNÉES', sous: 'Connecter, mesurer, analyser' },
  { id: 'ia', titre: 'IA & DÉVELOPPEMENT', sous: 'Vos applications sur mesure' },
  { id: 'logo', titre: 'NBILITY', sous: 'Digitalisez simplement, performez durablement' },
];

function lettres(c, txt, x, y, esp, p) { // apparition lettre par lettre
  const n = txt.length; let X = x; [...txt].forEach((l, i) => { const a = lisse(i / n * .6, i / n * .6 + .4, p); c.save(); c.globalAlpha *= a; c.fillText(l, X, y); c.restore(); X += c.measureText(l).width + esp; });
}
const largeur = (c, txt, esp) => [...txt].reduce((s, l) => s + c.measureText(l).width + esp, -esp);

// Symbole officiel, relevé sur « 03 - Logo-Nbility--OFFICIEL_V2.png »
const S1 = [[508, 204], [676, 45], [676, 376], [508, 376]], S2 = [[710, 209], [886, 209], [886, 371], [710, 529]];
const poly = (c, P) => { c.beginPath(); P.forEach((q, i) => i ? c.lineTo(...q) : c.moveTo(...q)); c.closePath(); };

// Logo : les deux pièces du symbole se verrouillent, puis le nom et le slogan apparaissent
export function dessineLogo(c, W, H, p, t, mot, ech = 1) {
  const h = H * .50 * ech, k = h / 484, lw = 378 * k, mh = h * .47, mw = mh * mot.width / mot.height, gap = h * .2, x0 = (W - lw - gap - mw) / 2, y0 = H * .385 - h / 2;
  const dec = Math.pow(1 - cl(p / .5), 3) * 260;
  c.save(); c.translate(x0, y0); c.scale(k, k); c.translate(-508, -45); c.lineWidth = 5; c.lineJoin = 'miter';
  for (const [P, col, s] of [[S1, ORANGE, -1], [S2, BLANC, 1]]) { c.save(); c.translate(0, dec * s); c.globalAlpha = lisse(0, .3, p); c.strokeStyle = col; poly(c, P); c.stroke(); c.globalAlpha = lisse(.22, .5, p); c.fillStyle = col; c.fill(); c.restore(); }
  c.restore();
  const m = lisse(.42, .85, p), xm = x0 + lw + gap, ym = y0 + h * .5 - mh * .5;
  if (m > 0) { c.save(); c.beginPath(); c.rect(xm - 10, ym - 10, (mw + 20) * m, mh + 20); c.clip(); c.drawImage(mot, xm, ym, mw, mh); c.restore();
    if (m < 1) { c.save(); c.globalAlpha = 1 - m * .6; c.fillStyle = CYAN; c.fillRect(xm + mw * m, ym - 24, 5, mh + 48); c.restore(); } }
  const f = Math.round(H * .078 * ech), esp = f * .09, txt = SCENES[5].sous; c.font = `600 ${f}px Nunito`; c.fillStyle = CYAN; c.textBaseline = 'middle'; c.textAlign = 'left';
  const l = largeur(c, txt, esp), yl = y0 + h + H * .075 * ech, q = lisse(.6, 1, p); c.save(); c.globalAlpha = .55 * q; c.fillRect(W / 2 - l / 2 * q, yl, l * q, 3); c.restore();
  lettres(c, txt, (W - l) / 2, yl + H * .095 * ech, esp, cl((p - .6) / .4));
}

export function dessineTableau(c, W, H, i, p, t, mot) {
  c.clearRect(0, 0, W, H); if (p <= 0) return; const s = SCENES[i];
  if (s.id === 'logo') return dessineLogo(c, W, H, p, t, mot, 1.25);
  const f = H * .215, g = H * .098, ti = H * .80, esp = f * .13; c.font = `800 ${f}px Nunito`; const lt = largeur(c, s.titre, esp); c.font = `600 ${g}px Nunito`; const ls = largeur(c, s.sous, g * .1);
  const gap = H * .13, lx = Math.max(lt, ls), x0 = (W - ti - gap - lx) / 2, xt = x0 + ti + gap;
  c.save(); c.translate(x0, H * .5 - ti / 2); c.scale(ti / 1000, ti / 1000); c.strokeStyle = CYAN; c.fillStyle = BLANC; c.lineWidth = 15; c.lineCap = c.lineJoin = 'round'; ICONES[s.id](c, cl(p / .8), t); c.restore();
  c.textBaseline = 'middle'; c.textAlign = 'left'; c.fillStyle = BLANC; c.font = `800 ${f}px Nunito`; lettres(c, s.titre, xt, H * .42, esp, cl((p - .25) / .55));
  c.fillStyle = ORANGE; c.fillRect(xt, H * .56, H * .30 * lisse(.5, .9, p), 7);
  c.fillStyle = CYAN; c.font = `600 ${g}px Nunito`; lettres(c, s.sous, xt, H * .67, g * .1, cl((p - .5) / .5));
}
