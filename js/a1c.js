/* Aventure 1, les neuf peurs (1) : « Celles qui ne bougent pas » (l'atelier de couture) et « La Veilleuse » (le quartier des petits) */
import { X } from './props.js';
import { batisse, labFixe } from './batisse.js';
const MOON = [.42, .56, .85], { PI, sin, cos } = Math, HP = PI / 2;
const ampoule = (B, x, z, y, top, i, c) => B.at(x, 0, z, 0, () => X.bulb(B, y, top, i, c));
/* rouleaux d'étoffe debout ou couchés sur une étagère */
const TEINTES = [[.24, .28, .46], [.46, .16, .14], [.52, .48, .36], [.22, .34, .26], [.60, .44, .20], [.34, .30, .34], [.75, .70, .58]];
function etoffes(B, w = 1.8, h = 2.1, d = .42) { for (const e of [-1, 1]) B.box('bois', e * (w / 2 - .02), 0, 0, .04, h, d, { bv: .005 }); B.box('bois', 0, 0, -d / 2 + .01, w - .04, h, .018, { bv: .002 }); for (let k = 0; k < 4; k++) { const y = .10 + k * (h - .16) / 3.02; B.box('bois', 0, y - .03, 0, w - .05, .028, d - .02, { bv: .004 }); if (k === 3) break; for (let x = -w / 2 + .14; x < w / 2 - .10;) { const r = .055 + B.r() * .030, n = B.r() < .28 ? 0 : 1; if (n) B.T(TEINTES[B.r() * 7 | 0], () => B.at(x, y + r, -d / 2 + .02, 0, () => { B.lathe('lin', [[r * .30, 0], [r * .96, .001], [r, .006], [r, d - .03], [r * .96, d - .025], [r * .30, d - .024]], 18); const bo = .02 + B.r() * .05; B.sheet('lin', (u, v) => [r - .004 + .004 * sin(u * 9), -v * (r + bo), .01 + u * (d - .05)], 8, 4, { dbl: 1, su: .3, sv: .1 }); }, 1, HP)); x += r * 2 + .012; } } B.solid(0, 0, w, d + .06, true); }
/* portant chargé de manteaux d'enfants : on ne voit pas au travers */
function portant(B, w) { B.bar('fer', [-w / 2, 1.66, 0], [w / 2, 1.66, 0], .014, 10); for (const e of [-1, 1]) { B.bar('fer', [e * (w / 2 - .04), 0, 0], [e * (w / 2 - .04), 1.67, 0], .014, 10); B.bar('fer', [e * (w / 2 - .04), .03, -.24], [e * (w / 2 - .04), .03, .24], .013, 8); }
  for (let x = -w / 2 + .16, i = 0; x < w / 2 - .12; x += .118 + B.r() * .03, i++) { const c = TEINTES[(B.r() * 7) | 0].map(v => v * (.55 + B.r() * .25)), l = .92 + B.r() * .30, p = B.r() * 6, tw = (B.r() - .5) * .3; B.at(x, 1.62, 0, tw, () => { B.bar('fer', [0, .04, 0], [0, -.02, 0], .003, 5); B.T(c, () => { B.sheet('lin', (u, v) => { const a = u * 2 * PI, k = .30 + .70 * Math.min(1, v * 5), q = 1 + .10 * sin(a * 7 + p) * v; return [cos(a) * (.036 + .020 * v) * q, -.02 - v * l - .05 * Math.abs(sin(a)) * (1 - v), sin(a) * (.19 + .05 * v) * k * q]; }, 18, 5, { dbl: 1, su: .9, sv: l }); for (const s of [-1, 1]) B.tige('lin', [[0, -.07, s * .18], [.012, -.22, s * .235], [.01, -.46, s * .245], [.02, -.60, s * .235]], [.044, .046, .042, .046], 7); }); }); } B.solid(0, 0, w, .5, true); }
