/* Garde les fichiers du jeu sur l'ordinateur. Chaque fichier est demandé avec son empreinte (?a1b2…) : ce qui est gardé ne peut pas être périmé, et on vérifie l'empreinte avant de garder.
   La page elle-même est toujours reprise en ligne d'abord : c'est elle qui dit quels fichiers utiliser. Hors ligne, on sert la dernière page dont tous les fichiers sont là. */
const C = 'veilleurs', BASE = new URL('./', self.location).href, E = /^\?([0-9a-f]{12})$/, HTML = { headers: { 'Content-Type': 'text/html; charset=utf-8' } }, cours = new Map();
self.addEventListener('install', () => self.skipWaiting());
self.addEventListener('activate', e => e.waitUntil(self.clients.claim()));
const hex = async b => [...new Uint8Array(await crypto.subtle.digest('SHA-256', b))].slice(0, 6).map(x => x.toString(16).padStart(2, '0')).join('');
/* télécharge une seule fois même si deux le demandent → { b, type, etat, juste } ; juste : l'empreinte est la bonne, et le fichier est gardé */
function telecharger(adresse) {
  if (cours.has(adresse)) return cours.get(adresse); const h = E.exec(new URL(adresse).search)[1];
  const p = (async () => { for (const cache of ['default', 'reload']) { const r = await fetch(adresse, { cache }), b = await r.arrayBuffer(), type = r.headers.get('Content-Type') || 'application/octet-stream', o = { b, type, etat: r.status, juste: false }; if (!r.ok) return o; if (await hex(b) === h) { try { await (await caches.open(C)).put(adresse, new Response(b, { headers: { 'Content-Type': type } })); o.juste = true; } catch (e) { } return o; } if (cache === 'reload') return o; } })();
  cours.set(adresse, p); const f = () => cours.delete(adresse); p.then(f, f); return p;
}
async function fichier(adresse) { const d = await (await caches.open(C)).match(adresse); if (d) return d; const o = await telecharger(adresse); return new Response(o.b, { status: o.etat, headers: { 'Content-Type': o.type } }); }
async function garderPage(t) { const c = await caches.open(C), L = [...new Set([...t.matchAll(/"(?:\.\/)?((?:js|lib|style)[\w./-]*\?[0-9a-f]{12})"/g)].map(m => new URL(m[1], BASE).href))]; if (!L.length) return; const R = await Promise.all(L.map(async x => !!await c.match(x) || (await telecharger(x)).juste)); if (R.every(Boolean)) await c.put(BASE, new Response(t, HTML)); }
async function page(e) {
  const net = fetch(BASE, { cache: 'no-cache' }).then(r => r.ok ? r.text() : Promise.reject(r)), vieux = async () => (await caches.open(C)).match(BASE);
  e.waitUntil(net.then(garderPage).catch(() => { }));
  try { return new Response(await Promise.race([net, new Promise((_, ko) => setTimeout(async () => { if (await vieux()) ko(); }, 4000))]), HTML); }
  catch (x) { const v = await vieux(); if (v) return v; try { return new Response(await net, HTML); } catch (y) { return y instanceof Response ? y : fetch(e.request); } }
}
self.addEventListener('fetch', e => {
  const q = e.request, u = new URL(q.url); if (q.method !== 'GET' || !u.href.startsWith(BASE)) return;
  if (q.mode === 'navigate') { if (['', 'index.html'].includes(u.pathname.slice(new URL(BASE).pathname.length)) && !u.searchParams.has('dev')) e.respondWith(page(e)); return; }
  if (E.test(u.search)) e.respondWith(fichier(q.url).catch(() => fetch(q)));
});
