/* « Les bains » : le diapason de Sacha gèle l'eau, qui porte quelques secondes puis se brise ; la lumière de Camille attire ce qui nage dessous.
   act.eau = [{ x0, z0, nx, nz, iles: [[i, j]…], bords: [[x, z]…] }] : des bassins en cases d'un mètre, l'eau au ras du sol.
   S.o.gl = { « b,i,j » : instant où la glace cède (S.tl) }. La Noyée : bt « no », c.s : 1 elle nage, 2 prise dans la glace, 4 apaisée ; c.f : de 0 à 1, elle cogne. */
import { renvoie, actif } from './betes.js';
const hyp = Math.hypot, { min, max, sin, cos, atan2, floor, random } = Math, ang = a => atan2(sin(a), cos(a));
export const VIE = 15, FIN = 4.5; // secondes de glace, et depuis quand elle craque
const cle = (b, i, j) => b + ',' + i + ',' + j;
export function caseDe(act, x, z, e = 0) { for (let b = 0; b < act.eau.length; b++) { const B = act.eau[b]; if (x > B.x0 - e && x < B.x0 + B.nx + e && z > B.z0 - e && z < B.z0 + B.nz + e) return [b, max(0, min(B.nx - 1, floor(x - B.x0))), max(0, min(B.nz - 1, floor(z - B.z0)))]; } return null; }
const ile = (B, i, j) => B.iles.some(q => q[0] === i && q[1] === j), glace = (S, b, i, j) => S.o.gl && S.o.gl[cle(b, i, j)] || 0;
export const porte = (act, S, b, i, j) => ile(act.eau[b], i, j) || !!glace(S, b, i, j);
/* l'eau libre arrête les pas (mais pas le regard) */
export function eauCols(act, S) {
  const out = []; act.eau.forEach((B, b) => { for (let j = 0; j < B.nz; j++) for (let i = 0; i < B.nx; i++) { if (porte(act, S, b, i, j)) continue; let n = i; while (n + 1 < B.nx && !porte(act, S, b, n + 1, j)) n++; out.push([B.x0 + i, B.z0 + j, B.x0 + n + 1, B.z0 + j + 1, 0]); i = n; } }); return out;
}
const bord = (B, x, z) => B.bords.reduce((a, q) => hyp(q[0] - x, q[1] - z) < hyp(a[0] - x, a[1] - z) ? q : a);
const surGlace = (s, i) => { const p = s.pose[i], q = p && caseDe(s.act, p.x, p.z); return q && !ile(s.act.eau[q[0]], q[1], q[2]) ? q : null; };
/* un ruban de glace de deux cases de large, dans la direction (fx, fz) */
function geler(s, x, z, fx, fz, long) {
  const S = s.S, G = S.o.gl = { ...S.o.gl }, t = Math.round((S.tl + VIE - 1.6 * (S.d.n || 0)) * 10) / 10; let n = 0;
  s.act.eau.forEach((B, b) => { for (let j = 0; j < B.nz; j++) for (let i = 0; i < B.nx; i++) { const dx = B.x0 + i + .5 - x, dz = B.z0 + j + .5 - z, a = dx * fx + dz * fz, l = Math.abs(dx * fz - dz * fx); if (a < -.6 || a > long || l > 1.05 || ile(B, i, j)) continue; G[cle(b, i, j)] = t; n++; } });
  if (!n) return; s.fx('gele'); for (const c of S.bt) if (c.k === 'no' && c.s === 1) { const q = caseDe(s.act, c.x, c.z); if (q && G[cle(...q)] === t) { c.s = 2; c.f = 0; c.g = cle(...q); G[c.g] = Math.round((S.tl + 8) * 10) / 10; s.fx('prise_g'); } }
}
/* la magie, près de l'eau */
export function magieEau(s, i, ch, st) {
  const S = s.S, p = s.pose[i], fx = -sin(p.ry), fz = -cos(p.ry); if (i) return geler(s, p.x, p.z, fx, fz, 4.2 + 3.6 * ch);
  const c = S.bt.find(c => c.k === 'no'); if (!c || c.s === 4) return; const dx = c.x - p.x, dz = c.z - p.z, d = hyp(dx, dz);
  if (st.k === 'prise' && c.s === 2) { if (d < 7 && (d < 1.5 || (dx * fx + dz * fz) / d > .6)) { S.d.p = min(1, (S.d.p || 0) + .34 + .4 * ch); S.o.gl = { ...S.o.gl, [c.g]: Math.max(S.o.gl[c.g] || 0, Math.round((S.tl + 5) * 10) / 10) }; s.fx('lueur'); if (S.d.p >= 1) { c.s = 4; c.t = 0; s.next(); } } return; }
  const B = s.act.eau[st.b ?? 0], k = 3.5 + 4 * ch; S.d.lu = [max(B.x0 + .5, min(B.x0 + B.nx - .5, p.x + fx * k)), max(B.z0 + .5, min(B.z0 + B.nz - .5, p.z + fz * k)), 6]; s.fx('lueur');
}
/* la glace qui cède, et qui tombe à l'eau revient au bord */
export function eauTick(s, dt, st) {
  const S = s.S, d = S.d, G = S.o.gl || {}; if (d.lu && (d.lu[2] -= dt) <= 0) d.lu = null;
  if (s.solo && s.ia !== undefined) compagnon(s, dt, st);
  let fini = 0; for (const k in G) if (G[k] <= S.tl) { delete G[k]; fini = 1; } if (fini) s.fx('fond');
  for (let i = 0; i < 2; i++) { const p = s.pose[i], q = p && caseDe(s.act, p.x, p.z, -.12); if (!q || porte(s.act, S, ...q) || S.pl[i].b) continue; const [x, z] = bord(s.act.eau[q[0]], p.x, p.z); renvoie(s, i, [x, z]); s.fx('plouf'); }
}
/* seul, Sacha gèle devant Camille, et la glace attend toujours l'ami */
function compagnon(s, dt, st) {
  const S = s.S, j = s.ia, h = 1 - j, p = s.pose[h], q = s.pose[j], G = S.o.gl || {}; if (!p || !q) return; const near = caseDe(s.act, q.x, q.z, 1.2); if (near) for (const k in G) { const [b, a, c] = k.split(',').map(Number), B = s.act.eau[b]; if (hyp(B.x0 + a + .5 - q.x, B.z0 + c + .5 - q.z) < 2.2 && G[k] < S.tl + 3) G[k] = Math.round((S.tl + 3.5) * 10) / 10; }
  s._ge = max(0, (s._ge || 0) - dt); if (!j || s._ge || S.pl[j].b) return; const fx = -sin(p.ry), fz = -cos(p.ry), jet = (x, z, u, v, l) => { s._ge = 2.4; const P = S.pl[j]; P.pw++; P.pc = .6; geler(s, x, z, u, v, l); };
  const a = caseDe(s.act, p.x + fx * 1.1, p.z + fz * 1.1), e = a && caseDe(s.act, p.x + fx * 2.2, p.z + fz * 2.2), v = a && glace(S, ...a), usee = r => !porte(s.act, S, ...r) || glace(S, ...r) && glace(S, ...r) < S.tl + 5; if (a && (usee(a) || e && usee(e))) return jet(p.x, p.z, fx, fz, 6.5);
  const ici = caseDe(s.act, p.x, p.z); if (ici && glace(S, ...ici) && glace(S, ...ici) < S.tl + 5) return jet(p.x, p.z, fx, fz, 5);
  if (S.dt > 3 && s.flow[h] && !s.dir(s.flow[h], q.x, q.z)) { const dx = p.x - q.x, dz = p.z - q.z, l = hyp(dx, dz) || 1; if (l < 14) jet(q.x, q.z, dx / l, dz / l, l); }
}
/* elle nage vers la lumière, ou vers les pas sur la glace ; longtemps sous les pieds de quelqu'un, elle cogne et la glace cède */
export function noyee(s, c, dt, st) {
  const S = s.S, d = S.d, B = s.act.eau[st.b ?? c.b ?? 1]; c.t += dt; if (c.s === 0) c.s = 1; if (c.s === 2) { if (!glace(S, ...c.g.split(',').map(Number))) { c.s = 1; c.f = 0; c._r = 1.2; s.fx('craque'); } return; }
  const V = c._v ||= [null, null]; let but = null, v = 1.0, proie = -1; for (let i = 0; i < 2; i++) { const p = s.pose[i], o = V[i]; if (!p) continue; const vit = o ? hyp(p.x - o[0], p.z - o[1]) / max(dt, .001) : 0; V[i] = [p.x, p.z, o ? o[2] + (min(vit, 5) - o[2]) * min(1, dt * 5) : 0]; if (c.s === 1 && actif(s, i) && surGlace(s, i)) { if (V[i][2] > .7) c._ou = [p.x, p.z, 3.2]; if (hyp(p.x - c.x, p.z - c.z) < .85) proie = i; } }
  if (c._ou && (c._ou[2] -= dt) <= 0) c._ou = null; if (c._r > 0) c._r -= dt;
  if (c.s === 4) { but = st.p ? [st.p[0], st.p[1]] : [B.x0 + B.nx / 2, B.z0 + 2]; v = .7; } else if (d.lu) { but = d.lu; v = 2.4; } else if (c._ou && !(c._r > 0) && !(s.talk && S.dt < 8)) { but = c._ou; v = 1.35 + .28 * (d.n || 0); }
  if (!but) { if (!c._w || hyp(c._w[0] - c.x, c._w[1] - c.z) < .5) c._w = [B.x0 + 1 + random() * (B.nx - 2), B.z0 + 1 + random() * (B.nz - 2)]; but = c._w; }
  const dx = but[0] - c.x, dz = but[1] - c.z, e = hyp(dx, dz); c.m = e > .25 ? 1 : 0; if (e > .12) { const t = ang(atan2(dx, dz) - c.a); c.a += t * min(1, dt * 3.5); const k = min(e, v * dt * (Math.abs(t) > 1.6 ? .35 : 1)); c.x = max(B.x0 + .5, min(B.x0 + B.nx - .5, c.x + dx / e * k)); c.z = max(B.z0 + .5, min(B.z0 + B.nz - .5, c.z + dz / e * k)); }
  const f0 = c.f || 0; c.f = max(0, min(1, f0 + (proie >= 0 && !d.lu ? dt / 1.9 : -dt * .9))); if (!f0 && c.f > 0) s.fx('toc'); if (c.f < 1) return; c.f = 0; c._r = 3.5; c._ou = null; const G = S.o.gl = { ...S.o.gl }, q = caseDe(s.act, c.x, c.z); if (q) for (let a = -1; a <= 1; a++) for (let b = -1; b <= 1; b++) delete G[cle(q[0], q[1] + a, q[2] + b)]; s.fx('craque');
}
export const BAINS = {
  /* traverser tous les deux : st.p, st.r l'autre rive */
  givre: { can: () => false, tick(s, dt, st) { const a = s.S.d.a = [0, 1].map(i => { const p = s.pose[i]; return p && p.z < st.z ? 1 : 0; }); if (a[0] && a[1]) s.next(); }, solo: () => null },
  /* les chaînes des bondes, sur les îlots : seule Camille peut les tirer */
  bondes: {
    start(s) { s.S.d.n = 0; }, can: (S, st, act, i, id) => !st.ids.includes(id) || (S.o[id] || 0) >= 1 ? false : i === (st.who ?? 0) ? true : 'Garde le passage gelé : {' + (st.who ?? 0) + '} s’en occupe',
    tick(s, dt, st) { const S = s.S; for (const id of st.ids) { const v = S.o[id] || 0; if (v >= 1) continue; const on = S.pl.some(p => p.h === id); if (on || v) S.o[id] = max(0, min(1, v + (on ? dt / 2.2 : -dt * .5))); if (S.o[id] >= 1) { S.d.n++; s.fx('bonde'); if (st.ids.every(k => S.o[k] >= 1)) return s.next(); } } },
    solo: (S, st, i, sim) => { const j = 1 - i; if (j !== (st.who ?? 0)) return null; const f = sim.flow[j], L = st.ids.filter(id => (S.o[id] || 0) < 1); return f && L.find(id => sim.dir(f, st.pied[id][0], st.pied[id][1])) || null; },
  },
  /* la prendre dans la glace, puis l'éclairer */
  prise: { can: () => false, tick(s, dt) { const S = s.S, c = S.bt.find(c => c.k === 'no'); if (c && c.s !== 2 && S.d.p) S.d.p = max(0, S.d.p - dt * .2); s._pr = max(0, (s._pr || 0) - dt); if (s.solo && s.ia === 0 && c && c.s === 2 && !s._pr) { s._pr = 1.3; const p = s.pose[0], S0 = S.pl[0]; p.ry = atan2(-(c.x - p.x), -(c.z - p.z)); S0.pw++; S0.pc = .8; const q = s.pose[0]; s.pose[0] = { ...q, x: c.x + sin(p.ry) * 3, z: c.z + cos(p.ry) * 3 }; magieEau(s, 0, .8, s.step); s.pose[0] = q; } }, solo: () => null },
};
