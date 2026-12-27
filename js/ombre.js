/* « Les ombres » : une salle ronde, une seule lampe au milieu. Le loup n'existe que sur le mur, et il ne mord que les ombres (image : ombres.js).
   act.ombre = { c: centre, R: rayon, h: hauteur, l: hauteur de la lampe, pil: [[angle, rayon], …] } ; un angle vaut 0 au nord (-z) et croît vers l'est.
   bt « lo », c.a : son angle ; c.s : 1 il rôde ou il chasse, 3 il fuit une lumière, 4 pris dans l'ombre de la cage, 5 tout petit, 6 il suit son nouvel ami */
import { renvoie, actif } from './betes.js';
const { min, max, sin, cos, atan2, abs, sqrt, PI, hypot, sign } = Math; export const tour = a => atan2(sin(a), cos(a));
export const pol = (o, x, z) => [atan2(x - o.c[0], -(z - o.c[1])), hypot(x - o.c[0], z - o.c[1])];
/* derrière un pilier, on n'a plus d'ombre à soi */
export const cachee = (o, x, z) => { const [a, d] = pol(o, x, z); return d < .7 || d > o.R || o.pil.some(([b, r]) => d > r + .15 && abs(tour(a - b)) < .088); };
/* où un regard touche le mur */
export function vise(o, p) { const x = p.x - o.c[0], z = p.z - o.c[1], u = -sin(p.ry), v = -cos(p.ry), b = x * u + z * v, D = b * b - (x * x + z * z - o.R * o.R); if (D < 0) return null; const t = -b + sqrt(D); return atan2(x + u * t, -(z + v * t)); }
export function magieOmbre(s, i, ch) {
  const o = s.act.ombre, a = vise(o, s.pose[i]); if (a === null) return; for (const c of s.S.bt) if (c.k === 'lo' && (c.s === 1 || c.s === 3) && abs(tour(c.a - a)) < (i ? .55 : .42) + .15 * ch) { c.s = 3; c.t = (i ? 2.6 : 3.4) + 2.5 * ch; c.d = sign(tour(c.a - a)) || 1; c.g = i; s.fx('loupfuit'); }
}
export function loup(s, c, dt, st) {
  const S = s.S, o = s.act.ombre; if (c.s >= 4 || st.k === 'exit' || st.fin) { if (st.k === 'exit') c.s = 6; else if (st.fin && S.dt > 1) c.s = 5; if (c.s === 6) { const p = s.pose[s.solo ? s.ia : 0], [a, d] = pol(o, p.x, p.z), e = tour(a - .20 - c.a); if (d > .9 && abs(e) > .06) { const v = max(-1.1, min(1.1, e * 2)); c.a = tour(c.a + v * dt); c.v = v; } else c.v = 0; } else c.v = 0; pose(o, c); return; }
  if (!S.o.lan) return; if (c.s === 3) { c.t -= dt; c.v = c.g ? 0 : c.d * (c.t > 1 ? .95 : .3); c.a = tour(c.a + c.v * dt); if (c.t <= 0) c.s = 1; pose(o, c); return; }
  if (s.talk && S.dt < 7) { c.v = 0; return; }
  let b = -1, E = 9; for (let i = 0; i < 2; i++) { const p = s.pose[i]; if (!actif(s, i) || !p || cachee(o, p.x, p.z)) continue; const e = abs(tour(pol(o, p.x, p.z)[0] - c.a)); if (e < E) { E = e; b = i; } }
  const chasse = b >= 0 && E < (st.k === 'cage' ? 4 : c.b === b ? 1.9 : 1.35); if (chasse && c.b !== b && S.tl - (c.cri ?? -9) > 7) { c.cri = S.tl; s.fx('loupgronde'); } c.b = chasse ? b : -1;
  let v = c.w * .20; if (chasse) { const p = s.pose[b], e = tour(pol(o, p.x, p.z)[0] - c.a); v = max(-.46, min(.46, e * 3)); } else if ((c.n = (c.n || 6) - dt) < 0) { c.n = 11 + (S.tl * 3) % 9; c.w = -c.w; }
  c.v = (c.v || 0) + (v - (c.v || 0)) * min(1, dt * 4); c.a = tour(c.a + c.v * dt); pose(o, c); c.m = 0; if (!chasse) return;
  const p = s.pose[b], [a, d] = pol(o, p.x, p.z), P = S.pl[b]; if (abs(tour(a - c.a)) > .10 + .26 / d) return; c.m = 1; P._vl = S.tl; P.vu = min(1, (P.vu || 0) + dt * (st.k === 'cage' ? .55 : .85)); if (P.vu >= 1) { renvoie(s, b, st.back); s.fx('mord'); c.s = 3; c.g = 0; c.t = 3; c.d = c.w; }
}
const pose = (o, c) => { c.x = o.c[0] + sin(c.a) * o.R; c.z = o.c[1] - cos(c.a) * o.R; };
export const OMBRES = {
  /* trois boîtes à silhouettes : la bonne image sur chaque mur */
  formes: {
    start(s, st) { st.ids.forEach((id, k) => { s.S.o[id] = st.dep[k]; }); }, can: (S, st, act, i, id) => st.ids.includes(id) && !(S.d.f > 0),
    tap(s, i, id, v, st) { const S = s.S; S.o[id] = ((S.o[id] || 0) + 1) % 4; s.fx('plaque'); if (st.ids.every((k, n) => S.o[k] === st.bon[n])) S.d.f = .01; },
    tick(s, dt) { const d = s.S.d; if (d.f > 0 && (d.f += dt) > 2.2) s.next(); },
    solo: (S, st, i, sim) => { const o = sim.act.ombre, [b, r] = o.pil[1]; return { p: [o.c[0] + sin(b) * (r + 1.1), o.c[1] - cos(b) * (r + 1.1)], r: .25 }; },
  },
  /* l'un offre son ombre au loup, l'autre, caché derrière un pilier, fait tomber la cage devant la lampe */
  cage: {
    start(s) { s.S.d.g = 0; }, can: (S, st, act, i, id) => id === st.o && !(S.d.g > 0), tap(s) { s.S.d.g = .01; s.fx('cage'); },
    tick(s, dt, st) { const S = s.S, d = S.d, c = S.bt.find(c => c.k === 'lo'); if (!(d.g > 0)) return; const u = d.g; d.g += dt; if (u < .38 && d.g >= .38) { if (abs(tour(c.a - st.a)) < .21) { c.s = 4; c.a = tour(st.a + tour(c.a - st.a) * .4); pose(s.act.ombre, c); S.pl.forEach(P => { P.vu = 0; }); s.fx('pris'); } else s.fx('manque'); } if (c.s === 4) { if (d.g > 3.4) s.next(); } else if (d.g > 2.6) d.g = 0; },
    solo: (S, st, i, sim) => { const c = S.bt.find(c => c.k === 'lo'), q = sim.act.objs[st.o].p; return !(S.d.g > 0) && c && c.s === 1 && abs(tour(c.a - st.a)) < .13 ? st.o : { p: st.abri, r: .2 }; },
  },
};
