/* Aventure 5 — Le Théâtre Corbin */
import { X } from './props.js';
const { PI, sin } = Math;
const bothZ = (B, x, z, w, h, d = .2) => { B.open(x, z, w, h, { dir: 'z' }); B.open(x + d, z, w, h, { dir: 'z' }); };
/* décor peint de la forêt (tex/foret, tex/arbres). Le public est du côté -z : la gauche des images est du côté +x */
const peint = (B, mat, P, uv, dos) => { const pos = [], nor = [], tx = [], idx = [], m = P.length - 1, n = P[0].length - 1, w = n + 1, s = dos ? 1 : -1; for (let j = 0; j <= m; j++) for (let i = 0; i <= n; i++) { const p = P[j][i], a = P[j][Math.min(n, i + 1)], b = P[j][Math.max(0, i - 1)], k = (a[2] - b[2]) / ((a[0] - b[0]) || 1), l = Math.hypot(k, 1); pos.push(p); nor.push([-k * s / l, 0, s / l]); tx.push(uv(p)); } for (let j = 0; j < m; j++) for (let i = 0; i < n; i++) { const k = j * w + i; dos ? idx.push(k, k + 1, k + w + 1, k, k + w + 1, k + w) : idx.push(k, k + w + 1, k + 1, k, k + w, k + w + 1); } B.mesh(mat, pos, nor, tx, idx); };
const toile = B => { // toile de fond de 15,2 × 6,41 m, percée pour la porte
  const W = 15.2, H = 6.41, g = (x0, x1, y0, y1, nu, nv) => { const P = []; for (let j = 0; j <= nv; j++) { P.push([]); for (let i = 0; i <= nu; i++) { const x = x0 + (x1 - x0) * i / nu, y = y0 + (y1 - y0) * j / nv; P[j].push([x, y, (.030 * Math.sin(x * 2.3 + 1) + .016 * Math.sin(x * 5.3)) * (1 - y / H)]); } } peint(B, 'foret', P, p => [(W / 2 - p[0]) / W, p[1] / H]); };
  g(-W / 2, -.88, .01, H, 26, 22); g(.88, W / 2, .01, H, 26, 22); g(-.88, .88, 2.62, H, 6, 13);
  B.T([.10, .12, .13], () => { for (const s of [-1, 1]) B.box('lin', s * .90, 0, .07, .02, 2.64, .13); B.box('lin', 0, 2.62, .07, 1.82, .02, .13); }); B.bar('bois', [-W / 2 - .1, H + .02, 0], [W / 2 + .1, H + .02, 0], .032, 8); for (const x of [-6.6, -3.3, 0, 3.3, 6.6]) B.bar('lin', [x, H, 0], [x, 8, 0], .009, 5);
};
/* contour des châssis, de bas en haut : bord gauche et bord droit, en mètres (tools/persos/foret_tex.py) */
const CONTOURS = [[[.13,2.24],[.15,2.35],[.11,2.4],[.03,2.3],[.25,2.41],[.38,2.31],[.43,2.37],[.45,2.37],[.45,2.3],[.44,2.14],[.44,2],[.43,2],[.43,2.01],[.43,2.01],[.42,2.01],[.42,2.01],[.42,2.01],[.42,2.01],[.42,2],[.44,2],[.45,1.99],[.46,1.98],[.48,1.97],[.49,1.96],[.5,1.94],[.51,1.93],[.52,1.92],[.49,1.92],[.34,1.95],[.34,2.27],[.28,2.32],[.39,2.34],[.47,2.24],[.56,2.19],[.56,1.96],[.45,1.99],[.13,2.04],[.1,2.27],[.09,2.39],[.09,2.46],[.14,2.36],[.16,2.37],[.27,2.35],[.28,2.29],[.19,2.08],[.16,2.09],[.2,2.33],[.19,2.15],[.05,2.19],[.06,2.24],[.27,2.15],[.21,2.02],[.23,1.94],[.58,1.51],[1.35,1.47]], [[.14,2.32],[.15,2.36],[.15,2.37],[.14,2.45],[.15,2.33],[.2,2.33],[.19,2.33],[.43,2.39],[.51,2.42],[.51,2.4],[.5,2.31],[.5,2.27],[.49,2.27],[.48,2.08],[.49,2.07],[.49,2.07],[.49,2.06],[.49,2.05],[.5,2.05],[.51,2.04],[.52,2.04],[.53,2.04],[.54,2.03],[.54,2.02],[.54,2.01],[.39,2.23],[.36,2.27],[.32,2.32],[.31,2.34],[.32,2.36],[.58,2.25],[.61,2.13],[.61,1.93],[.6,1.92],[.55,1.91],[.21,2.2],[.17,2.25],[.14,2.24],[.11,2.36],[.09,2.4],[.15,2.39],[.11,2.37],[.51,2.33],[.45,2.21],[.5,2.16],[.29,2.2],[.28,2.2],[.38,2.28],[.32,2.37],[.19,2.36],[.15,2.34],[.27,2.23],[.24,1.89],[.62,1.78],[1.51,1.73]]];
const chassis = (B, k) => { // arbre peint sur toile, découpé, tenu par une béquille
  const C = CONTOURS[k], n = C.length - 1, h = 5 / 56, L = (z, m) => C.map(([a, b], j) => Array.from({ length: m + 1 }, (_, i) => [1.25 - b + (b - a) * i / m, j * h, z])), bord = y => C[Math.min(n, Math.round(y / h))];
  peint(B, 'arbres', L(0, 4), p => [(k * 2.5 + 1.25 - p[0]) / 5, (p[1] + h) / 5]); B.T([.62, .55, .42], () => peint(B, 'lin', L(.022, 2), p => [p[0] / 1.6, p[1] / 1.6], 1));
  B.T([.8, .7, .55], () => { for (const q of [0, 1]) { const pos = [], nor = [], tx = [], idx = [], s = q ? -1 : 1; C.forEach((c, j) => { const x = 1.25 - c[q]; for (const z of [0, .022]) { pos.push([x, j * h, z]); nor.push([s, 0, 0]); tx.push([z, j * h]); } if (j < n) { const i = j * 2; s > 0 ? idx.push(i, i + 3, i + 1, i, i + 2, i + 3) : idx.push(i, i + 1, i + 3, i, i + 3, i + 2); } }); B.mesh('bois', pos, nor, tx, idx); } });
  const t = k ? -.10 : .10; for (const s of [-1, 1]) B.box('bois', t + s * .15, .05, .038, .05, 4.1, .032); for (const y of [.22, 1.35, 2.62, 3.75]) { const [a, b] = bord(y); B.box('bois', 1.25 - (a + b) / 2, y, .062, b - a - .22, .055, .024); } B.bar('bois', [t, 2.7, .06], [t + .2, .04, 1.15], .02, 7); B.box('fer', t + .2, 0, 1.15, .20, .08, .30, { bv: .02 }); B.solid(0, .02, 1.8, .3); B.solid(t + .15, .75, .3, .95);
};
const etoile = (B, r) => { const pos = [], nor = [], tx = [], idx = [], q = i => { const a = i * PI / 5 + PI / 2, k = i % 2 ? r * .42 : r; return [Math.cos(a) * k, Math.sin(a) * k, 0]; }; for (const s of [-1, 1]) for (let i = 0; i < 10; i++) { const a = q(i), b = q(i + 1), c = [0, 0, s * r * .28], u = [a[0] - c[0], a[1] - c[1], -c[2]], v = [b[0] - c[0], b[1] - c[1], -c[2]], m = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]], l = Math.hypot(...m) * s, o = pos.length; pos.push(c, a, b); nor.push(...[0, 0, 0].map(() => m.map(x => x / l))); tx.push(...[c, a, b].map(p => [p[0] * 2, p[1] * 2])); s > 0 ? idx.push(o, o + 1, o + 2) : idx.push(o, o + 2, o + 1); } B.mesh('dorure', pos, nor, tx, idx); };
const projo = B => { B.lathe('fer', [[.001, .52], [.09, .50], [.15, .44], [.16, .10], [.19, .02], [.19, 0], [.165, .01], [.15, .10], [.001, .14]], 18); for (const s of [-1, 1]) B.bar('fer', [s * .165, .28, 0], [s * .11, .74, 0], .011, 6); B.bar('fer', [-.11, .74, 0], [.11, .74, 0], .011, 6); B.bar('fer', [0, .74, 0], [0, 1.36, 0], .014, 6); };
const drape = (B, w, h, m = 'velours', k = 9) => B.sheet(m, (u, v) => [(u - .5) * w, v * h, .09 * Math.sin(u * w * k) * (1 - v * .4)], Math.ceil(w * 14), 5, { dbl: 1, su: w * .6, sv: h * .6 });
/* public de bois : sept personnes, deux poses, des habits teints chacun à sa façon ; les têtes suivent les joueurs */
const GENS = ['monsieur', 'dame', 'vieux', 'fille', 'chapeau', 'vieille', 'garcon'], HABITS = { monsieur: [[1, 1, 1], [1.5, 1.05, .72], [.72, .85, 1.35], [.8, 1.05, .78]], chapeau: [[1, 1, 1], [.75, .85, 1.1], [1.25, .85, .85], [.9, 1.1, .8]], vieux: [[1, 1, 1], [1.35, 1.1, .85], [.8, .9, 1.15]], dame: [[1.1, .20, .27], [.28, .38, .72], [.17, .27, .19], [1.2, .78, .42], [.46, .46, .52]], vieille: [[1, 1, 1], [1.3, .85, 1.15], [.8, .95, 1.1]], fille: [[.34, .60, .86], [.90, .20, .19], [1.1, .68, .24], [.27, .42, .27], [1.2, 1.1, .9]], garcon: [[.32, .42, .28], [.78, .50, .30], [.29, .40, .70], [.95, .40, .20]] };
const public_ = (B, k, pres) => { const h = q => { const v = Math.sin(k * 12.9898 + q * 78.233) * 43758.5453; return v - Math.floor(v); }, g = GENS[(k * 3 + Math.floor(h(1) * 2.99)) % 7], t = HABITS[g]; B.T(t[Math.floor(h(2) * t.length)], () => B.at(0, 0, 0, (h(3) - .5) * .16, () => B.modele((pres ? 'p_' : 'q_') + g + (h(4) < .5 ? 0 : 1), { vie: [0, .92], ombre: 0 }), .97 + h(5) * .06)); };
/* loge galbée, modelée d'une pièce, et la personne qui s'y tient */
const loge = (B, k) => { B.modele('f_loge', { ombre: 0 }); B.at(k % 2 ? .30 : -.28, .74, .34, 0, () => { B.modele('f_fauteuil_b', { ombre: 0 }); public_(B, k, false); }); };
/* portes battantes de la salle : capitons, hublots cerclés de laiton, poussoirs */
const battants = B => { for (const e of [-1, 1]) B.at(e * .5, 0, 0, 0, () => { B.box('velours', 0, .02, 0, .98, 2.5, .06, { bv: .02 }); B.tube('laiton', Array.from({ length: 21 }, (_, i) => [Math.cos(i * PI / 10) * .17, 1.62 + Math.sin(i * PI / 10) * .17, .04]), .016, 6); B.T([.015, .013, .012], () => B.at(0, 1.62, .034, 0, () => B.lathe('uni', [[.17, 0], [.001, .004]], 20), 1, PI / 2)); B.T([.24, .20, .15], () => { B.box('laiton', -e * .36, .92, .04, .09, .36, .012, { bv: .004 }); B.box('laiton', 0, .06, .036, .86, .20, .008, { bv: .003 }); }); for (let a = 0; a < 5; a++) for (let b = 0; b < 6; b++) if (Math.abs(b * .34 + .42 - 1.62) > .24 || Math.abs(a - 2) > 1) B.ball('laiton', (a - 2) * .2, b * .34 + .42, .036, .011, .011, .007, 6); }); for (const e of [-1, 1]) B.box('bois', e * 1.06, 0, .03, .14, 2.62, .14, { bv: .025 }); B.box('bois', 0, 2.56, .03, 2.40, .16, .18, { bv: .04 }); };
const pala = [[.42, .1, .12], [.12, .2, .32], [.16, .28, .16], [.5, .36, .12], [.3, .12, .3]];
const M = 'Ça grince, ça chuchote. Toi, tu n’entends que du bois.';
export default {
  id: 'a5', title: 'Le Théâtre Corbin', place: 'Rue des Martyrs, 11', year: '31 octobre', skin: 'pantin', boss: 'montreur', tune: [3, 2, 1, 0, 4],
  pitch: 'La dernière représentation n’a jamais pris fin. Et l’un de vous deux n’est pas vraiment venu.',
  names: ['Andréa', 'Noa'],
  
  
  acts: [
    {
      id: 'a5-1', title: 'Le foyer', amb: 'theatre', start: [[-.8, -1.4, 0], [.8, -1.4, 0]], fog: [.018, 0x0f0a0c], exp: 1.05, pas: 'pierre',
      build(B) {
        B.open(0, 0, 2.2, 2.9); B.open(0, -13, 2.2, 2.8); B.open(0, -13.2, 2.2, 2.8); bothZ(B, -7.2, -4.5, 1.2, 2.3); for (const x of [-4.6, 4.6]) B.open(x, 0, 1.5, 2.5, { y: .9, k: 'win', i: .5, c: [.4, .5, .8], curt: 'velours' }); B.sun = { d: [.25, -.6, -.65], c: [.5, .65, 1.0], soft: .04 };
        B.room(-7, -13, 7, 0, { h: 5, floor: 'damier', wall: 'velours', ceil: 'platre', wains: 1.2 });
        B.room(-12, -8, -7.2, -1.5, { h: 3, floor: 'parquet', wall: 'papier', ceil: 'platre', wains: 1 });
        B.room(-3, -16.4, 3, -13.2, { h: 3.6, floor: 'moquette', wall: 'velours', ceil: 'platre', bare: 1 });
        B.at(0, 0, -6.4, 0, () => { X.rug(B, 3.2, 8); X.chandelier(B, 3.4, 6, .9, 12, 5); });
        // guichet
        B.at(5.4, 0, -5.4, -PI / 2, () => { B.box('bois', 0, 0, 0, 2.8, 1.05, .8); B.box('laiton', 0, 1.05, .1, 2.9, .04, 1); for (const e of [-1.3, 1.3]) B.box('bois', e, 1.05, 0, .16, 1.8, .5); B.box('bois', 0, 2.75, 0, 3, .3, .8, { bv: .05 }); B.decal('texte:BILLETS', 0, 2.92, .42, 0, 1.4, .24, { alpha: 1 }); for (let i = 0; i < 12; i++) B.bar('laiton', [-1.2 + i * .218, 1.09, -.1], [-1.2 + i * .218, 2.75, -.1], .008, 5); X.candle(B, 1, 1.09, .25, 1.6); B.solid(0, 0, 2.9, 1); });
        for (const s of [-1, 1]) for (const z of [-2.2, -11]) B.at(s * 7, 2, z, -s * PI / 2, () => X.sconce(B, 1.7, z < -5 || s > 0)); for (const s of [-1, 1]) B.at(s * 2.1, 0, -12.6, 0, () => { B.at(-s * -.2, 0, .2, 0, () => drape(B, 1.3, 3.6)); }); B.at(-6.4, 0, -9.6, PI / 2, () => X.bench(B, 2)); B.at(6.4, 0, -9.4, -PI / 2, () => X.bench(B, 2));
        // cinq affiches au vestiaire
        ['1931', '1935', '1938', '1942', '1949'].forEach((y, i) => { const P = [[-11.96, -3, PI / 2], [-11.96, -5, PI / 2], [-11, -7.96, 0], [-9.3, -7.96, 0], [-7.24, -6.8, -PI / 2]][i]; B.at(P[0], 1.2, P[1], P[2], () => { B.box('bois', 0, 0, .01, .98, 1.42, .03); B.decal('affiche:' + y, 0, .71, .035, 0, .9, 1.32); X.plate(B, y, 0, -.085, .008, .40, .13); }); }); // l'année gravée dessous : c'est le code du guichet
        B.at(-9.6, 0, -4.6, 0, () => { X.rug(B, 2.4, 2.4); X.bulb(B, 2.3, 3, 2.6); }); B.at(-10.4, 0, -1.8, PI, () => X.shelf(B, 1.8, 2, .34, 'boxes')); for (let i = 0; i < 4; i++) B.T(pala[i], () => B.at(-8.4 + (i % 2) * .5, 1.0 - .45, -1.72, PI, () => B.sheet('lin', (u, v) => [(u - .5) * (.46 - v * .2), v * 1.1, .05 + .07 * Math.sin(u * 3.14)], 10, 5, { dbl: 1 })));
        B.at(-1.4, 3.05, -15.6, .3, () => X.pantin(B, 2, .55, [.02, .9])); B.at(1.4, 3.05, -15.6, -.3, () => X.pantin(B, 1, .55, [.02, .9])); B.at(0, 0, -14.8, 0, () => X.bulb(B, 2.7, 3.6, 1.6)); B.at(6, 0, -12, -.5, () => X.dust(B, .8, 1.7, .7)); B.at(-5.8, 0, -12, .4, () => { X.trunk(B, 1.1, .6, .6); });
      },
      objs: {
        voile: { k: 'seal', p: [0, 1.5, -12.85], R: 1.3 },
        ...Object.fromEntries([['1949', 0], ['1931', 1], ['1942', 2], ['1935', 3], ['1938', 4]].map(([y, i]) => ['b' + i, { k: 'button', p: [4.85, 1.1, -6.3 + i * .42], n: y, ry: -PI / 2, t: 'Appuyer sur « ' + y + ' »' }])),
        ...Object.fromEntries(['III', 'I', 'V', 'II', 'IV'].map((s, i) => { const P = [[-11.9, -3, PI / 2], [-11.9, -5, PI / 2], [-11, -7.9, 0], [-9.3, -7.9, 0], [-7.3, -6.8, -PI / 2]][i]; return ['m' + i, { k: 'mark', see: 0, s, p: [P[0], 2.81, P[1]], ry: P[2] }]; })),
        door: { k: 'door2', p: [0, 0, -13.1], w: 2.2, h: 2.8 }, d0: { k: 'door2', p: [0, 0, .06], w: 2.2, h: 2.9 },
      },
      docs: [
        { p: [5.0, 1.11, -4.6], ry: -PI / 2, img: 'journal', t: 'Le journal du 2 novembre 1949', b: 'Le mystère du théâtre Corbin.\n\nLa police a trouvé la salle vide, les manteaux au vestiaire, les fauteuils encore tièdes. Quatre-vingt-sept spectateurs ont disparu.\n\nSur scène, quatre-vingt-sept marionnettes neuves.' }
      ],
      vus: ['1931', '1935', '1938', '1942', '1949'].map((w, i) => ({ w, m: 'm' + i, p: [[-11.92, 1.9, -3], [-11.92, 1.9, -5], [-11, 1.9, -7.92], [-9.3, 1.9, -7.92], [-7.28, 1.9, -6.8]][i] })),
      peeks: [[-6.4, -11.4, 5], [6.2, -1.2, 4]],
      steps: [
        { k: 'order', ids: ['b0', 'b1', 'b2', 'b3', 'b4'], seq: ['b3', 'b2', 'b1', 'b0', 'b4'], who: 1, no: 'Le bouton ne répond qu’à {1}.', obj: 'Au guichet, appuyez sur les années dans l’ordre du programme' },
        { k: 'calm', tip: 1, obj: 'Une ouvreuse vient vous placer. Une seule magie suffit pour l’apaiser', spawn: [{ k: 'petit', n: 'L’ouvreuse', p: [5.6, -11.6], t: 'Il y en a un de trop, dans vous deux. Ou un de moins. Il compte toujours mal.', v: 'a5_ouvreuse' }] },
        { k: 'goto', p: [0, -10.2], r: 2.2, obj: 'Approchez-vous de la salle, ensemble', secret: 1 },
        { k: 'seal', o: 'voile', sz: 3.8, obj: 'Un voile d’ombre ferme la salle. Lancez vos deux magies en même temps', open: ['door'] },
        { k: 'exit', p: [0, -14.8], r: 1.7, obj: 'Passez le rideau, ensemble' },
      ],
    },
    {
      id: 'a5-2', title: 'L’atelier', amb: 'theatre', start: [[-.7, -1.2, 0], [.7, -1.2, 0]], fog: [.018, 0x0e0b09], exp: 1.25,
      build(B) {
        B.sun = { d: [.6, -.55, -.2], c: [.6, .75, 1.1], soft: .03 }; for (const z of [-3.4, -7]) B.open(-7, z, 1.5, 1.6, { y: 1.3, k: 'win', i: .5, c: [.4, .5, .8], dir: 'z' }); B.open(0, 0, 1.3, 2.3); B.open(0, -11, 1.4, 2.4); B.open(0, -11.2, 1.4, 2.4); B.open(5.2, -17, 1.2, 2.2);
        B.room(-7, -11, 7, 0, { h: 3.8, floor: 'planches', wall: 'enduit', ceil: 'brut', bare: 1 });
        B.room(-6.6, -17, 6.6, -11.2, { h: 3.2, floor: 'parquet', wall: 'papier2', ceil: 'platre', wains: 1 });
        B.at(0, 0, -4.8, 0, () => { X.table(B, 3, 1.1, .86, 'brut'); X.bulb(B, 2.4, 3.8, 3.6); X.papers(B, .1, .1, 1); }); B.at(-6.6, 0, -5.2, PI / 2, () => X.table(B, 2, .7, .85, 'brut')); for (const [x, c] of [[-6.5, 0], [-6.5, 1]]) B.at(x, .85, -4.6 - c * 1.1, PI / 2, () => { B.T([.6, .44, .3], () => { B.ball('uni', 0, .13, 0, .09, .12, .1, 14); B.cyl('uni', 0, 0, 0, .03, .03, .04, 8); }); });
        for (let i = 0; i < 12; i++) { const s = i % 2 ? 1 : -1, z = -1.4 - (i >> 1) * 1.65; if (Math.abs(z + 5) < .9 && s < 0) continue; B.at(s * 5.4, 2.42 + (i % 3) * .07, z, -s * PI / 2 + (B.r() - .5) * .8, () => X.pantin(B, i, 1.3, [.016 + .012 * (i % 2), i % 3 === 1 ? .95 : 0])); } B.at(6.6, 0, -8.8, -PI / 2, () => X.shelf(B, 1.8, 2.2, .4, 'labo')); B.at(-3.6, 0, -10.6, 0, () => X.shelf(B, 1.8, 2.2, .36, 'boxes')); B.at(3, 0, -10.6, 0, () => X.wardrobe(B, 1.3, 2.1, .5)); B.at(-6.2, 0, -10, .5, () => X.crate(B, .7)); B.at(3.4, 0, -.5, PI, () => X.trunk(B, 1.1, .6, .6)); B.at(-3, 0, -1, .2, () => X.stove(B));
        // loge
        for (let i = 0; i < 4; i++) B.at(-4.8 + i * 1.9, 0, -16.6, 0, () => { X.table(B, 1.4, .5, .78); B.at(0, .8, -.18, 0, () => X.mirror(B, .8, 1.0)); for (const e of [-1, 1]) for (let k = 0; k < 4; k++) B.at(e * .5, .95 + k * .24, -.14, 0, () => { B.T([1, .8, .5], () => B.ball('uni', 0, 0, 0, .028)); }); B.light(0, 1.6, .3, X.GAS, 1.8, .2, 7); }); B.at(-2, 0, -13.6, 0, () => X.rug(B, 3, 2.4)); B.box('fer', 6.2, 0, -13.4, .7, .95, .7, { c: 1 }); B.at(-6.3, 0, -12.6, PI / 2, () => X.wardrobe(B, 1.2, 2.1, .5)); B.at(3.8, 0, -11.9, PI, () => X.dust(B, 1.1, 1, .6));
      },
      objs: {
        t1: { k: 'toy', m: 'tete', p: [-1.05, .87, -4.7], t: 'Prendre la tête', say: 'Je voulais voir la mer. J’ai vu le fond.', v: 'a5_o1', mute: M }, t2: { k: 'toy', m: 'robe', p: [-.35, .87, -4.55], t: 'Prendre le costume', say: 'On m’a mis la couronne. Elle serrait un peu plus chaque soir.', v: 'a5_o2', mute: M }, t3: { k: 'toy', m: 'masque', p: [.35, .87, -4.7], t: 'Prendre le masque', say: 'Je n’ai plus besoin d’yeux. Je connais la lune par cœur.', v: 'a5_o3', mute: M }, t4: { k: 'toy', m: 'epee', p: [1.05, .87, -4.65], t: 'Prendre l’épée', say: 'J’ai brûlé la salle de bal, et tous les ogres avec.', v: 'a5_o4', mute: M },
        ...Object.fromEntries([[-5.0, -8.6], [5.0, -8.0], [-5.0, -2.0], [5.0, -2.8]].map(([x, z], i) => ['p' + (i + 1), { k: 'place', p: [x, 1.35, z], t: 'Rendre à cette marionnette' }])),
        ...Object.fromEntries([['couronne', -5.0, -8.6], ['vague', 5.0, -8.0], ['flamme', -5.0, -2.0], ['lune', 5.0, -2.8]].map(([s, x, z], i) => ['s' + i, { k: 'mark', see: 0, s, big: 1, p: [x, 2.5, z], ry: x < 0 ? PI / 2 : -PI / 2, st: [0, 0], far: 14 }])),
        d2: { k: 'door', p: [0, 0, -11.1], w: 1.4, h: 2.4 }, d0: { k: 'door', p: [0, 0, .06], w: 1.3, h: 2.3 }, coffre: { k: 'safe', p: [5.84, .6, -13.4], ry: -PI / 2, t: 'Tourner le cadran du coffret', ui: 'dial', r: 2.1 }, out: { k: 'door', p: [5.2, 0, -17.05], w: 1.2, h: 2.2 },
      },
      docs: [
        { p: [-.7, .88, -5.1], ry: .1, img: 'cahier', t: 'Carnet d’atelier de Corbin', b: 'Du tilleul pour le visage : il garde la chaleur. Du buis pour les mains.\n\nLe plus difficile n’est pas de les faire marcher. C’est de les empêcher de savoir.\n\nLa dernière est parfaite. Je l’ai envoyée vivre dehors. Elle croit qu’elle a des souvenirs.', hand: 1 },
        { p: [-2.9, .8, -16.45], ry: .2, img: 'papier', t: 'Mot coincé dans un miroir', b: 'Si tu ne te vois pas cligner des yeux, ne crie pas.\n\nÇa ne change rien à ce que tu aimes.\n\nLa Noyée' }
      ],
      peeks: [[-6, -9, 4], [6, -5.6, 4]],
      steps: [
        { k: 'match', items: { t1: 'p2', t2: 'p1', t3: 'p4', t4: 'p3' }, obj: 'Rendez à quatre marionnettes ce qui leur manque' },
        { k: 'calm', obj: 'Les fils se sont mis à bouger. Restez côte à côte', spawn: [{ k: 'petit', n: 'La Noyée', p: [-5.6, -9.6], t: 'J’étais au troisième rang. J’avais mis ma robe neuve.', v: 'a5_noyee' }, { k: 'petit', n: 'Le Roi de bois', p: [5.4, -1.2], t: 'On ne sent rien. C’est ça qui est triste.', v: 'a5_roi' }], open: ['d2'] },
        { k: 'dial', o: 'coffre', code: [10, 3], turn: 1, obj: 'Ouvrez le coffret de la loge', spawn: [{ k: 'suie', p: [-5.6, -15.4], after: 14 }], open: ['out'] },
        { k: 'exit', p: [5.0, -16], r: 1.5, obj: 'Montez au-dessus de la scène, ensemble' },
      ],
    },
    {
      id: 'a5-3', title: 'Les cintres', amb: 'theatre', start: [[-.7, -1.2, 0], [.7, -1.2, 0]], fog: [.022, 0x0b090b], exp: 1.45, eye: [0, -20],
      build(B) {
        const w = { wall: 'pierre', bare: 1 }; B.bnd(-7, -30, 7, 1); B.floor('planches', -7, -5, 7, 1); B.floor('planches', -7, -30, 7, -17); B.wall([-7, 1], [-7, -30], 6, .3, w); B.wall([7, -30], [7, 1], 6, .3, w); B.open(0, 1, 1.3, 2.2); B.wall([7, 1], [-7, 1], 6, .3, w); B.open(0, -30, 1.6, 2.4); B.wall([-7, -30], [7, -30], 6, .3, w); B.ceil('brut', -7, -30, 7, 1, 6);
        // le vide : la scène, très loin en dessous
        B.box('planches', 0, -9.6, -11, 14, .1, 12); for (let i = 0; i < 5; i++) B.light(-5 + i * 2.5, -7.6, -11 + (i % 2) * 3, [1, .5, .25], 9, .3, 12); for (const z of [-5, -17]) B.box('planches', 0, -9.6, z, 14, 9.58, .2); B.quad('pierre', [-7, -9.6, -5], [0, 0, -12], [0, 9.6, 0]); B.quad('pierre', [7, -9.6, -17], [0, 0, 12], [0, 9.6, 0]);
        { const n = B.col.length; B.at(0, -9.5, -11, 0, () => { X.rug(B, 10, 6); for (const [x, z, a, p] of [[-4.6, .5, 1.2, 'p_dame0'], [-3.0, .9, -1.4, 'p_vieux1'], [4.4, -.6, 1.7, 'p_monsieur0'], [5.9, -.2, -1.3, 'p_fille1']]) B.at(x, 0, z, a, () => { B.modele('f_fauteuil_b', { ombre: 0 }); B.modele(p, { ombre: 0 }); }); for (const [x, z] of [[-3.8, .7], [5.15, -.4]]) B.at(x, 0, z, 0, () => { X.table(B, .7, .7, .74, 'bois', 1); X.candle(B, 0, .75, 0, 4); }); }); B.col.length = n; }
        for (let r = 0; r < 8; r++) for (let c = 0; c < 5; c++) { const x = -3 + (c + .5) * 1.2, z = -17 + (r + .5) * 1.5; B.at(x, 0, z, (B.r() - .5) * .05, () => { for (let k = 0; k < 5; k++) B.box('brut', -.45 + k * .225, -.05 + (B.r() - .5) * .006, 0, .218, .05, 1.42 - B.r() * .02, { bv: .006 }); for (const e of [-.48, .48]) B.box('brut', 0, -.12, e, 1.12, .075, .12, { bv: .008 }); }); } for (const s of [-1, 1]) { B.solid(s * 5.05, -11, 3.7, 11.8); B.bar('lin', [s * 3.1, 1.0, -5], [s * 3.1, 1.0, -17], .022, 6); B.bar('lin', [s * 3.1, .5, -5], [s * 3.1, .5, -17], .016, 6); for (let i = 0; i < 5; i++) B.bar('lin', [s * 3.1, 0, -5 - i * 3], [s * 3.1, 6, -5 - i * 3], .03, 6); }
        for (let i = 0; i < 9; i++) { const s = i % 2 ? 1 : -1; const y = -.15 + B.r() * 2.2; B.at(s * (4.2 + B.r() * 1.8), y, -6.4 - i * 1.15, -s * PI / 2 + (B.r() - .5) * 1.6, () => X.pantin(B, i, 5.2 - y, [.03, i % 2 ? .95 : 0])); } for (let i = 0; i < 6; i++) B.bar('fer', [-7, 5.2, -6.5 - i * 2], [7, 5.2, -6.5 - i * 2], .05, 7);
        for (let i = 0; i < 7; i++) B.at(-6.7, 0, -19 - i * .5, 0, () => { B.bar('lin', [0, .9, 0], [0, 6, 0], .022, 6); B.bar('bois', [-.12, 1, 0], [.16, 1, 0], .028, 7); }); B.box('bois', -6.72, .85, -20.5, .24, .12, 4);
        B.at(-4.4, 0, -.4, .3, () => X.rope(B, .36)); B.at(4.6, 0, -1, 0, () => X.crate(B, .9)); B.at(5.5, 0, -.8, .3, () => X.crate(B, .6)); B.at(-5.6, 0, -2.6, 0, () => X.trunk(B, 1.1, .6, .6)); for (const [x, z] of [[-3, -2.4], [3.4, -19], [-3.6, -26], [3.6, -25.6]]) B.at(x, 0, z, 0, () => X.bulb(B, 2.6, 6, 3)); B.at(5.6, 0, -21.4, -.2, () => { X.table(B, 1.2, .6, .78, 'brut'); X.candle(B, .4, .78, 0, 1.6); }); B.at(5.8, 0, -28.6, 0, () => X.dust(B, 1.3, 1.9, .9)); B.at(-5.8, 0, -28.8, 0, () => X.dust(B, 1.1, 1.5, .9)); B.at(0, 0, -23.5, 0, () => 0); for (const s of [-1, 1]) B.at(s * 1.9, 0, -29.4, 0, () => drape(B, 2, 5.4));
        B.wall2([-7, -24], [-1.3, -24], 3.4, .16, { wall: 'brut', bare: 1 }); B.wall2([1.3, -24], [7, -24], 3.4, .16, { wall: 'brut', bare: 1 });
      },
      objs: {
        lev: { k: 'lever', p: [2.6, 1.05, -17.75], ry: PI, t: 'Dérouler la passerelle' }, lp: { k: 'prop', p: [2.6, 0, -17.65], dy: -9, draw: B => B.box('fer', 0, 0, 0, .16, 1.2, .14) }, pont: { k: 'prop', p: [0, 0, -11], dy: -9, draw: B => { for (let e = -3; e < 3; e++) for (let k = 0; k < 5; k++) B.box('brut', (e + .5) * .222 + sin(e * 5 + k * 3) * .004, .02 + (sin(e * 3 + k * 7) + 1) * .003, -6.2 + (k + .5) * 2.48, .213, .045, 2.47, { bv: .006 }); }, anim: (b, v) => { b.visible = v > 0; } },
        winch: { k: 'crank', p: [1.75, 1.1, -23.82], ry: 0, t: 'Tenir le contrepoids', hold: 1 }, toile: { k: 'portc', p: [0, 0, -24], w: 2.6, h: 3, col: [2.6, .3] }, cale: { k: 'lever', p: [-6.78, 1.15, -26.6], ry: PI / 2, t: 'Bloquer la perche' },
        c0: { k: 'pull', p: [-1.2, 1.9, -29.6], n: 'RIDEAU', t: 'Tirer « Rideau »' }, c1: { k: 'pull', p: [-.4, 1.9, -29.6], n: 'LUNE', t: 'Tirer « Lune »' }, c2: { k: 'pull', p: [.4, 1.9, -29.6], n: 'ORAGE', t: 'Tirer « Orage »' }, c3: { k: 'pull', p: [1.2, 1.9, -29.6], n: 'RAMPE', t: 'Tirer « Rampe »' }, out: { k: 'door', p: [0, 0, -30.05], w: 1.6, h: 2.4 }, bar: { k: 'prop', p: [0, 0, -29.6], dy: -9, draw: B => B.box('bois', 0, 2.24, 0, 3.4, .1, .1) },
      },
      docs: [
        { p: [5.5, .8, -21.3], ry: -.2, img: 'papier', t: 'Le déroulé du spectacle', b: 'Pour lancer le dernier tableau, dans cet ordre :\n\n« D’abord, on voit ses pieds : la rampe.\nPuis on voit le ciel : la lune.\nPuis le ciel se fâche : l’orage.\nEt seulement alors, on voit tout : le rideau. »' },
        { p: [4.6, .92, -1], ry: .2, img: 'papier', t: 'Lettre jamais envoyée', b: 'Mon cher enfant de bois,\n\nTu vas au travail, tu ris aux blagues des autres. Je suis très fier.\n\nMais le spectacle attend, et ils sont fatigués d’applaudir. Il faut que tu rentres.\n\nVenez à deux. Je n’ai pas le cœur à te laisser venir sans personne.\n\nCorbin', hand: 1 }
      ],
      peeks: [[-5.8, -21.5, 6], [5, -26.4, 5]],
      steps: [
        { k: 'walk', see: 0, sym: 'etoile', grid: [-3, -17, 1.2, 1.5, 5, 8], path: ['...#.', '..##.', '..#..', '.##..', '.#...', '.##..', '..#..', '..#..'], back: [0, -4], latch: 'lev', set: 'pont', obj: 'Traversez au-dessus de la scène : {0} voit les bonnes planches, et guide {1}' },
        { k: 'winch', hold: 'winch', gate: 'toile', latch: 'cale', obj: 'Levez la toile de fond : l’un tient la manivelle, l’autre passe dessous', spawnAt: [{ k: 'petit', n: 'L’Ogre', p: [4.6, -27], t: 'Quand on le sait, on peut couper. Quand on ne le sait pas, on danse.', v: 'a5_ogre' }, { k: 'suie', p: [-2, -28] }] },
        { k: 'order', ids: ['c0', 'c1', 'c2', 'c3'], seq: ['c3', 'c1', 'c2', 'c0'], miss: [{ k: 'suie', p: [0, -25.4] }], obj: 'Lancez le dernier tableau : tirez les quatre cordons, dans l’ordre' },
        { k: 'calm', obj: 'Deux marionnettes vous ont entendus. Restez côte à côte', spawn: [{ k: 'petit', n: 'Pierrot', p: [-5, -28], t: 'Moi, j’ai deviné tout de suite. Mais je suis aveugle, alors personne ne me croit.', v: 'a5_pierrot' }, { k: 'petit', n: 'Colombine', p: [5, -27.6], t: 'Celui de vous deux qui est en bois a le cœur le plus gros. Il n’a que ça dedans.', v: 'a5_colombine' }], open: ['out'] },
        { k: 'exit', p: [0, -28.8], r: 1.5, obj: 'Descendez en scène, ensemble' },
      ],
    },
    {
      id: 'a5-4', title: 'La dernière représentation', amb: 'theatre', start: [[-.8, -1.6, 0], [.8, -1.6, 0]], fog: [.012, 0x110a0c], exp: 1.25, eye: [0, -9],
      build(B) {
        // scène (z -13..0), salle au-delà
        B.floor('planches', -9, -13, 9, 1); const w = { wall: 'pierre', bare: 1 }; B.open(0, 1, 1.4, 2.4); B.wall([9, 1], [-9, 1], 8, .3, w); for (const s of [-1, 1]) B.wall([s * 9, s > 0 ? -13 : 1], [s * 9, s > 0 ? 1 : -13], 8, .3, w); B.ceil('brut', -9, -13, 9, 1, 8);
        for (const s of [-1, 1]) { B.box('laiton', s * 7.6, 0, -13.1, 1.0, 7, .5, { bv: .08 }); B.box('pierre', s * 8.6, 0, -13.1, 1.2, 8, .4); B.at(s * 6.4, 0, -12.6, 0, () => drape(B, 2.0, 7)); B.solid(s * 7.6, -13.1, 3, .6); } B.box('laiton', 0, 6.6, -13.1, 16, .9, .5, { bv: .08 }); B.at(0, 5.4, -12.7, 0, () => drape(B, 13, 1.4)); B.decal('masque:or', 0, 7.05, -12.84, 0, 1.6, 2.0); B.solid(0, -13.1, 20, .3);
        for (let i = 0; i < 9; i++) B.at(-4.8 + i * 1.2, 0, -12.7, 0, () => { B.sheet('laiton', (u, v) => [Math.cos(u * PI) * .14, Math.sin(u * PI) * .2, -.1 + v * .16], 8, 1, { dbl: 1 }); B.light(0, .16, .16, [1, .62, .3], 1.5, .1, 9); B.flame(0, .08, .02, [1, .7, .35], .5); });
        // salle : gradins, fauteuils de velours ; 112 places, 87 spectateurs (81 au parterre, 6 dans les loges)
        for (let r = 0; r < 7; r++) { const z = -15.4 - r * 1.25, y = -1 + r * .16, pres = r < 2; B.box('moquette', 0, y - .5, z, 18, .5, 1.25);
          for (let c = 0; c < 16; c++) { const x = (c < 8 ? c - 8.42 : c - 6.58) * .79, k = r * 16 + c; B.at(x, y, z - .06 + x * x * .0045, -x * .032, () => { B.modele(pres ? 'f_fauteuil' : 'f_fauteuil_b', { ombre: 0 }); if ((k * 37 + 20) % 112 >= 31) public_(B, k, pres); }); } }
        B.box('moquette', 0, -.38, -24.25, 18, .5, 1.5); B.at(0, .12, -24.82, 0, () => battants(B)); for (const s of [-1, 1]) { B.box('bois', s * 8.93, -1.7, -19.1, .10, 2.62, 11.8, { bv: .01 }); B.box('dorure', s * 8.88, .92, -19.1, .06, .07, 11.8, { bv: .02 }); } B.wall([-9, -25], [9, -25], 8, .3, { wall: 'velours', bare: 1 }); for (const s of [-1, 1]) { B.wall([s * 9, s > 0 ? -25 : -13.3], [s * 9, s > 0 ? -13.3 : -25], 8, .3, { wall: 'velours', bare: 1 }); for (const z of [-14.6, -17.85, -21.05, -24.2]) B.at(s * 8.98, 2.5, z, -s * PI / 2, () => X.sconce(B, 1.9, 1)); for (let i = 0; i < 3; i++) B.at(s * 8.98, 2.05, -16.2 - i * 3.2, -s * PI / 2, () => loge(B, 112 + i * 2 + (s > 0 ? 1 : 0))); } B.at(0, 0, -19, 0, () => X.chandelier(B, 6.2, 9, 1.4, 16, 8)); B.light(0, 5.3, -18.9, [1, .74, .46], 30, .6, 18); B.light(0, 3.9, -12.2, [1, .78, .54], 9, .5, 13); B.ceil('platre', -9, -25, 9, -13, 8); B.bnd(-9, -13.4, 9, 1);
        // décor : forêt peinte, lune, coulisses
        B.at(0, 0, .72, 0, () => toile(B)); B.light(-3.1, 3.7, -1.5, [.66, .82, 1], 8, .5, 15); for (const x of [-4.4, 4.4]) B.light(x, 4.6, -11.4, [1, .80, .58], 5, .3, 11); for (const [x, z, k] of [[-6.8, -9.6, 0], [6.8, -9.6, 1], [-7, -6, 1], [7, -6, 0], [-6.7, -2.6, 0], [6.7, -2.6, 1]]) B.at(x, 0, z, Math.sign(x) * .24, () => chassis(B, k));
        B.T([.20, .22, .30], () => { B.at(0, 6.15, .34, 0, () => drape(B, 17.6, 1.85)); for (const s of [-1, 1]) B.at(s * 8.2, 0, .40, 0, () => drape(B, 1.5, 7.9)); }); for (let i = 0; i < 6; i++) B.at([-6.3, -5.0, -1.6, .9, 3.4, 5.6][i], 5.0 + [.5, -.3, .35, -.1, .45, -.35][i], .1 - (i % 3) * .3, i * .3 - .7, () => { etoile(B, .15 + (i % 2) * .05); B.bar('lin', [0, .14, 0], [0, 2.9, 0], .004, 4); });
        B.bar('fer', [-6.6, 6.86, -6.4], [6.6, 6.86, -6.4], .03, 8); for (const x of [-6, 0, 6]) B.bar('lin', [x, 6.86, -6.4], [x, 8, -6.4], .010, 5); for (const x of [-5.2, -3, 3, 5.2]) B.at(x, 5.5, -6.4, 0, () => projo(B)); for (const x of [-3, 3]) B.flame(x, 5.48, -6.4, [1, .78, .48], 1.0);
        B.at(-4.4, 0, -1.4, .5, () => { X.piano(B); X.stick(B, -.6, 1.26, -.05, .12); B.light(-.6, 1.5, .1, X.WARM, 1.6, .03); }); B.at(-4.0, 0, -.65, .5 + 0, () => 0); B.at(4.8, 0, -1.2, 0, () => X.table(B, .7, .5, .82)); for (const s of [-1, 1]) B.at(s * 8.4, 0, -7.8, -s * PI / 2, () => X.treuil(B, .95, 8)); for (const x of [-3, 3]) B.at(x, 0, -6.4, 0, () => B.light(0, 5.4, 0, [1, .72, .45], 9, .3, 13));
      },
      objs: {
        piano: { k: 'spot', p: [-4.15, .95, -.95], t: 'Jouer du piano', ui: 'keys', r: 2.4 }, box: { k: 'musicbox', p: [4.8, .83, -1.2], t: 'Écouter le mécanisme', ui: 'tune' },
        cL: { k: 'crank', p: [-8.0, .95, -7.8], ry: PI / 2, t: 'Tirer le rideau', hold: 1 }, cR: { k: 'crank', p: [8.0, .95, -7.8], ry: -PI / 2, t: 'Tirer le rideau', hold: 1 },
        ped: { k: 'pedestal', p: [0, 0, -7.6], t: 'Poser les ciseaux d’argent', col: [.6, .6], m2: 'item', m2t: 'ciseaux' }, d0: { k: 'door', p: [0, 0, 1.06], w: 1.4, h: 2.4 },
      },
      docs: [
        { p: [4.95, .84, -1.1], ry: .2, img: 'papier', t: 'Dernière page du livret', b: 'Corbin : « Lequel de vous deux est à moi ? »\n\nLes personnages se regardent.\n\nLa réplique suivante est effacée. On a écrit par-dessus tellement de réponses que le papier est troué.' }
      ],
      steps: [
        { k: 'melody', src: 'box', keys: 'piano', see: [0, 1], obj: 'Jouez l’ouverture au piano', spawn: [{ k: 'suie', p: [6, -10], after: 20 }, { k: 'suie', p: [-6, -10.6], after: 36 }] },
        { k: 'goto', p: [0, -6.4], r: 2.0, obj: 'Avancez au milieu de la scène', boss: [0, -10.8] },
        { k: 'call', names: ['L’ouvreuse', 'La Noyée', 'Le Roi de bois', 'L’Ogre', 'Pierrot', 'Colombine'], head: 'Appelez la troupe', sub: 'Vous leur avez rendu leur rôle. Ils vous doivent une entrée.', obj: 'Ses fils vous tiennent par les poignets. Appelez la troupe à l’aide' },
        { k: 'wind', a: 'cL', b: 'cR', time: 11, waves: [{ k: 'suie', p: [-5.4, -11.4] }, { k: 'suie', p: [5.4, -11.4] }, { k: 'suie', p: [0, -.6] }], obj: 'Faites tomber le rideau : tournez les deux manivelles, ensemble' },
        { k: 'use', o: 'ped', tune: 1, bossEnd: 1, obj: 'Posez les ciseaux d’argent entre vous et lui' },
        { k: 'confess', q: 'Lequel de vous deux est la marionnette ?', sub: 'Répondez chacun pour soi. L’autre ne verra pas la réponse.', moi: 'C’est moi', autre: 'C’est {x}', obj: 'Répondez à Corbin' },
      ],
      endings: {
        a: { t: 'Le dernier fil', view: 'aube' },
        b: { t: 'Du bois tendre', view: 'aube' },
        c: { t: 'Côté jardin', view: 'nuit' },
        d: { t: 'Deux tabourets', view: 'nuit' },
      },
    },
  ],
};
