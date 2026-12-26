/* Aventure 4 — Puits n° 9 */
import { X } from './props.js';
const { PI } = Math;
const lampe = (B, x, y, z, i = 2.4) => { B.at(x, y, z, 0, () => { B.box('fer', 0, -.02, 0, .16, .02, .16); B.T([1, .75, .4], () => B.cyl('uni', 0, 0, 0, .05, .05, .14, 10)); B.box('fer', 0, .14, 0, .16, .025, .16); B.tube('fer', [[-.05, .16, 0], [0, .24, 0], [.05, .16, 0]], .005); B.flame(0, .07, 0, [1, .62, .28], 1.1); B.light(0, .1, .16, [1, .6, .28], i, .05, 9); }); };
/* galerie : parois et voûte de roche, cadres de bois */
const tunnel = (B, x0, z0, x1, z1, h, o = {}) => { const V = Math.abs(z1 - z0) > Math.abs(x1 - x0); if (!o.nof) B.floor('gravier', Math.min(x0, x1) - (V ? o.w || 2 : 0), Math.min(z0, z1) - (V ? 0 : o.w || 2), Math.max(x0, x1) + (V ? o.w || 2 : 0), Math.max(z0, z1) + (V ? 0 : o.w || 2)); };
const ss = (a, b, v) => { const t = Math.max(0, Math.min(1, (v - a) / (b - a))); return t * t * (3 - 2 * t); };
/* obstacle invisible au cœur d'une paroi */
const mur = (B, x0, z0, x1, z1) => B.solid((x0 + x1) / 2, (z0 + z1) / 2, Math.max(1.0, Math.abs(x1 - x0) + .9), Math.max(1.0, Math.abs(z1 - z0) + .9), true);
/* les deux côtés d'un même tracé, l'un miroir de l'autre */
const cotes = p => [...p, ...p.slice(0, -1).reverse().map(([x, z]) => [-x, z])];
export default {
  id: 'a4', title: 'Puits n° 9', place: 'Concession de Montbrun', year: 'Février', skin: 'galibot', boss: 'contremaitre', tune: [1, 3, 0, 4, 2],
  pitch: 'On vous paie pour sceller une vieille mine. À quatre heures du matin, quelqu’un appelle d’en bas.',
  names: ['Swann', 'Maxime'],
  
  acts: [
    {
      id: 'a4-1', title: 'Le carreau', amb: 'vent', start: [[-.9, 2, 0], [.9, 2, 0]], fog: [.024, 0x10131a], bg: 0x121722, exp: 1.1, pas: 'gravier',
      build(B) {
        B.sun = { d: [-.45, -.65, -.4], c: [.22, .27, .38], soft: .05 }; B.sky = [.024, .030, .042];
        B.floor('sol', -24, -34, 24, 9); B.jusque(-28); B.quad('gravier', [-2.2, .012, 8], [4.4, 0, 0], [0, 0, -9]); B.quad('gravier', [-2.2, .012, -1], [4.4, 0, 0], [0, 0, -10]); B.quad('gravier', [-8, .014, -8], [16, 0, 0], [0, 0, -9]); B.quad('gravier', [-8, .014, -17], [16, 0, 0], [0, 0, -9]);
        for (const [x, z, w, d] of [[0, 5.4, 40, 1], [-13, -14, 1, 42], [13, -14, 1, 42]]) B.solid(x, z, w, d); for (const s of [-1, 1]) B.at(s > 0 ? 1.8 : -12.8, 0, 4.6, 0, () => X.fence(B, 11, 2)); for (let i = 0; i < 12; i++) { const s = i % 2 ? 1 : -1; B.at(s * (14 + B.r() * 7), 0, 6 - i * 3.2, 0, () => X.tree(B, 7 + B.r() * 3, 1, 1)); }
        // chevalement
        B.at(0, 0, -20, 0, () => { for (const [x, z] of [[-3, -3], [3, -3], [-3, 3], [3, 3]]) { B.bar('fer', [x, 0, z], [x * .32, 13, z * .32], .16, 6); B.box('pierre', x, 0, z, .8, .5, .8, { c: 1 }); } for (let k = 1; k < 6; k++) { const y = k * 2.2, s = 3 * (1 - y / 13 * .68); for (const [a, b] of [[[-s, y, -s], [s, y, -s]], [[-s, y, s], [s, y, s]], [[-s, y, -s], [-s, y, s]], [[s, y, -s], [s, y, s]]]) B.bar('fer', a, b, .07, 5); const t = 3 * (1 - (y + 2.2) / 13 * .68); B.bar('fer', [-s, y, s], [t, y + 2.2, t], .05, 5); B.bar('fer', [s, y, -s], [-t, y + 2.2, -t], .05, 5); B.bar('fer', [-s, y, -s], [-t, y + 2.2, t], .05, 5); B.bar('fer', [s, y, s], [t, y + 2.2, -t], .05, 5); } B.box('fer', 0, 13, 0, 2.6, .2, 2.6); B.at(0, 14.2, 0, .865, () => { for (const e of [-1, 1]) { B.at(e * .5, 0, 0, PI / 2, () => X.molette(B, 1.1)); for (const d of [-.17, .17]) for (const q of [-1, 1]) B.poutre('fer', [[e * .5 + d, -1.02, q * .55], [e * .5 + d, -.05, q * .05]], [1, 0, 0], .09, .05); } }); for (const e of [-1, 1]) { B.bar('fer', [e * .324 - .795, 14.2, -e * .381 - .678], [e * .25, 2.6, .2], .02, 5); B.bar('fer', [e * .324 + .607, 14.874, .518 - e * .381], [e > 0 ? 8.45 : 7.75, 1.907, 7.46], .022, 6); } });
        // recette : cage d'ascenseur entre deux murets
        B.at(0, 0, -20, 0, () => { for (const e of [-1, 1]) { B.box('fer', e * 1.05, 0, 0, .1, 2.6, 2.1); B.solid(e * 1.05, 0, .16, 2.1); } B.box('fer', 0, 2.5, 0, 2.2, .12, 2.2); B.box('fer', 0, 0, -1.05, 2.1, 2.5, .08); B.solid(0, -1.05, 2.1, .16); B.quad('planches', [-1, .03, 1.05], [2, 0, 0], [0, 0, -2.1]); lampe(B, .8, 2.0, -.7, 2); });
        // cabane
        B.at(-6.6, 0, -10.6, 0, () => { }); B.open(-4.4, -10.4, 1.1, 2.1, { dir: 'z' }); B.open(-6.8, -8.2, 1, 1, { y: 1.1, k: 'win', i: .8, c: [1, .62, .3] }); B.wall2([-4.4, -13], [-4.4, -8.2], 2.7, .18, { wall: 'brut', bare: 1 }); B.wall2([-9.2, -8.2], [-4.4, -8.2], 2.7, .18, { wall: 'brut', bare: 1 }); B.wall2([-9.2, -13], [-9.2, -8.2], 2.7, .18, { wall: 'brut', bare: 1 }); B.wall2([-9.2, -13], [-4.4, -13], 2.7, .18, { wall: 'brut', bare: 1 }); B.floor('planches', -9.1, -12.9, -4.5, -8.3, .02); B.ceil('brut', -9.1, -12.9, -4.5, -8.3, 2.6); B.quad('brut', [-4, 2.69, -7.8], [-5.6, 0, 0], [0, 1.1, -2.9]); B.quad('brut', [-9.6, 2.69, -13.4], [5.6, 0, 0], [0, 1.1, 2.9]); for (const e of [-1, 1]) { const x = e < 0 ? -9.30 : -4.30, pos = [], nor = [], uv = [], ix = []; for (let i = 0; i <= 10; i++) { const z = -13.4 + i * .56, h = 2.66 + 1.14 * (1 - Math.abs(z + 10.6) / 2.8); for (const y of [2.60, h]) { pos.push([x, y, z]); nor.push([e, 0, 0]); uv.push([-z * e / 2, y / 2]); } if (i < 10) { const k = i * 2; e < 0 ? ix.push(k, k + 2, k + 3, k, k + 3, k + 1) : ix.push(k, k + 3, k + 2, k, k + 1, k + 3); } } B.mesh('brut', pos, nor, uv, ix); } B.bar('fer', [-9.65, 3.83, -10.6], [-3.95, 3.83, -10.6], .055, 8); B.quad('ardoise', [-9.6, 2.72, -7.8], [5.6, 0, 0], [0, 1.1, -2.9]); B.quad('ardoise', [-4, 2.72, -13.4], [-5.6, 0, 0], [0, 1.1, 2.9]); for (const [x, z] of [[-9.29, -13.09], [-4.31, -13.09], [-4.31, -8.11], [-9.29, -8.11]]) B.box('brut', x, 0, z, .22, 2.78, .22, { bv: .012 }); for (const [z, d] of [[-13.13, 1], [-8.07, 1]]) for (const y of [.02, 2.58]) B.box('brut', -6.8, y, z, 4.8, .16, .07, { bv: .008 }); for (const x of [-9.33, -4.27]) for (const y of [.02, 2.58]) if (y > 1 || x < -5) B.box('brut', x, y, -10.6, .07, .16, 4.8, { bv: .008 }); for (const z of [-13.4, -7.84]) B.box('brut', -6.8, 2.66, z, 5.7, .15, .035, { bv: .006 }); for (const x of [-9.62, -3.98]) for (const e of [-1, 1]) B.at(x, 3.25, -10.6 + e * 1.42, 0, () => B.box('brut', 0, -.09, 0, .035, .18, 3.1, { bv: .006 }), 1, e * .363);
        B.at(-6.8, 0, -10.6, 0, () => { X.table(B, 1.3, .7, .78, 'brut'); X.bulb(B, 2.1, 2.6, 2.6); }); B.at(-6.8, 0, -11.4, 0, () => X.chair(B)); B.at(-8.7, 0, -12, PI / 2, () => X.stove(B)); B.at(-5.2, 0, -12.6, 0, () => X.shelf(B, 1, 1.9, .3, 'boxes'));
        // machinerie
        B.at(7, 0, -13, 0, () => X.extraction(B)); B.at(4.4, 0, -11.28, 0, () => { X.tableau(B, [-.9, -.3, .3, .9]); lampe(B, 0, 2.54, .31, 2.4); });
        B.at(-2.6, 0, -16, .1, () => X.cart(B, 1)); B.at(5.4, 0, -17, 1.2, () => X.cart(B, 0)); B.at(3.2, 0, .6, 0, () => X.lamppost(B, 1, 4.5)); B.at(-3.6, 0, -4.8, .3, () => X.crate(B, .8)); B.at(-4.3, 0, -5.2, 0, () => X.barrel(B)); for (let i = 0; i < 4; i++) B.at(9.5, .12 + (i > 2 ? .22 : 0), -4 + (i % 3) * .3, 0, () => B.bar('ecorce', [-1.6, 0, 0], [1.6, 0, 0], .13, 8)); for (let i = 0; i < 26; i++) { const x = (B.r() - .5) * 22, z = 4 - B.r() * 32; if (Math.abs(x) > 3.2 || z < -24) B.at(x, 0, z, 0, () => X.rock(B, .15 + B.r() * .4, .1 + B.r() * .25)); }
      },
      objs: {
        voile: { k: 'seal', p: [0, 1.35, -18.6], R: 1.15 },
        tel: { k: 'phone', p: [-9.0, 1.55, -9.6], ry: PI / 2, t: 'Décrocher' }, 
        ...Object.fromEntries([1, 0, 0, 1].map((v, i) => ['e' + i, { k: 'switch', p: [3.5 + i * .6, 1.5, -11.2], n: ['TREUIL', 'POMPE', 'SIRENE', 'CAGE'][i], t: 'Basculer « ' + ['Treuil', 'Pompe', 'Sirène', 'Cage'][i] + ' »' }])),
        ...Object.fromEntries([1, 0, 0, 1].map((v, i) => ['f' + i, { k: 'mark', see: 0, s: v ? 'haut' : 'bas', p: [-8.4 + i * .95, 2.05, -8.32], ry: PI, st: [1, 1] }])), ...Object.fromEntries(['TREUIL', 'POMPE', 'SIRENE', 'CAGE'].map((n, i) => ['g' + i, { k: 'prop', p: [-8.4 + i * .95, 1.6, -8.33], ry: PI, dy: -9, draw: B => { B.box('planches', 0, 0, -.02, .82, .20, .02); B.decal('laiton:' + n, 0, .10, .01, 0, .70, .155); } }])),
        cg: { k: 'bars', p: [0, 0, -18.9], w: 2, h: 2.4, col: [2.1, .2] },
      },
      docs: [
        { p: [-6.7, .8, -10.5], ry: .1, img: 'papier', t: 'Ordre de fermeture', b: 'Puits n° 9, à Montbrun.\n\nIl est ordonné de fermer l’accès avant l’aube. Ne pas descendre. Ne pas répondre aux bruits : c’est la roche.\n\nToute personne restée au fond sera réputée absente.' }
      ],
      vus: ['Treuil', 'Pompe', 'Sirène', 'Cage'].map((w, i) => ({ w, m: 'f' + i, p: [-8.4 + i * .95, 1.7, -8.33] })),
      peeks: [[8.6, -20, 8], [-7.6, -19, 7]],
      steps: [
        { k: 'use', o: 'tel', obj: 'Répondez au téléphone, dans la cabane' },
        { k: 'switches', ids: ['e0', 'e1', 'e2', 'e3'], goal: [1, 0, 0, 1], obj: 'Mettez les quatre interrupteurs du treuil dans la bonne position' },
        { k: 'calm', tip: 1, obj: 'Quelqu’un est remonté avec la cage. Une seule magie suffit pour l’apaiser', spawn: [{ k: 'petit', n: 'Aimé', p: [2.6, -23], t: 'La dame du téléphone, nous on ne la connaît pas.', v: 'a4_g1' }] },
        { k: 'seal', o: 'voile', sz: 3.8, obj: 'Un voile de suie ferme la cage. Lancez vos deux magies en même temps', open: ['cg'] },
        { k: 'exit', p: [0, -19.6], r: 1.35, obj: 'Entrez dans la cage, ensemble' },
      ],
    },
    {
      id: 'a4-2', title: 'La galerie des petits', amb: 'mine', start: [[-.6, -1.2, 0], [.6, -1.2, 0]], fog: [.034, 0x0c0b0a], exp: 1.4, pas: 'gravier',
      build(B) {
        B.floor('gravier', -3, -18, 3, 2.2); B.floor('gravier', -8.2, -32.4, 8.2, -18); B.floor('gravier', -3, -47.2, 3, -32.4);
        for (const e of [-1, 1]) { mur(B, e * 2.6, 1.4, e * 2.6, -17.2); mur(B, e * 7.6, -17.6, e * 2.6, -17.6); mur(B, e * 7.8, -18, e * 7.8, -32); mur(B, e * 7.6, -32.6, e * 2.2, -32.6); mur(B, e * 2.6, -33, e * 2.6, -46); } mur(B, -2, 2, 2, 2); mur(B, -2, -47, 2, -47);
        const ciel = (x, z) => 2.72 + .95 * ss(-18.2, -19.6, z) * ss(-32, -30.6, z) - .55 * ss(5.4, 7.6, Math.abs(x)); X.paroi(B, cotes([[0, 1.5], [-2.1, 1.5], [-2.1, -18.1], [-7.3, -18.1], [-7.3, -32.1], [-2.0, -32.1], [-2.1, -46.5], [0, -46.5]]), (x, z) => ciel(Math.min(5, Math.abs(x)), z) + .1);
        X.voute(B, -3.1, -18.7, 3.1, 2.3, ciel); X.voute(B, -8.3, -32.9, 8.3, -17.9, ciel); X.voute(B, -3.1, -47.4, 3.1, -32.0, ciel);
        for (let i = 0; i < 7; i++) B.at(0, 0, .2 - i * 2.7, 0, () => X.timber(B, 3.4, 2.4)); for (let i = 0; i < 4; i++) if (i !== 0) B.at(0, 0, -33.4 - i * 3, 0, () => X.timber(B, 3.4, 2.4)); for (const [x, z] of [[-3.6, -22], [3.6, -22], [-3.6, -28], [3.6, -28]]) B.at(x, 0, z, 0, () => { B.bar('ecorce', [0, 0, 0], [0, 4.3, 0], .13, 9); B.solid(0, 0, .3, .3); });
        B.at(0, 0, .5, 0, () => X.rails(B, 19)); B.at(0, 0, -32.2, 0, () => X.rails(B, 14)); B.at(0, .100, -44.8, 0, () => X.cart(B, 1)); B.at(5.6, 0, -19.4, .7, () => X.cart(B, 0)); B.at(-5.6, 0, -30.4, .4, () => X.cart(B, 1));
        for (const [x, y, z, i] of [[-1.55, 1.9, -5, 2.2], [1.55, 1.9, -12.8, 2.2], [-3.6, 2.1, -21.8, 2.6], [3.6, 2.1, -27.8, 2.6], [1.5, 1.9, -36, 2], [-1.5, 1.9, -42, 2.2], [3.4, 1.2, -19.3, 1.6]]) lampe(B, x, y, z, i);
        B.at(3.4, 0, -19.3, 0, () => X.crate(B, .8)); B.at(3.2, .8, -19.4, 0, () => 0); B.at(-1.3, 0, -8.4, .3, () => X.crate(B, .5)); B.at(6.4, 0, -30.8, 0, () => { X.crate(B, .7); B.at(-.8, 0, .2, .4, () => X.barrel(B, .7, .24)); }); for (let i = 0; i < 5; i++) B.at(-6.6 + i * .3, 0, -19.2, 0, () => B.bar('bois', [0, 0, 0], [.15, 1.2, -.3], .018));
        for (let i = 0; i < 24; i++) { const z = 0 - B.r() * 45, w = z < -18 && z > -32 ? 6.2 : 1.5, x = (B.r() < .5 ? -1 : 1) * (w - B.r() * .5); B.at(x, 0, z, 0, () => X.rock(B, .1 + B.r() * .22, .08 + B.r() * .2)); }
        // quatre aiguillages contre les parois de la salle
        for (const [x, z] of [[-6.4, -22.4], [-6.4, -27], [6.4, -22.4], [6.4, -27]]) B.at(x, 0, z, 0, () => { B.box('brut', 0, 0, 0, .3, .8, .3, { bv: .014, t: 2.9 }); B.solid(0, 0, .3, .3); });
      },
      objs: {
        ...Object.fromEntries([[-6.4, -22.4], [-6.4, -27], [6.4, -22.4], [6.4, -27]].map(([x, z], i) => ['a' + i, { k: 'lever', p: [x - Math.sign(x) * .16, .9, z], ry: x < 0 ? PI / 2 : -PI / 2, t: 'Actionner l’aiguillage ' + (i + 1) }])),
        winch: { k: 'crank', p: [2.0, 1.05, -31.75], ry: 0, t: 'Tenir le treuil', hold: 1 }, pw: { k: 'prop', p: [2.0, 0, -31.86], dy: -9, draw: B => B.box('brut', 0, 0, 0, .3, 1.4, .16, { bv: .012, t: 2.9 }) }, porte: { k: 'portc', p: [0, 0, -32.7], w: 2.6, h: 2.4, col: [3.6, .4] }, cale: { k: 'lever', p: [-1.75, 1.1, -39], ry: PI / 2, t: 'Caler la herse' }, pc: { k: 'prop', p: [-1.86, 0, -39], dy: -9, draw: B => B.box('brut', 0, 0, 0, .16, 1.3, .3, { bv: .012, t: 2.9 }) },
        tel: { k: 'phone', p: [1.8, 1.45, -41], ry: -PI / 2, t: 'Décrocher' }, pt: { k: 'prop', p: [1.92, 0, -41], dy: -9, draw: B => { for (const e of [-1, 1]) B.box('brut', 0, 0, e * .105, .09, 1.9, .205, { bv: .008 }); for (const y of [.3, 1.62]) B.box('brut', .06, y, 0, .04, .13, .4, { bv: .006 }); } }, wag: { k: 'block', p: [0, 0, -45], col: [1.4, 1] },
      },
      docs: [
        { p: [3.4, .82, -19.1], ry: .1, img: 'cahier', t: 'Carnet du chef d’équipe, mars 1906', b: 'Enfants descendus ce matin : neuf. Ils passent où les adultes ne passent pas.\n\nExplosion à quatre heures. M. Vasseur a fait murer la galerie, pour étouffer le feu.\n\nOn les entendait encore frapper à midi. Par trois.' }
      ],
      peeks: [[0, -16.4, 7], [5.8, -29, 6]],
      steps: [
        { k: 'goto', p: [0, -21], r: 2.4, obj: 'Suivez les rails' },
        { k: 'choose', ids: ['a0', 'a1', 'a2', 'a3'], rounds: [[[0, 2], [2, 3], 2], [[1, 3], [0, 1], 1]], miss: [{ k: 'suie', p: [0, -30.6] }], obj: 'Actionnez le bon levier, deux fois de suite' },
        { k: 'winch', hold: 'winch', gate: 'porte', latch: 'cale', obj: 'Levez la herse : l’un tient le treuil, l’autre passe dessous', spawnAt: [{ k: 'petit', n: 'Émile', p: [.6, -43], t: 'Il a dit : c’est pour deux jours. Il a dit ça.', v: 'a4_emile' }, { k: 'suie', p: [-1, -42] }] },
        { k: 'use', o: 'tel', obj: 'Le téléphone sonne, au bout de la galerie. Répondez' },
        { k: 'exit', p: [0, -42.6], r: 1.7, obj: 'Continuez derrière le wagonnet, ensemble' },
      ],
    },
    {
      id: 'a4-3', title: 'La salle des pompes', amb: 'mine', start: [[-.6, -1.2, 0], [.6, -1.2, 0]], fog: [.026, 0x0b0c0c], exp: 1.6, pas: 'pierre', eye: [0, -11],
      build(B) {
        B.waters = [{ x0: -8, z0: -22, x1: 8, z1: -12.6, y: -.14, c: 0x07100f, o: .93 }];
        B.floor('dalles', -8, -12.6, 8, 1); B.floor('dalles', -8, -31, 8, -22); B.bnd(-8, -31, 8, 1);
        B.jusque(-30.6); B.open(0, -30.6, 1.8, 2.5); const w = { wall: 'pierre', bare: 1 }; B.wall([-8, 1], [-8, -30.6], 4.6, .3, w); B.wall([8, -30.6], [8, 1], 4.6, .3, w); B.wall([8, 1], [-8, 1], 4.6, .3, w); B.wall([-8, -30.6], [8, -30.6], 4.6, .3, w); X.voute(B, -8.2, -30.8, 8.2, 1.2, (x, z) => 4.75 - .55 * ss(5.6, 8, Math.abs(x)) - .5 * ss(-27.6, -30.4, z) - .5 * ss(-1.6, .8, z));
        for (let r = 0; r < 6; r++) for (let c = 0; c < 6; c++) { const x = -3.6 + (c + .5) * 1.2, z = -22 + (r + .5) * 1.566; B.at(x, 0, z, (B.r() - .5) * .1, () => { for (let k = 0; k < 5; k++) B.box('brut', -.44 + k * .22, -.055 + (B.r() - .5) * .008, 0, .213, .055, 1.46 - B.r() * .03, { bv: .006 }); for (const e of [-.5, .5]) B.box('brut', 0, -.14, e, 1.1, .09, .13, { bv: .008 }); }); } for (const s of [-1, 1]) B.solid(s * 5.9, -17.3, 4.3, 9.2);
        for (const s of [-1, 1]) for (const z of [-5, -10, -25]) B.at(s * 4, 0, z, 0, () => { B.box('pierre', 0, 0, 0, .7, 4.6, .7); B.solid(0, 0, .7, .7, true); });
        // pompes
        for (const s of [-1, 1]) { B.at(s * 6.5, 0, -7.6, 0, () => { B.cyl('fer', 0, 0, 0, .75, .75, 2, 22); B.lathe('fer', [[.82, 0], [.82, .14], [.75, .16]], 22); B.at(0, 2, 0, 0, () => B.lathe('fer', [[.75, 0], [.5, .3], [.14, .42], [.14, 2.6]], 20)); B.at(-s * .78, 1.1, 0, -s * PI / 2, () => B.lathe('laiton', [[.001, .04], [.17, .03], [.17, 0]], 20), 1, 0); B.solid(0, 0, 1.6, 1.6); }); B.bar('fer', [s * 6.5, 1.6, -8.3], [s * 6.5, 1.6, -13.4], .11, 10); B.bar('fer', [s * 6.5, 1.6, -13.4], [s * 6.5, -.3, -13.4], .11, 10); }
        // écurie : les chevaux du fond
        for (let i = 0; i < 3; i++) { for (let k = 0; k < 6; k++) B.box('brut', -7.8, .03 + k * .225, -1.2 - i * 1.7, 2.2, .215, .045, { bv: .006 }); B.box('brut', -6.72, 0, -1.2 - i * 1.7, .15, 1.62, .15, { bv: .012 }); B.solid(-7.2, -1.2 - i * 1.7, 1.6, .16); } for (let i = 0; i < 620; i++) { const k = B.r() * B.r(), a = B.r() * 6.28, l = .07 + B.r() * .16, x = -7.7 + (B.r() - .12) * 1.9 * (1 - k * .4), z = -.2 - B.r() * 4.7, y = .008 + .10 * k, d = [Math.cos(a) * l, (B.r() - .5) * .07, Math.sin(a) * l]; B.T([.75 + B.r() * .5, .72 + B.r() * .45, .62 + B.r() * .3], () => B.bar('paille', [x - d[0], Math.max(.006, y - d[1]), z - d[2]], [x + d[0], Math.max(.006, y + d[1]), z + d[2]], .0030, 3)); } B.decal('laiton:NOIRAUD', -7.83, 1.7, -.4, PI / 2, .56, .15); B.decal('laiton:BIJOU', -7.83, 1.7, -2.1, PI / 2, .56, .15);
        B.at(2.6, 0, -2.6, 0, () => { X.table(B, 2.2, .8, .8, 'brut'); }); lampe(B, 3.4, .81, -2.8, 2.6); lampe(B, -4, 2.2, -4.6, 2.6); lampe(B, 4, 2.2, -10.4, 2.4); lampe(B, -4, 2.2, -25.4, 2.6); lampe(B, 4, 2.2, -24.6, 2.4); lampe(B, -1.4, 2.2, -30.2, 2); B.light(0, .8, -17, [.35, .6, .6], 2.4, .3, 9);
        B.at(6.8, 0, -1, 0, () => X.crate(B, .8)); B.at(-6.6, 0, -28.6, 0, () => X.barrel(B)); B.at(-5.9, 0, -29.2, 0, () => X.barrel(B)); B.at(0, 0, -23, 0, () => X.rails(B, 7)); B.at(6.4, 0, -27.6, .3, () => X.cart(B, 1));
        // tableau aux lampes
        for (let i = 0; i < 4; i++) B.at(7.82, 1.25, -23.4 - i * 1.35, -PI / 2, () => { for (let k = 0; k < 6; k++) B.box('brut', 0, -.5 + k * .217, .02, 1.1, .211, .04, { bv: .005 }); B.box('brut', 0, -.52, .2, .6, .04, .22, { bv: .006 }); B.bar('fer', [0, .55, .04], [0, .5, .2], .012); });
      },
      objs: {
        lev: { k: 'lever', p: [3.0, 1.0, -22.8], ry: PI, t: 'Abaisser le ponton' }, pl: { k: 'prop', p: [3.0, 0, -22.7], dy: -9, draw: B => B.box('fer', 0, 0, 0, .16, 1.1, .14) }, ponton: { k: 'prop', p: [0, 0, -17.3], dy: -9, draw: B => { for (let e = -3; e < 3; e++) for (let k = 0; k < 4; k++) B.box('brut', (e + .5) * .222 + Math.sin(e * 5 + k * 3) * .004, .02 + (Math.sin(e * 3 + k * 7) + 1) * .003, -4.9 + (k + .5) * 2.45, .213, .05, 2.44, { bv: .006 }); }, anim: (b, v) => { b.visible = v > 0; } },
        vL: { k: 'valve', p: [-5.6, 1.1, -7.6], ry: PI / 2, t: 'Ouvrir la vanne', hold: 1 }, vR: { k: 'valve', p: [5.6, 1.1, -7.6], ry: -PI / 2, t: 'Ouvrir la vanne', hold: 1 },
        t1: { k: 'toy', m: 'lampe', p: [1.8, .81, -2.6], t: 'Prendre la lampe', say: 'Moi c’est Louis. Je portais la lumière devant, pour qu’on n’ait pas peur.', v: 'a4_o1', mute: 'Ça toussote, tout bas. Toi, tu n’entends qu’un souffle.' }, t2: { k: 'toy', m: 'gourde', p: [2.2, .81, -2.4], t: 'Prendre la gourde', say: 'Moi c’est Paulin. Ma mère y mettait du café et de la chicorée. J’en gardais pour Bijou, le cheval.', v: 'a4_o2', mute: 'Ça toussote, tout bas. Toi, tu n’entends qu’un souffle.' }, t3: { k: 'toy', m: 'pic', p: [2.65, .81, -2.65], t: 'Prendre le pic', say: 'Moi c’est Achille. C’est moi qui tape. Trois, trois, trois.', v: 'a4_o3', mute: 'Ça toussote, tout bas. Toi, tu n’entends qu’un souffle.' }, t4: { k: 'toy', m: 'cage', p: [3.05, .81, -2.4], t: 'Prendre la cage', say: 'Moi c’est Jeannot. J’avais le canari. Il s’est tu avant nous.', v: 'a4_o4', mute: 'Ça toussote, tout bas. Toi, tu n’entends qu’un souffle.' },
        p1: { k: 'place', p: [7.55, .8, -23.4], t: 'Poser ici' }, p2: { k: 'place', p: [7.55, .8, -24.75], t: 'Poser ici' }, p3: { k: 'place', p: [7.55, .8, -26.1], t: 'Poser ici' }, p4: { k: 'place', p: [7.55, .8, -27.45], t: 'Poser ici' },
        ...Object.fromEntries(['oiseau', 'pic', 'flamme', 'feuille'].map((s, i) => ['s' + i, { k: 'mark', see: 0, s, p: [7.74, 2.1, -23.4 - i * 1.35], ry: -PI / 2, big: 1, st: [3, 3] }])),
        door: { k: 'door2', p: [0, 0, -30.65], w: 1.8, h: 2.5, m: 'planches' }, tel: { k: 'phone', p: [-1.9, 1.45, -30.36], ry: 0, t: 'Décrocher' },
      },
      docs: [
        { p: [2.9, .82, -2.85], ry: .15, img: 'papier', t: 'Rapport de la compagnie, 1907', b: 'Le téléphone de surface a été détruit par l’explosion. Personne n’a donc pu parler avec le fond après quatre heures.\n\nM. Vasseur, contremaître, est descendu couper la ligne lui-même. Il n’est pas remonté.\n\nIl n’y a jamais eu de téléphoniste nommée Mado.' }
      ],
      vus: [{ w: 'Noiraud', g: 'le cheval', p: [-7.8, 1.7, -.4], ry: PI / 2, r: 3.5 }, { w: 'Bijou', g: 'le cheval', p: [-7.8, 1.7, -2.1], ry: PI / 2, r: 3.5 }],
      peeks: [[-6.4, -10.6, 5], [5.6, -29, 5]],
      steps: [
        { k: 'wind', a: 'vL', b: 'vR', time: 8, waves: [{ k: 'suie', p: [-2, -11.6] }], obj: 'Faites baisser l’eau : ouvrez les deux vannes, ensemble' },
        { k: 'walk', see: 1, sym: 'pic', grid: [-3.6, -22, 1.2, 1.566, 6, 6], path: ['...##.', '..##..', '..#...', '.##...', '.###..', '...#..'], back: [0, -11.6], latch: 'lev', set: 'ponton', obj: 'Traversez le plancher pourri : {1} entend où l’on frappe, et guide {0}' },
        { k: 'calm', obj: 'Ils sortent de l’écurie. Restez côte à côte', spawn: [{ k: 'petit', n: 'Rosalie', p: [-6, -26], t: 'Elle a la voix d’une dame. Mais elle respire comme lui.', v: 'a4_rosalie' }, { k: 'petit', n: 'Marius', p: [2, -29], t: 'Ne scellez pas. S’il vous plaît. On est encore tous là.', v: 'a4_marius' }] },
        { k: 'match', items: { t1: 'p3', t2: 'p4', t3: 'p2', t4: 'p1' }, obj: 'Rendez à chaque enfant sa place, au tableau des lampes' },
        { k: 'use', o: 'tel', obj: 'Le téléphone sonne. Répondez une dernière fois', open: ['door'] },
        { k: 'exit', p: [0, -29.6], r: 1.7, obj: 'Allez jusqu’au mur, ensemble' },
      ],
    },
    {
      id: 'a4-4', title: 'Le mur', amb: 'mine', start: [[-.6, -1.2, 0], [.6, -1.2, 0]], fog: [.022, 0x0d0b09], exp: 1.5, pas: 'gravier', eye: [0, -9],
      build(B) {
        B.floor('gravier', -8.8, -22, 8.8, 2.1); const h = 4.8; for (const e of [-1, 1]) { mur(B, e * 8.4, 1, e * 8.4, -19); mur(B, e * 8.4, -19.6, e * 3.6, -19.6); } mur(B, -8, 1.8, 8, 1.8);
        const ciel = (x, z) => h + .1 - .8 * ss(5.2, 8, Math.abs(x)) - .7 * ss(-15.6, -19.2, z) - .5 * ss(-1.4, 1.2, z); X.paroi(B, cotes([[0, 1.3], [-7.9, 1.3], [-7.9, -19.1], [-3.3, -19.1], [-3.3, -22]]).slice(0, 5), (x, z) => ciel(Math.min(6, Math.abs(x)), z) + .2, { s: 1.4 }); X.paroi(B, [[3.3, -22], [3.3, -19.1], [7.9, -19.1], [7.9, 1.3], [0, 1.3]], (x, z) => ciel(Math.min(6, Math.abs(x)), z) + .2, { s: 1.4 }); X.voute(B, -8.8, -22, 8.8, 2, ciel, { s: 1.5 }); B.at(0, 0, .4, 0, () => X.rails(B, 13));
        for (const [x, z] of [[-4.4, -3.5], [4.4, -3.5], [-4.4, -9], [4.4, -9], [-4.4, -14.5], [4.4, -14.5]]) B.at(x, 0, z, 0, () => { B.bar('ecorce', [0, 0, 0], [0, 5, 0], .16, 9); B.solid(0, 0, .36, .36); }); for (const z of [-3.5, -9, -14.5]) B.bar('ecorce', [-5.4, 4.5, z], [5.4, 4.5, z], .15, 9);
        for (const [x, y, z, i] of [[-4.4, 2.2, -3.2, 3], [4.4, 2.2, -8.7, 3], [-4.4, 2.2, -14.2, 3], [4.4, 2.2, -14.2, 3], [0, 3.6, -9, 3.4]]) lampe(B, x, y, z, i);
        for (const e of [-1, 1]) for (const f of [-1, 1]) B.box('brut', e * 3.2, 0, -19.1 + f * .127, .4, 3.62, .25, { bv: .018, t: 3.4 }); for (const f of [-1, 1]) B.box('brut', 0, 3.6 + (f > 0 ? .015 : 0), -19.1 + f * .127, 7, .42, .25, { bv: .018, t: 3.5 }); for (const e of [-1, 1]) B.at(e * 2.72, 3.22, -19.1, 0, () => B.box('brut', 0, -.10, 0, 1.15, .20, .2, { bv: .012 }), 1, 0, -e * .785); B.solid(0, -20.4, 8, .4);
        B.at(-6.6, 0, -1, .3, () => X.cart(B, 1)); B.at(6.4, 0, -1.2, 0, () => X.crate(B, .9)); B.at(5.4, 0, -.8, .2, () => X.crate(B, .6)); B.at(6.9, 0, -17, 0, () => X.barrel(B)); B.at(-6.9, 0, -17.2, 0, () => { X.barrel(B); B.at(.7, 0, .2, 0, () => X.barrel(B)); }); for (let i = 0; i < 26; i++) { const x = (B.r() - .5) * 14, z = -B.r() * 18; if (Math.abs(x) > 1.6) B.at(x, 0, z, 0, () => X.rock(B, .1 + B.r() * .3, .1 + B.r() * .22)); }
        for (const s of [-1, 1]) B.at(s * 7.2, 0, -9, -s * PI / 2, () => X.soufflante(B, -s));
        B.at(0, 0, -10.5, 0, () => 0);
      },
      objs: {
        ombre: { k: 'seal', p: [0, 1.8, -17.2], R: 1.6 }, lam: { k: 'toy', m: 'lampe', p: [5.4, .61, -.8], t: 'Prendre la lampe de Louis', r: 2.6 },
        mur: { k: 'prop', p: [0, 0, -19.4], dy: -9, col: [6.2, .6], draw: B => { for (let r = 0; r < 12; r++) for (let c = 0; c < 9; c++) { const l = .58 + B.r() * .50, t = (B.r() - .45) * .16; B.T([l * (.86 + t), l * .66, l * (.54 - t)], () => B.box('calcaire', -2.7 + c * .68 + (r % 2) * .3 - .1, r * .3, (B.r() - .5) * .07, .64, .27, .4, { bv: .03 })); } } },
        ...Object.fromEntries([-1.8, 0, 1.8].map((x, i) => ['k' + i, { k: 'mark', see: 1, s: 'main', p: [x, 1.2 + (i % 2) * .4, -19.05], ry: 0, big: 1, far: 18 }])),
        cL: { k: 'crank', p: [-6.8, .75, -9], ry: PI / 2, t: 'Pomper l’air vers le mur', hold: 1 }, cR: { k: 'crank', p: [6.8, .75, -9], ry: -PI / 2, t: 'Pomper l’air vers le mur', hold: 1 },
        ped: { k: 'pedestal', p: [0, 0, -14.2], t: 'Poser la lampe de Louis devant lui', col: [.6, .6], m2: 'item', m2t: 'lampe' },
        chA: { k: 'biglever', p: [-2.6, 0, -16.6], t: 'Abattre le mur', col: [.5, .5] }, chB: { k: 'biglever', p: [2.6, 0, -16.6], t: 'Sceller la galerie', col: [.5, .5] },
      },
      docs: [
        { p: [6.4, .92, -1.1], ry: .2, img: 'papier', t: 'Ordre de fermeture, 10 mars 1906', b: 'Puits n° 9, à Montbrun.\n\nIl est ordonné de fermer l’accès avant l’aube. Ne pas descendre. Ne pas répondre aux bruits : c’est la roche.\n\nVasseur, contremaître.' }
      ],
      steps: [
        { k: 'goto', p: [0, -9.4], r: 2.0, obj: 'Approchez-vous du mur', boss: [0, -15.6] },
        { k: 'calm', obj: 'Les derniers petits mineurs approchent. Restez côte à côte', spawn: [{ k: 'petit', n: 'Séraphin', p: [-5.6, -12.6], t: 'Le feu était déjà éteint. Il l’a su le lendemain. Il n’a rien dit.', v: 'a4_seraphin' }, { k: 'petit', n: 'Honorine', p: [5.6, -12.6], t: 'On m’avait coupé les cheveux pour que je puisse descendre.', v: 'a4_honorine' }, { k: 'suie', p: [0, -17.6], after: 2 }] },
        { k: 'call', names: ['Louis', 'Paulin', 'Achille', 'Jeannot', 'Émile', 'Rosalie', 'Marius', 'Séraphin', 'Honorine', 'Aimé'], head: 'Faites l’appel de la remontée', sub: 'Vous avez croisé chacun d’eux.', obj: 'La roche se referme sur vous deux. Appelez les enfants par leur prénom' },
        { k: 'seal', o: 'ombre', n: 3, sz: 4.4, waves: [[{ k: 'suie', p: [-6.4, -16] }, { k: 'suie', p: [6.4, -16] }], [{ k: 'suie', p: [0, -1.4] }, { k: 'suie', p: [-6, -12] }, { k: 'suie', p: [6, -12] }]], obj: 'Répondez-leur : frappez l’ombre de vos deux magies, ensemble, trois fois' },
        { k: 'carry', o: 'lam', to: 'ped', item: 'la lampe de Louis', waves: [{ k: 'suie', p: [-6.4, -9] }, { k: 'suie', p: [6.4, -12] }, { k: 'suie', p: [0, -17.6] }], tune: 1, bossEnd: 1, obj: 'L’un porte la lampe de Louis jusqu’à Vasseur, l’autre le protège' },
        { k: 'choice', a: 'chA', b: 'chB', obj: 'Décidez ensemble : tenez le même levier, en même temps' },
      ],
      endings: {
        a: { t: 'Dix lampes', view: 'aube' },
        b: { t: 'Réputés absents', view: 'nuit' },
      },
    },
  ],
};
