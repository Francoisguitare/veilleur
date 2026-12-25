/* Tout ce que la voix peut lire. Une phrase = un enregistrement, retrouvé par sa clé (tools/voix.mjs fabrique ceux qui manquent).
   Ce fichier ne dépend de rien : il sert au jeu et à l'outil. */
export const net = s => String(s || '').replace(/<[^>]+>/g, ' ').replace(/[’‘]/g, "'").replace(/[“”«»"]/g, ' ').replace(/[\s\u00a0\u202f]+/g, ' ').trim();
export const clef = s => { const t = net(s).toLowerCase(); let a = 0x811c9dc5, b = 0x1b873593; for (let i = 0; i < t.length; i++) { const c = t.charCodeAt(i); a = Math.imul(a ^ c, 16777619); b = Math.imul(b ^ c, 0x5bd1e995) + (a >>> 7) | 0; } return (a >>> 0).toString(36) + (b >>> 0).toString(36); };
export const nom = (t, n) => (t || '').replace(/\{0\}/g, n[0]).replace(/\{1\}/g, n[1]);
export const fin = t => /[.!?…:]$/.test(t.trim()) ? t.trim() : t.trim() + '.';

/* phrases du jeu, communes aux cinq aventures */
export const DIT = {
  ferme: 'C’est fermé pour l’instant. Suis le losange.', pasatoi: 'Cela ne réagit pas à toi. Laisse faire l’autre.', pasnom: 'Ce n’est pas ton nom. L’autre levier est pour toi.',
  tiens: 'Tiens bon ! L’autre doit faire pareil de son côté.', resteici: 'Reste ici pendant que l’autre tourne. Quand le métal vibre, dis-le tout de suite.', vibre: 'Ça vibre ! C’est ce chiffre.', lire: 'Quelque chose à lire.',
  indice: 'Si vous êtes bloqués, appuyez sur la touche H. Je vous donnerai un indice.', indiceT: 'Si vous êtes bloqués, touchez le bouton Indice. Je vous aiderai.', sansindice: 'Pas besoin d’indice ici. Suivez l’objectif, restez ensemble, et regardez les points lumineux.', indicecalme: 'Vise la petite silhouette, et appuie sur ta magie : elle s’apaise tout de suite. Maintiens plus longtemps pour en toucher plusieurs.',
  changer: 'C’est à l’autre d’agir ici. Appuie sur la touche Tabulation pour prendre sa place.', changerT: 'C’est à l’autre d’agir ici. Touche le bouton Changer pour prendre sa place.',
  pret: 'Quand vous êtes prêts, appuyez sur Commencer.',
  // les deux magies ensemble
  v_charge: 'Chargez vos magies tous les deux, puis lâchez en même temps.', v_encore2: 'Bien joué ! Encore deux fois.', v_encore1: 'Bien joué ! Encore une fois.', v_attends: 'Attends l’autre. Il faut être deux.', v_toi: 'L’autre n’attend que toi. Charge ta magie !', v_garde: 'Garde le doigt appuyé. L’autre se prépare.', v_go: 'Maintenant ! Lâchez !', v_lache: 'Maintenant ! Lâche ta magie !',
  bravo0: 'Quelle lumière ! Rien ne vous résiste.', bravo1: 'Magnifique. Ensemble, vous êtes plus forts que la nuit.', bravo2: 'Voilà. L’ombre recule devant vous.', bravo3: 'Superbe ! Même le noir vous laisse passer.',
  // créatures
  approche: 'Quelqu’un approche. N’ayez pas peur : visez, appuyez une fois sur votre magie, et la silhouette s’apaise.', calme0: 'Tout est calme. Bien joué.', calme1: 'Voilà. Plus personne ne vous suit.', calme2: 'Le silence revient. Vous pouvez avancer.',
  pris_enfant: 'Des petites mains te retiennent. Ne bouge pas, on vient t’aider.', pris_groom: 'On te prie de rester. Ne bouge pas, on vient t’aider.', pris_noye: 'Des mains froides te retiennent. Ne bouge pas, on vient t’aider.', pris_galibot: 'Des mains noires te retiennent. Ne bouge pas, on vient t’aider.', pris_pantin: 'Des fils s’enroulent autour de toi. Ne bouge pas, on vient t’aider.',
  aide: 'On a besoin de toi ! Va libérer l’autre : approche-toi, et appuie sur E.', aideT: 'On a besoin de toi ! Va libérer l’autre : approche-toi, et touche Agir.', deux: 'Vous êtes pris tous les deux. Tenez bon, ça va passer.', libre: 'Merci ! Te voilà libre.',
  releve: 'Une lumière passe, et les mains lâchent prise. Vous voilà de nouveau debout.', mains: 'Tes mains sont prises. C’est l’autre qui te protège.', pres: 'Restez l’un près de l’autre : vos lumières deviennent plus fortes.', attente: 'On attend l’autre. La partie reprendra toute seule.',
  // énigmes
  touches1: 'Cinq touches portent un signe pâle. L’autre connaît l’ordre : demande-le, puis joue.', touches0: 'Cinq touches usées. Toi, tu ne vois rien d’écrit dessus. C’est l’autre qui voit les signes.', air1: 'La mélodie fait vibrer cinq signes. Dis l’ordre à l’autre, qui les voit sur le clavier.', air0: 'Une mélodie très douce. Pour toi, ce ne sont que des notes. L’autre y entend autre chose.',
  cadran: 'Le cadran. Tourne cran par cran. L’autre t’arrête quand le métal vibre. Il y a deux chiffres.', noms: 'Appelez-les par leur prénom.', moitie: 'Tu te souviens de la moitié. L’autre se souvient du reste.', dejadit: 'C’est dit. L’autre n’a pas encore répondu.', billet: 'Un billet secret, rien que pour toi. Lis-le en silence, et garde-le pour toi.',
};
/* premiers pas : dev = kb (clavier et souris), touch (téléphone), k2 (flèches), pad (manette) */
export const PAS = {
  look: { kb: 'Regarde autour de toi. Bouge la souris.', touch: 'Regarde autour de toi. Glisse ton pouce sur la moitié droite de l’écran.', k2: 'Regarde autour de toi, avec les flèches gauche et droite.', pad: 'Regarde autour de toi, avec le stick droit.' },
  walk: { kb: 'Marche un peu, avec les touches Z, Q, S et D. Garde la touche Majuscule appuyée pour courir.', touch: 'Marche un peu. Pose ton pouce à gauche de l’écran, et pousse. Plus loin, tu cours.', k2: 'Marche un peu, avec les flèches haut et bas.', pad: 'Marche un peu, avec le stick gauche.' },
  magic: { kb: 'Maintenant, ta magie. Garde le clic gauche appuyé. Quand le cercle est plein, relâche !', touch: 'Maintenant, ta magie. Garde le doigt sur le rond de couleur, en bas à droite. Quand le cercle est plein, lâche !', k2: 'Maintenant, ta magie. Garde la touche Majuscule de droite appuyée. Quand le cercle est plein, relâche !', pad: 'Maintenant, ta magie. Garde le bouton X appuyé. Quand le cercle est plein, relâche !' },
  go: { kb: 'Suis le losange, il montre où aller. Tout près, vise le point lumineux, et appuie sur E.', touch: 'Suis le losange, il montre où aller. Tout près, vise le point lumineux, et touche Agir.', k2: 'Suis le losange, il montre où aller. Tout près, vise le point lumineux, et appuie sur Entrée.', pad: 'Suis le losange, il montre où aller. Tout près, vise le point lumineux, et appuie sur A.' },
};
export const role = (n, i) => i ? `Tu es ${n[1]}. Tu entends ce que ${n[0]} n’entend pas : les sons cachés t’apparaissent en cercles bleus. Dis-lui tout, à voix haute.` : `Tu es ${n[0]}. Tu vois ce que ${n[1]} ne voit pas : ta lanterne révèle des signes pâles. Dis-lui tout, à voix haute.`;
/* menus */
export const MENU = {
  accueil: 'Veilleurs. Cinq nuits à traverser à deux. L’un voit, l’autre entend. Aucun ne s’en sort sans l’autre.', jouer: 'Jouer cette nuit.', code: 'Rejoindre avec un code.',
  modes: 'Comment voulez-vous jouer ?', deux: 'À deux, chacun son écran. Vous créez la partie, et vous donnez le code.', ecran: 'À deux, sur cet écran. Clavier et souris pour l’un, manette ou flèches pour l’autre.', solo: 'En solo. L’autre personnage vous suit et vous aide.',
  qui: 'Qui êtes-vous ?', voit: 'Voir. Une lanterne chaude révèle les signes pâles que l’autre ne peut pas voir.', entend: 'Entendre. Une torche et un diapason : les sons cachés deviennent des cercles bleus.', prets: 'On y va ? À gauche, clavier et souris. À droite, manette, ou flèches.',
  donne: 'Donnez ce code à l’autre. Sur l’autre ordinateur, ouvrez la même page, choisissez Rejoindre avec un code, et tapez les cinq signes.', entre: 'Entrez le code à cinq signes que l’on vous a donné.', presque: 'Vous y êtes presque.',
  piece: 'Même pièce. Un seul ordinateur parle à la fois.', chacun: 'Chacun chez soi. Chaque ordinateur lit tout.', muet: 'Voix coupée.',
  merci1: 'Merci d’avoir veillé. Une autre fin vous attend : l’autre choix raconte autre chose.', merci2: 'Merci d’avoir veillé. Vous connaissez toute l’histoire.',
};
/* le code de la partie, épelé signe par signe */
export const SIGNES = 'abcdefghjkmnpqrstuvwxyz23456789', signe = c => 'signe ' + c.toLowerCase();
export const TIPS = ['Maintenez pour charger la magie, relâchez quand le cercle est plein.', 'Un simple appui suffit pour une créature toute proche.', 'Quelque chose retient l’autre ? Courez l’aider : un geste suffit.', 'L’un voit, l’autre entend : dites tout haut ce que vous percevez.', 'Le losange montre où aller. Il s’efface quand vous y êtes.', 'Bloqués ? Le bouton « Indice » ne coûte rien.'];

/* phrases composées à partir des histoires : la même fonction sert à afficher la voix et à l'enregistrer */
export const papier = d => fin(d.t) + ' ' + d.b, titre = a => `${fin(a.title)} ${a.place}, ${a.year.toLowerCase()}.`, pitch = a => `${fin(a.title)} ${a.pitch}`;
export const porte = (st, n, moi) => moi ? `Tu portes ${st.item}. ${n[1]} te protège.` : `${n[0]} porte ${st.item}. Protège ${n[0]} !`; // n : [porteur, l'autre]
export const vote = (st, x) => `${st.q} ${st.sub} ${st.moi}. Ou bien : ${st.autre.replace('{x}', x)}.`;
export const secret = (s, moi, x) => (moi ? s.me : s.other).replace(/\{X\}/g, x);
export const entete = st => fin(st.head || DIT.noms) + (st.sub ? ' ' + st.sub : '');

/* ce qu'un simple regard fait lire : un prénom sous un portrait, une année, un signe pâle → [affiché, dessous, dit]. w : ce qui est écrit, s : le signe que ce joueur-là voit */
const SIGNE = { lune: 'une lune', vague: 'une vague', oiseau: 'un oiseau', arbre: 'un arbre', cle: 'une clé', flamme: 'une flamme', poisson: 'un poisson', ancre: 'une ancre', pic: 'un pic', feuille: 'une feuille', couronne: 'une couronne', haut: 'vers le haut', bas: 'vers le bas' }, RANG = { I: 1, II: 2, III: 3, IV: 4, V: 5 };
export function vu(w, s, x) { const g = s ? RANG[s] ? 'numéro ' + RANG[s] : SIGNE[s] || '' : x || '', c = g && g[0].toUpperCase() + g.slice(1); return w ? [w, g, fin(w) + (c ? ` ${c}.` : '')] : c && !RANG[s] ? [c, '', c + '.'] : null; }
export const vus = c => (c.vus || []).concat(Object.keys(c.objs).filter(k => c.objs[k].k === 'mark' && !(c.vus || []).some(u => u.m === k)).map(m => ({ m })));

/* toutes les phrases à enregistrer, rangées par paquet : m (menus), c (communes), aN (aventure), aN-M (lieu) */
export function tout(ADV) {
  const P = {}, seen = new Set(), add = (k, t) => { if (!t || !net(t)) return; const c = clef(t); if (seen.has(k + c)) return; seen.add(k + c); (P[k] ||= []).push(t); };
  for (const k in MENU) add('m', MENU[k]); for (const c of SIGNES) add('m', signe(c)); for (const k in DIT) add('c', DIT[k]); for (const s in PAS) for (const d in PAS[s]) add('c', PAS[s][d]); for (const t of TIPS) add('c', t);
  for (const a of ADV) {
    const n = a.names; add('m', pitch(a)); add(a.id, titre(a)); a.intro.forEach(t => add(a.id, t)); add(a.id, role(n, 0)); add(a.id, role(n, 1)); if (a.secret) for (const i of [0, 1]) for (const x of n) add(a.id, secret(a.secret, i, x));
    for (const c of a.acts) {
      const k = c.id; add(a.id, fin(c.title)); for (const e of Object.values(c.endings || {})) { add(a.id, fin(e.t)); e.b.forEach(t => add(a.id, nom(t, n))); }
      for (const d of c.docs || []) add(k, papier(d)); for (const o of Object.values(c.objs)) { if (o.t && !/^(mark|pendulum)$/.test(o.k)) add(k, o.t); if (o.say && !o.v) add(k, o.say); if (o.mute) add(k, o.mute); }
      for (const u of vus(c)) for (const s of [u.m && c.objs[u.m].s, '']) add(k, (vu(u.w, s, u.g) || [])[2]);
      for (const s of c.steps) { add(k, nom(s.obj, n)); add(k, s.t); add(k, nom(s.no, n)); add(k, s.fall); (s.hint || []).forEach(h => add(k, nom(h, n))); for (const l of [...(s.start || []), ...(s.end || [])]) if (!l.v) add(k, nom(l.t, n)); if (s.k === 'carry') for (const i of [0, 1]) { const q = i ? [n[1], n[0]] : n; add(k, porte(s, q, 1)); add(k, porte(s, q, 0)); } if (s.k === 'call') { add(k, entete(s)); s.names.forEach(t => add(k, fin(t))); } if (s.k === 'confess') for (const x of n) add(k, vote(s, x)); }
    }
  }
  return P;
}
