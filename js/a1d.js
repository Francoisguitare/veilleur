/* Aventure 1, les neuf peurs (2) : « Les bains » (la glace sous les pieds) */
import { X } from './props.js';
const MOON = [.42, .56, .85], { PI, sin, cos } = Math, HP = PI / 2;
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
};
