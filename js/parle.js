/* Qui dit quoi, et quand. Il n'y a pas de narrateur : pendant la partie, les deux personnages s'expliquent tout eux-mêmes,
   ce qu'il faut faire, les indices, ce qu'ils voient, ce qu'ils ressentent. Le texte est dans dialogues.js, la file d'attente dans voice.js.
   « Pour tous » : calculé de la même façon sur les deux ordinateurs, dit une seule fois. « Pour soi » (who) : seulement chez le joueur concerné. */
import { DIT, SCENES } from './dialogues.js';
import { choix } from './dit.js';
import { Vo } from './voice.js';
import { wantsOther } from './coach.js';
import { isTouch as touch } from './render.js';
const { hypot, min } = Math;
let G = null, P = {}, T = {}; // la partie, ce qui a déjà été dit une fois pour toutes, et l'état du lieu
const encore = () => { const { a, st } = G.S; return () => G.S && G.S.a === a && G.S.st === st && !G.S.end; }; // tant qu'on en est à la même étape
const pair = () => G.S.fx[0] & 1, libres = () => !G.wait && !(G.other && G.other.co) && G.views.every(v => !v.co || v.co.libre); // libres : premiers pas terminés chez les deux joueurs
const AVANCE = new Set(['ok', 'take', 'half', 'name', 'door', 'accord', 'free', 'calm', 'tick']), A_DEUX = new Set(['duo', 'wind', 'choice']), LIRE = new Set(['order', 'switches', 'match', 'balance']);
const SUIVRE = new Set(['goto', 'exit', 'take', 'use']); // rien à deviner : il suffit de suivre le losange
const PAPOTE = new Set(['order', 'choose', 'melody', 'match', 'switches', 'mirrors', 'powers', 'duo', 'winch', 'dial', 'take', 'use', 'exit', 'goto', 'cherche', 'tuyaux', 'balance']);
/* on doit pouvoir fouiller une pièce tranquille : une simple remarque ne sort qu'après un vrai silence (en secondes), et une fois par lieu.
   Restent toujours dits : l'histoire, les consignes, les indices d'une énigme en cours, les appels à l'aide. Ce qu'on lit d'un regard reste écrit à l'écran. */
