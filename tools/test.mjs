// Deux robots jouent toute l'aventure sans image : vérifie que chaque étape est atteignable et finissable.
// node tools/test.mjs [a1 a2 …] [--v]  — FIN=b : l'autre fin ; SOLO=1 : un robot et le compagnon du mode seul ; LENT=1 : robots qui se laissent attraper
import { ADV } from '../js/levels.js'; import { Sim, isHold, los, slide, canUse, touchable } from '../js/logic.js';
const A = process.argv.slice(2), V = A.includes('--v'), only = A.filter(a => !a.startsWith('--')), DT = .05, hyp = Math.hypot, SOLO = !!process.env.SOLO; let bad = 0, U = 0, uT = 0, morts = 0, coups = 0; const MOU = +(process.env.MOU || 0); // MOU=1 : robots qui ne tirent presque pas (pour vérifier la mort et le point de reprise)
function run(adv) { const sim = new Sim(adv.acts[0].id, SOLO); if (only.some(a => a.includes('-'))) { const id = only.find(a => a.startsWith(adv.id)); if (id && id.includes('-')) sim.load(id); } let stT = 0, tot = 0, last = '', grabs = 0; const B = [0, 1].map(() => ({ cd: 0, f: null, ft: 0, g: '' }));
  const tapPos = o => [o.p[0], o.p[2]];
  while (tot < 3600) { const S = sim.S, st = sim.step, key = S.a + '/' + S.st; if (key !== last) { if (V && last) console.log('   ', last, stT.toFixed(0) + 's'); last = key; stT = 0; B.forEach(b => b.g = ''); } if (S.end) { console.log(`${adv.id} fini (fin ${S.end}) en ${(tot / 60).toFixed(1)} min robot, ${grabs} captures, ${coups} coups reçus, ${morts} retours au point de reprise`); return; }
    stT += DT; tot += DT; if (stT > (st.k === 'traque' ? 480 : 220)) { console.log(`!! ${key} (${st.k}) bloqué`, JSON.stringify({ d: S.d, o: S.o, pl: S.pl, pos: sim.pose.map(p => [p.x.toFixed(1), p.z.toFixed(1)]), hu: S.hu.map(c => [c.s, c.pv, c.x.toFixed(1), c.z.toFixed(1)]), hq: sim.hq.length, cr: S.cr.map(c => [c.k, c.s, c.x.toFixed(1), c.z.toFixed(1)]) })); bad++; return; }
    const cols = sim.cols(), inp = [];
    for (let i = 0; i < 2; i++) { const p = { ...sim.pose[i] }, P = S.pl[i], b = B[i], O = S.pl[1 - i], op = sim.pose[1 - i]; b.cd -= DT; p.h = null; if (SOLO && i !== U) { inp.push(p); continue; } let goal = null, r = 1.2, then = null, hold = null, id = null; const G = q => { id = q; goal = tapPos(sim.act.objs[q]); };
      if (P.c || P.b) { if (st.k === 'call' && b.cd < 0) { b.cd = .4; const n = st.names.find(n => !S.d.c.includes(n)); if (n) sim.act_(i, ['tap', 'name', n]); } inp.push(p); continue; }
      if (O.c) { goal = [op.x, op.z]; r = 1.6; hold = 'free'; } else switch (st.k) {
        case 'duo': case 'wind': G(i ? st.b : st.a); hold = id; break; case 'choice': G(st[process.env.FIN || 'a']); hold = id; break;
        case 'powers': { const q = st.ids.find(k => sim.act.objs[k].pw === i && !S.o[k]); if (q) { G(q); r = 3; then = () => sim.power(i, 0); } break; }
        case 'order': if ((st.who ?? 0) === i) { G(st.seq[S.d.n]); then = () => sim.act_(i, ['tap', id]); } break;
        case 'choose': if (i === 0) { G(st.ids[st.rounds[S.d.n][2]]); then = () => sim.act_(i, ['tap', id]); } break;
        case 'melody': G(i ? st.src : st.keys); if (!i) then = () => sim.act_(0, ['tap', id, sim.adv.tune[S.d.n]]); break;
        case 'match': { if (P.it) { G(st.items[P.it]); then = () => sim.act_(i, ['tap', id]); } else { const q = Object.keys(st.items).filter(k => !S.o[k])[i ? 1 : 0]; if (q) { G(q); then = () => sim.act_(i, ['tap', id]); } } break; }
        case 'dial': G(st.o); if (i === st.turn) then = () => sim.act_(i, ['tap', id, S.d.v === st.code[S.d.n] ? 99 : 1]); break;
        case 'switches': case 'mirrors': { const q = st.ids.find((k, j) => (S.o[k] || 0) !== st.goal[j]); if (!i && q) { G(q); then = () => sim.act_(i, ['tap', id]); } break; }
        case 'walk': if (i !== st.see) { G(st.latch); then = () => sim.act_(i, ['tap', id]); } break;
        case 'seal': { const o = sim.act.objs[st.o].p; goal = [o[0] + (i ? .8 : -.8), o[2] + (st.sz ?? 3.4)]; r = .9; if (hyp(goal[0] - p.x, goal[1] - p.z) < .9) then = () => { p.ry = Math.atan2(-(o[0] - p.x), -(o[2] - p.z)); sim.pose[i] = p; sim.power(i, 0, .9); }; break; }
        case 'carry': if (!i) { G(P.it ? st.to : st.o); then = () => sim.act_(i, ['tap', id]); } else { goal = [op.x, op.z]; r = 1.8; } break;
        case 'take': case 'use': if (!i) { G(st.o); then = () => sim.act_(i, ['tap', id]); } break;
        case 'goto': case 'exit': goal = [st.p[0] + (i ? .4 : -.4), st.p[1]]; r = .5; break;
        case 'winch': if (!i) { G(st.hold); hold = id; } else { G(st.latch); then = () => sim.act_(i, ['tap', id]); } break;
        case 'cherche': if (S.d.c && (SOLO || !i)) { G(S.d.c); then = () => sim.act_(i, ['tap', id]); } break;
        case 'tuyaux': { const q = st.ids.find(k => st.sol[k] !== undefined && sim.act.objs[k].who === i && ((S.o[k] || 0) - st.sol[k] + 4) % (sim.act.objs[k].t0 === 'I' ? 2 : 4)); if (q) { G(q); then = () => sim.act_(i, ['tap', id]); } break; }
        case 'soleil': if (S.d.g === 1 && S.d.t > .15) { G(st.o); then = () => sim.act_(i, ['tap', id]); } break;
        case 'balance': { if (P.it) { G(st.o); then = () => sim.act_(i, ['tap', id]); } else { const q = ['p2', 'p3', 'p4'].filter(k => !S.o[k])[i]  || ['p2', 'p3', 'p4'].filter(k => !S.o[k])[0]; if (q) { G(q); then = () => sim.act_(i, ['tap', id]); } } break; }
        case 'confess': if (b.cd < 0) { b.cd = 9; sim.act_(i, ['tap', 'vote', S.who === i ? 'moi' : 'autre']); } break;
      }
      if (SOLO && ((uT += DT) > 14 || !goal && uT > 2)) { U = 1 - U; uT = 0; }
      if (tot % 6 < 4.5 || O.c) { const c = S.cr.find(c => (!process.env.LENT || c.k === 'petit' || c.s === 3) && c.s > 0 && c.s < 4 && hyp(c.x - p.x, c.z - p.z) < 4); if (c && P.cd <= 0) { p.ry = Math.atan2(-(c.x - p.x), -(c.z - p.z)); sim.pose[i] = p; sim.power(i, c.id); } }
      { const c = S.hu.filter(c => touchable(c) && hyp(c.x - p.x, c.z - p.z) < (process.env.LENT ? 5 : 11) && los(cols, p.x, p.z, c.x, c.z))[0]; if (c && P.cd <= 0 && !P.it && Math.random() > (MOU ? .995 : .8)) { p.ry = Math.atan2(-(c.x - p.x), -(c.z - p.z)); sim.pose[i] = p; sim.power(i, c.id); } }
      if (goal && sim.blk) { const d = hyp(goal[0] - p.x, goal[1] - p.z), reach = id ? Math.min(2.0, (sim.act.objs[id].r || 2.2) - .2) : r; const dx = goal[0] - p.x, dz = goal[1] - p.z, e = Math.max(0, 1 - .55 / Math.max(d, .56)), see = !id || los(cols, p.x, p.z, p.x + dx * e, p.z + dz * e); const k = goal.map(v => v.toFixed(1)).join(); b.ft -= DT; if (b.g !== k || b.ft < 0) { b.g = k; b.ft = .5; const blk = sim.blk; if (st.k === 'walk') { sim.blk = blk.slice(); const [x0, z0, cw, ch, nx, nz] = st.grid, g = sim.g; for (let j = 0; j < g.h; j++) for (let a = 0; a < g.w; a++) { const c = Math.floor((g.x + (a + .5) * g.c - x0) / cw), q = Math.floor((g.z + (j + .5) * g.c - z0) / ch); if (c >= 0 && q >= 0 && c < nx && q < nz && st.path[q][c] !== '#') sim.blk[j * g.w + a] = 1; } } b.f = sim.field(...goal); sim.blk = blk; }
        if (d < Math.max(r, id ? Math.min(reach, 1.9) : 0) && see) { p.ry = Math.atan2(-dx, -dz); sim.pose[i] = p; if (hold) p.h = hold; else if (then && b.cd < 0) { b.cd = .5; if (id && st.k !== 'powers' && canUse(S, i, id) !== true) { } else then(); if (sim.S !== S) break; } } else { const v = sim.dir(b.f, p.x, p.z); if (v) { [p.x, p.z] = slide(cols, p.x + v[0] * 2.75 * DT, p.z + v[1] * 2.75 * DT, .27); } else if (stT > 60 && stT < 60.06) console.log('  pas de chemin', key, i, goal); } }
      inp.push(p); }
    if (sim.S !== S) continue; if (SOLO) { const j = 1 - U; inp[j] = { ...inp[j], ...sim.companion(j, DT) }; if (sim.S !== S) continue; } const c0 = S.pl.map(p => p.c), h0 = S.pl.map(p => p.hi ? p.hi[0] : 0), m0 = sim.morts; sim.tick(DT, inp); if (sim.morts > m0) morts++; if (sim.S === S) S.pl.forEach((p, i) => { if (p.hi && p.hi[0] > h0[i]) coups++; if (p.c && !c0[i]) grabs++; }); }
  console.log('!! trop long', adv.id); bad++; }
for (const a of ADV) if (!only.length || only.some(o => o.startsWith(a.id))) run(a); process.exit(bad ? 1 : 0);
