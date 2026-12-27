/* « La chambre noire » : un enfant que personne ne voit, sauf l'appareil photo (image : chambre.js).
   bt « fl » : c.p l'endroit où il se tient (act.lieux), c.m 1 il change de place, c.t temps passé, c.h ce qu'il porte déjà (bits), c.g secondes où il reste figé après un éclair.
   Une photo montre où il est ; l'autre va lui poser un habit, au bon endroit : là où il est habillé, on le voit enfin. */
import { actif, renvoie } from './betes.js';
const hyp = Math.hypot, { min, max, atan2, sin, cos, abs } = Math, ang = a => atan2(sin(a), cos(a));
const enfant = S => S.bt.find(c => c.k === 'fl');
const change = (s, c) => { const L = s.act.lieux, n = L.length; c.n = (c.n || 0) + 1; let k = (c.p + 2 + (c.n * 3 + c.id) % (n - 3)) % n; if (k === c.p) k = (k + 1) % n; c.p = k; c.t = 0; c.g = 0; c._f = null; c.m = 1; };
export function flou(s, c, dt, st) {
  const S = s.S, g = st.garde, but = g || s.act.lieux[c.p]; c.t += dt; if (c.v > 0) c.v -= dt; c.g = max(0, (c.g || 0) - dt); const dx = but[0] - c.x, dz = but[1] - c.z, e = hyp(dx, dz); c.m = e > .12 ? 1 : 0;
  if (c.m) { if (!c._f) c._f = s.field(but[0], but[1]); const D = e < .8 ? [dx / e, dz / e] : s.dir(c._f, c.x, c.z) || [dx / e, dz / e], k = min(e, 1.5 * dt); c.x += D[0] * k; c.z += D[1] * k; c.a += ang(atan2(D[0], D[1]) - c.a) * min(1, dt * 6); if (c.t > 25) { c.x = but[0]; c.z = but[1]; } return; }
  c.a += ang((g ? g[2] : atan2(-c.x, -9.5 - c.z)) - c.a) * min(1, dt * 3); if (g || st.k !== 'habille' || s.talk && S.dt < 8) { c.t = 0; return; } if (!c.g && c.t > 15) return change(s, c);
  // trop près de lui les mains vides : il souffle dans le cou, et s'en va
  for (let i = 0; i < 2; i++) { const p = s.pose[i]; if (!actif(s, i) || S.pl[i].it || !p || hyp(p.x - c.x, p.z - c.z) > .7) { if (c._t) c._t[i] = 0; continue; } const T = c._t ||= [0, 0]; T[i] = (T[i] || 0) + dt; if (T[i] > .5) { T[i] = 0; s.fx('soufflecou'); renvoie(s, i, st.back); return change(s, c); } }
}
export const FLOU = {
  /* une première photo, pour voir */
  cliche: { can: (S, st, act, i, id) => id === st.o && !S.d.f, tap(s, i, id) { s.S.o[id] = (s.S.o[id] || 0) + 1; s.S.d.f = .01; s.fx('eclair'); }, tick(s, dt) { const d = s.S.d; if (d.f > 0 && (d.f += dt) > 6) s.next(); } },
  habille: {
    start(s, st) { s.S.d.cd = 0; }, can(S, st, act, i, id) { const it = S.pl[i].it; if (st.cams.includes(id)) return !(S.d.cd > 0); if (st.habits.includes(id)) return it || S.o[id] ? false : true; return id.startsWith('ici') && !!it; },
    tap(s, i, id, v, st) { const S = s.S, P = S.pl[i], c = enfant(S); if (st.cams.includes(id)) { S.o[id] = (S.o[id] || 0) + 1; S.d.cd = 6; c.g = !c.m && s.act.photo[id].vu.includes(c.p) ? 14 - 2 * st.habits.filter(k => S.o[k] === 9).length : 0; s.fx('eclair'); } else if (st.habits.includes(id)) { P.it = id; S.o[id] = 1 + i; s.fx('take'); } else { const q = s.act.lieux[+id.slice(3)], it = P.it; P.it = null; if (!c.m && c.p === +id.slice(3)) { S.o[it] = 9; c.h = (c.h || 0) | 1 << st.habits.indexOf(it); c.v = 3; s.fx('vetu'); if (st.habits.every(k => S.o[k] === 9)) return s.next(); } else { S.o[it] = 0; s.fx('rire'); } change(s, c); } },
    tick(s, dt) { s.S.d.cd = max(0, s.S.d.cd - dt); },
    solo: (S, st, i, sim) => { const c = enfant(S), h = !!S.pl[i].it, o = c && st.cams.find(k => sim.act.photo[k].vu.includes(c.p)) || st.cams[0], q = sim.act.objs[h ? o : st.cams[0]].p; return h && c && !c.m && !(c.g > 0) && !(S.d.cd > 0) && S.dt > 6 ? o : { p: [q[0] - .9 * Math.sign(q[0]), q[2] + .5], r: .4 }; },
  },
  /* la photo de famille : un retardateur, et tout le monde en place */
  pose: {
    start(s) { s.S.d.r = 0; s.S.d.f = 0; }, can: (S, st, act, i, id) => id === st.o && !(S.d.r > 0) && !S.d.f, tap(s) { s.S.d.r = 9; s.fx('tictac'); },
    tick(s, dt, st) { const S = s.S, d = S.d; if (d.f) { if ((d.f += dt) > 9) s.next(); return; } if (!(d.r > 0)) return; const a = Math.ceil(d.r); d.r = max(0, d.r - dt); if (Math.ceil(d.r) !== a && d.r > 0) s.fx('tictac'); if (d.r) return; const [x0, z0, x1, z1] = st.zone, ok = s.pose.every(p => p && p.x > x0 && p.x < x1 && p.z > z0 && p.z < z1); S.o[st.o] = (S.o[st.o] || 0) + 1; S.o.tous = ok ? 1 : 0; s.fx('eclair'); if (ok) d.f = .01; else s.fx('rate'); },
    solo: (S, st) => ({ p: [st.zone[0] + .9, (st.zone[1] + st.zone[3]) / 2], r: .3 }),
  },
};
