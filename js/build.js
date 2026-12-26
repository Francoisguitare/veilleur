/* Constructeur de décors. Sans dépendance : tourne à l'identique dans le navigateur et dans l'outil
   de pré-calcul de la lumière (tools/bake.mjs). L'ordre de création des sommets doit rester déterministe. */

// ts : taille en mètres d'une répétition ; alb : couleur moyenne (linéaire) ; r : décalage de rugosité ; m : métal
export const MATS = {
  parquet: { ts: 1.909, alb: [.075, .036, .016], n: .9 }, papier: { ts: 1.5, alb: [.055, .061, .036] }, papier2: { ts: 1.5, alb: [.085, .03, .022] },
  platre: { ts: 3, alb: [.21, .18, .13] }, enduit: { ts: 3.2, alb: [.19, .22, .2] }, damier: { ts: 2.4, alb: [.129, .115, .087] },
  faience: { ts: 2.2, alb: [.28, .27, .21] }, pierre: { ts: 2.2, alb: [.097, .088, .072] }, dalles: { ts: 3, alb: [.03, .027, .023] },
  sol: { ts: 3.4, alb: [.039, .026, .014] }, gravier: { ts: 2.2, alb: [.047, .04, .029] }, ecorce: { ts: 1.3, alb: [.038, .027, .018] },
  lin: { ts: 1.6, alb: [.3, .27, .2] }, velours: { ts: 1.4, alb: [.1, .012, .012] }, fer: { ts: 1.6, alb: [.066, .041, .034], m: .55 },
  laiton: { ts: .9, alb: [.31, .18, .05], m: .85 }, tapis: { ts: 1, alb: [.061, .024, .013] }, ardoise: { ts: 2.4, alb: [.022, .025, .032] },
  planches: { ts: 2, alb: [.06, .034, .017] }, brut: { ts: 2, alb: [.068, .046, .027] }, bois: { ts: 1.5, alb: [.05, .022, .010] }, roche: { ts: 3.6, alb: [.052, .046, .039], n: 1.3 },
  dorure: { ts: .36, alb: [.34, .21, .065], m: .72 }, moquette: { ts: 1.6, alb: [.056, .013, .012] }, foret: { ts: 1, alb: [.035, .065, .075] }, arbres: { ts: 1, alb: [.03, .035, .026] }, paille: { ts: 1, alb: [.218, .154, .066] }, corde: { ts: 1, alb: [.185, .125, .062] }, calcaire: { ts: 1.5, alb: [.150, .137, .108] }, uni: { ts: 1, alb: [.5, .5, .5] },
};
const sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]], cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const len = a => Math.hypot(a[0], a[1], a[2]), norm = a => { const l = len(a) || 1; return [a[0] / l, a[1] / l, a[2] / l]; };
export const rnd = s => () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };

