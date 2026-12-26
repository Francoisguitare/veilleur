/* Les hurleurs : on les entend de loin, ils apparaissent loin, ils courent, et il faut plusieurs coups pour en venir à bout.
   Tout tourne chez l'hôte ; S.hu est la petite liste que les deux écrans affichent.
   s : 0 on l'entend, on ne le voit pas · 1 il apparaît au loin et hurle · 2 il court · 3 il frappe · 4 projeté · 5 sonné · 6 il hurle de nouveau · 7 vaincu */
import { slide, los, surSol } from './logic.js';
const hyp = Math.hypot, { min, max, sin, cos, atan2 } = Math, ang = a => atan2(sin(a), cos(a));
export const HU = { loin: 5, cri: 2.3, vol: .95, sonne: 5.6, encore: 2.6, arme: .62, mort: 3.4, coup: 34, voir: 11, PV: 100 };
export const VIT = [0, 2.9, 3.1, 3.3, 3.45], TAILLE = [0, 1, 1.05, 1.1, 1.22];
export const touchable = c => c.s === 1 || c.s === 2 || c.s === 3 || c.s === 6;
export const vivant = c => c.s < 7;
const pres = (s, x, z) => min(...s.pose.filter(Boolean).map(p => hyp(p.x - x, p.z - z)));
/* le trajet à pied jusqu'au joueur le plus proche ; -1 : inaccessible */
function trajet(s, x, z) { const g = s.g, i = (x - g.x) / g.c | 0, j = (z - g.z) / g.c | 0; let b = 1e9; for (const f of s.flow) if (f) for (const [a, c] of [[0, 0], [1, 0], [-1, 0], [0, 1], [0, -1]]) { const u = i + a, v = j + c; if (u < 0 || v < 0 || u >= g.w || v >= g.h) continue; const k = f[v * g.w + u]; if (k >= 0) b = min(b, k * g.c); } return b > 1e8 ? -1 : b; }
/* parmi les endroits prévus, le plus loin de tout le monde */
function place(s, P) { let b = null, m = -1; for (const p of P) { const d = pres(s, p[0], p[1]), t = trajet(s, p[0], p[1]); if (t < 0) continue; const v = min(d, 30) + min(t, 40) * .25; if (v > m) { m = v; b = p; } } return b && { p: b, d: pres(s, b[0], b[1]) }; }
/* secours : aucun endroit prévu ne convient depuis un moment → la case accessible la plus éloignée */
function secours(s) { const g = s.g, f = s.flow[0] || s.flow[1]; let b = null, m = 0; if (f) for (let j = 1; j < g.h - 1; j += 2) for (let i = 1; i < g.w - 1; i += 2) { const k = f[j * g.w + i]; if (k < 0 || k * g.c > 45) continue; const x = g.x + (i + .5) * g.c, z = g.z + (j + .5) * g.c, d = pres(s, x, z); if (d > m) { m = d; b = [x, z]; } } return b && { p: b, d: HU.voir }; }
/* reste : après une chute, un monstre vaincu ne revient pas, et un monstre blessé revient presque aussi blessé */
export function annonce(s, L, st) { for (const h of L) if (s.reste.get(h) !== 0) s.hq.push({ h, t: h.after || 0, st, z: 0 }); }
export function touche(s, c, i, n) { // n coups d'un seul élan
  const deja = c.s === 4 || c.s === 5 && c.t < 1; if (!touchable(c) && !(n > 1 && deja && !c.f)) return false; c.by = i; c.pv = max(0, c.pv - (deja ? n - 1 : n)); if (deja) { if (!c.pv) { finir(s, c, i); if (c.s === 5) { c.s = 7; c.t = 0; s.fx('vaincu'); } } return true; } if (!c.pv) finir(s, c, i); lancer(s, c, s.pose[i]); return true;
}
function finir(s, c, i) { c.f = 1; c.by = i; }
/* projeté le plus loin possible, dans la direction du coup, sans traverser un mur */
export function lancer(s, c, p) {
  const cols = s.cols(), a0 = p ? atan2(c.x - p.x, c.z - p.z) : c.a + Math.PI; let best = [c.x, c.z], bs = -1;
  for (const da of [0, .15, -.15, .32, -.32, .5, -.5, .72, -.72, 1, -1, 1.3, -1.3]) { const dx = sin(a0 + da), dz = cos(a0 + da); let d = 0, x = c.x, z = c.z; for (; d < 15; d += .25) { const u = c.x + dx * (d + .25), v = c.z + dz * (d + .25), q = surSol(s.B.sols, u, v); if (q[0] !== u || q[1] !== v) break; const r = slide(cols, u, v, .36); if (hyp(r[0] - u, r[1] - v) > .001) break; x = u; z = v; } const loin = s.pose.filter(Boolean).reduce((m, q) => min(m, hyp(q.x - x, q.z - z)), 99), v = d * cos(da * .55) + min(loin, 10) * .5; if (v > bs) { bs = v; best = [x, z]; } }
  c.s = 4; c.t = 0; c.o = [c.x, c.z]; c.v = best; c.d = hyp(best[0] - c.x, best[1] - c.z); c.n = (c.n || 0) + 1; c.a = p ? atan2(p.x - c.x, p.z - c.z) : c.a;
}
export function blesse(s, i, n, c) { const P = s.S.pl[i]; P.hp = max(0, (P.hp ?? HU.PV) - n); P.hm = 0; P.hi = [(P.hi ? P.hi[0] : 0) + 1, c.x, c.z]; if (P.hp <= 0 && !s.S.mt) { s.S.mt = .01; s.S.mi = i; for (const q of s.S.pl) q.h = null; s.fx('mort'); } }
/* le point de reprise : tout ce qui était vrai au début de l'étape */
export function jalon(s) { s.jal = { st: s.S.st, o: { ...s.S.o }, it: s.S.pl.map(p => p.it), pose: s.pose.map(p => p && [p.x, p.z, p.ry]), nm: s.S.nm.slice(), hu: s.S.hu.filter(vivant).map(c => c.src).concat(s.hq.map(q => q.h)) }; }
export function reprendre(s, garde) {
  const S = s.S, J = s.jal, d = S.d; S.cr = []; s.q = []; S.hu = []; s.hq = []; if (!garde) S.o = { ...J.o }; S.nm = J.nm.slice(); s.morts = (s.morts || 0) + 1; const calme = s.morts;
  S.pl.forEach((p, i) => { p.hp = HU.PV; p.hm = 0; p.c = 0; p.h = null; p.it = garde ? p.it : J.it[i]; p.fl = 0; p.cd = 0; const q = J.pose[i]; if (q) { p.tp = [(p.tp ? p.tp[0] : 0) + 1, q[0], q[1], 1]; s.pose[i] = { ...s.pose[i], x: q[0], z: q[1] }; } });
  s.flow = [null, null]; s.ft = 0; s.enter(J.st, 1); if (garde) S.d = d; annonce(s, J.hu, J.st); for (const q of s.hq) q.t = max(q.t, 1.5); s.morts = calme;
}
export function tick(s, dt) {
  const S = s.S; for (const P of S.pl) { P.hp ??= HU.PV; P.hm = (P.hm || 0) + dt; if (P.hp > 0 && P.hp < HU.PV && P.hm > 6) P.hp = min(HU.PV, P.hp + (S.hu.some(vivant) ? 1.4 : 9) * dt); }
  if (!s.hq.length && !S.hu.length) return; s.hc = (s.hc || 0) + dt;
  if (!s.flow[0] && !s.flow[1]) return;
  // ceux qui attendent leur tour : jamais pendant qu'on raconte quelque chose d'important (25 s au plus)
  for (const q of s.hq) { if (s.talk && q.z < 25) { q.z += dt; continue; } q.t -= dt; }
  for (const q of s.hq.filter(q => q.t <= 0)) { const h = q.h, w = (q.k = (q.k || 0) + 1) > 12 ? secours(s) : place(s, h.p); if (!w || w.d < HU.voir) { q.t = 1; continue; } q.ok = 1; const pv = min(h.pv, s.reste.has(h) ? s.reste.get(h) + 1 : h.pv); S.hu.push({ id: s.cid++, m: h.m || 0, nv: h.nv || 1, x: w.p[0], z: w.p[1], a: 0, s: 0, t: 0, pv, pm: h.pv, src: h }); }
  s.hq = s.hq.filter(q => !q.ok); const cols = S.hu.length ? s.cols() : null, talk = ['call', 'choice', 'confess'].includes(s.step.k);
  for (const c of S.hu) {
    c.t += dt; if (c.s === 7) continue;
    let b = -1, bd = 1e9; for (let i = 0; i < 2; i++) { const p = s.pose[i]; if (!p || S.pl[i].b) continue; const f = s.flow[i] && s.dir(s.flow[i], c.x, c.z), d = (f ? f[2] : 60 + hyp(p.x - c.x, p.z - c.z)) + (S.pl[i].c ? 4 : 0) - (c.h === i ? 1.5 : 0); if (d < bd) { bd = d; b = i; } } if (b < 0) b = 0; const p = s.pose[b], d = hyp(p.x - c.x, p.z - c.z), vers = atan2(p.x - c.x, p.z - c.z), tourne = k => { c.a += ang(vers - c.a) * min(1, dt * k); };
    if (c.s === 0) { c.a = vers; if (c.t > HU.loin) { const w = place(s, c.src.p); if (pres(s, c.x, c.z) >= HU.voir - 2) { c.s = 1; c.t = 0; } else if (w && w.d >= HU.voir) { [c.x, c.z] = w.p; c.t = HU.loin - 2.4; } } }
    else if (c.s === 1) { tourne(6); if (c.t > HU.cri) { c.s = 2; c.t = 0; } }
    else if (c.s === 2) {
      if (talk) continue; if (d < 1.45 && los(cols, c.x, c.z, p.x, p.z)) { c.s = 3; c.t = 0; c.h = b; continue; } c.h = b;
      const v0 = d < 2.2 && los(cols, c.x, c.z, p.x, p.z) ? [sin(vers), cos(vers)] : s.flow[b] && s.dir(s.flow[b], c.x, c.z); if (!v0) continue; let [vx, vz] = v0; for (const o of S.hu) if (o !== c && o.s > 0 && o.s < 7) { const ox = c.x - o.x, oz = c.z - o.z, l = hyp(ox, oz); if (l < 1.5 && l > .01) { vx += ox / l * (1.5 - l); vz += oz / l * (1.5 - l); } }
      const l = hyp(vx, vz) || 1, sp = VIT[c.nv] * min(1, .25 + c.t * .8) * (d < 4 ? .84 : 1); c.vx = (c.vx || 0) + (vx / l - (c.vx || 0)) * min(1, dt * 7); c.vz = (c.vz || 0) + (vz / l - (c.vz || 0)) * min(1, dt * 7); [c.x, c.z] = slide(cols, c.x + c.vx * sp * dt, c.z + c.vz * sp * dt, .27); c.a += ang(atan2(c.vx, c.vz) - c.a) * min(1, dt * 9);
    } else if (c.s === 3) { tourne(9); if (c.t > HU.arme) { const q = s.pose[c.h], dd = hyp(q.x - c.x, q.z - c.z); if (dd < 2.1 && !S.mt) { blesse(s, c.h, HU.coup, c); c.by = null; lancer(s, c, q); c.r = 1; } else { c.s = 2; c.t = .5; } } }
    else if (c.s === 4) { const k = min(1, c.t / HU.vol), e = 1 - (1 - k) ** 2.2; c.x = c.o[0] + (c.v[0] - c.o[0]) * e; c.z = c.o[1] + (c.v[1] - c.o[1]) * e; if (k >= 1) { c.t = 0; c.vx = c.vz = 0; if (c.f) { c.s = 7; s.fx('vaincu'); } else c.s = 5; } }
    else if (c.s === 5) { if (c.t > HU.sonne) { c.s = 6; c.t = 0; c.r = 0; } }
    else if (c.s === 6) { tourne(4); if (c.t > HU.encore) { c.s = 2; c.t = 0; } }
  }
  for (const c of S.hu) s.reste.set(c.src, c.pv); S.hu = S.hu.filter(c => c.s !== 7 || c.t < HU.mort);
}
/* ce que l'autre ordinateur a besoin de savoir */
export const maigre = c => ({ id: c.id, m: c.m, nv: c.nv, x: c.x, z: c.z, a: c.a, s: c.s, t: c.t, pv: c.pv, pm: c.pm, d: c.d || 0, n: c.n || 0, by: c.by });
