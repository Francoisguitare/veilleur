/* À lancer avant chaque mise en ligne. Chaque fichier est demandé avec sa propre empreinte (js/liste.js, index.html, style.css) :
   les ordinateurs ne reprennent que ce qui a changé, et personne ne garde un mélange d'ancien et de nouveau.   --verifie : contrôler sans rien écrire */
import fs from 'fs'; import { createHash } from 'crypto';
const R = new URL('..', import.meta.url), sec = process.argv.includes('--verifie'), vus = [];
const lire = p => fs.existsSync(new URL(p, R)) ? fs.readFileSync(new URL(p, R)) : Buffer.alloc(0), h = b => createHash('sha256').update(b).digest('hex').slice(0, 12);
const dir = d => fs.readdirSync(new URL(d, R)).filter(f => /\.(js|jpg|webp|json|mp3|bin|woff2)$/.test(f)).sort().map(f => `${d}/${f}`);
const mettre = (p, s) => { if (String(lire(p)) !== s) { vus.push(p); if (!sec) fs.writeFileSync(new URL(p, R), s); } return h(s); };
const V = sec ? (/data-v="(\w+)"/.exec(lire('index.html')) || [])[1] : Date.now().toString(36), F = {}, J = {};
for (const d of ['art', 'img', 'lib', 'lib/polices', 'lm', 'mdl', 'snd', 'tex']) for (const f of dir(d)) F[f] = h(lire(f));
const css = mettre('style.css', String(lire('style.css')).replace(/url\((lib\/[\w./-]+)(\?\w+)?\)/g, (_, f) => { if (!F[f]) throw Error('absent : ' + f); return `url(${f}?${F[f]})`; }));
J['js/liste.js'] = mettre('js/liste.js', `/* Fabriqué par tools/version.mjs : chaque fichier du jeu et son empreinte. */\nexport const V = '${V}', F = ${JSON.stringify(F)};\nexport const adr = f => F[f] ? f + '?' + F[f] : f;\n`);
for (const f of dir('js')) J[f] ||= h(lire(f));
const im = { three: './lib/three.module.min.js?' + F['lib/three.module.min.js'] }; for (const f of Object.keys(J).sort()) if (f !== 'js/main.js') im['./' + f] = `./${f}?${J[f]}`;
mettre('index.html', String(lire('index.html')).replace(/<html lang="fr"[^>]*>/, `<html lang="fr" data-v="${V}">`).replace(/<script type="importmap">.*?<\/script>/s, `<script type="importmap">${JSON.stringify({ imports: im })}</script>`)
  .replace(/style\.css(\?[\w=]+)?"/, `style.css?${css}"`).replace(/js\/main\.js(\?[\w=]+)?"/, `js/main.js?${J['js/main.js']}"`).replace(/(lib\/polices\/[\w-]+\.woff2)(\?\w+)?"/g, (_, f) => `${f}?${F[f]}"`));
if (sec && vus.length) { console.log('à refaire :', vus.join(', ')); process.exit(1); } console.log('version', V, '·', Object.keys(F).length + Object.keys(J).length, 'fichiers', sec ? ': empreintes justes' : '');
