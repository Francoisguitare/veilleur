/* Personnages modelés (voir tools/persos) : chargement, matière, squelette, démarche.
   Rien n'est enregistré : chaque mouvement est calculé, les pieds restent posés au sol. */
import * as THREE from 'three';
import { patch, ambAt, uni } from './render.js';
const { PI, sin, cos, abs, min, max, sqrt, atan2 } = Math, TAU = PI * 2;
export const lerp = (a, b, k) => a + (b - a) * k, sat = v => v < 0 ? 0 : v > 1 ? 1 : v, ss = (a, b, v) => { v = sat((v - a) / (b - a)); return v * v * (3 - 2 * v); };

/* ---- chargement : un fichier de forme (json) et deux images par personnage, partagés entre toutes ses copies */
const ver = import.meta.url.split('?')[1], url = f => 'mdl/' + f + (ver ? '?' + ver : ''), L = new THREE.TextureLoader(), store = new Map(), ready = new Map();
const tex = (f, srgb) => { if (!store.has(f)) store.set(f, L.loadAsync(url(f)).then(t => { t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.anisotropy = 4; return t; }).catch(e => { store.delete(f); throw e; })); return store.get(f); };
export const has = n => ready.has(n), model = n => ready.get(n) || [...ready.values()].find(m => m.j.length);
async function get(name) {
  const m = await fetch(url(name + '.json')).then(r => { if (!r.ok) throw Error(name); return r.json(); }); const [map, nor, hair] = await Promise.all([tex((m.tex || name) + '_c.webp', 1), tex((m.tex || name) + '_n.webp'), m.hair && tex('h_' + m.hair.t + '.webp', 1)]);
  const raw = Uint8Array.from(atob(m.b), c => c.charCodeAt(0)).buffer, n = m.n; let o = 0; const cut = (T, k) => { const a = new T(raw.slice(o, o + k * T.BYTES_PER_ELEMENT)); o += k * T.BYTES_PER_ELEMENT; return a; }; const q = cut(Uint16Array, n * 3), P = new Float32Array(n * 3); for (let i = 0; i < n * 3; i++) P[i] = m.lo[i % 3] + q[i] / 65535 * (m.hi[i % 3] - m.lo[i % 3]);
  const uv = cut(Uint16Array, n * 2), nr = cut(Int8Array, n * 3), nf = new Float32Array(n * 3); for (let i = 0; i < n * 3; i++) nf[i] = nr[i] / 127; const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.BufferAttribute(nf, 3)); g.setAttribute('uv', new THREE.BufferAttribute(uv, 2, true)); if (!m.fixe) { g.setAttribute('skinIndex', new THREE.BufferAttribute(cut(Uint8Array, n * 4), 4)); g.setAttribute('skinWeight', new THREE.BufferAttribute(cut(Uint8Array, n * 4), 4, true)); } if (m.cou) g.setAttribute('aTete', new THREE.BufferAttribute(cut(Uint8Array, n), 1, true)); if (m.bois) g.setAttribute('aBois', new THREE.BufferAttribute(cut(Uint8Array, n), 1, true)); g.setIndex(new THREE.BufferAttribute(cut(Uint16Array, m.i), 1)); m.g.forEach(([a, c], k) => g.addGroup(a, c, k)); const lo = new THREE.Vector3(...m.lo), hi = new THREE.Vector3(...m.hi); g.boundingSphere = m.fixe ? new THREE.Sphere(lo.clone().add(hi).multiplyScalar(.5), lo.distanceTo(hi) / 2) : new THREE.Sphere(new THREE.Vector3(0, m.top / 2, 0), m.top);
  delete m.b; ready.set(name, { ...m, name, geo: g, map, nor, hairT: hair }); return ready.get(name);
}
const again = async (n, k = 0) => { try { return await get(n); } catch (e) { if (k > 2) { console.warn('personnage', n, e.message); return; } await new Promise(r => setTimeout(r, 400 + k * 900)); return again(n, k + 1); } };
/* étoffe d'une manche : une seule image (relief et clarté) qui fait le tour du bras */
const etoffes = new Map(), tisse = n => tex(n + '.jpg').then(t => { t.wrapS = THREE.RepeatWrapping; if (n === 'manche_drap') t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; etoffes.set(n, t); }).catch(() => console.warn('étoffe', n));
export const load = names => Promise.all([...new Set(names)].filter(n => !ready.has(n) && !etoffes.has(n)).map(n => n.startsWith('manche_') ? tisse(n) : again(n)));
export const images = () => [...[...ready.values()].flatMap(m => [m.map, m.nor, m.hairT]), ...etoffes.values()].filter(Boolean);
/* ne garde en mémoire que ce que l'aventure en cours utilise */
export function keep(names) { const S = new Set(names), im = new Set([...ready].filter(([n]) => S.has(n)).map(([n, m]) => m.tex || n)); for (const [n, m] of ready) if (!S.has(n)) { m.geo.dispose(); m.roule && m.roule.dispose(); ready.delete(n); const t = m.tex || n; if (!im.has(t)) { m.map.dispose(); m.nor.dispose(); store.delete(t + '_c.webp'); store.delete(t + '_n.webp'); } } }

