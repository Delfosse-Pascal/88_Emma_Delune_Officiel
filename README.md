# Sélénophone : 88 clips d'Emma Delune

Site statique, hors ligne, autour des **88 clips courts d'Emma Delune** et de leurs **106 chansons et musiques**. Son univers : le *Sélénophone*, une station d'écoute creusée en 2076 sur la face cachée de la Lune. Chaque clip y est une lune, et les 88 forment une lunaison de 8 phases de 11 clips. Le détail de l'univers, du curseur et des modules est dans `_site/univers.md`.

> **Les médias ne sont pas dans ce dépôt** : vidéos `.mp4`, musiques `.mp3`, affiches, planches et spectres. Le dépôt ne garde que les fichiers texte de la racine et des sous-dossiers directs (`.gitignore` en liste blanche). Le site complet s'ouvre depuis le **dossier local**, qui contient les médias.

## Objectif

Regarder et écouter les clips d'une artiste sans serveur ni connexion : on ouvre `index.html` d'un double clic. Tout est en HTML, CSS et JavaScript, sans build et sans framework. Les données passent par `<script src>` et non par `fetch`, ce qui permet au site de marcher en `file://`.

## Fonctionnalités

- **Accueil**
  - hublot lunaire où un clip « se lève » ;
  - calendrier des phases : 88 lunes, l'ombre de chacune calculée selon sa place dans la lunaison ;
  - lune du jour ;
  - salles ;
  - mur des affiches : filtres par famille d'image, recherche par paroles, scène, numéro ou `#couleur`, pipette ;
  - ruban des lunes.
- **Fiche d'un clip** (`pages/clip-NN.html`, 88 pages)
  - la vidéo ;
  - l'**éclipse sonore** : une lune peinte avec l'image du clip, dont l'ombre et la couronne suivent le spectre réel du son de l'image ;
  - le **sillage temporel** : 10 instants du clip, un clic place la vidéo à l'instant choisi ;
  - la chanson du clip ;
  - les clips voisins.
- **Vidéos à la suite** (`pages/suite.html`) : les 88 clips l'un après l'autre, dans l'ordre ou au hasard, en boucle. Flèches ← → et Espace.
- **Carte des empreintes** (`pages/carte.html`) : les 88 clips placés selon leur ressemblance (analyse en composantes principales sur la clarté, les couleurs OKLab et le son). De près, les points deviennent des affiches.
- **Salle d'écoute** (`pages/ecoute.html`) : les 106 pistes, chacune avec son spectre en 16 bandes et son onde cliquable.
- **Lecteur en fenêtre** (`_site/musique.html`, la platine du Sélénophone) : il ouvre une seule fenêtre pop-up. Son spectre éclaire aussi les pages ouvertes.
- **Sillage sur les affiches** : sur une affiche, le pointeur (ou ← → au clavier) fait défiler 10 instants du clip.
- **Curseur « croissant de lune »** :
  - un point cuivre exactement sur le point visé ;
  - une phase qui se remplit avec le son ;
  - de la poussière de régolithe en gravité lunaire ;
  - une visée et une télémétrie sur les affiches ;
  - un alunissage au clic.

  Sur écran tactile, le curseur système est gardé.
- **Moteur de lumière WebGL2** (`_site/lumiere.js`) : une lune à cratères dans le hublot, puis étoiles, braises cuivre et anneau de cratère au clic. Le repli est une aurore CSS.

## Utilisation

1. Ouvrir `index.html` dans Chrome, Edge ou Firefox récent, depuis le dossier local.
2. **Pop-ups** : le bouton ♫ Musique ouvre le lecteur dans une fenêtre. Si le navigateur la bloque, un message le dit. Autorisez alors les pop-ups pour ce fichier.

### Barre de commandes (fixée en haut)

| Bouton | Effet |
|---|---|
| ⌂ Accueil | retour à l'accueil |
| Aa Police | 9 polices, de Didone à Consolas |
| ◐ Thèmes | roue des thèmes : 10 palettes, graines tirées des clips, jour / nuit / auto, caméléon |
| ♫ Musique | lecteur en fenêtre |
| ⌘ Console | console de bord |
| ⚄ Hasard | un clip au hasard |
| ✺ Spectacle | plein écran, dérive d'un clip à son plus proche voisin |
| ▶ À la suite | lecture continue des 88 clips |

### Console et raccourcis

