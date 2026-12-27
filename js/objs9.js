/* Objets de « La marée » : les draps qui cachent les couloirs, et ce qui barre les mauvais. */
import * as THREE from 'three';
import { X } from './props.js';
import { VENT } from './vague.js';
const { PI, sin, cos, min, max, hypot } = Math, lerp = (a, b, k) => a + (b - a) * k;
export const objets9 = ({ G, pivot }) => ({
  /* deux pans de toile rayée sur une tringle : ils s'écartent quand on passe */
  drap(o) {
    const g = new THREE.Group(), w = o.w / 2 + .03, h = o.h, R = [[.30, .06, .05], [.06, .12, .22], [.10, .20, .14]][o.c || 0]; g.add(G(o, B => { B.bar('fer', [-o.w / 2 - .05, h + .04, 0], [o.w / 2 + .05, h + .04, 0], .014, 10); }));
    const pan = s => pivot(G(o, B => { const n = 6; for (let i = 0; i < n; i++) B.T(i % 2 ? R : [.52, .49, .42], () => B.sheet('lin', (u, v) => { const x = (i + u) / n, a = x * w; return [-s * a, h - v * (h - .09), .045 * sin(x * 21 + s) * (.35 + .65 * v) + .02 * sin(x * 9 + 2)]; }, 8, 14, { dbl: 1, su: .3, sv: 1.6 })); }), s * o.w / 2), a = pan(-1), b = pan(1); g.add(a, b); let k = 0, v = 0, sg = 1;
    return { g, up: (_, t, dt) => { let d = 9, z = 0; for (const p of VENT.p || []) if (p) { const e = hypot((p.x - o.p[0]) * .8, p.z - o.p[2]); if (e < d) { d = e; z = p.z - o.p[2]; } } const c = d < 1.25 ? 1 : 0; if (c && k < .15) sg = z > 0 ? 1 : -1; v += ((c - k) * 46 - v * 8.5) * min(.04, dt); k += v * min(.04, dt); const f = .05 * sin(t * 1.4 + o.p[0]); a.rotation.y = sg * 1.25 * k + f; b.rotation.y = -sg * 1.25 * k - f * .8; a.scale.x = b.scale.x = 1 - .35 * max(0, min(1, k)); } };
  },
  /* un amas de meubles, au bout du mauvais couloir */
  amas(o) {
    const g = G(o, B => { const l = o.l, r = B.r.bind(B); for (let i = 0; i < 4; i++) B.at(-l / 2 + (i + .5) * l / 4, 0, -.55 + .25 * (i % 2), r() * .5 - .25, () => X.crate(B, .56 + .1 * r())); for (let i = 0; i < 3; i++) B.at(-l / 2 + (i + .5) * l / 3, .62, -.5, r() * .8 - .4, () => X.crate(B, .5 + .1 * r())); B.at(-.35, 1.16, -.45, .4, () => X.barrel(B, .7, .24)); B.at(.45, 1.12, -.4, 1.9, () => X.chair(B), 1, .5); B.at(.1, .1, .15, 2.4, () => X.chair(B, 'bois', 1)); for (let i = 0; i < 4; i++) B.at((r() - .5) * l * .5, .95 + i * .34, -.05 - .08 * i, 0, () => B.box('planches', 0, -.08, 0, l * .98, .17, .03, { bv: .004 }), 1, 0, (r() - .5) * .5); });
    return { g, up: (_, t, dt, S) => { g.visible = !!S.o.v && S.o.v[o.n] !== o.b; } };
  },
});
