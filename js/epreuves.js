/* Les épreuves du sous-sol des Aulnes : chercher ce qui bat, remettre l'eau en route, ne plus bouger, peser juste, tenir la cloche. */
import { touchable, vivant, touche, lancer } from './hurle.js';
const hyp = Math.hypot;
/* tuyaux : chaque pièce ouvre des côtés (haut, droite, bas, gauche), qu'un quart de tour décale */
export const BOUTS = { I: [1, 0, 1, 0], L: [1, 1, 0, 0], T: [1, 1, 0, 1], X: [1, 1, 1, 1] };
const DIR = [[0, -1], [1, 0], [0, 1], [-1, 0]], ouvre = (T, r, d) => BOUTS[T][((d - r) % 4 + 4) % 4];
export function flux(act, st, S) { // pièces où la vapeur passe, et si elle arrive au bout
  const at = {}, on = new Set(); for (const id of st.ids) { const o = act.objs[id]; at[o.g[0] + ',' + o.g[1]] = id; } const rot = id => S.o[id] ?? act.objs[id].r0, [sx, sy, sd] = st.src, [ex, ey, ed] = st.fin, q = []; const a = at[sx + ',' + sy]; if (a && ouvre(act.objs[a].t0, rot(a), sd)) { on.add(a); q.push(a); }
  while (q.length) { const id = q.pop(), o = act.objs[id]; DIR.forEach(([u, v], d) => { if (!ouvre(o.t0, rot(id), d)) return; const n = at[(o.g[0] + u) + ',' + (o.g[1] + v)]; if (n && !on.has(n) && ouvre(act.objs[n].t0, rot(n), (d + 2) % 4)) { on.add(n); q.push(n); } }); }
  const e = at[ex + ',' + ey]; return { on, fin: !!e && on.has(e) && !!ouvre(act.objs[e].t0, rot(e), ed) };
}
export const POIDS = (act, st, S) => st.ids.reduce((n, id) => n + (S.o[id] === 9 ? act.objs[id].kg : 0), 0);
const sort = (s, st) => { const d = s.S.d; let L = st.ids.filter(id => !s.S.o[id] && id !== d.c); if (!L.length) { st.ids.forEach(id => { s.S.o[id] = 0; }); L = st.ids.filter(id => id !== d.c); } const p = s.pose[0] || s.pose[1]; L.sort((a, b) => { const A = s.act.objs[a].p, B = s.act.objs[b].p; return hyp(B[0] - p.x, B[2] - p.z) - hyp(A[0] - p.x, A[2] - p.z); }); d.c = L[Math.random() * Math.min(4, L.length) | 0]; };
export const EPR = {
  /* venir à bout de tous les hurleurs. st.cl : la corde d'une cloche qui les repousse tous au loin */
  traque: {
    can: (S, st, act, i, id) => id === st.cl ? !S.d.cl : false,
    tap(s, i, id, v, st) { s.S.d.cl = 16; s.S.o[id] = (s.S.o[id] || 0) + 1; s.fx('glas'); const o = s.act.objs[id].p; for (const c of s.S.hu) if (touchable(c) && c.s > 0) { const q = s.pose[i]; s.pose[i] = { ...q, x: o[0], z: o[2] }; touche(s, c, i, 1); s.pose[i] = q; if (!c.f) lancer(s, c, { x: o[0], z: o[2] }, 1); } },
    tick(s, dt, st) { const d = s.S.d; if (d.cl) d.cl = Math.max(0, d.cl - dt); if (s.S.dt > 1 && !s.hq.length && !s.S.hu.length) s.next(); },
  },
  /* une boîte bat comme un cœur : l'un entend si c'est près, l'autre voit la lueur de tout près */
  cherche: {
    start(s, st) { s.S.d.n = 0; st.ids.forEach(id => { s.S.o[id] = 0; }); sort(s, st); },
    can: (S, st, act, i, id) => st.ids.includes(id) ? !S.o[id] && !S.d.w : false,
    tap(s, i, id, v, st) { const d = s.S.d; s.S.o[id] = 1; if (id === d.c) { d.n++; d.last = id; s.fx('ok'); if (d.n >= (st.n || 1)) { d.c = ''; s.next(); } else sort(s, st); } else { d.w = .8; s.fx('vide'); } },
    tick(s, dt) { const d = s.S.d; if (d.w) d.w = Math.max(0, d.w - dt); },
  },
  tuyaux: {
    garde: 1, start(s, st) { for (const id of st.ids) s.S.o[id] ??= s.act.objs[id].r0; s.S.d.f = [...flux(s.act, st, s.S).on]; },
    can: (S, st, act, i, id) => !st.ids.includes(id) || act.objs[id].fixe ? false : act.objs[id].who === undefined || act.objs[id].who === i ? true : 'Cette vanne ne tourne que pour {' + act.objs[id].who + '}',
    tap(s, i, id, v, st) { s.S.o[id] = ((s.S.o[id] || 0) + 1) % 4; s.fx('vanne'); const f = flux(s.act, st, s.S), avant = s.S.d.f.length; s.S.d.f = [...f.on]; if (f.fin) { s.fx('ok'); s.next(); } else if (f.on.size > avant) s.fx('jet'); },
    solo: (S, st, i, sim) => { const f = id => sim.act.objs[id].who === 1 - i && ((S.o[id] || 0) - st.sol[id] + 4) % (sim.act.objs[id].t0 === 'I' ? 2 : 4) !== 0; return st.ids.find(f) || null; },
  },
  /* la musique joue : on avance. Elle s'arrête : on ne bouge plus */
  soleil: {
    start(s) { Object.assign(s.S.d, { g: 0, t: 1.2, k: 0, vu: 0 }); }, can: (S, st, act, i, id) => id === st.o,
    tap(s, i, id) { s.S.o[id] = 1; s.S.d.g = 2; s.fx('rayure'); s.next(); },
    tick(s, dt, st) {
      const d = s.S.d, [x0, z0, x1, z1] = st.zone; if (s.talk && s.S.dt < 25 && !d.k) { d.t = 1.2; return; } d.t -= dt; if (d.vu) d.vu = Math.max(0, d.vu - dt);
      if (d.t <= 0) { if (d.g === 1) { d.g = 0; d.t = 2.6 + Math.random() * .8; d.p = null; d.s = 0; } else { d.g = 1; d.k++; d.t = 3.4 + Math.random() * 2.2; } }
      if (d.g !== 0) return; d.s = (d.s || 0) + dt; for (let i = 0; i < 2; i++) { const p = s.pose[i], g = .95 + (i === s.loin ? .3 : 0); if (!p || d.s < g || !d.k) continue; const L = s.fige ||= [null, null]; if (!L[i] || L[i].k !== d.k) { L[i] = { k: d.k, x: p.x, z: p.z }; continue; } if (p.x < x0 || p.x > x1 || p.z < z0 || p.z > z1) continue; if (hyp(p.x - L[i].x, p.z - L[i].z) > .3) { const P = s.S.pl[i]; P.tp = [(P.tp ? P.tp[0] : 0) + 1, st.back[0] + (i ? .5 : -.5), st.back[1], 2]; s.pose[i] = { ...p, x: P.tp[1], z: P.tp[2] }; L[i] = { k: d.k, x: P.tp[1], z: P.tp[2] }; d.vu = 1.2; s.fx('vue'); } }
    },
  },
  /* des poids de fonte, une balance : tomber juste */
  balance: {
    can: (S, st, act, i, id) => { const it = S.pl[i].it; return st.ids.includes(id) ? !it && !S.o[id] : id === st.o ? !!it && st.ids.includes(it) || !it && POIDS(act, st, S) > 0 : false; },
    tap(s, i, id, v, st) { const P = s.S.pl[i], d = s.S.d, M = () => { const t = POIDS(s.act, st, s.S); s.S.o[st.o] = t; if (t === st.but && st.ids.every(k => s.S.o[k] !== 1 && s.S.o[k] !== 2 || true)) { d.fin = 1; s.fx('ok'); s.next(); } else if (t > st.but) s.fx('bad'); }; if (id !== st.o) { P.it = id; s.S.o[id] = 1 + i; s.fx('take'); } else if (P.it) { s.S.o[P.it] = 9; (d.l ||= []).push(P.it); P.it = null; s.fx('poids'); M(); } else { const k = d.l && d.l.pop() || st.ids.find(q => s.S.o[q] === 9); if (k) { P.it = k; s.S.o[k] = 1 + i; s.fx('take'); M(); } } },
  },
};
export { vivant };
