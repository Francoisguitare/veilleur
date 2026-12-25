/* Liaison entre les deux joueurs. Chacun publie sans arrêt un instantané complet et numéroté : une perte ne casse rien.
   Trois transports : la salle d'un artefact claude.ai, PeerJS (page web ou application installée), ou BroadcastChannel (deux onglets, pour les essais).
   Nouvelles du rendez-vous → cb.etat : 'pret' (prêt, on attend l'autre), 'personne' (pas de partie à ce code pour l'instant), 'serveur' (internet ne répond pas), 'plein' (déjà deux), 'barre' (les deux ordinateurs n'arrivent pas à se joindre), 'code' (code déjà pris : il a changé). On réessaie toujours tout seul. */
import { adr, V } from './liste.js';
const url = new URLSearchParams(location.search), test = url.get('net'), now = () => performance.now();
/* Le code de cet ordinateur : quatre chiffres, les mêmes d'un soir à l'autre. Le jeton prouve au serveur de rendez-vous que c'est toujours lui (page rechargée, réseau coupé). */
let code; export function monCode(neuf) { try { code ||= JSON.parse(localStorage.getItem('veilleurs-code')); } catch (e) { } if (neuf || !code || !/^\d{4}$/.test(code.c)) { code = { c: String(1000 + Math.random() * 9000 | 0), k: Math.random().toString(36).slice(2) + Math.random().toString(36).slice(2) }; try { localStorage.setItem('veilleurs-code', JSON.stringify(code)); } catch (e) { } } return code; }
let roomNS; export const inArtifact = () => !!(window.claude && window.claude.use);
async function room() { if (roomNS !== undefined) return roomNS; roomNS = await Promise.race([window.claude.use('room').catch(() => null), new Promise(r => setTimeout(() => r(null), 12000))]); return roomNS; }
export class Link {
  constructor(cb) { this.cb = cb; this.n = 0; this.last = -1; this.seen = 0; this.up = false; this.parti = true; this.id = Math.random().toString(36).slice(2, 9); }
  occupe(id) { return !this.parti && this.peerId && this.peerId !== id && now() - this.seen < 4000; } // une seule place : la garder à celui qui est là
  got(m) { if (!m || typeof m !== 'object' || !m.id || m.id === this.id) return; if (this.peerId !== m.id) { if (this.occupe(m.id)) return; this.peerId = m.id; this.last = -1; } if (m.n <= this.last) return; this.last = m.n; this.seen = now(); this.parti = false; if (!this.up) { this.up = true; this.cb.up && this.cb.up(); } this.cb.msg(m); }
  send(o) { o.n = ++this.n; o.id = this.id; o.v = V; if (this.tx) try { this.tx(o); } catch (e) { } }
  check() { if (this.up && now() - this.seen > 5000) { this.up = false; this.cb.down && this.cb.down(); } }
  dis(k) { if (!this.fin && this.cb.etat) this.cb.etat(k); }
  close() { if (this.fin) return; this.fin = 1; removeEventListener('pagehide', this.adieu); if (this.arret) this.arret(); }
  async open(code, host) {
    this.code = code; this.host = host; addEventListener('pagehide', this.adieu = () => this.close());
    if (test === 'bc') { const c = new BroadcastChannel('veilleurs-' + code); c.onmessage = e => this.got(e.data); this.tx = o => c.postMessage(o); this.arret = () => c.close(); this.dis('pret'); return; }
    if (inArtifact()) { const ns = await room(); if (!ns) throw new Error('salle'); const r = await ns.join('v-' + code); r.onPeers(ch => { for (const p of ch.peers) if (!p.sameTab && p.presence && p.presence.s && p.presence.h !== (host ? 1 : 0)) this.got(p.presence.s); }, () => this.cb.fail && this.cb.fail()); this.tx = o => { r.presence({ s: o, h: host ? 1 : 0 }).catch(() => { }); }; this.arret = () => r.leave().catch(() => { }); this.dis('pret'); return; }
    return this.rendezvous(host);
  }
  /* Le petit serveur public de PeerJS présente les deux ordinateurs l'un à l'autre ; ensuite ils se parlent directement. Une ronde, chaque seconde, relance tout ce qui est tombé. */
  async rendezvous(host) {
    let P = null, appel = null, tP = -1e9, tA = -1e9, tC = 0, pris = 0, rates = 0, servi = 0, muet = 0, charge; const ps = url.get('ps'), opt = ps ? { host: ps.split(':')[0], port: +ps.split(':')[1], path: '/', secure: false, config: { iceServers: [] } } : { config: { iceServers: [{ urls: 'stun:stun.l.google.com:19302' }, { urls: ['turn:eu-0.turn.peerjs.com:3478', 'turn:us-0.turn.peerjs.com:3478'], username: 'peerjs', credential: 'peerjsp' }] } };
    const lib = () => charge ||= new Promise(ok => { if (window.Peer) return ok(1); const s = document.createElement('script'); s.src = adr('lib/peerjs.min.js'); s.onload = () => ok(1); s.onerror = () => { s.remove(); charge = null; ok(0); }; document.head.append(s); });
    const lacher = c => { try { c && c.close(); } catch (e) { } };
    const suivre = c => { c.on('data', m => m && m.plein ? this.dis('plein') : this.got(m)); c.on('error', () => { if (appel === c) { appel = null; tA = now(); if (++rates > 1) this.dis('barre'); } }); c.on('close', () => { if (appel === c) { appel = null; tA = now(); } if (this.con === c) { this.con = null; this.parti = true; tA = now() - 700; } }); };
    const brancher = c => { const v = this.con; this.con = c; tC = now(); this.tx = o => { if (c.open && !(c.dataChannel && c.dataChannel.bufferedAmount > 60000)) c.send(o); }; if (v && v !== c) lacher(v); };
    const accueillir = c => { suivre(c); c.on('open', () => { if (this.occupe(c.metadata && c.metadata.id)) { c.send({ plein: 1 }); setTimeout(() => lacher(c), 800); } else brancher(c); }); };
    const appeler = () => { tA = now(); const v = appel, c = appel = P.connect('veilleurs-' + this.code, { reliable: false, serialization: 'json', metadata: { id: this.id } }); lacher(v); if (!c) return; suivre(c); c.on('open', () => { if (appel !== c) return lacher(c); appel = null; rates = 0; brancher(c); }); };
    const ouvrir = () => {
      tP = now(); const p = P = this.peer = new window.Peer('veilleurs-' + (host ? this.code : 'i' + this.id + Math.random().toString(36).slice(2, 8)), host ? { ...opt, token: monCode().k } : opt), moi = () => p === P && !this.fin;
      p.on('open', () => { if (!moi()) return; pris = 0; servi = 1; this.dis('pret'); if (!host && !this.con) appeler(); }); p.on('connection', c => host ? accueillir(c) : lacher(c));
      p.on('error', e => { if (!moi()) return; if (e.type === 'peer-unavailable') { const v = appel; appel = null; tA = now(); lacher(v); if (!this.con) this.dis('personne'); } else if (e.type === 'unavailable-id') { if (!servi && ++pris > 2 && !this.fixe) { pris = 0; this.code = monCode(1).c; this.dis('code'); } } else if (!this.con) this.dis('serveur'); });
    };
    const ronde = async () => {
      if (this.fin) return; const t = now();
      if (!window.Peer) { if (!await lib()) this.dis('serveur'); else if (!this.fin && !P) ouvrir(); return; }
      if (!P || P.destroyed) { if (t - tP > 2400) ouvrir(); } else if (P.disconnected) { if (t - tP > 2400) { tP = t; try { P.reconnect(); } catch (e) { } } } else if (!P.open) { const s = P.socket && P.socket._socket; muet = s && s.readyState === 1 ? muet + 1 : 0; if (!this.con && (muet > 1 || t - tP > 8000)) { if (!muet) this.dis('serveur'); muet = 0; const v = P; P = null; v.destroy(); } } // ligne ouverte mais serveur muet : il nous croit encore là d'avant une coupure, on se réinscrit
      else if (!host) { if (this.con && (!this.con.open || t - Math.max(this.seen, tC) > 12000)) { const v = this.con; this.con = null; this.parti = true; lacher(v); } if (!this.con && t - tA > (appel ? 15000 : 1200)) appeler(); }
    };
    const h = setInterval(ronde, 1000); this.arret = () => { clearInterval(h); const v = P; P = null; v && v.destroy(); }; await ronde();
  }
}