const lame = q => (Math.floor(q * 8) + .03) / 8; // « brut » : huit planches superposées dans l'image, on commence au bord de l'une d'elles
export class Builder {
  constructor(seed = 1) {
    this.r = rnd(seed); this.buckets = new Map(); this.rects = []; this.col = []; this.lights = []; this.areas = []; this.flames = []; this.feux = []; this.shafts = []; this.panes = [];
    this.opens = []; this.ramps = []; this.decals = []; this.stack = []; this.M = [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0]; this.sun = null; this.sky = null; this.tint = [1, 1, 1]; this.zones = []; this.models = []; this.bounds = [1e9, 1e9, -1e9, -1e9]; this.sols = []; // sols : là où il y a un sol ; ailleurs, c'est le vide
  }
  // ---- repères
  push(x = 0, y = 0, z = 0, ry = 0, s = 1, rx = 0, rz = 0) {
    this.stack.push(this.M); const cy = Math.cos(ry), sy = Math.sin(ry), cx = Math.cos(rx), sx = Math.sin(rx), cz = Math.cos(rz), sz = Math.sin(rz);
    const R = [cy * cz + sy * sx * sz, -cy * sz + sy * sx * cz, sy * cx, x, cx * sz, cx * cz, -sx, y, -sy * cz + cy * sx * sz, sy * sz + cy * sx * cz, cy * cx, z];
    for (const i of [0, 1, 2, 4, 5, 6, 8, 9, 10]) R[i] *= s;
    const A = this.M, O = new Array(12);
    for (let r = 0; r < 3; r++) for (let c = 0; c < 4; c++) O[r * 4 + c] = A[r * 4] * R[c] + A[r * 4 + 1] * R[4 + c] + A[r * 4 + 2] * R[8 + c] + (c === 3 ? A[r * 4 + 3] : 0);
    this.M = O; return this;
  }
  pop() { this.M = this.stack.pop(); return this; }
  at(x, y, z, ry, fn, s = 1, rx = 0, rz = 0) { this.push(x, y, z, ry, s, rx, rz); fn(this); this.pop(); return this; }
  P(p) { const m = this.M; return [m[0] * p[0] + m[1] * p[1] + m[2] * p[2] + m[3], m[4] * p[0] + m[5] * p[1] + m[6] * p[2] + m[7], m[8] * p[0] + m[9] * p[1] + m[10] * p[2] + m[11]]; }
  D(p) { const m = this.M; return [m[0] * p[0] + m[1] * p[1] + m[2] * p[2], m[4] * p[0] + m[5] * p[1] + m[6] * p[2], m[8] * p[0] + m[9] * p[1] + m[10] * p[2]]; }
  /* objet modelé posé ici, dessiné avec ses semblables ; vie : [balancement au bout du fil, regard qui suit les joueurs] */
  modele(nom, o = {}) { this.models.push({ nom, M: this.M, c: this.tint, ...o }); return this; }
  T(c, fn) { const o = this.tint; this.tint = c; fn(this); this.tint = o; return this; }
  bk(mat, lm) { const k = mat + (lm ? '|L' : '|V'); let b = this.buckets.get(k); if (!b) this.buckets.set(k, b = { mat, lm, pos: [], nor: [], uv: [], uv1: [], tint: [], idx: [] }); return b; }
  // ---- grand rectangle éclairé par texture de lumière
  quad(mat, o, U, V, uvo, ts) {
    o = this.P(o); U = this.D(U); V = this.D(V); const w = len(U), h = len(V); if (w < .004 || h < .004) return;
    const n = norm(cross(U, V)), t = ts || MATS[mat].ts, b = this.bk(mat, 1), i0 = b.pos.length / 3;
    const hu = Math.abs(n[1]) > .7; const uvp = p => uvo ? p : hu ? [p[0] / t, -p[2] / t] : [(Math.abs(n[0]) > .7 ? -p[2] * Math.sign(n[0]) : p[0] * Math.sign(n[2] || 1)) / t, p[1] / t];
    const c = [o, [o[0] + U[0], o[1] + U[1], o[2] + U[2]], [o[0] + U[0] + V[0], o[1] + U[1] + V[1], o[2] + U[2] + V[2]], [o[0] + V[0], o[1] + V[1], o[2] + V[2]]];
    const uo = uvo && [[uvo[0], uvo[1]], [uvo[2], uvo[1]], [uvo[2], uvo[3]], [uvo[0], uvo[3]]];
    c.forEach((p, i) => { b.pos.push(...p); b.nor.push(...n); b.uv.push(...(uo ? uo[i] : uvp(p))); b.uv1.push(0, 0); b.tint.push(...this.tint); });
    b.idx.push(i0, i0 + 1, i0 + 2, i0, i0 + 2, i0 + 3); this.rects.push({ b, i0, o, U, V, n, w, h });
  }
  // ---- maillages éclairés par sommet
  mesh(mat, pos, nor, uv, idx) {
    const b = this.bk(mat, 0), i0 = b.pos.length / 3;
    for (let i = 0; i < pos.length; i++) { b.pos.push(...this.P(pos[i])); b.nor.push(...norm(this.D(nor[i]))); b.uv.push(...uv[i]); b.tint.push(...this.tint); }
    for (const i of idx) b.idx.push(i0 + i);
  }
  box(mat, x, y, z, w, h, d, o = {}) { // centré en x,z ; posé en y
    const bv = Math.min(o.bv ?? .012, w * .3, h * .3, d * .3), t = o.t || MATS[mat].ts, pos = [], nor = [], uv = [], idx = [], S = o.seg || .7, pl = mat === 'brut', u0 = pl ? lame(this.r()) : this.r(), v0 = pl ? lame(this.r()) : this.r();
    const c = [x, y + h / 2, z], H = [w / 2, h / 2, d / 2], skip = o.skip || '';
    const F = [[0, 1, 2, 1, 'e'], [0, 1, 2, -1, 'w'], [1, 2, 0, 1, 't'], [1, 2, 0, -1, 'b'], [2, 0, 1, 1, 's'], [2, 0, 1, -1, 'n']];
    for (const [a, b_, c_, s, nm] of F) {
      if (skip.includes(nm)) continue; const long = H[b_] >= H[c_];
      const nb = Math.max(1, Math.min(40, Math.ceil(2 * H[b_] / S))), nc = Math.max(1, Math.min(40, Math.ceil(2 * H[c_] / S))), i0 = pos.length;
      const n = [0, 0, 0]; n[a] = s;
      for (let j = 0; j <= nc; j++) for (let i = 0; i <= nb; i++) {
        const p = [0, 0, 0]; p[a] = s * H[a]; p[b_] = (i / nb * 2 - 1) * (H[b_] - bv); p[c_] = (j / nc * 2 - 1) * (H[c_] - bv);
        const q = [(p[b_] + H[b_]) / t + u0, (p[c_] + H[c_]) / t + v0]; pos.push([p[0] + c[0], p[1] + c[1], p[2] + c[2]]); nor.push(n.slice()); uv.push(long ? q : [q[1], q[0]]);
      }
      for (let j = 0; j < nc; j++) for (let i = 0; i < nb; i++) { const k = i0 + j * (nb + 1) + i, r = nb + 1; s > 0 ? idx.push(k, k + 1, k + r + 1, k, k + r + 1, k + r) : idx.push(k, k + r + 1, k + 1, k, k + r, k + r + 1); }
    }
    if (bv > .003 && !skip) for (let a = 0; a < 3; a++) { // chanfreins le long de l'axe a
      const b_ = (a + 1) % 3, c_ = (a + 2) % 3, na = Math.max(1, Math.min(40, Math.ceil(2 * H[a] / S)));
      for (const sb of [-1, 1]) for (const sc of [-1, 1]) {
        const i0 = pos.length, nn = [0, 0, 0]; nn[b_] = sb * .7071; nn[c_] = sc * .7071;
        for (let i = 0; i <= na; i++) for (const e of [0, 1]) { const p = [0, 0, 0]; p[a] = (i / na * 2 - 1) * (H[a] - bv); p[b_] = sb * (H[b_] - (e ? bv : 0)); p[c_] = sc * (H[c_] - (e ? 0 : bv)); pos.push([p[0] + c[0], p[1] + c[1], p[2] + c[2]]); nor.push(nn.slice()); uv.push([(p[a] + H[a]) / t + u0, e * bv / t + v0]); }
        for (let i = 0; i < na; i++) { const k = i0 + i * 2; sb * sc > 0 ? idx.push(k, k + 1, k + 2, k + 1, k + 3, k + 2) : idx.push(k, k + 2, k + 1, k + 1, k + 2, k + 3); }
      }
    }
    if (bv > .003 && !skip) for (let q = 0; q < 8; q++) { // les huit coins
      const S3 = [q & 1 ? 1 : -1, q & 2 ? 1 : -1, q & 4 ? 1 : -1], i0 = pos.length; for (let a = 0; a < 3; a++) { const p = S3.map((e, i) => c[i] + e * (H[i] - (i === a ? 0 : bv))); pos.push(p); nor.push(S3.map(e => e * .5774)); uv.push([a * bv / t + u0, v0 + (a & 1) * bv / t]); } S3[0] * S3[1] * S3[2] > 0 ? idx.push(i0, i0 + 1, i0 + 2) : idx.push(i0, i0 + 2, i0 + 1);
    }
    this.mesh(mat, pos, nor, uv, idx); if (o.c) this.solid(x, z, w, d, o.los ?? h + y > 1.7, 0); return this;
  }
  /* moulure en cadre, à onglets, tournée vers z : P = [[retrait, saillie]…] du bord vers l'intérieur ; ouv : sans côté bas ; fond : panneau au centre ; s = -1 : vue de dos */
  cadre(mat, x0, y0, x1, y1, z, P, o = {}) {
    const t = MATS[mat].ts, s = o.s || 1, pos = [], nor = [], uv = [], idx = [], u0 = this.r(), v0 = this.r(), n = P.length - 1; if (x1 - x0 < .05 || y1 - y0 < .05) return this;
    const C = q => [[x0 + q, o.ouv ? y0 : y0 + q], [x1 - q, o.ouv ? y0 : y0 + q], [x1 - q, y1 - q], [x0 + q, y1 - q]], N = lisse(P), D = [[0, -1], [1, 0], [0, 1], [-1, 0]]; let L = 0;
    for (let k = 0; k < n; k++) {
      const a = C(P[k][0]), b = C(P[k + 1][0]), l = Math.hypot(P[k + 1][0] - P[k][0], P[k + 1][1] - P[k][1]);
      for (let i = o.ouv ? 1 : 0; i < 4; i++) {
        const j = (i + 1) % 4, d = D[i], h = i & 1, m = Math.max(1, Math.ceil(Math.hypot(a[j][0] - a[i][0], a[j][1] - a[i][1]) / .75)), i0 = pos.length;
        for (let q = 0; q <= m; q++) for (const [c, e, w] of [[a, 0, k], [b, 1, k + 1]]) { const f = q / m, x = c[i][0] + (c[j][0] - c[i][0]) * f, y = c[i][1] + (c[j][1] - c[i][1]) * f, M = N[k][e]; pos.push([x, y, z + s * P[w][1]]); nor.push([-d[0] * M[0], -d[1] * M[0], s * M[1]]); uv.push([(h ? y : x) / t + u0, (L + e * l + i * .11) / t + v0]); }
        for (let q = 0; q < m; q++) { const g = i0 + q * 2; s > 0 ? idx.push(g, g + 2, g + 3, g, g + 3, g + 1) : idx.push(g, g + 3, g + 2, g, g + 1, g + 3); }
      }
      L += l;
    }
    if (o.fond) { const c = C(P[n][0]), h = y1 - y0 > x1 - x0, w = c[1][0] - c[0][0], g = c[2][1] - c[1][1], nu = Math.max(1, Math.ceil(w / .7)), nv = Math.max(1, Math.ceil(g / .7)), i0 = pos.length; if (w > .01 && g > .01) { for (let q = 0; q <= nv; q++) for (let i = 0; i <= nu; i++) { const x = c[0][0] + w * i / nu, y = c[0][1] + g * q / nv; pos.push([x, y, z + s * P[n][1]]); nor.push([0, 0, s]); uv.push(h ? [y / t + v0, x / t + u0] : [x / t + u0, y / t + v0]); } for (let q = 0; q < nv; q++) for (let i = 0; i < nu; i++) { const a = i0 + q * (nu + 1) + i, r = nu + 1; s > 0 ? idx.push(a, a + 1, a + r + 1, a, a + r + 1, a + r) : idx.push(a, a + r + 1, a + 1, a, a + r, a + r + 1); } } }
    this.mesh(mat, pos, nor, uv, idx); return this;
  }
  /* moulure en longueur, de x0 à x1 : P = [[y, saillie]…] de bas en haut */
  profil(mat, x0, x1, P, z = 0) {
    const t = MATS[mat].ts, pos = [], nor = [], uv = [], idx = [], u0 = this.r(), v0 = this.r(), m = Math.max(1, Math.ceil((x1 - x0) / .75)), N = lisse(P); let L = 0; if (x1 - x0 < .02) return this;
    for (let k = 0; k < P.length - 1; k++) { const l = Math.hypot(P[k + 1][0] - P[k][0], P[k + 1][1] - P[k][1]), i0 = pos.length; for (let q = 0; q <= m; q++) for (const e of [0, 1]) { const p = P[k + e], x = x0 + (x1 - x0) * q / m, M = N[k][e]; pos.push([x, p[0], z + p[1]]); nor.push([0, M[0], M[1]]); uv.push([x / t + u0, (L + e * l) / t + v0]); } for (let q = 0; q < m; q++) { const g = i0 + q * 2; idx.push(g, g + 2, g + 3, g, g + 3, g + 1); } L += l; }
    for (const e of [-1, 1]) { const i0 = pos.length, x = e < 0 ? x0 : x1; for (const p of P) { pos.push([x, p[0], z + p[1]]); nor.push([e, 0, 0]); uv.push([p[0] / t + u0, p[1] / t + v0]); } for (let k = 1; k < P.length - 1; k++) e > 0 ? idx.push(i0, i0 + k + 1, i0 + k) : idx.push(i0, i0 + k, i0 + k + 1); }
    this.mesh(mat, pos, nor, uv, idx); return this;
  }
  /* moulure qui fait le tour d'un meuble de w × d, à onglets : P = [[y, saillie]…] de bas en haut ; dos : aussi derrière ; ferme : avec le dessus */
  ceinture(mat, x, y, z, w, d, P, o = {}) {
    const t = MATS[mat].ts, pos = [], nor = [], uv = [], idx = [], u0 = this.r(), v0 = this.r(), N = lisse(P), dos = o.dos ? 1 : 0, D = [[0, 1], [1, 0], [0, -1], [-1, 0]], C = s => [[x - w / 2 - s, z + d / 2 + s], [x + w / 2 + s, z + d / 2 + s], [x + w / 2 + s, z - d / 2 - s * dos], [x - w / 2 - s, z - d / 2 - s * dos]]; let L = 0;
    for (let k = 0; k < P.length - 1; k++) {
      const a = C(P[k][1]), b = C(P[k + 1][1]), l = Math.hypot(P[k + 1][0] - P[k][0], P[k + 1][1] - P[k][1]);
      for (let i = 0; i < 4; i++) {
        if (i === 2 && !dos) continue; const j = (i + 1) % 4, n = D[i], m = Math.max(1, Math.ceil(Math.hypot(a[j][0] - a[i][0], a[j][1] - a[i][1]) / .75)), i0 = pos.length;
        for (let q = 0; q <= m; q++) for (const [c, e, h] of [[a, 0, k], [b, 1, k + 1]]) { const f = q / m, X = c[i][0] + (c[j][0] - c[i][0]) * f, Z = c[i][1] + (c[j][1] - c[i][1]) * f, M = N[k][e]; pos.push([X, y + P[h][0], Z]); nor.push([n[0] * M[1], M[0], n[1] * M[1]]); uv.push([(i & 1 ? Z : X) / t + u0, (L + e * l + i * .13) / t + v0]); }
        for (let q = 0; q < m; q++) { const g = i0 + q * 2; idx.push(g, g + 2, g + 3, g, g + 3, g + 1); }
      }
      L += l;
    }
    if (o.ferme) { const e = P[P.length - 1], c = C(e[1]), i0 = pos.length, h = w >= d, m = Math.max(1, Math.ceil(Math.max(w, d) / .75)); for (let q = 0; q <= m; q++) for (const f of [0, 1]) { const A = h ? [c[0][0] + (c[1][0] - c[0][0]) * q / m, f ? c[2][1] : c[0][1]] : [f ? c[1][0] : c[0][0], c[2][1] + (c[1][1] - c[2][1]) * q / m]; pos.push([A[0], y + e[0], A[1]]); nor.push([0, 1, 0]); uv.push(h ? [A[0] / t + u0, A[1] / t + v0] : [A[1] / t + u0, A[0] / t + v0]); } for (let q = 0; q < m; q++) { const g = i0 + q * 2; h ? idx.push(g, g + 2, g + 3, g, g + 3, g + 1) : idx.push(g, g + 2, g + 3, g, g + 3, g + 1); } }
    this.mesh(mat, pos, nor, uv, idx); return this;
  }
  lathe(mat, prof, n = 16, o = {}) { // profil [[rayon, y]…] du bas vers le haut ; pl : image posée à plat (dessus, fonds), agrandie pl fois ; fil : nombre de douves (bois brut debout)
    const pos = [], nor = [], uv = [], idx = [], t = MATS[mat].ts, m = prof.length, a0 = o.a0 || 0, a1 = o.a1 ?? Math.PI * 2; let L = 0; const mr = Math.max(...prof.map(p => p[0]));
    for (let j = 0; j < m; j++) {
      const p = prof[j], q = prof[Math.min(m - 1, j + 1)], r = prof[Math.max(0, j - 1)]; if (j) L += Math.hypot(p[0] - r[0], p[1] - r[1]);
      let ny = -(q[0] - r[0]), nr = q[1] - r[1]; const l = Math.hypot(ny, nr) || 1; ny /= l; nr /= l;
      for (let i = 0; i <= n; i++) { const a = a0 + (a1 - a0) * i / n, w = 1 + (o.fl ? o.fl * Math.cos(a * (o.fn || 8)) : 0); pos.push([Math.cos(a) * p[0] * w, p[1], -Math.sin(a) * p[0] * w]); nor.push([Math.cos(a) * nr, ny, -Math.sin(a) * nr]); uv.push(o.pl ? [Math.cos(a) * p[0] * o.pl / t + .4, Math.sin(a) * p[0] * o.pl / t + .3] : o.fil ? [L / t, i / n * o.fil / 8] : [i / n * Math.max(1, Math.round(6.28 * mr / t)), L / t]); }
    }
    for (let j = 0; j < m - 1; j++) for (let i = 0; i < n; i++) { const k = j * (n + 1) + i, r = n + 1; idx.push(k, k + 1, k + r + 1, k, k + r + 1, k + r); }
    if (o.dbl) envers(pos, nor, uv, idx); this.mesh(mat, pos, nor, uv, idx); return this;
  }
  cyl(mat, x, y, z, r0, r1, h, n = 14, o = {}) {
    const seg = Math.max(1, Math.ceil(h / (o.seg || .7))), p = []; if (!o.open) p.push([.0001, 0], [r0 * .96, 0]); p.push([r0, .0001 + (o.open ? 0 : Math.min(.008, h * .1))]);
    for (let i = 1; i < seg; i++) p.push([r0 + (r1 - r0) * i / seg, h * i / seg]); p.push([r1, h - (o.open ? 0 : Math.min(.008, h * .1))]); if (!o.open) p.push([r1 * .96, h], [.0001, h]);
    this.at(x, y, z, 0, () => this.lathe(mat, p, n, o)); if (o.c) this.solid(x, z, r0 * 2, r0 * 2, o.los ?? h + y > 1.7); return this;
  }
  bar(mat, a, b, r = .02, n = 6, r2, u0 = 0) { // barre entre deux points
    const d = sub(b, a), L = len(d), u = norm(d), s = norm(Math.abs(u[1]) > .9 ? cross(u, [1, 0, 0]) : cross(u, [0, 1, 0])), v = cross(u, s), pos = [], nor = [], uv = [], idx = [], g = Math.max(1, Math.ceil(L / .7)), lb = mat === 'brut' ? lame(this.r()) : 0;
    for (let j = 0; j <= g; j++) for (let i = 0; i <= n; i++) { const t = i / n * 6.28318, c = Math.cos(t), q = Math.sin(t), R = r2 === undefined ? r : r + (r2 - r) * j / g, N = [s[0] * c + v[0] * q, s[1] * c + v[1] * q, s[2] * c + v[2] * q]; pos.push([a[0] + d[0] * j / g + N[0] * R, a[1] + d[1] * j / g + N[1] * R, a[2] + d[2] * j / g + N[2] * R]); nor.push(N); uv.push(mat === 'ecorce' ? [i / n * Math.max(.5, r * 5), j / g * L / 1.3] : mat === 'brut' ? [(u0 + j / g * L) / 2, lb + (i * 2 <= n ? i : n - i) / n * Math.min(.21, r * 6.28) / 2] : [u0 + j / g * L, i / n * Math.max(.2, r * 6.3)]); }
    for (let j = 0; j < g; j++) for (let i = 0; i < n; i++) { const k = j * (n + 1) + i, w = n + 1; idx.push(k, k + 1, k + w + 1, k, k + w + 1, k + w); }
    this.mesh(mat, pos, nor, uv, idx); return this;
  }
  /* tige continue le long des points P, R : rayon à chaque point (ou partout le même), n côtés ; lobe(j, angle) : renflement (racines) ; pas : longueur d'un tour complet de l'image (cordes) */
  tige(mat, P, R, n = 6, lobe, pas) {
    if (!R.length) R = P.map(() => R);
    const t = MATS[mat].ts, pos = [], nor = [], uv = [], idx = [], m = P.length, u0 = this.r(), w = n + 1; let A = null, L = this.r();
    for (let j = 0; j < m; j++) {
      const d = norm(sub(P[Math.min(m - 1, j + 1)], P[Math.max(0, j - 1)])), h = A && A[0] * d[0] + A[1] * d[1] + A[2] * d[2]; A = A ? norm([A[0] - d[0] * h, A[1] - d[1] * h, A[2] - d[2] * h]) : norm(Math.abs(d[1]) > .9 ? cross(d, [1, 0, 0]) : cross(d, [0, 1, 0])); const B = cross(d, A); if (j) L += len(sub(P[j], P[j - 1])) / (pas || t);
      for (let i = 0; i <= n; i++) { const a = i % n / n * 6.283185, c = Math.cos(a), s = Math.sin(a), N = [A[0] * c + B[0] * s, A[1] * c + B[1] * s, A[2] * c + B[2] * s], r = R[j] * (lobe ? 1 + lobe(j, a) : 1); pos.push([P[j][0] + N[0] * r, P[j][1] + N[1] * r, P[j][2] + N[2] * r]); nor.push(N); uv.push([pas ? i / n : u0 + (i * 2 <= n ? i : n - i) / n * 6.283 * R[0] / t, L]); }
    }
    for (let j = 0; j < m - 1; j++) for (let i = 0; i < n; i++) { const k = j * w + i; idx.push(k, k + 1, k + w + 1, k, k + w + 1, k + w); }
    this.mesh(mat, pos, nor, uv, idx); return this;
  }
  /* pièce de section rectangulaire qui suit les points P ; S : direction de la largeur w ; h : épaisseur ; k(j) : amincissement */
  poutre(mat, P, S, w, h, k) {
    const t = MATS[mat].ts, m = P.length, pos = [], nor = [], uv = [], idx = [], s = norm(S), u0 = this.r(), v0 = mat === 'brut' ? lame(this.r()) : this.r(), N = [], q = [0]; for (let j = 0; j < m; j++) { const g = norm(cross(norm(sub(P[Math.min(m - 1, j + 1)], P[Math.max(0, j - 1)])), s)); N.push(len(g) > .5 ? g : N[j - 1] || [0, 1, 0]); if (j) q.push(q[j - 1] + len(sub(P[j], P[j - 1]))); }
    const at = (j, a, b) => { const e = k ? k(j / (m - 1)) : 1; return [0, 1, 2].map(i => P[j][i] + s[i] * a * w / 2 * e + N[j][i] * b * h / 2 * e); };
    [[[-1, 1], [1, 1], n => n, w], [[1, -1], [-1, -1], n => n.map(x => -x), w], [[1, 1], [1, -1], () => s, h], [[-1, -1], [-1, 1], () => s.map(x => -x), h]].forEach(([A, B, f, l], c) => {
      const i0 = pos.length; for (let j = 0; j < m; j++) { const n = f(N[j]); pos.push(at(j, ...A), at(j, ...B)); nor.push(n, n); uv.push([q[j] / t + u0, v0], [q[j] / t + u0, v0 + Math.min(l, .236) / t]); } for (let j = 0; j < m - 1; j++) { const a = i0 + j * 2; idx.push(a, a + 1, a + 3, a, a + 3, a + 2); }
    });
    for (const [j, e] of [[0, -1], [m - 1, 1]]) { const d = cross(s, N[j]).map(x => x * e), i0 = pos.length; for (const [a, b] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) { pos.push(at(j, a, b)); nor.push(d); uv.push([u0 + a * h / t, v0 + (b + 1) * .02]); } const g = norm(cross(sub(pos[i0 + 1], pos[i0]), sub(pos[i0 + 2], pos[i0]))), o = g[0] * d[0] + g[1] * d[1] + g[2] * d[2] > 0; idx.push(...(o ? [i0, i0 + 1, i0 + 2, i0, i0 + 2, i0 + 3] : [i0, i0 + 2, i0 + 1, i0, i0 + 3, i0 + 2])); }
    { const a = pos[idx[0]], g = cross(sub(pos[idx[1]], a), sub(pos[idx[2]], a)), n = nor[idx[0]]; if (g[0] * n[0] + g[1] * n[1] + g[2] * n[2] < 0) for (let i = 0; i < (m - 1) * 24; i += 3) { const x = idx[i + 1]; idx[i + 1] = idx[i + 2]; idx[i + 2] = x; } }
    this.mesh(mat, pos, nor, uv, idx); return this;
  }
  tube(mat, pts, r = .02, n = 6) { let u = 0; for (let i = 0; i < pts.length - 1; i++) { this.bar(mat, pts[i], pts[i + 1], r, n, undefined, u); u += len(sub(pts[i + 1], pts[i])); } return this; }
  tore(mat, x, y, z, R, r, n = 40, m = 9) { return this.sheet(mat, (u, v) => { const a = u * 6.283185, b = v * 6.283185, k = R + r * Math.cos(b); return [x + k * Math.cos(a), y + k * Math.sin(a), z + r * Math.sin(b)]; }, n, m, { su: 6.283 * R, sv: 6.283 * r }); } // anneau debout, face à z
  ball(mat, x, y, z, rx, ry = rx, rz = rx, n = 12, o = {}) {
    const m = Math.max(4, n >> 1), pos = [], nor = [], uv = [], idx = [], a1 = o.half ? Math.PI / 2 : Math.PI;
    for (let j = 0; j <= m; j++) for (let i = 0; i <= n; i++) { const p = j / m * a1, t = i / n * 6.28318, d = [Math.sin(p) * Math.cos(t), Math.cos(p), -Math.sin(p) * Math.sin(t)], k = 1 + (o.nz ? (Math.sin(d[0] * 5 + x * 3) * Math.cos(d[2] * 6 + z) + Math.sin(d[1] * 7 + x)) * o.nz : 0); pos.push([x + d[0] * rx * k, y + d[1] * ry * k, z + d[2] * rz * k]); nor.push([d[0] / rx, d[1] / ry, d[2] / rz]); uv.push([i / n * rx * 5, j / m * ry * 3]); }
    for (let j = 0; j < m; j++) for (let i = 0; i < n; i++) { const k = j * (n + 1) + i, w = n + 1; idx.push(k, k + w + 1, k + 1, k, k + w, k + w + 1); }
    this.mesh(mat, pos, nor, uv, idx); return this;
  }
  // nappe déformée : f(u,v) → [x,y,z]
  sheet(mat, f, nu, nv, o = {}) {
    const pos = [], nor = [], uv = [], idx = [], e = .004, t = o.ts || MATS[mat].ts, su = o.su || 1, sv = o.sv || 1;
    for (let j = 0; j <= nv; j++) for (let i = 0; i <= nu; i++) { const u = i / nu, v = j / nv, p = f(u, v), a = sub(f(u + e, v), f(u - e, v)), b = sub(f(u, v + e), f(u, v - e)); pos.push(p); nor.push(norm(cross(a, b))); uv.push([u * su / t, v * sv / t]); }
    for (let j = 0; j < nv; j++) for (let i = 0; i < nu; i++) { const k = j * (nu + 1) + i, w = nu + 1; idx.push(k, k + 1, k + w + 1, k, k + w + 1, k + w); }
    nor.forEach((n, i) => { if (len(n) < .5) nor[i] = [i - 1, i + 1, i - nu - 1, i + nu + 1].map(k => nor[k]).find(q => q && len(q) > .5) || [0, 1, 0]; });
    if (o.dbl) envers(pos, nor, uv, idx); this.mesh(mat, pos, nor, uv, idx); return this;
  }
  // ---- collisions (rectangles au sol, dans le repère courant ; rotations ramenées à la boîte englobante)
  solid(x, z, w, d, los = false) {
    let a = 1e9, b = 1e9, c = -1e9, e = -1e9;
    for (const [i, j] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) { const p = this.P([x + i * w / 2, 0, z + j * d / 2]); a = Math.min(a, p[0]); c = Math.max(c, p[0]); b = Math.min(b, p[2]); e = Math.max(e, p[2]); }
    this.col.push([a, b, c, e, los ? 1 : 0]); return this;
  }
  light(x, y, z, c, i, r = .08, max = 14) { const p = this.P([x, y, z]); this.lights.push({ p, c: c.map(v => v * i), r, max }); return this; }
  fire(x, y, z, w, h, k) { this.feux.push({ p: this.P([x, y, z]), w, h, k }); return this; } // feu de bois : base au point donné
  flame(x, y, z, c = [1, .55, .2], s = 1, k = 'f') { this.flames.push({ p: this.P([x, y, z]), c, s, k }); return this; }
  decal(img, x, y, z, ry, w, h, o = {}) { const m = this.M, a = Math.atan2(-m[8], m[0]), k = Math.atan2(m[1] * Math.sin(a) + m[9] * Math.cos(a), m[5]); this.decals.push({ img, p: this.P([x, y, z]), ry: ry + a, rx: Math.abs(k) > .01 && !ry ? k : 0, w, h, ...o }); return this; } // l'image s'incline avec son support

