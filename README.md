# Veilleurs

Jeu d'aventure coopératif à deux, en vue subjective, dans le navigateur. Cinq histoires indépendantes, trente-quatre lieux, plusieurs fins.

| | Histoire | Lieu |
|---|---|---|
| 1 | Trois heures sept | un pensionnat arrêté sur la même minute |
| 2 | Hôtel Belle-Nuit | un hôtel qui garde les souvenirs |
| 3 | La Dernière Lumière | un phare éteint exprès |
| 4 | Puits n° 9 | une mine murée en 1906 |
| 5 | Le Théâtre Corbin | l'un des deux joueurs est une marionnette, tirée au sort |

L'un voit les signes cachés, l'autre entend les sons cachés. Un simple appui dissout la créature visée ; deux magies lâchées ensemble déchirent les voiles d'ombre. Si l'un est retenu, l'autre vient le libérer. Rien ne surgit au visage : l'inquiétude vient des lieux.

Dans la première histoire (dix-huit lieux), des hurleurs courent vers les joueurs. Certains font partie de l'histoire, d'autres surgissent au hasard (`rode` dans `js/a1.js`). On les entend cinq secondes avant de les voir, ils apparaissent toujours loin, courent en zigzag, ne se touchent qu'en les visant vraiment (`vise` dans `js/hurle.js`, viseur orange), et il faut de quatre à dix coups pour en venir à bout : chaque coup ne les fait reculer que d'un petit pas, et ils repartent aussitôt. Ils blessent ; à zéro, on reprend au début de l'épreuve en cours.

## Jouer

https://francoisguitare.github.io/veilleur/

Le jeu s'installe comme une application : l'ouvrir une fois dans Chrome ou Edge (ou Safari sur Mac et iPhone), puis « Installer le jeu ». Il a alors son icône et sa fenêtre, se copie en entier sur l'ordinateur, s'ouvre même sans internet (en solo ou sur un seul écran) et se met à jour tout seul.

Le dossier est un site statique : il faut le servir par un serveur web (`npx serve`, GitHub Pages…), pas l'ouvrir en double-cliquant.

- **Chacun son écran** : l'un lance la partie et donne son code à quatre chiffres, l'autre choisit « Rejoindre avec un code » et le tape. Un ordinateur garde toujours le même code, et l'autre s'en souvient : la fois suivante, un clic suffit. On peut taper le code avant que la partie soit lancée. Liaison directe par PeerJS, dont le serveur public ne sert qu'à la mise en relation : il faut internet des deux côtés pour se retrouver.
- **Même écran** : clavier et souris à gauche, manette ou flèches + Entrée + Maj droite à droite.
- **En solo** : le jeu tient l'autre personnage, Tab pour changer.

Pas de narrateur : ce sont les deux personnages qui se parlent. Ils découvrent les lieux, disent ce qu'il faut faire, lisent les papiers à voix haute et réagissent. Celui que l'on joue répond à l'autre. Avec deux ordinateurs côte à côte (« Même pièce »), chaque ordinateur parle pour son personnage, une réplique à la fois ; à distance, choisir « Chacun chez soi ». N passe la réplique en cours, R fait redire l'objectif. Un simple regard sur un portrait, une affiche ou un signe pâle affiche son nom en grand, et le personnage le dit. Les menus sont muets.

ZQSD ou flèches : marcher. Souris : regarder. Clic maintenu : charger la magie, relâcher pour la lancer (un simple appui lance un petit éclat). E : agir. H : indice. Sur téléphone : pouce gauche pour marcher, pouce droit pour regarder.

## Fabrication

