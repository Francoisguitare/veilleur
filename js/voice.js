/* La voix des personnages : une seule réplique à la fois, même avec deux ordinateurs dans la même pièce.
   Chaque ordinateur range ses répliques par importance. Côte à côte, l'hôte tient la parole : il la prête à l'autre ordinateur
   pour ce qui ne concerne que l'autre joueur, et il lui confie ce que dit le personnage de l'autre joueur. Ainsi, chacun parle depuis son ordinateur. */
import * as A from './audio.js';
import { clef, net, aff } from './dit.js';
const now = () => performance.now() / 1000;
let q = [], cur = null, gap = 0, pause = 0, /* pause : un échange fini, on respire avant la consigne suivante */ uid = 0, last = 0, skN = 0, skSeen = 0; // file, réplique en cours, silence entre deux répliques
let far = null, farT = -9, fl = null, no = 0, turn = 0, ord = 0, ordN = 0, fait = 0; // l'autre ordinateur ; fl : parole prêtée (fl.it : réplique confiée) ; no : demande refusée (déjà dit) ; ord : la réplique confiée ; fait : la dernière reçue
let tk = 0, pub = 0, pubN = 0, priv = 0, off = 0; // sous-titres : celui de tous, celui de cet écran seulement
const heard = new Map(), fresh = (s = 3) => far && now() - farT < s, cle = l => l.v ? 'f:' + l.v : l.by + clef(l.text);
const rang = x => !x.sc.on ? x.pr : x.pr < 4 ? Math.min(x.pr, .9) : x.pr - .06, best = () => { let b = null; for (const x of q) if (!x.at && (!b || rang(x) < rang(b) || rang(x) === rang(b) && x.id < b.id)) b = x; return b; }; // un échange commencé se termine, sauf urgence ; un simple bavardage, lui, s'arrête dès qu'il y a mieux à dire
const paint = () => Vo.onsub(priv || pub), show = it => { const l = [it.by ?? -1, it.w || '', aff(it.text)]; if (it.pub) { pub = l; pubN++; priv = 0; } else priv = l; paint(); };

