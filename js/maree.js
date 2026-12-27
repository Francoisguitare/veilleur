/* « La marée » : une eau noire qui avance dans les couloirs, et deux enfants qui courent devant (image : vague.js).
   bt « mr » : c.z le front de l'eau (elle avance vers les z négatifs), c.s : 1 elle court, 2 retenue derrière la vanne, 3 on l'attend, 4 apaisée ; c.w secondes de répit.
   Elle accélère quand on s'éloigne l'un de l'autre : la peur de Jeanne, c'est qu'on la laisse derrière.
   act.maree = { F : les carrefours { z0, z1, xs, l, see } (see : celui qui voit la bonne route), mur : la vanne } ; S.o.v[n] : la route ouverte du carrefour n, tirée au sort à chaque essai. */
import { actif, renvoie } from './betes.js';
const hyp = Math.hypot, { min, max, sin, cos, abs, sign, floor, random } = Math;
const eau = S => S.bt.find(c => c.k === 'mr'), ici = (s, i) => s.pose[i] && !(s.solo && i === s.ia);
export const LOIN = 6.5; // au-delà, on n'est plus ensemble
/* les routes barrées */
export function mareeCols(act, S) { const o = [], v = S.o.v; if (v) act.maree.F.forEach((f, n) => f.xs.forEach((x, b) => { if (b !== v[n]) o.push([x - f.l / 2, f.z1 + .1, x + f.l / 2, f.z1 + 1.5, 1]); })); return o; }
const tire = s => { const o = s.S.o.v; s.S.o.v = s.act.maree.F.map((f, n) => { let b = floor(random() * f.xs.length); if (o && random() < .5 && b === o[n]) b = (b + 1) % f.xs.length; return b; }); };
/* rattrapés : on reprend ensemble au début de la course */
function reprend(s, c, st) { s.fx('submerge'); for (let i = 0; i < 2; i++) { const p = s.pose[i], b = st.k === 'relais' ? [(p && p.x < 0 || !p && i ? -1 : 1) * 2, st.back[1]] : st.back; renvoie(s, i, b, 1); } c.z = st.m0; c.w = 2.6; s.S.d.cap = {}; if (st.k === 'fuite') tire(s); if (st.k === 'relais') st.rel.forEach(([g, l]) => { s.S.o[g] = s.S.o[l] = 0; }); }
export function maree(s, c, dt, st) {
  const S = s.S; c.t += dt; if (c.s === 2 || c.s === 4 || c.s === 0) return; if (c.w > 0) { c.w -= dt; return; } if (s.talk && S.dt < 4) return;
  const P = [0, 1].filter(i => ici(s, i)).map(i => s.pose[i]); if (!P.length) return; const der = max(...P.map(p => p.z)), gap = c.z - der, d = s.pose[0] && s.pose[1] ? hyp(s.pose[0].x - s.pose[1].x, s.pose[0].z - s.pose[1].z) : 0; S.d.sep = d > LOIN ? 1 : 0;
  let v = (st.v || 2) * (S.d.sep ? 1.4 : 1); if (gap > 11) v = 4; else if (gap < 3.6) v = min(v, S.d.sep ? 1.9 : 1.45); if (c.s === 3) v = gap > 5 ? 2.4 : S.d.k > 0 ? max(0, min(.55, (gap - 1.5) * .8)) : gap < 1.9 ? .24 : .6; c.v = (c.v || 0) + (v - (c.v || 0)) * min(1, dt * 3); c.z -= c.v * dt; if (st.mur !== undefined) c.z = max(c.z, st.mur);
  if (s.solo) { const j = s.ia, q = s.pose[j], p = s.pose[1 - j]; if (q && p && c.z - q.z < .8 && !S.pl[j].b && st.k !== 'relais') s.pose[j] = { ...q, x: p.x, z: p.z - .5 }; }
  if (c.z - der < .55) reprend(s, c, st);
}
const suit = (sim, i, r = 1.2) => ({ p: [sim.pose[i].x, sim.pose[i].z], r });
export const MAREE = {
  fuite: {
    start(s, st) { const c = eau(s.S); s.S.o.d0 = s.S.o[st.o] = 1; for (const o of st.ouvre) s.S.o[o] = 1; s.S.d.cap = {}; if (c) { c.s = 1; c.z = st.m0; c.w = 1.2; } tire(s); s.fx('rupture'); }, can: () => false,
    tick(s, dt, st) {
      const S = s.S; if (s.solo) { const j = s.ia, p = s.pose[1 - j]; s.act.maree.F.forEach((f, n) => { if (f.see === j && !S.d.cap[n] && p.z < f.z0 + 5.5 && p.z > f.z0) { S.d.cap = { ...S.d.cap, [n]: 1 }; const x = f.xs[S.o.v[n]]; s.fx('cap' + (x < -1 ? 0 : x > 1 ? 1 : 2)); } }); }
      if (s.pose.every(p => p && p.z < st.fin)) s.next();
    },
    solo(S, st, i, sim) {
      const j = 1 - i, h = sim.pose[i], q = sim.pose[j], F = sim.act.maree.F, n = F.findIndex(f => h.z > f.z1 - .5); if (n < 0) return h.z < st.fin ? { p: [1, st.fin - 1.2], r: .4 } : suit(sim, i); const f = F[n];
      if (h.z < f.z0 + .2) return suit(sim, i, 1); if (f.see !== j) return suit(sim, i, 1.6); const x = f.xs[S.o.v[n]]; return { p: [x, h.z > f.z0 + 6 ? f.z0 + 1.4 : f.z0 - 1.2], r: .35 };
    },
  },
  /* la vanne : les deux volants ensemble */
  vanne: {
    start(s, st) { s.S.d.p = 0; s.S.o[st.o] = 1; const c = eau(s.S); if (c && c.s !== 1) { c.s = 1; c.z = st.mur + 6; } }, can: (S, st, act, i, id) => (id === st.a || id === st.b) && S.pl[1 - i].h !== id,
    tick(s, dt, st) { const S = s.S, P = S.pl, a = P.some(p => p.h === st.a), b = P.some(p => p.h === st.b), ok = a && b; S.o[st.a] = a ? ok ? 1 : .4 : 0; S.o[st.b] = b ? ok ? 1 : .4 : 0; if (ok) S.d.p = min(1, S.d.p + dt / st.time); S.o[st.o] = 1 - S.d.p; if (S.d.p >= 1) { const c = eau(S); if (c) { c.s = 2; c.z = st.mur; } P.forEach(p => { p.h = null; }); s.fx('vannefermee'); s.next(); } },
    solo: (S, st, i) => S.pl[i].h === st.a ? st.b : S.pl[i].h === st.b ? st.a : { p: [0, st.att], r: .5 },
  },
  /* chacun sa voie */
  voies: {
    start(s, st) { const c = eau(s.S); if (c) { c.s = 2; c.z = st.mur; } for (const e of st.ent) s.S.o[e] = 1; }, can: () => false,
    tick(s, dt, st) { const [a, b] = s.pose, S = s.S; if (a && b && a.z < st.z && b.z < st.z && a.x * b.x < 0) { S.d.t = (S.d.t || 0) + dt; if (S.d.t > .5) s.next(); } else S.d.t = 0; },
    solo: (S, st, i, sim) => { const h = sim.pose[i]; return h.z < st.z + 2.6 && abs(h.x) > .8 ? { p: [-sign(h.x) * 2, st.z - .9], r: .3 } : { p: [0, st.z + 4], r: .6 }; },
  },
  /* chaque levier ouvre la grille de l'autre */
  relais: {
    start(s, st) { const c = eau(s.S); for (const e of st.ent) s.S.o[e] = 0; s.S.o[st.o] = 1; st.rel.forEach(([g, l]) => { s.S.o[g] = s.S.o[l] = 0; }); if (c) { c.s = 1; c.z = st.m0; c.w = 1.5; } s.fx('rupture'); },
    can: (S, st, act, i, id) => st.rel.some(([g, l]) => l === id && !S.o[l]), tap(s, i, id, v, st) { const [g] = st.rel.find(r => r[1] === id); s.S.o[id] = 1; s.S.o[g] = 1; s.fx('grille'); },
    tick(s, dt, st) { s.S.pl.forEach((p, i) => { if (p.h && this.can(s.S, st, s.act, i, p.h)) { this.tap(s, i, p.h, 0, st); p.h = null; } }); if (s.pose.every(p => p && p.z < st.fin)) s.next(); },
    solo(S, st, i, sim) { const x = sign(sim.pose[1 - i].x) || 1, O = sim.act.objs, l = st.rel.find(([g, l]) => !S.o[l] && O[l].p[0] * x > 0), g = st.rel.find(([g]) => !S.o[g] && O[g].p[0] * x > 0); if (l && (!g || O[l[1]].p[2] > O[g[0]].p[2])) return l[1]; return { p: [x * 2, g ? O[g[0]].p[2] + 1.1 : st.fin - 1.2], r: .4 }; },
  },
  /* ne plus fuir : la regarder venir, l'un contre l'autre */
  attends: {
    start(s, st) { const c = eau(s.S); s.S.d.k = 0; if (c) { c.s = 3; if (s.S.dt < .1 && c.z > st.m0 || c.z < st.p[1]) c.z = st.m0; } }, can: () => false,
    tick(s, dt, st) {
      const S = s.S, d = S.d, c = eau(S); if (!c) return s.next(); if (d.f > 0) { if ((d.f += dt) > 5) s.next(); return; } const [a, b] = s.pose; if (!a || !b) return;
      const face = i => !ici(s, i) || cos(s.pose[i].ry) < -.35 && (s.pose[i].w || 0) < .7, ok = hyp(a.x - b.x, a.z - b.z) < 2.3 && c.z - max(a.z, b.z) < 5.5 && face(0) && face(1); d.k = ok ? min(1, d.k + dt / 6) : max(0, d.k - dt * .2); if (d.k >= 1) { d.f = .01; c.s = 4; c.t = 0; s.fx('retombe'); for (const o of st.ouvre) S.o[o] = 1; }
    },
    solo: (S, st, i, sim) => { const h = sim.pose[i]; return { p: [h.x + (h.x > 3.5 ? -1 : 1), h.z], r: .35 }; },
  },
};
