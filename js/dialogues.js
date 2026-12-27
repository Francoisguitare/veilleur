/* Le script : tout ce que disent les deux personnages. Il n'y a pas de narrateur, ce sont eux qui s'expliquent les choses.
   Une réplique = [qui, texte]. qui : 0 celle qui voit, 1 celui qui entend.
   Entre crochets, le jeu de l'acteur : il ne sert qu'à l'enregistrement (tools/voix.mjs), jamais affiché.
   Une paire ['…', '…'] = la même idée, dite par l'un ou par l'autre selon qui la vit. */
const L = (w, t, v) => ({ w, t, v }); // réplique d'un autre personnage, déjà enregistrée (snd/aN.json)

/* premiers pas : c'est l'autre personnage qui guide. kb : clavier et souris, touch : téléphone, k2 : flèches (joueur 2), pad : manette */
export const PAS = {
  look: {
    kb: ['Regarde un peu autour de toi… avec la souris.', 'Prends ton temps. Regarde autour de toi, avec la souris.'],
    touch: ['Regarde un peu autour de toi… Glisse ton pouce, à droite de l’écran.', 'Prends ton temps. Regarde autour de toi : glisse ton pouce, à droite de l’écran.'],
    k2: ['Regarde un peu autour de toi, avec les flèches gauche et droite.'], pad: ['Regarde un peu autour de toi, avec le stick droit.', 'Prends ton temps. Regarde autour de toi, avec le stick droit.'],
  },
  walk: {
    kb: ['Allez, viens, on avance. Z, Q, S, D… et Majuscule, si tu veux courir.', 'On avance ? Z, Q, S, D, pour marcher. Majuscule, si tu veux courir.'],
    touch: ['Allez, viens, on avance. Pose ton pouce à gauche, et pousse.', 'On avance ? Pose ton pouce à gauche de l’écran, et pousse.'],
    k2: ['Allez, viens, on avance. Avec les flèches haut et bas.'], pad: ['Allez, viens, on avance. Avec le stick gauche.', 'On avance ? C’est le stick gauche.'],
  },
  magic: {
    kb: ['Montre-moi ta magie ! Garde le clic gauche appuyé… et quand le cercle est plein, lâche !', '[curious] Au fait… elle marche, ta magie ? Garde le clic gauche appuyé. Quand le cercle est plein, lâche !'],
    touch: ['Montre-moi ta magie ! Garde le doigt sur le rond de couleur, en bas à droite… et quand le cercle est plein, lâche !', '[curious] Au fait… elle marche, ta magie ? Garde le doigt sur le rond de couleur, en bas à droite. Quand le cercle est plein, lâche !'],
    k2: ['Montre-moi ta magie ! Garde la touche Majuscule de droite appuyée… et quand le cercle est plein, lâche !'], pad: ['Montre-moi ta magie ! Garde le bouton X appuyé… et quand le cercle est plein, lâche !', '[curious] Au fait… elle marche, ta magie ? Garde le bouton X appuyé. Quand le cercle est plein, lâche !'],
  },
  go: {
    kb: ['Ah, je crois qu’on doit suivre le losange orange. Quand tu es tout près, tu vises… et tu appuies sur E.', 'Ah, je pense qu’il faut suivre le losange orange. Et tout près, tu vises, et tu appuies sur E.'],
    touch: ['Ah, je crois qu’on doit suivre le losange orange. Quand tu es tout près, tu vises… et tu touches « Agir ».', 'Ah, je pense qu’il faut suivre le losange orange. Et tout près, tu vises, et tu touches « Agir ».'],
    k2: ['Ah, je crois qu’on doit suivre le losange orange. Quand tu es tout près, tu vises… et tu appuies sur Entrée.'], pad: ['Ah, je crois qu’on doit suivre le losange orange. Quand tu es tout près, tu vises… et tu appuies sur A.', 'Ah, je pense qu’il faut suivre le losange orange. Et tout près, tu vises, et tu appuies sur A.'],
  },
};

/* réactions communes aux cinq aventures */
export const DIT = {
  waouh: ['[amazed] Waouh… c’est beau !', '[impressed] Ah oui. Quand même.'],
  ferme: ['Fermé. On devrait plutôt suivre le losange.', 'C’est fermé. Viens, on suit plutôt le losange.'],
  pasatoi: ['Ça ne réagit pas avec moi… À toi d’essayer.', 'Rien. Je crois que c’est pour toi, ça.'],
  pasnom: ['Ce n’est pas mon nom, là-dessus. C’est le tien.', 'C’est pas mon nom, ça. C’est le tien.'],
  tiens: ['[straining] Je tiens ! À toi, de ton côté !', '[straining] C’est bon, je tiens ! Vas-y, à toi !'],
  tourne: ['[straining] Je tourne ! À toi, de l’autre côté !', '[straining] Je m’occupe de celle-là. Prends l’autre !'],
  choisi: ['Celui-là… Tu es d’accord ?', 'Je tiens celui-là. Tu es d’accord ?'],
  resteici: ['Tourne, toi. Moi, je garde la main dessus… et je te dis stop quand ça vibre.', 'Vas-y, tourne. Je garde la main dessus. Dès que ça vibre, je te le dis.'],
  vibre: ['Stop ! Là, ça vibre !', 'Là ! Stop ! Ça vibre !'],
  lire: ['Tiens… il y a quelque chose à lire.', 'Attends. C’est écrit quoi, là ?'],
  sansindice: ['On reste ensemble, et on suit le losange. Ça va aller.', 'Pas la peine de réfléchir, là. On suit le losange, tous les deux.'],
  indicecalme: ['Vise-le, et un petit coup de magie suffit. Si tu gardes appuyé, tu en touches plusieurs d’un coup.', 'Un petit coup de magie, et il s’apaise. Et si tu charges à fond, tu en touches plusieurs.'],
  changer: ['Là, c’est à moi. Appuie sur la touche Tabulation, et prends ma place.', 'C’est à moi de jouer, là. Touche Tabulation, et tu prends ma place.'],
  changerT: ['Là, c’est à moi. Touche le bouton « Changer », et prends ma place.', 'C’est à moi de jouer, là. Touche « Changer », et tu prends ma place.'],
  // devant un voile : les deux magies ensemble
  v_charge: ['On charge nos magies, tous les deux… et on lâche en même temps !', 'Charge ta magie à fond, moi aussi. Et on lâche ensemble !'],
  v_toi: ['Moi, c’est prêt ! Charge, toi aussi !', 'C’est bon pour moi ! À toi, charge !'],
  v_go: ['[shouting] Maintenant !', '[shouting] Maintenant !'], v_lache: ['[urgent] Lâche ! Vite !', '[urgent] Vas-y, lâche !'],
  v_attends: ['Viens ! Je n’y arriverai pas toute seule.', 'Tu viens ? Tout seul, ça ne marchera pas.'],
  v_encore2: ['Ça marche ! Encore deux fois !', 'Oui ! Il recule ! Encore deux fois !'], v_encore1: ['Encore une fois, on y est presque !', 'Allez, une dernière fois !'],
  // se faire prendre, se libérer
  arrive: ['[urgent] J’arrive ! Bouge pas !', '[urgent] J’arrive, j’arrive !'], arrive2: ['Tiens bon, je suis là !', 'Tiens bon, je viens te chercher !'],
  mains: ['J’ai les mains prises ! C’est toi qui me protèges !', 'Je peux pas, j’ai les mains prises ! Protège-moi !'],
  attente: ['Tu es là ? [pause] Bon… je t’attends.', 'Hé… t’es où ? [pause] Je t’attends ici.'],
  // énigmes
  oui: ['Oui ! C’est ça !', '[pleased] Bien vu !'], rate: ['Non… c’était pas ça. On recommence ?', 'Aïe. C’est pas le bon. On réessaie ?'],
  pose: ['On le pose là, tu crois ?', 'Je le pose ici ?'], ecoute: ['[curious] Un petit mécanisme… Il joue quelque chose.', '[hushed] Chut. J’écoute.'], piano: ['Le piano. À moi de jouer.', 'Le piano… C’est toi qui joues.'],
  touches: ['Cinq touches ont un signe pâle. Toi, tu connais l’ordre : dis-le-moi, et je joue.', 'Cinq touches usées… Moi, je vois rien d’écrit dessus. C’est toi qui vois les signes.'],
  air: ['C’est joli… mais pour moi, c’est juste des notes. Toi, tu entends autre chose ?', 'Chaque note fait vibrer un signe. Je te dis l’ordre, et toi, tu les trouves sur le piano.'],
  cadran: ['Je tourne tout doucement, cran par cran. Tu me dis stop quand ça vibre.', 'Bon, je tourne, cran par cran. Dis-moi stop dès que ça vibre.'],
  levier: ['Un levier ! C’est ça qu’il nous faut.', 'Le levier ! Je m’en occupe.'], manivelle: ['La manivelle. Je la tiens : toi, tu passes dessous !', 'Je prends la manivelle. Passe dessous !'], cale: ['Voilà le levier. Je bloque tout.', 'Le levier ! Comme ça, ça ne redescendra pas.'],
  dejadit: ['[quietly] Voilà… c’est dit.', '[quietly] C’est dit. J’espère que j’ai bien fait.'],
  // les hurleurs
  presque: ['[urgent] Encore un, et c’est fini !', '[urgent] Il tient à peine debout ! Encore un !'], touche: ['[excited] Touché ! Encore !', '[excited] En plein dedans ! Continue !'],
  zigzag: ['[urgent] Il court en zigzag ! Attends qu’il change de côté… et là, tu tires !', '[urgent] Il va dans tous les sens ! Suis-le bien… et tire quand il est au milieu !'],
  aie: ['[in pain] Aïe !', '[in pain] Aïe !'], recule: ['[urgent] Recule ! Je m’en occupe !', '[urgent] Recule ! Il est à moi !'],
  billet: ['[hushed] Un billet… rien que pour moi. Chut, je ne dis rien.', '[hushed] Un billet, à mon nom. Je le lis… et je me tais.'],
};

/* petits échanges communs */
export const SCENES = {
  roles: [[0, '[curious] C’est étrange… ma lanterne fait apparaître des signes, tout pâles. Tu les vois, toi ?'], [1, 'Non, rien du tout. Par contre, j’entends des choses… et ça dessine des cercles bleus.'], [0, 'Alors on se dit tout. Toi, ce que tu entends. Moi, ce que je vois.']],
  approche: [[1, '[whispers] Quelqu’un approche… je l’entends.'], [0, 'N’aie pas peur. Tu vises, un petit coup de magie… et il s’apaise.']],
  bravo0: [[0, '[amazed] Waouh… tu as vu cette lumière ?'], [1, 'Ensemble, on est imbattables.']],
  bravo1: [[1, '[excited] Rien ne nous résiste !'], [0, '[amused] Fais pas le malin… Mais oui. C’était magnifique.']],
  bravo2: [[0, 'Nos deux lumières se sont mélangées… C’est beau.'], [1, 'Même l’ombre a eu peur de nous.']],
  bravo3: [[1, 'Ça, c’est ce que j’appelle une entrée.'], [0, '[laughs] Allez, viens.']],
  pres: [[0, 'Tu as remarqué ? Quand on est côte à côte, nos lumières sont plus fortes.'], [1, 'Alors on se quitte plus.']],
  releve: [[1, '[out of breath] C’était quoi, cette lumière ?'], [0, 'Je ne sais pas. Mais on est libres. Allez, debout !']],
  deux: [[0, '[scared] On est coincés tous les deux…'], [1, 'Respire. Ça va passer.']],
  libre0: [[0, '[relieved] Ouf… merci. J’ai eu une de ces peurs.'], [1, 'Je te laisserai jamais toute seule ici.']], libre0b: [[0, '[relieved] Merci… encore une fois.']],
  libre1: [[1, '[relieved] Merci… J’ai cru que j’allais rester là pour toujours.'], [0, 'Jamais de la vie. On est entrés à deux, on sort à deux.']], libre1b: [[1, '[relieved] Merci. T’es plus rapide que moi.']],
  // les hurleurs : on les entend, ils apparaissent loin, on tire, ils reculent d'un pas et repartent
  hurle1: [[1, '[whispers, frightened] Tu entends ça ? Ça hurle… et ça vient vers nous.'], [0, '[steady, hushed] Il est encore loin. On le laisse venir… et on vise bien.']],
  hurle2: [[0, '[hushed] Écoute… Il y en a un autre.'], [1, 'Dos au mur. On le verra arriver.']],
  hurle3: [[1, '[whispers] Ça recommence… Reste près de moi.']], hurle4: [[0, '[hushed] Encore un. Prépare ta magie.']], hurle5: [[1, '[whispers] Il arrive. Regarde bien au fond.']],
  sonne1: [[1, '[scared] Il a juste reculé d’un pas…'], [0, '[urgent] Il ne s’arrête pas ! Tire, tire encore !']],
  sonne2: [[0, 'Les petites braises, au-dessus de sa tête… il y en a une de moins à chaque fois.']],
  vaincu1: [[0, '[softly] Tu as entendu ? À la fin… on aurait dit un enfant qui respire.'], [1, '[relieved] Et maintenant, plus rien. Plus un bruit.']],
  vaincu2: [[1, '[relieved] Et un de moins.']], vaincu3: [[0, '[relieved] C’est fini. Il ne criera plus.']],
  mal0: [[0, '[in pain] J’ai mal… Je tiens encore debout, mais plus pour longtemps.'], [1, 'Reste derrière moi. Souffle un peu, ça va revenir.']],
  mal1: [[1, '[in pain] Aïe… Encore un comme ça, et je tombe.'], [0, 'Recule, et souffle. Je le tiens.']],
  reprise0: [[1, '[gasps] Je… je suis tombé ?'], [0, '[relieved] On est revenus un peu en arrière. Cette fois, on tire plus tôt.']], reprise1: [[0, '[out of breath] Encore ici…'], [1, 'Pas grave. On connaît le chemin. On y retourne.']],
  vue0: [[0, '[gasps] Elle m’a vue ! Je me retrouve au début…']], vue1: [[1, '[gasps] Elle m’a vu bouger ! Je repars du début…']],
  porte0: [[0, 'Je l’ai. Par contre, je peux plus me défendre…'], [1, 'Avance. Je m’occupe d’eux.']], porte1: [[1, 'C’est bon, je l’ai. Mais j’ai plus de mains libres.'], [0, 'Passe devant, je te protège.']],
};

/* indices communs à plusieurs lieux */
const SCEAU = [[0, 'Regarde le voile, et garde ta magie appuyée. Sans lâcher.'], [1, 'Et quand nos deux cercles brillent… on lâche, en même temps !']];
const REVEIL = [[1, 'Ta lanterne est à gauche de la porte. Tu la regardes, et tu lances ta magie.'], [0, 'Et ta cloche est à droite. Pareil : tu la vises, et tu lâches tout.']];
const COFFRE = [[[1, 'Je reste à côté, la main dessus. Tourne lentement…'], [0, 'Et dès que ça vibre, tu dis stop, et je valide. Il y a deux chiffres.']], [[0, 'Je reste à côté, la main dessus. Tourne lentement…'], [1, 'Et dès que ça vibre, tu dis stop, et je valide. Il y a deux chiffres.']]];
const LACHE = w => [w, 'Et si quelqu’un t’embête, lâche tout et défends-toi. Rien n’est perdu.'], PORTEUR = [0, 'Celui qui la porte a les mains prises. C’est l’autre qui lance la magie.'];

/* Par lieu :
   pas[k] : d ce qu'il faut faire, i indice, a avant, f une fois fait, c en tombant, n quand ce n'est pas à lui, doux : les noms se disent doucement
   docs[k] : [comment il l'annonce, puis ce qu'il en pense après l'avoir lu à voix haute] | objs : ce qu'on dit devant un objet | choix : étape « le bon parmi plusieurs » → [oui, non] pour chacun | bla : petites conversations, quand tout est calme */
