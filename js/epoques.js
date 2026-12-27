/* Deux époques, un seul lieu : l'un est en 1987 (décalé de PA mètres vers l'est), l'autre aujourd'hui.
   S.o.ep : numéro de celui qui est dans le passé. Ce qu'on y change (S.o[st.v] = 1, 2, 3…) a déjà changé aujourd'hui.
   Le Maître (bt « ma ») marche dans les deux : on ne le voit qu'en 1987, on n'en entend que les pas aujourd'hui. */
import { renvoie } from './betes.js';
export const PA = 40;
const hyp = Math.hypot, { min, max, atan2, sin, cos } = Math, ang = a => atan2(sin(a), cos(a));
export const passe = (S, i) => S.o.ep === i, dec = (S, i) => S.o.ep === i ? PA : 0;
const quoi = st => st.qui === 'ici' ? 0 : 1, vise = (S, st) => quoi(st) ? S.o.ep : 1 - S.o.ep; // celui qui traverse
/* change quelqu'un d'époque, au même endroit de la pièce */
export function saute(s, i, dx) { const p = s.pose[i], P = s.S.pl[i]; if (!p) return; P.tp = [(P.tp ? P.tp[0] : 0) + 1, p.x + dx, p.z, 4]; P.h = null; P.vu = 0; s.pose[i] = { ...p, x: p.x + dx }; }
export const EPOQUES = {
  /* toucher la photo : on y entre */
  photo: { can: (S, st, act, i, id) => id === st.o, tap(s, i, id, v, st) { s.S.o.ep = i; saute(s, i, PA); s.fx('temps'); s.next(); }, solo: () => null },
  /* st.ch : les endroits possibles, en 1987 ; st.bon : le seul qui marche, et cela ne se voit qu'aujourd'hui ; st.cle : ce que cela donne à prendre */
  cause: {
    can: (S, st, act, i, id) => st.ch.includes(id) ? passe(S, i) && !(S.d.t > 0) && S.o[st.v] !== st.ch.indexOf(id) + 1 : id === st.cle ? !passe(S, i) && S.o[st.v] === st.ch.indexOf(st.bon) + 1 && !S.d.t : false,
    tap(s, i, id, v, st) { const S = s.S; if (id === st.cle) { S.o[id] = 8; s.fx('take'); return s.next(); } S.o[st.v] = st.ch.indexOf(id) + 1; S.d.t = 2.4; s.fx(st.son || 'pousse'); },
    tick(s, dt, st) { const d = s.S.d; if (!(d.t > 0)) return; d.t = max(0, d.t - dt); if (!d.t && !st.cle && s.S.o[st.v] === st.ch.indexOf(st.bon) + 1) s.next(); },
    solo(S, st, i) { const j = 1 - i, ok = S.o[st.v] === st.ch.indexOf(st.bon) + 1; if (passe(S, j)) return ok || S.d.t || S.dt < 9 * ((S.o[st.v] || 0) + 1) ? { p: st.att[1], r: .6 } : st.ch[S.o[st.v] || 0]; return ok && st.cle && !S.d.t && S.dt > 25 ? st.cle : { p: st.att[0], r: .6 }; },
  },
  /* traverser la salle du Maître. st.qui : « ici » (aujourd'hui) ou « passe » ; st.l : ce qu'il faut effacer ; st.lu : ce qui l'attire, dans l'autre époque ; st.fin : la photo du retour */
  maitre: {
    start(s, st) { s.S.d.f = (st.l || []).map(() => 0); },
    can: (S, st, act, i, id) => { const w = vise(S, st); if (st.l && st.l.includes(id)) return i === w && S.d.f[st.l.indexOf(id)] < 1; if (st.lu[id]) return i !== w; return id === st.fin && i === w; },
    tap(s, i, id, v, st) { if (id !== st.fin) return; saute(s, i, -PA); s.S.o.ep = -1; s.fx('temps'); s.S.bt = s.S.bt.filter(c => c.k !== 'ma'); s.next(); },
    tick(s, dt, st) { const d = s.S.d, P = s.S.pl, w = vise(s.S, st); if (!P[w]) return; d.l = Object.keys(st.lu).find(id => P[1 - w].h === id) || null; for (const id in st.lu) s.S.o[id] = d.l === id ? 1 : 0; (st.l || []).forEach((id, k) => { if (P[w].h === id && d.f[k] < 1) { d.f[k] = min(1, d.f[k] + dt / 3.2); if (d.f[k] >= 1) s.fx('ok'); } s.S.o[id] = d.f[k]; }); if (st.l && d.f.every(v => v >= 1)) s.next(); },
    solo(S, st, i) { const j = 1 - i, w = vise(S, st), c = S.bt.find(c => c.k === 'ma'); if (j === w) { if (st.fin) return st.fin; const L = st.l.filter((id, k) => S.d.f[k] < 1); return L[0] || null; } return Object.keys(st.lu).filter(id => !(c && c.nl === id)).sort((a, b) => st.lu[a][2] - st.lu[b][2])[(S.dt / 9 | 0) % 2] || null; },
  },
  /* la même empreinte, au même endroit, chacun dans son époque : ils échangent */
  mains: {
    can: (S, st, act, i, id) => id === (passe(S, i) ? st.b : st.a),
    tick(s, dt, st) { const d = s.S.d, P = s.S.pl, a = P.some(p => p.h === st.a), b = P.some(p => p.h === st.b); s.S.o[st.a] = a ? 1 : 0; s.S.o[st.b] = b ? 1 : 0; d.p = max(0, min(1, (d.p || 0) + (a && b ? dt / 2.4 : -dt))); if (d.p < 1) return; const e = s.S.o.ep; s.S.o[st.a] = s.S.o[st.b] = 0; saute(s, e, -PA); saute(s, 1 - e, PA); s.S.o.ep = 1 - e; s.fx('temps'); s.next(); },
    solo: (S, st, i) => passe(S, i) ? st.a : st.b,
  },
};
/* ce que les changements ajoutent aux murs : l'arbre, l'armoire, les gravats */
export function epoCols(act, S) {
  const E = act.epo, out = [], n = S.o[E.arbre.v]; if (n === E.arbre.bon) { const [x, z] = E.arbre.p[n - 1]; out.push([x - .42, z - .42, x + .42, z + .42, 0]); }
  const m = S.o[E.meuble.v] || 0, [mx, mz] = m ? E.meuble.p[m - 1] : E.meuble.p0; for (const d of [0, PA]) out.push([mx + d - .8, mz - .25, mx + d + .8, mz + .25, 1]); if (m !== E.meuble.bon) out.push(E.gravats);
  return out;
}
/* c.x, c.z : dans le repère d'aujourd'hui ; c._c : sa ronde ; c.l : l'appel auquel il répond ; c.nl : celui qu'il n'écoute plus */
export function maitre(s, c, dt, st) {
  const S = s.S, d = S.d; if (st.k !== 'maitre' || s.talk && S.dt < 9) { c.m = 0; return; } const w = vise(S, st); if (!S.pl[w]) return; c.t += dt; if (c._nt > 0 && (c._nt -= dt) <= 0) c.nl = null;
  const id = d.l && d.l !== c.nl ? d.l : null; if (id !== c.l) { c.l = id; c.t = 0; c._f = null; }
  let but, v = 1.15; if (c.l) { but = st.lu[c.l]; v = 1.75; } else { but = c._c[c._i]; }
  const dx = but[0] - c.x, dz = but[1] - c.z, e = hyp(dx, dz); c.m = 1;
  if (e < .22) { if (c.l) { c.m = 0; if (c.t0 === undefined) { c.t0 = 0; s.fx('regle'); } c.t0 += dt; if (c.t0 > 8) { c.nl = c.l; c._nt = 11; c.t0 = undefined; } } else { c._i = (c._i + 1) % c._c.length; c._f = null; } }
  else { c.t0 = undefined; if (!c._f) c._f = s.field(but[0], but[1]); const D = e < .7 ? [dx / e, dz / e] : s.dir(c._f, c.x, c.z) || [dx / e, dz / e]; const k = min(e, v * dt), t = ang(atan2(D[0], D[1]) - c.a); c.a += t * min(1, dt * 5); if (Math.abs(t) < 1.5) { c.x += D[0] * k; c.z += D[1] * k; } }
  const p = s.pose[w]; if (!p || S.pl[w].b || s.solo && w === s.ia) return; const px = p.x - (S.o.ep === w ? PA : 0); if (hyp(px - c.x, p.z - c.z) > .95) return; const b = st.back; renvoie(s, w, [b[0] + (S.o.ep === w ? PA : 0), b[1]]); s.fx('regle');
}
