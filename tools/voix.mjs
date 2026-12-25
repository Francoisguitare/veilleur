/* Voix des deux personnages : enregistre les répliques qui manquent (js/dit.js les énumère) et range tout en paquets snd/v_*.bin.
   node tools/voix.mjs            dit seulement ce qui manque et combien de caractères
   node tools/voix.mjs --fait     enregistre (ELEVEN_API_KEY), puis écrit les paquets. ffmpeg nécessaire.
   node tools/voix.mjs --liste    toutes les répliques : [paquet, clé, texte dit]
   node tools/voix.mjs --prises   le contenu de chaque prise à venir
   options : aN, aN-M ou c (seulement ces paquets) ; --sortie=dossier (garde les prises) ; --refaire=clé,clé… ; --max=crédits
   (derrière un proxy : NODE_USE_ENV_PROXY=1)
   Une scène est jouée d'une traite par les deux voix, qui se répondent vraiment, puis découpée réplique par réplique.
   Ce qui est déjà enregistré est repris dans les paquets existants : changer un texte ne refait que ce texte. */
import fs from 'fs'; import os from 'os'; import path from 'path'; import { execFile } from 'child_process'; import { promisify } from 'util'; import { fileURLToPath } from 'url';
import { ADV } from '../js/levels.js'; import { tout, clef } from '../js/dit.js';
const run = promisify(execFile), root = path.join(path.dirname(fileURLToPath(import.meta.url)), '..'), snd = path.join(root, 'snd'), A = process.argv.slice(2), only = A.filter(a => !a.startsWith('--')), opt = k => (A.find(a => a.startsWith(`--${k}=`)) || '').slice(k.length + 3), GO = A.includes('--fait'), DUMP = opt('sortie');
const VOIX = [process.env.VOIX0 || 'r77acJhQ7tAysM3mQTBA', process.env.VOIX1 || 'stYaAhI2xTaJ48ozXkGt'], MODELE = 'eleven_v4', LONG = 1300; // une voix par personnage ; longueur d'une prise, en caractères