/* matière : couleur et relief cuits, plus la dissolution (dis) et la lumière intérieure (glo) */
/* de près, les habits montrent leur toile et leurs plis (et), posés d'après la place au repos (vPo) : de face (uA) ou de côté (uB) */
const LINGE = { vh: 'varying vec3 vPo;', vs: 'vPo=position;', fs: 'float et=smoothstep(.50,.62,texture2D(normalMap,vNormalMapUv).b); vec3 gP=abs(cross(dFdx(vPo),dFdy(vPo))); float cP=smoothstep(.35,.65,gP.x/(gP.x+gP.z+1e-9)); vec2 uA=vPo.xy*2.27,uB=vPo.zy*2.27+.37; vec3 dA=texture2D(tLin,uA).rgb,dB=texture2D(tLin,uB).rgb; diffuseColor.rgb*=mix(1.,pow(mix(dA.b,dB.b,cP)*1.76,1.5),et);',
  nfa: ' {vec3 nA=getTangentFrame(-vViewPosition,normal,uA)*vec3((dA.xy*2.-1.)*1.25,1.),nB=getTangentFrame(-vViewPosition,normal,uB)*vec3((dB.xy*2.-1.)*1.25,1.); normal=normalize(mix(normal,normalize(mix(normalize(nA),normalize(nB),cP)),et));}' };
const FX = (c, l) => ({ lit: '1.', un: l && { tLin: { value: l } }, vh: l && LINGE.vh, vs: l && LINGE.vs, nfa: l && LINGE.nfa, fh: 'uniform float dis,glo;' + (l ? 'uniform sampler2D tLin; varying vec3 vPo;' : ''), fs: 'float dn=fb(vWp.xy*5.+vWp.z*4.)*1.15; if(dn<dis) discard;' + (l ? LINGE.fs + ' diffuseColor.rgb/=1.+1.4*max(0.,dot(diffuseColor.rgb,vec3(.3,.59,.11))-.25);' : ''), // le blanc ne brûle pas sous la lampe
  es: `{float fr=1.-abs(dot(normal,normalize(vViewPosition)));totalEmissiveRadiance+=vec3(${c})*(smoothstep(.10,.0,dn-dis)*step(.001,dis)*5.+glo*(fr*fr*1.9+.02+.55*min(.5,dot(diffuseColor.rgb,vec3(.333)))));totalEmissiveRadiance+=diffuseColor.rgb*amb*fr*fr*fr*mix(.5,2.2,smoothstep(2.5,9.,length(vViewPosition)));}` }); // de loin, un liseré les détache de la nuit ; de près, non
function mat(m, u, c, hair) {
  const x = new THREE.MeshStandardMaterial(hair ? { map: m.hairT, color: new THREE.Color(...m.hair.c), roughness: .55, alphaTest: .42, side: THREE.DoubleSide } : { map: m.map, normalMap: m.nor, roughness: 1 }); x.userData = { amb: u.amb }; patch(x, 'D', FX(c, hair ? null : etoffes.get('manche_drap'))); const o = x.onBeforeCompile; x.onBeforeCompile = s => { s.uniforms.dis = u.dis; s.uniforms.glo = u.glo; o(s); }; return x;
}