- **Ctrl+K** ou **/** ouvre la console.
  - La recherche est floue, sur les paroles, les scènes et les numéros : « détriut » trouve « détruit. ».
  - Commandes : `nuit`, `jour`, `auto`, `thèmes`, `thème <nom>`, `hasard`, `musique`, `accueil`, `carte`, `calendrier`, `à la suite`, `écoute`, `spectacle`, `veille`, `caméléon`, `mes sites`.
- **Échap** ferme toute fenêtre et rend le focus.
- Flèches ← → dans le ruban, sur une affiche (sillage), dans le spectacle et dans « À la suite ».

## Palette et thèmes

La palette par défaut est **Élégance** (`#c8783a · #2f3137 · #0c0c0e`, fond de nuit `#0c0c0e`), choisie parce que :

- les clips sont en noir et blanc ou en lumière de scène chaude, avec des tenues noires : le cuivre sur anthracite prolonge leur image ;
- Océan et Glacial s'opposeraient aux peaux et aux lumières chaudes.

La roue propose aussi les 9 autres palettes et 16 graines tirées des couleurs les plus vives des clips, chacune en jour et en nuit. Le choix est gardé d'une visite à l'autre.

Le contraste est vérifié à la génération, qui s'arrête en cas d'échec :

- texte ≥ 7:1 ;
- accent ≥ 4,8:1 ;
- bordures ≥ 3:1.

Il est mesuré sous la lumière à 16 % et sous le verre. Les couleurs critiques sont verrouillées contre toute feuille distante.

## Organisation des fichiers

```
index.html                 accueil
pages/                     88 fiches clip-NN.html, carte.html, ecoute.html, suite.html
_site/generer.py           générateur (lit les médias, écrit les pages et donnees.js)
_site/medias.py            sondes audio et spectres (cache)
_site/videos.py            analyse des vidéos : couleurs, clarté, affiches, planches
_site/site.js, effets.js   socle et modules ; lumiere.js (WebGL2) ; lecteur.js, platine.js ; capacites.js
_site/site.css             feuille unique
_site/donnees.js, ambiances.js   données injectées par <script>
_site/univers.md           univers, palette, curseur, shader, modules
_site/capacites.json       radar des capacités du navigateur
Emma_Delune_Officiel/, Mp3_Delune/, musique/   médias (sur le disque seulement)
```

Restent **sur le disque seulement**, à cause de la profondeur ou du type :

- `_site/miniatures/` (affiches et planches) ;
- `_site/spectres/` (spectres par piste) ;
- `_site/cache/` ;
- `_site/tests/`, le banc de test (`*.mjs`, captures).

## Régénération

```
python _site/videos.py      # analyse des vidéos → cache/videos.json, miniatures/
python _site/medias.py      # sondes et spectres des sons → cache/, spectres/
python _site/generer.py     # pages + données ; --sans-inscription : sans toucher la bibliothèque de sites
```

Prérequis : Python 3.12 avec numpy et Pillow, ainsi que ffmpeg pour les médias.

## Tests (dossier local)

```
node _site/tests/banc.mjs tout      # Chrome headless par CDP : socle, modules, réduit, contraste, optique, perf, a11y, retouches, capacités, hors-ligne
python _site/tests/verifier_liens.py
```

- Les captures et les résultats sont écrits dans `_site/tests/captures/`.
- Il faut Node 22 ou plus et Google Chrome.

## Capacités du navigateur et replis

| Capacité | Usage | Repli |
|---|---|---|
| WebGL2 | moteur de lumière, lune à cratères | aurore CSS |
| `animation-timeline: view()`, `sibling-index()` | les lunes du calendrier sortent de la nuit au défilement | phases posées d'emblée |
| Popover | curseur au-dessus des fenêtres modales | curseur système dans les fenêtres |
| View Transitions | fondu au changement de thème | changement immédiat |
| `backdrop-filter` avec SVG | verre liquide des panneaux (Chromium) | flou simple |
| (aucune API audio : en `file://` l'analyse en direct est muette) | spectre réel pré-calculé par `medias.py` (16 bandes, 20 trames/s), lu en synchronie avec la lecture | — |
| `prefers-reduced-motion`, `prefers-contrast`, `forced-colors`, `prefers-reduced-transparency` | tout figé et visible, aurore, curseur système, panneaux opaques | — |

Un garde-fou à paliers allège les effets quand l'affichage reste plus de 2 s sous 50 images par seconde, et les rétablit au retour à 60.

## Informations utiles

- Les titres viennent des paroles incrustées dans chaque clip, relevées à l'œil sur l'affiche. Quand il n'y a pas de paroles, c'est la scène décrite qui sert de titre.
- Le menu des sites (`✦ Mes sites`) et le menu de liens viennent du registre local de la bibliothèque. Une feuille ou un script distant n'est qu'un bonus.
