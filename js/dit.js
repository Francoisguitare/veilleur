/* Du script (dialogues.js) au son : nettoyer un texte, retrouver son enregistrement, et lister tout ce qu'il faut enregistrer.
   Sert au jeu et à l'outil tools/voix.mjs. */
import { PAS, DIT, SCENES } from './dialogues.js';
/* affiché : sans le jeu d'acteur entre crochets */
export const aff = s => String(s || '').replace(/\[[^\]]*\]\s*/g, '').trim();
export const net = s => aff(s).replace(/<[^>]+>/g, ' ').replace(/[’‘]/g, "'").replace(/[“”«»"]/g, ' ').replace(/[\s\u00a0\u202f]+/g, ' ').trim();
export const clef = s => { const t = net(s).toLowerCase(); let a = 0x811c9dc5, b = 0x1b873593; for (let i = 0; i < t.length; i++) { const c = t.charCodeAt(i); a = Math.imul(a ^ c, 16777619); b = Math.imul(b ^ c, 0x5bd1e995) + (a >>> 7) | 0; } return (a >>> 0).toString(36) + (b >>> 0).toString(36); };
export const nom = (t, n) => (t || '').replace(/\{0\}/g, n[0]).replace(/\{1\}/g, n[1]);
export const fin = t => /[.!?…:]$/.test(t.trim()) ? t.trim() : t.trim() + '.';

/* ---- phrases composées : la même fonction sert à les dire et à les enregistrer */
export const lu = d => `${d.dit[0]} ${d.l || d.b}`; // un document, lu par celui qui l'ouvre : il l'annonce, puis il lit (l : lecture, si elle diffère de la page)
export const secret = (s, moi, x) => (moi ? s.me : s.autre).replace(/\bque \{X\}/g, /^[AEIOUYÉÈH]/.test(x) ? 'qu’' + x : 'que ' + x).replace(/\{X\}/g, x);
export const appel = (n, doux) => doux ? `[softly, remembering] ${fin(n)}` : `[calling out] ${n} !`; // un prénom qu'on appelle, ou un souvenir qu'on dit tout haut
export const choix = (c, i, n, oui) => (c.noms ? c.noms[n] + '… ' : '') + c[i][oui ? 0 : 1]; // « le bon parmi plusieurs » : ce que celui-là perçoit devant l'objet n
export const fins = (L, qui) => L.map(l => l[0] === 'M' ? [qui, l[1]] : l[0] === 'H' ? [1 - qui, l[1]] : l); // M : celui des deux qui est la marionnette, H : l'autre

/* ce qu'un simple regard fait découvrir : un prénom sous un portrait, une année, un signe pâle → [affiché, dessous, dit]. w : ce qui est écrit, s : le signe que ce joueur-là voit, x : une précision */
const SIGNE = { lune: 'une lune', vague: 'une vague', oiseau: 'un oiseau', arbre: 'un arbre', cle: 'une clé', flamme: 'une flamme', poisson: 'un poisson', ancre: 'une ancre', pic: 'un pic', feuille: 'une feuille', couronne: 'une couronne' }, SENS = { haut: 'vers le haut', bas: 'vers le bas' };
const RANG = { I: 1, II: 2, III: 3, IV: 4, V: 5 }, ORD = ['', 'premier', 'deuxième', 'troisième', 'quatrième', 'cinquième'], ART = { Treuil: 'Le treuil', Pompe: 'La pompe', Sirène: 'La sirène', Cage: 'La cage' }, maj = t => t && t[0].toUpperCase() + t.slice(1);
export function vu(w, s, x) {
  const g = RANG[s] ? 'numéro ' + RANG[s] : SENS[s] || SIGNE[s] || x || ''; if (!w) return SIGNE[s] ? [maj(g), '', `Je vois ${g}.`] : null;
  const m = /^Tableau (\S+)$/.exec(w), q = m ? SENS[s] ? 'Le ' + ORD[RANG[m[1]]] : 'Tableau numéro ' + RANG[m[1]] : ART[w] || w; return [w, g, q + (RANG[s] || SENS[s] ? `… ${g}.` : x ? `, ${x}.` : '.')];
}
export const vus = c => (c.vus || []).concat(Object.keys(c.objs).filter(k => c.objs[k].k === 'mark' && !(c.vus || []).some(u => u.m === k)).map(m => ({ m })));

/* ---- tout ce qu'il faut enregistrer : { paquet: [scène, …] }, une scène = [[voix, texte], …] jouée d'une traite.
   paquets : c (communes), aN (aventure), aN-M (lieu). Les répliques des autres personnages ({ w, t, v }) ont leurs propres fichiers. */
export function tout(ADV) {
  const P = {}, seen = new Set(), S = (p, L) => { const l = (L || []).filter(q => { if (!Array.isArray(q) || !net(q[1])) return 0; const k = q[0] + clef(q[1]); if (seen.has('c' + k) || seen.has(p + k)) return 0; seen.add(p + k); return 1; }); if (l.length) (P[p] ||= []).push(l); };
  const V = (p, L) => { for (const w of [0, 1]) S(p, L.filter(t => t && t[w]).map(t => [w, t[w]])); }; // des variantes : d'abord toutes celles de l'une, puis celles de l'autre
  for (const k in PAS) V('c', Object.values(PAS[k])); for (const k in SCENES) S('c', SCENES[k]); { const L = Object.values(DIT); for (let i = 0; i < L.length; i += 8) V('c', L.slice(i, i + 8)); }
  for (const a of ADV) {
    S(a.id, a.intro); V(a.id, [a.pris, [a.muet]]); if (a.secret) for (const w of [0, 1]) for (const moi of [1, 0]) S(a.id, [[w, secret(a.secret, moi, a.names[1 - w])]]);
    for (const c of a.acts) {
      const p = c.id, D = c.dit; c.steps.forEach(s => { const q = s.dit; S(p, [...(q.a || []), ...(q.d || []), ...(q.i || []), ...(q.f || []), q.n && [0, q.n]]); if (q.c) V(p, [q.c]); if (q.g) V(p, [q.g]); if (q.v) V(p, q.v); if (q.l) V(p, q.l.map(([w, t]) => w ? [null, t] : [t, null])); if (s.k === 'call') V(p, s.names.map(n => [appel(n, q.doux), appel(n, q.doux)])); });
      for (const b of D.bla) S(p, b); for (const d of c.docs || []) for (const w of [0, 1]) S(p, [[w, lu(d)], [w, d.dit[1 + w]]]); if (D.vote) V(p, [D.vote]); V(p, Object.values(D.objs));
      if (D.choix) { const n = c.steps.find(s => s.k === 'choose').ids.map((_, i) => i).slice(0, D.choix.noms ? 99 : 1); for (const oui of [1, 0]) V(p, n.map(i => [0, 1].map(w => choix(D.choix, w, i, oui)))); }
      const R = vus(c).map(u => { const s = u.m && c.objs[u.m]; return [s && s.see === 0 && vu(u.w, s.s, u.g), vu(u.w, '', u.g)]; }); S(p, R.filter(r => r[0]).map(r => [0, r[0][2]])); V(p, R.filter(r => r[1]).map(r => [r[1][2], r[1][2]]));
      if (D.fins) for (const f in D.fins) for (const m of a.secret ? [0, 1] : [0]) S(a.id, fins(D.fins[f], m));
    }
  }
  return P;
}
