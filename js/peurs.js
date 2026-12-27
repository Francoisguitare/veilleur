/* Les épreuves des neuf peurs : attirer, surveiller, regarder en face, se cacher, voler une clé… Mêmes règles d'écriture que epreuves.js. */
import { regarde, appelle } from './betes.js';
const hyp = Math.hypot;
export const PEURS = {
  /* attirer chaque mannequin sur un socle, puis le regarder : il reste pris. st.sc : [[x, z], …] */
  socles: {
    start(s, st) { s.S.d.p = st.sc.map(() => 0); }, can: () => false,
    tick(s, dt, st) { const d = s.S.d, L = s.S.bt.filter(c => c.k === 'mq' && c.s === 1); for (const c of L) { const k = st.sc.findIndex((q, i) => !d.p[i] && hyp(q[0] - c.x, q[1] - c.z) < .85); if (k >= 0 && !c.q) s.fx('socle'); c.q = k >= 0 ? 1 : 0; if (k >= 0 && !c.m && [0, 1].some(i => !(s.solo && i === s.ia) && regarde(s, i, c.x, c.z))) { d.p[k] = c.id; c.s = 2; c.q = 0; [c.x, c.z] = st.sc[k]; s.fx('ok'); if (d.p.filter(Boolean).length >= (st.n || st.sc.length)) return s.next(); } } },
  },
  /* l'un travaille le dos tourné, l'autre monte la garde */
  garde: {
    can: (S, st, act, i, id) => id === st.o ? S.pl[1 - i].h === id ? 'Garde les yeux ouverts : {' + (1 - i) + '} travaille' : true : false,
    tick(s, dt, st) { const d = s.S.d, on = s.S.pl.some(p => p.h === st.o); s.S.o[st.o] = on ? 1 : 0; if (on) d.p = Math.min(1, (d.p || 0) + dt / st.time); if (st.gate) s.S.o[st.gate] = Math.min(.5, (d.p || 0) * .5); if (d.p >= 1) { s.S.o[st.o] = 0; s.next(); } },
    solo: (S, st, i) => S.pl[i].h === st.o ? null : st.o,
  },
  /* soutenir son regard, tous les deux en même temps */
  face: {
    start(s, st) { let b = null, m = 1e9; for (const c of s.S.bt) if (c.k === 'vl') { const e = hyp(c.x - st.p[0], c.z - st.p[1]); if (e < m) { m = e; b = c; } c.s = 6; c.t = 0; } if (b) { b.s = 5; b.r = 0; b._b = 0; } },
    can: () => false, tick(s, dt, st) { const d = s.S.d, c = s.S.bt.find(c => c.s === 5); if (!c) return; if (!c._b) { d.r = [0, 0]; return; } d.r = [0, 1].map(i => s.pose[i] && hyp(s.pose[i].x - c.x, s.pose[i].z - c.z) < (st.r || 5) && regarde(s, i, c.x, c.z, .42) ? 1 : 0); if (s.solo && s.ia !== undefined) d.r[s.ia] = d.r[1 - s.ia]; d.p = Math.max(0, Math.min(1, (d.p || 0) + (d.r[0] && d.r[1] ? dt / st.time : -dt * .25))); if (d.p >= 1) { c.s = 4; c.t = 0; s.fx('vaincu'); s.next(); } },
    solo: (S, st, i, sim) => { const c = S.bt.find(c => c.s === 5); return c ? { p: [c.x, c.z], r: 5 } : null; },
  },
  /* passer sans être vu ; les sonnettes attirent la Veilleuse */
  ronde: {
    can: (S, st, act, i, id) => act.objs[id].cache ? S.pl[1 - i].h === id ? 'Il n’y a de la place que pour un' : true : st.son && st.son[id] ? !S.d.w : st.cle === id ? S.d.ok ? true : false : false,
    tap(s, i, id, v, st) { const d = s.S.d; if (st.son && st.son[id]) { d.w = 5; s.S.o[id] = (s.S.o[id] || 0) + 1; s.fx('sonne'); appelle(s, id, ...st.son[id]); } else if (id === st.cle) { s.S.o[id] = 8; s.fx('take'); s.next(); } },
    tick(s, dt, st) {
      const d = s.S.d; if (d.w) d.w = Math.max(0, d.w - dt); for (const id in s.act.objs) if (s.act.objs[id].cache) s.S.o[id] = s.S.pl.some(p => p.h === id) ? 1 : 0; if (st.cle) { const c = s.S.bt.find(c => c.cl) || s.S.bt.find(c => c.k === 'vl'); if (c) { d.k = [c.x - Math.sin(c.a) * .36, c.z - Math.cos(c.a) * .36, c.a + Math.PI]; d.ok = 1; } }
      if (st.p) { const a = d.a ||= [0, 0]; for (const i of [0, 1]) { const p = s.pose[i], e = p ? hyp(p.x - st.p[0], p.z - st.p[1]) : 99; a[i] = e < st.r || a[i] && e < st.r + 2 ? 1 : 0; } if (a[0] && a[1]) s.next(); }
    },
    solo: (S, st, i, sim) => { if (st.p && S.d.a && S.d.a[1 - i]) return { p: st.p, r: st.r * .6 }; return null; },
  },
};
