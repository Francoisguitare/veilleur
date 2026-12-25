/* Voix du narrateur : enregistre les phrases qui manquent (js/dit.js les énumère) et range tout en paquets snd/v_*.bin.
   node tools/voix.mjs            dit seulement ce qui manque et combien de caractères
   node tools/voix.mjs --fait     enregistre (ELEVEN_API_KEY), puis écrit les paquets. ffmpeg nécessaire.
   (derrière un proxy : NODE_USE_ENV_PROXY=1)
   Les phrases déjà enregistrées sont reprises dans les paquets existants : changer un texte ne refait que ce texte. */
import fs from 'fs'; import os from 'os'; import path from 'path'; import { execFile } from 'child_process'; import { promisify } from 'util'; import { fileURLToPath } from 'url';
import { ADV } from '../js/levels.js'; import { tout, clef, net } from '../js/dit.js';
const run = promisify(execFile), root = path.join(path.dirname(fileURLToPath(import.meta.url)), '..'), snd = path.join(root, 'snd'), A = process.argv.slice(2), only = A.filter(a => !a.startsWith('--')), GO = A.includes('--fait'), DUMP = (A.find(a => a.startsWith('--sortie=')) || '').slice(9);
const VOICE = process.env.VOIX || 'EXAVITQu4vr4xnSDxMaL', MODEL = 'eleven_multilingual_v2';

