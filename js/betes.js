/* Les peurs des enfants : des créatures qui vivent dans le lieu, chacune avec sa règle. Tout tourne chez l'hôte.
   S.bt = [{ id, k, x, z, a, s, … }] ; ce qui commence par « _ » reste chez l'hôte.
   mq : le mannequin n'avance que si personne ne le regarde · vl : la Veilleuse, une lanterne à la place de la tête, renvoie qui entre dans sa lumière */
import { slide, los } from './logic.js';
import { centre } from './manege.js';
import { maitre } from './epoques.js';
import { noyee } from './bains.js';
import { ecouteur } from './echo.js';
import { loup } from './ombre.js';
import { flou } from './flou.js';
import { maree } from './maree.js';
const hyp = Math.hypot, { min, max, sin, cos, atan2, PI, random } = Math, ang = a => atan2(sin(a), cos(a));
export const VL = { long: 9.5, demi: .40, pas: 1.3 }; // la lumière de la Veilleuse : portée, demi-ouverture (radians), vitesse
let _c = null; const cols = s => _c || (_c = s.cols()); // une seule fois par image
export const actif = (s, i) => s.pose[i] && !s.S.pl[i].b && !(s.solo && i === s.ia);
/* un joueur renvoyé en arrière, sans blessure : un voile noir, et il repart de là */
export function renvoie(s, i, p, k) { const P = s.S.pl[i]; P.tp = [(P.tp ? P.tp[0] : 0) + 1, p[0] + (i ? .5 : -.5), p[1], k || 3]; P.h = null; P.vu = 0; s.pose[i] = { ...s.pose[i], x: P.tp[1], z: P.tp[2] }; }
export const depart = (s, st) => st.back || s.act.start[0].slice(0, 2);
/* quelqu'un a-t-il cet endroit sous les yeux ? */
export function regarde(s, i, x, z, demi = .87, m = 22) {
  const p = s.pose[i], P = s.S.pl[i]; if (!p || P.h && s.act.objs[P.h] && s.act.objs[P.h].cache) return false; const dx = x - p.x, dz = z - p.z, d = hyp(dx, dz); if (d > m) return false; if (s.S.nt && !(s.S.tl - ((s.ecl ||= [-9, -9])[i]) < 1.1 && d < 8)) return false; // dans le noir, seul un éclat de magie montre quelque chose
  if (d > .3 && (-sin(p.ry) * dx - cos(p.ry) * dz) / d < cos(demi + min(.5, .3 / d))) return false; return los(cols(s), p.x, p.z, x, z);
}
/* le joueur le plus proche à pied → [numéro, distance à pied] */
function proie(s, c, veut) { let b = -1, m = 1e9; for (let i = 0; i < 2; i++) { if (!actif(s, i)) continue; const p = s.pose[i], f = s.flow[i] && s.dir(s.flow[i], c.x, c.z), d = (f ? f[2] : 50 + hyp(p.x - c.x, p.z - c.z)) - (veut === i ? 6 : 0); if (d < m) { m = d; b = i; } } return [b, m]; }
function vers(s, c, b, sp, dt, r = .24) { const p = s.pose[b], d = hyp(p.x - c.x, p.z - c.z), v = d < 1.6 && los(cols(s), c.x, c.z, p.x, p.z) ? [(p.x - c.x) / d, (p.z - c.z) / d] : s.flow[b] && s.dir(s.flow[b], c.x, c.z); if (!v) return; let [vx, vz] = v; for (const o of s.S.bt) if (o !== c && o.k === c.k) { const ox = c.x - o.x, oz = c.z - o.z, l = hyp(ox, oz); if (l < 1.1 && l > .01) { vx += ox / l * (1.1 - l); vz += oz / l * (1.1 - l); } } [c.x, c.z] = slide(cols(s), c.x + vx * sp * dt, c.z + vz * sp * dt, r); c.a += ang(atan2(vx, vz) - c.a) * min(1, dt * 7); }

