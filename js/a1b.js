/* Aventure 1, sous le pensionnat : le couloir des cris, la chaufferie, le réfectoire, la chapelle (entre « Onze lits » et « La onzième heure ») */
import { X } from './props.js';
const MOON = [.42, .56, .85], { PI, sin, cos } = Math;
const masque = (B, i, x, y, z, ry) => B.at(x, y, z, ry, () => { B.bar('fer', [0, .27, 0], [0, .27, .03], .006, 6); B.decal('masque:p' + i % 3, 0, 0, .035, 0, .36, .45); }, 1, 0, (B.r() - .5) * .12);
/* une marche de lumière : ampoule nue au bout de son fil */
const ampoule = (B, x, z, y, top, i, c) => B.at(x, 0, z, 0, () => X.bulb(B, y, top, i, c));
export default [
  {
    id: 'a1-6', title: 'Le couloir des cris', amb: 'maison', start: [[-.5, -1.3, 0], [.5, -1.3, 0]], fog: [.022, 0x0a0b0d], env: .75,
    build(B) {
      const G = [1, .74, .42];
      for (const z of [0, -34]) B.open(0, z, 1.2, 2.2, { fm: 'fer' }); for (const [e, z] of [[-1, -9], [1, -16], [-1, -23.5]]) for (const x of [1.6, 1.8]) B.open(e * x, z, 1.2, 2.2, { dir: 'z' });
      B.room(-1.6, -34, 1.6, 0, { h: 2.9, floor: 'dalles', wall: 'enduit', ceil: 'platre', wains: 1.15, wm: 'pierre', flat: 1, trim: 'pierre', nm: 'Couloir' });
      B.room(-7.4, -12, -1.8, -6, { h: 2.9, floor: 'dalles', wall: 'enduit', ceil: 'platre', wains: 1.2, wm: 'faience', flat: 1, nm: 'Infirmerie' });
      B.room(1.8, -19, 7.4, -13, { h: 2.9, floor: 'planches', wall: 'enduit', ceil: 'platre', wains: 1.1, flat: 1, nm: 'Lingerie' });
      B.room(-7.4, -27, -1.8, -20, { h: 2.9, floor: 'planches', wall: 'papier2', ceil: 'platre', wains: 1.1, flat: 1, nm: 'Atelier des masques' });
      for (const [z, i] of [[-3.2, 2.2], [-12.6, 2.0], [-20.4, 1.5], [-29.6, 2.1]]) ampoule(B, 0, z, 2.3, 2.9, i, G);
      for (const [z, L] of [[-10.6, 11], [-25.0, 8.8]]) B.at(1.6, 0, z - L + .01, -PI / 2, () => X.pipes(B, L, 2.66, 2)); B.at(-1.6, 0, -.5, PI / 2, () => X.pipes(B, 7, 2.66, 2));
      // de quoi casser la ligne droite, sans gêner le passage
      B.at(1.25, 0, -5.4, -PI / 2, () => X.bench(B, 1.6)); B.at(-1.3, 0, -14.4, PI / 2, () => X.shelf(B, 1.2, 1.9, .3, 'boxes')); B.at(1.2, 0, -23.0, .25, () => X.crate(B, .55)); B.at(-1.25, 0, -30.8, 0, () => X.crate(B, .5)); B.at(-1.22, .505, -30.8, .5, () => X.crate(B, .34)); B.at(1.36, 0, -27.8, -PI / 2, () => X.radiator(B, 1.1));
      for (let i = 0; i < 5; i++) masque(B, i, 1.58, 1.72, -7.6 - i * .9, -PI / 2); for (let i = 0; i < 4; i++) masque(B, i + 1, -1.58, 1.72, -16.6 - i * .95, PI / 2);
      // infirmerie
      for (const z of [-7.1, -9.4]) B.at(-6.35, 0, z, PI / 2, () => X.bed(B, { tint: [.74, .76, .80] })); B.at(-7.08, 0, -10.65, PI / 2, () => X.nightstand(B)); B.at(-4.5, 0, -11.6, 0, () => X.counter(B, 1.8)); B.at(-2.6, 0, -11.7, 0, () => X.shelf(B, 1.1, 2, .3, 'jars')); B.at(-3.0, 0, -6.5, PI, () => X.dust(B, .9, 1.4, .7)); ampoule(B, -4.4, -9, 2.25, 2.9, 2.4, [.86, .94, 1]);
      // lingerie
      B.at(4.6, 0, -18.4, 0, () => X.table(B, 2.0, .8, .78)); B.at(7.05, 0, -16, -PI / 2, () => X.wardrobe(B, 1.3, 2.1, .55)); B.at(2.9, 0, -18.7, 0, () => X.shelf(B, 1.1, 2, .3, 'boxes')); B.at(6.7, 0, -13.7, .15, () => X.trunk(B, .95, .55, .5)); B.at(3.4, 0, -13.45, 0, () => X.crate(B, .6)); ampoule(B, 4.6, -16, 2.25, 2.9, 2.2, G);
      B.bar('corde', [2.0, 2.35, -14.6], [7.3, 2.35, -14.6], .006, 5); for (let i = 0; i < 4; i++) B.at(2.9 + i * 1.12, 2.35, -14.6, 0, () => B.sheet('lin', (u, v) => [(u - .5) * .86, -v * (1.05 + .12 * sin(i * 3)), .05 * sin(u * 9 + i) * v + .02], 14, 8, { dbl: 1 }));
      // atelier des masques
      B.at(-4.6, 0, -23.5, 0, () => { X.table(B, 2.2, .95, .77); X.candle(B, .85, .77, -.25, 1.8); B.at(-.7, .77, .1, .3, () => X.papers(B, .5, .4, 4)); }); B.at(-4.6, 0, -24.5, PI, () => X.chair(B)); B.at(-7.05, 0, -22.2, PI / 2, () => X.shelf(B, 1.6, 2.2, .3, 'jars')); B.at(-2.7, 0, -26.5, 0, () => X.crate(B, .62)); B.at(-6.6, 0, -26.4, .2, () => X.trunk(B, .95, .55, .5)); ampoule(B, -4.6, -23.3, 2.3, 2.9, 2.0, G);
      for (let i = 0; i < 9; i++) masque(B, i, -6.9 + i * .56, 1.86 + .30 * (i % 2), -26.98, 0);
    },
    objs: {
      d0: { k: 'door', p: [0, 0, .06], w: 1.2, h: 2.2 }, door: { k: 'door', p: [0, 0, -34.06], w: 1.2, h: 2.2, m: 'planches' },
      x1: { k: 'boite', p: [-4.9, .90, -11.55], ry: .15, c: 0, t: 'Ouvrir la boîte' }, x2: { k: 'boite', p: [-7.02, .63, -10.62], ry: PI / 2, c: 1, t: 'Ouvrir la boîte' },
      x3: { k: 'boite', p: [4.9, .79, -18.35], ry: -.2, c: 2, t: 'Ouvrir la boîte' }, x4: { k: 'boite', p: [6.7, .60, -13.7], ry: 3.0, c: 3, t: 'Ouvrir la boîte' }, x5: { k: 'boite', p: [3.4, .61, -13.45], ry: 3.3, c: 0, t: 'Ouvrir la boîte' },
      x6: { k: 'boite', p: [-4.3, .78, -23.4], ry: .2, c: 1, t: 'Ouvrir la boîte' }, x7: { k: 'boite', p: [-2.7, .63, -26.5], ry: .3, c: 2, t: 'Ouvrir la boîte' }, x8: { k: 'boite', p: [-6.6, .60, -26.4], ry: .25, c: 3, t: 'Ouvrir la boîte' },
    },
    docs: [
      { p: [-5.3, .79, -23.35], ry: .3, img: 'cahier', t: 'Cahier de l’atelier', b: 'Les masques retiennent les cris. Un masque par enfant, une boîte par cri.\n\nMais un cri retenu ne s’éteint pas. Il grossit. Il cherche une bouche.\n\nCette nuit, deux boîtes étaient ouvertes. De l’intérieur.' }
    ],
    peeks: [],
    steps: [
      { k: 'traque', obj: 'Ça hurle au bout du couloir. Tirez tous les deux', hu: [{ nv: 1, pv: 4, m: 1, after: 2.5, p: [[0, -32.6], [0, -1.3]] }] },
      { k: 'cherche', ids: ['x1', 'x2', 'x3', 'x4', 'x5', 'x6', 'x7', 'x8'], n: 2, obj: 'Trouvez les deux boîtes qui battent : {1} les entend, {0} les voit luire de près' },
      { k: 'traque', obj: 'Un autre hurleur ! Revenez dans le couloir et tirez', hu: [{ nv: 2, pv: 5, m: 0, after: 1, p: [[0, -32.6], [0, -1.3]] }], open: ['door'] },
      { k: 'exit', p: [0, -33], r: 1.6, obj: 'Descendez à la chaufferie, ensemble' },
    ],
  },
  {
    id: 'a1-7', title: 'La chaufferie', amb: 'mine', start: [[-.6, -1.3, 0], [.6, -1.3, 0]], fog: [.018, 0x120c08], env: .8,
    build(B) {
      const R = [1, .5, .2]; B.open(0, 0, 1.2, 2.2, { fm: 'fer' }); for (const x of [-6.5, -6.7]) B.open(x, -4.5, 2.2, 2.4, { dir: 'z', nof: 1 }); for (const x of [6.5, 6.7]) B.open(x, -8, 2.0, 2.5, { dir: 'z', nof: 1 });
      B.room(-6.5, -17, 6.5, 0, { h: 5.4, floor: 'dalles', wall: 'pierre', ceil: 'platre', bare: 1, nm: 'Chaufferie' });
      B.room(-19, -5.9, -6.7, -3.1, { h: 2.6, floor: 'dalles', wall: 'pierre', ceil: 'pierre', bare: 1, nm: 'Soute à charbon' });
      B.room(6.7, -9.1, 8.8, -6.9, { h: 2.6, floor: 'planches', wall: 'planches', ceil: 'planches', bare: 1, nm: 'Monte-charge' });
      B.at(-3.4, 0, -14.6, 0, () => X.chaudiere(B));
      // la vapeur : de la chaudière au panneau, puis du panneau au monte-charge
      const T = (P, r = .055) => { for (let i = 0; i < P.length - 1; i++) { B.bar('fer', P[i], P[i + 1], r, 14); if (i) B.ball('fer', ...P[i], r * 1.35, r * 1.35, r * 1.35, 12); } }; T([[-2.1, 2.6, -14.6], [-.6, 2.6, -14.6], [-.6, 2.6, -16.8], [-.6, 1.53, -16.8], [.60, 1.53, -16.8]]); T([[3.68, 1.53, -16.8], [5.9, 1.53, -16.8], [5.9, 4.6, -16.8], [5.9, 4.6, -8], [6.5, 4.6, -8]]);
      for (const [x, y, z] of [[-.6, 2.05, -16.8], [5.9, 3.0, -16.8]]) B.at(x, y, z, 0, () => B.lathe('fer', [[.06, -.05], [.10, -.05], [.10, -.015], [.075, -.01], [.075, .01], [.10, .015], [.10, .05], [.06, .05]], 18));
      B.box('fer', 2.14, .52, -16.96, 3.3, 2.02, .05, { bv: .01 }); for (const x of [.46, 3.82]) B.box('fer', x, 0, -16.93, .07, 2.6, .07, { bv: .01 });
      for (const [L, y, x, z, ry] of [[7, 4.4, -6.5, -9, PI / 2], [6, 3.9, 6.5, -6.5, -PI / 2]]) B.at(x, 0, z, ry, () => X.pipes(B, L, y, 3));
      ampoule(B, 2.1, -14.4, 3.1, 5.4, 4.2, [1, .78, .46]); ampoule(B, -.4, -6.2, 3.2, 5.4, 3.4, [1, .72, .4]); ampoule(B, -10.5, -4.5, 2.1, 2.6, 1.6, [1, .62, .32]); ampoule(B, 7.8, -8, 2.25, 2.6, 1.8, [1, .8, .5]); ampoule(B, -16.6, -4.5, 2.15, 2.6, 1.1, [1, .5, .25]);
      // charbon
      const tas = (x, z, r, h, n) => { B.T([.13, .12, .125], () => { B.at(x, 0, z, B.r() * 6, () => B.lathe('gravier', [[r, 0], [r * .82, h * .25], [r * .5, h * .7], [r * .2, h * .95], [.001, h]], 18, { fl: .10, fn: 5 })); for (let i = 0; i < n; i++) { const a = B.r() * 6.28, d = r * (.35 + B.r() * .8), s = .05 + B.r() * .08; B.ball('gravier', x + cos(a) * d, Math.max(.03, h * (1 - d / r) * .9), z + sin(a) * d, s, s * .8, s, 7, { nz: .2 }); } }); B.solid(x, z, r * 1.5, r * 1.5); };
      tas(-5.4, -1.2, .95, .75, 26); tas(-5.6, -9.3, .8, .55, 20); tas(-17.6, -3.7, .75, .5, 12); B.at(-4.3, 0, -8.2, .5, () => X.barrel(B)); B.at(5.7, 0, -11.2, .3, () => X.crate(B, .8)); B.at(5.8, .81, -11.2, .7, () => X.crate(B, .5)); B.at(5.6, 0, -13.0, 0, () => X.barrel(B)); B.at(5.9, 0, -1.0, .1, () => X.crate(B, .7)); B.at(4.9, 0, -.8, 0, () => X.barrel(B)); B.at(-2.2, 0, -.55, 0, () => X.shelf(B, 1.4, 2, .3, 'boxes'));
      B.bar('bois', [-5.2, .05, -9.9], [-6.35, 1.35, -10.2], .018, 9); B.at(-5.2, .03, -9.9, .3, () => B.box('fer', 0, 0, .1, .26, .02, .34, { bv: .008 }));
      for (const x of [-11, -15]) B.box('brut', x, 2.42, -4.5, .16, .16, 2.8); for (const e of [-1, 1]) B.bar('fer', [7.75 + e * .3, 2.6, -8], [7.75 + e * .3, 2.3, -8], .02, 8);
    },
    objs: (() => {
      const O = {
        d0: { k: 'door', p: [0, 0, .06], w: 1.2, h: 2.2, m: 'planches' }, lift: { k: 'bars', p: [6.6, 0, -8], ry: PI / 2, w: 2.0, h: 2.5, col: [.3, 2.1] },
      };
      // t0 : forme, r0 : quart de tour au départ ; 0 : vannes dorées (Camille), 1 : vannes bleues (Sacha)
      const P = { v01: ['L', 0, 0], v02: ['L', 2, 1], v12: ['I', 0, 0], v22: ['L', 1, 1], v21: ['I', 1, 0], v20: ['L', 3, 1], v30: ['L', 0, 0], v31: ['L', 2, 1], v41: ['I', 0, 0], v11: ['I', 0], v10: ['L', 2], v00: ['I', 1], v32: ['L', 1], v42: ['I', 1], v40: ['L', 0] };
      for (const k in P) { const [t0, r0, who] = P[k], x = +k[1], y = +k[2]; O[k] = { k: 'tuyau', t0, r0, g: [x, y], p: [.9 + x * .62, 2.15 - y * .62, -16.9], t: 'Tourner', r: 2.3, ...(who === undefined ? { fixe: 1 } : { who }) }; }
      return O;
    })(),
    docs: [
      { p: [5.9, .72, -1.0], ry: -.5, img: 'papier', t: 'Mot du chauffeur', b: 'J’arrête, Madame. Je rends les clés.\n\nLa nuit, ça court dans la soute. Ça hurle avec des voix d’enfants, mais ce ne sont pas des enfants.\n\nQuand la cloche de la chapelle sonne, ils se taisent. C’est tout ce que j’ai compris.' }
    ],
    peeks: [],
    steps: [
      { k: 'tuyaux', ids: ['v00', 'v10', 'v20', 'v30', 'v40', 'v01', 'v11', 'v21', 'v31', 'v41', 'v02', 'v12', 'v22', 'v32', 'v42'], src: [0, 1, 3], fin: [4, 1, 1], sol: { v01: 2, v02: 0, v12: 1, v22: 3, v21: 0, v20: 1, v30: 2, v31: 0, v41: 1 }, obj: 'Amenez la vapeur jusqu’au monte-charge : vannes dorées pour {0}, bleues pour {1}', hu: [{ nv: 2, pv: 5, m: 1, after: 17, p: [[-17.2, -4.7], [5.0, -2.2]] }], open: ['lift'] },
      { k: 'traque', obj: 'La vapeur l’a réveillé. Il vient de la soute à charbon', hu: [{ nv: 3, pv: 6, m: 0, after: 2, p: [[-17.2, -4.7], [0, -1.4]] }] },
      { k: 'exit', p: [7.6, -8], r: 1.7, obj: 'Montez dans le monte-charge, ensemble' },
    ],
  },
  {
    id: 'a1-8', title: 'Le réfectoire', amb: 'maison', start: [[-.6, -1.4, 0], [.6, -1.4, 0]], fog: [.018, 0x0a0f18], env: .8,
    build(B) {
      B.sun = { d: [.60, -.58, -.18], c: MOON.map(v => v * 2.5), soft: .025 };
      for (let i = 0; i < 5; i++) B.open(-5, -3.6 - i * 5, 1.3, 2.7, { y: 1.1, k: 'win', i: .5, c: MOON, dir: 'z' }); B.open(0, 0, 1.6, 2.5); for (const x of [5, 5.2]) B.open(x, -21.5, 1.5, 2.4, { dir: 'z' }); for (const z of [-27, -27.2]) B.open(8.3, z, 1.5, 2.4, { nof: 1 });
      B.room(-5, -27, 5, 0, { h: 4.6, floor: 'damier', wall: 'enduit', ceil: 'platre', wains: 1.25, wm: 'bois', nm: 'Réfectoire' });
      B.room(5.2, -27, 11.4, -17, { h: 3.2, floor: 'dalles', wall: 'enduit', ceil: 'platre', wains: 1.5, wm: 'faience', flat: 1, nm: 'Cuisine' });
      B.room(7.4, -30, 9.2, -27.2, { h: 2.7, floor: 'pierre', wall: 'pierre', ceil: 'pierre', bare: 1, nm: 'Passage' });
      for (const z of [-6, -13, -20]) B.box('bois', 0, 4.3, z, 10, .3, .24);
      // deux rangées de longues tables, les bols encore en place
      const bol = (x, z, c) => B.at(x, .765, z, 0, () => B.T(c ? [1.0, .95, .85] : [.8, .86, .95], () => B.lathe('faience', [[.034, 0], [.036, .008], [.062, .028], [.072, .056], [.068, .056], [.056, .028], [.001, .014]], 22, { dbl: 1 })));
      for (const e of [-1, 1]) for (let k = 0; k < 4; k++) { const z = -4.9 - k * 3.9; if (e < 0 && k === 3) continue; B.at(e * 2.9, 0, z, PI / 2, () => X.table(B, 3.1, .82, .76)); for (const s of [-1, 1]) B.at(e * 2.9 + s * .72, 0, z, PI / 2, () => X.bench(B, 2.8)); for (let i = 0; i < 3; i++) for (const s of [-1, 1]) if (B.r() < .8) bol(e * 2.9 + s * .22, z - 1 + i, i % 2); if (k % 2 === (e > 0 ? 1 : 0)) B.at(e * 2.9, 0, z, 0, () => X.candle(B, 0, .76, .45, 1.7)); }
      B.at(-2.9, 0, -16.6, PI / 2, () => X.table(B, 3.1, .82, .76)); bol(-2.7, -15.6, 1); bol(-3.1, -17.4, 0); B.at(-2.2, 0, -16.5, PI / 2 + .12, () => X.bench(B, 2.8));
      ampoule(B, 0, -9.5, 3.0, 4.6, 2.3, [1, .8, .5]); B.at(1.7, 0, -22.2, 0, () => X.table(B, .8, .7, .76, 'bois', 1)); B.at(1.7, 0, -22.2, 0, () => B.light(.1, 1.9, .3, [1, .74, .42], 1.6, .1)); B.at(3.9, 0, -26.7, 0, () => X.shelf(B, 1.6, 2.2, .32, 'boxes')); B.at(0, 0, -26.6, 0, () => X.radiator(B, 1.6)); B.at(4.75, 0, -1.6, -PI / 2, () => X.shelf(B, 1.5, 2.1, .3, 'boxes'));
      B.at(4.99, 2.35, -11, -PI / 2, () => X.clock ? B.decal('cadran', 0, 0, .03, 0, .8, .8) : 0);
      // cuisine
      B.at(8.3, 0, -21.6, 0, () => { X.table(B, 2.6, 1.05, .86); X.pans(B, 2.2, 2.25); }); ampoule(B, 8.3, -21.4, 2.45, 3.2, 3.4, [1, .82, .54]); ampoule(B, 8.3, -28.9, 2.2, 2.7, 1.1, [1, .7, .4]); B.at(11.05, 0, -20.0, -PI / 2, () => X.stove(B)); B.at(11.05, 0, -22.4, -PI / 2, () => X.counter(B, 2.2)); B.at(6.3, 0, -26.65, 0, () => X.counter(B, 1.7)); B.at(10.4, 0, -17.35, 0, () => X.shelf(B, 1.5, 2.1, .32, 'jars')); B.at(6.6, 0, -17.5, 0, () => X.crate(B, .62)); B.at(10.7, 0, -26.4, .2, () => X.barrel(B));
    },
    objs: {
      d0: { k: 'door2', p: [0, 0, .06], w: 1.6, h: 2.5 }, phono: { k: 'gramo', p: [1.7, .775, -22.2], ry: .2, t: 'Arrêter la musique', r: 2.3 },
      bal: { k: 'balance', p: [8.3, .865, -21.55], but: 9, t: 'Poser ou reprendre un poids', r: 2.4 },
      p2: { k: 'poids', kg: 2, p: [6.1, .905, -26.55], t: 'Prendre le poids de 2', r: 2.3 }, p3: { k: 'poids', kg: 3, p: [6.6, .635, -17.5], t: 'Prendre le poids de 3', r: 2.3 }, p4: { k: 'poids', kg: 4, p: [10.98, .905, -22.2], t: 'Prendre le poids de 4', r: 2.3 }, p8: { k: 'poids', kg: 8, p: [10.98, .905, -23.0], t: 'Prendre le poids de 8', r: 2.3 },
      grille: { k: 'portc', p: [8.3, 0, -27.1], w: 1.5, h: 2.4, col: [1.6, .3] },
    },
    docs: [
      { p: [2.7, .78, -8.0], ry: -1.3, img: 'papier', t: 'Règle du réfectoire', b: 'Tant que la musique joue, on peut marcher.\n\nQuand la musique s’arrête, plus personne ne bouge. Pas un doigt. Pas un cil.\n\nCelui qu’elle voit bouger recommence depuis la porte.' }
    ],
    peeks: [],
    steps: [
      { k: 'soleil', o: 'phono', zone: [-5, -20.6, 5, -3.0], back: [0, -1.6], fig: [-3.3, -25.4, PI], obj: 'Avancez quand la musique joue. Quand elle s’arrête, ne bougez plus' },
      { k: 'traque', obj: 'Elle est furieuse. Elle revient par la grande porte', hu: [{ nv: 3, pv: 6, m: 1, after: 1.5, p: [[0, -1.5], [-3.6, -25.6]] }] },
      { k: 'balance', ids: ['p2', 'p3', 'p4', 'p8'], o: 'bal', but: 9, obj: 'Dans la cuisine, faites pencher la balance juste : il faut 9', open: ['grille'] },
      { k: 'exit', p: [8.3, -28.4], r: 1.6, obj: 'Passez sous la grille, ensemble' },
    ],
  },
  {
    id: 'a1-9', title: 'La chapelle', amb: 'vent', start: [[-.6, -1.4, 0], [.6, -1.4, 0]], fog: [.014, 0x0b1020], env: .8, pas: 'pierre',
    build(B) {
      B.sun = { d: [-.62, -.62, .10], c: [.95, 1.15, 1.75], soft: .02 }; const V = [[.95, .30, .22], [.25, .45, 1.1], [.95, .68, .25], [.35, .8, .5]];
      for (let i = 0; i < 4; i++) for (const e of [-1, 1]) B.open(e * 6, -4 - i * 5.6, 1.3, 3.8, { y: 2.6, k: 'win', i: e > 0 ? .8 : .45, c: V[(i + (e > 0 ? 0 : 2)) % 4], dir: 'z', nx: 3, ny: 7, fm: 'fer' });
      B.open(0, -30, 2.6, 4.6, { y: 3.0, k: 'win', i: .9, c: [.55, .62, 1.05], nx: 5, ny: 8, fm: 'fer' }); B.open(0, 0, 1.6, 2.6, { fm: 'pierre' }); for (const x of [6, 6.2]) B.open(x, -26.2, 1.2, 2.3, { dir: 'z', fm: 'pierre' });
      B.room(-6, -30, 6, 0, { h: 9, floor: 'dalles', wall: 'pierre', ceil: 'planches', bare: 1, t: .3, nm: 'Chapelle' }); B.room(6.2, -27.2, 9.4, -25.2, { h: 3.4, floor: 'pierre', wall: 'pierre', ceil: 'pierre', bare: 1, nm: 'Escalier' });
      // piliers engagés et nervures de la voûte
      for (let i = 0; i < 6; i++) { const z = -1.2 - i * 5.6; if (z < -29.5) continue; const P = []; for (let k = 0; k <= 26; k++) { const a = PI * k / 26; P.push([-cos(a) * 5.78, 4.6 + sin(a) * 4.15, z]); } B.tige('calcaire', P, P.map(() => .15), 10); for (const e of [-1, 1]) { B.at(e * 5.8, 0, z, 0, () => B.lathe('calcaire', [[.30, 0], [.30, .22], [.24, .30], [.19, .36], [.18, 4.2], [.25, 4.42], [.29, 4.5], [.29, 4.62]], 18)); B.solid(e * 5.85, z, .4, .5); } }
      // bancs ; l'allée et les côtés restent libres
      for (let i = 0; i < 6; i++) { const z = -5.2 - i * 2.1; for (const e of [-1, 1]) { if (i === 3 && e < 0 || i === 1 && e > 0) continue; B.at(e * 3.1, 0, z, PI + (B.r() - .5) * .10, () => { X.bench(B, 2.5); B.box('bois', 0, .62, .155, 2.5, .34, .035, { bv: .010 }); for (const u of [-1, 1]) B.box('bois', u * 1.2, .40, .155, .07, .58, .05, { bv: .008 }); }); } } B.at(3.2, .2, -7.4, PI + .5, () => X.bench(B, 2.4), 1, 1.35); B.solid(3.2, -7.4, 2.2, .7);
      // chœur
      for (let i = 0; i < 2; i++) B.box('calcaire', 0, 0, -26.9 - i * .4, 7 - i * .8, .15 * (i + 1), 4.2 - i * .8, { bv: .02 }); B.solid(0, -27.6, 5.4, 3.6); B.box('calcaire', 0, .3, -27.6, 2.6, .98, .95, { bv: .03 }); B.box('calcaire', 0, 1.28, -27.6, 2.9, .12, 1.15, { bv: .025 }); B.at(0, 1.403, -27.6, 0, () => X.cloth(B, 1.2, 1.1, 0, 'lin')); for (const x of [-1.15, -.85, .85, 1.15]) X.candle(B, x, 1.41, -27.75, 1.5);
      for (const e of [-1, 1]) { B.at(e * 3.7, 0, -23.4, 0, () => { B.lathe('laiton', [[.19, 0], [.17, .03], [.05, .10], [.025, .16], [.022, 1.32], [.05, 1.37], [.13, 1.40], [.13, 1.43]], 20); X.candle(B, 0, 1.43, 0, 2.6); B.solid(0, 0, .35, .35); }); }
      B.at(-4.9, 0, -28.2, .6, () => X.statue(B)); for (let i = 0; i < 9; i++) B.at(4.35 + (i % 3) * .30, 0, -28.7 + (i / 3 | 0) * .28, 0, () => X.candle(B, 0, .62 + (i / 3 | 0) * -.12, 0, i % 2 ? .5 : 0)); B.box('fer', 4.65, 0, -28.42, 1.1, .5, .95, { bv: .01 }); B.solid(4.65, -28.42, 1.1, .95);
      ampoule(B, 7.8, -26.2, 2.4, 3.4, 1.8, [1, .76, .44]); B.at(-5.2, 0, -1.2, .3, () => X.crate(B, .7)); B.at(5.1, 0, -1.0, 0, () => X.dust(B, 1.0, 1.4, .8));
    },
    objs: {
      d0: { k: 'door2', p: [0, 0, .06], w: 1.6, h: 2.6 }, corde: { k: 'corde', p: [-3.9, 1.55, -20.6], h: 7.6, t: 'Sonner la cloche', r: 2.4 }, door: { k: 'door', p: [6.1, 0, -26.2], ry: PI / 2, w: 1.2, h: 2.3 },
    },
    docs: [
      { p: [0, 1.43, -27.25], ry: .1, img: 'papier', r: 3.4, t: 'Prière de Mme Orsel', b: 'Pardonnez-moi pour les cris.\n\nJe les ai pris à neuf enfants pour qu’ils dorment sans peur. J’ai cru bien faire.\n\nLe plus grand n’est à aucun d’eux. Celui-là, c’est le mien.' }
    ],
    peeks: [],
    steps: [
      { k: 'goto', p: [0, -18.6], r: 2.2, obj: 'Remontez l’allée de la chapelle, ensemble' },
      { k: 'traque', cl: 'corde', obj: 'Le plus grand des hurleurs. La cloche les renverse tous', hu: [{ nv: 4, pv: 10, m: 0, after: 1, p: [[0, -1.6], [-5, -26], [4.9, -24.6]] }, { nv: 1, pv: 4, m: 1, after: 40, p: [[0, -1.6], [-4.9, -24.4], [4.9, -24.6]] }], open: ['door'] },
      { k: 'exit', p: [7.8, -26.2], r: 1.6, obj: 'Prenez l’escalier du bureau d’Orsel, ensemble' },
    ],
  },
];