/* objet sans squelette (mains, lanterne…) ; only : ne montre qu'un des groupes de matière */
export function fixe(name, o = {}) { const m = model(name), pick = (v, k, d) => Array.isArray(v) ? v[k] : v ?? d; const M = m.g.map((_, k) => { if (o.only !== undefined && o.only !== k) { const v = new THREE.MeshBasicMaterial(); v.visible = false; return v; } const x = new THREE.MeshStandardMaterial({ map: m.map, normalMap: m.nor, roughness: pick(o.rough, k, 1), metalness: pick(o.metal, k, 0), color: new THREE.Color(...(o.tint && o.tint[k] || [1, 1, 1])) }); x.userData = { amb: o.amb }; x.fixe = 1; patch(x, 'D', { hand: o.hand, env: o.env, lit: o.hand ? undefined : '1.6', met: m.met }); return x; }); return new THREE.Mesh(m.geo, M.length > 1 ? M : M[0]); }

/* la manche d'un poing (groupe k du modèle), détachée pour que l'étoffe s'y enroule : x fait le tour, y va du poignet au coude */
function enroule(m, k = 1) {
  if (m.roule) return m.roule; const [a, c] = m.g[k], I = m.geo.index.array, A = m.geo.attributes, g = new THREE.BufferGeometry(), S = I.subarray(a, a + c), v = new THREE.Vector3(), C = new THREE.Vector3(), X = new THREE.Vector3(1, .3, .6), P = i => v.fromBufferAttribute(A.position, i);
  for (const i of S) C.addScaledVector(P(i), 1 / c); for (let q = 0; q < 40; q++) { const n = new THREE.Vector3(); for (const i of S) { P(i).sub(C); n.addScaledVector(v, v.dot(X)); } X.copy(n.normalize()); } if (X.dot(C) < 0) X.negate();
  const U = new THREE.Vector3(0, 1, 0).cross(X).normalize(), W = new THREE.Vector3().crossVectors(X, U), det = new Float32Array(c * 2); let s0 = 1e9; for (const i of S) s0 = min(s0, P(i).sub(C).dot(X));
  for (let j = 0; j < c; j++) { P(S[j]).sub(C); let t = atan2(v.dot(W), v.dot(U)) / TAU; if (j % 3) { const r = det[(j - j % 3) * 2]; t -= Math.round(t - r); } det[j * 2] = t; det[j * 2 + 1] = (v.dot(X) - s0) / .33; }
  for (const n of ['position', 'normal', 'uv']) { const q = A[n], z = q.itemSize, o = new Float32Array(c * z); for (let j = 0; j < c; j++) for (let e = 0; e < z; e++) o[j * z + e] = q.normalized ? q.array[S[j] * z + e] / 65535 : q.array[S[j] * z + e]; g.setAttribute(n, new THREE.BufferAttribute(o, z)); } g.setAttribute('aDet', new THREE.BufferAttribute(det, 2)); return m.roule = affine(affine(g));
}
/* coupe chaque triangle en quatre, le milieu des côtés poussé vers l'arrondi que donnent les normales : plus d'angles sur la silhouette */
function affine(g) {
  const N = Object.keys(g.attributes), n = g.attributes.position.count, o = new THREE.BufferGeometry(), p = g.attributes.position.array, q = g.attributes.normal.array, mil = (a, b, e) => { let ka = 0, kb = 0; for (let c = 0; c < 3; c++) { const d = (p[b * 3 + c] - p[a * 3 + c]) / 2; ka += d * q[a * 3 + c]; kb -= d * q[b * 3 + c]; } return (p[a * 3 + e] + p[b * 3 + e]) / 2 - .375 * (ka * q[a * 3 + e] + kb * q[b * 3 + e]); };
  for (const k of N) { const A = g.attributes[k], z = A.itemSize, u = A.array, w = new Float32Array(n * 4 * z); let i = 0; for (let t = 0; t < n; t += 3) { const S = [0, 1, 2].map(j => Array.from(u.subarray((t + j) * z, (t + j + 1) * z))), M = [[0, 1], [1, 2], [2, 0]].map(([a, b]) => { if (k === 'position') return [0, 1, 2].map(e => mil(t + a, t + b, e)); const r = S[a].map((v, e) => (v + S[b][e]) / 2); if (k === 'normal') { const l = Math.hypot(...r) || 1; return r.map(v => v / l); } return r; }); for (const v of [S[0], M[0], M[2], M[0], S[1], M[1], M[2], M[1], S[2], M[0], M[1], M[2]]) { w.set(v, i); i += z; } } o.setAttribute(k, new THREE.BufferAttribute(w, z)); }
  return o;
}
export function manche(name, etoffe, o = {}) {
  const m = model(name), t = etoffes.get('manche_' + etoffe), mat = etoffe !== 'cire', x = new THREE.MeshStandardMaterial({ map: m.map, normalMap: m.nor, roughness: mat ? 1 : .44, color: new THREE.Color(...o.tint) }); x.userData = { amb: o.amb }; x.fixe = 1;
  patch(x, 'D', { hand: 1, env: mat ? 12 : 13, un: t && { tDet: { value: t } }, vh: 'attribute vec2 aDet; varying vec2 vDet;', vs: 'vDet=aDet;', fh: 'varying vec2 vDet; uniform sampler2D tDet;', fs: t && 'vec3 det=texture2D(tDet,vDet).rgb; diffuseColor.rgb*=det.b*1.75;', nfa: t && ` normal=normalize(getTangentFrame(-vViewPosition,normal,vDet)*vec3((det.xy*2.-1.)*${mat ? '1.' : '.9'},1.));`, es: mat ? '{float fr=1.-abs(dot(normal,normalize(vViewPosition)));totalEmissiveRadiance+=diffuseColor.rgb*amb*fr*fr*fr*1.5;}' : '{vec3 v=normalize(vViewPosition),h=normalize(v+normalize(vec3(-.75,-.28,.42))),g=normalize(v+normalize(vec3(.15,.95,.10)));float a=max(0.,dot(normal,h)),fr=pow(max(0.,1.-abs(dot(normal,v))),4.);totalEmissiveRadiance+=vec3(1.,.74,.44)*(pow(a,130.)*.24+pow(a,20.)*.016)*flick+vec3(.75,.88,1.)*min(vec3(.10),(pow(max(0.,dot(normal,g)),110.)*.24+fr*.04)*(amb+.01));}' });
  return new THREE.Mesh(enroule(m), x);
}

