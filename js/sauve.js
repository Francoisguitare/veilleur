/* Les parties sauvegardées. Une « photo » contient tout ce que l'hôte sait de la partie : on la reprend exactement où on en était.
   Rangement : la liste (veilleurs-parties) et, à part, chaque photo (veilleurs-partie-…). À deux ordinateurs, chacun garde une copie : n'importe lequel peut recharger. */
import { LEVELS } from './levels.js';
import { Sim } from './logic.js';
import { vivant, HU } from './hurle.js';
const court = (k, v) => typeof v === 'number' ? Math.round(v * 1000) / 1000 : v, copie = o => JSON.parse(JSON.stringify(o, court));
/* un hurleur prévu par l'histoire est noté par sa place dans le chapitre ; un hurleur surprise, en entier */
const note = (act, h) => { for (let n = 0; n < act.steps.length; n++) { const k = (act.steps[n].hu || []).indexOf(h); if (k >= 0) return [n, k]; } return h; };
const retrouve = (act, r) => Array.isArray(r) ? act.steps[r[0]] && (act.steps[r[0]].hu || [])[r[1]] : r;

/* → la photo, ou null si le moment ne s'y prête pas (chute en cours, fin de l'histoire) */
export function photo(s) {
  const S = s.S, act = s.act, st = s.step; if (!st || S.end || S.mt || S.lock) return null; const N = h => note(act, h), J = s.jal, tenus = S.cr.filter(c => c.s < 4);
  return copie({ n: act.steps.length, k: st.k, S: { ...S, hu: [], cr: tenus.map(c => c.s === 3 ? { ...c, s: 1, t: 0, h: undefined } : c), pl: S.pl.map(p => ({ ...p, c: 0, h: null, fr: 0, hp: Math.max(p.hp ?? HU.PV, 40) })) }, pose: s.pose.map(p => [p.x, p.z, p.ry]), cid: s.cid, rod: s.rod, morts: s.morts,
    q: s.q.map(e => ({ c: e.c, t: Math.max(e.t, 1), r: e.r, st: e.st })), hq: s.hq.map(q => [N(q.h), q.t, q.st]), hu: S.hu.filter(vivant).map(c => ({ ...c, src: N(c.src) })), reste: [...s.reste].map(([h, pv]) => [N(h), pv]), jal: { ...J, hu: J.hu.map(N) } });
}
/* → une partie toute prête. Si le chapitre a changé depuis (mise à jour du jeu), on reprend au début du chapitre */
export function rouvre(P, solo) {
  P = copie(P); const act = LEVELS[P.S.a], s = new Sim(P.S.a, solo, { nm: P.jal.nm, tl: P.S.tl, who: P.S.who }), st = act.steps[P.S.st]; if (P.n !== act.steps.length || !st || st.k !== P.k) return s;
  const R = r => retrouve(act, r); s.S = { ...s.S, ...P.S, hu: [], mt: 0, dt: Math.max(P.S.dt, 1) }; s.pose = P.pose.map(p => ({ x: p[0], z: p[1], ry: p[2], rx: 0 })); s.cid = P.cid + 1; s.rod = Math.max(P.rod, 12); s.morts = P.morts; s.q = P.q; s.reste = new Map(); s.jal = { ...P.jal, hu: P.jal.hu.map(R).filter(Boolean) };
  const alea = new Map(), U = r => { if (Array.isArray(r)) return R(r); const k = JSON.stringify(r); if (!alea.has(k)) alea.set(k, r); return alea.get(k); }; // le même hurleur doit rester le même
  for (const [r, pv] of P.reste) { const h = U(r); if (h) s.reste.set(h, pv); } s.hq = P.hq.map(([r, t, n]) => ({ h: U(r), t: Math.max(t, 1.5), st: n, z: 0 })).filter(q => q.h);
  // un hurleur encore loin est toujours là ; trop près, il reviendra de loin, et on l'entendra venir
  for (const c of P.hu) { c.src = U(c.src); if (!c.src) continue; const d = Math.min(...s.pose.map(p => Math.hypot(p.x - c.x, p.z - c.z))); if (c.s < 3 && d > HU.voir) s.S.hu.push(c); else s.hq.push({ h: c.src, t: 2, st: P.S.st, z: 0 }); } return s;
}

/* ---- rangement ---- */
const L = 'veilleurs-parties', Q = id => 'veilleurs-partie-' + id, lire = (k, d) => { try { return JSON.parse(localStorage.getItem(k)) ?? d; } catch (e) { return d; } };
export const parties = () => lire(L, []).filter(p => p && LEVELS[p.a]).sort((a, b) => b.quand - a.quand);
export const prends = id => lire(Q(id), null);
/* m : { id, quand, a (chapitre), st, mode, i, tl, auto } → true si c'est écrit */
export function range(m, P) { const liste = lire(L, []).filter(p => p.id !== m.id); try { localStorage.setItem(Q(m.id), JSON.stringify(P)); localStorage.setItem(L, JSON.stringify([m, ...liste])); return true; } catch (e) { try { if (!lire(L, []).some(p => p.id === m.id)) localStorage.removeItem(Q(m.id)); } catch (x) { } return false; } } // plus de place
export function jette(id) { try { localStorage.setItem(L, JSON.stringify(lire(L, []).filter(p => p.id !== id))); localStorage.removeItem(Q(id)); } catch (e) { } }

/* ---- envoi de la photo à l'autre ordinateur, par petits morceaux répétés jusqu'à l'accusé de réception ---- */
const BOUT = 2400;
export class Envoi {
  constructor() { this.n = Date.now() % 1e9 | 0; this.t = null; this.r = {}; this.recu = 0; }
  donne(m, P) { this.t = JSON.stringify([m, P]); this.n++; this.k = 0; }
  joindre(x) { if (this.t) { const K = Math.ceil(this.t.length / BOUT); x.sv = [this.n, this.k, K, this.t.slice(this.k * BOUT, (this.k + 1) * BOUT)]; this.k = (this.k + 1) % K; } if (this.recu) x.svk = this.recu; }
  /* → [m, P] quand tout est arrivé */
  lire(x) { if (x.svk === this.n) this.t = null; if (!x.sv) return null; const [n, k, K, t] = x.sv; if (n === this.recu) return null; if (this.r.n !== n) this.r = { n, L: [] }; this.r.L[k] = t; if (Object.keys(this.r.L).length < K) return null; this.recu = n; try { return JSON.parse(this.r.L.join('')); } catch (e) { return null; } }
}
