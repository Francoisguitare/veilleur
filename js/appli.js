/* Le jeu comme application : installation, copie des fichiers sur l'ordinateur, mises à jour. Rien ici n'est nécessaire pour jouer : en cas de souci, le jeu marche comme une simple page. */
import { F, V, adr } from './liste.js';
const mq = q => matchMedia(`(display-mode:${q})`).matches, N = navigator, UA = N.userAgent, tactile = matchMedia('(pointer:coarse)').matches;
/* lancé depuis son icône, dans sa propre fenêtre ? */
export const installee = N.standalone === true || mq('standalone') || mq('minimal-ui') || mq('window-controls-overlay') || mq('fullscreen') && !document.fullscreenElement && tactile;
const ici = location.protocol === 'https:' || ['localhost', '127.0.0.1'].includes(location.hostname), possible = ici && window.top === window && !(window.claude && window.claude.use);
/* ---- installer : le navigateur tend une invite (Chrome, Edge…), sinon on explique où cliquer ---- */
let invite = null; const guets = new Set(), prevenir = () => guets.forEach(f => f());
const prise = e => { e.preventDefault(); invite = e; prevenir(); }; if (window.__invite) invite = window.__invite; addEventListener('beforeinstallprompt', prise); addEventListener('appinstalled', () => { invite = null; faite = 1; prevenir(); if (reprise) copier(...reprise); });
let faite = 0, encours = 0, reprise = null; export const Inst = {
  get utile() { return possible && !installee && !faite && !mq('standalone'); }, get pret() { return !!invite; }, get faite() { return faite; }, get encours() { return encours; }, quand(f) { guets.add(f); return () => guets.delete(f); },
  async lancer() { const e = invite; if (!e) return; invite = null; try { await e.prompt(); if ((await e.userChoice).outcome === 'accepted') { encours = 1; setTimeout(() => { encours = 0; prevenir(); }, 20000); } } catch (x) { } prevenir(); }, // l'invite ne sert qu'une fois ; si c'est accepté, « appinstalled » suit
  ou: /iPhone|iPad|iPod/.test(UA) || /Macintosh/.test(UA) && N.maxTouchPoints > 1 ? 'ios' : /Android/.test(UA) ? 'android' : /Firefox\//.test(UA) ? 'firefox' : /Edg\//.test(UA) ? 'edge' : /Chrome\//.test(UA) ? 'chrome' : /Safari\//.test(UA) ? 'safari' : 'autre'
};
/* ---- le gardien des fichiers (sw.js) : ce qui a déjà servi reste sur l'ordinateur ---- */
const C = 'veilleurs', la = p => new URL(p, document.baseURI).href;
export async function garder() { if (!possible || !N.serviceWorker || new URLSearchParams(location.search).has('dev')) return; try { await N.serviceWorker.register('sw.js', { updateViaCache: 'none' }); } catch (e) { } }
/* tout ce que cette version demande, adresses complètes */
const toutes = () => { const L = Object.keys(F).map(adr); try { L.push(...Object.values(JSON.parse(document.querySelector('script[type=importmap]').textContent).imports)); } catch (e) { } for (const e of document.querySelectorAll('script[type=module][src],link[rel=stylesheet]')) L.push(e.getAttribute('src') || e.getAttribute('href')); return [...new Set(L.map(la))]; };
/* dans l'application installée, tout le jeu se copie tranquillement (jamais pendant une partie) ; dit(part) : 0 à 1. Puis on jette ce qui ne sert plus. */
let copie = 0; export async function copier(libre, dit) { reprise = [libre, dit];
  if (copie || !possible || !window.caches || !N.serviceWorker) return; copie = 1;
  try {
    await Promise.race([N.serviceWorker.ready, new Promise((_, ko) => setTimeout(ko, 20000))]); if (!N.serviceWorker.controller) await new Promise(r => { N.serviceWorker.addEventListener('controllerchange', r, { once: true }); setTimeout(r, 4000); }); if (!N.serviceWorker.controller) return;
    const c = await caches.open(C), L = toutes(), a = new Set((await c.keys()).map(r => r.url)), reste = L.filter(x => !a.has(x)), net = N.connection, fin = (installee || faite) && !(net && (net.saveData || net.type === 'cellular')) && !(tactile && !(net && net.type)); let n = L.length - reste.length, rate = 0;
    if (fin && reste.length) { if (N.storage && N.storage.persist) N.storage.persist().catch(() => { }); const suite = async () => { while (reste.length && rate < 12) { while (!libre()) await new Promise(r => setTimeout(r, 1500)); const x = reste.shift(); try { const r = await fetch(x, { priority: 'low' }); await r.arrayBuffer(); if (!r.ok) rate++; else n++; } catch (e) { rate++; await new Promise(r => setTimeout(r, 1500)); } dit(n / L.length); } }; await Promise.all([suite(), suite(), suite()]); }
    const bon = new Set(L.concat(la('./'))); for (const r of await c.keys()) if (!bon.has(r.url)) await c.delete(r);
  } catch (e) { } finally { copie = 0; dit(1); } // copie finie ou remise à plus tard : l'indication disparaît
}
/* ---- une version plus récente est-elle en ligne ? (les numéros se comparent : plus grand = plus récent) ---- */
const plus = (a, b) => a.length !== b.length ? a.length > b.length : a > b; let vuT = performance.now();
export const vieille = v => typeof v === 'string' && plus(v, V), jeune = v => typeof v === 'string' && plus(V, v);
/* recharger pour prendre la version v, une seule fois par version ; où : ce qu'il faut retrouver après */
export function recharger(v, ou) { try { if (sessionStorage.getItem('veilleurs-maj') === v) return false; sessionStorage.setItem('veilleurs-maj', v); if (ou) sessionStorage.setItem('veilleurs-suite', JSON.stringify(ou)); } catch (e) { return false; } location.reload(); return true; }
export const suite = () => { try { const s = JSON.parse(sessionStorage.getItem('veilleurs-suite')); sessionStorage.removeItem('veilleurs-suite'); return s; } catch (e) { return null; } };
export async function neuf(libre) { if (!possible || N.onLine === false || performance.now() - vuT < 6e5) return; vuT = performance.now(); try { const t = await (await fetch('index.html?' + Date.now(), { cache: 'no-store' })).text(), v = (/data-v="(\w+)"/.exec(t) || [])[1]; if (v && vieille(v) && libre()) recharger(v); } catch (e) { } }
