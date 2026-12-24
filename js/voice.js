/* La voix : tout ce qui s'affiche est lu, une phrase à la fois, même avec deux ordinateurs dans la même pièce.
   Chaque ordinateur range ses phrases par importance. En « même pièce », l'hôte tient la parole : il raconte l'histoire pour tous,
   et la prête à l'autre ordinateur pour ce qui ne concerne que l'autre joueur. Personne ne parle sans l'avoir reçue. */
import * as A from './audio.js';
import { clef, net } from './dit.js';
const now = () => performance.now() / 1000;
let q = [], cur = null, gap = 0, uid = 0, last = 0, skN = 0, skSeen = 0; // file, phrase en cours, silence entre deux phrases
let far = null, farT = -9, fl = null, no = 0, sub = 0, subN = 0, subOff = 0, turn = 0; // l'autre ordinateur ; fl : parole prêtée ; no : demande refusée (déjà dit)
const heard = new Map(), fresh = (s = 3) => far && now() - farT < s;
const best = () => { let b = null; for (const x of q) if (!b || x.pr < b.pr || x.pr === b.pr && x.id < b.id) b = x; return b; };
const show = (w, t) => { sub = t ? [w || '', t] : 0; subN++; Vo.onsub(w, t); };

export const Vo = {
  mode: 2, // 2 : même pièce ; 1 : chacun chez soi ; 0 : coupée
  link: 0, // 0 : un seul ordinateur ; 1 : hôte ; -1 : invité
  miss: new Set(), log: null, onsub() { },
  /* un ordinateur peut se figer quelques secondes (chargement) : l'invité ne se croit seul qu'après un long silence, l'hôte attend la fin prévue de la phrase prêtée */
  host() { return this.link === 1 && this.mode === 2 && fresh(); }, guest() { return this.link === -1 && fresh(12) && far.m === 2; },
  /* o : pr importance (0 = tout de suite, 5 = si rien d'autre), who joueur concerné (absent : pour tous), v voix enregistrée d'un personnage, w nom affiché,
         sub sous-titre, ok encore utile ?, cut 0 = finir la phrase même si elle ne sert plus, grp famille, again secondes avant de redire, ttl attente maximale,
         go appelé quand la phrase commence, dup répéter même si elle attend déjà */
  say(text, o = {}) {
    if (!text || !net(text)) return; const t = now(), k = o.v ? 'f:' + o.v : clef(text), again = o.force ? 0 : o.again ?? 45;
    if (o.who === undefined && this.guest() || !this.mode && !o.sub) return; if (!o.dup && (again && (heard.get(k) ?? -1e9) > t - again || q.some(x => x.k === k) || cur && cur.k === k && !o.force)) return;
    if (o.grp && o.alone) this.drop(o.grp); q.push({ id: ++uid, k, text, pub: o.who === undefined, pr: o.pr ?? 3, v: o.v, w: o.w, sub: o.sub, ok: o.ok, cut: o.cut ?? 1, go: o.go, grp: o.grp, again, t, ttl: o.ttl ?? 30 });
  },
  drop(grp) { q = q.filter(x => x.grp !== grp || forget(x)); if (cur && cur.grp === grp) halt(.2); },
  clear(keep) { q = q.filter(x => keep && x.sub || forget(x)); if (cur && !(keep && cur.sub)) halt(.3); if (!keep) { fl = null; no = 0; if (sub) show(); } },
  skip() { if (cur) halt(.12); else if (fl) fl.cut = 1; else if (this.guest()) skN++; },
  /* clé de la phrase qu'on entend en ce moment, ici ou sur l'autre ordinateur */
  key() { return cur ? cur.k : this.guest() && far.c || ''; },
  /* l'histoire est-elle en train d'être racontée ? */
  telling() { return !!(cur && cur.sub || q.some(x => x.sub) || this.guest() && far.s); }, busy() { return !!(cur || fl || q.length || this.guest() && far.b); },
  tick() {
    const t = now(), G = this.guest(), H = this.host(); q = q.filter(x => t - x.t < x.ttl && !(x.ok && !x.ok()) && !(G && x.pub) || forget(x)); const urg = q.some(x => x.pr === 0);
    if (cur) { const c = cur; if (c.h && c.h.over || t > c.end) over(); else if (c.ok && c.cut && !c.ok() || urg && c.pr >= 2 || G && (far.cut === c.id || far.id !== c.id)) halt(.15); }
    if (sub && !G && !(cur && cur.sub) && t > subOff) show(); if (this.link !== 1) fl = null;
    if (fl) { const r = far && far.r, live = fresh(1); if (this.mode !== 2 || t > fl.until || live && (!r || r[0] !== fl.id || r[4] === 2)) { if (fl.on) { heard.set(fl.k, t); gap = t + .28; } fl = null; } else if (live && r[4] === 1) { fl.on = 1; fl.until = farT + Math.min(45, r[5]) + .7; if (urg) fl.cut = 1; } }
    A.duck(cur || fl || G && far.b ? 1 : 0); if (cur || fl) return;
    if (G) { const a = best(); if (a && far.no === a.id) { heard.set(a.k, t); q = q.filter(x => x !== a); } else if (a && far.id === a.id && now() - farT < 1) begin(a); return; }
    if (t < gap) return; const a = best(), r = H && far.r && far.r[4] === 0 && far.r[0] !== no ? far.r : null;
    if (r) { if (r[3] && (heard.get(r[2]) ?? -1e9) > t - r[3]) no = r[0]; else if (!a || r[1] < a.pr || r[1] === a.pr && turn) { turn = 0; fl = { id: r[0], k: r[2], until: t + 2.5 }; return; } }
    if (a) { turn = 1; begin(a); }
  },
  /* liaison : ce que chaque ordinateur dit à l'autre, quinze fois par seconde */
  out() { if (this.link === 1) return { m: this.mode, n: subN, s: sub, c: cur && cur.pub ? cur.k : '', b: cur || fl ? 1 : 0, id: fl ? fl.id : 0, no, cut: fl && fl.cut ? fl.id : 0 }; const a = cur || best(); return { r: a ? [a.id, a.pr, a.k, a.again, cur ? 1 : 0, cur ? +Math.max(0, cur.end - now()).toFixed(2) : 0] : last ? [last, 9, '', 0, 2, 0] : 0, sk: skN }; },
  in(m) { const old = far; far = m; farT = now(); if (this.link === -1 && m.m === 2 && (!old || old.n !== m.n)) { sub = m.s; this.onsub(...(m.s || [])); } if (this.link === 1 && m.sk !== undefined && m.sk !== skSeen) { if (m.sk > skSeen && old) this.skip(); skSeen = m.sk; } },
  reset(link) { this.link = link; far = null; farT = -9; fl = null; no = 0; last = 0; skN = skSeen = 0; heard.clear(); this.clear(); },
};
const forget = x => { x.gone = 1; if (x.pre) x.pre.stop(.1); return false; };
const trace = (e, it, at) => { if (Vo.log) Vo.log.push([e, performance.timeOrigin + performance.now() + ((at || A.clock()) - A.clock()) * 1000, it.text, it.h.d || 0, it.v || '']); }; // pour les essais
function over() { const c = cur; if (c.h) trace('off', c, c.h.t1 && Math.min(c.h.t1, A.clock())); cur = null; last = c.id; const nx = q.find(x => x.pre); gap = nx ? 0 : now() + (c.v ? .35 : .22); subOff = now() + .35; heard.set(c.k, now()); }
function halt(f) { const c = cur; if (!c) return; if (c.h) c.h.stop(f); over(); gap = now() + f + .06; }
async function begin(it) {
  cur = it; q = q.filter(x => x !== it); if (it.go) it.go(); const t0 = now(); it.end = t0 + 8; heard.set(it.k, t0);
  let h = it.pre || null; if (!h && Vo.mode) { h = await A.voice(it.v ? '' : it.k, it.v); if (cur !== it) { if (h) h.stop(.02); return; } if (!h && A.ready() && !A.pending()) { Vo.miss.add(it.text); if (!it.v) h = A.synth(net(it.text)); } }
  it.h = h; if (h) trace('on', it, h.t0); it.end = now() + (h ? (h.t1 ? h.t1 - A.clock() : h.d) + .1 : it.sub ? 1.5 + it.text.length * .058 : 0); if (it.sub) show(it.w, it.text); if (it.grp === 'page' && h && h.t1) ahead(h.t1);
}
/* pendant un chargement, la page peut se figer : les lignes suivantes d'un même récit sont programmées d'avance, elles s'enchaînent toutes seules */
async function ahead(t) { for (const x of q.filter(x => x.grp === 'page')) { if (!x.pre) { const h = await A.voice(x.k, '', t + .3); if (!h) return; x.pre = h; if (x.gone) return h.stop(0); } t = x.pre.t1; } }
setInterval(() => Vo.tick(), 50);