/* patrons de papier épinglés au mur, et grande table de coupe */
const patrons = (B, w, h, n) => { for (let i = 0; i < n; i++) { const x = (B.r() - .5) * w, y = (B.r() - .5) * h, s = .20 + B.r() * .22, p = B.r() * 6; B.at(x, y, .006 + i * .002, 0, () => B.T([.62, .50, .32], () => B.sheet('lin', (u, v) => { const a = u * 2 * PI, r = v * s * (1 + .25 * sin(a * 2 + p) + .12 * sin(a * 3 + p * 2)); return [cos(a) * r * .72, sin(a) * r, .004 * sin(a * 3)]; }, 30, 2, { su: .1, sv: .1 })), 1, 0, (B.r() - .5) * .8); } };
const socle = (B, x, z) => B.at(x, 0, z, 0, () => { B.lathe('bois', [[.62, 0], [.62, .045], [.60, .058], [.585, .062], [.585, .075], [.001, .076]], 48); B.tore('laiton', 0, 0, 0, .001, .001, 4, 4); });
const psyche = (B, w = .74, h = 1.62) => { X.mirror(B, w, h); };
/* paravent d'hôpital : trois panneaux de toile sur des cadres de fer */
function paravent(B, h = 1.85) { let x = -.92, z = 0; const P = [[.62, .34], [.62, -.38], [.62, .30]]; for (const [l, a] of P) { const x1 = x + cos(a) * l, z1 = z + sin(a) * l; for (const [u, v] of [[x, z], [x1, z1]]) { B.bar('fer', [u, .06, v], [u, h, v], .012, 8); B.ball('fer', u, .035, v, .026, .026, .026, 10); } for (const y of [.18, h - .04]) B.bar('fer', [x, y, z], [x1, y, z1], .009, 7); const a0 = x, b0 = z; B.T([.78, .80, .78], () => B.sheet('lin', (u, v) => { const t = .04 + u * .92, k = .012 * sin(u * 34) * (.4 + .6 * Math.abs(v - .5) * 2); return [a0 + (x1 - a0) * t - sin(a) * k, .20 + v * (h - .26), b0 + (z1 - b0) * t + cos(a) * k]; }, 36, 3, { dbl: 1, su: .8, sv: 1.6 })); x = x1; z = z1; } B.solid(0, .02, 1.80, .34, true); }
const PENDERIE = (x, z, ry) => ({ k: 'cachette', p: [x, 0, z], ry, t: 'Te cacher dans la penderie', r: 1.9, hold: 1, cache: 1, col: [1.12, .62] });
const RONDE = [[0, -14.9], [4.4, -14.9], [4.4, -24.4], [0, -24.4], [0, -14.9], [-4.4, -14.9], [-4.4, -24.4], [0, -24.4]];
const pupitre = B => { X.table(B, 1.5, .52, .76); B.at(0, 0, .58, 0, () => X.bench(B, 1.4)); };
/* la même école, deux fois : ox, son décalage ; now : aujourd'hui, en ruine */
function ecole(B, ox, now, act) {
  const G = now ? [1, .74, .42] : [1, .82, .52], SOL = now ? MOON : [1, .74, .44], i = now ? .45 : 5, w = now ? { wall: 'platre', wains: 1.1, wm: 'planches', ceil: 'platre' } : { wall: 'uni', wains: 1.1, wm: 'bois', ceil: 'uni' }, fl = now ? 'planches' : 'parquet', X0 = x => ox + x;
  if (now) B.open(0, 0, 1.6, 2.4); for (const z of [-9.14, -9.4]) B.open(X0(0), z, 1.2, 2.2); for (const z of [-13.74, -14]) B.open(X0(0), z, 1.6, 2.4); for (const z of [-25.74, -26]) B.open(X0(3.6), z, 1.2, 2.2); if (now) B.open(5, -2.4, 1.2, 2.2, { dir: 'z' });
  const F = (x, z, dir) => B.open(X0(x), z, 1.5, 1.9, { y: 1.15, k: 'win', i, c: SOL, dir }); F(5, -4.6, 'z'); F(5, -7.4, 'z'); for (const z of [-16.4, -19.6, -23.0]) if (z !== -19.6 || 1) F(z === -19.6 ? -6 : 6, z === -19.6 ? -20.6 : z === -16.4 ? -15.6 : -23.4, 'z'); F(-5, -28.0, 'z');
  B.T(now ? [1, 1, 1] : [.60, .62, .47], () => { B.room(X0(-5), -9.14, X0(5), 0, { h: 3.5, floor: now ? fl : 0, ...w, ceil: now ? 0 : w.ceil, nm: 'Classe' }); B.room(X0(-5), -13.74, X0(5), -9.4, { h: 3.0, floor: now ? 'damier' : 0, ...w, nm: 'Couloir' }); B.room(X0(-6), -25.74, X0(6), -14, { h: 3.5, floor: now ? fl : 0, ...w, nm: 'Étude' }); B.room(X0(-5), -30, X0(5), -26, { h: 3.0, floor: now ? fl : 0, ...w, nm: 'Bureau du Maître' }); }); if (!now) { B.floor(fl, 35, -9.14, 45, 0); B.floor('damier', 35, -13.74, 45, -9.4); B.floor(fl, 34, -25.74, 46, -14); B.floor(fl, 35, -30, 45, -26); }
  const L = (x, y, z, k, r) => B.light(X0(x), y, z, now ? G : [1, .86, .62], now ? k * .55 : k * .95, r), P = (x, z, a, f, s) => B.at(X0(x), 0, z, a, f, s);
  if (!now) { L(0, 3.0, -4.6, 5.5, .2); L(0, 2.6, -11.6, 3.2, .15); L(-2.6, 3.0, -18, 4.6, .2); L(2.6, 3.0, -22, 4.6, .2); L(0, 2.6, -28, 3.6, .15); for (const [x, y, z] of [[0, 3.5, -4.6], [0, 3.0, -11.6], [-2.6, 3.5, -18], [2.6, 3.5, -22], [0, 3.0, -28]]) P(x, z, 0, () => { B.bar('laiton', [0, y - .55, 0], [0, y, 0], .009, 8); B.lathe('laiton', [[.05, y - .56], [.055, y - .52], [.012, y - .50]], 20); B.T([3.4, 3.0, 2.3], () => B.ball('uni', 0, y - .70, 0, .15, .15, .15, 24)); }); }
  else { ampoule(B, -1.0, -2.2, 2.4, 3.5, 2.2, G); ampoule(B, -1.6, -10.3, 2.4, 3.0, 2.0, G); ampoule(B, -2.4, -19.6, 2.4, 3.5, 2.4, G); ampoule(B, 3.0, -23.6, 2.4, 3.5, 2.0, G); ampoule(B, 1.4, -28.0, 2.3, 3.0, 2.2, G); }
  // la classe : tableau, estrade, pupitres
  const noir = (x, y, z, a, w, h) => B.at(X0(x), y, z, a, () => { B.T([.026, .040, .034], () => B.box('uni', 0, 0, .012, w, h, .024, { bv: 0 })); B.T([.060, .078, .070], () => { for (let i = 0; i < 5; i++) B.sheet('uni', (u, v) => [(-.36 + i * .18 + (u - .5) * .20) * w + .03 * sin(v * 5 + i), h * (.12 + .74 * v), .0248], 2, 5, { dbl: 1 }); }); B.cadre('bois', -w / 2, 0, w / 2, h, .02, [[0, 0], [.004, .022], [.02, .03], [.045, .026], [.05, 0]]); B.box('bois', 0, -.055, .06, w, .02, .09, { bv: .004 }); for (let i = 0; i < 3; i++) B.T([[.95, .95, .92], [.95, .7, .7], [.75, .85, .95]][i], () => B.bar('uni', [-w * .3 + i * .16, -.027, .07], [-w * .3 + i * .16 + .06, -.027, .075], .006, 7)); });
  noir(-3.0, 1.0, -9.12, 0, 2.5, 1.25); noir(3.0, 1.0, -9.12, 0, 2.2, 1.25);
  const D = [[-2.2, -3.2, 0], [-2.2, -5.4, 0], [2.2, -3.2, 0], [2.0, -5.0, 0]]; D.forEach(([x, z], i) => { if (now && i === 1) P(x, z + .1, .35, () => B.at(0, .35, 0, 0, () => X.table(B, 1.5, .52, .76), 1, .9)); else P(x, z, now ? .05 * sin(i * 7) : 0, () => pupitre(B)); }); P(-1.9, -7.7, 0, () => { X.table(B, 1.3, .6, .78); });
  if (!now) { P(-1.9, -7.7, 0, () => { B.at(-.35, .78, 0, .2, () => X.papers(B, .3, .2, 3)); }); P(-1.9, -8.45, 0, () => X.chair(B)); for (const [x, z] of [[-2.5, -3.2], [-1.9, -5.4], [2.4, -5.0]]) P(x, z, .1, () => B.at(0, .76, 0, 0, () => X.papers(B, .3, .2, 2))); P(4.6, -8.5, 0, () => X.stove(B), .55); }
  else { P(-2.9, -8.3, 1.9, () => X.chair(B, 'bois', 1)); P(1.1, -7.6, .6, () => X.papers(B, 1.6, 1.4, 12)); P(4.3, -8.5, .3, () => X.crate(B, .5)); P(-4.3, -5.0 + 1.6, .7, () => X.chair(B, 'bois', 1)); }
  // le couloir : patères, bancs, les croix du plafond
  for (const x of now ? [-3.1, 0] : [-3.1, 0, 3.1]) B.box('bois', X0(x), 2.72, -11.57, .26, .28, 4.34, { bv: .012 }); P(2.6, -9.75, 0, () => X.bench(B, 2.0)); P(2.6, -9.42, 0, () => { B.box('bois', 0, 1.55, .02, 2.2, .12, .035, { bv: .006 }); for (let i = 0; i < 6; i++) { const x = -.9 + i * .36; B.tige('laiton', [[x, 1.61, .03], [x, 1.60, .09], [x, 1.63, .12]], [.007, .006, .009], 8); if (now ? i === 4 : i % 5 !== 2) B.T([[.10, .14, .26], [.30, .06, .06], [.12, .20, .12], [.24, .18, .10]][i % 4], () => B.sheet('velours', (u, v) => [x + (u - .5) * (.10 + .16 * v) + .01 * sin(v * 9), 1.60 - v * .78, .06 + .05 * sin(u * PI) + .012 * sin(u * 19) * v], 18, 12, { dbl: 1, su: .4, sv: .8 })); } });
  // la salle d'étude
  for (const x of [-2.3, 2.3]) for (const z of [-16.8, -19.6, -22.4]) P(x, z, now ? .07 * sin(x * 3 + z) : 0, () => pupitre(B)); noir(-5.98, .95, -17.6, HP, 2.1, 1.25); noir(5.98, .95, -21.0, -HP, 2.1, 1.25); noir(-2.6, .95, -25.72, 0, 2.1, 1.25);
  for (const [x, z, a] of [[-5.88, -16.0, HP], [5.88, -17.6, -HP], [-5.88, -23.6, HP], [.6, -25.6, 0]]) P(x, z, a, () => X.radiator(B, .95)); if (now) { P(1.2, -20.6, 0, () => X.papers(B, 2.6, 3.0, 16)); P(5.2, -15.0, .5, () => X.chair(B, 'bois', 1)); P(-5.2, -25.0, 0, () => X.crate(B, .6)); }
  // le bureau du Maître : règles au mur, registres, une seule chaise
  P(2.6, -28.2, 0, () => { X.table(B, 1.7, .8, .78); B.at(-.5, .78, .1, .3, () => X.papers(B, .4, .3, 5)); }); P(2.6, -29.0, 0, () => X.chair(B)); P(-3.9, -29.75, 0, () => X.shelf(B, 1.8, 2.2, .4, 'books')); P(4.72, -27.4, -HP, () => X.shelf(B, 1.4, 2.2, .4, 'boxes')); for (let i = 0; i < 7; i++) if (!now || i % 3) B.at(X0(1.5 + i * .16), 1.55 + (now ? .02 * sin(i * 5) : 0), -29.97, 0, () => B.T([.78, .58, .32], () => B.box('bois', 0, 0, 0, .034, .62, .01, { bv: .001 })), 1, 0, now && i === 4 ? .3 : 0);
  if (now) { // planches clouées aux fenêtres, feuilles mortes sous le trou
    for (const [x, z, a] of [[5, -4.6, -HP], [5, -7.4, -HP], [6, -15.6, -HP], [6, -23.4, -HP], [-6, -20.6, HP], [-5, -28, HP]]) B.at(x, 0, z, a, () => B.T([.5, .44, .38], () => { for (const [y, k] of [[1.35, .10], [1.95, -.14], [2.55, .06]]) B.at(0, y, .05, 0, () => B.box('planches', 0, 0, 0, 1.75, .17, .03, { bv: .004 }), 1, 0, k); }));
    B.T([.44, .30, .14], () => { for (let i = 0; i < 90; i++) { const a = B.r() * 6.28, d = B.r() ** .6 * 2.6, x = Math.max(-4.8, Math.min(4.8, 3.2 + cos(a) * d)), z = Math.max(-8.9, Math.min(-3.4, -6.4 + sin(a) * d)), k = B.r() * 6; B.at(x, .012 + B.r() * .01, z, k, () => B.sheet('uni', (u, v) => [(u - .5) * .07 * sin(PI * v), .012 * sin(PI * u) * B.r(), v * .11], 3, 4, { dbl: 1 })); } });
    B.light(3.4, 4.2, -6.3, [.45, .60, 1], 9, .5); }
  if (now) { const [a, b, c, d] = [2.1, -7.6, 4.7, -5.0]; B.ceil('platre', -5, -9.14, a, 0, 3.5); B.ceil('platre', c, -9.14, 5, 0, 3.5); B.ceil('platre', a, -9.14, c, b, 3.5); B.ceil('platre', a, d, c, 0, 3.5); }
}
export default {
  atelier: {
    id: 'a1-10', title: 'Celles qui ne bougent pas', amb: 'maison', rode: 0, start: [[-.6, -1.3, 0], [.6, -1.3, 0]], fog: [.018, 0x0b0d12], env: .8,
    build(B) {
      const G = [1, .74, .42]; B.sun = { d: [.62, -.58, -.12], c: MOON.map(v => v * 2.2), soft: .028 };
      B.open(0, 0, 1.2, 2.2, { fm: 'bois' }); for (const z of [-3, -7.2, -11.4]) B.open(-6.4, z, 1.7, 2.5, { y: 1.0, k: 'win', i: .5, c: MOON, dir: 'z', nx: 4, ny: 6, fm: 'fer' }); for (const z of [-15.5, -15.7]) B.open(0, z, 1.6, 2.4); for (const z of [-28, -28.2]) B.open(3, z, 1.2, 2.2); for (const z of [-42, -42.2]) B.open(-2.4, z, 2.2, 2.5, { nof: 1 }); B.open(0, -66, 1.2, 2.2);
      B.room(-6.4, -15.5, 6.4, 0, { h: 4.0, floor: 'parquet', wall: 'enduit', ceil: 'platre', wains: 1.15, wm: 'bois', nm: 'Atelier de couture' });
      B.room(-5.6, -28, 5.6, -15.7, { h: 3.6, floor: 'parquet', wall: 'papier2', ceil: 'platre', wains: 1.05, nm: 'Salon d’essayage' });
      B.room(-6.4, -42, 6.4, -28.2, { h: 3.3, floor: 'planches', wall: 'enduit', ceil: 'platre', bare: 1, nm: 'Salle des machines' });
      B.room(-4.4, -66, 4.4, -42.2, { h: 3.0, floor: 'planches', wall: 'enduit', ceil: 'platre', wains: 1.1, wm: 'planches', flat: 1, nm: 'Vestiaire des manteaux' });
      // atelier : longues tables de coupe, machines sous housse, rouleaux d'étoffe
      for (const [x, z] of [[-2.9, -4.4], [2.9, -4.4], [-2.9, -10.4], [2.9, -10.4]]) { B.at(x, 0, z, HP, () => X.table(B, 3.4, 1.05, .84)); B.at(x, .842, z + .5, .1, () => B.T(TEINTES[Math.abs(z * 3 + x) % 7 | 0], () => B.sheet('lin', (u, v) => [(u - .5) * .92, .006 + .012 * Math.max(0, sin(u * 8 + v * 5)) ** 2, (v - .5) * 1.5], 20, 24, { su: 1, sv: 1.5 }))); B.at(x - .3, .846, z - .9, .7, () => X.papers(B, .5, .5, 4)); }
      for (const [x, z, a] of [[-1.7, -3.6, .3], [1.6, -5.2, -1.2], [-1.5, -11.2, 2.2], [1.7, -9.6, -.4]]) B.at(x, 0, z, a, () => X.chair(B)); B.at(6.12, 0, -3.4, -HP, () => etoffes(B)); B.at(6.12, 0, -8.6, -HP, () => etoffes(B)); B.at(6.12, 0, -12.8, -HP, () => etoffes(B, 1.6)); B.at(-3.8, 0, -15.2, 0, () => etoffes(B, 1.9)); B.at(3.6, 0, -15.44, 0, () => B.at(0, 1.9, 0, 0, () => patrons(B, 2.6, 1.2, 9)));
      for (const [x, z] of [[-2.9, -4.4], [2.9, -10.4]]) ampoule(B, x, z, 2.5, 4.0, 3.0, G); ampoule(B, 0, -13.4, 2.6, 4.0, 1.8, G);
      // salon d'essayage : trois socles, trois grands miroirs piqués
      for (const [x, z] of [[-3.0, -19.6], [3.0, -20.4], [-.4, -24.9]]) socle(B, x, z); B.at(-5.58, 1.12, -19.6, HP, () => psyche(B)); B.at(5.58, 1.12, -20.4, -HP, () => psyche(B)); B.at(-.4, 1.12, -27.98, 0, () => psyche(B)); B.at(0, 0, -21.6, 0, () => X.rug(B, 3.4, 5.0)); B.at(4.7, 0, -26.9, 0, () => X.trunk(B, .95, .55, .5)); B.at(-4.9, 0, -24.4, HP, () => X.bench(B, 1.8)); B.at(-5.3, 0, -16.6, HP, () => X.radiator(B, 1.1));
      B.at(-5.6, 1.95, -17.8, HP, () => X.sconce(B, 1.7, 1)); B.at(5.6, 1.95, -17.8, -HP, () => X.sconce(B, 1.7, 1)); B.at(5.6, 1.95, -24.6, -HP, () => X.sconce(B, 1.7, 1)); B.at(-5.6, 1.95, -26.4, HP, () => X.sconce(B, 1.5, 1)); B.at(0, 0, -21.6, 0, () => B.light(0, 2.9, 0, G, 2.6, .1));
      // salle des machines : étagères en épis, l'arbre de transmission au plafond, sa courroie jusqu'au rideau de fer
      for (const [x, z] of [[-4.7, -31.6], [-1.5, -31.6]]) B.at(x, 0, z, 0, () => X.shelf(B, 1.9, 2.1, .42, 'boxes')); for (const [x, z] of [[4.6, -34.4], [4.6, -38.6]]) B.at(x, 0, z, 0, () => etoffes(B, 2.4)); B.at(-5.4, 0, -38.4, 0, () => etoffes(B, 1.6)); B.at(.6, 0, -39.6, HP, () => X.shelf(B, 1.8, 2.1, .42, 'boxes'));
      B.bar('fer', [-6.35, 2.95, -35.4], [6.35, 2.95, -35.4], .030, 14); for (const x of [-4.8, -.6, 3.6]) { B.box('fer', x, 2.86, -35.4, .07, .44, .14, { bv: .012 }); } for (const x of [-1.2, -3.2, 2.2]) B.at(x, 2.95, -35.4, HP, () => { B.tore('fer', 0, 0, 0, .20, .022, 40, 9); for (let i = 0; i < 6; i++) { const a = i / 6 * 2 * PI; B.bar('fer', [0, 0, 0], [cos(a) * .2, sin(a) * .2, 0], .011, 7); } }); for (const s of [-1, 1]) { B.bar('corde', [-1.2, 2.95, -35.4 + s * .20], [-1.2, .37, -35.4 + s * .165], .011, 7); B.bar('corde', [-3.2, 2.95 + s * .20, -35.4], [-3.2, 2.80 + s * .10, -41.7], .011, 7); } B.at(-3.2, 2.80, -41.75, HP, () => B.tore('fer', 0, 0, 0, .10, .016, 26, 8)); B.box('fer', -2.4, 2.56, -41.86, 2.6, .30, .26, { bv: .02 });
      for (const [x, z] of [[2.6, -31.2], [3.6, -31.2]]) B.at(x, 0, z, PI, () => { X.table(B, .9, .5, .74); }); ampoule(B, -1.7, -34.4, 2.35, 3.3, 3.2, G); ampoule(B, 3.0, -30.0, 2.4, 3.3, 1.8, G); ampoule(B, 2.6, -40.0, 2.4, 3.3, 1.6, G); B.at(6.36, 1.8, -31.2, -HP, () => patrons(B, 2.0, 1.1, 7));
      // vestiaire des manteaux : des portants en chicane
      for (const [x, z, w] of [[-1.5, -46.6, 5.6], [1.5, -50.4, 5.6], [-1.5, -54.2, 5.6], [1.5, -58.0, 5.6], [-1.5, -61.8, 5.6]]) B.at(x, 0, z, 0, () => portant(B, w)); for (const [x, z] of [[2.9, -44.2], [-3.0, -52.4], [3.0, -56.0], [0, -64.2]]) ampoule(B, x, z, 2.35, 3.0, 1.9, G); B.at(-4.1, 0, -48.6, HP, () => X.bench(B, 1.4)); B.at(4.05, 0, -60.0, -HP, () => X.bench(B, 1.4)); B.at(3.9, 0, -65.5, .2, () => X.suitcase(B, .55, .38, .2)); B.at(-3.8, 0, -65.4, 0, () => X.crate(B, .6));
    },
    objs: {
      d0: { k: 'door', p: [0, 0, .06], w: 1.2, h: 2.2 }, d1: { k: 'door2', p: [0, 0, -15.6], w: 1.6, h: 2.4 }, d2: { k: 'door', p: [3, 0, -28.1], w: 1.2, h: 2.2 }, rideau: { k: 'portc', p: [-2.4, 0, -42.1], w: 2.2, h: 2.5, col: [2.3, .3] }, d3: { k: 'door', p: [0, 0, -66.06], w: 1.2, h: 2.2 },
      coud: { k: 'couseuse', p: [-1.7, 0, -35.4], ry: 0, t: 'Actionner la machine', hold: 1, r: 1.9, col: [1.1, .56] },
    },
    docs: [
      { p: [-2.75, .855, -3.7], ry: 1.2, img: 'cahier', t: 'Cahier des peurs, page 1', b: 'Agathe, huit ans.\n\nElle dit que les mannequins de l’atelier bougent quand on ne les regarde pas. Elle ne veut plus venir aux essayages.\n\nPeur très vive. Bonne élève.\n\nMme Orsel' },
      { p: [4.7, .575, -26.9], ry: .2, img: 'papier', t: 'Une étiquette cousue', b: 'Elles montent sur le socle toutes seules.\n\nElles ont l’habitude qu’on les habille.\n\nQuand elles sont dessus, il suffit de les regarder.\n\nAgathe' },
    ],
    peeks: [],
    steps: [
      { k: 'goto', p: [0, -14.2], r: 1.5, back: [0, -1.6], open: ['d1'], obj: 'Traversez l’atelier. Ne quittez pas les mannequins des yeux', bt: [{ k: 'mq', p: [-4.9, -7.4], a: .6, i: 1, v: 1 }, { k: 'mq', p: [4.7, -6.9], a: -.7, i: 3, v: 2 }, { k: 'mq', p: [-1.1, -12.6], a: .1, i: 2, v: 3 }] },
      { k: 'socles', sc: [[-3.0, -19.6], [3.0, -20.4], [-.4, -24.9]], back: [0, -16.6], open: ['d2'], obj: 'Attirez chaque mannequin sur un socle, puis regardez-le' },
      { k: 'garde', o: 'coud', gate: 'rideau', time: 30, back: [3, -29.2], obj: 'L’un fait tourner la machine, l’autre surveille les mannequins', bt: [{ k: 'mq', p: [-5.4, -29.6], a: .8, i: 4, v: 0, vt: 1.5 }, { k: 'mq', p: [5.4, -41.0], a: -2.4, i: 5, v: 1, vt: 1.5 }, { k: 'mq', p: [-5.6, -41.0], a: 2.4, i: 2, v: 2, vt: 1.5 }], open: ['rideau', 'd3'] },
      { k: 'exit', p: [0, -65.0], r: 1.4, back: [-2.4, -43.4], nuit: [12, 4.4], vt: 1.35, obj: 'Traversez le vestiaire. Dans le noir, votre magie les fige', bt: [{ k: 'mq', p: [3.6, -48.4], a: -.6, i: 3, v: 3, vt: 1.35 }, { k: 'mq', p: [-3.6, -56.2], a: .5, i: 1, v: 0, vt: 1.35 }, { k: 'mq', p: [3.6, -63.6], a: -.4, i: 2, v: 1, vt: 1.35 }] },
    ],
  },
  veilleuse: {
    id: 'a1-11', title: 'La Veilleuse', amb: 'maison', rode: 0, start: [[-.5, -1.1, 0], [.5, -1.1, 0]], fog: [.020, 0x080b14], env: .7,
    build(B) {
      const N = [.62, .74, 1], G = [1, .74, .42]; B.sun = { d: [-.60, -.60, .10], c: MOON.map(v => v * 1.9), soft: .03 };
      B.open(0, 0, 1.2, 2.2); for (const z of [-3.2, -3.4]) B.open(0, z, 1.8, 2.4, { nof: 1 }); for (const z of [-20.4, -20.6]) B.open(0, z, 1.8, 2.4, { nof: 1 }); for (const z of [-24.6, -24.8]) B.open(0, z, 1.8, 2.4, { nof: 1 }); for (const z of [-43, -43.2]) B.open(0, z, 1.4, 2.3); B.open(0, -68, 1.2, 2.2);
      for (const z of [-7.6, -16.2]) B.open(8, z, 1.1, 1.9, { y: 1.0, k: 'win', i: .45, c: MOON, dir: 'z' }); for (const z of [-28.4, -33.9, -39.4]) B.open(8.4, z, 1.2, 2.3, { y: 1.1, k: 'win', i: .5, c: MOON, dir: 'z' });
      B.room(-1.6, -3.2, 1.6, 0, { h: 2.8, floor: 'dalles', wall: 'enduit', ceil: 'platre', wains: 1.15, wm: 'bois', nm: 'Passage' });
      B.room(-8, -20.4, 8, -3.4, { h: 3.1, floor: 'damier', wall: 'enduit', ceil: 'platre', wains: 1.2, wm: 'faience', flat: 1, nm: 'Quartier des petits' });
      const M = { wains: 1.2, wm: 'faience', wall: 'enduit', flat: 1 }; for (const [a, b] of [[[5, -17.4], [-5, -17.4]], [[5, -6.4], [5, -17.4]], [[-5, -6.4], [5, -6.4]], [[-5, -17.4], [-5, -6.4]]]) B.wall(a, b, 3.1, .14, M); B.solid(0, -11.9, 10, 11, true);
      B.room(-1.6, -24.6, 1.6, -20.6, { h: 2.6, floor: 'dalles', wall: 'enduit', ceil: 'platre', wains: 1.15, wm: 'bois', nm: 'Sas' });
      B.room(-8.4, -43, 8.4, -24.8, { h: 4.0, floor: 'parquet', wall: 'papier2', ceil: 'platre', wains: 1.1, nm: 'Dortoir des petits' });
      B.room(-4.6, -68, 4.6, -43.2, { h: 3.3, floor: 'damier', wall: 'enduit', ceil: 'platre', wains: 1.2, wm: 'bois', nm: 'Longue galerie' });
      // l'anneau : portes condamnées du bloc central, bancs, chariot, veilleuses bleues
      const porte = (x, z, ry, n) => B.at(x, 0, z, ry, () => { B.box('bois', 0, 0, .012, .92, 2.06, .045, { bv: .004 }); for (const y of [.22, 1.12]) B.box('bois', 0, y, .036, .62, .72, .016, { bv: .008 }); B.at(.38, 1.0, .036, 0, () => B.lathe('laiton', [[.020, 0], [.010, .008], [.026, .040], [.001, .058]], 14), 1, HP); B.box('bois', 0, 2.06, .02, 1.12, .09, .08, { bv: .01 }); for (const e of [-1, 1]) B.box('bois', e * .51, 0, .02, .10, 2.06, .07, { bv: .008 }); X.plate(B, n, 0, 1.62, .058, .34, .10); });
      porte(-2.6, -6.4, 0, 'Bains'); porte(2.6, -6.4, 0, 'Linge'); porte(5, -9.4, HP, 'Garde'); porte(5, -14.4, HP, 'Éther'); porte(-5, -9.4, -HP, 'Jouets'); porte(-5, -14.4, -HP, 'Silence'); porte(2.6, -17.4, PI, 'Lait'); porte(-2.6, -17.4, PI, 'Archives');
      for (const [x, z] of [[6.5, -5.0], [-6.5, -18.8]]) ampoule(B, x, z, 2.35, 3.1, 1.5, N); ampoule(B, 0, -1.8, 2.2, 2.8, 1.6, G); ampoule(B, 0, -22.6, 2.1, 2.6, 1.3, G); B.at(-7.78, 0, -7.0, HP, () => X.bench(B, 1.5)); B.at(7.78, 0, -13.6, -HP, () => X.bench(B, 1.3)); B.at(3.6, 0, -20.16, 0, () => X.radiator(B, 1.2)); B.at(-4.4, 0, -3.66, PI, () => X.radiator(B, 1.2));
      // le dortoir des petits : lits en deux rangs, paravents, un îlot d'armoires à linge au milieu
      for (const x of [-7.35, 7.35]) for (let i = 0; i < 5; i++) { const z = -27.2 - i * 3.0; if (Math.abs(z + 33.9) < 1.5) continue; B.at(x, 0, z, x < 0 ? HP : -HP, () => X.bed(B, { w: .74, L: 1.62, tint: [[.62, .70, .80], [.80, .72, .62], [.70, .78, .68]][i % 3] })); }
      for (const [x, z, a] of [[-3.0, -34.6, 0], [-1.5, -34.6, 0], [1.5, -34.6, 0], [3.0, -34.6, 0]]) B.at(x, 0, z, a, () => X.shelf(B, 1.46, 2.2, .40, 'boxes')); for (const [x, z, a] of [[-3.0, -34.05, PI], [-1.5, -34.05, PI], [1.5, -34.05, PI], [3.0, -34.05, PI]]) B.at(x, 0, z, a, () => X.shelf(B, 1.46, 2.2, .40, 'boxes')); B.box('bois', 0, 0, -34.3, 1.62, 2.2, .8, { bv: .02 }); B.solid(0, -34.3, 7.6, 1.0, true);
      B.at(-2.9, 0, -29.0, .2, () => paravent(B)); B.at(3.0, 0, -29.4, -.2, () => paravent(B)); B.at(2.8, 0, -39.6, .15, () => paravent(B)); B.at(-3.0, 0, -39.2, -.15, () => paravent(B)); ampoule(B, 0, -27.4, 2.7, 4.0, 1.5, N); ampoule(B, 0, -41.2, 2.7, 4.0, 1.5, N); B.at(0, 0, -30.8, 0, () => X.rug(B, 2.8, 3.6));
      B.at(-2.4, 0, -42.6, 0, () => { X.trunk(B, .95, .55, .5); }); B.at(3.4, 0, -42.6, 0, () => X.shelf(B, 1.4, 1.3, .32, 'books'));
      // la longue galerie : une épine de cloisons au milieu, avec des passages
      for (const [a, b] of [[-46.4, -50.6], [-53.0, -57.6], [-60.0, -63.4]]) { B.wall([-.11, a], [-.11, b], 3.3, .10, { wains: 1.2, wm: 'bois', wall: 'enduit' }); B.wall([.11, b], [.11, a], 3.3, .10, { wains: 1.2, wm: 'bois', wall: 'enduit' }); for (const z of [a, b]) B.box('bois', 0, 0, z, .30, 3.3, .14, { bv: .02 }); B.solid(0, (a + b) / 2, .26, Math.abs(a - b) + .1, true); }
      for (const [x, z] of [[-2.4, -44.8], [2.4, -51.8], [-2.4, -58.8]]) ampoule(B, x, z, 2.4, 3.3, 1.2, N); ampoule(B, 0, -66.4, 2.4, 3.3, 1.8, G); for (const [x, z, n] of [[-4.6, -47.6, 'Rémi'], [-4.6, -55.4, 'Lucie'], [4.6, -48.8, 'Bastien'], [4.6, -61.8, 'Margot']]) B.at(x, 1.40, z, x < 0 ? HP : -HP, () => { X.frame(B, 'enfant:' + n, .56, .74); X.plate(B, n, 0, -.15, 0, .46, .12); });
    },
    objs: {
      d0: { k: 'door', p: [0, 0, .06], w: 1.2, h: 2.2 }, d1: { k: 'door', p: [0, 0, -43.1], w: 1.4, h: 2.3 }, d2: { k: 'door', p: [0, 0, -68.06], w: 1.2, h: 2.2 },
      a1: PENDERIE(-7.68, -11.6, HP), a2: PENDERIE(7.68, -10.4, -HP), a3: PENDERIE(-3.4, -20.08, 0), a4: PENDERIE(3.6, -3.72, PI),
      a5: PENDERIE(-6.0, -25.12, PI), a6: PENDERIE(6.0, -25.12, PI), a7: PENDERIE(-6.0, -42.68, 0), a8: PENDERIE(6.2, -42.68, 0),
      a9: PENDERIE(-4.28, -51.6, HP), a10: PENDERIE(4.28, -45.2, -HP), a11: PENDERIE(4.28, -55.6, -HP), a12: PENDERIE(-4.28, -61.6, HP),
      b1: { k: 'sonnette', p: [-8.36, 1.62, -33.9], ry: HP, t: 'Tirer la sonnette', r: 2.1 }, b2: { k: 'sonnette', p: [8.36, 1.62, -33.9], ry: -HP, t: 'Tirer la sonnette', r: 2.1 },
      cle: { k: 'cle', p: [0, 1.2, -30], t: 'Décrocher la clé', r: 1.7 },
    },
    docs: [
      { p: [-1.585, 1.45, -23.4], ry: HP, img: 'papier', w: .3, h: .4, t: 'Cahier des peurs, page 4', b: 'Simon, sept ans.\n\nPeur du noir. Il demande qu’on laisse une veilleuse. Il en a rêvé une, dit-il, qui marche toute seule et qui cherche les enfants levés.\n\nAccordé : qu’elle marche.\n\nMme Orsel' },
      { p: [-2.4, .575, -42.6], ry: .3, img: 'papier', t: 'Consigne de nuit', b: 'La Veilleuse répond aux sonnettes. Elle va voir, elle attend un peu, elle repart.\n\nElle porte la clé de la galerie dans le dos, pour que les petits ne la prennent pas.' },
    ],
    peeks: [],
    steps: [
      { k: 'ronde', p: [0, -22.6], r: 1.5, back: [0, -1.4], obj: 'Faites le tour sans entrer dans sa lumière. Les penderies vous cachent', bt: [{ k: 'vl', p: [6.5, -18.9], a: -HP, i: 1, n: 1, c: [[6.5, -18.9], [-6.5, -18.9], [-6.5, -4.9], [6.5, -4.9]] }, { k: 'vl', cl: 1, p: [5.6, -28.0], a: -HP, i: 1, n: 1, c: [[5.4, -31.6], [-5.4, -31.6], [-5.4, -37.2], [5.4, -37.2]] }] },
      { k: 'ronde', cle: 'cle', son: { b1: [[-7.2, -33.9], -HP], b2: [[7.2, -33.9], HP] }, back: [0, -23.0], open: ['d1'], obj: 'Attirez-la avec une sonnette, et prenez la clé dans son dos' },
      { k: 'ronde', p: [0, -65.6], r: 1.6, back: [0, -43.9], obj: 'Elles sont deux dans la galerie. Passez de penderie en penderie', bt: [{ k: 'vl', r: 1, p: [-2.4, -57.0], a: 0, i: 0, n: 1, c: [[-2.4, -46.2], [-2.4, -64.0]] }, { k: 'vl', r: 1, p: [2.4, -49.0], a: PI, i: 1, n: 1, c: [[2.4, -45.8], [2.4, -63.4]] }] },
      { k: 'face', p: [0, -64.6], r: 9, time: 6, obj: 'Elle vous a trouvés. Regardez-la en face, tous les deux, sans bouger les yeux' },
      { k: 'exit', p: [0, -67.0], r: 1.5, obj: 'Passez la porte qu’elle éclaire' },
    ],
  },
  poupees: {
    id: 'a1-12', title: 'La maison de poupées', amb: 'vent', rode: 0, start: [[-.6, -1.2, 0], [.6, -1.2, 0]], fog: [.012, 0x07080d], env: .8,
    lab: { x: 0, z: -9.9, T: 'LTLTLTDTL', Q: [1, 0, 0, 3, 1, 1, 0, 2, 3], lit: [0, 2], tables: [[-2.7, .80, -3.7], [2.7, .80, -25.3]] },
    build(B) {
      const G = [1, .74, .42], L = this.lab; B.sun = { d: [.50, -.72, -.20], c: MOON.map(v => v * 2), soft: .03 };
      B.open(0, 0, 1.4, 2.2, { fm: 'fer' }); for (const z of [-7.3, -7.6]) B.open(0, z, 1.10, 2.3, { nof: 1 }); for (const z of [-21.4, -21.7]) B.open(0, z, 1.10, 2.3, { nof: 1 }); B.open(0, -29.4, 1.2, 2.2); B.open(-5.4, -4.6, 1.2, 1.5, { y: 1.0, k: 'win', i: .5, c: MOON, dir: 'z' }); B.open(-5.4, -25.6, 1.2, 1.5, { y: 1.0, k: 'win', i: .5, c: MOON, dir: 'z' });
      B.room(-5.4, -7.3, 5.4, 0, { h: 3.0, floor: 'planches', wall: 'planches', ceil: 'planches', bare: 1, beams: 1.8, nm: 'Grenier' }); B.floor('planches', -7.2, -21.7, 7.2, -7.3, 0); B.room(-5.4, -29.4, 5.4, -21.7, { h: 3.0, floor: 'planches', wall: 'planches', ceil: 'planches', bare: 1, beams: 1.8, nm: 'Grenier du fond' });
      B.at(0, 0, L.z - 4.6, 0, () => batisse(B)); labFixe(L, (x, z, w, d) => B.solid(x, z, w, d, true)); B.light(0, 11, L.z - 4.6, [1, .80, .55], 46, .6); B.light(0, 7, L.z - 4.6, [.55, .65, 1], 9, .6);
      for (const [x, y, z] of L.tables) { B.at(x, 0, z, 0, () => { X.table(B, 1.5, 1.24, y - .035); B.T([.40, .30, .22], () => B.box('bois', 0, y - .035, 0, 1.12, .034, 1.12, { bv: .006 })); B.at(0, y - .002, 0, 0, () => batisse(B), 1 / 14.4); X.stick(B, -.63, y, -.45, .13, 1, .013); }); B.solid(x, z, 1.5, 1.24); ampoule(B, x, z, 2.25, 3.0, 2.9, G); }
      B.box('bois', 0, 2.3, -7.45, 1.3, .7, .3, { bv: .01 }); B.box('bois', 0, 2.3, -21.55, 1.3, .7, .3, { bv: .01 });
      for (const [x, z, a, f] of [[3.6, -1.0, .3, () => X.trunk(B)], [4.5, -2.6, -.5, () => X.crate(B, .8)], [4.6, -5.8, -HP, () => X.shelf(B, 1.6, 1.9, .4, 'boxes')], [-4.6, -1.0, .2, () => X.crate(B, .9)], [2.6, -6.6, .1, () => X.suitcase(B, .7, .45, .22)], [-4.6, -6.7, .5, () => X.barrel(B)], [-4.5, -28.5, .2, () => X.trunk(B)], [-3.2, -28.8, 0, () => X.shelf(B, 1.3, 1.9, .4, 'boxes')], [4.6, -28.4, -.3, () => X.crate(B, .9)], [-4.7, -22.6, 1.2, () => X.barrel(B)], [3.2, -28.7, .1, () => X.suitcase(B, .6, .42, .2)]]) B.at(x, 0, z, a, f);
      ampoule(B, 1.6, -1.8, 2.3, 3.0, 1.4, G); ampoule(B, -1.4, -27.2, 2.3, 3.0, 1.6, G);
    },
    objs: {
      d0: { k: 'door', p: [0, 0, .06], w: 1.4, h: 2.2 }, d1: { k: 'door', p: [0, 0, -29.46], w: 1.2, h: 2.2 },
      ...Object.fromEntries([['q', -2.7, -3.7], ['k', 2.7, -25.3]].flatMap(([l, x, z]) => [...Array(9)].map((_, n) => { const c = n % 3, r = n / 3 | 0; return [l + c + r, { k: 'rondelle', p: [x + (c - 1) * 4.6 / 14.4, .80, z - (r - 1) * 4.6 / 14.4], t: 'Tourner la pièce', r: 2.1, ...(l === 'k' ? { who: (c + r) % 2 } : {}) }]; }))),
    },
    docs: [
      { p: [3.55, .56, -1.0], ry: .4, img: 'papier', t: 'Cahier des peurs, page 7', b: 'Céline, huit ans.\n\nElle dit qu’une grande main la change de place pendant qu’elle dort. Que nous sommes tous dans une maison de poupées.\n\nQuestion : qui le lui a dit ?\n\nMme Orsel' },
      { p: [-4.45, .56, -28.5], ry: .4, img: 'papier', t: 'Une petite carte rose', b: 'Mademoiselle n’est pas méchante.\n\nElle veut seulement que chacun soit à sa place. Elle aussi, elle a une place : un petit lit, tout en haut, à gauche.\n\nCéline' },
    ],
    peeks: [],
    steps: [
      { k: 'maquette', ops: 'q', un: 1, p: [0, -23.4], r: 1.8, back: [0, -6.2], obj: 'L’un entre dans la maison, l’autre tourne les pièces sur la maquette', bt: [{ k: 'po', c: [0, 2], a: 0, s: 0 }] },
      { k: 'maquette', ops: 'k', p: [0, -23.4], r: 3.2, back: [0, -6.2], po: 'chasse', pc: [2, 1], obj: 'Faites traverser l’autre. La poupée avance d’une pièce chaque fois qu’on en tourne une' },
      { k: 'maquette', ops: 'k', po: 'lit', pc: [2, 0], back: [0, -23.0], open: ['d1'], obj: 'Conduisez la poupée jusqu’à son petit lit, en haut à gauche' },
      { k: 'exit', p: [0, -28.4], r: 1.5, obj: 'Sortez par la porte du fond' },
    ],
  },
  classe: {
    id: 'a1-13', title: 'La classe de 1987', amb: 'maison', rode: 0, start: [[-.7, -1.4, 0], [.7, -1.4, 0]], fog: [.014, 0x0a0c10], env: .8,
    /* l'arbre : trois pots, un seul sous le trou du toit ; l'armoire : trois places, une seule sous la poutre qui casse */
    epo: { arbre: { v: 'gland', bon: 2, p: [[-4.1, -2.6], [3.4, -6.4], [-4.1, -7.6]] }, meuble: { v: 'arm', bon: 3, p0: [-4.0, -9.72], p: [[-3.1, -12.4], [0, -12.4], [3.1, -12.4]] }, gravats: [-5, -12.0, 5, -10.9, 0], etude: [[-6, -25.6], [6, -14]] },
    build(B) { B.sun = { d: [.5, -.8, -.33], c: MOON.map(v => v * 2.2), c2: [3.4, 2.5, 1.5], soft: .03 }; for (const [ox, now] of [[0, 1], [40, 0]]) ecole(B, ox, now, this); },
    objs: {
      d0: { k: 'door2', p: [0, 0, .06], w: 1.6, h: 2.4 }, d1: { k: 'door', p: [0, 0, -9.2], w: 1.2, h: 2.2 }, D1: { k: 'door', p: [40, 0, -9.2], w: 1.2, h: 2.2 }, d2: { k: 'door2', p: [0, 0, -13.8], w: 1.6, h: 2.4 }, D2: { k: 'door2', p: [40, 0, -13.8], w: 1.6, h: 2.4 }, d3: { k: 'door', p: [3.6, 0, -25.8], w: 1.2, h: 2.2 }, D3: { k: 'door', p: [43.6, 0, -25.8], w: 1.2, h: 2.2 }, d4: { k: 'door', p: [5.1, 0, -2.4], ry: HP, w: 1.2, h: 2.2 },
      photo: { k: 'portrait', p: [-4.93, 1.55, -5.0], ry: HP, t: 'Toucher la photo de classe', r: 2.0 }, photo2: { k: 'portrait', p: [35.07, 1.55, -5.0], ry: HP, t: 'Toucher la photo de classe', r: 2.0 },
      ...Object.fromEntries([[-4.1, -2.6], [3.4, -6.4], [-4.1, -7.6]].flatMap(([x, z], n) => [['g' + n, { k: 'pot', p: [40 + x, 0, z], n: n + 1, t: 'Planter le gland ici', r: 1.9 }], ['G' + n, { k: 'arbre', p: [x, 0, z], n: n + 1, bon: n === 1 }]])),
      cle: { k: 'clef', p: [2.75, 1.42, -5.9], t: 'Prendre la clé', r: 1.9 },
      ...Object.fromEntries([-3.1, 0, 3.1].map((x, n) => ['m' + n, { k: 'croix', p: [40 + x, 0, -11.75], n: n + 1, t: 'Pousser l’armoire ici', r: 1.9 }])), arm: { k: 'biblio', p: [40, 0, 0], dx: 40 }, armv: { k: 'biblio', p: [0, 0, 0], dx: 0, v: 'arm', use: 1 }, eb: { k: 'gravats', p: [0, 0, -11.45] },
      l0: { k: 'ligne', p: [-5.92, 1.5, -17.6], ry: HP, t: 'Effacer la punition', hold: 1, r: 1.9 }, l1: { k: 'ligne', p: [5.92, 1.5, -21.0], ry: -HP, t: 'Effacer la punition', hold: 1, r: 1.9 }, l2: { k: 'ligne', p: [-2.6, 1.5, -25.52], ry: 0, t: 'Effacer la punition', hold: 1, r: 1.9 },
      ...Object.fromEntries([[-2.3, -16.8], [2.3, -16.8], [-2.3, -22.4], [2.3, -22.4]].map(([x, z], n) => ['e' + n, { k: 'appel', p: [40 + x, .80, z], t: 'Lever le doigt', hold: 1, r: 1.7 }])),
      ...Object.fromEntries([[-5.75, -16.0, HP], [5.75, -17.6, -HP], [-5.75, -23.6, HP], [.6, -25.4, 0]].map(([x, z, ry], n) => ['r' + n, { k: 'appel', v: 1, p: [x, .80, z], ry, t: 'Taper sur le radiateur', hold: 1, r: 1.7 }])),
      ma: { k: 'main', p: [.0, 1.25, -29.92], t: 'Poser la main sur l’empreinte', hold: 1, r: 1.8 }, mb: { k: 'main', p: [40, 1.25, -29.92], t: 'Poser la main sur l’empreinte', hold: 1, r: 1.8 },
    },
    docs: [
      { p: [2.0, .80, -3.3], ry: .3, img: 'cahier', t: 'Cahier des peurs, page 8', b: 'Mathieu, neuf ans.\n\nIl dit que le Maître n’a pas de visage. Que personne d’autre ne le remarque. Qu’il fait toujours le tour de la salle d’étude, la nuit, avec sa règle.\n\nIl refuse de lever le doigt.\n\nMme Orsel' },
      { p: [42.6, .80, -28.2], ry: -.3, img: 'papier', t: 'Une rédaction, 12 juin 1987', b: 'Sujet : que verra-t-on ici dans quarante ans ?\n\nIl y aura un arbre dans la classe. Le toit sera tombé. Et deux grands viendront effacer mes punitions.\n\nMathieu\n\nEn rouge : hors sujet.' },
    ],
    peeks: [],
    steps: [
      { k: 'photo', o: 'photo', obj: 'L’un de vous touche la photo de classe, au mur' },
      { k: 'cause', v: 'gland', ch: ['g0', 'g1', 'g2'], bon: 'g1', cle: 'cle', son: 'pousse', att: [[1.4, -5.4], [40, -4.6]], open: ['d1', 'D1'], obj: 'En 1987, plantez le gland. Aujourd’hui, regardez où il peut pousser' },
      { k: 'cause', v: 'arm', ch: ['m0', 'm1', 'm2'], bon: 'm2', son: 'glisse', att: [[0, -10.1], [40, -10.6]], open: ['d2', 'D2'], obj: 'En 1987, poussez l’armoire là où, aujourd’hui, le plafond s’écroule' },
      { k: 'maitre', qui: 'ici', back: [0, -12.9], l: ['l0', 'l1', 'l2'], lu: { e0: [-4.3, -16.6, 0], e1: [4.3, -16.6, 1], e2: [-4.3, -22.4, 2], e3: [4.3, -22.4, 3] }, bt: [{ k: 'ma', c: RONDE }], open: ['d3', 'D3'], obj: 'Aujourd’hui, effacez les trois punitions. En 1987, surveillez le Maître et attirez-le' },
      { k: 'mains', a: 'ma', b: 'mb', btoff: ['ma'], obj: 'Posez la main sur la même empreinte, chacun à votre époque' },
      { k: 'maitre', qui: 'passe', soir: 1, back: [3.6, -26.8], fin: 'photo2', lu: { r0: [-4.6, -16.2, 0], r1: [4.6, -17.6, 1], r2: [-4.6, -23.4, 2], r3: [.6, -24.4, 3] }, bt: [{ k: 'ma', c: RONDE }], open: ['d4'], obj: 'En 1987, revenez jusqu’à la photo. Aujourd’hui, guidez : vous seul voyez ses pas' },
      { k: 'exit', p: [4.2, -2.4], r: 1.6, obj: 'Sortez par la porte de la cour, ensemble' },
    ],
  },
};
