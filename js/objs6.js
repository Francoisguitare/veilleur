/* Objets de la « Bibliothèque » : le registre, les trois tomes, les pages à lire. */
import * as THREE from 'three';
import { onde } from './render.js';
import * as A from './audio.js';
const { sin, cos, min, max, PI } = Math, CUIR = [[.16, .09, .05], [.34, .05, .045], [.06, .15, .10], [.07, .10, .22], [.24, .16, .05]], PAPIER = [.62, .54, .40];
/* un gros livre fermé, posé à plat, dos arrondi, tranche de papier, nerfs et filets dorés */
const ferme = (B, c, w = .20, h = .062, d = .27) => { B.T(c, () => { B.box('velours', 0, -.002, 0, w, .007, d, { bv: .003 }); B.box('velours', 0, h - .005, 0, w, .007, d, { bv: .003 }); B.sheet('velours', (u, v) => { const a = (u - .5) * PI; return [-w / 2 - cos(a) * .016 + .002, h / 2 + sin(a) * h / 2, (v - .5) * d]; }, 14, 4, { dbl: 1, su: .1, sv: .3 }); for (let i = 0; i < 5; i++) { const z = (i / 4 - .5) * d * .78; B.tige('velours', Array.from({ length: 7 }, (_, k) => { const a = (k / 6 - .5) * PI; return [-w / 2 - cos(a) * .018 + .002, h / 2 + sin(a) * h / 2, z]; }), Array(7).fill(.0034), 6); } });
  B.T(PAPIER, () => { for (let i = 0; i < 9; i++) B.box('uni', .003, .005 + i * (h - .012) / 9, 0, w - .014 - (i % 3) * .0012, (h - .012) / 9 - .0006, d - .014 - (i % 2) * .0014, { bv: 0 }); }); for (const e of [-1, 1]) { B.box('laiton', 0, h + .0015, e * (d / 2 - .022), w - .036, .0012, .0022, { bv: 0 }); B.box('laiton', e * (w / 2 - .018), h + .0015, 0, .0022, .0012, d - .042, { bv: 0 }); } B.lathe('laiton', [[.001, h + .003], [.016, h + .003], [.020, h + .0015], [.001, h + .001]], 28); };
/* ouvert : deux pages bombées, des lignes d'encre, un signet */
const ouvert = (B, c, w = .21, d = .29) => { B.T(c, () => B.box('velours', 0, 0, 0, w * 2 + .02, .008, d + .016, { bv: .003 })); const y = u => .010 + .030 * sin(min(1, u * 1.25) * PI * .62) * (1 - .55 * u); for (const s of [-1, 1]) { B.T(PAPIER, () => { B.sheet('uni', (u, v) => [s * (.002 + u * w), y(u), (v - .5) * d], 20, 4, { dbl: 1 }); B.sheet('uni', (u, v) => [s * (.002 + u * w), .008 + (y(u) - .008) * v, d / 2], 20, 3, { dbl: 1 }); B.sheet('uni', (u, v) => [s * (.002 + w), .008 + (y(1) - .008) * v, (u - .5) * d], 3, 3, { dbl: 1 }); });
    B.T([.05, .04, .05], () => { for (let i = 0; i < 15; i++) { const z = (i / 14 - .5) * d * .78, L = i === 14 || i === 7 ? .45 : .74 + .06 * sin(i * 7); B.sheet('uni', (u, v) => { const q = .12 + u * L; return [s > 0 ? .002 + q * w : -.002 - (1 - q) * w, y(s > 0 ? q : 1 - q) + .0010, z + (v - .5) * .0036]; }, 12, 1, { dbl: 1 }); } }); }
  B.T([.42, .04, .04], () => B.sheet('lin', (u, v) => [.004 + (u - .5) * .008, .016 + .006 * sin(v * PI) - (v > .9 ? (v - .9) * .1 : 0), -d / 2 + v * (d + .05)], 2, 16, { dbl: 1 })); };