export const Vo = {
  mode: 2, // 2 : côte à côte ; 1 : à distance ; 0 : coupée
  link: 0, // 0 : un seul ordinateur ; 1 : hôte ; -1 : invité
  me: 0, // le personnage de ce joueur
  pause: false, // jeu en pause : on se tait, la suite attend
  miss: new Set(), log: null, onsub() { }, where: () => [0, 1, 0], // where : d'où vient la voix → [gauche-droite, force, écho]
  /* un ordinateur peut se figer quelques secondes (chargement) : l'invité ne se croit seul qu'après un long silence, l'hôte attend la fin prévue de la réplique prêtée */
  host() { return this.link === 1 && this.mode === 2 && fresh(); }, guest() { return this.link === -1 && fresh(12) && far.m === 2; },
  /* un échange : L = [[qui, texte], { w, t, v }…] (qui : 0 ou 1 ; v : enregistrement d'un autre personnage, w son nom).
     o : pr importance (0 = tout de suite, 6 = si rien d'autre), who joueur concerné (absent : pour tous), sub sous-titre, ok encore utile ?, cut 1 = couper net si ça ne sert plus,
         at attendre que…, grp famille, alone fait taire sa famille, k sujet, again secondes avant de redire le même sujet, force redire quand même, ttl attente maximale, st fait partie de l'histoire */
  scene(L, o = {}) {
    const I = (L || []).filter(Boolean).map(l => Array.isArray(l) ? { by: l[0], text: l[1] } : { text: l.t, v: l.v, w: l.w }).filter(l => net(l.text)), sub = o.sub ?? 1; if (!I.length) return;
    const pour = o.who === undefined, k = o.k || cle(I[0]), again = o.force ? 0 : o.again ?? 45, t = now(); if (pour && this.guest() || !this.mode && !sub) return;
    if (again && (heard.get(k) ?? -1e9) > t - again || q.some(x => x.k === k) || cur && cur.k === k || fl && fl.k === k) return;
    if (o.grp && o.alone) this.drop(o.grp); const sc = { on: 0 }; for (const l of I) q.push({ id: ++uid, key: cle(l), k, sc, ...l, pub: pour, pr: o.pr ?? 3, sub, ok: o.ok, cut: o.cut, at: o.at, grp: o.grp, again, t, t0: t, ttl: o.ttl ?? 30, st: o.st });
  },
  /* une seule réplique ; t : le texte, ou la paire [dit par 0, dit par 1] */
  say(by, t, o) { this.scene([[by, Array.isArray(t) ? t[by] : t]], o); },
  drop(grp) { q = q.filter(x => x.grp !== grp || forget(x)); if (cur && cur.grp === grp) halt(.2); },
  clear(keep) { const g = x => keep === 2 ? x === cur : keep && x.st; /* 2 : on laisse finir la phrase, rien de plus */ q = q.filter(x => g(x) || forget(x)); if (cur && !g(cur)) halt(.3); if (!keep) { fl = null; no = 0; pub = priv = 0; pubN++; paint(); } },
  skip() { if (cur) halt(.12); else if (fl) fl.cut = 1; else if (this.guest()) skN++; },
  /* clé de la réplique qu'on entend en ce moment, ici ou sur l'autre ordinateur */
  key() { return cur ? cur.key : this.guest() && far.c || ''; },
  /* une histoire ou une consigne est-elle en train d'être dite ? */
  telling() { return !!(cur && cur.st || fl && fl.st || q.some(x => x.st && !x.at) || this.guest() && far.t); }, busy() { return !!(cur || fl || q.some(x => !x.at) || this.guest() && far.b); },
  tick() {
    const t = now(), G = this.guest(), H = this.host(); if (this.pause) { if (cur) halt(.2, 1); if (pub || priv) { pub = priv = 0; pubN++; paint(); } for (const x of q) { x.t += t - (tk || t); x.t0 += t - (tk || t); } tk = t; return; } tk = t; for (const x of q) if (x.at) { if (x.at() || t - x.t0 > 60) x.at = 0; else x.t = t; }
    q = q.filter(x => t - x.t < x.ttl + (x.sc.on ? 40 : 0) && !(x.ok && !x.ok()) && !(G && x.pub) || forget(x)); const urg = q.some(x => x.pr === 0);
    if (cur) { const c = cur; if (c.h && c.h.over || t > c.end) over(); else if (c.ok && c.cut && !c.ok()) halt(.15); else if (urg && c.pr >= 2) halt(.15, 1); else if (G && (far.cut === c.id || far.id !== c.id)) halt(.15); else if (c.h && c.h.place) c.h.place(this.where(c)); }
    if (t > off && !(cur && cur.sub)) { if (priv) { priv = 0; paint(); } if (pub && !G && !(fl && fl.it)) { pub = 0; pubN++; paint(); } }
    if (this.link !== 1) fl = null; if (fl) suivre(t, urg); A.duck(cur || fl || G && far.b ? 1 : 0); if (cur || fl) return;
    if (G) {
      const o = far.o; if (o && far.id === -o[0] && o[0] !== fait && t - farT < 1) { fait = o[0]; begin({ id: -o[0], key: o[1] + clef(o[2]), k: '', by: o[1], text: o[2], pr: o[3], st: o[4], sc: { on: 1 }, pub: 1, sub: 0 }); return; }
      const a = best(); if (a && far.no === a.id) { heard.set(a.k, t); q = q.filter(x => x.sc !== a.sc); } else if (a && far.id === a.id && t - farT < 1) begin(a); return;
    }
    if (t < gap) return; const a = best(), r = H && far.r && far.r[4] === 0 && far.r[0] !== no ? far.r : null; if (t < pause && a && rang(a) >= 3 && a.grp !== 'page' && !(r && r[1] < 3)) return;
    if (r) { if (r[3] && (heard.get(r[2]) ?? -1e9) > t - r[3]) no = r[0]; else if (!a || r[1] < rang(a) || r[1] === rang(a) && turn) { turn = 0; fl = { id: r[0], k: r[2], pr: r[1], until: t + 2.5 }; return; } }
    if (a) { turn = 1; if (H && far.a && a.pub && a.by === 1 - this.me && a.grp !== 'page' && !a.ici) confier(a, t); else begin(a); }
  },
  /* liaison : ce que chaque ordinateur dit à l'autre, quinze fois par seconde */
  out() {
    if (this.link === 1) return { m: this.mode, n: pubN, s: pub, c: cur && cur.pub ? cur.key : fl && fl.it ? fl.it.key : '', b: cur || fl ? 1 : 0, id: fl ? fl.id : 0, no, cut: fl && fl.cut ? fl.id : 0, o: fl && fl.it ? ord : 0, t: this.telling() ? 1 : 0 };
    const a = cur || best(); return { r: a ? [a.id, cur ? a.pr : rang(a), a.k, a.sc.on ? 0 : a.again, cur ? 1 : 0, cur ? +Math.max(0, cur.end - now()).toFixed(2) : 0] : last ? [last, 9, '', 0, 2, 0] : 0, sk: skN, a: this.mode && A.live() ? 1 : 0 };
  },
  in(m) { const old = far; far = m; farT = now(); if (this.link === -1 && m.m === 2 && (!old || old.n !== m.n)) { pub = m.s; paint(); } if (this.link === 1 && m.sk !== undefined && m.sk !== skSeen) { if (m.sk > skSeen && old) this.skip(); skSeen = m.sk; } },
  reset(link) { this.link = link; far = null; farT = -9; fl = null; no = last = fait = ord = 0; skN = skSeen = 0; heard.clear(); this.clear(); },
};
/* l'hôte confie une réplique à l'autre ordinateur ; si elle ne part pas, il la dira lui-même */
function confier(a, t) { q = q.filter(x => x !== a); a.sc.on = 1; heard.set(a.k, t); ord = [++ordN, a.by, aff(a.text), a.pr, a.st ? 1 : 0]; fl = { id: -ordN, k: a.k, it: a, pr: a.pr, st: a.st, until: t + 1.6 }; if (a.sub) show(a); }
function suivre(t, urg) {
  const r = far && far.r, live = fresh(1), mien = live && r && r[0] === fl.id, it = fl.it; if (it && it.ok && it.cut && !it.ok()) fl.cut = 1; if (urg && fl.pr >= 2 && !fl.cut) fl.cut = fl.re = 1;
  if (mien && r[4] === 1) { fl.on = 1; fl.until = farT + Math.min(45, r[5]) + .7; } const fini = mien && r[4] === 2 || live && !mien && (fl.on || !it), perdu = Vo.mode !== 2 || t > fl.until; if (!fini && !perdu && !(fl.cut && !fl.on && it)) return;
  const f = fl; fl = null; gap = t + (it && q.some(x => x.sc === it.sc) ? .08 : .28); if (f.on) heard.set(f.k, t); if (!it) return; off = t + .35;
  if (!f.on && !f.cut) { it.ici = 1; it.t = t; q.push(it); gap = t + .4; } else if (f.re && it.st && !it.re) { it.re = 1; it.t = t; q.push(it); }
}
const forget = x => { x.gone = 1; if (x.pre) x.pre.stop(.1); return false; };
const trace = (e, it, at) => { if (Vo.log) Vo.log.push([e, performance.timeOrigin + performance.now() + ((at || A.clock()) - A.clock()) * 1000, it.text, it.h.d || 0, it.v || '', it.by ?? -1]); }; // pour les essais
function over() { const c = cur; if (c.h) trace('off', c, c.h.t1 && Math.min(c.h.t1, A.clock())); cur = null; last = c.id; const nx = q.find(x => x.pre), sc = q.some(x => x.sc === c.sc); gap = nx ? 0 : now() + (sc ? c.v ? .35 : .16 : .4); pause = sc ? 0 : now() + 1.5; off = now() + .35; if (c.k) heard.set(c.k, now()); }
function halt(f, re) { const c = cur; if (!c) return; if (c.h) c.h.stop(f); over(); if (re && c.st && !c.re) { c.re = 1; c.h = c.pre = null; c.t = now(); q.push(c); } gap = now() + f + .06; }
async function begin(it) {
  cur = it; q = q.filter(x => x !== it && (!it.pr || !x.sc.on || x.sc === it.sc || x.pr < 4 || forget(x))); const t0 = now(); it.sc.on = 1; it.end = t0 + 8; if (it.k) heard.set(it.k, t0); const nx = q.find(x => x.sc === it.sc); if (nx && !nx.v && Vo.mode) A.vocal(nx.key);
  let h = it.pre || null; if (!h && Vo.mode) { h = await A.voice(it.v ? '' : it.key, it.v, 0, it.v ? null : Vo.where(it)); if (cur !== it) { if (h) h.stop(.02); return; } if (!h && A.ready() && !A.pending()) { Vo.miss.add((it.by ?? '') + '|' + it.text); if (!it.v) h = A.synth(net(it.text)); } }
  it.h = h; if (h) trace('on', it, h.t0); it.end = now() + (h ? (h.t1 ? h.t1 - A.clock() : h.d) + .1 : it.sub ? 1.5 + aff(it.text).length * .058 : 0); if (it.sub) show(it); if (it.grp === 'page' && h && h.t1) ahead(h.t1);
}
/* pendant un chargement, la page peut se figer : les répliques suivantes d'un même récit sont programmées d'avance, elles s'enchaînent toutes seules */
async function ahead(t) { for (const x of q.filter(x => x.grp === 'page')) { if (!x.pre) { const h = await A.voice(x.key, '', t + .24, Vo.where(x)); if (!h) return; x.pre = h; if (x.gone) return h.stop(0); } t = x.pre.t1; } }
setInterval(() => Vo.tick(), 50);