const SILENCE = { remarque: 14, oui: 5, roles: 3, pres: 16, bla: 32, aide: 5 };
/* devant un voile : [importance, secondes avant de redire, attente avant de parler] */
const VOILE = { v_go: [0, 2.2, 0], v_lache: [0, 2.2, 0], v_charge: [2, 30, .8], v_encore2: [1, 8, .5], v_encore1: [1, 8, .5], v_toi: [1.8, 12, .7], v_attends: [4, 28, 1.6] };
function voile(S, st) {
  const p = G.lv.objs[st.o].p, R = (st.r || 6) + 2.5, D = G.poses.map(q => hypot(q.x - p[0], q.z - p[2])), L = S.d.l || [-9, -9], [a, b] = G.poses.map(q => (q.ch || 0) > .85), moi = G.views[0].i;
  for (const i of [0, 1]) if (L[i] > 0 && S.dt - L[i] < 1.7) return D[1 - i] < R + 3 && !(G.solo && i === moi) ? ['v_lache', i] : null; // l'un a lâché : il presse l'autre
  const la = D.map(d => d < R); if (!la[0] && !la[1]) return null; if (!la[0] || !la[1]) return ['v_attends', la[0] ? 0 : 1];
  if (a && b || G.solo && (a || b)) return ['v_go', G.solo ? 1 - moi : pair()]; if (a || b) return ['v_toi', a ? 0 : 1];
  const r = st.n > 1 && S.d.n ? st.n - S.d.n : 0; return r ? ['v_encore' + min(2, r), r & 1] : ['v_charge', pair()];
}
const RIEN = { w: 1, again: 900, sil: SILENCE.remarque }; // une simple remarque, dont on peut se passer
/* ce que le joueur a sous les yeux, ou dans les mains → { k sujet, t ce qu'il en dit, w secondes d'attention, again, sil silence qu'il faut avant } */
function devant(v, st) {
  const S = G.S, i = v.i, D = G.lv.dit, g = v.tg; if (!st || v.ov || S.pl[i].c || S.end) return null;
  if (v.grip) return v.grip === 'free' || S.pl[1 - i].h || !A_DEUX.has(st.k) ? null : { k: 'tiens' + st.k, t: st.k === 'wind' ? DIT.tourne : st.k === 'choice' ? DIT.choisi : DIT.tiens, w: 1.1, again: 24, pr: 2.6 };
  if (!g) return v.vu ? { k: 'vu' + v.vu.join(), t: v.vu[2], ...(!LIRE.has(st.k) ? RIEN : v.vu[1] ? { w: .7, again: 16 } : { w: .9, again: 60, sil: 8 }) } : null; // un signe qu'on est seul à voir se dit tout de suite ; un simple nom, déjà écrit à l'écran, attend un silence
  if (g.id === 'free') return null; if (g.doc) return g.doc.read ? null : { k: 'lire' + g.doc.d.t, t: DIT.lire, ...RIEN }; if (g.shut) return { k: 'ferme', t: DIT.ferme, ...RIEN, w: .8, sil: 8, again: 90 };
  if (g.can !== true) return g.can.l ? { k: 'reste', t: DIT.resteici, w: .5, again: 60 } : /ton nom/.test(g.can) ? { k: 'pasnom', t: DIT.pasnom, w: .5, again: 20 } : /réagit pas à toi|ne répond qu|ne tourne que/.test(g.can) ? { k: 'pasatoi', t: st.dit.n && !i ? st.dit.n : DIT.pasatoi, w: .5, again: 25 } : null;
  if (st.k === 'choose') { const n = st.ids.indexOf(g.id); return n < 0 ? null : { k: 'choix' + S.d.n + '.' + n, t: choix(D.choix, i, n, st.rounds[S.d.n][i].includes(n)), w: .35, again: 8 }; }
  const t = D.objs[g.id]; return !t || st.k === 'wind' ? null : { k: t === DIT.pose ? 'pose' : 'o' + g.id, t, ...(t !== DIT.pose && LIRE.has(st.k) ? { w: .7, again: 25 } : RIEN) };
}

