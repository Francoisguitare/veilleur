/* Premiers pas : on apprend en faisant, chacun à son rythme. Et le repère qui montre où aller. */
import { shown } from './logic.js';
import { PAS } from './dialogues.js';
const kb = (...k) => k.map(q => `<kbd>${q}</kbd>`).join('');
/* dev : 'touch' (téléphone), 'kb' (clavier et souris), 'k2' (flèches, joueur 2), 'pad' (manette) */
const HOW = {
  look: { touch: 'Glisse ton pouce sur la <b2>moitié droite</b2> de l’écran.', kb: 'Bouge la souris.', k2: `Flèches ${kb('←', '→')}`, pad: 'Stick droit.' },
  walk: { touch: 'Pose ton pouce à <b2>gauche</b2> de l’écran et pousse. Plus loin, tu cours.', kb: `${kb('Z', 'Q', 'S', 'D')} pour marcher, ${kb('Maj')} pour courir.`, k2: `Flèches ${kb('↑', '↓')}`, pad: 'Stick gauche.' },
  magic: { touch: 'Garde le doigt sur le <b2>rond de couleur</b2>, en bas à droite. Quand le cercle est plein, lâche.', kb: `Maintiens le <b2>clic gauche</b2> (ou ${kb('F')}). Quand le cercle est plein, relâche.`, k2: `Maintiens ${kb('Maj droite')}. Quand le cercle est plein, relâche.`, pad: `Maintiens ${kb('X')} (ou une gâchette). Quand le cercle est plein, relâche.` },
  go: { touch: 'Il montre où aller. Tout près, vise le point lumineux et touche <b2>Agir</b2>.', kb: `Il montre où aller. Tout près, vise le point lumineux et appuie sur ${kb('E')}.`, k2: `Il montre où aller. Tout près, vise le point lumineux et appuie sur ${kb('Entrée')}.`, pad: `Il montre où aller. Tout près, vise le point lumineux et appuie sur ${kb('A')}.` },
};
const T = { look: 'Regarde autour de toi', walk: 'Marche un peu', magic: 'Charge ta magie, puis relâche', go: 'Suis le losange' };
const L = ['look', 'walk', 'magic', 'go'];
export class Coach {
  constructor(v, o) { this.v = v; this.o = o; this.n = 0; this.seen = -1; this.D = { look: 0, walk: 0, magic: 0, go: 0 }; this.ok = 0; this.w = .8; this.end = 0; this.html = ''; v.coach.onclick = e => { if (e.target.closest('button')) this.skip(); }; }
  get step() { return this.end ? '' : L[this.n]; }
  get libre() { return this.dead || this.end > 0 || this.step === 'go'; } // il sait bouger : l'aventure peut commencer
  skip() { this.n = L.length; this.finish(); }
  finish() { this.end = 9; this.o.done(); }
  /* d : ce que le joueur vient de faire { yaw, dist, ch, fired, acted, next } */
  update(dt, d, dev) {
    const v = this.v; if (this.dead) return; if (this.w > 0) { this.w -= dt; return; }
    if (this.end) { this.end -= dt; if (this.end <= 0) { this.dead = 1; v.coach.className = 'coach'; v.pw.classList.remove('ask'); return; } return this.show(`<b>${this.o.role[0]}</b><p>${this.o.role[1]}</p>`, 0); }
    // tout compte dès le début, dans n'importe quel ordre : ce qui est déjà fait ne sera pas redemandé
    const D = this.D; D.look += Math.abs(d.yaw) / 1.5; D.walk += d.dist / 2.2; if (d.fired > .93) D.magic = 1; else if (D.magic < 1) D.magic = Math.min(.97, d.ch); if (d.acted || d.next) D.go = 1;
    if (!this.ok) { while (this.n < L.length && D[L[this.n]] >= 1 && this.seen !== this.n) this.n++; if (this.n >= L.length) return this.finish(); this.seen = this.n; if (D[L[this.n]] >= 1) { this.ok = .75; this.o.good(); } }
    else { this.ok -= dt; if (this.ok <= 0) { this.ok = 0; this.n++; if (this.n >= L.length) return this.finish(); return; } }
    v.pw.classList.toggle('ask', this.step === 'magic' && !d.ch && !this.ok); if (v.act) v.act.classList.toggle('ask', this.step === 'go' && v.tg && v.tg.ok);
    const j = L[this.n]; this.rt = (this.rt || 0) + dt; if (this.sd !== j || this.rt > (j === 'go' ? 45 : 24) && this.re < (j === 'go' ? 1 : 2)) { this.re = this.sd === j ? this.re + 1 : 0; this.sd = j; this.rt = 0; this.o.say(j, PAS[j][dev], () => !this.dead && this.step === j && !this.ok); } this.show(`<small>Premiers pas, ${this.n + 1} sur ${L.length}${dev === 'kb' || dev === 'pad' && !this.v.i ? `, ${kb('N')} pour passer` : ''}</small><b>${T[j]}</b><p>${HOW[j][dev].replaceAll('b2>', 'strong>')}</p>${j === 'go' ? '' : '<u><s></s></u>'}${dev === 'touch' ? '<button type="button" class="pe">Passer</button>' : ''}`, this.ok); const s = v.coach.querySelector('u s'); if (s) s.style.transform = `scaleX(${Math.min(1, this.ok ? 1 : D[j])})`;
  }
  show(h, ok) { const e = this.v.coach; if (h !== this.html) { this.html = h; e.className = 'coach'; e.innerHTML = h; void e.offsetWidth; } const c = 'coach on' + (ok ? ' ok' : ''); if (e.className !== c) e.className = c; const vis = this.v.ov ? 'hidden' : ''; if (e.style.visibility !== vis) e.style.visibility = vis; }
}

