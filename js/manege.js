/* La maison de poupées : neuf pièces rondes qu'on fait tourner depuis la maquette. Règles seules, partagées par l'hôte, l'invité et les robots.
   act.lab = { x, z (centre de la pièce du bas, au milieu), T : neuf formes, Q : neuf orientations de départ, lit : [c, r] }
   Une pièce = [c, r], c de gauche à droite, r du bas vers le haut. Sens : 0 nord, 1 est, 2 sud, 3 ouest. S.o['c' + c + r] = nombre de quarts de tour */
const hyp = Math.hypot;
export const PAS_M = 4.6, RAY = 1.95, PORTE = .55, TOUR = 1.7, ECH = 1 / 14.4; // écart, rayon, demi-porte, durée d'un quart de tour, échelle de la maquette
export const FORMES = { I: [0, 2], L: [0, 1], T: [0, 1, 3], X: [0, 1, 2, 3], D: [2] };
const DX = [0, 1, 0, -1], DR = [1, 0, -1, 0], nom = (c, r) => 'c' + c + r, dans = (c, r) => c >= 0 && r >= 0 && c < 3 && r < 3;
export const centre = (L, c, r) => [L.x + (c - 1) * PAS_M, L.z - r * PAS_M];
export const forme = (L, c, r) => L.T[r * 3 + c];
export const piece = (L, x, z) => { const c = Math.round((x - L.x) / PAS_M) + 1, r = Math.round((L.z - z) / PAS_M); if (!dans(c, r)) return null; const [a, b] = centre(L, c, r); return hyp(x - a, z - b) < 2.2 ? [c, r] : null; };
const quart = (L, o, c, r) => (o[nom(c, r)] ?? L.Q[r * 3 + c]) % 4, porte = (L, o, c, r, d) => FORMES[forme(L, c, r)].some(k => (k + quart(L, o, c, r)) % 4 === d);
/* passe-t-on de (c, r) vers le sens d ? */
export function passe(L, o, c, r, d, tn) { if (tn === nom(c, r) || !porte(L, o, c, r, d)) return false; const a = c + DX[d], b = r + DR[d]; if (!dans(a, b)) return c === 1 && (r === 0 && d === 2 || r === 2 && d === 0); return tn !== nom(a, b) && porte(L, o, a, b, (d + 2) % 4); }
export function labCols(act, S) {
  const L = act.lab, tn = S.d && S.d.tt > 0 ? S.d.tn : null, out = [];
  for (let r = 0; r < 3; r++) for (let c = 0; c < 3; c++) { const [x, z] = centre(L, c, r), t = tn === nom(c, r); if (!t) for (const [a, b] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) out.push([Math.min(x + a * 1.02, x + a * 1.5), Math.min(z + b * 1.02, z + b * 1.5), Math.max(x + a * 1.02, x + a * 1.5), Math.max(z + b * 1.02, z + b * 1.5), 0]);
    for (let d = 0; d < 4; d++) if (t || !porte(L, S.o, c, r, d)) { const a = DX[d], b = -DR[d], u = x + a * 2.04, v = z + b * 2.04; out.push(a ? [u - .13, v - .62, u + .13, v + .62, 1] : [u - .62, v - .13, u + .62, v + .13, 1]); } }
  return out;
}
/* ce qui ne bouge jamais : l'épaisseur entre les pièces rondes */
export function labFixe(L, solid) { for (let r = 0; r < 3; r++) for (let c = 0; c < 3; c++) { const [x, z] = centre(L, c, r); for (const [a, b] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) { solid(x + a * 1.43, z + b * 2.125, 1.74, .35); solid(x + a * 2.125, z + b * 1.43, .35, 1.74); solid(x + a * 1.9, z + b * 1.9, .8, .8); } for (let d = 0; d < 4; d++) { const p = c + DX[d], q = r + DR[d]; if (dans(p, q) || c === 1 && (r === 0 && d === 2 || r === 2 && d === 0)) continue; solid(x + DX[d] * 2.3, z - DR[d] * 2.3, DX[d] ? .3 : 1.3, DX[d] ? 1.3 : .3); } } }
const voisins = (L, o, c, r) => [0, 1, 2, 3].filter(d => dans(c + DX[d], r + DR[d]) && passe(L, o, c, r, d)).map(d => [c + DX[d], r + DR[d]]);
const cle = p => p[0] + p[1] * 3;
/* où va la poupée après un tour de pièce ? but : [c, r] ; av : la pièce d'où elle vient (mode « lit ») */
export function avance1(L, o, p, but, mode, av) {
  const V = voisins(L, o, p[0], p[1]); if (!V.length) return p; if (mode === 'lit') { const W = V.filter(v => !av || cle(v) !== cle(av)), Z = W.length ? W : V, d = v => Math.abs(v[0] - but[0]) + Math.abs(v[1] - but[1]); return Z.reduce((a, b) => d(b) < d(a) ? b : a); }
  if (!but) return p; const D = new Map([[cle(but), 0]]), F = [but]; while (F.length) { const q = F.shift(); for (const v of voisins(L, o, q[0], q[1])) if (!D.has(cle(v))) { D.set(cle(v), D.get(cle(q)) + 1); F.push(v); } }
  if (D.has(cle(p))) return D.get(cle(p)) ? V.reduce((a, b) => (D.get(cle(b)) ?? 99) < (D.get(cle(a)) ?? 99) ? b : a) : p; const m = v => Math.abs(v[0] - but[0]) + Math.abs(v[1] - but[1]), b = V.reduce((a, b) => m(b) < m(a) ? b : a); return m(b) < m(p) ? b : p;
}
const atteint = (L, o, p, po) => { const V = new Set([cle(p)]), F = [p]; while (F.length) { const q = F.shift(); for (const v of voisins(L, o, q[0], q[1])) if (!V.has(cle(v)) && !(po && cle(v) === cle(po))) { V.add(cle(v)); F.push(v); } } return V; };
const deCle = k => [k % 3, k / 3 | 0], IDS = [...Array(9)].map((_, k) => nom(...deCle(k)));
/* solution : [{ va : pièce où attendre, tour : pièce à tourner }, …], vide si la voie est libre, null si rien trouvé. st : { sens : 'monte' | 'descend', po, lit } */
export function plan(L, o0, st, p0, po0, av0, prof = 9, max = 60000) {
  const o = {}; IDS.forEach((k, i) => { o[k] = (o0[k] ?? L.Q[i]) % 4; }); const lit = st.po === 'lit', code = (o, p, d, a) => IDS.reduce((n, k) => n * 4 + o[k], 0) * 1000 + (p ? cle(p) : 9) * 100 + (d ? cle(d) : 9) * 10 + (a ? cle(a) : 9);
  const fini = (o, p, d) => { if (lit) return d && d[0] === L.lit[0] && d[1] === L.lit[1]; const but = [1, 2]; if (!p) return false; return atteint(L, o, p, d).has(cle(but)) && passe(L, o, 1, 2, 0); }, libre = (o, p, d) => p || !passe(L, o, 1, 0, 2) ? p : d && d[0] === 1 && d[1] === 0 ? null : [1, 0];
  let F = [{ o, p: lit ? null : libre(o, p0, po0), d: po0, a: av0, h: [] }]; const vus = new Set([code(o, F[0].p, po0, av0)]); if (fini(o, F[0].p, po0)) return [];
  for (let n = 0; n < prof && F.length; n++) { const N = []; for (const e of F) for (const w of e.p ? atteint(L, e.o, e.p, e.d) : [null]) { const p = w === null ? null : deCle(w); for (const k of IDS) { const f = L.T[IDS.indexOf(k)]; if (f === 'X') continue; const q = { ...e.o, [k]: (e.o[k] + 1) % 4 }; let d = e.d, a = e.a; if (d) { const m = avance1(L, q, d, lit ? [1, 2] : p, lit ? 'lit' : 'chasse', a); if (cle(m) !== cle(d)) a = d; d = m; if (p && cle(d) === cle(p)) continue; } const p2 = lit ? null : libre(q, p, d), c = code(q, p2, d, lit ? a : null); if (vus.has(c)) continue; vus.add(c); const h = [...e.h, { va: p, tour: k }]; if (fini(q, p2, d)) return h; if (vus.size > max) return null; N.push({ o: q, p: p2, d, a, h }); } } F = N; }
  return null;
}
/* l'épreuve : l'un tourne les pièces de la maquette, l'autre est dedans. st : { ops, p, r, un, po: 'chasse' | 'lit' } */
export const MANEGE = {
  maquette: {
    start(s, st) { const L = s.act.lab; IDS.forEach((k, i) => { s.S.o[k] ??= L.Q[i]; }); s.S.d.tt = 0; s.S.d.nt = 0; s.S.d.bl = []; const po = s.S.bt.find(c => c.k === 'po'); if (po && st.pc) { po.s = 1; po.c = st.pc.slice(); po.av = null; po._w = null; [po.x, po.z] = centre(L, ...po.c); } },
    can: (S, st, act, i, id) => { if (id[0] !== st.ops || id.length !== 3) return false; const k = 'c' + id.slice(1); if (act.lab.T[IDS.indexOf(k)] === 'X') return false; if (S.d.tt > 0) return false; if (S.d.pm) return 'Elle marche. Attends qu’elle s’arrête'; if (st.po === 'lit' && !S.seul && act.objs[id].who !== undefined && act.objs[id].who !== i) return 'Cette pièce, c’est à {' + (1 - i) + '} de la tourner'; if ((S.d.bl || []).includes(k)) return 'Quelqu’un est sur le pas de la porte'; return true; },
    tap(s, i, id) { const d = s.S.d, k = 'c' + id.slice(1); s.S.o[k] = (s.S.o[k] || 0) + 1; d.tn = k; d.tt = TOUR; d.nt++; s.fx('manege'); },
    tick(s, dt, st) {
      const d = s.S.d, L = s.act.lab, po = s.S.bt.find(c => c.k === 'po'); s.S.seul = s.solo ? 1 : 0;
      if (d.tt > 0) { d.tt = Math.max(0, d.tt - dt); if (!d.tt && po && st.po) { const J = [0, 1].map(i => s.pose[i] && piece(L, s.pose[i].x, s.pose[i].z)).filter(Boolean), but = st.po === 'lit' ? [1, 2] : J.sort((a, b) => Math.abs(a[0] - po.c[0]) + Math.abs(a[1] - po.c[1]) - Math.abs(b[0] - po.c[0]) - Math.abs(b[1] - po.c[1]))[0], n = avance1(L, s.S.o, po.c, but, st.po, po.av); if (cle(n) !== cle(po.c)) { po.av = po.c; po.c = n; po._w = centre(L, ...n); } } }
      d.pm = po && po._w ? 1 : 0; const bl = []; if (!d.tt) for (const k of IDS) { const [x, z] = centre(L, +k[1], +k[2]); if (s.pose.some(p => { if (!p) return false; const a = Math.abs(p.x - x), b = Math.abs(p.z - z), m = Math.max(a, b); return m > 1.5 && m < 3.0 && Math.min(a, b) < .75; })) bl.push(k); } if (bl.join() !== d.bl.join()) d.bl = bl;
      if (st.po === 'lit') { if (po && !po._w && !d.tt && po.c[0] === L.lit[0] && po.c[1] === L.lit[1]) { po.s = 2; po.t = 0; s.fx('vaincu'); s.next(); } return; }
      const la = [0, 1].map(i => s.pose[i] && hyp(s.pose[i].x - st.p[0], s.pose[i].z - st.p[1]) < st.r); if (st.un ? la[0] || la[1] : la[0] && la[1]) s.next();
    },
    /* seul : le joueur reste à la maquette, le compagnon traverse */
    solo: (S, st, i, sim) => { if (st.po === 'lit') return null; const L = sim.act.lab, me = sim.pose[1 - i], op = Math.hypot(sim.pose[i].x - sim.act.objs[st.ops + '11'].p[0], sim.pose[i].z - sim.act.objs[st.ops + '11'].p[2]) < 3; if (!op) return null; if (Math.hypot(me.x - st.p[0], me.z - st.p[1]) < st.r) return { p: st.p, r: 1 }; const c = piece(L, me.x, me.z), po = S.bt.find(c => c.k === 'po' && c.s === 1), ici = c || (passe(L, S.o, 1, 0, 2, S.d.tt > 0 ? S.d.tn : null) ? [1, 0] : null); if (S.d.tt > 0 || !ici) return { p: c ? centre(L, ...c) : [L.x, L.z + 3.6], r: .35 };
      const V = atteint(L, S.o, ici, po && po.c); if (V.has(7) && passe(L, S.o, 1, 2, 0)) return { p: st.p, r: .8 }; const k = [...V].reduce((a, b) => { const f = q => (po ? -Math.min(2, Math.abs(q % 3 - po.c[0]) + Math.abs((q / 3 | 0) - po.c[1])) * 1.5 : 0) + Math.abs(q % 3 - 1) + 2 - (q / 3 | 0); return f(b) < f(a) - .01 ? b : a; }); return { p: centre(L, ...deCle(k)), r: .35 }; },
  },
};
