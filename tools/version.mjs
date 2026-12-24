// À lancer avant chaque mise en ligne : numérote les fichiers pour que personne ne garde un mélange d'ancien et de nouveau en cache.
import fs from 'fs'; const R = new URL('..', import.meta.url), v = Date.now().toString(36), p = new URL('index.html', R); let s = fs.readFileSync(p, 'utf8');
const im = { three: './lib/three.module.min.js' }; for (const f of fs.readdirSync(new URL('js', R)).filter(f => f.endsWith('.js') && f !== 'main.js').sort()) im['./js/' + f] = `./js/${f}?v=${v}`;
s = s.replace(/<script type="importmap">.*?<\/script>/s, `<script type="importmap">${JSON.stringify({ imports: im })}</script>`).replace(/style\.css(\?v=\w+)?"/, `style.css?v=${v}"`).replace(/js\/main\.js(\?v=\w+)?"/, `js/main.js?v=${v}"`); fs.writeFileSync(p, s); console.log('version', v);