const REGLES = {
  ma: (s, c, dt, st) => maitre(s, c, dt, st),
  no: (s, c, dt, st) => noyee(s, c, dt, st),
  ec: (s, c, dt, st) => ecouteur(s, c, dt, st),
  lo: (s, c, dt, st) => loup(s, c, dt, st),
  fl: (s, c, dt, st) => flou(s, c, dt, st),
  mr: (s, c, dt, st) => maree(s, c, dt, st),
  /* la poupée : c : sa pièce ; elle ne se déplace que lorsqu'on tourne une pièce (manege.js) ; s : 0 endormie, 1 debout, 2 couchée ; m : elle marche */
  po(s, c, dt, st) {
    c.m = c._w ? 1 : 0; if (c._w) { const dx = c._w[0] - c.x, dz = c._w[1] - c.z, d = hyp(dx, dz); if (d < .06) { [c.x, c.z] = c._w; c._w = null; } else { const v = min(d, 1.5 * dt); c.x += dx / d * v; c.z += dz / d * v; c.a += ang(atan2(dx, dz) - c.a) * min(1, dt * 6); } }
    if (c.s === 2 && !c._w) c.a += ang(PI - c.a) * min(1, dt * 3); if (c.s !== 1) return; for (let i = 0; i < 2; i++) { const p = s.pose[i]; if (!p || s.S.pl[i].b || hyp(p.x - c.x, p.z - c.z) > .85) continue; renvoie(s, i, depart(s, st)); s.fx('frole'); if (st.pc) { c.c = st.pc.slice(); c.av = null; [c.x, c.z] = centre(s.act.lab, ...c.c); c._w = null; } }
  },
  /* s : 0 endormi, 1 éveillé, 2 pris sur un socle ; m : il bouge ; p : sa pose ; q : il passe sur un socle libre */
  mq(s, c, dt, st) {
    if (c.s !== 1) return; const vu = [0, 1].some(i => !(s.solo && i === s.ia) && regarde(s, i, c.x, c.z)); c._v = vu ? 0 : (c._v || 0) + dt; if (c._v < .16 || s.talk && s.S.dt < 20 && !c._r) { c.m = 0; return; } c._r = 1;
    if (!c.m) { c.m = 1; c.p = (c.p + 1 + (random() * 5 | 0)) % 6; } const [b] = proie(s, c, st.k === 'garde' ? s.S.pl.findIndex(p => p.h === st.o) : -1); if (b < 0) return; const p = s.pose[b], d = hyp(p.x - c.x, p.z - c.z);
    if (d < .92 && los(cols(s), c.x, c.z, p.x, p.z)) { c._t = (c._t || 0) + dt; c.a = atan2(p.x - c.x, p.z - c.z); if (c._t > .32) { renvoie(s, b, depart(s, st)); s.fx('frole'); [c.x, c.z] = c._o; c._t = 0; c._v = -1.2; c.m = 0; } return; }
    c._t = 0; vers(s, c, b, (c._vt || 1.75) * (c.q ? .42 : 1), dt);
  },
  /* ronde sur c._c (points) ; s : 0 ronde, 1 elle va voir une sonnette, 2 elle regarde la porte, 3 elle vient d'attraper quelqu'un ; r : rouge (alarmée) ; h : tête tournée */
  vl(s, c, dt, st) {
    const S = s.S, C = c._c, R = c.r ? 1.25 : 1; c.t += dt; if (c.s === 6) { c.h *= .97; return; } if (c.s === 4) return; if (s.talk && S.dt < 14 && !c._r) return; c._r = 1;
    const va = (x, z, v) => { const dx = x - c.x, dz = z - c.z, d = hyp(dx, dz); if (d < .12) return true; const e = ang(atan2(dx, dz) - c.a), t = min(abs1(e), dt * 1.9) * Math.sign(e); c.a += t; if (abs1(e) < .55) { const k = min(d, v * dt * cos(e)); c.x += dx / d * k; c.z += dz / d * k; } return false; };
    if (c.s === 5) { c.h += (0 - c.h) * min(1, dt * 3); if (!c._b) { if (va(st.p[0], st.p[1], VL.pas * 1.2) || c.t > 14) { c._b = 1; } return; } const P = [0, 1].filter(i => s.pose[i]), x = P.reduce((n, i) => n + s.pose[i].x, 0) / P.length, z = P.reduce((n, i) => n + s.pose[i].z, 0) / P.length, e = ang(atan2(x - c.x, z - c.z) - c.a); c.a += Math.sign(e) * min(abs1(e), dt * 1.6); return; }
    if (c.s === 1) { if (!c._w.length) { c.s = 2; c.t = 0; } else if (va(...c._w[0], VL.pas * 1.45 * R)) c._w.shift(); }
    else if (c.s === 2) { const e = ang(c._f - c.a); c.a += Math.sign(e) * min(abs1(e), dt * 2.2); c.h += (0 - c.h) * min(1, dt * 3); if (c.t > 7.5) { c.s = 0; c._w = null; proche(c); } }
    else if (c.s === 3) { if (c.t > 2.2) c.s = 0; }
    else if (c._p > 0) { c._p -= dt; c.h = sin((1.9 - c._p) * 3.3) * .85; } else { c.h += (0 - c.h) * min(1, dt * 4); if (va(...C[c._i], VL.pas * R)) { c._i = (c._i + 1) % C.length; if (c._i % (c._n || 1) === 0) c._p = 1.9; } }
    // ce que touche sa lumière
    for (let i = 0; i < 2; i++) { const P = S.pl[i], p = s.pose[i]; if (!actif(s, i)) continue; const dx = p.x - c.x, dz = p.z - c.z, d = hyp(dx, dz), cache = P.h && s.act.objs[P.h] && s.act.objs[P.h].cache, dans = c.s !== 3 && !cache && d < VL.long && (abs1(ang(atan2(dx, dz) - c.a - c.h)) < VL.demi || d < .8) && los(cols(s), c.x, c.z, p.x, p.z);
      if (!dans) continue; P._vl = S.tl; P.vu = (P.vu || 0) + dt * (d < 4 ? 1.35 : .7) * (i === s.loin ? .85 : 1); if (P.vu >= 1) { renvoie(s, i, depart(s, st)); c.s = 3; c.t = 0; s.fx('allume'); } }
  },
};
const abs1 = Math.abs, proche = c => { let m = 1e9; c._c.forEach((q, i) => { const d = hyp(q[0] - c.x, q[1] - c.z); if (d < m) { m = d; c._i = i; } }); };
/* une sonnette : la Veilleuse la plus proche va voir. st.appel[id] = [points du trajet le long de la ronde, l'angle où elle s'arrête] */
export function appelle(s, id, but, face) {
  const L = s.S.bt.filter(c => c.k === 'vl' && c.s < 2); if (!L.length) return; const c = L.reduce((a, b) => hyp(a.x - but[0], a.z - but[1]) < hyp(b.x - but[0], b.z - but[1]) ? a : b), C = c._c, n = C.length;
  // le plus court chemin par les coins de la ronde
  const lon = (a, b) => hyp(a[0] - b[0], a[1] - b[1]), droit = (a, b) => los(s.cols(), a[0], a[1], b[0], b[1]); let best = null, m = 1e9; const ici = [c.x, c.z];
  if (droit(ici, but)) { best = [but]; m = lon(ici, but); } else for (let i = 0; i < n; i++) if (droit(ici, C[i])) for (const k of [1, -1]) { const W = [C[i]]; let L = lon(ici, C[i]), j = i; for (let e = 0; e <= n; e++) { if (droit(C[j], but)) { W.push(but); L += lon(C[j], but); break; } const q = (j + k + n) % n; L += lon(C[j], C[q]); j = q; W.push(C[j]); if (e === n) L = 1e9; } if (L < m) { m = L; best = W; } }
  if (!best) return; c.s = 1; c.t = 0; c._w = best.map(p => p.slice()); c._f = face;
}
export function ajoute(s, L) { for (const b of L) { const c = { id: s.cid++, k: b.k, x: b.p ? b.p[0] : 0, z: b.p ? b.p[1] : 0, a: b.a || 0, s: b.s ?? 1, t: 0 }; c._o = b.p; if (b.vt) c._vt = b.vt; if (c.k === 'mq') { c.p = b.i ?? s.S.bt.length % 6; c.m = 0; c.q = 0; c.v = b.v || 0; } if (c.k === 'po') { c.c = b.c.slice(); [c.x, c.z] = centre(s.act.lab, ...b.c); c._o = [c.x, c.z]; } if (c.k === 'no') { c.s = 1; c.f = 0; c.b = b.b; } if (c.k === 'ma' || c.k === 'ec') { c._c = b.c; c._i = 1; [c.x, c.z] = b.c[0]; c.m = 0; c.l = c.nl = null; } if (c.k === 'fl') { c.p = b.i || 0; c.h = 0; c.m = 0; c.g = 0; } if (c.k === 'lo') { c.w = 1; c.v = 0; c.b = -1; c.m = 0; } if (c.k === 'vl') { c.s = 0; if (b.cl) c.cl = 1; c.h = 0; c.r = b.r || 0; c._c = b.c; c._i = b.i || 0; c._n = b.n || 1; c._p = 0; } s.S.bt.push(c); } }
export function tick(s, dt) {
  const S = s.S, st = s.step; _c = null; if (!st) return; if (st.nuit) { const [T, D] = st.nuit, u = S.dt % T; S.nt = S.dt > T - D && u > T - D ? 1 : 0; } else S.nt = 0;
  if (!S.bt.length || S.mt) return; for (const P of S.pl) P.vu = max(0, (P.vu || 0) - (S.tl - (P._vl ?? -9) > .1 ? dt * .7 : 0)); for (const c of S.bt) REGLES[c.k](s, c, dt, st); if (s.S === S) _c = null;
}
/* pour repartir d'un point de reprise */
export const garde = s => s.S.bt.map(c => c.k === 'po' ? { ...c, _w: null } : c.k === 'no' ? { ...c, s: 1, f: 0, _w: null, _ou: null } : c.k === 'fl' ? { ...c, _f: null, _t: null } : c.k === 'lo' ? { ...c, s: c.s === 3 ? 1 : c.s, b: -1, m: 0, cri: undefined } : c.k === 'ec' ? { ...c, _f: null, s: 1, x: c._c[0][0], z: c._c[0][1], _i: 1 } : c.k === 'ma' ? { ...c, _f: null, x: c._c[0][0], z: c._c[0][1], _i: 1 } : ({ ...c, x: c._o && c.s === 1 ? c._o[0] : c.x, z: c._o && c.s === 1 ? c._o[1] : c.z }));
