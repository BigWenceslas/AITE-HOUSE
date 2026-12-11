# Mise en scène de l'interface

La grammaire du mouvement pour les vidéos de chaîne : caméra, curseur, mise
au point, typographie, graphiques, transitions et rythme. Pour chaque
réglage : sa valeur, sa source, et sa traduction en geste du moteur, avec ce
qui **existe** déjà et ce qui est **à ajouter**. Sources consultées le
11/12/2026. Les alertes et refus du check cités ici sont, eux aussi, à
ajouter.

## Les règles de base

Ces règles viennent de la doc HyperFrames, page « motion », qui montre
chaque règle en vidéo avec et sans.

| Règle | Conséquence dans le moteur |
|---|---|
| Un élément arrivé ne bouge plus ; seul ce qui change vraiment reste animé | pas de « respiration » décorative sur l'interface |
| La caméra bouge pour aller quelque part | un `camera()` vise toujours une cible nommée |
| Les entrées se chevauchent, elles ne se suivent pas | stagger de 60 ms, pas d'attente entre éléments |
| Une idée par mouvement | montée et fondu ; ni rotation ni zoom sur un texte |
| Aucun dépassement (back, elastic) sur un texte, une interface ou un chiffre | un compteur qui dépasse 42 affiche un nombre faux : c'est la règle « rien d'inventé » appliquée au mouvement |
| Rythme : 1 à 4 s par idée en bande-annonce, 7 à 10 s sur un même cadre en démonstration | le check refuse un plan d'interface de plus de 10 s sans action |
| Sobriété (Apple, Human Interface Guidelines) : pas de mouvement pour le mouvement ; le zoom, la rotation et le mouvement en périphérie peuvent incommoder | budget de mouvement, plus bas |

## Ce que le moteur sait déjà

| Besoin | Geste existant | Limite |
|---|---|---|
| Désigner | `anneau`, `clic` (onde dorée), `survol` | le bouton lui-même ne s'enfonce pas |
| Saisir | `saisir` (caractère par caractère) | pas de curseur texte clignotant |
| Changer de vue | `vue` (fondu et glissement x:30) | pas de transition liée |
| Chiffres | `compter` (fr-FR, décimales, préfixe, suffixe) | pas de rouleau, pas de graphique tracé |
| Défiler | `defiler`, avec correction des cibles (`decalage()`) | modèle à reprendre pour la caméra |
| Faire entrer une scène | `Video.entree` (autoAlpha, y/x, échelle, stagger, power3.out) | une seule courbe pour tout |
| Titres | mots ou lettres en stagger, trait d'or | pas de masque, pas de surligné |
| Caméra | aucune | `#app` est fixe, plein cadre |

## Courbes et durées de marque (à ajouter)

Une table `EASE` déclarée une fois dans `pgest-motion.js` avec `CustomEase`
(inclus dans `gsap@3.15.1`, gratuit pour un usage commercial depuis le
30/04/2025). Elle remplace les `power2/power3` épars.

| Jeton | Courbe | Usage | Source |
|---|---|---|---|
| `entree` | 0.05, 0.7, 0.1, 1 | ce qui arrive | Material 3, « emphasized decelerate » |
| `sortie` | 0.3, 0, 0.8, 0.15 | ce qui part | Material 3, « emphasized accelerate » |
| `geste` | 0.2, 0, 0, 1 | ce qui bouge en restant à l'écran | Material 3, standard |
| `camera` | 0.77, 0, 0.175, 1 | caméra, grands déplacements | Emil Kowalski, ease-in-out marqué |

| Mouvement | Durée vidéo | Repère |
|---|---|---|
| Entrée d'élément | 0,45 s | interface : environ 300 ms (NN/g) ; une vidéo peut aller 1,5 à 2 fois plus long |
| Sortie | 0,3 s | interface : 200 à 250 ms |
| Décalage entre éléments d'une liste | 60 ms | 30 à 80 ms (Kowalski) |
| Caméra | 0,9 à 1,2 s | ui-focus-zoom : 1,1 s |
| Échelle de départ d'une entrée | 0,96 (jamais 0) | Kowalski : de 0,9 à 0,97 avec opacité 0 |
| Fondu enchaîné entre deux `vue` | avec `blur(2px)` pendant le fondu | Kowalski |

