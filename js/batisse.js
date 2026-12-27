/* Ce qui ne tourne pas dans la maison de poupées, en grand dans le lieu et en petit sur la table */
import { centre, labFixe } from './manege.js';
const { PI, sin, cos, max, abs } = Math, lerp = (a, b, k) => a + (b - a) * k, H = 2.5, P = (f, r, y) => [sin(f) * r, y, -cos(f) * r];
/* entre les pièces : couloirs bas et remplissage, à construire dans le lieu (en grand) ou sur la table (en petit) */
export function batisse(B, solide) {
  const L = { x: 0, z: 4.6 }, N = [.82, .74, .62];
  for (let r = 0; r < 3; r++) for (let c = 0; c < 3; c++) { const [x, z] = centre(L, c, r), out = d => { const p = c + [0, 1, 0, -1][d], q = r + [1, 0, -1, 0][d]; return !(p >= 0 && q >= 0 && p < 3 && q < 3) && !(c === 1 && (r === 0 && d === 2 || r === 2 && d === 0)); }; const g = .293;
    const cote = f => 2.3 / max(abs(sin(f)), abs(cos(f))); for (let d = 0; d < 4; d++) { const a = d * PI / 2 + (out(d) ? 0 : g), b = (d + 1) * PI / 2 - (out((d + 1) % 4) ? 0 : g), dessus = (f0, f1, k) => B.T(N, () => B.sheet('planches', (u, v) => { const f = lerp(f0, f1, u), w = lerp(2.03, cote(f), v), q = P(f, w, H - .02); return [x + q[0], q[1], z + q[2]]; }, k, 1, { dbl: 1, su: 3, sv: .6 })); dessus(a, b, 16); }
    for (let d = 0; d < 4; d++) { const f = d * PI / 2; if (out(d)) { B.at(x + sin(f) * 2.3, 0, z - cos(f) * 2.3, -f, () => B.T(N, () => { B.box('planches', 0, 0, .0, 4.6, H - .02, .06, { bv: 0 }); })); } else for (const s of [-1, 1]) B.at(x + sin(f) * 2.16, 0, z - cos(f) * 2.16, -f, () => B.T(N, () => B.box('planches', s * .665, 0, 0, .06, H - .02, .44, { bv: 0 }))); if (c === 1 && (r === 0 && d === 2 || r === 2 && d === 0)) for (const s of [-1, 1]) B.at(x + sin(f) * 2.3, 0, z - cos(f) * 2.3, -f, () => B.T(N, () => B.box('planches', s * 1.48, 0, 0, 1.64, H - .02, .06, { bv: 0 }))); } }
}
export { labFixe };
