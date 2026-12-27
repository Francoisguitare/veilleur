/* « La bibliothèque » : dans le noir, on ne voit que ce qu'on entend (image : onde.js). Chaque bruit dessine les lieux un instant ; l'Écouteur, aveugle, va vers le bruit.
   bt « ec », c.s : 1 il fait sa ronde, 2 il va vers un bruit (c.o), 3 il écoute sur place, 4 il est assis, on lui lit une histoire.
   Marcher s'entend de près, courir de loin ; le diapason de Sacha s'entend partout (et montre tout) ; la lanterne de Camille ne fait aucun bruit (S.d.lc secondes) mais n'éclaire que tout près. */
import { renvoie, actif } from './betes.js';
const hyp = Math.hypot, { min, max, sin, cos, atan2 } = Math, ang = a => atan2(sin(a), cos(a));
export const PAS = 1.7, COURSE = 6.5, PAGE = 5.6; // d'où il entend marcher, courir ; durée d'une page lue
export function bruit(s, x, z, r) { for (const c of s.S.bt) if (c.k === 'ec' && c.s < 4 && hyp(c.x - x, c.z - z) < r) { if (c.s === 1 && !c.g) s.fx('oreille'); c.g = 0; c.s = 2; c.o = [x, z]; c.t = 0; c._f = null; } }
export function magieEcho(s, i, ch) { const p = s.pose[i]; if (i) bruit(s, p.x, p.z, 40); else s.S.d.lc = 3 + 2.5 * ch; }
export function echoTick(s, dt, st) {
  const S = s.S, V = s._ev ||= [null, null]; if (S.d.lc) S.d.lc = max(0, S.d.lc - dt); if (!st.echo) return; S.nt = 1;
  for (let i = 0; i < 2; i++) { const p = s.pose[i], o = V[i]; if (!p) continue; const v = o && dt > 0 ? min(6, hyp(p.x - o[0], p.z - o[1]) / dt) : 0; V[i] = [p.x, p.z, o ? o[2] + (v - o[2]) * min(1, dt * 6) : 0]; if (!actif(s, i) || S.dt < 2) continue; const w = V[i][2]; if (w > 3.3) bruit(s, p.x, p.z, COURSE); else if (w > .9) bruit(s, p.x, p.z, PAS); }
  if (s.solo && s.ia === 1 && (st.k === 'livres') && (s._pi = (s._pi ?? 6) - dt) <= 0) { s._pi = 13; const P = S.pl[1]; P.pw++; P.pc = .6; magieEcho(s, 1, .6); }
}
export function ecouteur(s, c, dt, st) {
  const S = s.S; c.t += dt; if (st.k === 'lecture') { if (c.s !== 4) { c.s = 4; c.t = 0; c._f = null; } } else if (s.talk && S.dt < 7) { c.m = 0; return; }
  let but, v = .95; if (c.s === 4) { but = st.p; v = (S.d.n || S.d.p) ? 1.5 : .0; } else if (c.s === 2) { but = c.o; v = 1.95; } else if (c.s === 3) { c.m = 0; if (c.t > 3.2) { c.s = 1; c._f = null; } but = null; } else but = st.garde || c._c[c._i];
  if (but) { const dx = but[0] - c.x, dz = but[1] - c.z, e = hyp(dx, dz); c.m = e > .15 && v ? 1 : 0; if (e < (c.s === 2 ? .45 : .2)) { if (c.s === 2) { c.s = 3; c.t = 0; } else if (c.s === 1 && st.garde) { c.m = 0; c.a += ang(0 - c.a) * min(1, dt * 2.5); } else if (c.s === 1) { c._i = (c._i + 1) % c._c.length; c._f = null; } else { c.a += ang((st.a || 0) - c.a) * min(1, dt * 2.5); c.m = 0; } }
    else if (v) { if (!c._f) c._f = s.field(but[0], but[1]); const D = e < .7 ? [dx / e, dz / e] : s.dir(c._f, c.x, c.z) || [dx / e, dz / e], k = min(e, v * dt), t = ang(atan2(D[0], D[1]) - c.a); c.a += t * min(1, dt * 5); if (Math.abs(t) < 1.5) { c.x += D[0] * k; c.z += D[1] * k; } if (c.s === 2 && c.t > 14) { c.s = 3; c.t = 0; } } }
  if (c.s === 4) return; for (let i = 0; i < 2; i++) { const p = s.pose[i]; if (!actif(s, i) || !p || hyp(p.x - c.x, p.z - c.z) > .78) continue; if (S.d.q === i + 1) { S.d.q = 0; S.o[st.cle] = 0; } renvoie(s, i, st.back); s.fx('chut'); c.s = 1; c._f = null; }
}
export const ECHOS = {
  livres: {
    can: (S, st, act, i, id) => st.ids.includes(id) && !S.o[id], tap(s, i, id, v, st) { s.S.o[id] = 8; s.fx('take'); if (st.ids.every(k => s.S.o[k])) s.next(); },
    solo: (S, st, i, sim) => { const p = sim.pose[i], L = st.ids.filter(k => !S.o[k]); return S.dt < 20 || L.length < 2 ? null : L.sort((a, b) => hyp(sim.act.objs[b].p[0] - p.x, sim.act.objs[b].p[2] - p.z) - hyp(sim.act.objs[a].p[0] - p.x, sim.act.objs[a].p[2] - p.z))[0]; },
  },
  /* il garde la clé : l'un fait sonner une pendule au loin, l'autre prend la clé, qui tinte à chaque pas, et va ouvrir l'armoire */
  appat: {
    start(s, st) { s.S.d.q = 0; s.S.d.r = {}; for (const p of st.pend) s.S.o[p] = 0; },
    can(S, st, act, i, id) { const c = S.bt.find(c => c.k === 'ec'), k = act.objs[st.cle].p; if (st.pend.includes(id)) return S.o[id] > 0 ? false : S.d.r[id] > 0 ? 'Elle vient de sonner. Laisse-la souffler' : true; if (id === st.cle) return S.d.q || S.o[st.arm] ? false : c && hyp(c.x - k[0], c.z - k[2]) < 3.2 ? 'Il garde la clé. {' + (1 - i) + '} peut l’attirer ailleurs' : true; if (id === st.arm) return S.o[st.arm] ? false : S.d.q === i + 1 ? true : 'Fermée. Il garde la clé près de lui'; return id === st.fin && !!S.o[st.arm] && !S.o[id]; },
    tap(s, i, id, v, st) { const S = s.S, p = s.pose[i]; if (st.pend.includes(id)) { S.o[id] = 10; S.d.t = 0; s.fx('pend'); } else if (id === st.cle) { S.d.q = i + 1; S.o[id] = 8; s.fx('take'); bruit(s, p.x, p.z, 6); } else if (id === st.arm) { S.o[id] = 1; S.d.q = 0; s.fx('armoire'); bruit(s, p.x, p.z, 40); } else { S.o[id] = 8; s.fx('take'); s.next(); } },
    tick(s, dt, st) { const S = s.S, d = S.d; for (const p of st.pend) { if (d.r[p] > 0) d.r[p] = max(0, d.r[p] - dt); if (S.o[p] > 0) { const o = s.act.objs[p].p; bruit(s, o[0] + (p === st.pend[1] ? 0 : o[0] > 0 ? -.9 : .9), o[2] + (p === st.pend[1] ? -.9 : 0), 60); d.t += dt; if (d.t > 1.15) { d.t = 0; if (!--S.o[p]) d.r[p] = 5; } } } if (d.q && s._ev && s._ev[d.q - 1] && s._ev[d.q - 1][2] > .9 && !st.pend.some(p => S.o[p] > 0)) { const p = s.pose[d.q - 1]; bruit(s, p.x, p.z, 9); } },
    solo: (S, st, i, sim) => { const h = sim.pose[i], k = sim.act.objs[st.cle].p; if (S.o[st.arm]) return { p: [2, -6.3], r: .8 }; const p = st.pend[0]; if ((S.d.q === i + 1 || hyp(h.x - k[0], h.z - k[2]) < 11) && !st.pend.some(x => S.o[x] > 0) && !(S.d.r[p] > 0)) return p; const o = sim.act.objs[p].p; return S.o[p] > 0 ? { p: [6.4, -9.8], r: .8 } : { p: [o[0] - 1.6, o[2]], r: .8 }; },
  },
  /* chacun sa page : on lit à voix haute, il vient, et il s'assied */
  lecture: {
    start(s) { s.S.d.n = 0; s.S.d.p = 0; }, can: (S, st, act, i, id) => id !== st.ids[i] ? false : (S.d.n || 0) % 2 === i ? true : 'C’est à {' + (1 - i) + '} de lire la suite',
    tick(s, dt, st) { const d = s.S.d, i = d.n % 2, on = s.S.pl[i].h === st.ids[i]; st.ids.forEach((id, k) => { s.S.o[id] = s.S.pl[k].h === id ? 1 : 0; }); if (!on && !(d.p > 0)) return; if (on) d.p = min(1, d.p + dt / PAGE); if (d.p >= 1) { d.n++; d.p = 0; s.fx('page'); if (d.n >= st.n) s.next(); } },
    solo: (S, st, i) => (S.d.n || 0) % 2 !== i ? st.ids[1 - i] : { p: [1 - i ? 1.2 : -1.2, st.p[1] + 3.4], r: .8 },
  },
};