On n'utilise jamais `ease-in` seul pour une entrée.

## Caméra (à ajouter : `camera()`, `cadrer()`)

Réglages relevés dans le code des composants HyperFrames (catalogue,
vérifiés) :

| | `ui-focus-zoom` | `cursor-zoom-follow` |
|---|---|---|
| Zoom | 1,6 par défaut (1 à 3) | 1,8 par défaut (1,2 à 2,6) |
| Entrée | 0,9 s, power3.out, depuis l'échelle 0,965 | poussée de 0,85 s, power3.inOut |
| Mouvement | 1,1 s, power2.inOut | ressort à amortissement critique (omega 6) qui vise 60 % du chemin vers le clic suivant |
| Fin | immobilité de 0,35 s avant la fin ; panoramique borné (`panMax`) | retour à 1× en 1,0 s, power3.inOut |
| Piège | pas de `will-change` : il produisait des images différentes après un saut dans le temps | idem |

**Mise en œuvre dans le moteur** :
1. Une boîte `#monde` dans `sc-app`, autour de l'écran rejoué, transformée
   en `translate(x, y) scale(s)` avec `transform-origin: 0 0`. La
   translation vaut T = −décalage × s, bornée pour que l'écran couvre
   toujours le cadre.
2. `camera(cible, zoom=1.6, d=1.1)` côté Python : il mesure la cible, émet
   une op `camera` avec son instant, et enregistre l'état dans
   `plan.cameras` (comme `Video.defilements`).
3. Côté JS, `OPS.curseur`, `OPS.clic` et `OPS.anneau` transforment les
   cibles mesurées à 1× avec l'état de caméra à l'instant du geste :
   x_écran = x × s + tx. Le calque curseur (piste 9) reste hors de `#monde`
   et garde sa taille.
4. Règle : **aucun geste de curseur pendant un mouvement de caméra**.
   Comme la caméra est immobile pendant le geste, une seule transformation
   suffit.
5. `cadrer()` revient à 1× (respiration) avant de changer de panneau.

**Quand zoomer** (open-design.ai, « product demo zoom effects ») :
- associer un plan de contexte (1×) et un plan de détail qui partagent un
  repère (titre du rapport, libellé) ;
- le temps de lecture ne commence qu'une fois le texte lisible, jamais
  pendant le mouvement : on tient le plan au moins le temps de lecture de la
  légende (17 car./s), et jamais moins de 1,2 s ;
- plusieurs actions dans le même panneau : on reste zoomé, on ne dézoome pas
  pour rezoomer ;
- on coupe un zoom qui ne montre qu'un trajet de curseur, et on ne bouge pas
  la caméra seulement parce que la scène paraît statique.

Réglages conseillés : 1,4 à 1,8 sur un formulaire, 2 à 2,4 au plus sur un
champ ou un montant (FCFA, solde). Sur téléphone, l'image 1080p est réduite
environ cinq fois : un montant se lit en plan de détail.

## Curseur (à améliorer)

| Aujourd'hui | Cible | Source |
|---|---|---|
| ligne droite, power2.inOut | arc : point de contrôle décalé de 8 à 12 % de la distance, perpendiculaire au trajet, sens alterné selon l'indice du geste (déterministe) | Screen Studio (curseur lissé) ; cursor-zoom-follow (trajectoire quadratique) |
| arrivée au moment du clic | départ environ 0,7 s avant le clic, arrivée 0,2 s en avance (0,4 s avant un choix dans un menu), arrivée en power3.out | cursor-zoom-follow |
| seule la flèche réagit | le bouton s'enfonce (80 ms, puis retour en 200 ms), puis anneau de 0,35 s | cursor-zoom-follow |
| taille actuelle | 48 à 64 px en 1080p (64 px dans le composant à 1920 de large) | cursor-zoom-follow ; lecture sur téléphone |
| saisie sans curseur texte | barre d'insertion visible pendant `saisir` | |

Profil de caméra « Focused » (Screen Studio) : la caméra se stabilise avant
que la voix ne nomme le libellé.

## Mise au point et focus (à ajouter : `isoler()`)

