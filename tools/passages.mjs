/* node tools/passages.mjs : on ne marche jamais dans le vide, et on passe d'un lieu à l'autre même si les deux joueurs franchissent la porte l'un après l'autre */
import { ADV } from '../js/levels.js';
import { Sim, dynCols, slide, surSol, avance } from '../js/logic.js';
let bad = 0, n = 0; const ko = t => { bad++; console.log('RATÉ', t); };
const ouvrir = (s, c, k) => { for (let i = 0; i < k; i++) { const p = c.steps[i]; for (const id of p.open || []) { s.S.o[id] = 1; for (const l of c.objs[id].link || []) s.S.o[l] = 1; } if (p.k === 'winch') s.S.o[p.gate] = 1; if (p.set) s.S.o[p.set] = 1; } };
for (const a of ADV) for (let ci = 0; ci < a.acts.length; ci++) {
  const c = a.acts[ci], e = c.steps.findIndex(x => x.k === 'exit'); if (e < 0) continue; const E = c.steps[e];
  for (const premier of [0, 1]) for (const v of [2.2, 4.6]) for (const ang of [-.5, 0, .5]) {
    const s = new Sim(c.id, false); s.enter(e); ouvrir(s, c, e); const S0 = s.S, B = s.B, cols = s.stat.concat(dynCols(c, s.S)), dt = 1 / 30; n++;
    // départ : le point accessible le plus dégagé à 3,2 m ; chacun marche tout droit vers la sortie, la traverse, et continue d'avancer
    let dep = null; for (let k = 0; k < 24 && !dep; k++) { const t = k * Math.PI / 12, x = E.p[0] + Math.sin(t) * 3.2, z = E.p[1] + Math.cos(t) * 3.2; let p = [x, z], ok = 1; const q = surSol(B.sols, ...slide(cols, x, z, .27)); if (Math.hypot(q[0] - x, q[1] - z) > .01) ok = 0; for (let i = 0; i < 60 && ok; i++) { p = slide(cols, p[0] + (E.p[0] - x) / 60, p[1] + (E.p[1] - z) / 60, .27); } if (ok && Math.hypot(p[0] - E.p[0], p[1] - E.p[1]) < .5) dep = [x, z]; }
    if (!dep) { ko(`${c.id} : pas de départ trouvé`); break; }
    const P = [0, 1].map(() => ({ x: dep[0], z: dep[1], ry: 0, rx: 0, h: null })), dir = Math.atan2(E.p[0] - dep[0], E.p[1] - dep[1]); let t = 0, vu = 0;
    for (; t < 14 && s.S === S0; t += dt) { for (const i of [0, 1]) { if (t < (i === premier ? 0 : 5)) continue; const q = P[i], f = Math.hypot(q.x - dep[0], q.z - dep[1]), d = f > 3 ? dir + ang : dir; if (f > 6.2) continue; // trois mètres plus loin, il s’arrête et attend
      const r = avance(cols, B.sols, q.x, q.z, Math.sin(d) * v * dt, Math.cos(d) * v * dt); q.x = r[0]; q.z = r[1]; if (!B.sols.some(f => q.x > f[0] - .31 && q.x < f[2] + .31 && q.z > f[1] - .31 && q.z < f[3] + .31)) vu = 1; } s.tick(dt, P.map(q => ({ ...q }))); if (t < 4.9 && s.S !== S0) { ko(`${c.id} : passé tout seul`); break; } }
    if (vu) ko(`${c.id} : marche dans le vide`); if (s.S === S0) ko(`${c.id} : rien ne se passe (premier ${premier}, vitesse ${v}, angle ${ang}) ${P.map(q => [q.x.toFixed(1), q.z.toFixed(1)])} sortie ${E.p}`);
  }
}
console.log(`${n} passages essayés, ${bad} ratés`); process.exit(bad ? 1 : 0);