/* ---- objets en plusieurs exemplaires, dessinés d'un seul trait. vie : [balancement au bout du fil, tête qui se tourne lentement vers les joueurs] */
export const regards = [{ value: new THREE.Vector3(0, 1.5, 0) }, { value: new THREE.Vector3(0, 1.5, 0) }];
const TOURNE = 'vec2 tr2(vec2 p,float a){float c=cos(a),s=sin(a);return vec2(c*p.x+s*p.y,c*p.y-s*p.x);}', BALANCE = '{float t=uT*.6+aVie.x*40.;transformed.xz=tr2(transformed.xz,sin(t*.37+1.)*aVie.y*2.2);transformed.xz+=vec2(sin(t),sin(t*.77+2.))*aVie.y*transformed.y;}';
const DE_COTE = 'vBk*=sqrt(max(.03,1.+dot(normalize(mat3(instanceMatrix)*objectNormal),aDir)));';
const REGARD = '{vec3 p=(modelMatrix*instanceMatrix*vec4(uCou,1.)).xyz,d=((aVie.x<.5?uV0:uV1)-p)*mat3(instanceMatrix);float y=atan(d.x,d.z),k=smoothstep(2.7,1.8,abs(y))*aVie.z*aTete;tY=clamp(y,-1.05,1.05)*k;tX=clamp(atan(-d.y,length(d.xz)),-.4,.4)*k;}objectNormal.yz=tr2(objectNormal.yz,-tX);objectNormal.xz=tr2(objectNormal.xz,tY);';
/* lumière reçue par un objet posé : moyenne des six mesures du calcul, et le côté d'où elle vient */
const recue = (a, i) => { const F = [0, 1, 2, 3, 4, 5].map(k => [0, 1, 2].map(c => (a[i * 18 + k * 3 + c] / 255) ** 2)), L = F.map(v => v[0] * .3 + v[1] * .59 + v[2] * .11), m = max(1e-6, L.reduce((s, v) => s + v, 0) / 6), d = [0, 2, 4].map(k => (L[k] - L[k + 1]) / (2 * m)), n = max(1, Math.hypot(...d) / .92); return [[0, 1, 2].map(c => sqrt(F.reduce((s, v) => s + v[c], 0) / 6)), d.map(v => v / n)]; };
export function groupes(L, mes) {
  L.forEach((q, i) => q.i = i);
  const T = new Map(); for (const q of L) { if (!has(q.nom)) { console.warn('modèle absent', q.nom); continue; } if (!T.has(q.nom)) T.set(q.nom, []); T.get(q.nom).push(q); }
  return [...T].map(([nom, l]) => {
    const m = model(nom), n = l.length, g = new THREE.BufferGeometry(), bk = new Float32Array(n * 3), vie = new Float32Array(n * 3), dir = new Float32Array(n * 3), c = new THREE.Color(), X = new THREE.Matrix4(), tete = !!m.cou, bouge = l.some(q => q.vie);
    g.setIndex(m.geo.index); for (const k in m.geo.attributes) g.setAttribute(k, m.geo.attributes[k]); g.boundingSphere = m.geo.boundingSphere;
    const x = new THREE.MeshStandardMaterial({ map: m.map, normalMap: m.nor, roughness: 1 }); x.fixe = 1;
    patch(x, 'V', { env: 16, lit: '1.6', sp: m.bois ? '.4' : '.8', met: m.met && .55, ...(bouge ? { un: tete ? { uCou: { value: new THREE.Vector3(...m.cou) }, uV0: regards[0], uV1: regards[1] } : {}, vh: 'attribute vec3 aVie,aDir;' + (tete ? 'attribute float aTete;uniform vec3 uCou,uV0,uV1;float tX,tY;' : '') + (m.bois ? 'attribute float aBois;' : '') + TOURNE, vn: tete ? REGARD : '', vs: (m.bois ? 'vColor=mix(vColor,vec3(1.),aBois);' : '') + (tete ? 'transformed-=uCou;transformed.yz=tr2(transformed.yz,-tX);transformed.xz=tr2(transformed.xz,tY);transformed+=uCou;' : '') + BALANCE + DE_COTE } : { vh: 'attribute vec3 aDir;', vs: DE_COTE }) });
    const M = new THREE.InstancedMesh(g, x, n), K = uni.lmK.value || 1;
    l.forEach((q, i) => { const a = q.M; X.set(a[0], a[1], a[2], a[3], a[4], a[5], a[6], a[7], a[8], a[9], a[10], a[11], 0, 0, 0, 1); M.setMatrixAt(i, X); M.setColorAt(i, c.setRGB(...(q.c || [1, 1, 1]))); if (mes) { const [m, d] = recue(mes, q.i); bk.set(m, i * 3); dir.set(d, i * 3); } else { ambAt(a[3], a[11], c); bk.set([c.r, c.g, c.b].map(v => sqrt(max(0, v) / K)), i * 3); } const h = sin(a[3] * 12.9898 + a[11] * 78.233) * 43758.5453; vie.set([h - Math.floor(h), ...(q.vie || [0, 0])], i * 3); });
    g.setAttribute('aBk', new THREE.InstancedBufferAttribute(bk, 3)); g.setAttribute('aDir', new THREE.InstancedBufferAttribute(dir, 3)); if (bouge) g.setAttribute('aVie', new THREE.InstancedBufferAttribute(vie, 3)); M.castShadow = l.some(q => q.ombre !== 0); M.receiveShadow = true; M.computeBoundingSphere(); return M;
  });
}