Pour isoler un composant :
- les autres panneaux passent à `filter: blur(6px)` et à une opacité de 0,6 ;
- le composant isolé passe à l'échelle 1,04, avec une ombre ;
- le flou ne dépasse jamais 8 px, pour que l'interface reste reconnaissable
  (à vérifier sur la planche).

Variante du catalogue : `yt-feather-highlight` (tout s'assombrit sauf une
ellipse douce). Coût : les grands `filter: blur()` et `backdrop-filter`
comptent parmi les postes les plus chers du rendu (25,0 s contre 9,8 s pour
300 images, avec une seule déclaration CSS de différence, doc HyperFrames
« performance »). On les garde courts et localisés.

## Perspective 2.5D (plans « héros » seulement)

La version maison, en CSS pur :
- `perspective: 1600px` sur le parent ;
- l'écran entre en `rotateX(8deg) rotateY(-12deg)` et revient à 0 en 1,2 s
  (jeton `entree`) ;
- le DOM reste net en 1440p et compatible avec le flou de mouvement.

Option du catalogue : `filmed-screen` (inclinaison et flou de profondeur).
Il demande HTML-in-Canvas et WebGL2 et se rend plus lentement ; sans ces
fonctions, la scène est rendue sans l'effet.

Règles :
- 2 plans en 2.5D au plus par vidéo (ouverture, écran clé) ;
- jamais sur une étape où il faut lire un libellé ;
- l'interface rejouée n'est jamais passée en texture WebGL (elle perdrait
  sa netteté).

## Typographie cinétique (à ajouter)

| Geste | Outil | Règle |
|---|---|---|
| Titre révélé ligne par ligne | `SplitText` (`mask: 'lines'`) | découper après `document.fonts.load(...)` ; timeline enregistrée en dernier |
| Mot-clé surligné, flèche, soulignement | `DrawSVGPlugin` (tracé) | le doré reste réservé à ce qui désigne |
| « Avant » barré, « après » révélé | modèle `strikethrough-replace` | ex. « registre papier » barré, remplacé par « AITE ECM » |
| Passage d'une carte à l'écran détaillé | `Flip` | transition liée |
| Annotation posée sur l'interface | bulle ou flèche dans un calque à part | porte ses propres dérogations `data-layout-allow-*`, élément par élément |
| Interdit | `ScrambleText` sur un libellé exact ; dépassement sur un chiffre | le libellé affiché doit toujours être juste |

Les plugins se copient depuis `gsap@3.15.1/dist/` dans `shared/` (pas de
CDN : pas de réseau pendant le rendu) et s'enregistrent avant la
construction de la timeline en pause.

## Graphiques animés (à ajouter)

| Besoin | Geste | Source des valeurs |
|---|---|---|
| Gros chiffre | `compter` (existe) ou rouleau (`number-wheel`) | `demo.py` |
| Courbe qui se trace | `courbe` : `stroke-dashoffset` de la longueur à 0 | `demo.py` |
| Anneau, donut | `anneau_donut` : arc SVG | `demo.py` |
| Histogramme, barres | `vue_barres` (existe) ; `histogramme` | `demo.py` |
| Occupation des chambres | grille colorée case par case | `demo.py` |

Tout part de zéro avec `'immediateRender': True`. Les valeurs sont celles du
jeu de démonstration, identiques dans toute la série, avec la mention
« données de démonstration ». Le bloc `chart-story` du catalogue sert de
modèle : il se relit et ne s'intègre qu'après vérification du déterminisme.

## Transitions entre scènes (à ajouter : champ `transition`)

Une bonne transition est causée par un élément à l'écran : zoom à travers
un bouton, carte qui devient la scène suivante. Un fondu sortant suivi d'un
fondu entrant laisse un creux (doc HyperFrames « motion »). Le champ
`transition` n'accepte que des noms de cette liste fermée :