export const HIST = {
  /* ---------------- 1. Trois heures sept : Camille et Sacha ---------------- */
  a1: {
    intro: [
      [0, '[hushed] Alors… toi aussi, tu as reçu la lettre ? Le même matin que moi ?'],
      [1, 'Le même matin. Pas de timbre. Une écriture d’enfant. [uneasy] Et on habite à six cents kilomètres l’un de l’autre…'],
      [0, '[reading slowly] « Vous aviez promis de revenir nous chercher. On compte toujours. Il est 3 h 07. »'],
      [1, 'Et au dos, une adresse. Le pensionnat des Aulnes. Fermé depuis 1987.'],
      [0, 'Je n’ai jamais mis les pieds ici. [hesitates] Enfin… je crois.'],
      [1, 'Moi non plus. Et pourtant… ta tête me dit quelque chose.'],
    ],
    pris: ['[panicked] Ah ! Des petites mains… elles me tiennent ! Viens m’aider !', '[panicked] Hé ! Des petites mains me retiennent ! Viens vite !'],
    muet: '[straining to hear] Il murmure… mais moi, je n’entends qu’un souffle. Et toi, Sacha ?',
    lieux: {
      'a1-1': {
        pas: [
          { d: [[0, 'Bon… la grille. Je crois qu’il faut tirer chacun un battant, en même temps.'], [1, 'Je prends celui de droite. Enfin… si tu restes à côté.']], f: [[1, 'Elle était même pas fermée à clé.'], [0, '[whispers] Non. Elle attendait qu’on soit deux.']] },
          { d: [[0, 'Devant la porte, il y a une lanterne éteinte… et une cloche. Et si on les réveillait, avec notre magie ?'], [1, 'Toi la lanterne, moi la cloche.']], i: REVEIL, f: [[0, 'Regarde l’horloge, là-haut. 3 h 07.'], [1, '[uneasy] Ma montre aussi. Elle s’est arrêtée quand on a passé la grille.']] },
          { d: [[1, '[uneasy] La cloche… Elle a réveillé quelque chose.'], [0, 'Retourne-toi. Vers la grille.']], i: [[0, 'Dès qu’il est assez près, tu tires. Ça le freine à peine… alors on tire encore, jusqu’au bout.'], [1, 'Et si l’un de nous a mal, il recule, et l’autre prend sa place.']], f: [[1, '[shaken] C’était quoi, ce… cette chose ?'], [0, '[quietly] Je ne sais pas. Il n’avait pas l’air méchant. Il avait l’air d’avoir mal.']] },
          { d: [[1, 'C’est quoi, ce voile tout noir, sur la porte ?'], [0, 'Une ombre. Si on lance nos deux magies en même temps, elle ne tiendra pas.']], i: SCEAU },
          { d: [[0, 'C’est ouvert. On entre ?'], [1, '[nervous laugh] Ensemble. Tu me lâches pas, hein.']] },
        ],
        docs: [['C’est gravé sur la grille.', '[thoughtful] De la lumière, et une cloche… Ça, c’est pour nous deux.', '[thoughtful] Une lumière et une cloche… Toi et moi, quoi.']],
        objs: { hL: ['Un battant chacun… et on tire !', 'J’attrape ce côté. À toi l’autre !'], hR: ['Un battant chacun… et on tire !', 'J’attrape ce côté. À toi l’autre !'], lan: ['La lanterne… Elle n’attend que ma magie.'], bell: [null, 'Une cloche muette. Un peu de magie, et elle va chanter.'] },
        bla: [[[1, 'Tu crois qu’on nous regarde, depuis les fenêtres ?'], [0, '[whispers] Il n’y a personne, Sacha. C’est fermé depuis 1987.'], [1, 'C’est pas ce que j’ai demandé.']]],
      },
      'a1-2': {
        pas: [
          { d: [[0, 'Ah, je pense qu’il faut appeler les enfants, dans l’ordre des portraits.'], [1, 'Moi, je tire les sonnettes. Et toi, tu me dis l’ordre.']], n: 'Elle ne bouge pas. Les sonnettes ne répondent qu’à toi, Sacha.', i: [[0, 'À gauche du hall, dans le parloir, je vois des chiffres pâles au-dessus des portraits. Je te les dicte.'], [1, 'Les quatre cordons sont à droite, dans la loge. Vas-y, je t’écoute.']], f: [[1, '[whispers] Écoute… Quatre sonnettes ont répondu, tout là-haut.'], [0, '[whispers] Et des pas. Des petits pas.']] },
          { d: [[1, '[whispers] Quelqu’un approche… C’est tout petit.'], [0, 'N’aie pas peur. Tu vises, un seul coup de magie, et il s’apaise.']], f: [[0, '« Pas en haut »… Qu’est-ce qu’il y a, en haut ?'], [1, 'Justement. J’ai pas envie de le savoir.']] },
          { d: [[0, 'Cette grille, il faut la lever. L’un tient la manivelle, l’autre passe dessous.'], [1, 'Et celui qui passe la bloque, de l’autre côté. Malin.']], i: [[1, 'La manivelle est au fond du hall, à droite. L’un de nous la tient…'], [0, '…et l’autre passe sous la grille, et baisse le levier, juste derrière.']] },
          { d: [[1, 'La porte du vestiaire est ouverte. On y va ensemble ?'], [0, 'Toujours.']] },
        ],
        docs: [['Un vieux journal. Du 15 novembre 1987.', '[quietly] Main dans la main… Pourquoi ça me serre le cœur ?', '[uneasy] Deux enfants, main dans la main. J’ai déjà rêvé de ça.'], ['Le règlement du soir.', 'Dans l’ordre des portraits… C’est ça qu’il faut faire !', 'L’ordre des portraits ! Voilà ce qu’il faut faire.']],
        objs: { b1: [null, 'Lucie.'], b2: [null, 'Bastien.'], b3: [null, 'Margot.'], b4: [null, 'Rémi.'], winch: DIT.manivelle, cale: DIT.cale },
        bla: [[[0, '[hushed] Tous ces portraits… On dirait qu’ils nous suivent des yeux.'], [1, 'Merci. Maintenant, je vois plus que ça.']]],
      },
      'a1-10': {
        pas: [
          { d: [[1, '[whispers] Camille… Le mannequin, là. Il avait pas le bras levé.'], [0, '[whispers] Ne le quitte pas des yeux. Je crois qu’ils n’avancent que quand personne ne regarde.']], i: [[0, 'Tant que l’un de nous les regarde, ils ne bougent pas. On peut marcher à reculons.'], [1, 'Toi tu surveilles la gauche, moi la droite. Et on recule jusqu’à la porte du fond.']], c: ['[gasps] Elle m’a touchée ! Je me retrouve à l’entrée.', '[gasps] Il m’a frôlé ! Je suis revenu à l’entrée.'], f: [[1, '[shaky] Dis-moi qu’ils nous suivent pas dans l’autre pièce.'], [0, '[uneasy] Alors… retourne-toi doucement.']] },
          { d: [[0, 'Trois socles, devant trois miroirs. Elles ont l’habitude d’y monter.'], [1, 'Donc on se met derrière un socle, on tourne le dos… et on la laisse venir ? [nervous laugh] Super idée.']], i: [[1, 'Le socle doit être entre elle et nous. On ne regarde pas, elle monte dessus…'], [0, '…et là, on la regarde. Une fois prise, elle ne redescend plus.']], c: ['[gasps] Trop tard, elle était déjà sur moi !', '[gasps] J’ai regardé trop tard !'], f: [[0, '[relieved] Elles ne bougent plus. On dirait presque qu’elles sont contentes.'], [1, 'Agathe avait raison, depuis le début. Personne ne l’a crue.']] },
          { d: [[1, 'La machine à coudre lève le rideau de fer. Mais pour la faire tourner, il faut lui tourner le dos, à cette pièce.'], [0, 'L’un coud, l’autre veille. Et si je crie, tu lâches tout.']], i: [[0, 'Celui qui veille doit tourner la tête sans arrêt. Ils arrivent de partout.'], [1, 'Si on lâche la machine, elle ne perd rien. On reprend là où on en était.']], c: ['[gasps] Dans mon dos ! Elle était dans mon dos !', '[gasps] Il était juste derrière moi !'], f: [[1, '[excited] Le rideau est levé ! Vite !'], [0, '[uneasy] Sacha… la lumière. Elle baisse.']] },
          { d: [[0, '[urgent] Si tout s’éteint, lance ta magie ! Ça éclaire un instant, et ça les fige !'], [1, 'Chacun son tour, alors. Comme ça, il ne fait jamais noir longtemps.']], i: [[1, 'Quand c’est allumé, on avance. Quand ça s’éteint, on s’arrête, et on lance nos magies.'], [0, 'Le chemin tourne entre les manteaux. La sortie est tout au fond.']], c: ['[gasps] Des doigts en bois… sur mon épaule !', '[gasps] Dans le noir, j’ai senti une main !'], },
        ],
        docs: [['Un cahier. « Cahier des peurs ».', '[horrified] Elle notait leurs peurs… une par enfant. Et elle s’en servait.', '[uneasy] Page un. Il y en a combien, des pages ?'], ['Une petite étiquette, cousue de travers.', '[softly] Merci, Agathe.', '[softly] Agathe nous a laissé la solution. Maligne.']],
        objs: { coud: ['Je couds. Surveille-les, s’il te plaît.', 'Je couds. Et toi, tu les lâches pas des yeux.'] },
        bla: [[[1, '[whispers] Si l’un d’eux me dit bonjour, je démissionne.'], [0, '[stifled laugh] De quoi ?'], [1, 'De tout.']]],
      },
      'a1-18': {
        pas: [
          { d: [[1, 'Ça sent la mer.'], [0, 'La mer est à cent kilomètres.']], i: [[0, 'La grille se lève avec ce levier.']] },
          { d: [[1, '[urgent] Derrière nous. Ça monte. Cours !'], [0, '[urgent] Reste avec moi ! Plus on s’éloigne, plus elle va vite !']], i: [[1, 'Aux carrefours, une main brille au-dessus de la bonne route. Une fois pour moi, une fois pour toi.'], [0, 'Dis-moi où aller, et je te suis !']], c: ['[breathless] Elle nous a rattrapés. On recommence, ensemble.', '[breathless] Elle nous a rattrapés. On recommence, ensemble.'], v: [['[shouting] À gauche !', '[shouting] À gauche !'], ['[shouting] À droite !', '[shouting] À droite !'], ['[shouting] Tout droit !', '[shouting] Tout droit !']] },
          { d: [[0, '[urgent] La vanne ! Prends l’autre volant !']], i: [[1, 'Il faut les tourner tous les deux en même temps.']], f: [[1, '[relieved] Fermée.'], [0, '[whispers] Écoute. Elle appelle quelqu’un.']] },
          { d: [[1, 'Deux portes. Une pour chacun.']], i: [[0, 'On se verra à travers la grille.']] },
          { d: [[0, '[urgent] La vanne a cédé ! Cours !'], [1, '[urgent] Ton levier ouvre ma grille. Le mien ouvre la tienne !']], i: [[0, 'Je tire, tu passes, tu tires, je passe !']], c: ['[breathless] Encore une fois. N’oublie pas mon levier.', '[breathless] Encore une fois. N’oublie pas mon levier.'] },
          { d: [[0, '[scared] C’est fermé. On ne peut plus courir.'], [1, '[softly] Attends-moi. C’est ça qu’elle dit, depuis le début.']], i: [[1, 'Viens contre moi. On se retourne, et on l’attend.'], [0, 'Elle ne nous chasse pas. Elle essaie de nous rejoindre.']], c: ['[softly] Ne la fuis plus. Regarde-la.', '[softly] Ne la fuis plus. Regarde-la.'], f: [[0, '[moved] Elle s’est arrêtée à nos pieds.'], [1, '[softly] On ne te laisse pas derrière, Jeanne.']] },
          { d: [[0, 'Les neuf pages. Les neuf peurs.'], [1, 'Maintenant, on peut monter les chercher.']] },
        ],
        docs: [['La page de Jeanne.', '[softly] Attendez-moi… Personne ne s’est retourné.', '[softly] Attendez-moi… Personne ne s’est retourné.']],
        objs: { lA: ['Je lève la grille ?', 'Je lève la grille ?'], va: ['Le volant de gauche.', 'Le volant de gauche.'], vb: ['Le volant de droite.', 'Le volant de droite.'], l0: ['Un levier.', 'Un levier.'], l1: ['Un levier.', 'Un levier.'], l2: ['Un levier.', 'Un levier.'], l3: ['Un levier.', 'Un levier.'] },
        bla: [],
      },
      'a1-17': {
        pas: [
          { d: [[0, 'Un studio de photo. Tout est prêt, on dirait qu’ils attendent quelqu’un.'], [1, '[uneasy] J’entends des pieds nus. Là, à côté de toi.']], i: [[0, 'Il n’y a personne… Prends une photo, pour voir.']], f: [[0, '[startled] Sur la plaque, regarde ! Il y a un enfant.'], [1, '[whispers] Et là, devant nous, il n’y a rien du tout.']] },
          { d: [[1, 'Bastien l’avait compté, lui. Un élève de trop, sur la photo.'], [0, '[softly] Il est en chemise. Il doit avoir froid.']], i: [[0, 'Il y a des habits, au laboratoire. Si on l’habille, on le verra !'], [1, 'Toi, tu prends un habit. Moi, je prends la photo, et je te dis sur quelle croix il est.'], [0, 'Après l’éclair, il ne bouge plus pendant dix secondes. Il croit qu’il pose.'], [1, 'Il faut les trois. Un seul, il le fait disparaître avec lui.']], c: ['[shivering] Il m’a soufflé dans le cou !', '[shivering] Il m’a soufflé dans le cou !'], f: [[0, '[delighted] Oh… il est tout beau.'], [1, '[softly] Et on le voit, maintenant. Enfin, on voit son manteau.']] },
          { d: [[0, 'Il s’est mis au milieu du tapis. Il attend la photo de famille.'], [1, 'Il ne manque que nous.']], i: [[1, 'Je lance le retardateur, et on court. On a neuf secondes.'], [0, 'Ne bouge plus ! Souris !']], f: [[0, '[moved] Regarde la plaque. Ils sont tous venus.'], [1, '[softly] Et lui, il a un visage.']] },
          { d: [[1, '[softly] Personne n’est de trop, sur celle-là.'], [0, 'On la laisse ici. C’est leur photo.']] },
        ],
        docs: [['La page de Bastien.', '[softly] Un élève de trop. Moi, je crois qu’il en manquait un.', '[softly] Un élève de trop. Moi, je crois qu’il en manquait un.']],
        objs: { c1: ['Je prends une photo ?', 'Je prends une photo ?'], c2: ['Je prends une photo ?', 'Je prends une photo ?'], c3: ['Le retardateur.', 'Le retardateur.'], h0: ['Un petit chapeau.', 'Un petit chapeau.'], h1: ['Une écharpe rouge.', 'Une écharpe rouge.'], h2: ['Un manteau d’enfant.', 'Un manteau d’enfant.'], ...Object.fromEntries([0, 1, 2, 3, 4, 5, 6, 7].map(n => ['ici' + n, ['Il est là ?', 'Il est là ?']])) },
        bla: [],
      },
      'a1-16': {
        pas: [
          { d: [[1, 'Une salle ronde, et rien dedans. Juste une lampe éteinte.'], [0, 'Moi, les lampes éteintes, je ne peux pas.']], i: [[1, 'Va l’allumer. C’est ton rayon.']], f: [[0, '[relieved] Voilà. C’est joli, regarde, on a des ombres de géants.'], [1, '[uneasy] J’en compte trois.']] },
          { d: [[0, '[nervous] Un loup ! Il est sur le mur. Il n’est nulle part ailleurs.'], [1, 'Le loup de Lucie. Il mange les ombres. Alors ne lui laisse pas la tienne.']], i: [[0, 'Sa comptine ! La lune se lève, l’agneau s’endort, la maison ferme sa porte.'], [1, 'Les boîtes changent d’image quand on tourne la manivelle.'], [0, 'S’il approche, vise le mur. La lumière le fait fuir, ton diapason aussi.'], [1, 'Et derrière un pilier, on n’a plus d’ombre du tout.']], c: ['[shivering] Il a mordu mon ombre… J’ai froid partout.', '[shivering] Il a mordu mon ombre… J’ai froid partout.'], f: [[0, '[softly] La lune, l’agneau, la maison.'], [1, '[tense] Et le loup reste dehors. Avec nous.']] },
          { d: [[1, 'Il y a une cage, suspendue devant la lampe. Si elle tombe, son ombre tombe aussi.'], [0, '[nervous] Donc il faut quelqu’un pour l’attirer juste là. Je sens que c’est moi.']], i: [[1, 'Mets ton ombre sur le mur, en face de la cage. Quand il est dessus, je tire le levier.'], [0, 'Reste bien derrière le pilier, qu’il ne voie que moi.']], c: ['[shivering] Raté. Et il fait froid.', '[shivering] Raté. Et il fait froid.'], f: [[0, '[surprised] On l’a eu !'], [1, '[softly] Attends… Il rapetisse.']] },
          { d: [[0, '[moved] Ce n’est qu’un chiot. Il avait peur tout seul, sur son grand mur.'], [1, '[softly] Personne ne lui a jamais fait d’ombre à suivre.']], i: [[0, 'On rouvre la cage ? Le levier, encore.']], f: [[0, '[laughs softly] Il court après mon ombre !'], [1, '[amused] Il veut jouer. Il ne mord plus.']] },
          { d: [[1, 'Et la porte de la maison s’est ouverte. La vraie.'], [0, '[softly] Allez, le loup. Tu peux rentrer, toi aussi.']] },
        ],
        docs: [['La page de Lucie.', '[softly] La lune, l’agneau, la maison… et le loup reste dehors.', '[softly] La lune, l’agneau, la maison… et le loup reste dehors.']],
        objs: { lan: ['Je l’allume.', 'Je l’allume.'], f0: ['Une boîte à images.', 'Une boîte à images.'], f1: ['Une boîte à images.', 'Une boîte à images.'], f2: ['Une boîte à images.', 'Une boîte à images.'], lev: ['Le levier de la cage.', 'Le levier de la cage.'] },
        bla: [],
      },
      'a1-15': {
        pas: [
          { d: [[0, 'Une bibliothèque. Regarde tous ces livres…'], [1, '[whispers] Pourquoi tu parles fort ? On chuchote, dans une bibliothèque.']], i: [[1, 'Il y a un registre, sur le comptoir. Ouvre-le.']], f: [[0, '[curious] Un seul lecteur, toute l’année. Rémi. Trois tomes de la même histoire.'], [1, '[softly] Et il ne les a jamais rendus.']] },
          { d: [[0, '[whispers] Les lumières ! Ma lanterne s’est éteinte.'], [1, '[whispers] Attends, écoute. Quand on fait du bruit, on voit. Mais lui aussi, il nous entend.']], i: [[1, 'Mon diapason montre toute la pièce. Après, il faut vite changer de place.'], [0, 'Ma lanterne se rallume un instant. Elle, au moins, elle ne fait pas de bruit.'], [1, '[whispers] Tu entends sa canne ? Tant qu’elle est loin, on peut marcher. Mais on ne court pas.']], c: ['[whispers, startled] Il m’a dit chut… et il m’a raccompagnée à la porte.', '[whispers, startled] Il m’a dit chut… et il m’a raccompagné à la porte.'], f: [[0, '[whispers] Les trois tomes… Attends. Le dernier s’arrête au milieu d’une phrase.'], [1, '[whispers] Il manque la fin. Comme par hasard.']] },
          { d: [[1, '[whispers] Elle est dans l’armoire, près de l’entrée. Fermée à clé.'], [0, '[whispers] Et la clé, c’est lui qui la garde. Il ne bouge plus.']], i: [[1, 'Les pendules ! J’en fais sonner une, il y va. Et toi, tu prends la clé.'], [0, '[whispers] La clé tinte à chaque pas. Il va l’entendre, alors on ne traîne pas.']], c: ['[whispers, startled] Encore chut… et il a repris sa clé.', '[whispers, startled] Encore chut… et il a repris sa clé.'], f: [[0, '[whispers] Le dernier tome. La suite !'], [1, '[whispers] Il ne cherche pas à nous attraper. Il cherche… quelqu’un qui lise.']] },
          { d: [[0, '[softly] La suite. Rémi disait qu’il attendait la suite.'], [1, '[nervous] Alors on la lit. Pour de vrai, à voix haute. Toi d’abord.']], i: [[0, 'Je pose les mains sur le livre, et je lis. Après, c’est ta page.']], l: [[0, '[reading aloud, gentle storytelling] Il était une fois un vieux monsieur qui avait lu tous les livres du monde.'], [1, '[reading aloud, gentle storytelling] Un soir, ses yeux se fatiguèrent, et les pages devinrent toutes blanches.'], [0, '[reading aloud, gentle storytelling] Alors il s’assit dans le noir, et il tendit l’oreille. Mais les livres ne parlent pas tout seuls.'], [1, '[reading aloud, gentle storytelling] Un petit garçon s’approcha. Il ne savait pas très bien lire. Il lut quand même.'], [0, '[reading aloud, gentle storytelling] Et à chaque mot, une lampe se rallumait, quelque part dans la maison.'], [1, '[reading aloud, gentle storytelling, slowly] Et le vieux monsieur sourit. Il connaissait la fin. Mais personne ne la lui avait jamais lue.']], f: [[1, '[whispers] Il sourit. Pour de vrai.'], [0, '[moved] Bonne nuit, Monsieur.']] },
          { d: [[1, '[softly] On laisse les livres sur la table. Au cas où Rémi reviendrait.'], [0, 'La porte du fond est ouverte.']] },
        ],
        docs: [['La page de Rémi.', '[curious] Il attend la suite… la suite de quoi ?', '[uneasy] Un monsieur sans yeux, qui entend tout. Ça promet.']],
        objs: { reg: ['Je l’ouvre ?', 'Je l’ouvre ?'], ...Object.fromEntries([1, 2, 3].map(n => ['v' + n, ['[whispers] Un des livres de Rémi !', '[whispers] Un des livres de Rémi !']])), v4: ['[whispers] La fin de l’histoire…', '[whispers] La fin de l’histoire…'], cl: ['[whispers] La clé !', '[whispers] La clé !'], pa: ['Une pendule. Ça, ça s’entend.', 'Une pendule. Ça, ça s’entend.'], pb: ['Une pendule. Ça, ça s’entend.', 'Une pendule. Ça, ça s’entend.'], pc: ['Une pendule. Ça, ça s’entend.', 'Une pendule. Ça, ça s’entend.'], arm: ['L’armoire vitrée. Il y a un livre, dedans.', 'L’armoire vitrée. Il y a un livre, dedans.'], l0: ['À moi de lire.', null], l1: [null, 'À moi de lire.'] },
        bla: [],
      },
      'a1-14': {
        pas: [
          { d: [[1, 'Les bains. C’est plein à ras bord. On fait comment ? On nage ?'], [0, '[shivers] Dans cette eau-là ? Sûrement pas. Essaie ton diapason.']], i: [[0, 'Sacha, vise l’eau et lance ton diapason. Elle gèle.'], [1, 'La glace ne tient pas longtemps. Dès qu’elle craque, on file.']], c: ['[shivers] Brrr ! Je suis tombée… et me voilà au bord. Bizarre.', '[shivers] Brrr ! Je suis tombé… et me voilà au bord. Bizarre.'], f: [[0, '[relieved] On a marché sur l’eau !'], [1, '[uneasy] Dis… tu as vu ? Il y a quelque chose qui est passé dessous.']] },
          { d: [[0, '[whispers] Il y a quelqu’un, sous la surface. Avec de longs cheveux.'], [1, '[whispers] Elle suit nos pas. Quand on marche sur la glace, elle vient.']], i: [[1, 'Je gèle un passage. Toi, tu vas tirer la chaîne.'], [0, 'Ma lumière l’attire. Je peux l’envoyer ailleurs avant de traverser.'], [1, 'Si ça cogne sous nos pieds, il ne faut pas rester là.']], c: ['[gasps, shivers] La glace a cédé ! Et… quelqu’un m’a poussée jusqu’au bord.', '[gasps, shivers] La glace a cédé ! Et… quelqu’un m’a poussé jusqu’au bord.'], f: [[0, '[relieved] La troisième chaîne ! L’eau s’est calmée.'], [1, '[softly] Mais elle, elle est encore là.']] },
          { d: [[1, 'La porte du fond est gelée de l’intérieur. C’est elle qui la tient fermée.'], [0, '[softly] Alors il faut lui parler. Je l’attire, et toi, tu l’arrêtes.']], i: [[0, 'Je pose ma lumière sur l’eau, elle vient. À ce moment-là, tu gèles.'], [1, 'Une fois qu’elle est prise dans la glace, éclaire-la encore.']], c: ['[shivers] Encore au bord. Elle m’a remontée.', '[shivers] Encore au bord. Elle m’a remonté.'], f: [[0, '[moved] Elle a ouvert les yeux. Elle ne voulait noyer personne…'], [1, '[softly] C’est elle qui remontait les enfants. À chaque fois. Et nous aussi.']] },
          { d: [[0, '[softly] Merci, Madame. On le dira à Margot.'], [1, 'La porte est ouverte. Viens, on va se sécher.']] },
        ],
        docs: [['Encore une page du cahier.', '[uneasy] Une dame qui nage sous l’eau. Et on l’a forcée à y retourner, la petite.', '[nervous] Le grand bassin… c’est la porte d’à côté, ça.'], ['Un registre tout gondolé.', '[curious] Quatre enfants tombés, et quatre enfants retrouvés au bord.', '[whispers] Alors qui les a sortis de l’eau ?']],
        objs: Object.fromEntries([0, 1, 2].map(n => ['c' + n, ['Je tire la chaîne ?', null]])),
        bla: [[[1, '[amused] Techniquement, on est en train de faire du patin.'], [0, '[laughs softly] Techniquement, j’ai surtout très peur.']]],
      },
      'a1-13': {
        pas: [
          { d: [[0, 'Une salle de classe. Enfin… ce qu’il en reste.'], [1, '[uneasy] Viens voir, la photo au mur. On dirait… on dirait qu’elle bouge.']], i: [[1, 'Pose la main dessus. Un seul de nous deux, l’autre reste là.']], f: [[0, '[gasps] Attends… tu es où ?'], [1, '[amazed] Je t’entends ! Je te vois, même. Mais tout transparent.']] },
          { d: [[1, 'La même classe, mais pas la même année. D’un côté, 1987. De l’autre, aujourd’hui.'], [0, '[curious] Un gland, et trois pots. Si on le plante là-bas… il a eu quarante ans pour pousser.']], i: [[0, 'Un arbre a besoin de lumière. Aujourd’hui, il y a un trou dans le toit : le pot est juste en dessous.'], [1, 'Celui qui est resté voit le trou. Il faut le dire à l’autre.']], f: [[1, '[laughs, amazed] Un chêne ! Un chêne entier, dans la classe !'], [0, 'Et une clé, sur la branche. Merci, le chêne.']] },
          { d: [[0, 'Le plafond est tombé, on ne passe plus. Mais en 1987, il tient encore.'], [1, 'Et il y a une grosse armoire. Si elle avait été sous la bonne poutre…']], i: [[1, 'Aujourd’hui, on voit la poutre cassée. C’est là qu’il faut pousser l’armoire.'], [0, 'Trois croix par terre, trois places. Une seule est sous la poutre cassée.']], f: [[0, '[relieved] Les gravats… ils ne sont jamais tombés.'], [1, '[softly] On vient de réparer le plafond avec quarante ans d’avance.']] },
          { d: [[1, '[whispers] Il y a un maître, dans la salle d’étude. En 1987. Il n’a pas… il n’a pas de visage.'], [0, '[whispers] Et aujourd’hui, on ne voit personne. Juste des traces de craie qui avancent toutes seules.']], i: [[0, 'Celui qui le voit guide l’autre. Et s’il lève le doigt à un pupitre, le Maître vient.'], [1, 'Trois punitions à effacer, aux murs. Dès qu’il s’éloigne, on y va.']], c: ['[gasps] Un coup de règle sur la table… et je suis revenue au début.', '[gasps] Un coup de règle sur la table… et je suis revenu au début.'], f: [[1, '[relieved] Toutes effacées. Tu entends ? Les enfants rangent leurs affaires.'], [0, 'Il n’a plus personne à punir.']] },
          { d: [[0, 'Une empreinte de main, à la craie. Il y en a une aussi en 1987, juste au même endroit.'], [1, 'Alors chacun la sienne, en même temps.']], i: [[1, 'Pose ta main sur l’empreinte, et garde-la.']], f: [[0, '[gasps] Oh ! On a échangé !'], [1, '[amazed] À mon tour, à ton tour. C’est toi qui as l’autre année, maintenant.']] },
          { d: [[1, '[whispers] Le soir tombe, en 1987. Et là-bas, dans le noir, on ne voit plus le Maître.'], [0, '[whispers] Mais ses pas, eux, on les voit encore d’aujourd’hui. C’est à l’autre de guider.']], i: [[0, 'Taper sur un radiateur, ça s’entend jusqu’en 1987. Il ira voir.'], [1, 'Il faut revenir dans la première salle, jusqu’à la photo de classe.']], c: ['[gasps] Je l’ai frôlé. Il m’a remise dans son bureau.', '[gasps] Je l’ai frôlé. Il m’a remis dans son bureau.'], f: [[0, '[relieved] Te revoilà ! En vrai. Pas transparent du tout.'], [1, '[softly] Regarde la photo… Il y a deux grands de plus, au dernier rang. C’est nous.']] },
          { d: [[0, 'La porte de la cour est ouverte. On y va ?'], [1, '[amused] Dis au revoir à ton arbre.']] },
        ],
        docs: [['Le cahier des peurs.', '[uneasy] Un maître sans visage… et personne ne l’a cru.', 'Lever le doigt. Ça, c’est peut-être utile.'], ['Une rédaction, à l’encre violette.', '[softly] Hors sujet ? Il avait tout juste, oui !', '[amazed] Deux grands. Il parle de nous, là.']],
        objs: { photo: ['Je la touche ?', 'Je la touche ?'], photo2: ['Vite, la photo !', 'Vite, la photo !'], cle: ['Une clé !', 'Une clé !'], ...Object.fromEntries([0, 1, 2].flatMap(n => [['g' + n, ['Je le plante ici ?', 'Je le plante là ?']], ['m' + n, ['Je la pousse ici ?', 'Je la pousse là ?']], ['l' + n, ['« Je ne dirai plus que je vois des choses. » Cent fois.', '« Je ne dirai plus que je vois des choses. » Cent fois.']]])), ...Object.fromEntries([0, 1, 2, 3].flatMap(n => [['e' + n, ['Je lève le doigt ?', 'Je lève le doigt ?']], ['r' + n, ['Je tape dessus ?', 'Je tape dessus ?']]])), ma: ['Une petite main d’enfant…', 'Une petite main d’enfant…'], mb: ['Une petite main d’enfant…', 'Une petite main d’enfant…'] },
        bla: [[[0, '[curious] Dis, ça sent quoi, en 1987 ?'], [1, '[amused] La craie, la cire… et la soupe aux poireaux.']]],
      },
      'a1-12': {
        pas: [
          { d: [[1, 'Oh, une maison de poupées. Les pièces sont rondes… et elles tournent.'], [0, '[uneasy] Et derrière cette petite porte, regarde. C’est la même. En grand.']], i: [[0, 'Celui qui reste tourne les pièces sur la maquette. L’autre avance dans la vraie maison.'], [1, 'On passe d’une pièce à l’autre quand les deux portes se touchent.']], g: ['[amazed] Sacha… lève la main. [gasps] Tu es… immense !', '[amazed] Camille ? Je te vois. [gasps] Tu es… gigantesque !'], f: [[0, '[relieved] C’est traversé ! Et il y a une autre maquette, de ce côté.'], [1, '[whispers] Euh… la petite poupée, dans la maquette. Elle vient de se lever.']] },
          { d: [[0, '[tense] Elle a avancé d’une pièce. En même temps que la maison.'], [1, 'Elle ne bouge que quand on tourne. Alors on réfléchit avant de tourner.']], i: [[1, 'On peut lui fermer une porte au nez, en tournant sa pièce.'], [0, 'Tant qu’on ne tourne rien, elle attend. Prends ton temps.']], c: ['[gasps] Elle m’a prise par la main… et elle m’a remise au début !', '[gasps] Elle m’a pris par la main… et elle m’a remis au début !'], g: ['[amazed] D’ici, tu es un vrai géant, tu sais.', '[amazed] D’ici, tu es une vraie géante, tu sais.'], f: [[1, '[relieved] Tous les deux du bon côté.'], [0, '[softly] Et elle, elle est toute seule là-dedans.']] },
          { d: [[0, '[softly] Elle cherche sa place, c’est tout. Il y a un petit lit rose, en haut à gauche.'], [1, 'On l’y emmène. Je tourne les pièces bleues, et toi, les dorées.']], i: [[1, 'Elle avance toujours tout droit, et elle ne fait demi-tour que si elle est coincée.'], [0, 'Il faut lui laisser une seule porte ouverte. La bonne.']], c: ['[gasps] Elle m’a remise à ma place !', '[gasps] Elle m’a remis à ma place !'], f: [[0, '[whispers] Elle s’est couchée. Elle a fermé les yeux.'], [1, '[whispers] Dors bien, Mademoiselle.']] },
          { d: [[1, 'La porte du fond s’est ouverte. On y va, sur la pointe des pieds.'], [0, '[whispers] Tu crois que quelqu’un nous regarde, nous aussi, par le toit ?']] },
        ],
        docs: [['Le cahier, encore.', '[uneasy] « Qui le lui a dit ? » Ça veut dire que c’était vrai.', '[nervous] Une grande main… J’aime pas du tout cette idée.'], ['Une carte rose, avec de la dentelle.', '[softly] Une petite place, en haut à gauche. Merci, Céline.', 'En haut à gauche. C’est noté.']],
        objs: Object.fromEntries(['q', 'k'].flatMap(l => [...Array(9)].map((_, n) => [l + n % 3 + (n / 3 | 0), ['Je tourne ?', 'Je tourne celle-là ?']]))),
        bla: [[[1, '[whispers] Si je te mets dans ma poche, tu crois que ça marche ?'], [0, '[laughs softly] N’essaie même pas.']]],
      },
      'a1-11': {
        pas: [
          { d: [[0, '[whispers] Stop. Quelqu’un marche, avec une lumière.'], [1, '[whispers] C’est pas quelqu’un, Camille. Regarde sa tête… C’est une lanterne.']], i: [[1, 'J’entends ses clés tinter. Quand ça se rapproche, on se cache dans une penderie.'], [0, 'On peut aussi la suivre, dans son dos. Elle éclaire seulement devant elle.']], c: ['[gasps] Elle m’a vue ! Elle m’a… reconduite à la porte.', '[gasps] Elle m’a vu. Elle m’a ramené, comme un gamin.'], f: [[0, '[whispers] On est passés.'], [1, '[whispers] Il y en a une autre, là. Et elle a une clé dans le dos.']] },
          { d: [[1, '[whispers] La clé, dans son dos… Il nous la faut.'], [0, '[whispers] Il y a une sonnette de chaque côté. L’un sonne et se cache. L’autre passe derrière elle, et décroche la clé.']], i: [[0, 'Quand on sonne, elle va voir. Elle reste un moment le nez contre le mur. C’est là qu’il faut y aller.'], [1, 'Il faut arriver par derrière, tout près, et prendre la clé d’un geste.']], c: ['[gasps] Raté… Elle s’est retournée !', '[gasps] Raté, elle m’a vu !'], f: [[1, '[whispers, excited] Je crois qu’on l’a !'], [0, '[whispers] La porte du fond. Sans courir.']] },
          { d: [[1, '[whispers] Deux. Et elles sont rouges, celles-là.'], [0, '[whispers] Elles vont plus vite. Une penderie après l’autre. On ne se presse pas.']], i: [[0, 'Quand elle s’éloigne, on avance d’une penderie. Quand elle revient, on y est déjà.'], [1, 'On peut changer de côté, par les passages du milieu.']], c: ['[gasps] Rouge… Tout est devenu rouge !', '[gasps] Elle m’a eu, la rouge !'], f: [[1, '[startled whisper] Camille… elle est juste derrière nous.'], [0, '[steady] Alors on arrête de fuir.']] },
          { d: [[0, '[steady] Simon l’avait rêvée pour avoir moins peur. Regarde-la, Sacha. En face. Avec moi.'], [1, '[scared but brave] Je la regarde. Je bouge pas.']], i: [[0, 'Il faut la regarder tous les deux, en même temps, sans détourner les yeux.'], [1, 'C’est la lanterne qu’il faut fixer. Droit dedans.']], f: [L('La Veilleuse', 'Ils avaient peur du noir. Alors je restais. On m’a dit de chercher ceux qui se lèvent. Moi, je voulais seulement leur laisser une lumière.', 'a1_veil1'), [1, '[softly] Elle s’est adoucie. On dirait… une vraie veilleuse.'], [0, '[moved] C’en était une. C’est la peur qui l’avait rendue méchante.']] },
          { d: [[0, 'Elle nous éclaire la sortie. Viens.'], [1, '[softly] Bonne nuit, madame.']] },
        ],
        docs: [['Encore une page du cahier.', '[angry] Un petit garçon demande une lumière, et elle, elle en fait un gardien.', '« Accordé : qu’elle marche »… Qui écrit des choses pareilles ?'], ['Une consigne, pour la nuit.', 'Elle va voir quand on sonne. Voilà notre chance.', 'Les sonnettes, et la clé dans son dos. J’ai compris.']],
        objs: { ...Object.fromEntries(['a1', 'a2', 'a3', 'a4', 'a5', 'a6', 'a7', 'a8', 'a9', 'a10', 'a11', 'a12'].map(k => [k, ['Une penderie. Je pourrais me cacher là.', 'Une penderie. On peut s’y cacher.']])), b1: ['Je sonne, et je file.', 'Je sonne, et je me cache.'], b2: ['Je sonne, et je file.', 'Je sonne, et je me cache.'], cle: ['[whispers] La clé… doucement.', '[whispers] La clé… tout doucement.'] },
        bla: [[[1, '[whispers] Tu avais une veilleuse, toi, quand tu étais petite ?'], [0, '[whispers] Oui. Un petit champignon. [pause] C’est marrant, je viens de m’en souvenir.']]],
      },
      'a1-3': {
        pas: [
          { d: [[1, '[annoyed] Tous ces métronomes, ça me rend fou… Il faut trouver le bon, et le faire taire.'], [0, 'Attends. Je vois une croix pâle sur certains. On cherche à deux.']], i: [[0, 'Moi, je vois une croix pâle sur certains métronomes.'], [1, 'Et moi, j’en entends battre d’autres. Le bon, c’est celui qui a la croix, et qui bat.']], f: [[0, '[relieved] Enfin… le silence.'], [1, '[whispers] Non. Dans la pièce d’à côté… une boîte à musique vient de se remonter toute seule.']] },
          { d: [[1, 'Cette chanson… Je crois qu’il faut la rejouer au piano.'], [0, 'Toi, tu l’écoutes. Moi, je joue.']], i: [[1, 'La boîte à musique est dans le cabinet. Elle fait vibrer cinq signes : je te donne l’ordre.'], [0, 'Et moi, je vois les signes sur les touches du piano. Dicte, je joue.']], f: [[0, '[softly] Elle est allée jusqu’au bout.'], [1, 'Ça devait faire longtemps.']] },
          { d: [[1, '[whispers] Il y en a deux, derrière nous… Ils écoutaient la chanson.'], [0, 'Doucement. Un peu de magie, et ils se rendorment.']], f: [[0, 'Elle pleure, quand on joue cette chanson… Ça pourrait nous servir.']] },
          { d: [[0, 'On emporte la boîte à musique. Je sens qu’on en aura besoin.'], [1, 'Elle est dans le cabinet. On la prend, et on file.']] },
          { d: [[0, 'L’escalier… Le dortoir doit être là-haut.'], [1, 'J’ai pas très envie. Mais avec toi, ça va.']] },
        ],
        docs: [['Le journal de Mme Orsel.', '[sadly] Elle a arrêté l’heure… pour garder son fils.', '[sadly] Son petit garçon… Voilà pourquoi il est toujours 3 h 07.']],
        objs: { piano: DIT.piano, box: ['[curious] Une boîte à musique…', '[hushed] La boîte à musique. Chut, j’écoute.'] },
        choix: { noms: 0, 0: ['Celui-là… il a une croix.', 'Pas de croix, ici.'], 1: ['Celui-là, je l’entends battre.', 'Rien. Celui-là, il est muet.'] },
        bla: [[[0, 'Ma grand-mère avait le même piano. [pause] Enfin… je crois.'], [1, 'Tu dis souvent « je crois ».'], [0, '[troubled] Oui. Je sais.']]],
      },
      'a1-4': {
        pas: [
          { d: [[0, 'Des jouets, dans une malle… Je crois que chacun veut retrouver son lit.'], [1, 'Alors on les rend. Un jouet, un lit.']], i: [[1, 'Quand tu prends un jouet, moi, je l’entends murmurer. Il dit où il dort.'], [0, 'Et moi, je vois un dessin au-dessus de quatre lits. Un jouet, un dessin.']], f: [[0, '[gasps softly] Les couvertures… elles se creusent.'], [1, '[whispers] Comme si quelqu’un venait de se coucher.']] },
          { d: [[1, '[whispers] Ils sont trois. Reste près de moi.'], [0, 'Je ne bouge pas. Un coup de magie chacun, et c’est fini.']], f: [[1, '[shaken] Comment elle connaît mon prénom ?'], [0, '« On a gardé vos lits »… Sacha, regarde. Là-bas.']] },
          { d: [[0, 'Deux lits sont restés faits… avec nos prénoms dessus.'], [1, '[nervously] On s’approche chacun du nôtre. En même temps.']], i: [[1, 'Les deux lits sont au fond du dortoir, côté fenêtres.'], [0, 'Cherche la plaque avec ton prénom, et reste devant. Je fais pareil.']], f: [[0, '[trembling] Sacha… c’était nous. On avait sept ans. On se tenait la main.'], [1, 'Et les neuf autres dormaient, sous leurs masques. On leur a dit…'], [0, '[softly] « On reviendra. On vous le promet. »'], [1, 'Quand on passe la grille, on oublie tout. C’était le prix. On l’a payé tous les deux.']] },
          { d: [[1, 'Derrière l’armoire, il y a un passage. Je m’en souviens, maintenant.'], [0, 'Alors montre-moi.']] },
        ],
        docs: [['Le carnet de nuit de Mme Orsel.', '« Il faudra bien qu’ils reviennent »… Ça, ça ne me plaît pas du tout.', '[uneasy] Deux qui se sont sauvés. Et elle les attend toujours.']],
        objs: { t1: ['Un ours en peluche.', 'Un ours en peluche.'], t2: ['Un petit bateau.', 'Un petit bateau.'], t3: ['Une toupie.', 'Une toupie.'], t4: ['Un soldat de plomb.', 'Un soldat de plomb.'], p1: DIT.pose, p2: DIT.pose, p3: DIT.pose, p4: DIT.pose, c1: ['[hushed] C’est mon prénom, sur ce lit.'], c2: [null, '[hushed] Mon prénom. Sur ce lit.'] },
        bla: [[[1, '[hushed] Onze lits. Et pas un bruit.'], [0, '[whispers] Si. Écoute bien. Ils respirent.']]],
      },
      'a1-6': {
        pas: [
          { d: [[0, '[hushed] Un couloir condamné… Il n’est sur aucun plan.'], [1, '[whispers] Des masques aux murs. Et rien pour se cacher.']], i: [[0, 'On reste au milieu du couloir : on le verra arriver de loin.'], [1, 'Tire dès qu’il est assez près, et ne t’arrête plus.']], f: [[1, '[shaken] Elle portait une chemise de nuit. Comme les enfants.'], [0, 'Viens. Je veux comprendre d’où ils sortent.']] },
          { d: [[1, '[hushed] Chut… Tu entends ? Quelque chose bat. Comme un petit cœur, dans une boîte.'], [0, 'Il y en a dans chaque pièce, des boîtes. Guide-moi, je les ouvre.']], i: [[1, 'Ça bat de plus en plus vite quand on s’approche de la bonne.'], [0, 'Et moi, de tout près, je la vois luire. Il y en a deux à trouver.']], f: [[0, '[amazed] Tu as vu ? Une lumière s’est envolée… et j’ai entendu rire.'], [1, 'C’était un cri, enfermé là-dedans. On vient de le libérer.']] },
          { d: [[1, '[urgent] Celui-là n’est pas content. Dans le couloir, vite !'], [0, 'Dos à dos !']], i: [[0, 'Au milieu du couloir, on voit des deux côtés.'], [1, 'Et tant qu’il court, on tire.']], f: [[0, '« Un cri retenu cherche une bouche »… C’est ça, les hurleurs. Les cris qu’elle a volés.'], [1, '[quietly] Alors on ne les tue pas. On les laisse finir.']] },
          { d: [[1, 'La porte du bout est ouverte. Ça descend.'], [0, '[nervous] Évidemment, que ça descend.']] },
        ],
        docs: [['Un cahier, sur l’établi.', '[horrified] Une boîte par cri… Elle a tout gardé.', '[uneasy] Deux boîtes, ouvertes de l’intérieur… Super.']],
        objs: Object.fromEntries(['x1', 'x2', 'x3', 'x4', 'x5', 'x6', 'x7', 'x8'].map(k => [k, ['Une boîte en fer-blanc.', 'Une boîte en fer-blanc.']])),
        bla: [[[1, '[whispers] Tous ces masques… Il y en a un à ma taille.'], [0, 'N’y touche pas.']]],
      },
      'a1-7': {
        pas: [
          { d: [[0, 'Un monte-charge ! Mais il lui faut de la vapeur.'], [1, 'Les tuyaux sont tout de travers. Je tourne les vannes bleues. Toi, les dorées.']], i: [[0, 'La vapeur part de la chaudière, à gauche. Regarde où ça rougeoie, et tourne la vanne juste après.'], [1, 'Et si ça hurle, on lâche tout, et on tire. Les tuyaux ne bougeront pas.']], f: [[1, '[excited] Ça y est ! Ça siffle jusqu’au monte-charge !'], [0, '[laughs] On ferait de bons plombiers.']] },
          { d: [[1, '[hushed] Tout ce bruit… Il y a quelqu’un dans la soute à charbon.'], [0, 'Recule jusqu’à la chaudière. On aura de la place.']], i: [[1, 'Il arrive par le tunnel. Garde tes distances, et tire.'], LACHE(0)], f: [[0, '[out of breath] Ils sont de plus en plus forts.'], [1, 'Oui. Mais nous aussi.']] },
          { d: [[0, 'Le monte-charge. On tient à deux, tu crois ?'], [1, '[amused] Si tu rentres le ventre.']] },
        ],
        docs: [['Le chauffeur a laissé un mot.', 'La cloche de la chapelle les fait taire… Il faut s’en souvenir.', 'Une cloche… Ça, c’est pour moi.']],
        objs: {},
        bla: [],
      },
      'a1-8': {
        pas: [
          { d: [[1, '[whispers] De la musique… Et là-bas, au fond, quelqu’un, le dos tourné.'], [0, '[whispers] On avance tant que ça joue. Et quand ça s’arrête, plus un geste.']], i: [[0, 'C’est comme « un, deux, trois, soleil ». Quand la musique s’arrête, on ne bouge plus du tout.'], [1, 'Il faut atteindre le gramophone, au fond, et l’arrêter.']], f: [[1, '[relieved] Elle a disparu… Plus de musique, plus personne.'], [0, '[uneasy] Sacha… Écoute.']] },
          { d: [[0, '[urgent] Elle revient ! Par la grande porte !'], [1, 'Entre les tables, on la verra courir.']], i: [[0, 'Reste au fond de la salle : ça nous laisse toute la longueur.'], [1, 'On tire dès qu’elle est assez près.']], f: [[0, '[softly] Elle voulait seulement que la musique continue.'], [1, 'Elle l’entend, là où elle est.']] },
          { d: [[1, 'La grille est tenue par une balance. D’un côté, un poids de 9.'], [0, 'Alors il faut mettre 9 de l’autre côté. Ni plus, ni moins.']], i: [[0, 'Il y a quatre poids, dans la cuisine. On n’est pas obligés de tous les prendre.'], [1, 'Deux, trois et quatre… Ça fait combien, déjà ?']], f: [[1, '[excited] La grille se lève !'], [0, 'Neuf. Comme eux.']] },
          { d: [[0, 'Un passage. Je sens de l’air froid.'], [1, 'De l’encens, aussi. Tu sens ?']] },
        ],
        docs: [['La règle du réfectoire.', '« Celui qu’elle voit bouger recommence. » D’accord. On ne bouge pas.', 'Un, deux, trois, soleil… en beaucoup moins drôle.']],
        objs: { phono: ['Le gramophone. Je l’arrête.', 'Le gramophone. Je l’arrête.'], p2: ['Deux.', 'Deux.'], p3: ['Trois.', 'Trois.'], p4: ['Quatre.', 'Quatre.'], p8: ['Huit.', 'Huit.'], bal: ['Je pose ça sur la balance.', 'Je pose ça sur la balance.'] },
        bla: [],
      },
      'a1-9': {
        pas: [
          { d: [[0, '[hushed] Une chapelle… Personne n’y vient plus depuis longtemps.'], [1, '[hushed] Regarde, la corde, à gauche. C’est la cloche dont parlait le chauffeur.']], f: [[1, '[whispers, frightened] Camille… ce cri-là, il ne vient pas d’un enfant.'], [0, '[steady] Non. C’est celui d’une mère.']] },
          { d: [[0, '[urgent] Il est immense ! Reste mobile, et tire !'], [1, 'Si on est débordés, je sonne la cloche !']], i: [[1, 'La cloche les repousse tous très loin. Mais il faut attendre avant de la sonner encore.'], [0, 'Si nos deux magies partent ensemble, elles frappent deux fois plus fort.']], f: [[0, '[moved] Écoute… Le silence. Le vrai.'], [1, '[softly] Elle avait enfermé son propre cri avec les autres. Le jour où Auguste est mort.']] },
          { d: [[1, 'La porte s’est ouverte. Un escalier.'], [0, 'Son bureau est là-haut. On termine ce qu’on a commencé.']] },
        ],
        docs: [['Une prière, sur l’autel.', '[quietly] « Celui-là, c’est le mien. » Pauvre femme.', '[quietly] Elle criait, elle aussi. Et personne ne l’a su.']],
        objs: { corde: ['[straining] Je sonne !', '[straining] Je sonne !'] },
        bla: [],
      },
      'a1-5': {
        pas: [
          { d: [[1, 'Un coffre. Tourne le cadran, Camille : moi, je pose la main dessus, et je te dis quand ça vibre.'], [0, 'D’accord. Tout doucement, cran par cran.']], i: COFFRE[0], f: [[0, 'Une clé… et neuf fiches. Neuf prénoms. Je les connais presque tous.'], [1, 'Et la lettre… [uneasy] Ce n’est pas un enfant qui l’a écrite.']] },
          { d: [[0, 'Trois enfants, devant nous. Ils nous barrent la route.'], [1, 'Ils ne sont pas méchants. Un peu de magie, et on passe.']], f: [[1, '[whispers] « Elle est juste derrière »…'], [0, 'Alors on y va. On leur avait promis.']] },
          { d: [[1, 'Au milieu de la salle, il y a un cercle de chaises. [uneasy] On avance ?'], [0, 'On avance. Ensemble.']], f: [L('Mme Orsel', 'Vous voilà enfin. Deux lits vides, pendant toutes ces années. Asseyez-vous.', 'a1_orsel1')] },
          { a: [L('Mme Orsel', 'Onze souffles. L’aiguille ne tremblera plus.', 'a1_orsel2')], d: [[0, '[straining] Elle nous tient ! Sacha, les prénoms… Il faut appeler les enfants par leur prénom !'], [1, '[straining] Tous ! Un par un ! Vas-y !']], i: [[0, 'Appelle-les, un par un. Ils vont nous entendre.']], f: [[1, '[relieved] Des petites mains… Elles défont nos liens !'], [0, '[moved] Ils se réveillent, Sacha. Ils se réveillent tous !']] },
          { a: [L('Mme Orsel', 'Ne touchez pas à l’heure. Il est encore là. Tant qu’il est 3 h 07, il est encore là.', 'a1_orsel3')], d: [[1, 'Il faut remonter l’horloge ! Une manivelle chacun, et on tourne ensemble !'], [0, 'Je prends celle-là !']], i: [[0, 'Il y a une manivelle de chaque côté de la salle. Ça n’avance que si on tourne tous les deux.'], LACHE(1)], f: [[0, 'Elle repart ! [softly] Écoute… tic, tac.'], [1, 'Il manque sa chanson. La boîte à musique : il faut la lui rendre.']] },
          { d: [[0, 'L’un de nous lui apporte la boîte à musique. L’autre le protège.'], [1, 'Elle est sur la caisse, près de la porte.']], i: [[1, 'La boîte à musique est posée sur une caisse, près de la porte.'], PORTEUR], f: [L('Mme Orsel', 'Auguste… quelle heure est-il, mon ange ?', 'a1_orsel4'), L('Une voix d’enfant', 'Il est tard, maman. Laisse-les rentrer.', 'a1_auguste')] },
          { a: [[1, 'Si on laisse passer l’heure, ils sont tous libres. [softly] Mais en passant la grille… on oubliera tout. Même nous.'], [0, 'Et si on reste, on veillera sur eux. Pour toujours, à 3 h 07.']], d: [[1, 'C’est à nous de choisir. On tient le même levier, tous les deux.']] },
        ],
        docs: [['Des brouillons… C’est notre lettre !', '[cold] C’est elle qui a écrit la lettre.', '[uneasy] Ce n’était pas un enfant. C’était elle.']],
        objs: { bte: ['La boîte à musique d’Auguste.', 'La boîte à musique d’Auguste.'], safe: ['Le coffre. Je tourne, et toi, tu écoutes.'], cL: DIT.tourne, cR: DIT.tourne, ped: ['[gently] Tenez, Madame. Elle est à vous.', '[gently] C’est pour vous, Madame.'], chA: ['Laisser passer l’heure…', 'Laisser passer l’heure…'], chB: ['Rester… et veiller sur eux.', 'Rester… et veiller sur eux.'] },
        bla: [[[1, 'Et Mme Orsel… tu te souviens d’elle, toi ?'], [0, '[quietly] De sa voix. Elle chantait bien.']]],
        fins: {
          a: [
            [1, '[amazed] Camille… l’aiguille. Elle a bougé.'], [0, '3 h 08. [laughs softly] Regarde-les ! Ils descendent l’allée en courant, tous les neuf. Aucun ne se retourne.'],
            [1, '[quietly] On va oublier, hein ? En passant la grille.'], [0, 'Oui. Mais on avait promis. Et on est revenus.'],
            [1, '[polite, a little lost] Euh… bonjour. Excusez-moi… vous savez où on est ?'], [0, '[confused] Aucune idée. Je me suis endormie dans ma voiture. [pause] C’est drôle… j’ai un carnet dans la poche. Neuf prénoms. C’est mon écriture.'],
            [1, 'Et tout en bas, c’est écrit quoi ?'], [0, '[softly] « Ils sont sortis. On avait promis. »'],
          ],
          b: [
            [0, 'On lâche ?'], [1, 'On lâche. [sighs] Regarde, l’aiguille s’arrête. Il fait bon, tout à coup.'], [0, '[tenderly] Ils sont là. Assis sur leurs lits, tous les neuf. Sans leurs masques.'],
            [1, 'On leur apprendra des chansons. Et eux, ils nous apprendront à compter les étoiles, depuis la troisième fenêtre.'], [0, '[curious] Dis… on n’a pas laissé nos phares allumés, sur la route ?'], [1, '[smiling] Si. Tant pis. Il est 3 h 07… et personne n’a peur.'],
          ],
        },
      },
    },
  },
  /* ---------------- 2. Hôtel Belle-Nuit : Alix et Charlie ---------------- */
  a2: {
    intro: [
      [1, '[sighs] Le moteur est noyé. Un covoiturage avec une inconnue, et on finit à pied, sous l’orage…'],
      [0, 'Une inconnue ? Je m’appelle Alix. Tu me l’as demandé dans la voiture, Charlie.'],
      [1, 'Regarde ! Un hôtel, au bout du chemin… Toutes les fenêtres sont allumées. Il n’est même pas sur la carte.'],
      [0, '[reading slowly] « Ici, on ne paie pas avec de l’argent. » C’est écrit sur le perron.'],
      [1, 'La porte est ouverte. [uneasy] Alix… nos noms sont déjà dans le registre.'],
    ],
    pris: ['[panicked] On me retient par la manche… il ne me lâche plus ! Viens m’aider !', '[panicked] Hé ! Il me tient ! Il veut que je reste ! Viens vite !'],
    muet: '[straining to hear] Ça murmure… mais moi, je n’entends qu’un souffle. Et toi, Charlie ?',
    lieux: {
      'a2-1': {
        pas: [
          { d: [[0, 'Il y a quelqu’un ? [pause] On essaie les deux sonnettes du comptoir, en même temps ?'], [1, 'Une chacun. À trois.']], f: [L('Une voix dans le tuyau', 'Bonsoir Alix. Bonsoir Charlie. Votre chambre est prête. La même que d’habitude.', 'a2_dir1'), [1, '[whispers] Comme d’habitude ? On n’est jamais venus ici.'], [0, '[whispers] Et on ne lui a pas dit nos noms.']] },
          { d: [[1, 'L’ascenseur n’a plus de courant. Il y a cinq interrupteurs, dans le local, à droite.'], [0, 'Je crois que je sais où trouver la bonne position. Dans le salon, à gauche.']], i: [[0, 'Dans le salon, à gauche, je vois une flèche au-dessus de chaque tableau. Vers le haut, ou vers le bas.'], [1, 'Moi, je suis devant les interrupteurs, dans le local, à droite. Dicte-moi les flèches, du premier au cinquième.']], f: [[1, '[hushed] Écoute… Quelque part dans les étages, un câble vient de se tendre.']] },
          { d: [[0, 'Un groom… Il vient prendre nos bagages ?'], [1, '[whispers] Alix, on n’a pas de bagages. Vise-le, un seul coup de magie, et il s’apaise.']], f: [[0, '[shaken] Sous la casquette… il n’avait pas de visage.'], [1, 'Et le nom de ma mère… [pause] Ouf. Je l’ai encore.']] },
          { d: [[1, 'Un voile tout noir, devant l’ascenseur.'], [0, 'On lance nos deux magies en même temps. Prêt ?']], i: SCEAU },
          { d: [[0, 'L’ascenseur est ouvert. On monte ?'], [1, 'À deux, oui. Tout seul, jamais.']] },
        ],
        docs: [['Le registre des arrivées.', '[shaken] La même ligne, tous les ans… C’est notre écriture.', '[shaken] C’est mon écriture… et la tienne. Tous les ans.'], ['Les tarifs de l’établissement.', 'Un souvenir, pour une nuit ? C’est quoi, cet endroit ?', '[nervous laugh] Je crois que je vais sauter le petit déjeuner.']],
        objs: { sA: ['Une sonnette. On appuie ensemble ?', 'La sonnette. Dès que tu veux.'], sB: ['Une sonnette. On appuie ensemble ?', 'La sonnette. Dès que tu veux.'], e0: ['Le premier.', 'Le premier.'], e1: ['Le deuxième.', 'Le deuxième.'], e2: ['Le troisième.', 'Le troisième.'], e3: ['Le quatrième.', 'Le quatrième.'], e4: ['Le cinquième.', 'Le cinquième.'] },
        bla: [[[0, 'C’est idiot… j’ai l’impression de savoir où sont les toilettes.'], [1, '[laughs] Au fond, à gauche. [pause] Attends. Comment je sais ça ?']]],
      },
      'a2-2': {
        pas: [
          { d: [[1, 'Il y a quelqu’un, derrière ces portes… Je crois qu’il faut frapper à la bonne.'], [0, 'Je vois une croix pâle sur certaines. On compare ?']], i: [[0, 'Moi, je vois une croix pâle sur certaines portes.'], [1, 'Et moi, j’entends respirer derrière d’autres. La bonne, c’est celle qui a la croix, et le souffle.']], f: [L('Derrière la porte 307', 'Vous étiez trois, la première fois. Vous riiez tellement fort dans l’escalier.', 'a2_cliente'), [0, '[whispers] Trois ? On est deux.']] },
          { d: [[1, 'Un rideau de fer. L’un tient la manivelle, l’autre passe dessous.'], [0, 'Et le bloque, de l’autre côté. J’ai compris.']], i: [[0, 'La manivelle est au bout du couloir, à droite. L’un de nous la tient…'], [1, '…et l’autre passe dessous, et baisse le levier, juste derrière.']], f: [[0, 'Une cabane, dans un noyer… Ça me dit quelque chose. Pas toi ?']] },
          { d: [[0, 'La chambre 13… Deux lits, avec nos noms.'], [1, 'On s’approche chacun du nôtre. En même temps.']], i: [[1, 'Dans la chambre 13, trouve le lit avec ton nom, et reste devant.'], [0, 'Et toi, devant le tien. Ensemble.']], f: [[0, '[breathless] Un noyer. Une cabane. Quelqu’un crie : « Le dernier en haut est une limace ! »'], [1, 'Alix… on se connaît depuis l’école. On a grandi dans la même rue !'], [0, '[shaken] Et dans la voiture, tout à l’heure… tu m’as demandé mon prénom.']] },
          { d: [[1, '[whispers] Le service d’étage… J’ai rien commandé, moi.'], [0, 'Reste à côté de moi. Un coup de magie chacun.']], f: [[1, 'Dominique… [searching] C’est qui, Dominique ?'], [0, '[quietly] Je ne sais pas. Mais j’ai envie de pleurer.']] },
          { d: [[0, 'L’escalier de service est à gauche de la chambre. Viens.']] },
        ],
        docs: [['Un mot, laissé sur la table.', '[shaken] C’est mon écriture. Et je ne me souviens pas d’avoir écrit ça.', '[shaken] C’est mon écriture. Et je me souviens pas d’avoir écrit ça.'], ['Une photo, au mur.', '[hushed] Les deux autres… c’est nous.', '[hushed] Les deux autres… Alix, c’est nous.']],
        objs: { winch: DIT.manivelle, cale: DIT.cale, c1: ['Alix… C’est mon nom, sur ce lit.'], c2: [null, 'Charlie… C’est mon lit.'] },
        choix: { noms: ['301', '302', '303', '304', '305', '306', '307', '308'], 0: ['une croix !', 'rien.'], 1: ['ça respire !', 'rien.'] },
        bla: [[[0, 'Tu fais quoi, dans la vie ?'], [1, 'Moi ? Je… [long pause] C’est bizarre. Je sais plus.']]],
      },
      'a2-3': {
        pas: [
          { d: [[0, 'Chaque table a perdu un souvenir. Je crois qu’il faut le leur rendre.'], [1, 'Il y a des objets dans la cuisine, à droite. Viens voir.']], i: [[1, 'Dans la cuisine, à droite. Quand on prend un objet, moi, je l’entends raconter son histoire.'], [0, 'Et moi, je vois un signe au-dessus de chaque table. On cherche lequel va avec l’histoire.']], f: [[1, '[whispers] Les chaises ont reculé toutes seules…'], [0, '[softly] Ils se sont assis. Ils se sont souvenus. Et ils sont partis.']] },
          { d: [[0, 'Je crois que le personnel n’est pas content.'], [1, 'On reste côte à côte. Vise, et lâche ta magie !']], f: [[0, '[slowly] On a demandé à oublier, Charlie. C’est nous qui avons demandé.']] },
          { d: [[1, 'Tu entends, dans la cuisine ? Un petit air de danse… On devrait le rejouer au piano.'], [0, 'Donne-moi l’ordre des notes, et je joue.']], i: [[1, 'Dans la cuisine, près de l’entrée, un petit mécanisme fait vibrer cinq signes. Je te donne l’ordre.'], [0, 'Et moi, je vois les signes sur les touches du piano. Dicte, je joue.']], f: [[0, 'Je connais cet air… On le sifflait tous les trois, dans la voiture.'], [1, '[quietly] Oui. Juste avant le virage.']] },
          { d: [[1, 'Bon. Maintenant, on va voir la direction.'], [0, 'Tous les deux.']] },
        ],
        docs: [['Des consignes, pour le personnel.', 'Les clients de la 13… c’est nous.', '[quietly] Oublier… mais oublier quoi ?']],
        objs: { t1: ['Une valise.', 'Une valise.'], t2: ['Une bague.', 'Une bague.'], t3: ['Une photo.', 'Une photo.'], t4: ['Une lettre.', 'Une lettre.'], p1: DIT.pose, p2: DIT.pose, p3: DIT.pose, p4: DIT.pose, piano: DIT.piano, box: DIT.ecoute },
        bla: [[[1, '[playful] Tu danses ?'], [0, 'Ici ? Maintenant ? [laughs softly] Une autre fois.']]],
      },
      'a2-4': {
        pas: [
          { d: [[0, 'Le coffre du directeur. Tourne le cadran, Charlie : je te dis quand ça vibre.'], [1, 'Pose ta main dessus. Je tourne doucement.']], i: COFFRE[1], f: [[1, 'Une photo. La cabane dans le noyer… Cette fois, le visage n’est pas gratté.'], [0, '[voice breaking] Dominique. C’est Dominique, Charlie. Nos dix ans. Nos vingt ans.'], [1, '[quietly] Et puis la route mouillée. Et le virage.']] },
          { d: [[0, 'On nous attend, dans la cave. Reste à côté de moi.'], [1, 'Je te lâche plus. Prépare ta magie.']], f: [[1, '[quietly] Voilà comment on finit… si on reste.']] },
          { d: [[1, 'Tous ces bocaux… C’est des souvenirs ? On avance, entre les étagères.'], [0, '[whispers] Et on ne touche à rien.']], f: [L('Monsieur Personne', 'Mes plus fidèles clients. Dix ans que vous revenez, et chaque année vous me demandez la même chose.', 'a2_dir2')] },
          { doux: 1, a: [L('Monsieur Personne', 'Ne bougez pas. Dans une minute vous n’aurez plus mal. Dans une minute vous ne vous connaîtrez plus.', 'a2_dir3')], d: [[1, '[straining] Il veut nous prendre nos souvenirs ! Dis-les tout haut, Alix ! Tous !'], [0, '[straining] Ce qu’on dit à voix haute, il ne peut pas nous le prendre !']], i: [[0, 'Dis tout ce dont tu te souviens. Un par un, à voix haute.']], f: [[1, '[amazed] Les bocaux tremblent !'], [0, 'Un souvenir à deux, c’est trop lourd pour lui.']] },
          { a: [L('Monsieur Personne', 'Vous allez tout casser. Savez-vous combien de chagrins je garde ici ?', 'a2_dir4')], d: [[0, 'Son ombre ! On la frappe ensemble, trois fois !']], i: SCEAU, f: [[1, 'L’ombre est partie. [softly] Regarde-le… C’est juste un vieux monsieur. Très fatigué.']] },
          { d: [[0, 'La photo. On la pose devant lui.']], f: [L('Monsieur Personne', 'Trois… Moi aussi, j’étais avec quelqu’un. Avec qui étais-je ?', 'a2_dir5'), L('Une voix que vous connaissez', 'Vous avez payé pour ne plus avoir mal. Et vous vous êtes perdus de vue. Drôle d’affaire.', 'a2_dom')] },
          { a: [[1, 'Si on paie, on n’aura plus mal. Mais on s’oubliera, toi et moi. Et on reviendra, dans un an.'], [0, 'Et si on brûle le registre, tout revient. Dominique. Le virage. Tout.']], d: [[1, 'On choisit ensemble. Le même levier, tous les deux.']] },
        ],
        docs: [['Un contrat. Il a dix ans.', '[whispers] Deux signatures… Les nôtres.', '[whispers] C’est nos signatures, Alix.']],
        objs: { safe: [null, 'Le coffre. Je tourne, et toi, tu écoutes.'], ped: ['[softly] Voilà… Nos trois visages.', '[softly] Tenez. On était trois.'], chA: ['Payer… et oublier.', 'Payer… et oublier.'], chB: ['Brûler le registre.', 'Brûler le registre.'] },
        bla: [[[0, 'Quand on n’a plus rien à payer… on devient comme eux ?'], [1, 'On n’en est pas là. Moi, j’ai encore toi.']]],
        fins: {
          a: [
            [0, '[sleepy] Il fait jour… La dépanneuse arrive vers huit heures.'], [1, 'Un café, en attendant ? [friendly] Vous venez d’où ?'], [0, 'Oh, de par là.'], [1, 'Moi aussi. C’est drôle.'],
            [0, 'Bon… Bonne route, alors. [hesitates] C’est bizarre, je n’ai pas envie de partir.'], [1, 'Attendez… vous avez quelque chose d’écrit, au dos de la main.'], [0, '[reading slowly] « Chambre 13. L’année prochaine, n’y va pas. »'],
          ],
          b: [
            [1, 'Il brûle, Alix ! Page après page ! Écoute… ils crient des prénoms, dans les couloirs !'], [0, '[emotional] Les grooms enlèvent leur casquette… Ils ont des visages. Ils pleurent. Ils sont vivants !'],
            [1, '[calm] C’est le matin. Il n’y a plus d’hôtel. Juste un pré… et nous deux.'], [0, 'Parle-moi de Dominique.'], [1, '[laughs through tears] « Le dernier en haut est une limace… »'],
            [0, '[laughs softly] Ça fait mal. Et ça fait dix ans que ça n’avait pas fait autant de bien.'], [1, 'Le noyer est toujours là. La cabane aussi. Il manque juste une planche.'],
          ],
        },
      },
    },
  },
  /* ---------------- 3. La Dernière Lumière : Lou et Morgan ---------------- */
  a3: {
    intro: [
      [1, 'Le phare de l’Enfer-Bas est éteint depuis trois nuits. Et le gardien, Le Guen, ne répond plus à la radio.'],
      [0, 'Alors on prend la relève. Un canot, deux cirés, quinze jours de vivres. [dry] La routine, quoi.'],
      [1, 'Et les deux billets, dans la bouteille ? C’est la routine, ça ?'],
      [0, '[reading slowly] Le premier dit : « Rallumez. Par pitié, rallumez. » C’est une écriture d’enfant.'],
      [1, '[uneasy] Et le second : « Surtout, ne rallumez pas. Ils viendraient. »'],
    ],
    pris: ['[panicked] Ah ! C’est glacé… Des mains me tiennent ! Viens m’aider !', '[panicked] Aah ! Elles sont froides, ces mains ! Elles me lâchent plus ! Viens !'],
    muet: '[straining to hear] Ça goutte, ça murmure… mais moi, je n’entends que l’eau. Et toi, Morgan ?',
    lieux: {
      'a3-1': {
        pas: [
          { d: [[1, 'On amarre le canot, avant que la mer l’emporte. Une corde chacun, et on tire ensemble !'], [0, 'Je prends celle-là. Ho… hisse !']], f: [[1, 'Le moteur a calé…'], [0, '[sighs] Bon. On ne repartira pas cette nuit.']] },
          { d: [[0, 'Je vois des petites mains, toutes pâles, sur certaines dalles. Ce sont les bonnes. Suis-moi, Morgan.'], [1, 'Moi, je vois que de l’eau. Je mets les pieds où tu me dis.']], i: [[0, 'Marche seulement sur les dalles que je te montre. À gauche, à droite, tout droit.'], [1, 'Et de l’autre côté, il y a un levier. Il baisse une passerelle.']], c: ['[gasps] Aah ! C’est glacé ! [breathless] Attends… quelque chose m’a repoussée vers le bord. Quelque chose de petit.', '[yells] Aah ! Elle est gelée ! [breathless] Attends… on m’a poussé vers le bord. Des petites mains.'], f: [[0, 'Des mains d’enfants, sur chaque pierre solide. [whispers] Et certaines sont toutes fraîches.']] },
          { d: [[1, 'Devant la porte, il y a une lanterne, et une cloche. On les réveille, avec notre magie ?'], [0, 'Moi la lanterne, toi la cloche.']], i: REVEIL, f: [[1, 'Ma cloche a sonné. [whispers] Et en bas, dans le noir… une autre a répondu.']] },
          { d: [[0, 'La porte est fermée par… de l’eau ? De l’eau toute noire, debout.'], [1, 'Nos deux magies, en même temps. Ça va l’ouvrir.']], i: SCEAU },
          { d: [[0, 'C’est ouvert. Vite, on se met à l’abri !']] },
        ],
        docs: [['Un billet, cloué à la caisse.', '« Si l’on sait regarder »… Ça, c’est pour moi.', 'Lou, toi qui vois des choses… tu les vois, ces marques ?']],
        objs: { h1: ['Une corde chacun. Je tire !', 'Je tiens la corde. À toi !'], h2: ['Une corde chacun. Je tire !', 'Je tiens la corde. À toi !'], bouee: DIT.levier, lan: ['La lanterne… Elle n’attend que ma magie.'], bell: [null, 'Une cloche muette. Un peu de magie, et elle va chanter.'] },
        bla: [[[1, 'T’as pas froid, toi ?'], [0, 'Non. C’est bizarre, d’ailleurs. Je n’ai jamais froid.']]],
      },
      'a3-2': {
        pas: [
          { d: [[1, 'Il y a un coffre de marin, dans la chambre à droite. Tu tournes, et moi, je te dis quand ça vibre.'], [0, 'D’accord. Cran par cran.']], i: COFFRE[0], f: [[0, 'Une clé, toute rouillée. Et tu as vu, sur la table de la cuisine ?'], [1, 'Quatre objets, trempés. On dirait qu’ils n’ont jamais séché.']] },
          { d: [[1, 'Ces objets, ils sont à des enfants… Et dans la remise, au fond, il y a quatre crochets.'], [0, 'Je crois qu’il faut rendre chaque objet à son crochet.']], i: [[1, 'Prends un objet sur la table de la cuisine : moi, je l’entends raconter son histoire.'], [0, 'Et dans la remise, je vois un signe au-dessus de chaque crochet. On cherche celui qui va avec.']], f: [[0, '[whispers] Par terre… sous les crochets. Des petites flaques.'], [1, '[whispers] En forme de pieds nus.']] },
          { d: [[1, '[whispers] Ils sont entrés par la remise…'], [0, 'Ils ont juste froid. Tu vises, un seul coup de magie, et ils s’apaisent.']], f: [[0, 'Ils voudraient juste voir où est la terre…'], [1, 'Et quelqu’un a éteint la lumière. Deux fois.']] },
          { d: [[0, 'Il y a une trappe, dans le sol. Et deux chaînes.'], [1, 'Une chacun. On tire en même temps.']], f: [[1, '[sniffs] Ça sent les algues… et le bois brûlé.']] },
          { d: [[0, 'Il y a une grotte, sous le phare. On descend ?'], [1, '[sighs] Évidemment, qu’on descend.']] },
        ],
        docs: [['Le journal du phare. Les dernières pages.', '« Ce que mon père a fait »… Qu’est-ce qu’il a fait ?', '[whispers] Des petites mains mouillées… sur cette porte-là.'], ['Un journal du 23 décembre 1911.', '[softly] Vingt-trois enfants… et deux adultes.', 'Une autre lumière, plus à l’est… Quelqu’un les a trompés.']],
        objs: { coffre: ['Le coffre. Je tourne, et toi, tu écoutes.'], t1: ['Un petit bateau.', 'Un petit bateau.'], t2: ['Une gourde.', 'Une gourde.'], t3: ['Une clochette.', 'Une clochette.'], t4: ['Une lampe.', 'Une lampe.'], p1: DIT.pose, p2: DIT.pose, p3: DIT.pose, p4: DIT.pose, w1: ['La chaîne de la trappe. On tire ensemble ?', 'Je tire. À toi !'], w2: ['La chaîne de la trappe. On tire ensemble ?', 'Je tire. À toi !'] },
        bla: [[[0, 'Tu as remarqué ? Nos cirés n’ont toujours pas séché.'], [1, 'Avec ce temps, c’est normal. [pause] Non ?']]],
      },
      'a3-3': {
        pas: [
          { d: [[1, 'Attends, Lou. Certaines pierres sonnent plein, je les entends. Cette fois, c’est moi qui te guide.'], [0, 'Pour moi, elles sont toutes pareilles. Je te suis.']], i: [[1, 'Je vois une vague bleue sur les pierres solides. Marche seulement là où je te dis.'], [0, 'Et de l’autre côté, il y a un levier. C’est là qu’on va.']], c: ['[gasps] Oh ! Elle s’est enfoncée ! [softly] Et on m’a ramenée vers la rive… tout doucement.', '[yells] Aah ! Elle a coulé sous mon pied ! [breathless] Et on m’a ramené au bord…'], f: [[0, '[awed] Regarde, Morgan. L’épave… Elle attend depuis plus de cent ans.']] },
          { d: [[1, '[whispers] Ils sortent de l’épave…'], [0, 'On reste côte à côte. Doucement, un par un.']], f: [[0, '« Vous nous aviez mis au lit »… Elle parle de qui ?'], [1, '[uneasy] C’est nous qu’elle regardait.']] },
          { d: [[1, 'Au fond de la grotte, il y a quatre cloches. C’était leur signal de détresse.'], [0, 'Alors on le sonne. Mais dans quel ordre ?']], i: [[0, 'Le livre de bord est sur une malle, juste après le bassin. Il y a une comptine, dedans.'], [1, 'La proue d’abord. Puis tribord, la poupe… et bâbord.']], f: [[1, '[whispers] Quatre notes… Et le vent s’est tu.'], [0, '[whispers] Il écoute.']] },
          { d: [[0, 'La liste des passagers, sur la table. [hesitates] C’est bête… j’ai envie d’y chercher mon nom.'], [1, 'Moi aussi. On regarde ensemble ?']], i: [[0, 'La liste est sur la table, au fond de la grotte. Mets-toi devant, d’un côté. Moi, de l’autre.']], f: [[0, 'Vingt-trois enfants. Et tout en bas, d’une autre encre… les deux adultes qui les accompagnaient.'], [1, '[barely audible] Lou. Morgan. Disparus en mer, le 21 décembre 1911.'], [0, '[whispers] Nos cirés… Ils n’ont jamais séché.'], [1, '[softly] Non. Et on ne s’est jamais demandé pourquoi.']] },
          { d: [[0, 'L’échelle monte dans la tour. Viens. [resolute] On a une lumière à rallumer.']] },
        ],
        docs: [['Une lettre de Le Guen. Le père.', '[angry, low voice] Il a fait couler leur bateau. Exprès.', '[shocked] Des fausses lumières… pour faire couler les bateaux.'], ['Le livre de bord de L’Espérance.', 'Proue, tribord, poupe, bâbord. C’est l’ordre des cloches !', 'Proue, tribord, poupe, bâbord. C’est l’ordre des cloches !']],
        objs: { lev: DIT.levier, b0: ['Bâbord.', 'Bâbord.'], b1: ['Tribord.', 'Tribord.'], b2: ['La proue.', 'La proue.'], b3: ['La poupe.', 'La poupe.'], n1: ['La liste des passagers…'], n2: [null, 'La liste des passagers…'] },
        bla: [[[1, '[quietly] Tu crois qu’ils nous en veulent ?'], [0, 'Non. Je crois qu’ils nous attendaient.']]],
      },
      'a3-4': {
        pas: [
          { d: [[0, 'Quatre miroirs. Autour de chacun, par terre, je vois un œil pâle. C’est là que la flèche doit pointer.'], [1, 'Moi, je vois rien par terre. Dis-moi où, et je tourne.']], i: [[0, 'Regarde la petite flèche de laiton, sur chaque miroir. Elle doit pointer vers l’œil pâle.'], [1, 'Je tourne le miroir. Toi, tu me dis quand m’arrêter.']], f: [[1, '[amazed] Tu as vu ça ? Les miroirs ont attrapé un éclair !'], [0, 'Et ils l’ont gardé.']] },
          { d: [[1, 'Le noir s’est enroulé autour du feu.'], [0, 'Alors on le rallume. Nos deux magies, en même temps.']], i: SCEAU, f: [[0, '[amazed] Il a pris du premier coup ! Comme s’il nous attendait.'], L('Le Guen', 'Éteignez ça ! Éteignez, malheureux, ils vont voir !', 'a3_lg1')] },
          { d: [[1, 'Les enfants montent… C’est la lumière qui les attire.'], [0, 'Reste à côté de moi. On les apaise, un par un.']], f: [[0, '[moved] Bientôt, mon grand. Bientôt, on rentre.']] },
          { a: [L('Le Guen', 'Mon père a éteint, et moi j’ai gardé le noir. Restez avec moi dans le noir. Restez.', 'a3_lg2')], d: [[0, '[straining] Morgan, l’appel ! Comme tous les soirs, à bord. Dis leurs noms !'], [1, '[straining] Ils vont répondre. Ils répondent toujours !']], i: [[0, 'Appelle-les, un par un. Ils vont nous entendre.']], f: [[1, '[amazed] « Présent. » Ils répondent ! Dans l’escalier, sur les rochers…'], [0, '[moved] Vingt-trois. Ils sont tous là.']] },
          { d: [[0, 'Il faut faire tourner la grande lumière ! Une manivelle chacun !'], [1, 'Je prends celle-là. Ensemble !']], i: [[1, 'Il y a une manivelle de chaque côté, sous les vitres. Ça n’avance que si on tourne tous les deux.'], LACHE(0)], f: [L('Le Guen', 'Ils sourient… Pourquoi est-ce qu’ils sourient ? Pardon. Pardon, les petits.', 'a3_lg3')] },
          { a: [[0, 'Une seule lumière, deux directions. Vers la terre, les enfants verront enfin le chemin… et on pourra partir avec eux.'], [1, 'Mais au large, il y a un bateau. Trente marins. Sans nous, il touche les rochers.'], [0, 'Et il faudra tenir le feu, chaque nuit.']], d: [[1, 'On décide ensemble. Le même levier, tous les deux.']] },
        ],
        docs: [['Le second billet ! C’est Le Guen qui l’a écrit. Le fils.', 'Il n’a pas peur d’eux. [softly] Il a honte.', '[softly] Il a honte. C’est pour ça qu’il a éteint.']],
        objs: { m0: ['Je tourne ce miroir ?', 'Ce miroir, je le tourne ?'], m1: ['Je tourne ce miroir ?', 'Ce miroir, je le tourne ?'], m2: ['Je tourne ce miroir ?', 'Ce miroir, je le tourne ?'], m3: ['Je tourne ce miroir ?', 'Ce miroir, je le tourne ?'], cL: DIT.tourne, cR: DIT.tourne, chA: ['Montrer la terre aux enfants…', 'Montrer la terre aux enfants…'], chB: ['Avertir le bateau, au large.', 'Avertir le bateau, au large.'] },
        bla: [[[0, 'C’est beau, d’ici. On voit toute la mer.'], [1, 'Je l’ai jamais aimée, moi, la mer. [pause] Maintenant, je sais pourquoi.']]],
        fins: {
          a: [
            [0, '[softly] Regarde. La lumière se pose sur la plage, toute droite… comme un chemin de craie.'], [1, 'Ils descendent. Ils se tiennent par la main. Vingt et un, vingt-deux… vingt-trois.'], [0, '[laughs softly] Tu recomptes encore.'], [1, 'L’habitude. Goulven nous attend, au bord de l’eau.'],
            [0, 'Et le bateau, au large ?'], [1, 'Il a tourné à temps. Une cloche a sonné, sous la mer. Quatre notes.'], [0, 'Alors viens. [gently] On laisse les cirés sur le quai. Tu as vu ? Ils sont secs.'],
          ],
          b: [
            [1, '[excited] Il tourne ! Le bateau tourne ! Trente personnes… et elles ne sauront jamais rien.'], [0, 'Et les petits ? Ils nous en veulent ?'], [1, 'Non. Ils se sont assis dans l’escalier. Un par marche.'],
            [0, 'Alors chaque nuit, on rallume. Et chaque nuit, je leur raconte une étoile de plus.'], [1, 'Sur la carte, ils ont écrit : « Phare automatique, depuis 1994. »'], [0, '[laughs] Automatique ! C’est nous, l’automatique.'], [1, '[smiling] Il paraît que quand la mer est plate… on nous entend rire, depuis la côte.'],
          ],
        },
      },
    },
  },
  /* ---------------- 4. Puits n° 9 : Swann et Maxime ---------------- */
  a4: {
    intro: [
      [1, 'Une page, le contrat. Couler du béton dans le puits numéro 9, avant le lever du jour. Facile.'],
      [0, 'C’est trop bien payé, Maxime. La mine est vide depuis 1906. Plus d’accès, plus de courant, plus de téléphone.'],
      [1, '[uneasy] Swann… il est quatre heures du matin. Et le téléphone vient de sonner. Dans la cabane.'],
      [0, 'J’ai décroché. Une respiration. Et des coups, contre la pierre. Trois, puis trois, puis trois.'],
      [1, 'Et après ?'],
      [0, 'Une voix, très aimable : « Ici la surface. On va vous guider. »'],
    ],
    pris: ['[panicked] Ah ! Des mains toutes noires… elles ne me lâchent plus ! Viens m’aider !', '[panicked] Hé ! Lâchez-moi ! Swann ! Ils me tiennent ! Viens vite !'],
    muet: '[straining to hear] Ça toussote, tout bas… Moi, je n’entends qu’un souffle. Et toi, Maxime ?',
    lieux: {
      'a4-1': {
        pas: [
          { d: [[1, '[nervously] Ça sonne encore… On répond ?'], [0, 'Le téléphone est dans la cabane. On y va tous les deux.']], f: [L('La surface', 'Bonjour ! Mado, à la surface. Il y a des bruits en bas, il faut vérifier avant de couler. Remettez le courant, je vous descends.', 'a4_mado1')] },
          { d: [[1, 'Il faut remettre le courant. Le tableau électrique est dehors, à droite : quatre interrupteurs.'], [0, 'La bonne position est notée dans la cabane. Je te la dicte.']], i: [[0, 'Dans la cabane, sur le mur de la fenêtre, je vois une flèche au-dessus de chaque étiquette. Vers le haut, ou vers le bas.'], [1, 'Moi, je suis au tableau, dehors, à droite, près de la machine. Vas-y, dicte.']], f: [[0, 'Le treuil est reparti.'], [1, '[whispers] Chut. Sous nos pieds… on frappe. Trois, puis trois, puis trois.']] },
          { d: [[0, 'Quelqu’un est remonté avec la cage…'], [1, 'Il est tout petit. Vise-le, un seul coup de magie, et il s’apaise.']], f: [[1, 'Attends… S’ils la connaissent pas… c’est qui, Mado ?']] },
          { d: [[1, 'C’est quoi, cette suie, devant la cage ?'], [0, 'Quelque chose qui ne veut pas qu’on descende. Nos deux magies, en même temps !']], i: SCEAU },
          { d: [[0, 'La cage est libre. On descend.'], [1, '[nervous laugh] C’était pas dans le contrat, ça.']] },
        ],
        docs: [['L’ordre de fermeture.', 'Bizarre… Il est tout neuf, ce papier.', 'Bizarre… Qui a signé ça ?']],
        objs: { tel: ['Je décroche ?', 'Bon… je décroche.'], e0: ['Le treuil.', 'Le treuil.'], e1: ['La pompe.', 'La pompe.'], e2: ['La sirène.', 'La sirène.'], e3: ['La cage.', 'La cage.'] },
        bla: [[[1, 'On pourrait juste… couler le béton, et rentrer chez nous.'], [0, 'Et tu dormirais, toi ?'], [1, '[sighs] Non.']]],
      },
      'a4-2': {
        pas: [
          { d: [[0, 'On suit les rails. Reste près de moi.']], f: [[1, 'Des traces de sabots, dans la poussière. Toutes petites.'], [0, '[whispers] Elles ne vont que dans un sens.']] },
          { d: [[1, 'Ça cogne, sous ces leviers… Il faut trouver le bon.'], [0, 'Je vois une croix pâle sur certains. On compare ?']], i: [[0, 'Moi, je vois une croix pâle sur certains leviers.'], [1, 'Et moi, j’entends cogner sous d’autres. Le bon, c’est celui qui a la croix, et les coups.']], f: [[1, '[whispers] Trois coups, trois coups, trois coups… Swann, ils nous répondent !']] },
          { d: [[0, 'Une herse. L’un tient le treuil, l’autre passe dessous, et la cale.'], [1, 'Je te préviens, je suis pas très souple.']], i: [[1, 'Le treuil est à droite de la herse. L’un de nous le tient…'], [0, '…et l’autre passe dessous. Le levier est un peu plus loin, à gauche.']], f: [[0, '[sadly] « Pour deux jours »… Ça fait plus de cent ans.']] },
          { d: [[1, 'Encore le téléphone… Au bout de la galerie.'], [0, 'Viens, on répond.']], f: [L('La surface', 'Très bien, vous avancez ! Ne vous occupez pas des petits. Ils mentent beaucoup, à cet âge.', 'a4_mado2'), [0, '[whispers] Maxime… on ne lui avait pas parlé des petits.']] },
          { d: [[1, 'On peut passer derrière le wagonnet. Toi d’abord. [pause] Non. Ensemble.']] },
        ],
        docs: [['Le carnet du chef d’équipe. Mars 1906.', '[horrified whisper] Ils ont muré la galerie… avec les enfants dedans.', '[horrified whisper] Ils frappaient encore. Et personne n’a ouvert.']],
        objs: { winch: DIT.manivelle, cale: DIT.cale, tel: ['Je décroche ?', 'Bon… je décroche.'] },
        choix: { noms: ['Le premier', 'Le deuxième', 'Le troisième', 'Le quatrième'], 0: ['une croix !', 'rien.'], 1: ['ça cogne !', 'rien.'] },
        bla: [[[0, 'Tu chantonnes ?'], [1, 'Quand j’ai peur, oui.'], [0, '[amused] Alors continue. Ça me rassure.']]],
      },
      'a4-3': {
        pas: [
          { d: [[1, 'Tout est inondé. Il faut ouvrir les deux vannes, en même temps.'], [0, 'Une chacun. Je prends celle de gauche.']], i: [[0, 'Il y a une vanne de chaque côté, sur les grosses pompes. Ça n’avance que si on tourne tous les deux.'], LACHE(1)], f: [[1, 'Ça marche, l’eau descend ! Il y a un plancher, en dessous.']] },
          { d: [[1, 'Le plancher est pourri. Mais on frappe, sous les planches solides. Je les entends : suis-moi.'], [0, 'Moi, je n’entends rien. Dis-moi où je mets les pieds.']], i: [[1, 'Les bonnes planches ont un signe bleu. Marche seulement là où je te dis.'], [0, 'Et de l’autre côté, à droite, il y a un levier. C’est là qu’on va.']], c: ['[gasps] Aah ! La planche a craqué ! [breathless] Et… on m’a tirée par la manche.', '[yells] Oh non, non, non ! [relieved] Ouf… Quelqu’un m’a rattrapé par la manche. Et c’était pas toi.'], f: [[0, 'Une écurie… Touche la paille. Elle est encore chaude.'], [1, '[uneasy] Il n’y a plus de chevaux ici depuis cent ans.']] },
          { d: [[1, '[whispers] Ils sortent de l’écurie.'], [0, 'Côte à côte, Maxime. On les apaise.']], f: [[0, '« Comme lui »… Comme qui ?'], [1, 'Je sais pas. Mais moi, je scelle plus rien du tout.']] },
          { d: [[0, 'Le tableau des lampes… Chaque enfant avait sa place. On leur rend leurs affaires ?'], [1, 'Elles sont sur la table, près de l’entrée.']], i: [[1, 'Les objets sont sur la table, près de l’entrée. Prends-en un, et moi, je l’entends parler.'], [0, 'De l’autre côté de l’eau, à droite, je vois un signe au-dessus de chaque étagère. On cherche le bon.']], f: [[1, '[hushed] Quatre lampes viennent de s’allumer. Sans flamme.'], [0, '[softly] Louis. Paulin. Achille. Jeannot.']] },
          { d: [[0, 'Le téléphone. Encore.'], [1, 'On répond une dernière fois. Et après, c’est fini.']], f: [L('La surface', 'Le mur est juste devant vous. Scellez-le, et rentrez chez vous.', 'a4_mado3'), L('La surface', 'Je l’ai bien fait, moi. On s’habitue au bruit.', 'a4_vas1'), [0, '[whispers] Ce n’est plus une voix de femme…'], [1, '[horrified whisper] Swann. Regarde le fil. Il est coupé. Depuis 1906.']] },
          { d: [[0, 'Le mur est juste là. Viens.'], [1, 'Je te suis.']] },
        ],
        docs: [['Un rapport de la compagnie. De 1907.', '[whispers] Pas de Mado… Alors, on parle à qui, depuis tout à l’heure ?', '[whispers] Pas de Mado… Alors, à qui on parle, depuis tout à l’heure ?']],
        objs: { lev: DIT.levier, vL: DIT.tourne, vR: DIT.tourne, t1: ['Une lampe.', 'Une lampe.'], t2: ['Une gourde.', 'Une gourde.'], t3: ['Un petit pic.', 'Un petit pic.'], t4: ['Une cage. Vide.', 'Une cage. Vide.'], p1: DIT.pose, p2: DIT.pose, p3: DIT.pose, p4: DIT.pose, tel: ['Je décroche ?', 'Bon… je décroche.'] },
        bla: [[[1, 'Mais qui envoie des gosses travailler là-dedans ?'], [0, '[bitter] Des gens qui comptent vite.']]],
      },
      'a4-4': {
        pas: [
          { d: [[0, '[hushed] Il y a quelqu’un, devant le mur. On s’approche… doucement.']], f: [L('Vasseur', 'Ne me regardez pas comme ça. Il fallait choisir. Neuf en bas, deux cents en haut. J’ai compté vite, c’est tout.', 'a4_vas2')] },
          { d: [[1, 'Les derniers petits approchent. Reste à côté de moi.'], [0, 'Tout doux. Ils sont juste fatigués.']], f: [[0, '[angry, low voice] Le feu était éteint. Il le savait… et il n’a rien dit.']] },
          { a: [L('Vasseur', 'Restez avec moi. À trois, on entendra moins.', 'a4_vas3')], d: [[1, '[straining] La roche se referme ! Les prénoms, Swann ! Appelle les enfants !'], [0, '[straining] Tous. Un par un. Ils vont nous entendre !']], i: [[0, 'Appelle-les, un par un. Ils vont nous entendre.']], f: [[1, '[amazed] « Présent. » Dix fois. Derrière le mur.'], [0, 'Dix ? Vasseur en avait compté neuf.']] },
          { a: [[1, '[hushed] Trois coups, derrière la pierre… Ils attendent une réponse.']], d: [[0, 'Alors on répond ! Nos deux magies, ensemble. Trois fois !']], i: SCEAU, f: [[0, 'L’ombre recule !'], [1, 'Et le mur… on dirait qu’il respire.']] },
          { d: [[0, 'La lampe de Louis… Il faut la lui apporter. L’un la porte, l’autre protège.'], [1, 'Elle est sur une caisse, à droite, près de l’entrée.']], i: [[1, 'La lampe est restée près de l’entrée, sur une caisse, à droite.'], PORTEUR], f: [L('Vasseur', 'C’est la lampe de mon garçon. Il n’était pas sur la liste. J’ai… j’ai écrit neuf. Il y en avait dix.', 'a4_vas4'), L('Louis', 'Je suis là, papa. Ouvre.', 'a4_louis')] },
          { a: [[1, 'Si on abat le mur, ils sortent. Mais la galerie ne tiendra pas : tout s’effondrera derrière nous.'], [0, 'Et si on scelle, le village dort tranquille. [quietly] Mais nous… on les entendra, toutes les nuits.']], d: [[1, 'On décide ensemble. Le même levier, tous les deux.']] },
        ],
        docs: [['Un ordre de fermeture… Du 10 mars 1906.', '[whispers] Mot pour mot… le papier qu’on a dans la poche.', '[whispers] Mot pour mot… le papier qu’on a dans la poche.']],
        objs: { lam: ['La lampe de Louis.', 'La lampe de Louis.'], ped: ['[gently] Tenez, Monsieur. C’est la lampe de Louis.', '[gently] C’est à Louis. Regardez-la bien.'], chA: ['Abattre le mur…', 'Abattre le mur…'], chB: ['Sceller la galerie…', 'Sceller la galerie…'] },
        bla: [[[0, 'Tu les entends, toi ?'], [1, '[quietly] Tout le temps. Depuis qu’on est descendus.']]],
        fins: {
          a: [
            [1, 'La première pierre est tombée ! [softly] Swann… une petite main l’a rattrapée. Elle l’a posée de côté. Bien proprement.'], [0, 'Montez, les petits ! Huit, neuf… dix ! [gently] Et vous aussi, Monsieur.'], [1, '[shouting] Vite, vite ! Tout s’effondre !'],
            [0, '[breathless] Il est 6 h 12. On est dehors. [calmer] Il neige.'], [1, 'Ils sont où ? Il n’y a que nous deux…'], [0, 'Regarde, dans la neige. Des traces de sabots, jusqu’au village. Dix paires. Et une grande.'], [1, '[moved] Au cimetière, quelqu’un a corrigé la pierre, à la craie. Dix.'],
          ],
          b: [
            [0, 'Voilà. Le béton est coulé. C’est l’aube.'], [1, 'On nous félicite. L’argent est déjà arrivé. [uneasy] D’une compagnie fermée depuis 1907.'], [0, 'Tu dors bien, toi ?'], [1, '[tired] Non. C’est les tuyaux, sûrement. Trois, puis trois, puis trois.'],
            [0, '[hushed] Maxime… mon téléphone sonne. Un numéro que je ne connais pas. Deux personnes, sur un chantier.'], [1, '[whispers] Ne réponds pas.'], [0, '[bright, strangely friendly] « Ici la surface. On va vous guider. »'],
          ],
        },
      },
    },
  },
  /* ---------------- 5. Le Théâtre Corbin : Andréa et Noa ---------------- */
  a5: {
    intro: [
      [0, 'Deux billets, au fond d’un vieux coffre. Premier rang, 31 octobre 1949.'],
      [1, 'Ce soir-là, le théâtre Corbin a fermé ses portes sur une salle pleine. [uneasy] Et personne n’est jamais ressorti.'],
      [0, '[reading slowly] Au dos, à la plume : « Il me manque un personnage. Venez à deux, je ferai le compte. »'],
      [1, 'On est venus à deux.'],
      [0, '[whispers] Attends. Avant d’entrer… regarde-moi. Montre tes mains.'],
    ],
    pris: ['[panicked] Des fils ! Ils s’enroulent autour de moi ! Viens m’aider !', '[panicked] Ah ! Des fils ! Je peux plus bouger ! Viens vite !'],
    muet: '[straining to hear] Ça grince, ça chuchote… Moi, je n’entends que du bois. Et toi, Noa ?',
    /* {X} : le prénom de l'autre */
    secret: {
      me: '[hushed, troubled] Je me souviens de la voiture, du trajet, de la pluie. Mais pas de mon petit déjeuner. Ni de celui d’hier. Ni d’aucun. En passant la porte, j’ai senti un fil se tendre, entre mes épaules. [barely audible] La marionnette… c’est moi. Je ne dis rien. Pas encore. Je ne sais pas ce que {X} en ferait.',
      autre: '[hushed] Tout va bien. J’ai froid, j’ai faim, j’ai peur : c’est bien moi. [uneasy] Mais le guichet a parlé d’un billet « de la maison ». Je vais regarder comment {X} marche. Regarder ses mains. Et ne rien dire, pour l’instant.',
    },
    lieux: {
      'a5-1': {
        pas: [
          { d: [[0, 'Le guichet est fermé. Je crois qu’il faut appuyer sur les années, dans l’ordre du programme.'], [1, 'J’ai les boutons. Il me manque juste l’ordre.']], n: 'Rien. Les boutons ne répondent qu’à toi, Noa.', i: [[0, 'Au vestiaire, à gauche de l’entrée, je vois un chiffre pâle au-dessus de chaque affiche. Je te dicte les années.'], [1, 'Moi, je suis au guichet. Cinq boutons, cinq années. Vas-y.']], f: [L('Le guichet', 'Deux places. Un seul billet plein tarif. L’autre est de la maison.', 'a5_corbin1'), [1, '« De la maison » ? Ça veut dire quoi, ça ?']] },
          { d: [[1, '[whispers] Une ouvreuse… Elle vient nous placer ?'], [0, 'Elle a des fils, Noa. Vise-la, un seul coup de magie, et elle s’apaise.']], f: [[1, 'Un de trop ? Comment ça, un de trop ?'], [0, '[too quickly] Rien. C’est… c’est du théâtre.']] },
          { d: [[0, 'La salle est par là. On s’approche ?'], [1, 'Je te suis.']], f: [[1, 'Il disait quoi, ton billet ?'], [0, '[too quickly] Rien. Et le tien ?'], [1, '[after a pause] Rien.']] },
          { d: [[1, 'Un voile noir, devant l’entrée de la salle.'], [0, 'Nos deux magies, en même temps. On connaît la musique.']], i: SCEAU },
          { d: [[0, 'Allez. Derrière le rideau.'], [1, 'Ensemble.']] },
        ],
        docs: [['Le journal du 2 novembre 1949.', '[whispers] Quatre-vingt-sept spectateurs… quatre-vingt-sept marionnettes.', '[whispers] Quatre-vingt-sept spectateurs… quatre-vingt-sept marionnettes.']],
        objs: { b0: [null, '1949.'], b1: [null, '1931.'], b2: [null, '1942.'], b3: [null, '1935.'], b4: [null, '1938.'] },
        bla: [[[1, 'Tu as froid ?'], [0, 'Un peu. Pas toi ?'], [1, '[hesitates] Si. Si, bien sûr.']]],
      },
      'a5-2': {
        pas: [
          { d: [[0, 'Quatre marionnettes ont perdu quelque chose. On dirait qu’elles attendent.'], [1, 'Il y a des objets, sur l’établi. On les leur rend ?']], i: [[1, 'Les objets sont sur l’établi. Quand on en prend un, moi, je l’entends raconter son histoire.'], [0, 'Et moi, je vois un signe au-dessus de quatre marionnettes, le long des murs. On cherche laquelle.']], f: [[1, '[whispers] Elles ont bougé la tête. Toutes les quatre.'], [0, '[whispers] D’un demi-centimètre. Mais j’ai vu.']] },
          { d: [[0, 'Les fils bougent tout seuls ! Reste à côté de moi !'], [1, 'Je suis là. Vise, et lâche ta magie !']], f: [[1, '[sadly] C’étaient des spectateurs… Des vrais gens.']] },
          { d: [[0, 'Il y a un coffret, dans la loge. Tourne le cadran, Noa : je te dis quand ça vibre.'], [1, 'Doucement, cran par cran. Je t’écoute.']], i: COFFRE[1], f: [[1, 'Des ciseaux en argent. Et une étiquette : « Pour couper le dernier fil. »'], [0, 'Il y a une carte d’identité, aussi. Vide. Sauf une ligne : « Matière : tilleul. »'], [1, '[uneasy] Elle est à qui ?'], [0, 'Je ne sais pas.']] },
          { d: [[0, 'L’escalier monte au-dessus de la scène. Tu viens ?']] },
        ],
        docs: [['Le carnet d’atelier de Corbin.', '[very quietly] « Elle croit qu’elle a des souvenirs »…', '[very quietly] « Elle croit qu’elle a des souvenirs »…'], ['Un mot, coincé dans le miroir.', '[whispers] J’ai cligné. Je crois.', '[nervous laugh] J’ai cligné. Tu as vu ? J’ai cligné.']],
        objs: { t1: ['Une tête de bois.', 'Une tête de bois.'], t2: ['Un costume.', 'Un costume.'], t3: ['Un masque.', 'Un masque.'], t4: ['Une épée.', 'Une épée.'], p1: ['C’est à elle, tu crois ?', 'Je le rends à celle-là ?'], p2: ['C’est à elle, tu crois ?', 'Je le rends à celle-là ?'], p3: ['C’est à elle, tu crois ?', 'Je le rends à celle-là ?'], p4: ['C’est à elle, tu crois ?', 'Je le rends à celle-là ?'], coffre: [null, 'Le coffret. Je tourne, et toi, tu écoutes.'] },
        bla: [[[0, 'Tu te souviens de ce que tu as mangé, ce matin ?'], [1, 'Pourquoi tu me demandes ça ?'], [0, '[too quickly] Pour rien.']]],
      },
      'a5-3': {
        pas: [
          { d: [[0, 'Je vois des étoiles pâles sur certaines planches. Ce sont les solides. Suis-moi, Noa.'], [1, 'Je regarde pas en bas. Dis-moi juste où je mets les pieds.']], i: [[0, 'Marche seulement sur les planches que je te montre. À gauche, à droite, tout droit.'], [1, 'Et de l’autre côté, à droite, il y a un levier. Il déroule une passerelle.']], c: ['[gasps] Aah ! [breathless] Un fil m’a rattrapée. Au dernier moment.', '[yells] Aah ! [breathless] Un fil m’a rattrapé… Un fil, Andréa.'], f: [[1, '[whispers] En dessous, dans le noir… quelqu’un a toussé.'], [0, '[whispers] Comme au théâtre.']] },
          { d: [[0, 'Il faut lever la toile. L’un tient la manivelle, l’autre passe dessous.'], [1, 'Et la bloque, de l’autre côté.']], i: [[1, 'La manivelle est à droite de la toile. L’un de nous la tient…'], [0, '…et l’autre passe dessous, et baisse le levier, à gauche.']], f: [[0, 'On peut couper… Couper quoi ?'], [1, '[quietly] Le fil, je suppose.']] },
          { d: [[1, 'Quatre cordons. Rideau, lune, orage, rampe… Il y a un ordre, c’est sûr.'], [0, 'Comme dans un spectacle. Ça doit être écrit quelque part.']], i: [[0, 'Le déroulé est posé sur une table, juste avant la toile.'], [1, 'La rampe d’abord. Puis la lune, l’orage… et le rideau, à la fin.']], f: [[1, '[whispers] Ils applaudissent. Quatre-vingt-sept paires de mains.'], [0, '[whispers] On dirait des planchettes.']] },
          { d: [[0, 'Deux marionnettes nous ont entendus !'], [1, 'Côte à côte. Un coup de magie chacun.']], f: [[0, '[softly] « Le cœur le plus gros »…'], [1, 'C’est plutôt gentil, non ?']] },
          { d: [[0, 'On descend en scène ?'], [1, '[nervous laugh] J’ai le trac, maintenant.']] },
        ],
        docs: [['Le déroulé du spectacle.', 'La rampe, la lune, l’orage, le rideau. C’est l’ordre des cordons !', 'La rampe, la lune, l’orage, le rideau. C’est l’ordre des cordons !'], ['Une lettre. Elle n’a jamais été envoyée.', '[quietly] « Enfant de bois »… L’un de nous deux ?', '[quietly] « Enfant de bois »… Andréa ? Dis quelque chose.']],
        objs: { lev: DIT.levier, winch: DIT.manivelle, cale: DIT.cale, c0: ['Le rideau.', 'Le rideau.'], c1: ['La lune.', 'La lune.'], c2: ['L’orage.', 'L’orage.'], c3: ['La rampe.', 'La rampe.'] },
        bla: [[[1, 'Si tu avais un secret… tu me le dirais ?'], [0, 'Et toi ?'], [1, 'J’ai demandé le premier.']]],
      },
      'a5-4': {
        pas: [
          { d: [[1, 'Un piano, une scène… Ils attendent l’ouverture.'], [0, 'Alors on la joue. Tu me donnes l’ordre ?']], i: [[1, 'À droite de la scène, un petit mécanisme fait vibrer cinq signes. Je te donne l’ordre.'], [0, 'Et moi, à gauche, je vois les signes sur les touches du piano. Dicte, je joue.']], f: [[0, '[whispers] Toute la salle retient son souffle.']] },
          { d: [[0, 'On avance, au milieu de la scène.'], [1, '[whispers] Sans se lâcher.']], f: [L('Corbin', 'Mesdames, messieurs, le quatre-vingt-huitième personnage est arrivé. Et il ne m’a pas écrit une seule fois.', 'a5_corbin2')] },
          { a: [L('Corbin', 'Dansez ! Vous êtes si jolis, tous les deux, quand vous ne décidez de rien.', 'a5_corbin3')], d: [[1, '[straining] Mes poignets ! Ses fils nous tiennent ! Appelle la troupe, Andréa !'], [0, '[straining] On leur a rendu leur rôle. Ils vont entrer en scène !']], i: [[0, 'Appelle-les, un par un. Ils vont nous entendre.']], f: [[0, '[relieved] Ils arrivent ! À gauche, à droite…'], [1, '[laughs, relieved] Ils coupent les fils, avec leurs petites dents de bois !']] },
          { a: [L('Corbin', 'Pas le rideau ! Tant qu’il est levé, ils vivent. Tant qu’on joue, personne ne rentre à la maison.', 'a5_corbin4')], d: [[0, 'Le rideau ! Il faut le faire tomber ! Une manivelle chacun !'], [1, 'Derrière les décors ! Je prends celle-là !']], i: [[1, 'Il y a une manivelle de chaque côté de la scène, derrière les décors. Ça n’avance que si on tourne tous les deux.'], LACHE(0)] },
          { d: [[1, 'Les ciseaux d’argent. On les pose entre nous et lui.']], f: [L('Corbin', 'Alors ce sera la dernière. Une seule question, et je vous laisse. Lequel de vous deux est à moi ?', 'a5_corbin5'), [0, '[hushed] Ses fils tombent, un par un… Il n’en reste qu’un.'], [1, '[whispers] Il monte… de nos épaules. De l’un de nous deux.']] },
          { d: [[0, '[softly] Il faut lui répondre. Chacun pour soi.'], [1, 'Quoi que tu dises… on est venus à deux.']] },
        ],
        docs: [['La dernière page du livret.', 'Moi, je crois qu’il n’y a pas de bonne réponse.', 'Tout le monde a répondu… et personne n’a trouvé.']],
        vote: ['[hushed] Qu’est-ce que je lui dis ? Que c’est moi… ou que c’est Noa ?', '[hushed] Je lui dis quoi ? Que c’est moi… ou que c’est Andréa ?'],
        objs: { piano: DIT.piano, box: DIT.ecoute, cL: DIT.tourne, cR: DIT.tourne, ped: ['[calmly] Voilà vos ciseaux.', '[calmly] Voilà. À vous de jouer.'] },
        bla: [[[0, 'Noa ? Quoi qu’il arrive… je suis contente que ce soit toi.'], [1, '[softly] Moi aussi.']]],
        /* fins : M celui des deux qui est la marionnette, H l'autre. Tiré au sort, donc chaque rôle existe avec les deux voix */
        fins: {
          a: [
            ['M', '[softly] C’est moi. La marionnette… c’est moi.'], ['H', 'Je sais. Je crois que je le sais depuis le début.'], ['M', 'Et ça ne te fait rien ?'], ['H', 'Si. Ça me fait que je ne pars pas sans toi. Ne bouge pas… je coupe.'], ['M', '[surprised] C’est tout ? Ça n’a même pas fait de bruit.'],
            ['H', 'Écoute… Dans la salle, ils se lèvent. Ils cherchent leurs manteaux.'], ['M', '[amazed] Attends. J’ai une sensation bizarre. Là, dans le ventre.'], ['H', '[laughs] Tu as faim ! Viens. Je t’offre ton premier petit déjeuner.'],
          ],
          b: [
            ['M', 'C’est moi. La marionnette, c’est moi.'], ['H', '[firmly] Non. Non, c’est moi.'], ['M', '[whispers] Mais qu’est-ce que tu racontes ?'], ['H', '[whispers] Chut. Regarde-le… il rit.'], ['M', 'Il a posé les ciseaux. Il a dit : « Ça, je ne savais pas le sculpter. »'],
            ['H', 'Il s’en va, avec les autres. Et ton fil… regarde. Il s’est défait tout seul.'], ['M', '[moved] Tu as menti. Pour moi.'], ['H', '[smiling] On n’en reparlera jamais. D’accord ?'],
          ],
          c: [
            ['M', 'C’est l’autre.'], ['H', 'C’est l’autre.'], ['H', '[hurt] Pourquoi tu as dit ça ?'], ['M', '[quietly] J’ai eu peur. [pause] Le rideau remonte… Va-t’en. Vite !'], ['H', '[breathless] Dehors, il fait jour. J’ai froid. J’ai faim. [voice breaking] Et je n’ai personne à qui le dire.'],
            ['H', 'Il y a un billet, dans ma poche…'], ['M', '[distant, gentle] « Je ne t’en veux pas. J’aurais dû te le dire avant. »'],
          ],
          d: [
            ['M', 'Ce n’est pas moi.'], ['H', '[after a silence] Alors… prenez-moi.'], ['M', '[shocked] Non ! Attends…'], ['H', '[gently] Ça va aller. J’ai toujours voulu faire du théâtre.'],
            ['M', '[quiet, later] J’ai nourri ton chat. J’ai répondu à tes messages. Je fais ça très bien.'], ['M', 'On est le 31 octobre. Je suis au premier rang. Comme tous les ans.'], ['H', '[whispers] Tu applaudis toujours plus longtemps que tout le monde.'], ['M', '[holding back tears] Je sais.'],
          ],
        },
      },
    },
  },
};