/* ce qui s'écrit → ce qui se dit */
const U = 'zéro un deux trois quatre cinq six sept huit neuf dix onze douze treize quatorze quinze seize dix-sept dix-huit dix-neuf'.split(' '), D = ['', '', 'vingt', 'trente', 'quarante', 'cinquante', 'soixante'];
export function mots(n) { if (n < 20) return U[n]; if (n < 70) { const d = D[n / 10 | 0], u = n % 10; return u ? u === 1 ? d + ' et un' : d + '-' + U[u] : d; } if (n < 80) return n === 71 ? 'soixante et onze' : 'soixante-' + U[n - 60]; if (n < 100) return n === 80 ? 'quatre-vingts' : 'quatre-vingt-' + U[n - 80]; if (n < 1000) { const c = n / 100 | 0, r = n % 100; return (c > 1 ? U[c] + ' cent' : 'cent') + (r ? ' ' + mots(r) : c > 1 ? 's' : ''); } const m = n / 1000 | 0, r = n % 1000; return (m > 1 ? mots(m) + ' ' : '') + 'mille' + (r ? ' ' + mots(r) : ''); }
const cap = s => s.charAt(0).toUpperCase() + s.slice(1), ROM = { I: 1, II: 2, III: 3, IV: 4, V: 5 };
const DE = { Treuil: 'du treuil', Pompe: 'de la pompe', Sirène: 'de la sirène', Cage: 'de la cage', Rideau: 'du rideau', Lune: 'de la lune', Orage: 'de l’orage', Rampe: 'de la rampe' }; // étiquettes trop sèches pour l'oreille
const MOT = { a: 'aube', b: 'bougie', c: 'cloche', d: 'dortoir', e: 'étoile', f: 'fenêtre', g: 'grille', h: 'horloge', j: 'jardin', k: 'képi', m: 'maison', n: 'nuit', p: 'porte', q: 'Québec', r: 'rideau', s: 'silence', t: 'théâtre', u: 'usine', v: 'veilleur', w: 'wagon', x: 'xylophone', y: 'yaourt', z: 'zèbre' };
const plein = t => { let m; if (m = /^Signe ([a-z])$/.exec(t)) return `${{ w: 'Double vé', y: 'I grec' }[m[1]] || m[1].toUpperCase()}, comme ${MOT[m[1]]}.`; if (m = /^Signe (.+)$/.exec(t)) return `Le chiffre ${m[1]}.`; if (m = /^Tirer (Rideau|Lune|Orage|Rampe)$/.exec(t)) return `Tirer la corde ${DE[m[1]]}.`; if (m = /^Tirer ([A-ZÉ][a-zéè]+)$/.exec(t)) return `Tirer la sonnette de ${m[1]}.`; if (m = /^Sonner (\S+)$/.exec(t)) return `Sonner la cloche de ${m[1].toLowerCase()}.`; if (m = /^Basculer (Treuil|Pompe|Sirène|Cage)$/.exec(t)) return `Basculer l’interrupteur ${DE[m[1]]}.`; if (t === 'Fanal éteint' || t === 'Lanterne éteinte') return t === 'Fanal éteint' ? 'Le fanal est éteint.' : 'La lanterne est éteinte.'; if (t === 'Cloche muette') return 'La cloche est muette.'; return /[.!?…:»]$/.test(t) ? t : t + '.'; };
export const oral = t => plein(cap(t.replace(/<[^>]+>/g, '').replace(/\bMme\b/g, 'Madame').replace(/\bM\. (?=[A-Z])/g, 'Monsieur ').replace(/\bn°\s*/g, 'numéro ').replace(/(\d+)\s*h\s*0?(\d+)/g, (_, h, m) => `${mots(+h)} heures ${mots(+m)}`).replace(/(disjoncteur|[Tt]ableau) (I{1,3}|IV|V)\b/g, (_, m, r) => m + ' ' + mots(ROM[r])).replace(/\d+/g, n => mots(+n)).replace(/[«»“”"]/g, '').replace(/[ \u00a0\u202f]+/g, ' ').replace(/ ([.,])/g, '$1').replace(/\n+/g, '\n').trim()));

/* previous_text (gratuit) : quelques mots français juste avant, sinon une phrase courte part parfois dans une autre langue */
export async function dire(t, f, o = {}) {
  const r = await fetch(`https://api.elevenlabs.io/v1/text-to-speech/${VOICE}?output_format=mp3_44100_128`, { method: 'POST', headers: { 'xi-api-key': process.env.ELEVEN_API_KEY || 'x', 'Content-Type': 'application/json' }, body: JSON.stringify({ text: t, model_id: MODEL, previous_text: o.avant || 'Écoutez bien. La nuit est tombée, et l’histoire continue.', voice_settings: { stability: o.st || .55, similarity_boost: .8, style: .1, use_speaker_boost: true, speed: .97 } }) });
  if (!r.ok) throw Error(r.status + ' ' + (await r.text()).slice(0, 160)); const raw = f + '.raw.mp3', wav = f + '.wav'; fs.writeFileSync(raw, Buffer.from(await r.arrayBuffer()));
  // silences retirés aux deux bouts, même niveau pour toutes les phrases, puis un petit mp3
  const cut = 'silenceremove=start_periods=1:start_threshold=-46dB:start_silence=0.04,areverse,silenceremove=start_periods=1:start_threshold=-46dB:start_silence=0.10,areverse,highpass=f=70';
  await run('ffmpeg', ['-loglevel', 'error', '-y', '-i', raw, '-af', cut, '-ac', '1', '-ar', '44100', wav]); const { stderr } = await run('ffmpeg', ['-hide_banner', '-i', wav, '-af', 'volumedetect', '-f', 'null', '-']), mean = +/mean_volume: (-?[\d.]+)/.exec(stderr)[1];
  await run('ffmpeg', ['-loglevel', 'error', '-y', '-i', wav, '-af', `volume=${(-20.5 - mean).toFixed(1)}dB,alimiter=limit=.84:level=0`, '-ac', '1', '-ar', '32000', '-b:a', '56k', '-map_metadata', '-1', '-write_xing', '0', '-id3v2_version', '0', f + '.mp3']); fs.rmSync(raw); fs.rmSync(wav); return +(r.headers.get('character-cost') || 0);
}
const lire = f => { const b = fs.readFileSync(f), l = b.readUInt32LE(0), ix = JSON.parse(b.subarray(4, 4 + l)); return Object.entries(ix).map(([k, [o, n]]) => [k, b.subarray(4 + l + o, 4 + l + o + n)]); };
if (A.includes('--liste')) { const P = tout(ADV); console.log(JSON.stringify(Object.keys(P).flatMap(p => P[p].map(t => [p, clef(t), oral(t)])))); }
else if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const P = tout(ADV), have = new Map(), tmp = DUMP || fs.mkdtempSync(path.join(os.tmpdir(), 'voix-')); fs.mkdirSync(tmp, { recursive: true });
  for (const f of fs.readdirSync(snd)) if (/^v_.*\.bin$/.test(f)) for (const [k, b] of lire(path.join(snd, f))) have.set(k, b); for (const f of fs.readdirSync(tmp)) if (/^[a-z0-9]+\.mp3$/.test(f)) have.set(f.slice(0, -4), fs.readFileSync(path.join(tmp, f)));
  const todo = new Map(); for (const p in P) if (!only.length || only.includes(p)) for (const t of P[p]) { const k = clef(t); if (!have.has(k)) todo.set(k, t); } const n = [...todo.values()].reduce((s, t) => s + oral(t).length, 0); console.log(`${todo.size} phrases à enregistrer, ${n} caractères`);
  if (GO) {
    const L = [...todo]; let cost = 0, ok = 0, ko = 0; await Promise.all([0, 1, 2, 3].map(async () => { while (L.length) { const [k, t] = L.shift(); for (let e = 0; ; e++) try { cost += await dire(oral(t), path.join(tmp, k)); have.set(k, fs.readFileSync(path.join(tmp, k + '.mp3'))); if (++ok % 50 === 0) console.log(ok, 'faites,', cost, 'crédits'); break; } catch (x) { if (e > 3) { ko++; console.log('!!', x.message, '|', t.slice(0, 60)); break; } await new Promise(r => setTimeout(r, 1500 * (e + 1))); } } })); console.log(`fini : ${ok} faites, ${ko} ratées, ${cost} crédits`);
    for (const p in P) { const ix = {}, B = []; let o = 0; for (const t of P[p]) { const k = clef(t), b = have.get(k); if (!b || ix[k]) continue; ix[k] = [o, b.length]; B.push(b); o += b.length; } if (!B.length) continue; const h = Buffer.from(JSON.stringify(ix)), l = Buffer.alloc(4); l.writeUInt32LE(h.length); fs.writeFileSync(path.join(snd, `v_${p}.bin`), Buffer.concat([l, h, ...B])); }
    console.log('paquets écrits');
  } else for (const t of [...todo.values()].slice(0, 5)) console.log(' ·', oral(t).replace(/\n/g, ' / '));
}
