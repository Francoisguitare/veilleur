# Veilleurs

Jeu d'aventure coopératif à deux, en vue subjective, dans le navigateur. Cinq histoires indépendantes, une vingtaine de lieux, plusieurs fins.

| | Histoire | Lieu |
|---|---|---|
| 1 | Trois heures sept | un pensionnat arrêté sur la même minute |
| 2 | Hôtel Belle-Nuit | un hôtel qui garde les souvenirs |
| 3 | La Dernière Lumière | un phare éteint exprès |
| 4 | Puits n° 9 | une mine murée en 1906 |
| 5 | Le Théâtre Corbin | l'un des deux joueurs est une marionnette, tirée au sort |

L'un voit les signes cachés, l'autre entend les sons cachés. Un simple appui dissout la créature visée ; deux magies lâchées ensemble déchirent les voiles d'ombre. Si l'un est retenu, l'autre vient le libérer. On ne perd jamais, et rien ne surgit au visage : l'inquiétude vient des lieux.

## Jouer

https://francoisguitare.github.io/veilleur/

Le dossier est un site statique : il faut le servir par un serveur web (`npx serve`, GitHub Pages…), pas l'ouvrir en double-cliquant.

- **Chacun son écran** : un code à cinq signes ou un lien. Liaison directe par PeerJS, dont le serveur public ne sert qu'à la mise en relation.
- **Même écran** : clavier et souris à gauche, manette ou flèches + Entrée + Maj droite à droite.
- **En solo** : le jeu tient l'autre personnage, Tab pour changer.

Tout est lu à voix haute, une phrase à la fois. Avec deux ordinateurs côte à côte (« Même pièce »), un seul parle à la fois ; à distance, choisir « Chacun chez soi ». N passe la phrase en cours, R relit l'objectif. Un simple regard sur un portrait, une affiche ou un signe pâle affiche son nom en grand, et la voix le dit.

ZQSD ou flèches : marcher. Souris : regarder. Clic maintenu : charger la magie, relâcher pour la lancer (un simple appui lance un petit éclat). E : agir. H : indice. Sur téléphone : pouce gauche pour marcher, pouce droit pour regarder.

## Fabrication

- `js/a1.js` … `a5.js` : les histoires (décor, objets, étapes, textes). `vus` : ce qu'un regard fait lire dans le décor (prénom, année, étiquette), avec le signe pâle associé.
- `js/dit.js` : toutes les phrases lues. `js/voice.js` : qui parle, et quand (un seul ordinateur à la fois).
- Après tout changement de texte : `node tools/voix.mjs` dit ce qui n'a pas encore de voix, `--fait` l'enregistre (clé ElevenLabs) et refait les paquets `snd/v_*.bin`. `python3 tools/relecture.py` vérifie que chaque enregistrement dit bien son texte.
- `mdl/` : personnages, objets à ramasser, marionnettes, public du théâtre, meubles, livres, bocaux. Corps de base MakeHuman (CC0), vêtements simulés, objets et lumière cuits avec Blender (`tools/persos/`), animés dans `js/perso.js` et `js/actors.js`. `B.modele(nom)` en pose un dans un décor ; `tools/persos/figer.py` fige un personnage dans une pose, `salle.py` l'assoit dans la salle, `meubles.py` fait les meubles, `allege.py` en tire une version légère ; `statue.py` taille la statue de la cour (`js/statue.js`). `enigmes.py` photographie le cadran du coffre et le clavier du piano des fenêtres d'énigme, `enigmes_web.py` les range dans `art/`.
- `art/`, `tex/foret`, `tex/arbres` : peintures et décor de théâtre. Un rendu simple (`decors.py`, `foret.py`, `vedettes.py`…) repeint au pinceau par `peindre.py` et `foret_tex.py`.
- `js/logic.js` : règles et créatures. `js/net.js` : liaison. `js/render.js` : image. `js/ui.js` : énigmes à l'écran.
- `node tools/version.mjs` : à lancer avant chaque mise en ligne (évite un mélange d'anciens et de nouveaux fichiers en cache).
- `node tools/porte-seul.mjs` : en mode seul, le compagnon fait bien sa part devant les portes.
- `node tools/test.mjs` : deux robots jouent chaque aventure en entier (`FIN=b`, `LENT=1`, `SOLO=1`, voir l'en-tête).
- `node tools/bake.mjs a1-1 … --q=0.6` : recalcule la lumière d'un lieu, à relancer après tout changement de décor (`NODE_DEPS` : dossier contenant three, three-mesh-bvh et sharp).
- `python3 tools/sons.py` : bruitages et ambiances, puis `node tools/paquets.mjs` pour les regrouper. `python3 tools/matieres/matieres.py` : matières des murs, sols et meubles, composées à partir de vraies photos de [Poly Haven](https://polyhaven.com) et d'[ambientCG](https://ambientcg.com), libres de droits (CC0) ; `etoffes.py` : tissus des manches, plis de linge des silhouettes et paille des chaises ; `ranger.py` range ces photos dans `tools/matieres/photos/` (non versionné). Voix : ElevenLabs.