- `js/a1.js` … `a5.js` : les histoires (décor, objets, étapes, papiers). `vus` : ce qu'un regard fait lire dans le décor (prénom, année, étiquette), avec le signe pâle associé.
- `js/dialogues.js` : tout ce que se disent les deux personnages, `[qui, réplique]` ; les mots entre crochets sont des indications de jeu pour la voix, jamais affichées. `js/parle.js` : quand ils le disent. `js/voice.js` : la file des répliques, et l'accord entre deux ordinateurs. `js/dit.js` : la liste complète des répliques.
- Après tout changement de texte : `node tools/voix.mjs` dit ce qui n'a pas encore de voix, `--fait` l'enregistre (clé ElevenLabs) et refait les paquets `snd/v_*.bin` : chaque scène est jouée d'une traite par les deux voix, puis découpée. `python3 tools/relecture.py` vérifie que chaque réplique dit bien son texte et n'est pas coupée.
- `mdl/` : personnages, objets à ramasser, marionnettes, public du théâtre, meubles, livres, bocaux. Corps de base MakeHuman (CC0), vêtements simulés, objets et lumière cuits avec Blender (`tools/persos/`), animés dans `js/perso.js` et `js/actors.js`. `B.modele(nom)` en pose un dans un décor ; `tools/persos/figer.py` fige un personnage dans une pose, `salle.py` l'assoit dans la salle, `meubles.py` fait les meubles, `allege.py` en tire une version légère ; `statue.py` taille la statue de la cour (`js/statue.js`). `enigmes.py` photographie le cadran du coffre et le clavier du piano des fenêtres d'énigme, `enigmes_web.py` les range dans `art/`.
- `art/`, `tex/foret`, `tex/arbres` : peintures et décor de théâtre. Un rendu simple (`decors.py`, `foret.py`, `vedettes.py`…) repeint au pinceau par `peindre.py` et `foret_tex.py`.
- `js/hurle.js` : règles des hurleurs, santé, points de reprise (étape `hu: [{ nv, pv, m, after, p }]`, `p` : endroits où il peut apparaître, le plus éloigné est pris). `js/monstres.js` : leur silhouette, leurs gestes et leurs bruits. `js/epreuves.js` et `js/objs2.js` : boîtes à cris, tuyaux de vapeur, « un, deux, trois, soleil », balance, cloche. `js/a1b.js` : les quatre lieux du sous-sol des Aulnes.
- `js/a1c.js` : les lieux des neuf peurs. `js/manege.js`, `js/batisse.js`, `js/poupees.js` : la maison de poupées (règles, murs fixes, image). `js/epoques.js`, `js/maitre.js`, `js/objs4.js` : la classe de 1987 (chacun dans une époque, à 40 m d'écart sur le même plan ; le Maître et ses pas de craie ; l'arbre, les ardoises, les empreintes). `js/maree.js`, `js/vague.js`, `js/objs9.js` : la marée (une eau noire qui avance dans les couloirs, et deux enfants qui courent devant). `js/flou.js`, `js/chambre.js`, `js/objs8.js` : la chambre noire (de vraies photos du lieu, où l’on voit celui que l’œil ne voit pas). `js/ombre.js`, `js/ombres.js`, `js/objs7.js` : les ombres (une salle ronde, une lampe ; tout ce qui passe devant est projeté sur le mur, où vit le loup). `js/echo.js`, `js/ecouteur.js`, `js/objs6.js` : la bibliothèque (dans le noir, chaque bruit dessine les lieux, voir `onde` dans `js/render.js` ; l’Écouteur, aveugle, va vers ce qu’il entend). `js/a1d.js`, `js/bains.js`, `js/noyee.js`, `js/objs5.js` : les bains (l'eau en cases d'un mètre, gelée par Sacha pour quelques secondes ; la Noyée suit les pas sur la glace, ou la lumière de Camille). `js/betes.js` : créatures qui vivent dans le lieu (`bt` dans une étape : `mq` mannequin, `vl` Veilleuse, `po` poupée, `ma` Maître, `no` Noyée, `ec` Écouteur, `lo` loup des murs, `fl` enfant invisible, `mr` marée), `js/peurs.js` : leurs épreuves, `js/spectres.js` : leur image et leurs bruits (`tools/peurs.py`), `js/objs3.js` : leurs objets.
- `js/logic.js` : règles et créatures. `js/render.js` : image. `js/ui.js` : énigmes à l'écran.
- `js/net.js` : le code de l'ordinateur, la mise en relation et les reprises (coupure, page rechargée, troisième personne). `js/appli.js` et `sw.js` : installation, copie du jeu sur l'ordinateur, ouverture sans internet, mises à jour. `manifest.webmanifest` et `icones/` : la fiche et les icônes de l'application (`tools/persos/icone.py` dessine la lanterne, `tools/icones.py` en tire les tailles).
- `node tools/version.mjs` : à lancer avant chaque mise en ligne. Il calcule l'empreinte de chaque fichier (`js/liste.js`) ; chaque adresse la porte, si bien qu'un ordinateur ne reprend que ce qui a changé et ne mélange jamais deux versions. `--verifie` contrôle sans rien écrire.
- `node tools/porte-seul.mjs` : en mode seul, le compagnon fait bien sa part devant les portes.
- `node tools/passages.mjs` : on passe toutes les sorties l’un après l’autre, sans jamais marcher dans le vide.
- `node tools/test.mjs` : deux robots jouent chaque aventure en entier (`FIN=b`, `LENT=1`, `SOLO=1`, voir l'en-tête).
- `node tools/bake.mjs a1-1 … --q=0.6` : recalcule la lumière d'un lieu, à relancer après tout changement de décor (`NODE_DEPS` : dossier contenant three, three-mesh-bvh et sharp).
- `python3 tools/sons.py` : bruitages et ambiances ; `tools/hurleurs.py` : hurlements (jeu d'acteur dans `tools/sons/cris/`, transformé) et bruits du sous-sol ; puis `node tools/paquets.mjs` pour les regrouper. `python3 tools/matieres/matieres.py` : matières des murs, sols et meubles, composées à partir de vraies photos de [Poly Haven](https://polyhaven.com) et d'[ambientCG](https://ambientcg.com), libres de droits (CC0) ; `etoffes.py` : tissus des manches, plis de linge des silhouettes et paille des chaises ; `ranger.py` range ces photos dans `tools/matieres/photos/` (non versionné). Voix : ElevenLabs. Lettres : IM Fell, Alegreya Sans et Playwrite, libres (`lib/polices/LICENCE.txt`).