/* ---- squelette */
const NAMES = 'pelvis sp1 sp2 sp3 neck head clL arL foL haL clR arR foR haR thL caL ftL thR caR ftR skFL skFR skBL skBR'.split(' '), PAR = [-1, 0, 1, 2, 3, 4, 3, 6, 7, 8, 3, 10, 11, 12, 0, 14, 15, 0, 17, 18, 0, 0, 0, 0], CH = { 7: 8, 8: 9, 11: 12, 12: 13, 14: 15, 15: 16, 17: 18, 18: 19 };
export const B = Object.fromEntries(NAMES.map((n, i) => [n, i]));
const v3 = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), qt = () => new THREE.Quaternion(), I = qt(), a1 = v3(), a2 = v3(), a3 = v3(), a4 = v3(), a5 = v3(), q1 = qt(), q2 = qt(), eu = new THREE.Euler(0, 0, 0, 'YXZ');
const FWD = v3(0, 0, -1);
export class Rig {
  constructor(name, o = {}) {
    const m = this.m = model(name), J = m.j.map(p => v3(...p)), th = J[14], tR = J[17], pl = J[0]; J.push(v3(th.x, pl.y, pl.z - .05), v3(tR.x, pl.y, pl.z - .05), v3(th.x, pl.y, pl.z + .05), v3(tR.x, pl.y, pl.z + .05));
    this.J = J; this.g = new THREE.Group(); this.u = { amb: o.amb || { value: new THREE.Color(.1, .1, .1) }, dis: o.dis || { value: 0 }, glo: { value: 0 } }; this.b = NAMES.map(() => new THREE.Bone()); this.off = J.map((p, i) => PAR[i] < 0 ? p.clone() : p.clone().sub(J[PAR[i]])); this.b.forEach((b, i) => { b.position.copy(this.off[i]); if (PAR[i] >= 0) this.b[PAR[i]].add(b); });
    this.P = J.map(p => p.clone()); this.Q = NAMES.map(() => qt()); this.rd = J.map((p, i) => CH[i] ? J[CH[i]].clone().sub(p).normalize() : v3(0, -1, 0)); this.len = J.map((p, i) => PAR[i] < 0 ? 0 : p.distanceTo(J[PAR[i]]));
    const c = (o.glow || [1, .8, .5]).map(v => v.toFixed(2)).join(','), M = [mat(m, this.u, c)]; if (m.g.length > 1) M.push(mat(m, this.u, c, 1)); const s = this.mesh = new THREE.SkinnedMesh(m.geo, M.length > 1 ? M : M[0]); s.add(this.b[0]); s.bind(new THREE.Skeleton(this.b, J.map(p => new THREE.Matrix4().makeTranslation(-p.x, -p.y, -p.z))), new THREE.Matrix4()); s.boundingSphere = new THREE.Sphere(v3(0, m.top * .5, 0), m.top * .95); s.castShadow = s.receiveShadow = true; this.g.add(s);
    this.leg = this.len[15] + this.len[16]; this.arm = this.len[8] + this.len[9]; this.toe = this.leg * .17; this.ph = Math.random(); this.w = 0; this.v = 0; this.hd = [0, 0, 0]; this.sk = [0, 0, 0, 0].map(() => [0, 0]); this.tw = 0; this.L = [v3(), v3()]; this.kn = 0; this.t = Math.random() * 40; this.rel = {}; if (o.head) this.b[5].scale.setScalar(o.head);
  }
  dispose() { [].concat(this.mesh.material).forEach(m => m.dispose()); this.mesh.skeleton.dispose(); }
  /* pose un os : rotation locale, et sa place calculée dans le repère du personnage */
  set(i, q) { const p = PAR[i]; this.b[i].quaternion.copy(q); if (p < 0) { this.Q[i].copy(q); this.P[i].copy(this.b[i].position); } else { this.Q[i].copy(this.Q[p]).multiply(q); this.P[i].copy(this.off[i]).applyQuaternion(this.Q[p]).add(this.P[p]); } }
  rot(i, x, y = 0, z = 0) { this.set(i, q2.setFromEuler(eu.set(x, y, z))); }
  aim(i, dir) { this.set(i, q2.setFromUnitVectors(this.rd[i], a5.copy(dir).applyQuaternion(q1.copy(this.Q[PAR[i]]).invert()))); }
  /* deux os vers un but (jambe, bras) ; pole : côté où plie l'articulation */
  ik(a, T, pole) {
    const b = a + 1, c = a + 2, l1 = this.len[b], l2 = this.len[c], p = PAR[a], A = a1.copy(this.off[a]).applyQuaternion(this.Q[p]).add(this.P[p]), d = a2.copy(T).sub(A); let D = d.length() || 1e-4; d.divideScalar(D); D = min((l1 + l2) * .9985, max(abs(l1 - l2) + .02, D)); const ca = min(1, max(-1, (l1 * l1 + D * D - l2 * l2) / (2 * l1 * D))), n = a3.copy(pole).addScaledVector(d, -pole.dot(d)).normalize(), u = a4.copy(d).multiplyScalar(ca).addScaledVector(n, sqrt(1 - ca * ca)); const kx = A.x + u.x * l1, ky = A.y + u.y * l1, kz = A.z + u.z * l1, ex = A.x + d.x * D, ey = A.y + d.y * D, ez = A.z + d.z * D; this.aim(a, u); this.aim(b, a4.set(ex - kx, ey - ky, ez - kz).normalize());
  }
  /* corps qui marche, attend, se penche. v : vitesse (m/s) ; o : {lean, sway, stiff, crouch, twist, turn} */
  body(dt, v, o = {}) {
    const J = this.J, leg = this.leg, t = this.t += dt, k = min(1, dt * 9); this.v = lerp(this.v, v, k); v = this.v; const go = v + abs(o.turn || 0) * .12; this.w = lerp(this.w, ss(.06, .5, go), k); const w = this.w, run = sat((v - 1.9) / 1.9), D = .62 - .20 * run, cyc = leg * (1.3 + .5 * sat(v / 1.6) + 1.05 * run) * (o.stride || 1), S = min(D * cyc, leg * 1.15) * sat(v / .35); this.ph = ((this.ph + (o.dir || 1) * go * dt / cyc) % 1 + 1) % 1; const ph = this.ph, c1 = cos(TAU * ph), st = o.stiff || 0, sway = (o.sway ?? .016) * w, br = sin(t * 1.55), id = 1 - w;
    const drop = leg * (1 - sqrt(max(.3, 1 - (S * .5 / leg) ** 2))) * .72 + leg * .012, cr = o.crouch || 0, py = J[0].y - drop * w - cr * leg + drop * .32 * w * cos(2 * TAU * (ph - D / 2)) + .0025 * br + (o.lift || 0), px = J[0].x - sway * cos(TAU * (ph - D / 2)) + id * .012 * sin(t * .47) * (1 - st), pz = J[0].z + id * .006 * sin(t * .33) + (o.back || 0); this.b[0].position.set(px, py, pz);
    const yaw = -.13 * c1 * w * (1 - st * .6), lean = (o.lean || 0) + .05 * sat(v / 2) + .10 * run; this.rot(0, -lean * .35, yaw, .035 * cos(TAU * (ph - D / 2)) * w * (1 - st)); const tw = -yaw * 1.75 + (o.twist || 0); this.rot(1, -lean * .3 - .004 * br, tw * .3, (o.tilt || 0) * .3); this.rot(2, -lean * .2 - .008 * br, tw * .35, (o.tilt || 0) * .3); this.rot(3, -lean * .15 - .010 * br, tw * .35, (o.tilt || 0) * .3);
    for (let e = 0; e < 2; e++) { // jambes : pied posé qui recule avec le sol, puis levé
      const p = (ph + e * .5) % 1, i = 14 + e * 3, R = J[i + 2]; let z, y = 0, pt; if (p < D) { const u = p / D; z = -S * (.5 - u); const h = ss(.55, 1, u); pt = .30 * (1 - ss(0, .22, u)) - .62 * h; y = this.toe * sin(.62 * h); } else { const u = (p - D) / (1 - D), m = S * (1 - D) / D, u2 = u * u, u3 = u2 * u; z = (2 * u3 - 3 * u2 + 1) * S * .5 + (u3 - 2 * u2 + u) * m - (-2 * u3 + 3 * u2) * S * .5 + (u3 - u2) * m; pt = lerp(-.62, .30, ss(.1, .85, u)); y = this.toe * sin(.62) * (1 - ss(0, .5, u)) + leg * (.085 + .11 * run + (o.high || 0)) * sin(PI * u) ** 1.2; } const F = this.L[e].set(R.x * (o.narrow || 1) - cr * .0, R.y + y * w, R.z + z * w + (o.feet ? o.feet[e] : 0)); pt *= w * (.35 + .65 * sat(v)); this.ik(i, F, a5.set((e ? 1 : -1) * .10, 0, -1).clone()); q1.copy(this.Q[i + 1]).invert(); this.set(i + 2, q2.setFromEuler(eu.set(pt, 0, 0)).premultiply(q1)); }
    // pans de la jupe : poussés par les cuisses, avec un temps de retard
    if (this.m.skirt) for (let k2 = 0; k2 < 4; k2++) { const back = k2 > 1, th = this.b[k2 % 2 ? 17 : 14].quaternion, a = 2 * Math.asin(max(-1, min(1, th.x))), g = back ? min(0, a) * .92 - .05 * sat(v) : max(0, a) * .95, s = this.sk[k2]; s[1] += ((g - s[0]) * 190 - s[1] * 17) * min(.02, dt); s[0] += s[1] * min(.02, dt); if (dt > .02) { s[1] += ((g - s[0]) * 190 - s[1] * 17) * min(.02, dt - .02); s[0] += s[1] * min(.02, dt - .02); } const x = back ? min(s[0], a > -1 ? g * .6 : 0) : max(s[0], g * .85); this.rot(20 + k2, x + .012 * sin(t * 1.1 + k2 * 1.7), 0, (k2 % 2 ? 1 : -1) * .02 * abs(x)); }
  }
  /* bras qui se balancent, coudes un peu pliés */
  swing(e, amp = .42, flex = .12, out = .0, dt = 0) { const s = (e ? 1 : -1) * cos(TAU * this.ph) * this.w * amp * (.45 + .55 * sat(this.v / 1.6)), i = e ? 10 : 6; this.rot(i, 0, 0, 0); this.rot(i + 1, s + .015 * sin(this.t * 1.3 + e), 0, (e ? 1 : -1) * out); this.rot(i + 2, flex + max(0, s) * .55 + this.w * sat(this.v / 3) * .7, 0, 0); this.rot(i + 3, 0, 0, 0); }
  /* main menée vers un point (repère du personnage) ; k : mélange avec la pose courante */
  hand(e, T, k = 1, pole) { const i = e ? 11 : 7; if (k < .002) return; const A = a1.copy(this.P[i + 2]), G = this.rel[e] = this.rel[e] || v3(); G.copy(A).lerp(T, k); this.ik(i, G.clone(), pole || (e ? PR : PLf)); }
  wrist(e, x, y = 0, z = 0) { this.rot(e ? 13 : 9, x, y, z); }
  /* tête : suit un point (repère du personnage), avec limites ; roll : tête penchée */
  look(T, dt, o = {}) { const h = this.P[5], dx = T ? T.x - h.x : 0, dy = T ? T.y - h.y : 0, dz = T ? T.z - h.z : -1, y = max(-1.1, min(1.1, atan2(-dx, -dz))), x = max(-.6, min(.55, atan2(dy, sqrt(dx * dx + dz * dz)))), k = min(1, dt * (o.speed || 4)), H = this.hd; H[0] = lerp(H[0], x * (o.k ?? 1) + (o.pitch || 0), k); H[1] = lerp(H[1], y * (o.k ?? 1), k); H[2] = lerp(H[2], o.roll || 0, min(1, dt * (o.rs || 3))); q1.copy(this.Q[3]).invert(); q2.setFromEuler(eu.set(H[0] * .42, H[1] * .42, H[2] * .4)).premultiply(q1); this.set(4, q2.clone()); q1.copy(this.Q[4]).invert(); q2.setFromEuler(eu.set(H[0], H[1], H[2])).premultiply(q1); this.set(5, q2.clone()); }
  /* point du monde → repère du personnage */
  local(x, y, z, out) { return this.g.worldToLocal(out.set(x, y, z)); }
}
const PLf = v3(-.45, -.8, .45), PR = v3(.45, -.8, .45);
export { v3, qt, FWD, TAU };
