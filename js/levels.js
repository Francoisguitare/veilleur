import { Builder } from './build.js';
import { HIST } from './dialogues.js';
import a1 from './a1.js';
import a2 from './a2.js';
import a3 from './a3.js';
import a4 from './a4.js';
import a5 from './a5.js';
export const ADV = [a1, a2, a3, a4, a5];
export const LEVELS = {};
/* chaque lieu (aN.js) reçoit ce que ses personnages y disent (dialogues.js) : act.dit, step.dit, doc.dit */
for (const a of ADV) { const { lieux, ...H } = HIST[a.id]; Object.assign(a, H); a.acts.forEach((c, i) => { c.adv = a; c.n = i; LEVELS[c.id] = c; const D = c.dit = lieux[c.id]; c.steps.forEach((s, k) => { s.dit = D.pas[k]; }); (c.docs || []).forEach((d, k) => { d.dit = D.docs[k]; }); }); }
export function buildLevel(id) { let s = 7; for (const c of id) s = s * 31 + c.charCodeAt(0) | 0; const B = new Builder(s); LEVELS[id].build(B); return B.finish(LEVELS[id].lm || 1024); }