/* où le joueur i doit aller maintenant : [x, y, z, distance où le repère s'efface] ou null */
export function goalOf(act, S, i, pose) {
  const st = act.steps[S.st]; if (!st || S.end) return null; const O = act.objs, j = 1 - i, at = (id, r = 1.6) => { const o = O[id]; return o && shown(act, S, id) ? [o.p[0], (o.p[1] > 2.2 ? 1.6 : Math.max(.9, o.p[1])) + .45, o.p[2], r] : null; };
  const near = (ids, r = 3.2) => { let b = null, d = 1e9; for (const id of ids) { const p = at(id, r); if (!p) continue; const q = Math.hypot(p[0] - pose.x, p[2] - pose.z); if (q < d) { d = q; b = p; } } return b; };
  const mid = (ids, r) => { let x = 0, z = 0, n = 0; for (const id of ids) if (O[id]) { x += O[id].p[0]; z += O[id].p[2]; n++; } return n ? [x / n, 1.7, z / n, r] : null; };
  switch (S.hu && S.hu.some(c => c.s > 0 && c.s < 7) ? 'traque' : st.k) { // un hurleur d'abord
    case 'duo': case 'wind': { if (S.pl[i].h) return null; const w = [st.a, st.b].find(id => O[id].who === i); if (w) return at(w); const h = S.pl[j].h; return at(h === st.a ? st.b : h === st.b ? st.a : i ? st.b : st.a, 1.3); }
    case 'powers': { const id = st.ids.find(k => O[k].pw === i && !S.o[k]); return id ? at(id, 1.2) : null; }
    case 'winch': return S.pl[i].h ? null : S.d.l || S.pl[j].h === st.hold ? at(st.latch) : at(st.hold);
    case 'melody': return at(st.see[0] === i ? st.keys : st.src);
    case 'match': return S.pl[i].it ? mid(Object.values(st.items), 5) : near(Object.keys(st.items).filter(k => !S.o[k]), 4);
    case 'order': case 'choose': case 'switches': case 'mirrors': return near(st.ids, 4.5);
    case 'choice': return S.pl[i].h ? null : mid([st.a, st.b], 3);
    case 'dial': case 'take': case 'use': return at(st.o);
    case 'seal': { const o = O[st.o].p; return [o[0], 1.7, o[2], 6.5]; }
    case 'carry': return S.pl[i].it ? at(st.to, 1.3) : S.pl[j].it ? null : at(st.o);
    case 'cherche': { if (i === 1 || S.d.n === undefined) return null; const L = st.ids.filter(k => !S.o[k]); return near(L, 9); }
    case 'tuyaux': { const c = mid(st.ids, 4.2); return c; }
    case 'soleil': case 'balance': return at(st.o, 1.8);
    case 'socles': { const L = st.sc.filter((q, k) => !(S.d.p && S.d.p[k])); let b = null, d = 1e9; for (const q of L) { const e = Math.hypot(q[0] - pose.x, q[1] - pose.z); if (e < d) { d = e; b = [q[0], 1.2, q[1], 2.4]; } } return b; }
    case 'givre': return pose.z < st.z ? null : [0, 1.1, st.z - .6, 1.6];
    case 'bondes': { const L = st.ids.filter(k => !(S.o[k] >= 1)).map(k => act.objs[k].p).sort((a, b) => Math.hypot(a[0] - pose.x, a[2] - pose.z) - Math.hypot(b[0] - pose.x, b[2] - pose.z)); return L[0] ? [L[0][0], L[0][1], L[0][2], 1.6] : null; }
    case 'livres': { if (S.dt < 50) return null; const L = st.ids.filter(k => !S.o[k]).map(k => act.objs[k].p).sort((a, b) => Math.hypot(a[0] - pose.x, a[2] - pose.z) - Math.hypot(b[0] - pose.x, b[2] - pose.z)); return L[0] ? [L[0][0], L[0][1], L[0][2], 1.4] : null; }
    case 'cliche': case 'pose': return S.d.f ? null : S.d.r > 0 ? [(st.zone[0] + st.zone[2]) / 2, 1, (st.zone[1] + st.zone[3]) / 2, 1.2] : at(st.o, 1.4);
    case 'habille': return S.pl[i].it ? near(st.cams, 1.5) : S.pl[j].it ? near(st.cams, 1.5) : near(st.habits.filter(k => !S.o[k]), 1.4);
    case 'fuite': { const f = act.maree.F.findIndex(f => pose.z > f.z1 - .5); if (f < 0) return [0, 1.4, st.fin - 1, 1.2]; const F = act.maree.F[f]; return F.see === i ? [F.xs[S.o.v[f]], 1.6, F.z0 - .6, .8] : null; }
    case 'vanne': return S.pl[i].h ? null : near([st.a, st.b].filter(k => S.pl[j].h !== k), 1.2);
    case 'voies': return [i ? 2 : -2, 1.4, st.z - .8, .6];
    case 'relais': { const x = Math.sign(pose.x) || 1, l = st.rel.find(([g, l]) => !S.o[l] && O[l].p[0] * x > 0); return l ? at(l[1], 1.2) : [x * 2, 1.4, st.fin - 1, 1]; }
    case 'attends': return S.d.f ? null : [st.p[0], 1.4, st.p[1], 1];
    case 'formes': return near(st.ids.filter((k, n) => S.o[k] !== st.bon[n]), 1.6);
    case 'cage': return i ? at(st.o, 1.4) : [act.ombre.c[0] + Math.sin(st.a) * 4.9, 1, act.ombre.c[1] - Math.cos(st.a) * 4.9, 1.2];
    case 'appat': return S.o[st.arm] ? at(st.fin, 1.2) : S.d.q === i + 1 ? at(st.arm, 1.4) : S.d.q || i ? near(st.pend, 1.6) : at(st.cle, 1.2);
    case 'lecture': return (S.d.n || 0) % 2 === i && S.pl[i].h !== st.ids[i] ? at(st.ids[i], 1.2) : null;
    case 'prise': { const c = S.bt.find(c => c.k === 'no'); return c ? [c.x, .3, c.z, 1.6] : null; }
    case 'photo': { const p = act.objs[st.o].p; return [p[0], p[1], p[2], 1.4]; }
    case 'cause': { const ok = S.o[st.v] === st.ch.indexOf(st.bon) + 1; if (S.o.ep === i) return null; if (ok && st.cle) { const p = act.objs[st.cle].p; return [p[0], p[1], p[2], 1.2]; } return null; }
    case 'maitre': { const w = st.qui === 'ici' ? 1 - S.o.ep : S.o.ep; if (i !== w) return null; const L = st.fin ? [st.fin] : st.l.filter((x, k) => S.d.f && S.d.f[k] < 1), d = L.map(x => act.objs[x].p).sort((a, b) => Math.hypot(a[0] - pose.x, a[2] - pose.z) - Math.hypot(b[0] - pose.x, b[2] - pose.z))[0]; return d ? [d[0], d[1], d[2], 1.6] : null; }
    case 'mains': { const p = act.objs[S.o.ep === i ? st.b : st.a].p; return [p[0], p[1], p[2], 1.3]; }
    case 'maquette': { const q = S.pl[i], T = act.lab.tables[st.ops === 'q' ? 0 : 1]; const g = [T[0], 1.1, T[2], 1.2], p = st.p && [st.p[0], 1.6, st.p[1], 1.2]; if (Math.hypot(pose.x - T[0], pose.z - T[2]) < 1.7) return null; return st.un ? pose.z < -7.2 || i === 0 ? p : g : st.po === 'chasse' && pose.z > -21.6 ? p : g; }
    case 'garde': return S.pl[i].h ? null : S.pl[j].h === st.o ? null : at(st.o);
    case 'ronde': return st.p ? [st.p[0], 1.6, st.p[1], Math.min(1.2, st.r * .6)] : S.d.k ? [S.d.k[0], 1.7, S.d.k[1], 1.6] : null;
    case 'face': { const c = S.bt.find(c => c.s === 5); return c ? [c.x, 2.3, c.z, 1, 0] : null; }
    case 'traque': { let b = null, d = 1e9; for (const c of S.hu) if (c.s > 0 && c.s < 7) { const q = Math.hypot(c.x - pose.x, c.z - pose.z); if (q < d) { d = q; b = [c.x, 1.7, c.z, 5, 1]; } } return b; }
    case 'walk': return i === st.see ? null : at(st.latch);
    case 'goto': case 'exit': return [st.p[0], 1.6, st.p[1], Math.min(1.2, st.r * .6)];
    case 'calm': { let b = null, d = 1e9; for (const c of S.cr) if (c.s < 4) { const q = Math.hypot(c.x - pose.x, c.z - pose.z); if (q < d) { d = q; b = [c.x, 1.5, c.z, 3.5]; } } return b; }
  } return null;
}
/* mode seul : cette étape attend-elle l'autre personnage ? */
export function wantsOther(act, S, i) { const st = act.steps[S.st]; if (!st || S.end) return false; if (st.k === 'order') return st.who !== undefined && st.who !== i; if (st.k === 'dial') return st.turn !== i; if (st.k === 'walk') return st.see === i; return false; }