  // ---- architecture
  open(x, z, w, h, o = {}) { this.opens.push({ x, z, w, h, y: 0, k: 'arch', ...o }); return this; } // ouverture : porte, arche, fenêtre (k:'win')
  floor(mat, x0, z0, x1, z1, y = 0, o = {}) { for (const [a, b] of cut(x0, x1, 9)) for (const [c, d] of cut(z0, z1, 9)) this.quad(mat, [a, y, d], [b - a, 0, 0], [0, 0, c - d], null, o.ts); this.bnd(x0, z0, x1, z1); return this; }
  ceil(mat, x0, z0, x1, z1, y) { for (const [a, b] of cut(x0, x1, 9)) for (const [c, d] of cut(z0, z1, 9)) this.quad(mat, [a, y, c], [b - a, 0, 0], [0, 0, d - c]); return this; }
  jusque(z) { this.sols = this.sols.map(s => [s[0], Math.max(s[1], z), s[2], s[3]]).filter(s => s[3] > s[1]); return this; } // on ne marche pas plus loin que z (derrière une façade, le sol n'est là que pour les yeux)
  bnd(a, b, c, d) { this.sols.push([Math.min(a, c), Math.min(b, d), Math.max(a, c), Math.max(b, d)]); const B = this.bounds; B[0] = Math.min(B[0], a); B[1] = Math.min(B[1], b); B[2] = Math.max(B[2], c); B[3] = Math.max(B[3], d); }
  /* pièce rectangulaire : murs tournés vers l'intérieur, épaisseur t vers l'extérieur */
  room(x0, z0, x1, z1, o) {
    const h = o.h || 3.4, t = o.t ?? .14; this.zones.push({ r: [x0, z0, x1, z1], h, nm: o.nm });
    if (o.floor) this.floor(o.floor, x0, z0, x1, z1, 0); if (o.ceil) this.ceil(o.ceil, x0, z0, x1, z1, h);
    const no = o.no || '';
    if (!no.includes('n')) this.wall([x0, z0], [x1, z0], h, t, o); if (!no.includes('e')) this.wall([x1, z0], [x1, z1], h, t, o);
    if (!no.includes('s')) this.wall([x1, z1], [x0, z1], h, t, o); if (!no.includes('w')) this.wall([x0, z1], [x0, z0], h, t, o);
    if (o.beams) for (let z = z0 + o.beams / 2; z < z1; z += o.beams) this.box('bois', (x0 + x1) / 2, h - .24, z, x1 - x0, .24, .2);
    return this;
  }
  /* mur de a vers b ; face visible à gauche du sens… (intérieur = normale (-dz,dx)) */
  wall2(a, b, h, t, o = {}) { const L = Math.hypot(b[0] - a[0], b[1] - a[1]), x = -(b[1] - a[1]) / L * t / 2, z = (b[0] - a[0]) / L * t / 2; this.wall([a[0] + x, a[1] + z], [b[0] + x, b[1] + z], h, t / 2, o); this.wall([b[0] - x, b[1] - z], [a[0] - x, a[1] - z], h, t / 2, o); } // visible des deux côtés
  wall(a, b, h, t, o = {}) {
    const L = Math.hypot(b[0] - a[0], b[1] - a[1]), ux = (b[0] - a[0]) / L, uz = (b[1] - a[1]) / L, nx = -uz, nz = ux; // normale intérieure
    const ops = this.opens.filter(q => { const dx = q.x - a[0], dz = q.z - a[1], s = dx * ux + dz * uz, d = dx * nx + dz * nz; return Math.abs(d) < .45 && s > -.01 && s < L + .01 && (q.dir === undefined || (q.dir === 'x') === (Math.abs(ux) > .5)); }).map(q => ({ ...q, s: (q.x - a[0]) * ux + (q.z - a[1]) * uz })).sort((p, q) => p.s - q.s);
    // une fenêtre au-dessus d'une porte ou d'une autre fenêtre : elle est rattachée à l'ouverture du bas, pour que le mur ne rebouche rien
    const ups = new Set(); for (const p of ops) for (const q of ops) if (p !== q && Math.abs(p.s - q.s) < (p.w + q.w) / 2 - .001 && q.y >= p.y + p.h) { ups.add(q); (p.ups ||= []).push(q); }
    const pt = (s, y, d = 0) => [a[0] + ux * s + nx * d, y, a[1] + uz * s + nz * d];
    const wh = o.wains || 0, mat = o.wall || 'platre';
    // la face visible regarde vers (nx,nz) : U doit être tel que U×V = n, V = +y → U = -(u)
    const face = (s0, s1, y0, y1) => { if (s1 - s0 < .01 || y1 - y0 < .01) return; for (const [p, q] of cut(s0, s1, 10)) { const lo = Math.max(y0, 0), mid = Math.min(Math.max(y0, wh), y1); const f = (m, ya, yb) => { if (yb - ya > .01) this.quad(m, pt(p, ya), [ux * (q - p), 0, uz * (q - p)], [0, yb - ya, 0]); }; if (wh && y0 < wh) f(o.wm || 'bois', lo, mid); f(mat, mid, y1); } };
    const trim = (s0, s1, y, hh, dp, m = o.trim || 'bois') => { if (s1 - s0 < .02) return; const c = pt((s0 + s1) / 2, 0, dp / 2); this.at(c[0], y, c[2], Math.atan2(-uz, ux), () => this.box(m, 0, 0, 0, s1 - s0, hh, dp, { bv: Math.min(.012, dp * .4) })); };
    const long = (s0, s1, y, P, m) => { if (s1 - s0 < .02) return; const c = pt(s0, 0); this.at(c[0], y, c[2], Math.atan2(-uz, ux), () => this.profil(m, 0, s1 - s0, P)); };
    const deco = (s0, s1) => { if (o.bare || s1 - s0 < .02) return; const bs = o.base ?? .16, tm = o.trim || 'bois'; if (bs > .01) long(s0, s1, 0, PLINTHE.map(p => [p[0] * bs / .16, p[1]]), tm); if (wh) { long(s0, s1, wh, CYMAISE, tm); if (!o.flat) { const n = Math.max(1, Math.round((s1 - s0) / .72)), w = (s1 - s0) / n, c = pt(s0, 0), g = Math.min(.055, w * .1); if (w > .24) this.at(c[0], 0, c[2], Math.atan2(-uz, ux), () => { for (let i = 0; i < n; i++) this.cadre(tm, i * w + g, bs + .06, (i + 1) * w - g, wh - .115, 0, PANNEAU); }); } } };
    const solid = (s0, s1, los = 1) => { if (s1 - s0 < .02) return; const p = pt(s0, 0, 0), q = pt(s1, 0, -Math.max(t, .3)); this.col.push([Math.min(p[0], q[0]), Math.min(p[2], q[2]), Math.max(p[0], q[0]), Math.max(p[2], q[2]), los]); };
    let s = 0; const T2 = t;
    const frame = q => {
      const e0 = q.s - q.w / 2, e1 = q.s + q.w / 2, y0 = q.y, y1 = q.y + q.h, m = q.jm || o.jm || mat;
      // tableaux (épaisseur)
      const qd = (p, U, V) => this.quad(m, p, V, U), T = [-nx * T2, 0, -nz * T2];
      qd(pt(e0, y0), [0, y1 - y0, 0], T); qd(pt(e1, y0, -T2), [0, y1 - y0, 0], T.map(v => -v)); qd(pt(e1, y1), T, [-ux * q.w, 0, -uz * q.w]); if (y0 > 0) qd(pt(e0, y0), T, [ux * q.w, 0, uz * q.w]);
      // encadrement
      if (q.k !== 'hole' && !q.nof) { const f = q.fm || 'bois', w = .11, c = pt(e0, 0), haut = y0 > 0 ? y0 - .06 : 0; this.at(c[0], 0, c[2], Math.atan2(-uz, ux), () => this.cadre(f, -w, haut, q.w + w, y1 + w, 0, CHAMBRANLE, { ouv: 1 })); if (y0 > 0) trim(e0 - w - .03, e1 + w + .03, y0 - .07, .06, .1, f); }
      if (q.k === 'win') this.window(pt(q.s, y0, -T2 * .7), Math.atan2(nx, nz), q, [nx, nz]);
    };
    for (const q of [...ops.filter(q => !ups.has(q)), null]) {
      const s1 = q ? q.s - q.w / 2 : L; face(s, s1, 0, h); deco(s, s1); solid(s, s1); if (!q) break;
      const e0 = q.s - q.w / 2, e1 = q.s + q.w / 2, y0 = q.y, y1 = q.y + q.h, m = q.jm || o.jm || mat;
      if (y0 > 0) { face(e0, e1, 0, y0); if (!q.pass) { deco(e0, e1); } }
      if (!q.ups) face(e0, e1, y1, h); else { const cs = [e0, e1, ...q.ups.flatMap(u => [u.s - u.w / 2, u.s + u.w / 2])].filter(v => v >= e0 - .001 && v <= e1 + .001).sort((p, q) => p - q); for (let k = 1; k < cs.length; k++) { const m = (cs[k - 1] + cs[k]) / 2; let y = y1; for (const u of q.ups.filter(u => Math.abs(m - u.s) < u.w / 2).sort((p, q) => p.y - q.y)) { face(cs[k - 1], cs[k], y, u.y); y = u.y + u.h; } face(cs[k - 1], cs[k], y, h); } }
      if (y0 > .3) solid(e0, e1, q.k === 'win' ? 0 : 1); // fenêtre : on voit au travers
      frame(q); for (const u of q.ups || []) frame(u);
      if (q.k === 'bars') { const c = pt(q.s, y0, -T2 * .5); this.at(c[0], c[1], c[2], Math.atan2(-uz, ux), () => { const n = Math.round(q.w / .13); for (let i = 0; i <= n; i++) this.bar('fer', [-q.w / 2 + i * q.w / n, 0, 0], [-q.w / 2 + i * q.w / n, q.h, 0], .012); for (const y of [.25, .75]) this.box('fer', 0, q.h * y, 0, q.w, .035, .02); }); if (y0 <= .3) solid(e0, e1, 0); }
      s = e1;
    }
    if (!o.bare && o.crown !== 0) long(0, L, h, CORNICHE, o.cm || 'platre');
  }
  window(p, ry, q, n) {
    const w = q.w, h = q.h, c = q.c || [.32, .44, .62], i = q.i ?? 1;
    this.at(p[0], p[1], p[2], ry, () => {
      const nx = q.nx || Math.max(2, Math.round(w / .5)), ny = q.ny || Math.max(2, Math.round(h / .55)), f = q.fm || 'bois';
      for (const e of [-1, 1]) { this.box(f, e * (w / 2 - .03), 0, 0, .06, h, .06); this.box(f, 0, e < 0 ? 0 : h - .06, 0, w, .06, .06); }
      if (q.cad) this.at(0, h / 2, 0, 0, () => q.cad(this, w / 2 - .06));
      else for (let k = 1; k < nx; k++) this.box(f, -w / 2 + k * w / nx, 0, 0, k * 2 === nx ? .06 : .028, h, .035, { bv: .006 });
      if (!q.cad) for (let k = 1; k < ny; k++) this.box(f, 0, k * h / ny - .014, 0, w, .028, .035, { bv: .006 });
      this.panes.push({ p: this.P([0, h / 2, -.05]), ry: ry + 0, w, h, c, i, nx, ny, cad: !!q.cad });
      if (i > 0) this.areas.push({ p: this.P([0, h / 2, .02]), U: this.D([w, 0, 0]), V: this.D([0, h, 0]), n: norm(this.D([0, 0, 1])), c: c.map(v => v * i) });
      if (this.sun && i > 0) { const d = this.sun.d, N = norm(this.D([0, 0, 1])); if (d[0] * N[0] + d[1] * N[1] + d[2] * N[2] > .12) this.shafts.push({ p: this.P([0, h / 2, 0]), U: this.D([w / 2 * (q.cad ? .8 : 1), 0, 0]), V: this.D([0, h / 2 * (q.cad ? .8 : 1), 0]), L: Math.min(9, (p[1] + h) / -d[1]) }); }
      if (q.curt) this.curtains(w + .5, h + (q.ch || .5), q.curt);
    });
  }
  curtains(w, h, mat) { for (const e of [-1, 1]) this.sheet(mat, (u, v) => { const k = e < 0 ? u : u - 1, tie = 1 - .28 * Math.exp(-Math.pow((v - .42) * 5, 2)); return [e * w / 2 + k * w * .24 * tie, -.28 + v * h, .20 + Math.sin(u * 30) * .04 * (1 - v * .3)]; }, 26, 8, { dbl: 1, su: w * .5, sv: h }); this.bar('laiton', [-w / 2 - .1, h - .25, .22], [w / 2 + .1, h - .25, .22], .018); }

