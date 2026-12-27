/* « Les bains », l'image : la glace qui prend, craque et cède, et celle qui nage dessous. Règles : bains.js */
import * as THREE from 'three';
import { kit, matOf, patch, ambAt, borne, scene, uni, V } from './render.js';
import { crane } from './maitre.js';
import { FIN } from './bains.js';
import * as A from './audio.js';
const { PI, sin, cos, min, max, hypot, atan2, abs } = Math, lerp = (a, b, k) => a + (b - a) * k, ang = a => atan2(sin(a), cos(a));
/* une case par point de l'image ; le bruit du dessin arrondit les bords */
export class Glace {
  constructor(act) {
    this.act = act; this.P = act.eau.map(B => {
      const d = new Uint8Array(B.nx * B.nz * 4), t = new THREE.DataTexture(d, B.nx, B.nz); t.magFilter = t.minFilter = THREE.LinearFilter; t.needsUpdate = true;
      const m = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: .20, metalness: 0, transparent: true, depthWrite: false }); m.userData.amb = { value: ambAt(B.x0 + B.nx / 2, B.z0 + B.nz / 2, new THREE.Color()) };
      patch(m, 'D', { env: 16, un: { gT: { value: t }, gB: { value: new THREE.Vector4(B.x0, B.z0, B.nx, B.nz) } }, fh: 'uniform sampler2D gT;uniform vec4 gB;float gR;', fs: `vec2 gp=vWp.xz;vec4 gv=texture2D(gT,(gp-gB.xy)/gB.zw);float g1=fb(gp*2.1),g2=fb(gp*7.3+3.),g3=fb(gp*1.15+vec2(9.,4.));
        float gk=smoothstep(.40,.56,gv.r+(g1-.5)*.42+(g2-.5)*.16);float gc=abs(g1-.5)*2.+abs(fb(gp*4.7+7.)-.5)*.9;float gx=smoothstep(.03+.20*gv.g,.0,gc)*step(.01,gv.g);float trou=smoothstep(.02+.17*gv.g*gv.g,.0,gc)*smoothstep(.35,.95,gv.g);
        float gb=smoothstep(.72,.42,gv.r+(g1-.5)*.42);float ve=smoothstep(.022,.0,abs(fb(gp*1.9+11.)-.5))*.55+smoothstep(.016,.0,abs(fb(gp*3.7+21.)-.5))*.30;float givre=clamp(smoothstep(.46,.86,g2*.5+g3*.6)*.62+gb*.8+(fb(gp*26.)-.5)*.35,0.,1.);gR=givre;diffuseColor.rgb=mix(vec3(.16,.34,.40),vec3(.52,.66,.72),givre);diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.80,.90,.95),max(gx*.85,ve));diffuseColor.a=gk*(1.-trou)*mix(.42,.84,max(max(givre,gx),ve));if(diffuseColor.a<.01)discard;` });
      const g = new THREE.PlaneGeometry(B.nx, B.nz); g.rotateX(-PI / 2); const q = new THREE.Mesh(g, m); q.position.set(B.x0 + B.nx / 2, -.014, B.z0 + B.nz / 2); q.receiveShadow = true; q.renderOrder = 2; scene.add(q); return { B, d, t, m, q, v: new Float32Array(B.nx * B.nz), c: new Float32Array(B.nx * B.nz) };
    });
  }
  update(S, dt) {
    const G = S.o.gl || {}; this.P.forEach((p, b) => { const { nx, nz, iles } = p.B; let ch = 0; const on = (i, j) => i >= 0 && j >= 0 && i < nx && j < nz ? G[b + ',' + i + ',' + j] || 0 : 0; for (let j = 0; j < nz; j++) for (let i = 0; i < nx; i++) { const k = j * nx + i; let e = on(i, j); if (!e && iles.some(q => q[0] === i && q[1] === j)) e = max(on(i - 1, j), on(i + 1, j), on(i, j - 1), on(i, j + 1), on(i - 1, j - 1) && 0); const v = e ? 1 : 0, c = e ? max(0, min(1, 1 - (e - S.tl) / FIN)) : p.c[k] * (1 - min(1, dt * 1.5)); const v1 = p.v[k] + (v - p.v[k]) * min(1, dt * (v ? 5 : 7)), a = v1 * 255 | 0, z = c * 255 | 0; p.v[k] = v1; p.c[k] = c; if (p.d[k * 4] !== a || p.d[k * 4 + 1] !== z) { p.d[k * 4] = a; p.d[k * 4 + 1] = z; p.d[k * 4 + 3] = 255; ch = 1; } } if (ch) p.t.needsUpdate = true; });
  }
  dispose() { for (const p of this.P) { scene.remove(p.q); p.q.geometry.dispose(); p.m.dispose(); p.t.dispose(); } }
}
/* couchée sur le dos juste sous la surface, tête en avant ; une seule onde la parcourt de la tête aux pieds */
const ROBE = [.40, .46, .46], PEAU = [.52, .56, .54], CHEV = [.020, .024, .026], faux = n => ({ userData: { n } }); let K = null;
const large = z => z > .30 ? lerp(.19, .075, min(1, (z - .30) / .17) ** 1.6) : lerp(.19, .155, min(1, (.30 - z) / .28)) + max(0, .02 - z) * .20;
function corps(B) {
  B.T(ROBE, () => { B.sheet('lin', (u, v) => { const z = lerp(.47, -1.12, v), a = u * 2 * PI, w = large(z), k = max(0, .05 - z), pl = 1 + .13 * k * sin(a * 7 + z * 3); return [cos(a) * w * pl, sin(a) * lerp(.085, .055, v) * pl + .015 * sin(a * 5 + z * 9) * k, z + .05 * k * sin(a * 6)]; }, 90, 60, { dbl: 1, su: 1.3, sv: 1.6 });
    for (const s of [-1, 1]) B.tige('lin', [[s * .16, .0, .38], [s * .30, .015, .30], [s * .43, .02, .12], [s * .50, .03, -.10], [s * .52, .035, -.17]], [.060, .056, .050, .058, .066], 16, (j, a) => .05 * sin(a * 4 + j * 1.7));
    B.sheet('lin', (u, v) => { const a = u * 2 * PI; return [cos(a) * (.062 + .012 * v), sin(a) * (.052 + .010 * v), .50 - v * .06]; }, 36, 5, { dbl: 1, su: .4, sv: .1 }); });
  B.T(PEAU, () => { B.bar('uni', [0, 0, .42], [0, .004, .58], .043, 14); for (const s of [-1, 1]) { B.tige('uni', [[s * .52, .035, -.16], [s * .53, .038, -.22], [s * .54, .040, -.29], [s * .54, .036, -.33]], [.021, .026, .031, .018], 10); for (let f = 0; f < 4; f++) { const x = s * (.515 + f * .016); B.tige('uni', [[x, .038, -.32], [x + s * .006, .045, -.37], [x + s * .010, .034, -.41]], [.0078, .0070, .0042], 7); } B.tige('uni', [[s * .040, -.01, -1.02], [s * .046, -.012, -1.20], [s * .048, .020, -1.30], [s * .050, .050, -1.35]], [.040, .028, .026, .010], 10); }
    B.at(0, -.012, .50, PI, () => { B.sheet('uni', crane, 60, 50, { su: .5, sv: .4 }); B.tige('uni', [[0, .165, .094], [0, .135, .110], [0, .118, .117], [0, .108, .104]], [.006, .009, .013, .006], 9); }, 1, -HPI); });
  B.T([.10, .085, .085], () => B.at(0, -.012, .50, PI, () => { for (const s of [-1, 1]) B.tige('uni', Array.from({ length: 7 }, (_, i) => { const u = i / 6 - .5; return [s * .032 + u * .034, .150 - .005 * cos(u * PI), .0925 - abs(s * .032 + u * .034) * .30 + .008]; }), [.0006, .0018, .0024, .0026, .0024, .0018, .0006], 6); }, 1, -HPI)); B.T([.36, .27, .28], () => B.at(0, -.012, .50, PI, () => B.tige('uni', [[-.020, .079, .096], [-.008, .082, .103], [.008, .082, .103], [.020, .079, .096]], [.0012, .0045, .0045, .0012], 7), 1, -HPI));
  B.T(CHEV, () => { B.at(0, -.012, .50, PI, () => B.sheet('uni', (u, v) => { const a = u * 2 * PI, fr = max(0, -sin(a)), t = lerp(PI, lerp(PI * .32, PI * .74, fr ** .5), v), q = crane(u, t / PI), k = 1.05; return [q[0] * k, .130 + (q[1] - .130) * k, (q[2] - .012) * k + .012]; }, 90, 14, { dbl: 1 }), 1, -HPI);
    for (let i = 0; i < 46; i++) { const a = i / 46 * 2 * PI, s = sin(i * 12.9) * .5 + .5, l = .55 + .55 * s, x0 = cos(a) * .070, y0 = -.03 + sin(a) * .045, z0 = .66 + .05 * cos(i * 3.1), sp = .10 + .22 * s; B.tige('uni', Array.from({ length: 8 }, (_, k) => { const u = k / 7; return [x0 * (1 + u * 1.2) + cos(a) * sp * u + .035 * sin(u * 6 + i), y0 * (1 - .4 * u) - .015 * u + .012 * sin(u * 5 + i * 2), z0 - l * u + .05 * u * sin(i)]; }), Array.from({ length: 8 }, (_, k) => .013 * (1 - (k / 7.4) ** 2)), 6); } });
}
const HPI = PI / 2;
const rond = () => { const c = document.createElement('canvas'); c.width = c.height = 64; const g = c.getContext('2d'), d = g.createRadialGradient(32, 32, 0, 32, 32, 32); d.addColorStop(0, 'rgba(255,255,255,1)'); d.addColorStop(.45, 'rgba(255,255,255,.32)'); d.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = d; g.fillRect(0, 0, 64, 64); return new THREE.CanvasTexture(c); };
export class Noyee {
  constructor() {
    this.amb = { value: new THREE.Color() }; this.U = { uO: { value: 0 }, uA: { value: 1 } }; const M = {}, mat = n => { if (M[n]) return M[n]; const m = matOf(n, 'D').clone(); m.userData = { amb: this.amb }; patch(m, 'D', { un: this.U, vh: 'uniform float uO,uA;', vs: 'float q0=max(0.,.55-transformed.z);transformed.x+=uA*q0*.085*sin(uO-q0*3.4);transformed.y+=uA*(q0*.045*sin(uO*1.3-q0*4.2)+.030*abs(transformed.x)*sin(uO*.9+transformed.x*4.));' }); return M[n] = m; };
    K ||= kit(corps, faux); this.g = new THREE.Group(); for (const m of K.children) { const c = new THREE.Mesh(m.geometry, mat(m.material.userData.n)); c.frustumCulled = false; this.g.add(c); } this.M = M;
    const t = rond(); this.h = new THREE.Mesh(new THREE.PlaneGeometry(2.6, 3.6), new THREE.MeshBasicMaterial({ map: t, color: 0x3f8f92, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, fog: false })); this.h.rotation.x = -HPI; this.h.position.set(0, -.22, -.2); this.h.renderOrder = -1; this.g.add(this.h); this.l = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ map: t, color: 0xffc070, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, fog: false })); this.l.rotation.x = -HPI; this.l.renderOrder = 4; this.l.visible = false; scene.add(this.l);
    this.g.visible = false; scene.add(this.g); this.id = -1; this.o = 0; this.nt = 0;
  }
  update(c, t, dt, poses, loin, S) {
    if (this.id !== c.id) { this.id = c.id; this.x = c.x; this.z = c.z; this.a = c.a; this.y = -.42; this.w = 0; } const k = min(1, dt * 9), dx = c.x - this.x, dz = c.z - this.z, l = hypot(dx, dz); if (l > 3) { this.x = c.x; this.z = c.z; } else { this.x += dx * k; this.z += dz * k; } const v = dt > 0 && l < 3 ? l * k / dt : 0; this.w = lerp(this.w, min(1.6, v), min(1, dt * 3)); this.a += ang(c.a - this.a) * min(1, dt * 4);
    const pris = c.s === 2, doux = c.s === 4, f = c.f || 0; this.U.uA.value = lerp(this.U.uA.value, pris ? .02 : .55 + .5 * min(1, this.w), min(1, dt * 4)); this.o += dt * (pris ? .1 : 1.5 + 1.9 * this.w); this.U.uO.value = this.o; this.y = lerp(this.y, pris ? -.13 : doux ? -.12 : -.34 + .16 * f, min(1, dt * 2.5));
    this.g.visible = true; this.g.position.set(this.x, this.y + (f > 0 ? .02 * abs(sin(t * 9)) : 0), this.z); this.g.rotation.set(.03 * sin(t * .8), this.a, .10 * sin(t * .7) * (pris ? 0 : 1)); this.dx = lerp(this.dx || 0, doux ? 1 : 0, min(1, dt * .8)); const e = this.dx, p = S && S.d.p || 0;
    ambAt(this.x, this.z, this.amb.value); borne(this.amb.value.multiplyScalar(1.7)); this.amb.value.r += .10 + .34 * e + .30 * p; this.amb.value.g += .17 + .20 * e + .20 * p; this.amb.value.b += .19 + .06 * e; this.h.material.color.setRGB(lerp(.10, .75, max(e, p)), lerp(.30, .46, max(e, p)), lerp(.34, .20, max(e, p))); this.h.material.opacity = .55 + .12 * sin(t * 1.7) + .3 * f;
    const L = S && S.d.lu; this.l.visible = !!L; if (L) { this.l.position.set(L[0], .012, L[1]); this.l.scale.setScalar(1.5 + .2 * sin(t * 5)); this.l.material.opacity = min(1, L[2]) * (.55 + .15 * sin(t * 7)); }
    if (this.w > .45 && t > this.nt) { this.nt = t + 1.7; A.play('no_nage', { x: this.x, z: this.z, v: .5, vary: .15, portee: .07, wet: .7 }); } if (f > 0 && f < 1 && t > (this.nc || 0)) { this.nc = t + .55; A.play('no_toc', { x: this.x, z: this.z, v: .7 + .3 * f, vary: .08, portee: .04, wet: .5 }); }
  }
  range() { this.g.visible = this.l.visible = false; this.id = -1; }
  dispose() { scene.remove(this.g); scene.remove(this.l); for (const n in this.M) this.M[n].dispose(); }
}
