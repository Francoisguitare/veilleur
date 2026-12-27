/* Objets des « Bains » : les chaînes des bondes, sur leurs îlots. */
import * as THREE from 'three';
const { sin, cos, min, PI } = Math;
export const objets5 = ({ G, glowSprite }) => ({
  /* un col de cygne de bronze, une chaîne, une poignée ; tirée, une petite lampe verte s'allume */
  bonde(o) {
    const g = new THREE.Group(); g.add(G(o, B => { const y = -o.p[1]; B.lathe('laiton', [[.001, y + .02], [.30, y + .02], [.30, y + .05], [.24, y + .08], [.11, y + .14], [.07, y + .24], [.055, y + .9], [.075, y + .95], [.05, y + 1.0], [.045, y + 1.5]], 36); B.tige('laiton', [[0, y + 1.48, 0], [0, y + 1.78, 0], [0, y + 1.94, .08], [0, y + 1.95, .22], [0, y + 1.86, .30]], [.045, .040, .036, .032, .036], 16); for (let i = 0; i < 8; i++) { const a = i / 8 * 2 * PI; B.ball('laiton', cos(a) * .265, y + .055, sin(a) * .265, .016, .010, .016, 8); } B.lathe('laiton', [[.03, y + 1.96], [.05, y + 1.98], [.05, y + 2.0], [.001, y + 2.0]], 20); }));
    const c = G(o, B => { for (let i = 0; i < 13; i++) B.at(0, .74 - i * .058, 0, i % 2 ? PI / 2 : 0, () => B.tore('laiton', 0, 0, 0, .021, .0062, 14, 7)); B.T([.62, .10, .07], () => B.tige('uni', [[-.085, -.055, 0], [0, -.050, 0], [.085, -.055, 0]], [.017, .021, .017], 12)); B.tige('laiton', [[-.07, -.05, 0], [-.04, -.01, 0], [0, .01, 0], [.04, -.01, 0], [.07, -.05, 0]], [.006, .006, .007, .006, .006], 8); }); c.position.z = .30; g.add(c);
    const l = new THREE.Mesh(new THREE.SphereGeometry(.045, 20, 14), new THREE.MeshBasicMaterial({ color: 0x0a1a16 })), s = glowSprite(0x7dffd8, 1.1), q = glowSprite(0xffd890, .8); l.position.y = s.position.y = -o.p[1] + 2.04; q.position.set(0, -.04, .34); g.add(l, s, q); let k = 0;
    return { g, dy: 0, up: (v, t, dt, S) => { k += (v - k) * min(1, dt * 8); c.position.y = -.24 * k + (v > 0 && v < 1 ? .008 * sin(t * 24) : 0); c.rotation.z = .03 * sin(t * 1.3 + o.p[0]) * (1 - k); const f = v >= 1 ? 1 : 0; l.material.color.setRGB(.04 + .5 * f, .10 + 1.5 * f, .09 + 1.2 * f); s.material.opacity = f * (.42 + .06 * sin(t * 2)); q.material.opacity = S.st === 1 && v < 1 ? .20 + .07 * sin(t * 2.2 + o.p[0]) : 0; } };
  },
});