export const Parle = {
  raz(g) { G = g; P = { debut: 0, magie: [0, 0], libre: [0, 0], arrive: 0, accord: 0 }; this.lieu(); }, // une partie commence
  lieu(debut) { if (debut) P.debut = 1; T = { et: 0, pg: 0, sil: 0, aide: 0, chg: 4, bla: 0, sk: '', skT: 0, it: [0, 0], vb: 0 }; }, // on arrive dans un lieu ; debut : l'aventure est prise à son premier instant
  /* une étape finit, une autre commence : ce qu'ils en pensent, puis ce qu'il faut faire */
  etape(old, st) {
    const id = `${G.S.a}.${G.S.st}`, long = L => L.some(l => l.v) ? 90 : 35; T.et = T.pg = T.aide = 0; T.chg = 4; const suite = () => !(G.S && G.S.end); // une fois la fin choisie, on n'explique plus rien
    if (old && old.dit.f) Vo.scene(old.dit.f, { pr: 1, st: 1, ttl: long(old.dit.f), k: id + 'f', ok: suite }); if (!st) return;
    if (st.dit.a) Vo.scene(st.dit.a, { pr: 1, st: 1, ttl: long(st.dit.a), k: id + 'a', ok: suite }); Vo.scene(st.dit.d, { pr: 3, st: 1, ttl: 90, again: 6, k: id + 'd', grp: 'obj', ok: encore(), at: P.debut && !G.lv.n && !G.S.st ? libres : 0 });
  },
  /* touches H et R. À côté de l'hôte, l'invité lui passe la demande : une seule voix pour les deux */
  demande(quoi) { if (Vo.guest()) return G.dire([quoi]); this[quoi](1); },
  indice(voulu) { const st = G.step; if (!st || G.S.end) return; const o = { pr: voulu ? 1.5 : 3.5, st: 1, k: `${G.S.a}.${G.S.st}i`, force: 1, ttl: 12, ok: encore() }; T.pg = 0; st.dit.i ? Vo.scene(st.dit.i, o) : Vo.say(pair(), st.k === 'calm' ? DIT.indicecalme : DIT.sansindice, o); },
  redire() { const st = G.step; if (st && !G.S.end) Vo.scene(st.dit.d, { pr: 1.5, st: 1, k: `${G.S.a}.${G.S.st}d`, force: 1, ttl: 12, ok: encore() }); },
  /* ce qui arrive */
  evenement(k) { if (AVANCE.has(k)) T.pg = 0; const st = G.step, n = G.S.fx[0], ok = () => G.S && G.S.fx[0] === n; if (!st || T.et < .5) return; if (k === 'bad') Vo.say(pair(), DIT.rate, { pr: 2.2, k: 'rate', again: 14, ttl: 3, ok }); else if (k === 'ok' && st.k !== 'seal' && T.sil > SILENCE.oui) Vo.say(pair(), DIT.oui, { pr: 2.4, k: 'oui', again: 50, ttl: 2.5, ok }); },
  approche(st) { if (P.vu) return; P.vu = 1; if (!st || st.k !== 'calm') Vo.scene(SCENES.approche, { pr: 1, st: 1, ttl: 12, ok: () => G.S && G.S.cr.some(c => c.s < 4) }); },
  apaise(l) { if (l && l.t) Vo.scene([{ w: l.n, t: l.t, v: l.v }], { pr: 1, st: 1, ttl: 60, again: 20 }); },
  magie(i, c) { if (c < .9 || P.magie[i]) return; P.magie[i] = 1; if (P.debut && !G.lv.n) Vo.say(1 - i, DIT.waouh, { pr: 2.3, ttl: 4 }); },
  accord(old) { if (old && old.k === 'seal' && !old.dit.f) Vo.scene(SCENES['bravo' + (P.accord++ + +G.adv.id[1]) % 4] /* chaque aventure commence par un autre bravo */, { pr: 1, st: 1, ttl: 10 }); },
  /* les hurleurs : la première fois, on s'explique ; ensuite, un mot de temps en temps */
  hurle(c) { const n = P.hu = (P.hu || 0) + 1, ok = () => G.S && G.S.hu.some(q => q.id === c.id && q.s < 7); if (T.et > .5) Vo.drop('obj'); if (n > 3 && n % 3) return; // on n'en parle pas à chaque fois
    Vo.scene(n === 1 ? SCENES.hurle1 : n === 2 ? SCENES.hurle2 : SCENES['hurle' + (3 + n % 3)], { pr: 1, st: 1, ttl: 5, k: 'hurle', again: n < 3 ? 0 : 20, ok }); },
  touche(c, b) { const n = P.tc = (P.tc || 0) + 1, ok = () => G.S && G.S.hu.some(q => q.id === c.id && q.s < 7); if (n === 1) Vo.scene(SCENES.sonne1, { pr: 1.2, st: 1, ttl: 6, ok }); else if (n === 3) Vo.scene(SCENES.sonne2, { pr: 1.6, ttl: 5, ok }); else if (c.pv === 1) Vo.say(1 - b, DIT.presque, { pr: 2, k: 'presque', again: 25, ttl: 4, ok }); else if (n % 4 === 0) Vo.say(b, DIT.touche, { pr: 2.6, k: 'touche', again: 30, ttl: 3, ok }); },
  rate(i) { P.rt = (P.rt || 0) + 1; if (P.rt % 4 === 3) Vo.say(1 - i, DIT.zigzag, { pr: 1.8, k: 'zigzag', again: 45, ttl: 3, ok: () => G.S && G.S.hu.some(q => q.s > 0 && q.s < 7) }); },
  vaincu(c) { const n = P.vq = (P.vq || 0) + 1; if (n > 2 && n % 3) return; Vo.scene(n === 1 ? SCENES.vaincu1 : SCENES['vaincu' + (2 + n % 2)], { pr: 1.2, st: 1, ttl: 9, again: 12 }); },
  blesse(i, hp) { if (hp <= 0) return; Vo.scene(hp < 40 ? SCENES['mal' + i] : [[i, DIT.aie[i]], [1 - i, DIT.recule[1 - i]]], { pr: .5, k: 'aie', again: 7, ttl: 3 }); },
  reprise() { T.et = 0; Vo.clear && Vo.drop('obj'); Vo.scene(SCENES['reprise' + (P.rp = (P.rp || 0) + 1) % 2], { pr: 1, st: 1, ttl: 8 }); },
  cap(n) { const i = G.sim && G.sim.ia, v = G.step && G.step.dit.v; if (v && i >= 0) Vo.say(i, v[n], { pr: 1, k: 'cap', ttl: 2.5 }); },
  geant(i) { const g = G.step && G.step.dit.g; if (g) Vo.say(i, g, { pr: 1.2, k: 'geant', ttl: 12 }); },
  chute(i, vue) { if (vue) return Vo.scene(SCENES['vue' + i], { pr: 1, k: 'vue', again: 6, ttl: 4 }); const c = G.step && G.step.dit.c; if (c) Vo.say(i, c, { pr: 1, k: 'chute', again: 25, ttl: 4 }); },
  pris(i) { const j = 1 - i, tous = () => G.S.pl[0].c && G.S.pl[1].c; if (tous()) return Vo.scene(SCENES.deux, { pr: 0, again: 20, ttl: 3, ok: tous }); Vo.scene([[i, G.adv.pris[i]], [j, DIT[P.arrive++ % 2 ? 'arrive2' : 'arrive'][j]]], { pr: 0, k: 'pris' + i, again: 3, ttl: 5, ok: () => G.S.pl[i].c }); },
  libre(i) { if (T.rel > 0) return; Vo.scene(SCENES['libre' + i + (P.libre[i]++ ? 'b' : '')], { pr: 2, k: 'libre', again: 12, ttl: 5 }); },
  releve() { T.rel = 1; Vo.scene(SCENES.releve, { pr: 1, st: 1, again: 40, ttl: 8 }); },
  /* à chaque image : ce qui vient de la situation */
  tick(dt) {
    const S = G.S, st = G.step, [a, b] = G.poses; T.et += dt; T.pg += dt; T.rel = (T.rel || 0) - dt; T.sil = Vo.busy() ? 0 : T.sil + dt; if (!st || S.end) return;
    if (st.k === 'lecture' && S.d.p > 0 && P.lu !== S.a + '.' + S.d.n) { P.lu = S.a + '.' + S.d.n; Vo.say(S.d.n % 2, st.dit.l[S.d.n], { pr: .6, k: 'lecture', ttl: 5 }); }
    const pret = !P.debut || G.lv.n || S.st || libres(); if (!pret) T.pg = 0; const calme = pret && !S.cr.length && !S.hu.length && !S.pl.some(p => p.c || p.b) && !G.views.some(v => v.ov) && !G.wait, d = hypot(a.x - b.x, a.z - b.z), n = G.lv.n;
    { const s = st.k === 'seal' && !S.pl.some(p => p.c) ? voile(S, st) : null, k = s ? s[0] : ''; if (k !== T.sk) { T.sk = k; T.skT = 0; } if (s && T.skT < 90) { const [pr, again, w] = VOILE[k]; T.skT += dt; if (T.skT > w) { T.skT = 99; if (!pr) Vo.drop('obj'); /* ils ont compris : plus besoin d'expliquer */ Vo.say(s[1], DIT[k], { pr, k, again, ttl: pr ? 5 : .9, ok: () => T.sk === k }); } } }
    // le cadran : celui des deux qui garde la main dessus sent le bon chiffre, et le dit
    if (st.k === 'dial') { const c = G.lv.objs[st.o].p, f = 1 - st.turn, hit = () => { const D = G.S.d, q = G.poses[f]; return G.step === st && D.v === st.code[D.n] && hypot(c[0] - q.x, c[2] - q.z) < 3.3; }, h = hit(); if (h && !T.vb) Vo.drop('obj'), Vo.say(f, DIT.vibre, { pr: 0, k: 'vibre', again: 2.5, ttl: 1.2, ok: hit }); T.vb = h; }
    if (st.k === 'carry') for (const i of [0, 1]) { const it = S.pl[i].it; if (it && !T.it[i]) Vo.scene(SCENES['porte' + i], { pr: 2, k: 'porte', again: 50, ttl: 8, ok: () => G.S.pl[i].it }); T.it[i] = it; }
    // on cherche depuis un moment : un indice, puis un autre bien plus tard. Ensuite, seulement si on le demande
    if (T.aide < 2 && T.sil > SILENCE.aide && T.pg > (st.k === 'calm' ? [36, 130] : [80, 200])[T.aide] && !S.hu.length && (st.dit.i || SUIVRE.has(st.k) || st.k === 'calm' && S.cr.some(c => c.s && c.s < 4)) && !S.pl.some(p => p.c)) { T.aide++; this.indice(); }
    if (!calme) return; if (P.debut && !n && !P.roles && st.k !== 'seal' && T.et > 4 && T.sil > SILENCE.roles) { P.roles = 1; Vo.scene(SCENES.roles, { pr: 3.2, st: 1, ttl: 10 }); }
    if (n && !P.pres && T.et > 9 && T.sil > SILENCE.pres && d < 2.6) { P.pres = 1; Vo.scene(SCENES.pres, { pr: 4, ttl: 6 }); }
    if (T.bla < G.lv.dit.bla.length && T.et > 25 && T.sil > SILENCE.bla && d < 6.5 && PAPOTE.has(st.k) && !st.boss) Vo.scene(G.lv.dit.bla[T.bla++], { pr: 6, ttl: 5 });
  },
  /* à chaque image et pour chaque joueur : ce que dit son personnage de ce qu'il a devant lui */
  vue(v, dt) {
    const S = G.S, st = G.step, i = v.i, j = 1 - i, me = S.pl[i], O = S.pl[j], q = G.poses[i], o = G.poses[j], D = devant(v, st), k = D ? D.k : '';
    if (k !== v.pd) { v.pd = k; v.pt = 0; } else if (D && v.pt < 90 && (v.pt += dt) > D.w) { v.pt = 99; if (!(T.sil < D.sil)) Vo.say(i, D.t, { who: i, pr: D.pr ?? 5, sub: D.pr ? 1 : 0, k, again: D.again ?? 100, ttl: 3, ok: () => v.pd === k }); }
    // un objet qui murmure : un seul des deux l'entend
    const it = me.it && G.lv.objs[me.it], ot = O.it && hypot(o.x - q.x, o.z - q.z) < 3.2 && G.lv.objs[O.it], ear = x => x && x.say && (x.ear ?? 1) === i, hv = ear(it) ? it : ear(ot) ? ot : null;
    if (hv !== v.hv) { v.hv = hv; if (hv) Vo.scene([{ t: hv.say, v: hv.v }], { who: i, pr: 2, sub: 0, again: 9, ttl: 8, ok: () => v.hv === hv }); } if (it && it.say && !ear(it) && v.mu !== it) { v.mu = it; Vo.say(0, G.adv.muet, { who: i, pr: 2.5, k: 'muet', again: 40, ttl: 6 }); } if (!it) v.mu = null;
    if (v.lim > 2.9) Vo.say(i, DIT.mains, { who: i, pr: 2, k: 'mains', again: 14, ttl: 3 });
    if (G.solo && !v.ov && T.et > T.chg && T.sil > .5 && wantsOther(G.lv, S, i)) { const ok = encore(); T.chg = T.et + 45; Vo.say(j, touch ? DIT.changerT : DIT.changer, { pr: 3.5, st: 1, k: 'changer', again: 30, ttl: 6, ok: () => ok() && wantsOther(G.lv, G.S, v.i) }); }
    if (G.wait) { v.wt = (v.wt || 0) + dt; if (v.wt > 7) { v.wt = -90; Vo.say(i, DIT.attente, { who: i, pr: 4, again: 200, ok: () => G.wait }); } } else v.wt = 0;
  },
  /* premiers pas : l'autre personnage guide */
  pas(i, j, t, ok) { Vo.say(1 - i, t, { who: i, pr: j === 'go' ? 3.1 : 2.5, sub: 0, k: 'pas' + j + clefCourte(t), again: 12, ttl: 25, ok }); },
};
const clefCourte = t => (t[1] || t[0]).length; // une même consigne n'est pas dite deux fois quand les deux joueurs débutent ensemble