export const objets6 = ({ G, glowSprite }) => ({
  /* v 0 : le registre du comptoir ; 1 à 3 : les tomes. Un tome bruisse tout seul, et ce bruit le montre */
  livre(o) {
    const g = new THREE.Group(), m = G(o, B => o.v ? ferme(B, CUIR[o.v]) : ouvert(B, CUIR[0])), s = glowSprite(0xffd488, .55); s.position.y = .12; g.add(m, s); let n = 1 + o.v * 1.3;
    return { g, dy: 0, up: (v, t, dt, S) => { const la = !(v >= 8) || !o.v; m.visible = la; const on = la && (o.v ? (o.v === 4 ? S.st === 2 : S.st === 1) : S.st === 0); s.material.opacity = on ? .16 + .07 * sin(t * 2 + o.v) : 0; if (!on || !o.v) return; n -= dt; if (n < 0) { n = 4.4 + (o.v * 37 % 10) * .07; A.play('ec_page', { x: o.p[0], z: o.p[2], v: .75, vary: .12, portee: .06, wet: .5 }); onde(o.p[0], o.p[1] + .05, o.p[2], 2.3, .8, 2); } } };
  },
 /* le cordon de laiton d'une horloge de parquet ; tiré, elle sonne dix coups, et chaque coup éclaire la salle */
  pendule(o) {
    const g = new THREE.Group(), c = G(o, B => { B.T([.42, .05, .05], () => B.tige('corde', [[0, .30, 0], [.003, .1, 0], [0, -.16, 0]], [.0055, .0055, .0055], 8)); B.lathe('laiton', [[.001, -.27], [.020, -.262], [.028, -.225], [.020, -.18], [.007, -.16], [.001, -.158]], 22); }), s = glowSprite(0xffd488, .8), q = glowSprite(0xffc070, 2.6); c.position.set(.21, 0, .08); s.position.set(.21, -.20, .10); q.position.set(0, .62, .22); g.add(c, s, q); let der = 0, k = 9;
    return { g, dy: 0, up: (v, t, dt, S) => { k += dt; if (v !== der) { if (v > 0) { k = 0; const h = o.ry || 0, x = o.p[0] + sin(h) * .4, z = o.p[2] + cos(h) * .4; A.play('ec_bong', { x: o.p[0], z: o.p[2], v: 1, rate: o.rate || 1, portee: .02, wet: .9 }); onde(x, 1.85, z, 16, 1.15, 2); } der = v; } c.rotation.z = .16 * sin(k * 9) * Math.exp(-k * 1.6); s.material.opacity = S.st === 2 && !(v > 0) ? .26 + .10 * sin(t * 2.2 + o.p[0]) : 0; q.material.opacity = .85 * Math.exp(-k * 2.6); } };
  },
  /* l'armoire vitrée où dort le dernier tome */
  armoire(o) {
    const g = new THREE.Group(); g.add(G(o, B => { B.box('bois', 0, 0, -.17, 1.2, 2.1, .02, { bv: 0 }); for (const s of [-1, 1]) B.box('bois', s * .585, 0, 0, .035, 2.1, .36, { bv: .004 }); for (const y of [0, .09, .84, 1.42, 2.06]) B.box('bois', 0, y, 0, 1.16, .03, .33, { bv: .003 }); B.box('bois', 0, 2.09, .01, 1.30, .06, .44, { bv: .015 }); B.box('bois', 0, 0, .165, 1.16, .10, .02, { bv: .003 }); B.at(0, .87, 0, 0, () => B.lathe('laiton', [[.001, 0], [.09, 0], [.09, .01], [.02, .03], [.016, .10], [.05, .13], [.001, .131]], 26)); }));
    const P = [-1, 1].map(s => { const p = new THREE.Group(); p.position.set(s * .565, .10, .175); p.add(G(o, B => { const w = .56, x = -s * w / 2; for (const e of [-1, 1]) B.box('bois', x + e * (w / 2 - .03), 0, 0, .06, 1.95, .028, { bv: .004 }); for (const y of [0, .62, 1.27, 1.89]) B.box('bois', x, y, 0, w - .11, .06, .026, { bv: .004 }); B.box('bois', x, .05, -.004, w - .11, .58, .012, { bv: 0 }); B.ball('laiton', -s * (w - .035), 1.0, .026, .011, .011, .013, 12); })); const v = new THREE.Mesh(new THREE.PlaneGeometry(.45, 1.24), new THREE.MeshStandardMaterial({ color: 0x9fb6b8, transparent: true, opacity: .10, roughness: .06, metalness: .2, depthWrite: false })); v.position.set(-s * .28, 1.28, 0); p.add(v); g.add(p); return p; }); let k = 0;
    return { g, dy: 0, up: (v, t, dt) => { k += ((v ? 1 : 0) - k) * min(1, dt * 2.4); P[0].rotation.y = -1.85 * k; P[1].rotation.y = 1.85 * k; } };
  },
  /* un trousseau posé à plat */
  trousse(o) {
    const g = new THREE.Group(), m = G(o, B => { B.at(0, .008, 0, 0, () => B.tore('fer', 0, 0, 0, .042, .0036, 34, 7), 1, PI / 2); for (const a of [-.7, .1, .9]) B.at(sin(a) * .042, .008, cos(a) * .042, a, () => { B.at(0, 0, .018, 0, () => B.tore('laiton', 0, 0, 0, .017, .0034, 22, 6), 1, PI / 2); B.bar('laiton', [0, 0, .034], [0, 0, .135], .0050, 9); B.box('laiton', .012, -.003, .128, .022, .006, .008, { bv: .001 }); B.box('laiton', .010, -.003, .110, .018, .006, .007, { bv: .001 }); }); }), s = glowSprite(0xffc466, .7); s.position.y = .08; g.add(m, s); let n = 2;
    return { g, dy: 0, up: (v, t, dt, S) => { const la = S.st >= 1 && !(v >= 8); m.visible = la; s.material.opacity = la && S.st === 2 ? .28 + .10 * sin(t * 2.4) : 0; if (la && S.st === 2 && (n -= dt) < 0) { n = 3.6; onde(o.p[0], o.p[1] + .05, o.p[2], 2.6, .7, 2); } } };
  },
  /* un tome ouvert sur la grande table : la page de celui qui doit lire s'éclaire */
  lutrin(o) {
    const g = new THREE.Group(), m = G(o, B => ouvert(B, CUIR[o.p[0] < 0 ? 1 : 3])), s = glowSprite(0xffdf9c, .9), k = o.p[0] < 0 ? 0 : 1; s.position.y = .10; g.add(m, s); let e = 0, w = 0;
    return { g, dy: 0, up: (v, t, dt, S) => { m.visible = S.st >= 3; const tour = S.st === 3 && (S.d.n || 0) % 2 === k, lit = tour && S.d.p > 0; e += ((lit ? .62 + .06 * sin(t * 5) : tour ? .30 + .10 * sin(t * 2.4) : 0) - e) * min(1, dt * 4); s.material.opacity = e; if (lit && (w -= dt) < 0) { w = .62; onde(o.p[0], 1.25, o.p[2] + .35, 7.5, .55, 2); } } };
  },
});
