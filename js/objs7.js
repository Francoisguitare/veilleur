/* Objets des « Ombres » : la lampe au milieu, les boîtes à silhouettes, la cage suspendue. */
import * as THREE from 'three';
import { PROJ } from './ombres.js';
import { pol } from './ombre.js';
const { PI, sin, cos, min, max } = Math, V2 = (x, y) => new THREE.Vector2(x, y), OM = { c: [0, -11.4] };
const poly = (...L) => new THREE.Shape(L.map(([x, y]) => V2(x, y))), courbe = (n, L) => new THREE.Shape(new THREE.CatmullRomCurve3(L.map(([x, y]) => new THREE.Vector3(x, y, 0)), true, 'catmullrom', .5).getPoints(L.length * n).map(p => V2(p.x, p.y)));
const rond = (x, y, r, ry = r) => { const s = new THREE.Shape(); s.absellipse(x, y, r, ry, 0, 2 * PI); return s; }, trou = (s, ...H) => { s.holes.push(...H); return s; }, rect = (x, y, w, h) => poly([x, y], [x + w, y], [x + w, y + h], [x, y + h]);
const etoile = (x, y, r, n = 5) => poly(...Array.from({ length: n * 2 }, (_, i) => { const a = i / n * PI + PI / 2, q = i % 2 ? r * .42 : r; return [x + cos(a) * q, y + sin(a) * q]; }));
const lune = () => { const s = new THREE.Shape(); s.absarc(0, .44, .27, -1.05, 1.05 + 0, true); s.absarc(.155, .44, .235, 1.42, -1.42, false); return s; }; const pattes = (L, h, w = .045) => L.map(x => poly([x - w / 2, .06], [x + w / 2, .06], [x + w * .62, h], [x - w * .62, h]));
/* toutes tiennent dans une boîte de 0,8 × 0,8, posées sur y = 0 ; vues depuis la lampe */
const SIL = {
  lune: () => [lune(), etoile(.20, .52, .075), etoile(.27, .26, .045), rect(-.012, 0, .024, .20)],
  soleil: () => [rond(0, .42, .155), ...Array.from({ length: 12 }, (_, i) => { const a = i / 12 * 2 * PI, c = cos(a), s = sin(a), l = i % 2 ? .27 : .33; return poly([c * .18 - s * .032, .42 + s * .18 + c * .032], [c * l, .42 + s * l], [c * .18 + s * .032, .42 + s * .18 - c * .032]); }), rect(-.012, 0, .024, .3)],
  oiseau: () => [courbe(6, [[-.34, .30], [-.16, .36], [.02, .42], [.10, .53], [.19, .55], [.25, .50], [.36, .47], [.25, .44], [.20, .33], [.06, .24], [-.10, .24], [-.20, .27]]), courbe(6, [[-.02, .38], [-.12, .60], [-.30, .72], [-.24, .52], [-.16, .34]]), ...pattes([.0, .07], .27, .016)],
  cle: () => [trou(rond(0, .62, .125), rond(0, .62, .068)), rect(-.026, .10, .052, .42), rect(.02, .12, .13, .055), rect(.02, .22, .095, .05), rect(-.045, .46, .09, .03)],
  agneau: () => [courbe(5, Array.from({ length: 16 }, (_, i) => { const a = i / 16 * 2 * PI, k = i % 2 ? .88 : 1.06; return [-.05 + cos(a) * .235 * k, .40 + sin(a) * .165 * k]; })), courbe(6, [[.15, .56], [.22, .60], [.31, .54], [.355, .46], [.32, .42], [.23, .43], [.16, .47]]), courbe(6, [[.19, .57], [.13, .545], [.085, .50], [.11, .49], [.18, .525]]), rond(.185, .585, .05, .04), ...pattes([-.18, -.10, .03, .11], .34, .034), rond(-.30, .45, .042)],
  cheval: () => [courbe(6, [[-.27, .44], [-.10, .43], [.06, .44], [.17, .62], [.22, .73], [.25, .69], [.36, .57], [.33, .53], [.24, .55], [.20, .40], [.13, .30], [-.06, .30], [-.22, .28], [-.29, .34]]), courbe(5, [[-.27, .44], [-.36, .38], [-.37, .20], [-.33, .16], [-.32, .32]]), ...pattes([-.23, -.16, .07, .13], .36, .036)],
  chat: () => [courbe(6, [[-.13, .06], [-.17, .20], [-.10, .38], [-.04, .46], [.09, .46], [.13, .30], [.14, .06]]), rond(.03, .55, .108, .095), poly([-.07, .59], [-.055, .73], [.015, .635]), poly([.05, .635], [.115, .73], [.13, .59]), courbe(6, [[-.13, .06], [-.30, .08], [-.35, .24], [-.29, .38], [-.31, .24], [-.26, .13], [-.12, .13]])],
  tortue: () => [courbe(6, [[-.25, .20], [-.22, .34], [-.05, .44], [.12, .36], [.18, .20], [-.04, .17]]), courbe(6, [[.16, .23], [.22, .33], [.31, .36], [.35, .30], [.28, .25], [.19, .18]]), ...pattes([-.17, .08], .22, .085), poly([-.25, .20], [-.34, .17], [-.24, .24])],
  maison: () => [trou(poly([-.27, .06], [.27, .06], [.27, .42], [-.27, .42]), rect(-.075, .061, .15, .24), rect(-.215, .22, .09, .10), rect(.125, .22, .09, .10)), poly([-.34, .41], [.34, .41], [0, .70]), rect(.13, .52, .075, .20)],
  bateau: () => [poly([-.33, .24], [.33, .24], [.22, .08], [-.22, .08]), rect(-.012, .20, .024, .54), poly([.03, .29], [.27, .29], [.03, .70]), poly([-.03, .29], [-.21, .29], [-.03, .60])],
  arbre: () => [poly([-.045, .06], [.045, .06], [.025, .30], [-.025, .30]), poly([-.27, .22], [.27, .22], [0, .48]), poly([-.21, .38], [.21, .38], [0, .62]), poly([-.14, .54], [.14, .54], [0, .76])],
  chateau: () => [trou(rect(-.20, .06, .40, .28), rect(-.05, .061, .10, .15)), rect(-.31, .06, .13, .46), rect(.18, .06, .13, .46), poly([-.34, .52], [-.15, .52], [-.245, .74]), poly([.15, .52], [.34, .52], [.245, .74]), ...[-.15, -.03, .09].map(x => rect(x, .33, .06, .07))],
};
export const NOMS = [['lune', 'soleil', 'oiseau', 'cle'], ['agneau', 'cheval', 'chat', 'tortue'], ['maison', 'bateau', 'arbre', 'chateau']];
const TOLE = () => new THREE.MeshStandardMaterial({ color: 0x14120f, roughness: .55, metalness: .65, side: THREE.DoubleSide }), plaque = (L, m) => new THREE.Mesh(new THREE.ExtrudeGeometry(L, { depth: .006, bevelEnabled: false, curveSegments: 20 }), m);
export const objets7 = ({ G, glowSprite }) => ({
  /* la lampe : un pied de fonte, un globe de verre, une flamme */
  lampion(o) {
    const g = new THREE.Group(); g.add(G(o, B => { B.T([.34, .28, .22], () => B.lathe('laiton', [[.001, .0], [.36, .0], [.36, .04], [.30, .07], [.10, .13], [.055, .24], [.045, .70], [.07, .76], [.05, .82], [.05, 1.0], [.13, 1.05], [.14, 1.09], [.001, 1.09]], 40)); for (let i = 0; i < 3; i++) { const a = i / 3 * 2 * PI; B.bar('laiton', [cos(a) * .12, 1.08, sin(a) * .12], [cos(a) * .12, 1.52, sin(a) * .12], .006, 8); } B.lathe('laiton', [[.15, 1.50], [.15, 1.53], [.06, 1.60], [.05, 1.68], [.07, 1.70], [.001, 1.71]], 36, { dbl: 1 }); }));
    const m = new THREE.Mesh(new THREE.SphereGeometry(.062, 24, 18), new THREE.MeshBasicMaterial({ color: 0x1a120a })), s = glowSprite(0xffb869, 2.6), q = glowSprite(0xffd9a0, .7); m.scale.y = 1.35; m.position.y = s.position.y = q.position.y = 1.30; g.add(m, s, q); let k = 0;
    return { g, dy: 0, up: (v, t, dt, S) => { k += ((v ? 1 : 0) - k) * min(1, dt * 1.5); const f = 1 + .05 * sin(t * 9.1) * sin(t * 4.3); m.material.color.setRGB(.04 + 4.2 * k * f, .03 + 2.5 * k * f, .02 + 1.1 * k * f); s.material.opacity = .50 * k * f; q.material.opacity = v ? .55 * k : S.st === 0 ? .16 + .08 * sin(t * 2.4) : 0; } };
  },
  /* une boîte, quatre silhouettes de tôle : l'une descend, la suivante monte */
  silhouette(o) {
    const g = new THREE.Group(); g.add(G(o, B => { B.box('bois', 0, 0, 0, .92, .06, .46, { bv: .012 }); B.box('bois', 0, .06, 0, .84, .72, .36, { bv: .01 }); for (const e of [-1, 1]) { B.box('bois', 0, .78, e * .105, .90, .035, .20, { bv: .008 }); B.box('laiton', 0, .30, e * .181, .46, .20, .004, { bv: .001 }); } for (const e of [-1, 1]) B.box('bois', e * .435, .78, 0, .03, .035, .02, { bv: 0 }); B.at(0, .40, -.19, 0, () => { B.at(0, 0, 0, 0, () => B.lathe('laiton', [[.001, 0], [.05, 0], [.05, .014], [.001, .016]], 24), 1, -PI / 2); }); }));
    const man = new THREE.Group(); man.position.set(0, .40, -.21); man.add(G(o, B => { B.bar('fer', [0, 0, 0], [0, 0, -.05], .010, 10); B.bar('fer', [0, 0, -.045], [.12, 0, -.045], .009, 10); B.bar('bois', [.12, 0, -.04], [.12, 0, -.13], .017, 12); })); g.add(man); const s = glowSprite(0xffc070, .5); s.position.set(.12, .40, -.32); g.add(s);
    const M = TOLE(), a = pol(OM, o.p[0], o.p[2])[0], P = NOMS[o.n].map(k => { const q = new THREE.Group(), m = plaque(SIL[k](), M); m.position.z = -.003; m.scale.set(-1, 1, 1); q.add(m); g.add(q); PROJ.push({ m: q, a }); return q; }); let K = null, r = 0;
    return { g, dy: 0, up: (v, t, dt, S) => { const n = (v || 0) % 4, haut = S.o.lan && (S.st < 2 || S.st >= 4) || !S.o.lan; if (K === null) K = P.map((_, i) => i === n && haut ? 1 : 0); P.forEach((q, i) => { const w = i === n && haut ? 1 : 0; if (!w || K.every((e, j) => j === i || e < .25)) K[i] += (w - K[i]) * min(1, dt * (w ? 5 : 9)); q.position.y = .80 - .86 * (1 - K[i]); q.visible = K[i] > .02; q.children[0].scale.y = 1; }); r += (n * PI / 2 + 0 - r) * min(1, dt * 7); man.rotation.z = -r; s.material.opacity = S.st === 1 && !(S.d.f > 0) ? .20 + .07 * sin(t * 2.2 + o.n) : 0; } };
  },
  /* la grande cage de tôle, au bout de sa chaîne, juste devant la lampe */
  cageom(o) {
    const g = new THREE.Group(), c = new THREE.Group(), M = TOLE(), L = []; for (let i = -4; i <= 4; i++) { const x = i * .082, h = .46 + .16 * Math.sqrt(max(0, 1 - (i / 4.4) ** 2)); L.push(rect(x - .0065, .02, .013, h - .02)); } L.push(rect(-.36, 0, .72, .028), rect(-.345, .45, .69, .016)); const arc = []; for (let i = 0; i <= 24; i++) { const x = -1 + i / 12; arc.push([x * .345, .455 + .175 * Math.sqrt(max(0, 1 - x * x))]); } for (let i = 24; i >= 0; i--) { const x = -1 + i / 12; arc.push([x * .330, .445 + .165 * Math.sqrt(max(0, 1 - x * x))]); } L.push(poly(...arc), trou(rond(0, .665, .036), rond(0, .665, .022)));
    const m = plaque(L, M); c.add(m); c.add(G(o, B => { for (let i = 0; i < 40; i++) B.at(0, .71 + i * .044, 0, i % 2 ? PI / 2 : 0, () => B.tore('fer', 0, 0, 0, .016, .0045, 12, 6)); })); g.add(c); PROJ.push({ m, a: pol(OM, o.p[0], o.p[2])[0] }); let y = 1.5, vy = 0;
    return { g, dy: 0, up: (v, t, dt, S) => { const bas = S.st === 2 ? S.d.g > 0 : S.st === 3; if (bas) { vy += 16 * dt; y -= vy * dt; if (y < 0) { y = 0; vy *= -.22; } } else { vy = 0; y += (1.5 - y) * min(1, dt * 1.6); } c.position.y = y; c.rotation.z = y > .02 ? .03 * sin(t * 1.3) : 0; } };
  },
});
