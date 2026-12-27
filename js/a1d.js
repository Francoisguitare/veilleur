/* Aventure 1, les neuf peurs (2) : « Les bains » (la glace sous les pieds) */
import { X } from './props.js';
const ROUTES = [{ z0: -16, z1: -26, xs: [-3, 3], l: 2.4, see: 1 }, { z0: -30, z1: -40, xs: [-4.2, 0, 4.2], l: 2.4, see: 0 }, { z0: -44, z1: -54, xs: [-3, 3], l: 2.4, see: 1 }, { z0: -58, z1: -68, xs: [-4.2, 0, 4.2], l: 2.4, see: 0 }]; // les carrefours de « La marée »
const min1 = v => Math.min(1, v), MOON = [.42, .56, .85], { PI, sin, cos } = Math, HP = PI / 2;
const ampoule = (B, x, z, y, top, i, c) => B.at(x, 0, z, 0, () => X.bulb(B, y, top, i, c));
const EAUX = [{ x0: -4, z0: -11, nx: 8, nz: 4, iles: [], bords: [[0, -6.2], [-2.4, -6.2], [2.4, -6.2]] },
  { x0: -6, z0: -30, nx: 12, nz: 14, iles: [[3, 9], [4, 9], [3, 10], [4, 10], [9, 7], [10, 7], [9, 8], [10, 8], [5, 3], [6, 3], [5, 4], [6, 4]], bords: [[-3, -15], [0, -15], [3, -15], [-7, -18], [-7, -21], [-7, -24], [-7, -27], [-3, -31.4], [0, -31.4], [3, -31.4]] }];
const BLANC = [1.25, 1.32, 1.30], VERT = [.36, .72, .66], BLEU = [.40, .62, .78];
/* un bassin : parois et fond de faïence, margelle arrondie, échelle */
function bassin(B, q, prof) {
  const x1 = q.x0 + q.nx, z1 = q.z0 + q.nz, w = q.nx, d = q.nz, cx = q.x0 + w / 2, cz = q.z0 + d / 2; B.T(VERT, () => { B.floor('faience', q.x0, q.z0, x1, z1, -prof); for (const [x, z, a, l] of [[cx, q.z0 - .05, 0, w + .2], [cx, z1 + .05, 0, w + .2], [q.x0 - .05, cz, HP, d + .2], [x1 + .05, cz, HP, d + .2]]) B.at(x, -prof, z, a, () => B.box('faience', 0, 0, 0, l, prof - .012, .1, { bv: 0 })); });
  B.T([1.5, 1.45, 1.3], () => { for (const [x, z, a, l] of [[cx, q.z0 - .17, 0, w + .68], [cx, z1 + .17, 0, w + .68], [q.x0 - .17, cz, HP, d], [x1 + .17, cz, HP, d]]) if (Math.abs(x) + .2 < 8) B.at(x, -.02, z, a, () => B.box('calcaire', 0, 0, 0, l, .035, .34, { bv: .012 })); });
}
const echelle = (B, x, z, a) => B.at(x, 0, z, a, () => { for (const s of [-1, 1]) B.tige('laiton', [[s * .24, 0, .34], [s * .24, .62, .30], [s * .24, .84, .12], [s * .24, .80, -.06], [s * .24, .3, -.10], [s * .24, -1.1, -.10]], [.021, .021, .021, .021, .021, .021], 12); for (let i = 0; i < 4; i++) B.bar('laiton', [-.24, -.16 - i * .28, -.10], [.24, -.16 - i * .28, -.10], .016, 10); });
/* cabine de bois peint, rideau de toile */
const cabine = (B, x, z, a, o) => B.at(x, 0, z, a, () => { B.T([1.3, 1.5, 1.35], () => { for (const s of [-1, 1]) B.box('planches', s * .56, 0, 0, .035, 2.1, 1.0, { bv: .004 }); B.box('planches', 0, 2.08, 0, 1.18, .035, 1.02, { bv: .004 }); }); B.solid(-.56, 0, .06, 1.0); B.solid(.56, 0, .06, 1.0); B.bar('laiton', [-.55, 1.94, .44], [.55, 1.94, .44], .011, 8); B.T(o.c, () => B.sheet('lin', (u, v) => { const l = o.l, x = -.53 + l * u; return [x, 1.93 - v * 1.66, .44 + .045 * sin(u * 26 * l + v) * (.5 + v * .5)]; }, 60, 16, { dbl: 1, su: 1, sv: 1.4 })); B.at(0, .42, -.30, 0, () => B.box('planches', 0, 0, 0, 1.08, .035, .36, { bv: .006 })); });
/* îlot : un fût de pierre qui affleure, cerclé de bronze */
const ilot = (B, x, z, prof) => B.at(x, 0, z, 0, () => { B.T([1.15, 1.12, 1.0], () => { B.lathe('calcaire', [[1.02, -prof], [1.02, -.30], [1.10, -.22], [1.10, -.05], [1.07, .0], [.001, .006]], 56); }); B.tore('laiton', 0, -.13, 0, .001, .001, 4, 4); B.lathe('laiton', [[1.105, -.17], [1.125, -.15], [1.125, -.10], [1.105, -.08]], 56); });
const plongeoir = (B, x, z, a) => B.at(x, 0, z, a, () => { for (const s of [-1, 1]) { B.bar('fer', [s * .34, 0, .5], [s * .34, 2.2, .5], .032, 10); B.bar('fer', [s * .34, 0, -.5], [s * .34, 2.2, -.5], .032, 10); B.bar('fer', [s * .34, 2.2, .55], [s * .34, 3.05, .55], .018, 8); B.bar('fer', [s * .34, 3.05, .55], [s * .34, 3.05, -.6], .018, 8); B.bar('fer', [s * .34, 2.2, -.55], [s * .34, 3.05, -.6], .018, 8); } for (let i = 0; i < 8; i++) B.bar('fer', [-.34, .26 + i * .26, .5], [.34, .26 + i * .26, .5], .014, 8); B.box('planches', 0, 2.2, -.75, .52, .055, 2.9, { bv: .012 }); B.T([.75, .70, .58], () => B.box('lin', 0, 2.256, -.95, .46, .008, 2.4, { bv: 0 })); B.solid(0, 0, .8, 1.1); });
const bouee = (B, x, y, z, a, rz = 0) => B.at(x, y, z, a, () => { B.T([.85, .80, .70], () => B.tore('lin', 0, 0, 0, .27, .068, 40, 16)); B.T([.62, .07, .05], () => { for (let i = 0; i < 4; i++) { const t = i * HP + PI / 4; B.at(cos(t) * .27, sin(t) * .27, 0, 0, () => B.ball('lin', 0, 0, 0, .078, .078, .078, 16)); } }); }, 1, 0, rz);

