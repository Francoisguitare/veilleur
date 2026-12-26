/* Les hurleurs à l'écran : la silhouette, sa façon de courir, de voler, de tanguer, et tous ses bruits, qui le suivent. */
import * as THREE from 'three';
import { ambAt, borne, scene, V } from './render.js';
import { glowSprite } from './objs.js';
import { Rig, B, v3, sat, ss, lerp } from './perso.js';
import * as A from './audio.js';
import { HU, TAILLE } from './hurle.js';
const { PI, sin, cos, min, max, hypot, atan2, random } = Math, T1 = v3(), T3 = v3(), ang = a => atan2(sin(a), cos(a));
const ELB = [v3(-.9, -.2, .3), v3(.9, -.2, .3)], HAUT = [v3(-1, .2, .2), v3(1, .2, .2)], NOM = ['hurleur', 'hurleuse'];
export const monstres = lv => { const S = new Set(); for (const s of lv.steps) { for (const h of s.hu || []) S.add(NOM[h.m || 0]); if (s.k === 'soleil') S.add('hurleuse'); } return [...S]; };
export const SONS = ['hurle1', 'hurle2', 'hurle3', 'hurle_loin1', 'hurle_loin2', 'hurle_rale', 'hurle_sonne1', 'hurle_sonne2', 'hurle_touche', 'hurle_mort', 'hpas1', 'hpas2', 'hpas3', 'hpas4', 'griffe', 'coeur'];
/* ce qu'il lui reste : une rangée de petites braises au-dessus de la tête */
function braises() { const c = document.createElement('canvas'); c.width = 256; c.height = 32; const t = new THREE.CanvasTexture(c), s = new THREE.Sprite(new THREE.SpriteMaterial({ map: t, transparent: true, depthWrite: false, opacity: 0, blending: THREE.AdditiveBlending })); s.scale.set(.92, .115, 1); s.met = (n, m) => { if (s.v === n * 20 + m) return; s.v = n * 20 + m; const g = c.getContext('2d'); g.clearRect(0, 0, 256, 32); const e = min(26, 236 / m); for (let i = 0; i < m; i++) { const x = 128 + (i - (m - 1) / 2) * e, on = i < n, q = g.createRadialGradient(x, 16, 0, x, 16, on ? 11 : 6); q.addColorStop(0, on ? 'rgba(255,214,170,1)' : 'rgba(150,140,130,.5)'); q.addColorStop(.35, on ? 'rgba(255,96,48,.9)' : 'rgba(110,100,95,.3)'); q.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = q; g.fillRect(x - 13, 3, 26, 26); } t.needsUpdate = true; }; return s; }
export class Hurleur {
  constructor(m = 0) {
    this.m = m; this.amb = { value: new THREE.Color(.1, .1, .1) }; this.dis = { value: 1 }; const r = this.r = new Rig(NOM[m], { amb: this.amb, dis: this.dis, glow: [.72, .80, 1], head: 1.06 }); this.g = new THREE.Group(); this.c = new THREE.Group(); this.c.add(r.g); this.g.add(this.c); const h0 = r.J[B.head];
    this.eyes = [-1, 1].map(e => { const s = glowSprite(0xe8f0ff, .060); s.position.set(e * Math.abs(r.m.eye[0]), r.m.eye[1] - h0.y, r.m.eye[2] - h0.z - .035); s.material.opacity = 0; r.b[B.head].add(s); return s; }); this.br = braises(); this.g.add(this.br); scene.add(this.g); this.g.visible = false; this.son = {}; this.raz({ id: 0, x: 0, z: 0, a: 0, nv: 1 });
  }
  raz(c) { this.id = c.id; this.x = c.x; this.z = c.z; this.a = c.a; this.v = 0; this.ls = -1; this.n = c.n || 0; this.ph = 0; this.tl = 0; this.s0 = random() * 9; this.r.g.scale.setScalar((TAILLE[c.nv] || 1) * 1.02); this.dis.value = 1; return this; }
  /* un son qui suit le monstre ; un seul à la fois par canal */
  dit(k, n, o) { const old = this.son[k]; if (old) old.stop(o && o.f || .25); this.son[k] = null; if (!n) return; const me = this.son[k] = { stop(f) { this.mort = 1; this.h && this.h.stop(f); }, pos() { this.h && this.h.pos(...arguments); } }; A.suivi(n, { x: this.x, z: this.z, ...o }).then(h => { if (!h) return; me.h = h; if (me.mort) h.stop(.1); }); }
  update(c, t, dt, poses) {
    const g = this.g, r = this.r, k = min(1, dt * (c.s === 4 ? 16 : 11)); let dx = c.x - this.x, dz = c.z - this.z; if (hypot(dx, dz) > 6) { this.x = c.x; this.z = c.z; dx = dz = 0; } this.x += dx * k; this.z += dz * k; const v = dt > 0 ? hypot(dx, dz) * k / dt : 0, cour = c.s === 2; this.v = cour ? lerp(this.v, min(4, v), min(1, dt * 7)) : max(0, this.v - dt * 9); this.a += ang(c.a - this.a) * min(1, dt * 9);
    const gy = V.gy ? V.gy(this.x, this.z) : 0, tt = c.t, s = c.s, S = s === 1 || s === 6, D = s === 1 ? HU.cri : HU.encore; let tilt = 0, up = 0, roll = 0, dis = 0, glo = 0;
    if (s !== this.ls) { this.change(c, s); this.ls = s; } for (const q in this.son) this.son[q] && this.son[q].pos(this.x, this.z);
    let n = null, d = 1e9; for (const p of poses) if (p) { const e = hypot(p.x - this.x, p.z - this.z); if (e < d) { d = e; n = p; } } this.d = d; let L = null; if (n) { L = T3.set(n.x, (n.y || 0) + 1.5, n.z); g.updateWorldMatrix(true, true); r.g.worldToLocal(L); }
    const y = r.P[7].y, arm = r.arm, tr = f => sin(t * f + this.s0) * sin(t * f * .37 + this.s0 * 2);
    if (s === 0) { g.visible = false; return; } g.visible = true;
    if (S) { // le hurlement : il se cambre, bras écartés, tout le corps tremble
      const e = ss(0, .55, tt) * (1 - ss(D - .5, D, tt)), w = .018 * e; dis = s === 1 ? 1 - ss(.05, 1.15, tt) : 0; r.body(dt, 0, { lean: -.30 * e + .10 * (1 - e), crouch: .05 * (1 - e), twist: .05 * tr(31) * e, tilt: .06 * tr(23) * e, stiff: 1 });
      for (const q of [0, 1]) { const u = q ? 1 : -1; r.swing(q, 0, .3, .2); T1.set(u * lerp(.22, .62, e) + w * tr(47 + q), y + lerp(-.42, -.16, e) + w * tr(39), lerp(-.22, .12, e)); r.hand(q, T1, 1, ELB[q]); r.wrist(q, -.5 * e, 0, u * .6 * e); } r.look(null, dt, { pitch: .52 * e + .03 * tr(43), roll: .10 * tr(9) * e, speed: 7, rs: 9 });
    } else if (cour) { // la course : penché, les bras lancés devant lui l'un après l'autre
      const p = r.ph * PI * 2, w = sat(this.v / 2); r.body(dt, this.v, { sway: .03, lean: .16 + .16 * w, stride: .92, twist: .16 * sin(p) * w, tilt: .07 * sin(p + .8) * w, high: .05 }); for (const q of [0, 1]) { const u = q ? 1 : -1, b = sin(p + q * PI) * w; r.swing(q, .5, .3, .1); T1.set(u * (.24 - .06 * b), y - .16 + .17 * b, -arm * (.62 + .26 * b)); r.hand(q, T1, .88 * w, ELB[q]); r.wrist(q, -.45 - .3 * b, 0, u * .15); } r.look(L, dt, { roll: .16 * sin(p * .5) + .10 * tr(13), pitch: .10, speed: 6, rs: 7 });
      const f = (r.ph * 2 | 0); if (f !== this.pf && this.v > .6) { this.pf = f; A.play('hpas' + (1 + (random() * 4 | 0)), { x: this.x, z: this.z, v: 1.15, vary: .14, portee: .11, wet: .7 }); }
    } else if (s === 3) { const e = ss(0, .42, tt), f = ss(.44, HU.arme, tt); r.body(dt, 0, { lean: -.16 * e + .52 * f, crouch: .06 * f }); for (const q of [0, 1]) { const u = q ? 1 : -1; r.swing(q, 0, .3); T1.set(u * lerp(.34, .14, f), y + lerp(.42, -.22, f), -arm * lerp(.30, .95, f)); r.hand(q, T1, max(e, f), HAUT[q]); r.wrist(q, lerp(.7, -.7, f), 0, 0); } r.look(L, dt, { pitch: .15, speed: 9 }); }
    else if (s === 4) { // projeté : il part en arrière, bras et jambes devant
      const q0 = sat(tt / HU.vol); tilt = 1.42 * ss(0, .42, q0); up = 4 * (.45 + .055 * min(15, c.d || 6)) * q0 * (1 - q0) + .16 * ss(.3, 1, q0); roll = .35 * sin(q0 * 5 + this.s0); r.body(dt, 0, { lean: .55 * (1 - ss(.75, 1, q0)), crouch: .10 }); for (const q of [0, 1]) { const u = q ? 1 : -1; T1.set(u * (.30 + .1 * sin(t * 9 + q)), y - .02 + .2 * sin(t * 7 + q * 2), -arm * .82); r.hand(q, T1, 1, ELB[q]); r.wrist(q, -.6, 0, 0); } r.look(null, dt, { pitch: -.30, roll: .3 * sin(t * 5), speed: 8 }); dis = .10;
    } else if (s === 5) { // sonné : il se relève de travers et tangue
      const leve = ss(.5, 1.9, tt), e = leve, w1 = sin(t * 1.9 + this.s0), w2 = sin(t * 1.27 + this.s0 * 1.7); tilt = 1.42 * (1 - leve); up = .16 * (1 - leve); roll = e * (.17 * w1 + .07 * w2); r.body(dt, .45 * e, { sway: .07, lean: .22 * e + .13 * w2 * e + .5 * leve * (1 - leve) * 3, tilt: .30 * w2 * e, twist: .28 * w1 * e, crouch: .10 * (1 - leve) + .03 + .03 * w1, stride: .5, turn: .5 * e }); for (const q of [0, 1]) { const u = q ? 1 : -1; r.swing(q, .5, .10, .16 + .14 * sin(t * 1.6 + q * 2)); r.wrist(q, .3 * w1, 0, u * .2); } r.look(null, dt, { pitch: -.42 * e + .20 * w1, roll: .48 * w2 * e, speed: 2.4, rs: 2.2 }); dis = .20 + .08 * sin(t * 3.1) - .2 * ss(HU.sonne - .8, HU.sonne, tt); g.position.x = 0;
    } else { const e = ss(0, 1.1, tt); tilt = 1.42 * (1 - ss(0, .8, tt)) * .6; r.body(dt, 0, { lean: .30 * (1 - e) - .12 * e, crouch: .30 * (1 - .6 * e) }); for (const q of [0, 1]) { const u = q ? 1 : -1; r.swing(q, 0, .2); T1.set(u * .34 * (.6 + e), y - .30 - .1 * e, -arm * .45); r.hand(q, T1, e, ELB[q]); r.wrist(q, .2, 0, u * .5 * e); } r.look(null, dt, { pitch: .40 * e, speed: 2 }); dis = ss(.7, HU.mort - .3, tt); glo = 1.2 * ss(0, .5, tt) * (1 - .4 * ss(1.5, 3, tt)); up = .45 * ss(.4, HU.mort, tt); }
    if (s !== 7) glo = .42 * ss(5, 20, d) + (S ? .16 : 0); this.dis.value = lerp(this.dis.value, sat(dis), s === 1 ? 1 : min(1, dt * 9)); r.u.glo.value = lerp(r.u.glo.value, glo, min(1, dt * 8)); g.position.set(this.x, gy, this.z); g.rotation.y = this.a + PI; this.c.position.y = up; this.c.rotation.set(tilt, 0, roll);
    const vue = 1 - this.dis.value, zo = .060 * max(1, d / 8); for (const e of this.eyes) { e.scale.setScalar(zo); const o = s === 5 ? .18 + .16 * max(0, sin(t * 11)) : s === 7 ? 0 : .62; e.material.opacity = lerp(e.material.opacity, o * vue, min(1, dt * 6)); } this.br.met(c.pv, c.pm); this.br.position.y = r.m.top * r.g.scale.x + (s === 4 || s === 7 ? .1 : .34); this.br.material.opacity = lerp(this.br.material.opacity, s === 7 || s === 4 ? 0 : sat((24 - d) / 6) * .95, min(1, dt * 5)); { const z = max(1, d / 7); this.br.scale.set(.92 * z, .115 * z, 1); }
    r.mesh.castShadow = this.dis.value < .55; ambAt(this.x, this.z, this.amb.value); borne(this.amb.value.multiplyScalar(1.7).addScalar(.045));
  }
  /* un état chasse l'autre : le bruit qui va avec */
  change(c, s) {
    const h = 1 + ((c.id + (c.n || 0)) % 3), gr = c.nv >= 4 ? .84 : this.m ? 1.05 : .97; if (s === 0) this.dit('voix', 'hurle_loin' + (1 + c.id % 2), { v: 1.5, rate: gr, portee: .035, atk: .5, wet: 1.5, sourd: 1 }); else if (s === 1) this.dit('voix', 'hurle' + h, { v: 1.35, rate: gr, portee: .06, atk: .22, wet: .9, f: .8 });
    else if (s === 2) this.dit('voix', 'hurle_rale', { v: .85, rate: gr, portee: .14, atk: .3, wet: .5, f: .5, loop: 1 }); else if (s === 3) A.play('elan', { x: this.x, z: this.z, v: .7, rate: .8 }); else if (s === 4) this.dit('voix', c.by === null ? null : 'hurle_touche', { v: .95, rate: gr, portee: .07, wet: .6, f: .06 }); else if (s === 5) this.dit('voix', 'hurle_sonne' + (1 + (c.n || 0) % 2), { v: 1, rate: gr * .98, portee: .08, atk: .25, wet: .6, f: .4 });
    else if (s === 6) this.dit('voix', 'hurle' + h, { v: 1.25, rate: gr * 1.03, portee: .06, atk: .3, wet: .9, f: .3 }); else if (s === 7) this.dit('voix', 'hurle_mort', { v: 1.1, rate: gr, portee: .06, wet: 1.2, f: .3 });
  }
  range() { this.g.visible = false; for (const k in this.son) this.dit(k, null, { f: .5 }); }
  dispose() { this.range(); scene.remove(this.g); this.br.material.map.dispose(); this.br.material.dispose(); this.r.dispose(); }
}
/* celle qui se retourne quand la musique s'arrête (1, 2, 3, soleil) : elle ne quitte jamais sa place */
export class Guetteuse {
  constructor(p) { this.h = new Hurleur(1); const h = this.h; h.g.visible = true; h.x = p[0]; h.z = p[1]; this.a0 = p[2] || 0; this.a = this.a0; this.t = 0; this.fin = 0; this.dv = 0; h.br.visible = false; }
  update(S, d, t, dt, poses, fini) {
    const h = this.h, r = h.r, g = h.g, stop = d && d.g === 0 && d.k > 0; this.t += dt; if (fini) this.fin += dt; this.dv = lerp(this.dv, stop ? 1 : 0, min(1, dt * (stop ? 3.6 : 1.6))); let n = null, m = 1e9; for (const p of poses) if (p) { const e = hypot(p.x - h.x, p.z - h.z); if (e < m) { m = e; n = p; } } const vers = n ? atan2(n.x - h.x, n.z - h.z) : 0, e = this.dv; g.rotation.y = this.a0 + ang(vers - this.a0) * ss(0, 1, e) + PI; const y = r.P[7].y, sw = (1 - e) * .5;
    r.body(dt, 0, { tilt: .20 * sin(t * 1.35) * sw * 2 * .5, twist: .24 * sin(t * .68) * sw, lean: .05 + .10 * e, stiff: e }); for (const q of [0, 1]) { const u = q ? 1 : -1; r.swing(q, 0, .1, .03); T1.set(u * lerp(.16, .12, e), y - lerp(.50, .30, e), -r.arm * lerp(.2, .72, e)); r.hand(q, T1, .3 + .7 * e, ELB[q]); r.wrist(q, -.5 * e, 0, 0); } let L = null; if (n) { L = T3.set(n.x, (n.y || 0) + 1.5, n.z); g.updateWorldMatrix(true, true); r.g.worldToLocal(L); } r.look(e > .3 ? L : null, dt, { pitch: e > .3 ? .06 : -.24, roll: lerp(.18 * sin(t * .68), .34, e), speed: 5, rs: 4 });
    h.dis.value = ss(.2, 2.2, this.fin); r.u.glo.value = .46 * ss(4, 16, m) + .14 * e; for (const q of h.eyes) q.scale.setScalar(.06 * max(1, m / 7)), q.material.opacity = .8 * e * (1 - h.dis.value); g.position.set(h.x, V.gy ? V.gy(h.x, h.z) : 0, h.z); g.visible = h.dis.value < .99; r.mesh.castShadow = h.dis.value < .5; ambAt(h.x, h.z, h.amb.value); borne(h.amb.value.multiplyScalar(1.7).addScalar(.05));
  }
  dispose() { this.h.dispose(); }
}
