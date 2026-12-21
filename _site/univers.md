# Sélénophone — univers du site

**Contenu** : 88 clips courts verticaux d'Emma Delune (1080 × 1920 pour 86 d'entre eux, 576 × 1024 pour deux), 43 s en moyenne, chacun avec sa chanson en mp3 ; plus 5 morceaux (`Mp3_Delune/`) et 13 musiques (`musique/`), soit 106 pistes. Les images sont des portraits au micro, avec des paroles incrustées. 24 clips sont en noir et blanc. Les autres sont souvent en lumière de scène chaude, avec des tenues noires.

## Projection 2076

Le **Sélénophone** est la station d'écoute d'Emma Delune en 2076. C'est un studio creusé dans le régolithe de la face cachée de la Lune. Les clips partent vers la Terre comme des lunes, une par une. Les 88 clips, dans l'ordre de leurs dossiers, forment une **lunaison** : 8 phases de 11 lunes, de la nouvelle lune au dernier croissant. Trois matières composent l'univers :

- l'hologramme, avec ses franges ;
- le régolithe, une poussière grise qui retombe lentement ;
- la lumière de projecteur, d'un cuivre lunaire.

## Palette (prompt §6.0)

**🖤 Élégance** (`#c8783a · #2f3137 · #0c0c0e`, fond nuit `#0c0c0e`). La réponse à la question des palettes a été « Au choix ». Élégance a été retenue pour trois raisons :

- les clips sont en noir et blanc ou en lumière de scène chaude, avec des tenues noires : le cuivre sur anthracite prolonge leur image ;
- Océan et Glacial s'opposeraient à la peau et aux lumières chaudes ;
- le site précédent (Vitralium) utilisait déjà Sunset.

La roue ajoute les 9 autres palettes et 16 graines tirées des couleurs les plus vives des clips, chacune en jour et en nuit. Le contraste est vérifié par `generer.py` : il échoue sous 7:1 pour le texte et sous 4,5:1 pour l'accent.

Couleurs fixes de l'univers :

| Rôle | Couleur |
|---|---|
| Nuit lunaire | `#0c0c0e` |
| Régolithe éclairé | `#f3efe8` |
| Cuivre | `#e0965a` |

## Curseur « croissant de lune » (6 champs, inscrit dans curseurs.json)

| Champ | Choix |
|---|---|
| forme | croissant de lune de 30 px. Sa phase se remplit avec le niveau du son ; il s'incline selon la vitesse. |
| centre | point cuivre `#e0965a` de 5 px, cerclé de nuit `#0c0c0e` puis de régolithe `#f3efe8`, exactement sur le point visé. |
| couleur | cuivre lunaire. Sur une affiche, il prend la couleur dominante du clip, éclaircie si elle est trop sombre pour la nuit. |
| traînée | poussière de régolithe qui retombe en gravité lunaire (1/6 g), dessinée sur canvas, 160 grains au plus. |
| survol | un satellite en orbite, 4 coins de visée qui se referment sur la carte, et la télémétrie « ☾ Regarder · titre · durée · niveau ». |
| clic | alunissage : un anneau de cratère dans le shader, et 8 à 14 éclats de régolithe en paraboles lunaires. |

## Moteur de lumière (lumiere.js)

Dans le hublot du héros, une lune en relief : une sphère de cratères éclairée en cuivre depuis le pointeur. Sa couronne suit les 16 bandes du son en cours. Partout ailleurs, la nuit, avec :

- des étoiles ;
- des braises de cuivre et de la poussière qui montent (style flamme) ;
- une lueur au bas de l'écran ;
- l'anneau de cratère au clic.

Ce voile reste à 16 % au plus au-dessus du fond. Le repli est l'aurore CSS.

## Les trois modules signature

1. **Calendrier des phases** (accueil). Les 88 clips sont 88 lunes rondes, rangées en 8 phases. L'ombre de chaque lune est un chemin SVG calculé par `generer.py` à la fraction de lunaison du clip. Au défilement, chaque lune sort de la nuit (`animation-timeline: view()`, décalage `sibling-index()`). Sans ces capacités, la phase est posée d'emblée.
2. **Éclipse sonore** (fiche). Un canvas peint la lune avec l'image du clip qui joue. L'ombre de la Terre suit le niveau du son, et une couronne de 32 rayons suit ses 16 bandes. Le spectre est mesuré sur le son de la vidéo elle-même, à 20 trames par seconde. À l'arrêt, la lune montre l'affiche, à la phase du clip.
3. **Sillage temporel** (mur, fiche).
   - Sur une affiche, le pointeur (ou les flèches ← →) fait défiler 10 instants du clip, pris sur une planche à intervalles égaux.
   - Dans la fiche, une chronophotographie de ces 10 instants : un clic place la vidéo à l'instant choisi.

Et **Vidéos à la suite** : un lecteur qui enchaîne les 88 clips, dans l'ordre ou au hasard, avec le clavier.

## Titres des clips

Les clips n'ont aucun titre dans leurs métadonnées. Chaque fiche porte donc soit les paroles incrustées sur l'affiche, à 10 % du clip, relevées à l'œil, soit, sans paroles à cet instant, la scène décrite (`LECTURES` dans `generer.py`). Rien n'est inventé au-delà de ce qu'on voit.