export default {
  bains: {
    id: 'a1-14', title: 'Les bains', amb: 'sousol', rode: 0, start: [[-.7, -1.2, 0], [.7, -1.2, 0]], fog: [.022, 0x081214], env: .9, eau: EAUX,
    build(B) {
      B.sun = { d: [.62, -.72, -.10], c: MOON.map(v => v * 2.6), soft: .03 }; B.waters = [{ x0: -4, z0: -11, x1: 4, z1: -7, y: -.075, c: 0x0b2a2c, o: .70 }, { x0: -6, z0: -30, x1: 6, z1: -16, y: -.075, c: 0x08242a, o: .74 }]; const G = [.72, .95, .88];
      B.open(0, 0, 1.6, 2.4).open(0, -5.27, 1.6, 2.4).open(0, -13.27, 1.6, 2.4).open(-6.9, -33, 1.2, 2.2); for (const z of [-18, -23, -28]) { B.open(-8, z, 1.7, 2.6, { y: 2.2, k: 'win', c: MOON, i: .9 }); B.open(6, z, 1.7, 2.6, { y: 2.2, k: 'win', c: MOON, i: .5 }); }
      B.T(BLANC, () => { B.room(-4, -5.2, 4, 0, { h: 3.1, floor: 0, wall: 'faience', ceil: 'enduit', nm: 'Vestiaire des bains' }); B.room(-4, -13.2, 4, -5.34, { h: 3.6, floor: 0, wall: 'faience', ceil: 'enduit', nm: 'Petit bassin' }); B.room(-8, -33, 6, -13.34, { h: 6.4, floor: 0, wall: 'faience', ceil: 'enduit', nm: 'Grand bassin' }); });
      B.T([.70, .82, .80], () => { B.floor('damier', -4, -5.27, 4, 0); B.floor('damier', -4, -7, 4, -5.27); B.floor('damier', -4, -13.27, 4, -11); B.floor('damier', -8, -16, 6, -13.27); B.floor('damier', -8, -33, 6, -30); B.floor('damier', -8, -30, -6, -16); });
      bassin(B, EAUX[0], .95); bassin(B, EAUX[1], 1.7);
      // vestiaire
      [[-3.44, -1.9], [-3.44, -3.1], [-3.44, -4.3]].forEach(([x, z], i) => cabine(B, x, z, HP, { c: [[.62, .30, .24], [.60, .58, .48], [.24, .36, .46]][i], l: [1.04, .45, 1.04][i] })); B.at(2.7, 0, -2.4, HP, () => X.bench(B, 2.4)); B.at(3.96, 0, -2.4, -HP, () => { B.box('bois', 0, 1.55, .02, 3.0, .12, .035, { bv: .006 }); for (let i = 0; i < 8; i++) { const x = -1.26 + i * .36; B.tige('laiton', [[x, 1.61, .03], [x, 1.60, .09], [x, 1.63, .12]], [.007, .006, .009], 8); if (i % 3 !== 1) B.T([[.62, .60, .52], [.20, .30, .42], [.52, .22, .18]][i % 3], () => B.sheet('lin', (u, v) => [x + (u - .5) * (.10 + .20 * v) + .01 * sin(v * 9), 1.60 - v * .72, .06 + .05 * sin(u * PI) + .012 * sin(u * 17) * v], 16, 12, { dbl: 1, su: .4, sv: .8 })); } });
      B.at(3.2, 0, -4.6, -.4, () => X.crate(B, .5)); ampoule(B, 0, -2.6, 2.3, 3.1, 3.4, G);
      // petit bassin
      echelle(B, -3.0, -7.0, 0); echelle(B, 3.0, -11.0, PI); bouee(B, 3.93, 1.55, -9.0, -HP); bouee(B, -3.93, 1.55, -9.6, HP); ampoule(B, 0, -9.0, 2.6, 3.6, 4.2, G); B.at(-3.3, 0, -12.5, .2, () => X.barrel(B, .8, .3));
      // grand bassin
      ilot(B, -2, -20, 1.7); ilot(B, 4, -22, 1.7); ilot(B, 0, -26, 1.7); echelle(B, -6, -17.4, HP); echelle(B, -6, -28.6, HP); echelle(B, -4.6, -16, 0); plongeoir(B, 4.6, -31.9, PI);
      for (const z of [-15.6, -20.5, -25.5, -30.5]) for (const x of [-7.72, 5.72]) if (x > 0 || z < -30 || z > -16) B.at(x, 0, z, 0, () => { B.T([1.3, 1.3, 1.2], () => { B.box('calcaire', 0, 0, 0, .40, 5.2, .40, { bv: .02 }); B.box('calcaire', 0, 5.1, 0, .56, .22, .56, { bv: .03 }); }); }); for (const z of [-15.6, -20.5, -25.5, -30.5]) B.box('calcaire', -1, 5.32, z, 14, .34, .34, { bv: .02 });
      for (const z of [-17, -24, -31]) ampoule(B, -1, z, 4.4, 5.3, 6.5, G); B.at(-7.55, 0, -15.0, HP, () => X.bench(B, 1.4)); bouee(B, -7.93, 1.6, -20.5, HP); bouee(B, -7.93, 1.6, -25.5, HP); bouee(B, 2.6, .09, -14.6, .4, 0); B.at(5.2, 0, -14.4, -.3, () => X.crate(B, .7)); B.at(4.4, 0, -14.1, .3, () => X.crate(B, .5)); B.at(1.2, 0, -32.6, 0, () => X.bench(B, 2.2));
      for (const [x, z, a, t] of [[-4, -15.99, 0, '1 m'], [5.98, -24, -HP, '3 m']]) { }
      B.light(-7, 2.4, -32, G, 2.4, .2);
    },
    objs: {
      d0: { k: 'door2', p: [0, 0, .06], w: 1.6, h: 2.4 }, d1: { k: 'door2', p: [0, 0, -13.27], w: 1.6, h: 2.4 }, d2: { k: 'door', p: [-6.9, 0, -33.06], w: 1.2, h: 2.2 },
      c0: { k: 'bonde', p: [-2, 1.05, -20], t: 'Tirer la chaîne', hold: 1, r: 1.9 }, c1: { k: 'bonde', p: [0, 1.05, -26], t: 'Tirer la chaîne', hold: 1, r: 1.9 }, c2: { k: 'bonde', p: [4, 1.05, -22], t: 'Tirer la chaîne', hold: 1, r: 1.9 },
    },
    docs: [
      { p: [2.7, .49, -1.7], ry: .3, img: 'cahier', t: 'Cahier des peurs, page 3', b: 'Margot, sept ans.\n\nElle dit qu’une dame nage sous elle, dans le grand bassin. Une dame aux longs cheveux, qui a froid.\n\nElle ne veut plus mettre un pied dans l’eau. Nous continuerons les leçons.\n\nMme Orsel' },
      { p: [-7.5, .49, -14.8], ry: HP, img: 'papier', t: 'Registre des bains, novembre 1986', b: 'Encore une enfant tombée dans le grand bassin. Personne ne l’a vue tomber.\n\nOn l’a retrouvée assise au bord, trempée, sans une égratignure. Personne ne l’en a sortie, non plus.\n\nC’est la quatrième fois.' },
    ],
    peeks: [],
    steps: [
      { k: 'givre', b: 0, z: -11.2, open: ['d1'], obj: 'Traversez le petit bassin : le diapason de Sacha gèle l’eau, mais pas longtemps' },
      { k: 'bondes', b: 1, ids: ['c0', 'c1', 'c2'], who: 0, pied: { c0: [-2, -20], c1: [0, -26], c2: [4, -22] }, att: { c0: [-6.6, -20], c1: [-6.6, -26], c2: [4, -15.2] }, bt: [{ k: 'no', b: 1, p: [2, -28], a: 0 }], obj: 'Sacha gèle un passage, Camille tire les trois chaînes. La lumière de Camille attire ce qui nage dessous' },
      { k: 'prise', b: 1, open: ['d2'], obj: 'Camille l’attire avec sa lumière. Sacha la prend dans la glace. Puis Camille l’éclaire encore' },
      { k: 'exit', p: [-6.9, -32], r: 1.6, obj: 'Sortez par la petite porte du fond, le long du bassin' },
    ],
  },
  biblio: {
    id: 'a1-15', title: 'La bibliothèque', amb: 'maison', rode: 0, start: [[-.6, -1.2, 0], [.6, -1.2, 0]], fog: [.014, 0x07080c], env: .8, echo: 1,
    build(B) {
      const G = [1, .80, .52]; B.sun = { d: [.45, -.80, -.35], c: MOON.map(v => v * 1.6), soft: .03 };
      B.open(0, 0, 1.6, 2.4).open(0, -4.67, 1.6, 2.4).open(6, -27, 1.2, 2.2); for (const x of [-6, 0]) B.open(x, -27, 1.7, 2.4, { y: 1.5, k: 'win', c: MOON, i: .8 });
      B.room(-3, -4.6, 3, 0, { h: 3.0, floor: 'parquet', wall: 'papier2', wains: 1.1, wm: 'bois', ceil: 'platre', nm: 'Entrée de la bibliothèque' }); B.room(-9, -27, 9, -4.74, { h: 4.4, floor: 'parquet', wall: 'papier2', wains: 1.1, wm: 'bois', ceil: 'platre', beams: 4.45, nm: 'Bibliothèque' });
      // l'entrée : le comptoir du bibliothécaire
      B.at(1.9, 0, -3.2, -HP, () => { X.table(B, 1.7, .7, .92); B.at(-.5, .92, .05, .2, () => X.papers(B, .3, .25, 4)); B.at(.62, .92, -.12, 0, () => { B.lathe('laiton', [[.001, 0], [.075, 0], [.075, .012], [.02, .03], [.016, .30], [.03, .32]], 24); B.T([.10, .34, .20], () => B.lathe('uni', [[.05, .31], [.115, .32], [.10, .39], [.03, .42]], 28)); }); }); B.at(-2.72, 0, -2.4, HP, () => X.shelf(B, 2.6, 2.3, .34, 'books')); B.at(2.5, 0, -1.0, -HP, () => X.chair(B)); ampoule(B, 0, -2.3, 2.25, 3.0, 1.5, G); B.light(1.7, 1.25, -2.6, G, 1.6, .06);
      // les rayonnages, dos à dos
      const rang = (z, x0, x1) => { const n = Math.max(1, Math.round((x1 - x0) / 2.6)), w = (x1 - x0) / n; for (let i = 0; i < n; i++) for (const s of [0, 1]) B.at(x0 + w * (i + .5), 0, z + (s ? -.17 : .17), s ? PI : 0, () => X.shelf(B, w - .01, 2.7, .33, 'books')); for (const e of [x0 - .02, x1 + .02]) B.box('bois', e, 0, z, .05, 2.86, .74, { bv: .01 }); B.box('bois', (x0 + x1) / 2, 2.72, z, x1 - x0 + .1, .10, .80, { bv: .02 }); };
      for (const z of [-8, -15]) { rang(z, -7.2, -1.4); rang(z, 1.4, 7.2); } for (const z of [-11.5, -18.5]) { rang(z, -8.95, -5.2); rang(z, -3.4, 3.4); rang(z, 5.2, 8.95); }
      for (const [x, z, a] of [[-8.82, -9.8, HP], [8.82, -9.8, -HP], [-8.82, -22.5, HP], [8.82, -22.5, -HP]]) B.at(x, 0, z, a, () => X.shelf(B, 2.5, 2.7, .33, 'books')); for (const [x, z, a] of [[3.6, -26.8, 0]]) B.at(x, 0, z, a, () => X.shelf(B, 2.2, 2.7, .33, 'books'));
      // une échelle, des piles de livres par terre, des globes
      B.at(-4.4, 0, -7.35, 0, () => { for (const s of [-1, 1]) B.bar('bois', [s * .22, 0, .55], [s * .19, 2.75, 0], .024, 8); for (let i = 0; i < 8; i++) { const u = (i + .8) / 8.6; B.bar('bois', [-.21, 2.75 * u, .55 * (1 - u)], [.21, 2.75 * u, .55 * (1 - u)], .015, 8); } });
      const pile = (x, z, n) => B.at(x, 0, z, 0, () => { let y = 0; for (let i = 0; i < n; i++) { const h = .03 + B.r() * .03; B.T([[.30, .06, .05], [.07, .14, .20], [.12, .16, .07], [.34, .24, .10], [.16, .08, .16]][B.r() * 5 | 0], () => B.at((B.r() - .5) * .04, y, (B.r() - .5) * .04, B.r() * 6, () => B.box('velours', 0, 0, 0, .17 + B.r() * .05, h, .24 + B.r() * .05, { bv: .004 }))); y += h; } B.solid(0, 0, .3, .3); });
      for (const [x, z, n] of [[-.9, -10.7, 9], [4.1, -14.3, 12], [-6.1, -17.6, 7], [2.2, -19.4, 10], [-8.5, -20.2, 14], [7.3, -25.9, 11], [.5, -7.3, 5]]) pile(x, z, n);
      B.at(8.72, 0, -13.2, -HP, () => X.clock(B, 2.35)); B.at(4.6, 0, -4.98, PI, () => X.clock(B, 2.35)); B.at(-8.72, 0, -16.8, HP, () => X.clock(B, 2.35)); B.solid(-8.76, -6.2, .4, 1.25);
      // la salle de lecture : la grande table, un fauteuil, un tapis
      B.at(0, .004, -23.4, 0, () => X.rug(B, 5.6, 4.6)); B.at(0, 0, -22.4, 0, () => X.table(B, 3.4, 1.0, .78)); B.at(0, 0, -24.75, 0, () => { B.T([.42, .10, .09], () => { B.box('velours', 0, .22, 0, .66, .24, .62, { bv: .07 }); B.box('velours', 0, .40, -.30, .74, .80, .18, { bv: .08 }); for (const s of [-1, 1]) B.box('velours', s * .40, .20, .02, .17, .46, .64, { bv: .07 }); }); for (const s of [-1, 1]) for (const t of [-1, 1]) B.lathe('bois', [[.028, 0], [.036, .10], [.03, .22]], 12); });
      for (const [x, z, y] of [[0, -6.2, 3.3], [-6, -13.2, 3.3], [6, -13.2, 3.3], [0, -16.8, 3.3], [0, -22.6, 3.0]]) ampoule(B, x, z, y, 4.3, 5, G); for (const [x, z] of [[-8.2, -6.1], [8.2, -20.6]]) B.at(x, 0, z, 0, () => X.barrel ? 0 : 0);
      for (const [x, z] of [[8.2, -6.0], [-8.2, -13.2], [8.2, -16.8]]) B.at(x, 0, z, 0, () => { B.lathe('bois', [[.001, .02], [.21, .02], [.21, .05], [.05, .09], [.035, .14], [.045, .45], [.03, .70], [.09, .76], [.24, .78], [.24, .81], [.001, .812]], 32); B.solid(0, 0, .4, .4); });
    },
    objs: {
      d0: { k: 'door2', p: [0, 0, .06], w: 1.6, h: 2.4 }, d1: { k: 'door2', p: [0, 0, -4.67], w: 1.6, h: 2.4 }, d2: { k: 'door', p: [6, 0, -27.06], w: 1.2, h: 2.2 },
      reg: { k: 'livre', v: 0, p: [1.9, .93, -3.1], ry: -HP, t: 'Ouvrir le registre des prêts', r: 2.0 },
      v1: { k: 'livre', v: 1, p: [8.2, .83, -6.0], ry: -.5, t: 'Prendre le premier tome', r: 1.9 }, v2: { k: 'livre', v: 2, p: [-8.2, .83, -13.2], ry: .6, t: 'Prendre le deuxième tome', r: 1.9 }, v3: { k: 'livre', v: 3, p: [8.2, .83, -16.8], ry: -.3, t: 'Prendre le troisième tome', r: 1.9 },
      pa: { k: 'pendule', p: [8.52, 1.28, -13.2], ry: -HP, t: 'Faire sonner la pendule', r: 2.0 }, pb: { k: 'pendule', p: [4.6, 1.28, -5.12], ry: PI, rate: .89, t: 'Faire sonner la pendule', r: 2.0 }, pc: { k: 'pendule', p: [-8.52, 1.28, -16.8], ry: HP, rate: 1.12, t: 'Faire sonner la pendule', r: 2.0 },
      cl: { k: 'trousse', p: [0, .785, -22.1], ry: .5, t: 'Prendre la clé', r: 1.7 }, arm: { k: 'armoire', p: [-8.76, 0, -6.2], ry: HP, t: 'Ouvrir l’armoire', r: 2.0 }, v4: { k: 'livre', v: 4, p: [-8.72, .99, -6.2], ry: HP, t: 'Prendre le dernier tome', r: 2.0 },
      l0: { k: 'lutrin', p: [-1.0, .79, -22.15], t: 'Lire à voix haute', hold: 1, r: 1.8 }, l1: { k: 'lutrin', p: [1.0, .79, -22.15], t: 'Lire à voix haute', hold: 1, r: 1.8 },
    },
    docs: [
      { p: [1.95, .94, -3.75], ry: -HP, img: 'cahier', t: 'Cahier des peurs, page 5', b: 'Rémi, six ans.\n\nIl ne parle plus qu’en chuchotant. Il dit que le monsieur de la bibliothèque entend tout. Qu’il n’a pas d’yeux, et qu’il attend.\n\nQuand on demande ce qu’il attend, Rémi répond : la suite.\n\nMme Orsel' },
    ],
    peeks: [],
    steps: [
      { k: 'use', o: 'reg', open: ['d1'], obj: 'Ouvrez le registre, sur le comptoir' },
      { k: 'livres', echo: 1, ids: ['v1', 'v2', 'v3'], back: [0, -5.7], bt: [{ k: 'ec', c: [[0, -16.8], [8.0, -16.4], [8.1, -13.2], [4.3, -13.2], [4.3, -9.8], [8, -9.8], [8, -6.8], [2, -6.2], [-8, -6.2], [-8, -9.8], [-4.3, -9.8], [-4.3, -13.2], [-7.6, -13.2], [-8.2, -16.8]] }], obj: 'Trouvez les trois tomes. Le diapason montre tout, mais l’Écouteur l’entend. La lanterne ne fait pas de bruit' },
      { k: 'appat', echo: 1, pend: ['pa', 'pb', 'pc'], cle: 'cl', arm: 'arm', fin: 'v4', garde: [0, -21.1], back: [0, -5.7], obj: 'Faites sonner une pendule pour l’attirer, prenez la clé, et ouvrez l’armoire près de l’entrée' },
      { k: 'lecture', echo: 1, ids: ['l0', 'l1'], n: 6, p: [0, -24.45], a: 0, open: ['d2'], obj: 'À la grande table, lisez l’histoire à voix haute, chacun votre page' },
      { k: 'exit', p: [6, -25.9], r: 1.6, obj: 'Sortez par la porte du fond' },
    ],
  },
  ombres: {
    id: 'a1-16', title: 'Les ombres', amb: 'maison', rode: 0, start: [[-.6, -1.2, 0], [.6, -1.2, 0]], fog: [.012, 0x0a0806], env: .7, clair: ['lan', .16, 1],
    ombre: { c: [0, -11.4], R: 6.6, h: 3.7, l: 1.30, pil: [[.66, 3.7], [-.66, 3.7], [2.42, 3.7], [-2.42, 3.7]] },
    build(B) {
      const lerp = (a, b, k) => a + (b - a) * k, G = [1, .74, .42], zc = -11.4, R = 6.6, H = 3.7;
      B.open(0, 0, 1.6, 2.4).open(0, -4.8, 1.6, 2.4).open(0, -18.16, 1.2, 2.2).open(0, -20.2, 1.2, 2.2);
      B.room(-2.2, -4.8, 2.2, 0, { h: 3.0, floor: 'parquet', wall: 'papier', wains: 1.0, wm: 'bois', ceil: 'platre', nm: 'Couloir des Ombres' }); B.room(-1.1, -20.2, 1.1, -18.16, { h: 2.7, floor: 'parquet', wall: 'papier', wains: 1.0, wm: 'bois', ceil: 'platre', nm: 'Sortie' });
      B.floor('parquet', -6.8, zc - 6.76, 6.8, -4.8, 0); B.ceil('platre', -6.8, zc - 6.76, 6.8, -4.8, H);
      const mur = (a0, a1, y0, y1, n) => B.T([.86, .74, .54], () => B.sheet('lin', (u, v) => { const a = lerp(a0, a1, u), y = lerp(y0, y1, v); return [sin(a) * R, y, zc - cos(a) * R]; }, n, 6, { su: (a1 - a0) * R, sv: y1 - y0 })), e = .1215, f = .0912;
      mur(f, PI - e, 0, H, 60); mur(-PI + e, -f, 0, H, 60); for (const [a, w, y] of [[0, 1.3, 2.2], [PI, 1.8, 2.4]]) B.at(sin(a) * (R - .03), 0, zc - cos(a) * (R - .03), a, () => { B.box('bois', 0, y, 0, w, H - y, .06, { bv: 0 }); for (const s of [-1, 1]) B.box('bois', s * w / 2, 0, .02, .12, H, .14, { bv: .012 }); B.box('bois', 0, y + .02, .04, w, .10, .12, { bv: .012 }); B.box('bois', 0, H - .35, .03, w * .8, .20, .05, { bv: .02 }); });
      const cercle = (r, y, m, t, n = 110) => { const L = []; for (let i = 0; i <= n; i++) { const a = PI + e + i / n * (2 * PI - 2 * e); L.push([sin(a) * r, y, zc - cos(a) * r]); } B.tige(m, L, L.map(() => t), 8); }; B.lathe && B.at(0, 0, zc, 0, () => B.lathe('bois', [[.001, H - .30], [.10, H - .28], [.50, H - .22], [.50, H], [.001, H]], 32)); cercle(R - .05, H - .10, 'bois', .06); for (const s of [0, 1]) { const L = []; for (let i = 0; i <= 50; i++) { const a = s ? f + i / 50 * (PI - e - f) : -f - i / 50 * (PI - e - f); L.push([sin(a) * (R - .02), .07, zc - cos(a) * (R - .02)]); } B.tige('bois', L, L.map(() => .055), 8); }
      for (let i = 0; i < 12; i++) { const a = i / 12 * 2 * PI + .13; B.at(sin(a) * R * .52, 0, zc - cos(a) * R * .52, -a, () => B.box('bois', 0, H - .17, 0, .20, .175, R * .93, { bv: .012 })); }
      for (let i = 0; i < 64; i++) { const a = -PI + (i + .5) / 64 * 2 * PI; if (Math.abs(a) > PI - e - .02 || Math.abs(a) < f + .02) continue; B.solid(sin(a) * (R + .22), zc - cos(a) * (R + .22), .5, .5, true); }
      for (const s of [-1, 1]) { B.solid(s * 1.05, -4.7, .5, .3, true); B.solid(s * .86, -18.1, .5, .3, true); }
      // quatre piliers de bois tourné
      for (const [a, r] of [[.66, 3.7], [-.66, 3.7], [2.42, 3.7], [-2.42, 3.7]]) B.at(sin(a) * r, 0, zc - cos(a) * r, 0, () => { B.lathe('bois', [[.36, 0], [.36, .16], [.31, .20], [.33, .26], [.28, .32], [.27, 1.6], [.27, 2.9], [.31, 3.0], [.29, 3.08], [.37, 3.2], [.37, H]], 40); B.solid(0, 0, .56, .56, true); });
      B.light(0, 1.30, zc, G, 62, .035, 13); B.solid(0, zc, .6, .6); for (const [a, d] of [[PI / 2, 2.7], [-PI / 2, 2.7], [0, 1.75]]) B.solid(sin(a) * d, zc - cos(a) * d, a ? .46 : .92, a ? .92 : .46);
      ampoule(B, 0, -2.4, 2.35, 3.0, 1.4, G); ampoule(B, 0, -19.2, 2.2, 2.7, .8, G); B.at(-1.95, 0, -2.6, HP, () => X.bench(B, 1.4)); B.at(1.98, 0, -3.4, -HP, () => X.stick ? 0 : 0); B.at(1.9, 0, -1.6, -HP, () => X.chair(B));
      // des petits bancs d'enfants, contre le mur
      for (const a of [1.05, -1.05, 2.0, -2.0]) B.at(sin(a) * 5.9, 0, zc - cos(a) * 5.9, -a, () => { B.box('bois', 0, .27, 0, 1.0, .035, .26, { bv: .008 }); for (const s of [-1, 1]) B.box('bois', s * .42, 0, 0, .035, .27, .22, { bv: .004 }); });
    },
    objs: {
      d0: { k: 'door2', p: [0, 0, .06], w: 1.6, h: 2.4 }, d2: { k: 'door', p: [0, 0, -18.10], w: 1.2, h: 2.2 },
      lan: { k: 'lampion', p: [0, 0, -11.4], t: 'Allumer la lampe', r: 2.2, hy: 1.2 },
      f0: { k: 'silhouette', n: 0, p: [-2.7, 0, -11.4], ry: HP, t: 'Changer l’image', r: 2.1 }, f1: { k: 'silhouette', n: 1, p: [2.7, 0, -11.4], ry: -HP, t: 'Changer l’image', r: 2.1 }, f2: { k: 'silhouette', n: 2, p: [0, 0, -13.15], ry: 0, t: 'Changer l’image', r: 2.1 },
      cg: { k: 'cageom', p: [1.75, .98, -11.4], ry: -HP }, lev: { k: 'biglever', p: [2.94, 0, -15.1], ry: PI - .66, t: 'Lâcher la cage', r: 1.9 },
    },
    docs: [{ p: [2.12, 1.45, -2.6], ry: -HP, img: 'cahier', t: 'Cahier des peurs, page 2', b: 'Lucie, sept ans.\n\nElle dit qu’un loup habite sur les murs. Qu’il mange les ombres des enfants, et qu’après on a froid.\n\nPour s’endormir, elle récite :\nLa lune se lève,\nl’agneau s’endort,\nla maison ferme sa porte,\net le loup reste dehors.\n\nMme Orsel' }],
    peeks: [],
    steps: [
      { k: 'use', o: 'lan', obj: 'Allumez la lampe, au milieu de la salle ronde' },
      { k: 'formes', ids: ['f0', 'f1', 'f2'], dep: [2, 1, 3], bon: [0, 0, 0], back: [0, -3.6], bt: [{ k: 'lo', a: -2.0 }], obj: 'Sur les murs, faites apparaître la comptine : la lune, l’agneau et la maison. Et surveillez vos ombres' },
      { k: 'cage', o: 'lev', a: HP, abri: [3.05, -15.35], back: [0, -3.6], obj: 'L’un attire le loup là où la cage va tomber. L’autre reste caché derrière le pilier, près du levier' },
      { k: 'use', o: 'lev', fin: 1, obj: 'Il est tout petit, maintenant. Rouvrez la cage' },
      { k: 'exit', p: [0, -16.9], r: 1.5, open: ['d2'], obj: 'Sortez par la porte de la maison' },
    ],
  },
  chambre: {
    id: 'a1-17', title: 'La chambre noire', amb: 'maison', rode: 0, start: [[-.6, -.9, 0], [.6, -.9, 0]], fog: [.012, 0x0a0706], env: .9,
    lieux: [[-5.3, -10.0], [-2.4, -13.0], [1.0, -10.6], [3.4, -13.2], [5.6, -9.6], [-4.9, -15.6], [5.0, -16.0], [.2, -15.8]],
    photo: { c1: { p: [-5.40, 1.42, -6.45], v: [1.4, .85, -13.6], f: 60, vu: [2, 3, 4, 6, 7] }, c2: { p: [5.40, 1.42, -6.45], v: [-1.4, .85, -13.6], f: 60, vu: [0, 1, 2, 5] }, c3: { p: [0, 1.40, -9.75], v: [0, 1.0, -16.5], f: 42 } },
    famille: [[-1.75, -16.75, .12], [-.95, -17.05, .05], [.95, -17.05, -.05], [1.75, -16.75, -.12], [0, -17.2, 0]],
    build(B) {
      const G = [1, .80, .52], RG = [1, .07, .03]; B.open(0, 0, 1.6, 2.4).open(0, -4.67, 1.5, 2.3).open(5.6, -19.0, 1.2, 2.2);
      B.room(-3, -4.6, 3, 0, { h: 2.8, floor: 'dalles', wall: 'enduit', ceil: 'platre', nm: 'Laboratoire' }); B.room(-7, -19, 7, -4.74, { h: 4.2, floor: 'parquet', wall: 'papier', wains: 1.0, wm: 'bois', ceil: 'planches', nm: 'Studio de pose' });
      // le laboratoire : lampe rouge, cuvettes, photos qui sèchent
      B.at(-2.55, 0, -2.3, HP, () => { X.table(B, 2.6, .8, .88); for (const x of [-.8, 0, .8]) { B.T([.55, .52, .46], () => { B.box('faience', x, .88, 0, .52, .015, .42, { bv: .004 }); for (const s of [-1, 1]) { B.box('faience', x + s * .25, .88, 0, .02, .07, .42, { bv: .005 }); B.box('faience', x, .88, s * .20, .52, .07, .02, { bv: .005 }); } }); B.T([.05, .03, .02], () => B.box('uni', x, .915, 0, .48, .003, .38, { bv: 0 })); B.T([.60, .52, .40], () => B.box('uni', x + .03, .92, .02, .20, .002, .27, { bv: 0 })); } });
      B.at(2.7, 0, -1.2, -HP, () => X.shelf(B, 1.5, 2.1, .34, 'jars', 5)); { const n = 9; B.bar('corde', [-2.95, 2.05, -3.6], [2.95, 2.05, -3.5], .005, 6); for (let i = 0; i < n; i++) { const x = -2.4 + i * .6; if (Math.abs(x) < .55) continue; B.at(x, 1.74, -3.55, (B.r() - .5) * .3, () => { B.T([.60, .54, .42], () => B.box('uni', 0, 0, 0, .20, .28, .003, { bv: 0 })); B.T([.10, .07, .05], () => B.box('uni', 0, .025, .002, .17, .23, .002, { bv: 0 })); B.box('bois', 0, .27, 0, .012, .06, .014, { bv: .002 }); }); } }
      B.at(0, 0, -2.2, 0, () => { B.bar('fer', [0, 2.8, 0], [0, 2.36, 0], .008, 8); B.lathe('fer', [[.02, 2.38], [.10, 2.34], [.11, 2.24], [.09, 2.22]], 28, { dbl: 1 }); }); B.light(0, 2.12, -2.2, RG, 8, .07); B.light(-2.2, 1.6, -3.6, RG, 1.6, .06);
      B.at(2.86, 0, -3.35, -HP, () => { B.box('bois', 0, 1.50, .02, 1.7, .10, .03, { bv: .006 }); });
      // le studio : la toile peinte, la verrière noircie, les accessoires
      for (let i = 0; i < 44; i++) { const k = i / 43, m = (p, q, e) => p.map((c, j) => c + (q[j] - c) * e), sol = 3.05 / 5.1, T = k < sol ? m([.10, .15, .20], [.50, .44, .32], (k / sol) ** 1.5) : m([.22, .17, .11], [.13, .10, .07], (k - sol) / (1 - sol)); B.T(T, () => B.sheet('uni', (u, v) => { const x = -3.5 + 7 * u, w = (i + v) / 44 * 5.1, c = 1.15; if (w < 3.05) return [x, 3.85 - w, -18.45 + .02 * sin(x * 3) * (1 - w / 5.1)]; const a = min1((w - 3.05) / c); return [x, .80 - .79 * sin(a * HP), -18.45 + .80 * (1 - cos(a * HP)) + Math.max(0, w - 3.05 - c) * 1.0]; }, 24, 2, { dbl: 1 })); } B.bar('bois', [-3.7, 3.88, -18.45], [3.7, 3.88, -18.45], .035, 10);
      B.at(0, .012, -16.2, 0, () => X.rug(B, 5.0, 2.2)); for (const [x, z, a] of [[-3.0, -17.4, .5], [3.0, -17.3, -.5]]) B.at(x, 0, z, a, () => { B.T([.55, .52, .46], () => B.lathe('platre', [[.001, 0], [.24, 0], [.24, .08], [.18, .12], [.15, .16], [.13, .9], [.17, .98], [.22, 1.02], [.22, 1.08], [.001, 1.08]], 36)); B.solid(0, 0, .44, .44); });
      const paravent = (x, z, a) => B.at(x, 0, z, a, () => { for (let i = -1; i <= 1; i++) B.at(i * .60, 0, (i & 1 ? .10 : -.10), i * .42, () => { B.T([.30, .10, .08], () => B.box('velours', 0, .12, 0, .58, 1.6, .018, { bv: 0 })); for (const s of [-1, 1]) B.box('bois', s * .30, 0, 0, .035, 1.80, .035, { bv: .005 }); for (const y of [.09, 1.73]) B.box('bois', 0, y, 0, .60, .05, .035, { bv: .005 }); }); B.solid(0, 0, 1.8, .4, true); }); paravent(-3.6, -11.6, 0); paravent(3.2, -11.4, 0);
      B.at(-6.4, 0, -13.2, HP, () => X.wardrobe(B, 1.5, 2.3, .6)); B.at(6.4, 0, -12.8, -HP, () => X.trunk(B, 1.1, .6, .6)); B.at(6.55, 0, -14.6, -HP, () => X.shelf(B, 1.4, 2.1, .34, 'boxes')); B.at(-6.3, 0, -17.6, HP, () => X.chair(B)); B.at(-1.0, 0, -7.0, .5, () => X.chair(B)); B.at(3.9, 0, -5.2, PI, () => X.clock(B, 2.2)); B.at(-6.45, 0, -8.6, HP, () => X.suitcase ? X.suitcase(B) : 0);
      for (const [x, z] of [[-3.8, -9], [3.8, -9], [0, -13]]) ampoule(B, x, z, 3.0, 4.2, 9, G); for (const s of [-1, 1]) { B.at(s * 4.3, 0, -15.0, -s * 2.4, () => { B.bar('fer', [0, 0, 0], [0, 2.3, 0], .016, 8); for (let i = 0; i < 3; i++) { const a = i / 3 * 2 * PI; B.bar('fer', [0, .5, 0], [sin(a) * .35, 0, cos(a) * .35], .010, 6); } B.at(0, 2.3, 0, 0, () => B.lathe('laiton', [[.03, -.10], [.06, -.06], [.20, .10], [.22, .16], [.21, .16], [.19, .10], [.05, -.05]], 32, { dbl: 1 }), 1, HP - .3); B.solid(0, 0, .2, .2); }); B.light(s * 4.0, 2.25, -15.3, G, 11, .10); }
    },
    objs: {
      d0: { k: 'door2', p: [0, 0, .06], w: 1.6, h: 2.4 }, d2: { k: 'door', p: [5.6, 0, -19.06], w: 1.2, h: 2.2 },
      c1: { k: 'appareil', nom: 'c1', et: [0, 1], p: [-5.60, 0, -6.15], ry: PI - .78 + PI, t: 'Prendre une photo', r: 2.2, col: [.7, .7] }, c2: { k: 'appareil', nom: 'c2', et: [1], p: [5.60, 0, -6.15], ry: .78, t: 'Prendre une photo', r: 2.2, col: [.7, .7] }, c3: { k: 'appareil', nom: 'c3', et: [2], p: [0, 0, -9.3], ry: 0, t: 'Lancer le retardateur', r: 2.2, col: [.7, .7] },
      h0: { k: 'habit', h: 'chapeau', p: [2.72, 1.46, -2.85], ry: -HP, t: 'Prendre le chapeau', r: 2.0, mute: 'Tu tiens le chapeau. Regarde une photo pour savoir où il est' }, h1: { k: 'habit', h: 'echarpe', p: [2.72, 1.42, -3.35], ry: -HP, t: 'Prendre l’écharpe', r: 2.0, mute: 'Tu tiens l’écharpe. Regarde une photo pour savoir où il est' }, h2: { k: 'habit', h: 'manteau', p: [2.68, 1.30, -3.9], ry: -HP, t: 'Prendre le manteau', r: 2.0, mute: 'Tu tiens le manteau. Regarde une photo pour savoir où il est' },
      ...Object.fromEntries([[-5.3, -10.0], [-2.4, -13.0], [1.0, -10.6], [3.4, -13.2], [5.6, -9.6], [-4.9, -15.6], [5.0, -16.0], [.2, -15.8]].map(([x, z], i) => ['ici' + i, { k: 'croixsol', p: [x, .8, z], t: 'L’habiller ici', r: 1.9 }])),
    },
    docs: [{ p: [-1.55, .93, -2.0], ry: HP, img: 'cahier', t: 'Cahier des peurs, page 6', b: 'Bastien, huit ans.\n\nIl compte les élèves sur la photo de classe. Il en trouve toujours un de trop. Dans la cour, personne d’autre ne le voit.\n\nBastien n’a pas peur de lui. Il a peur que ce soit lui, un jour, qu’on ne voie plus.\n\nMme Orsel' }],
    peeks: [],
    steps: [
      { k: 'cliche', o: 'c1', bt: [{ k: 'fl', i: 2, p: [1.0, -10.6] }], obj: 'Dans le studio, prenez une photo, pour voir' },
      { k: 'habille', cams: ['c1', 'c2'], habits: ['h0', 'h1', 'h2'], back: [0, -3.0], obj: 'Habillez l’enfant invisible : une photo montre sur quelle croix il se tient' },
      { k: 'pose', o: 'c3', zone: [-2.7, -17.2, 2.7, -14.9], garde: [0, -16.1, 0], back: [0, -3.0], obj: 'La photo de famille : lancez le retardateur, puis courez tous les deux sur le tapis' },
      { k: 'exit', p: [5.6, -17.9], r: 1.5, open: ['d2'], obj: 'Regardez la photo, puis sortez par la porte du fond' },
    ],
  },
  maree: {
    id: 'a1-18', title: 'La marée', amb: 'sousol', rode: 0, start: [[-.7, -1.4, 0], [.7, -1.4, 0]], fog: [.020, 0x060b0c], env: .9, maree: { F: ROUTES },
    build(B) {
      const G = [1, .78, .48], N = [.36, .62, .66], S = (x0, z0, x1, z1, o) => B.room(x0, z1 + .07, x1, z0 - .07, { h: 3, floor: 'dalles', wall: 'calcaire', wains: 1.1, wm: 'pierre', ceil: 'pierre', ...o });
      const rayures = (x, z0, z1, c, s) => { const n = Math.round((z0 - z1) / .5); for (let i = 0; i < n; i++) B.T(i % 2 ? c : [.50, .47, .40], () => B.box('planches', x + s * .025, .10, z0 - (i + .5) * (z0 - z1) / n, .05, 2.45, (z0 - z1) / n - .014, { bv: 0 })); };
      B.open(0, 0, 1.6, 2.4).open(0, -7, 1.8, 2.3).open(0, -12, 2.0, 2.4).open(0, -72, 3.0, 2.4).open(0, -132, 1.6, 2.4); for (const x of [-2, 2]) B.open(x, -82, 1.6, 2.3).open(x, -116, 1.6, 2.3); for (const f of ROUTES) for (const x of f.xs) B.open(x, f.z0, 1.7, 2.2).open(x, f.z1, 1.7, 2.2);
      // l'entrée des anciens bains de mer
      S(-4, 0, 4, -7, { h: 3.4 }); B.decal('enseigne:BAINS DE MER', 0, 2.78, -6.88, 0, 2.6, .42, { alpha: 1 }); ampoule(B, -2, -3.4, 2.6, 3.4, 6, G); ampoule(B, 2.2, -4.6, 2.6, 3.4, 6, G); B.at(-3.0, 0, -4.4, .5, () => X.boat(B, 2.6)); B.solid(-3.0, -4.4, 1.5, 2.4); B.at(3.5, 0, -2.6, -HP, () => X.bench(B, 1.8)); B.at(3.4, 0, -5.9, -.4, () => X.barrel(B)); B.at(3.94, 1.0, -4.6, -HP, () => X.net(B, 1.8, 1.4)); B.at(-3.5, 0, -1.3, .3, () => X.rope(B, .32));
      S(-1.5, -7, 1.5, -12, { h: 2.8 }); B.light(0, 2.3, -9.6, N, 3.4, .08);
      // les carrefours, puis les couloirs de cabines
      const TC = [[.30, .06, .05], [.06, .12, .22], [.10, .20, .14]]; ROUTES.forEach((f, n) => {
        const a = f.z0 + 4, w = Math.max(...f.xs) + 1.9; S(-w, a, w, f.z0, { h: 3.2 }); for (const s of [-1, 1]) ampoule(B, s * (w - 1.6), f.z0 + 2.2, 2.5, 3.2, 6.5, G); B.at(-w + .5, 0, a - .7, .4, () => n % 2 ? X.barrel(B) : X.crate(B, .6)); B.at(w - .5, 0, a - .7, -.3, () => n % 2 ? X.crate(B, .55) : X.rope(B, .3));
        for (const x of f.xs) { S(x - f.l / 2, f.z0, x + f.l / 2, f.z1, { h: 2.7, wall: 'planches', wains: 0, floor: 'planches', ceil: 'planches' }); for (const s of [-1, 1]) rayures(x - s * f.l / 2, f.z0 - .2, f.z1 + .2, TC[n % 3], s); B.light(x, 2.2, f.z0 - 3.2, N, 2.6, .08); B.light(x, 2.2, f.z1 + 3.0, N, 2.6, .08); }
      });
      const w = 6.1; S(-w, -68, w, -72, { h: 3.2 }); for (const s of [-1, 1]) ampoule(B, s * 3.4, -70, 2.5, 3.2, 6, G);
      // la chambre de la vanne
      S(-5, -72, 5, -82, { h: 3.6 }); for (const s of [-1, 1]) { ampoule(B, s * 2.8, -76.5, 2.8, 3.6, 8, G); B.at(s * 4.86, 0, -77, -s * HP, () => X.pipes(B, 7, 2.3, 3)); B.at(s * 4.3, 0, -80.8, s * .4, () => s > 0 ? X.crate(B, .7) : X.barrel(B)); B.box('fer', s * 1.62, 0, -72.26, .16, 3.5, .20, { bv: .02 }); } B.box('fer', 0, 3.2, -72.26, 3.4, .22, .24, { bv: .02 });
      // les deux voies, séparées par une grille
      S(-4, -82, 4, -116, { h: 3 }); { const n = 180; for (let i = 0; i <= n; i++) B.bar('fer', [0, .06, -82.1 - i * 33.8 / n], [0, 2.96, -82.1 - i * 33.8 / n], .013, 5); for (const y of [.06, 1.0, 2.0, 2.94]) B.box('fer', 0, y, -99, .035, .05, 33.8, { bv: 0 }); for (let i = 0; i < 9; i++) B.box('fer', 0, 0, -82.4 - i * 4.15, .09, 3, .09, { bv: .01 }); B.solid(0, -99, .16, 33.9); }
      for (const s of [-1, 1]) { for (let i = 0; i < 5; i++) ampoule(B, s * 2, -85.6 - i * 6.8, 2.45, 3, i % 2 ? 3.4 : 5, i % 2 ? N : G); B.at(s * 3.86, 0, -99, -s * HP, () => X.pipes(B, 30, 2.5, 2)); }
      // le bout : une salle au bord de la mer, et une porte fermée
      S(-6, -116, 6, -132, { h: 4, wall: 'calcaire' }); for (const s of [-1, 1]) { ampoule(B, s * 3.4, -122, 3.1, 4, 8, G); B.at(s * 5.3, 0, -127.5, s * .3, () => X.boat(B, 3)); B.solid(s * 5.3, -127.5, 1.5, 2.9); B.at(s * 5.4, 0, -119.4, -s * HP, () => X.bench(B, 2)); } B.light(0, 3.2, -128.6, MOON, 16, .2); B.at(3.2, 0, -131.0, .3, () => X.rope(B, .34)); B.at(-3.1, 0, -131.1, 0, () => X.barrel(B));
    },
    objs: {
      d0: { k: 'door2', p: [0, 0, .06], w: 1.6, h: 2.4 }, gA: { k: 'bars', p: [0, 0, -7], w: 1.8, h: 2.3 }, lA: { k: 'biglever', p: [1.9, 0, -5.9], ry: 0, t: 'Lever la grille', r: 2.0 },
      ...Object.fromEntries(ROUTES.flatMap((f, n) => f.xs.flatMap((x, b) => [[`t${n}${b}`, { k: 'drap', c: n % 3, p: [x, 0, f.z0], w: 1.7, h: 2.16 }], [`a${n}${b}`, { k: 'amas', n, b, l: f.l, p: [x, 0, f.z1 + 1.35] }], [`m${n}${b}`, { k: 'mark', see: f.see, s: 'main', big: 1, far: 9, si: [n, b], p: [x, 2.66, f.z0 + .10], ry: 0 }]]))),
      van: { k: 'slide', vanne: 1, p: [0, 0, -72.26], w: 3.1, h: 3.1 }, va: { k: 'valve', p: [-3.6, 1.2, -73.0], ry: 0, hold: 1, t: 'Tourner', r: 2.0 }, vb: { k: 'valve', p: [3.6, 1.2, -73.0], ry: 0, hold: 1, t: 'Tourner', r: 2.0 },
      e0: { k: 'bars', p: [-2, 0, -82], w: 1.6, h: 2.3 }, e1: { k: 'bars', p: [2, 0, -82], w: 1.6, h: 2.3 },
      g0: { k: 'bars', p: [-2.02, 0, -91], w: 3.8, h: 2.95 }, g1: { k: 'bars', p: [2.02, 0, -98], w: 3.8, h: 2.95 }, g2: { k: 'bars', p: [-2.02, 0, -105], w: 3.8, h: 2.95 }, g3: { k: 'bars', p: [2.02, 0, -112], w: 3.8, h: 2.95 },
      l0: { k: 'biglever', p: [3.3, 0, -87], t: 'Ouvrir pour l’autre', r: 2.1, col: [.5, .5] }, l1: { k: 'biglever', p: [-3.3, 0, -94], t: 'Ouvrir pour l’autre', r: 2.1, col: [.5, .5] }, l2: { k: 'biglever', p: [3.3, 0, -101], t: 'Ouvrir pour l’autre', r: 2.1, col: [.5, .5] }, l3: { k: 'biglever', p: [-3.3, 0, -108], t: 'Ouvrir pour l’autre', r: 2.1, col: [.5, .5] },
      dz: { k: 'door2', p: [0, 0, -132.06], w: 1.6, h: 2.4 },
    },
    docs: [{ p: [3.42, .56, -2.6], ry: -HP, img: 'cahier', t: 'Cahier des peurs, page 9', b: 'Jeanne, six ans.\n\nL’été, à la plage, les autres couraient devant la vague. Ses jambes étaient trop petites. Elle criait : attendez-moi.\n\nJeanne n’a pas peur de l’eau. Elle a peur qu’on ne se retourne pas.\n\nMme Orsel' }],
    peeks: [],
    steps: [
      { k: 'use', o: 'lA', bt: [{ k: 'mr', s: 0, p: [0, 7] }], obj: 'Levez la grille' },
      { k: 'fuite', ouvre: ['gA'], m0: 6.5, v: 2.0, o: 'van', fin: -73.6, mur: -69.9, back: [0, -5.6], obj: 'Courez, et restez ensemble ! À chaque carrefour, un seul de vous deux voit la bonne route' },
      { k: 'vanne', o: 'van', a: 'va', b: 'vb', time: 3.5, mur: -69.9, att: -76, back: [0, -76], obj: 'Fermez la vanne : tournez les deux volants en même temps' },
      { k: 'voies', ent: ['e0', 'e1'], mur: -69.9, z: -83.2, back: [0, -78], obj: 'Prenez chacun une voie' },
      { k: 'relais', o: 'van', ent: ['e0', 'e1'], m0: -68, v: 1.9, fin: -117.2, back: [0, -84], rel: [['g0', 'l0'], ['g1', 'l1'], ['g2', 'l2'], ['g3', 'l3']], obj: 'Courez ! Chaque levier ouvre la grille de l’autre' },
      { k: 'attends', p: [0, -126.5], m0: -115, back: [0, -128], ouvre: ['dz'], obj: 'Ne la fuyez plus. Côte à côte, retournez-vous et regardez-la venir' },
      { k: 'exit', p: [0, -131], r: 1.5, open: ['dz'], obj: 'Passez la porte' },
    ],
  },
};