/* ce qui s'écrit → ce qui se dit. Les indications de jeu, entre crochets, restent : la voix les joue sans les lire */
const U = 'zéro un deux trois quatre cinq six sept huit neuf dix onze douze treize quatorze quinze seize dix-sept dix-huit dix-neuf'.split(' '), D = ['', '', 'vingt', 'trente', 'quarante', 'cinquante', 'soixante'];
export function mots(n) { if (n < 20) return U[n]; if (n < 70) { const d = D[n / 10 | 0], u = n % 10; return u ? u === 1 ? d + ' et un' : d + '-' + U[u] : d; } if (n < 80) return n === 71 ? 'soixante et onze' : 'soixante-' + U[n - 60]; if (n < 100) return n === 80 ? 'quatre-vingts' : 'quatre-vingt-' + U[n - 80]; if (n < 1000) { const c = n / 100 | 0, r = n % 100; return (c > 1 ? U[c] + ' cent' : 'cent') + (r ? ' ' + mots(r) : c > 1 ? 's' : ''); } const m = n / 1000 | 0, r = n % 1000; return (m > 1 ? mots(m) + ' ' : '') + 'mille' + (r ? ' ' + mots(r) : ''); }
export const oral = t => t.replace(/<[^>]+>/g, '').replace(/\bMme\b/g, 'Madame').replace(/\bM\. (?=[A-Z])/g, 'Monsieur ').replace(/\bn°\s*/g, 'numéro ').replace(/(\d+)\s*h\s*0?(\d+)/g, (_, h, m) => `${mots(+h)} heures ${mots(+m)}`).replace(/\b1er\b/g, 'premier').replace(/\d+/g, n => mots(+n)).replace(/[“”"]/g, '').replace(/[ \u00a0\u202f]+/g, ' ').replace(/ ([.,])/g, '$1').replace(/ ?\n+ ?/g, '\n').trim().replace(/(^|[.!?] |\n|\] )([a-zà-ÿ])/g, (_, a, b) => a + b.toUpperCase());
/* un chuchotement reste plus bas qu'une voix, un appel plus haut */
const niveau = t => { const m = (/^\[([^\]]+)\]/.exec(t) || ['', ''])[1]; return /whisper|audible/.test(m) ? -24 : /hushed|softly|quietly|low voice/.test(m) ? -22 : /yell|shout|calling|urgent/.test(m) ? -19.5 : -20.5; };

/* une prise : L = [[voix, texte], …] → un mp3 par réplique, dans l'ordre (null : muette). La prise entière reste dans le dossier : la redécouper ne coûte presque rien */
const cle = ([w, t]) => w + clef(t), dit = t => oral(t).replace(/\[[^\]]*\]\s*/g, '').replace(/\s+/g, ' ').trim(), attend = ms => new Promise(r => setTimeout(r, ms));
export const nom = (L, seed) => 'prise_' + clef(L.map(l => l.join(' ')).join('|')) + '_' + seed;
async function appel(chemin, o) { for (let e = 0; ; e++) { let r; try { r = await fetch('https://api.elevenlabs.io/v1/' + chemin, { method: 'POST', ...o, headers: { 'xi-api-key': process.env.ELEVEN_API_KEY || 'x', ...o.headers } }); } catch (x) { if (e > 4) throw x; } if (r && r.ok) return r; if (r && r.status !== 429 && r.status < 500 || e > 4) throw Error(r.status + ' ' + (await r.text()).slice(0, 200)); await attend(2000 * (e + 1)); } }
/* où commence et finit chaque réplique : le texte est calé sur le son (les repères donnés avec la prise glissent quand les répliques sont courtes) */
async function caler(L, src) { const T = L.map(l => dit(l[1])), f = new FormData(); f.append('file', new Blob([fs.readFileSync(src)]), 'prise.mp3'); f.append('text', T.join(' ')); const r = await appel('forced-alignment', { body: f }), C = (await r.json()).characters; if (C.length !== T.join(' ').length) throw Error('calage : texte différent'); let o = 0; return [T.map(t => { const s = [C[o].start, C[o + t.length - 1].end]; o += t.length + 1; return s; }), +(r.headers.get('character-cost') || 0)]; }
export async function jouer(L, dir, seed = 7) {
  const base = path.join(dir, nom(L, seed)), src = base + '.mp3', fiche = base + '.json', pcm = base + '.raw'; let cout = 0, seg;
  if (!fs.existsSync(src)) { const r = await appel('text-to-dialogue/with-timestamps?output_format=mp3_44100_128', { headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ inputs: L.map(([w, t]) => ({ voice_id: VOIX[w], text: oral(t) })), model_id: MODELE, language_code: 'fr', settings: { stability: .45, similarity: .75 }, seed }) }); cout += +(r.headers.get('character-cost') || 0); fs.writeFileSync(src, Buffer.from((await r.json()).audio_base64, 'base64')); }
  if (fs.existsSync(fiche)) seg = JSON.parse(fs.readFileSync(fiche)); else { const [s, c] = await caler(L, src); seg = s; cout += c; fs.writeFileSync(fiche, JSON.stringify(seg)); }
  await run('ffmpeg', ['-nostdin', '-loglevel', 'error', '-y', '-i', src, '-ac', '1', '-ar', '44100', '-f', 's16le', pcm]); const b = fs.readFileSync(pcm), S = new Int16Array(b.buffer, b.byteOffset, b.length >> 1), R = 44100, H = 220, W = 882; fs.rmSync(pcm);
  const db = i => { let e = 0; for (let k = 0; k < W; k += 2) { const v = S[i + k] || 0; e += v * v; } return 10 * Math.log10(e / (W / 2) + 1); }, bruit = /^\[(laughs|sighs|gasps|sniffs|nervous laugh|breathless|out of breath)/; let voix = 0, nv = 0; for (let i = 0; i + W < S.length; i += W) { const d = db(i); if (d > 45) { voix += d; nv++; } } voix /= nv || 1;
  // entre deux répliques, on coupe dans le silence ; un rire ou un soupir qui ouvre la suivante reste avec elle
  const couper = (a, z, tot) => { const i0 = Math.max(0, (a - .05) * R | 0), i1 = Math.min(S.length - W, (z + .05) * R | 0); let q = 1e9, at = (a + z) / 2 * R; for (let i = i0; i <= i1; i += H) { const d = Math.max(db(i), 20); if (tot && d < voix - 38 && i > a * R) return (i + W) / R; const c = d + Math.abs(i + W / 2 - (a + z) / 2 * R) / R * 6; if (c < q) { q = c; at = i + W / 2; } } return at / R; };
  const cut = [Math.max(0, seg[0][0] - (bruit.test(L[0][1]) ? 9 : .25))]; for (let i = 1; i < L.length; i++) { const a = seg[i - 1][1], z = seg[i][0]; cut.push(couper(Math.min(a, z), Math.max(a, z), bruit.test(L[i][1]))); } cut.push(Math.min(S.length / R, seg.at(-1)[1] + .6)); const out = [];
  for (let i = 0; i < L.length; i++) {
    const wav = `${base}_${i}.wav`, f = `${base}_${i}.mp3`, sil = 'silenceremove=start_periods=1:start_threshold=-50dB:start_silence=0.04,areverse,silenceremove=start_periods=1:start_threshold=-50dB:start_silence=0.12,areverse';
    await run('ffmpeg', ['-nostdin', '-loglevel', 'error', '-y', '-ss', cut[i].toFixed(3), '-t', Math.max(.05, cut[i + 1] - cut[i]).toFixed(3), '-i', src, '-af', sil + ',highpass=f=70', '-ac', '1', '-ar', '44100', wav]); const { stderr } = await run('ffmpeg', ['-nostdin', '-hide_banner', '-i', wav, '-af', 'volumedetect', '-f', 'null', '-']), moy = +(/mean_volume: (-?[\d.]+)/.exec(stderr) || [0, -90])[1]; if (moy < -60) { console.log('!! muette :', L[i][1].slice(0, 60)); out.push(null); fs.rmSync(wav); continue; }
    await run('ffmpeg', ['-nostdin', '-loglevel', 'error', '-y', '-i', wav, '-af', `volume=${(niveau(L[i][1]) - moy).toFixed(1)}dB,alimiter=limit=.84:level=0,afade=t=in:d=0.012`, '-ac', '1', '-ar', '32000', '-b:a', '56k', '-map_metadata', '-1', '-write_xing', '0', '-id3v2_version', '0', f]); out.push(fs.readFileSync(f)); fs.rmSync(wav); fs.rmSync(f);
  }
  return { cout, out };
}
/* des scènes entières, dans l'ordre de l'histoire ; deja(clé) : réplique à laisser de côté */
export function grouper(P, only, deja) {
  const prises = [], vu = new Set(), long = L => L.reduce((s, l) => s + oral(l[1]).length, 0);
  for (const p in P) { if (only.length && !only.includes(p)) continue; let g = []; for (const s of P[p]) { const L = s.filter(l => { const k = cle(l); if (vu.has(k) || deja(k)) return 0; vu.add(k); return 1; }); if (!L.length) continue; if (g.length && long(g) + long(L) > LONG) { prises.push(g); g = []; } for (const l of L) { if (g.length && long(g) + oral(l[1]).length > LONG + 400) { prises.push(g); g = []; } g.push(l); } } if (g.length) prises.push(g); }
  return prises;
}
export const lire = f => { const b = fs.readFileSync(f), l = b.readUInt32LE(0), ix = JSON.parse(b.subarray(4, 4 + l)); return Object.entries(ix).map(([k, [o, n]]) => [k, b.subarray(4 + l + o, 4 + l + o + n)]); };
if (A.includes('--liste')) { const P = tout(ADV); console.log(JSON.stringify(Object.keys(P).flatMap(p => P[p].flat().map(l => [p, cle(l), oral(l[1])])))); }
else if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const P = tout(ADV), utile = new Set(Object.values(P).flat(2).map(cle)), have = new Map(), tmp = DUMP || fs.mkdtempSync(path.join(os.tmpdir(), 'voix-')), refaire = new Set(opt('refaire').split(',').filter(Boolean)); fs.mkdirSync(tmp, { recursive: true });
  for (const f of fs.readdirSync(snd)) if (/^v_.*\.bin$/.test(f)) for (const [k, b] of lire(path.join(snd, f))) if (utile.has(k)) have.set(k, b); for (const f of fs.readdirSync(tmp)) if (/^[01][a-z0-9]+\.mp3$/.test(f)) have.set(f.slice(0, -4), fs.readFileSync(path.join(tmp, f)));
  const prises = grouper(P, only, k => have.has(k) && !refaire.has(k)), n = prises.flat().length, m = prises.flat().reduce((s, l) => s + oral(l[1]).length, 0);
  console.log(`${n} répliques à enregistrer en ${prises.length} prises, ${m} caractères (environ ${Math.round(m * .44)} crédits)`);
  if (A.includes('--prises')) console.log(JSON.stringify(prises.map(g => [nom(g, 7), g])));
  if (GO) {
    const L = prises.map((g, i) => [i, g]), max = +opt('max') || 1e9; let cout = 0, ok = 0, ko = 0; await Promise.all([0, 1, 2, 3].map(async () => { while (L.length && cout < max) { const [i, g] = L.shift(), graine = refaire.size ? 100 + Math.random() * 1e6 | 0 : 7; try { const r = await jouer(g, tmp, graine); cout += r.cout; g.forEach((l, q) => { const k = cle(l); if (!r.out[q]) return; have.set(k, r.out[q]); fs.writeFileSync(path.join(tmp, k + '.mp3'), r.out[q]); }); console.log(`prise ${i} : ${g.length} répliques, ${++ok}/${prises.length}, ${cout} crédits`); } catch (x) { ko++; console.log('!!', x.message, '|', g[0][1].slice(0, 60)); } } })); console.log(`fini : ${ok} prises, ${ko} ratées, ${cout} crédits`);
    const manque = []; for (const p in P) { const ix = {}, B = []; let o = 0; for (const l of P[p].flat()) { const k = cle(l), b = have.get(k); if (!b) { manque.push(k); continue; } if (ix[k]) continue; ix[k] = [o, b.length]; B.push(b); o += b.length; } if (!B.length || only.length && !only.includes(p)) continue; const h = Buffer.from(JSON.stringify(ix)), l = Buffer.alloc(4); l.writeUInt32LE(h.length); fs.writeFileSync(path.join(snd, `v_${p}.bin`), Buffer.concat([l, h, ...B])); }
    console.log('paquets écrits,', manque.length, 'répliques manquantes');
  }
}