| Liste blanche (calme à moyenne énergie) | Liste noire |
|---|---|
| `fondu-flou` (0,5 à 0,8 s), `transitions-push`, `cinematic-zoom` (une fois, vers l'écran clé), `match-cut` maison (même élément d'une scène à l'autre) | `glitch`, `swirl`, `shatter`, `ridged-burn`, toute transition « forte » : contraires à l'image d'une banque ou d'un hôtel |

- 3 à 5 types au plus par film.
- Une transition ne doit pas suggérer une automatisation que le logiciel ne
  fait pas : un courrier ne « s'attribue pas tout seul » si c'est un agent
  qui l'impute.
- Installation : `npx hyperframes add <nom>`, puis adaptation au plan.

## Budget de mouvement par vidéo

- Un seul mouvement de caméra à la fois ; pas de zoom pendant un défilement.
- 2 plans en 2.5D au plus.
- Pas de curseur pendant un mouvement de caméra.
- Le check alerte si deux gestes `camera` se chevauchent.

## Cadence, netteté, flou de mouvement

| Option | Effet | Coût | Quand |
|---|---|---|---|
| `data-fps` ou `--fps 60` (de 1 à 240 ; 30 par défaut) | caméra et curseur plus fluides | environ ×2 en rendu ; `presentateur.IMAGES` doit suivre | vidéos longues à caméra ; 30 i/s ailleurs, et moins de 30 pour LinkedIn |
| `--resolution landscape-1440p` | texte HTML, SVG et CSS redessinés nets ; images 1080p seulement agrandies ; canvas et WebGL à leur taille | rendu plus long ; débit d'envoi de 16 Mbit/s | master YouTube |
| `data-motion-blur="on"`, obturateur à 180°, palier `filter` | flou sur les objets rapides ; les objets lents restent nets | rendu 2 à 2,9 fois plus long ; non identique au bit près selon le nombre de workers | livraison YouTube seulement ; épreuves en `--page-motion-blur off` |
| `--chroma-subsampling 444` | couleurs du texte plus nettes | environ ×2 ; mal lu par Firefox et les lecteurs Windows | archive seulement ; YouTube demande du 4:2:0 |

Le palier `capture` du flou de mouvement fait passer derrière la traînée
tout ce qui est posé devant un objet en mouvement (médaillon, bulles) : on
reste en `filter`. Ces options demandent HyperFrames 0.10.x : la montée de
version se teste sur une branche, contre un rendu de référence.

## Format vertical et lisibilité

- En 9:16, 1:1 et 4:5, l'interface 16:9 n'est **pas réduite** : la caméra
  cadre la zone active et suit le curseur.
- Les sous-titres incrustés vont dans la zone sûre, jamais par-dessus un
  libellé d'interface.
- La planche contact est relue réduite à 640×360 (16:9) ou 360×640 (9:16) :
  un libellé, un chiffre ou une légende illisible à cette taille demande un
  zoom.
- Règle du skill, à valider sur la planche réduite : légende d'au moins
  48 px en 1080p ; alerte si un texte désigné fait moins de 28 px à l'image
  finale avec la caméra à 1×.

## Intégrer un bloc du catalogue HyperFrames

1. `npx hyperframes catalog --query <besoin>`, puis
   `npx hyperframes add <nom>` dans un projet d'essai (`--sortie`).
2. Lire le code : pas de `Math.random` sans graine, pas d'horloge réelle,
   pas de requête réseau, pas de répétition infinie, pas de `will-change`.
3. Le réécrire en op du plan (`OPS`) à instants absolus, plutôt que de
   garder une timeline parallèle : deux timelines ne doivent pas animer la
   même propriété.
4. Lancer `check`, relire la planche, et comparer deux rendus.

Le skill officiel `/hyperframes:hyperframes` documente les blocs. Le skill
AITE reste l'autorité pour les libellés, les données et les contrôles.

## Pièges

| Symptôme | Cause | Correction |
|---|---|---|
| Images différentes après un saut dans le temps | `will-change` sur la boîte caméra | ne pas le poser |
| Rendu vide | timeline enregistrée avant une construction asynchrone | enregistrer `window.__timelines` en dernier |
| Le curseur clique à côté après un zoom | cibles mesurées à 1× | transformer par l'état de caméra (`plan.cameras`) |
| Titre découpé de travers | `SplitText` lancé avant le chargement de la police | `document.fonts.load('600 48px \"<police>\"', texte)` avant de découper |
| Le compteur affiche une valeur qui n'existe pas | dépassement (back, elastic) | jetons `EASE` uniquement |