  // ---- préparation : rangement des rectangles dans l'image de lumière
  finish(size = 1024) {
    const R = this.rects; let d = 17;
    for (; d > 2; d *= .95) if (pack(R, d, size)) break; this.density = d;
    for (const r of R) { const { b, i0, lx, ly, lw, lh } = r, s = size, u0 = (lx + .5) / s, u1 = (lx + lw - .5) / s, v0 = (ly + .5) / s, v1 = (ly + lh - .5) / s; b.uv1.splice(i0 * 2, 8, u0, v0, u1, v0, u1, v1, u0, v1); }
    this.size = size; return this;
  }
}
/* seconde face d'une nappe, éclairée pour elle-même */
function envers(pos, nor, uv, idx) { const n = pos.length, m = idx.length; for (let i = 0; i < n; i++) { pos.push(pos[i]); nor.push(nor[i].map(v => -v)); uv.push(uv[i]); } for (let i = 0; i < m; i += 3) idx.push(n + idx[i], n + idx[i + 2], n + idx[i + 1]); }
/* normales d'un profil [[retrait, saillie]…] : adoucies dans les courbes, franches aux arêtes ; rend, par segment, [début, fin] en [vers l'intérieur, vers l'œil] */
function lisse(P) { const S = []; for (let k = 0; k < P.length - 1; k++) { const a = P[k + 1][0] - P[k][0], b = P[k + 1][1] - P[k][1], l = Math.hypot(a, b) || 1; S.push([-b / l, a / l]); } const m = (p, q) => { if (!q || p[0] * q[0] + p[1] * q[1] < .62) return p; const x = p[0] + q[0], y = p[1] + q[1], l = Math.hypot(x, y); return [x / l, y / l]; }; return S.map((n, k) => [m(n, S[k - 1]), m(n, S[k + 1])]); }
export const PANNEAU = [[0, 0], [.003, .010], [.010, .017], [.018, .0185], [.026, .015], [.031, .008], [.040, .0055], [.050, .0045], [.056, 0]], CHAMBRANLE = [[0, 0], [0, .034], [.004, .040], [.016, .044], [.030, .043], [.038, .036], [.046, .034], [.072, .030], [.084, .0295], [.090, .024], [.098, .022], [.104, .017], [.110, .015], [.110, 0]];
const PLINTHE = [[0, .024], [.112, .024], [.118, .020], [.124, .0205], [.134, .015], [.146, .010], [.156, .008], [.160, 0]], CYMAISE = [[-.060, 0], [-.056, .010], [-.042, .013], [-.030, .021], [-.020, .034], [-.006, .040], [.006, .049], [.020, .051], [.032, .047], [.040, .040], [.042, 0]], CORNICHE = [[-.230, 0], [-.226, .013], [-.206, .016], [-.198, .010], [-.180, .011], [-.150, .020], [-.120, .036], [-.096, .058], [-.082, .078], [-.066, .082], [-.060, .096], [-.036, .102], [-.022, .118], [0, .122]];
function cut(a, b, m) { const n = Math.max(1, Math.ceil((b - a) / m - 1e-6)), o = []; for (let i = 0; i < n; i++) o.push([a + (b - a) * i / n, a + (b - a) * (i + 1) / n]); return o; }
function pack(R, d, S) {
  for (const r of R) { r.lw = Math.max(2, Math.ceil(r.w * d) + 1); r.lh = Math.max(2, Math.ceil(r.h * d) + 1); }
  const o = R.map((r, i) => i).sort((a, b) => R[b].lh - R[a].lh || R[b].lw - R[a].lw || a - b); let x = 1, y = 1, H = 0;
  for (const i of o) { const r = R[i]; if (r.lw + 2 > S) return false; if (x + r.lw + 2 > S) { x = 1; y += H + 2; H = 0; } if (y + r.lh + 1 > S) return false; r.lx = x; r.ly = y; x += r.lw + 2; H = Math.max(H, r.lh); }
  return true;
}
/* hauteur du sol (rampes et marches) */
export function groundY(ramps, x, z) { let y = 0; for (const r of ramps) if (x >= r[0] && z >= r[1] && x <= r[2] && z <= r[3]) { const t = r[4] === 'x' ? (x - r[0]) / (r[2] - r[0]) : r[4] === 'z' ? (z - r[1]) / (r[3] - r[1]) : 0; y = Math.max(y, r[5] + (r[6] - r[5]) * t); } return y; }
