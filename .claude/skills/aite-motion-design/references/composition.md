# Composition : le moteur et ses pièges

Le contrat HyperFrames complet est dans le skill `hyperframes` livré avec le
paquet (`dist/skills/hyperframes/`). Ici, ce qui est propre au moteur PGest et
ce qui a coûté des itérations.

## Comment une vidéo est construite

1. `scenarios/<profil>.py` décrit la vidéo (dictionnaire `SCENARIO`).
2. `moteur.Video` pose les sept scènes, chacune un calque `clip` de premier
   niveau avec `data-start` / `data-duration`, et écrit le **plan** : la liste
   des gestes à leur instant absolu.
3. `shared/pgest-motion.js` lit le plan au chargement (après
   `document.fonts.ready`), mesure les cibles du curseur, et construit la
   timeline GSAP enregistrée dans `window.__timelines`.

## Pièges rencontrés

| Symptôme | Cause | Correction (déjà dans le moteur) |
|---|---|---|
| La liste de l'écran flotte par-dessus l'ouverture | Un enfant en `visibility: visible` traverse le calque que le moteur de rendu masque (`visibility: hidden`) hors de sa fenêtre | Ne jamais écrire `visibility: visible` ; `inherit` pour les états initiaux (`.vue.initiale`) — GSAP `autoAlpha` pose déjà `inherit` |
| Un titre apparaît une image avant son entrée | `fromTo` posé avec `immediateRender: false` : l'état de départ n'est appliqué qu'au début du tween | `immediateRender: true` pour les entrées de scène (`Video.entree`) ; `false` pour les gestes qui reviennent sur un élément déjà visible |
| `check` en erreur : « text_occluded », « content_overlap » sur l'écran rejoué | Un assistant se pose sur la page, le contenu défile sous la bande : c'est voulu, mais les dérogations ne s'héritent pas | Le moteur pose `data-layout-allow-overlap` / `-occlusion` sur la page et la barre du haut (`deroger()` dans `pgest-motion.js`) ; le contenu des assistants, les scènes et le contraste restent contrôlés |
| Le curseur clique à côté | Mesure avant le chargement des polices, ou après un défilement | Mesure dans `document.fonts.ready` ; chaque `defiler()` est enregistré et le décalage est ajouté aux cibles situées dans le conteneur défilé |
| Contraste insuffisant sur les pastilles | Teintes de l'application trop claires pour du texte blanc | Teintes d'état foncées dans `pgest.css` (vert `#0B7A55`, rouge `#C81E1E`, texte sombre sur l'ambre) |
| La bande de boutons déborde sur la diagonale d'état | Cinq boutons à 21 px | 19 px, diagonale de 370 px ; vérifier la planche à chaque nouvelle bande |
| L'image tourne sans voix | Gestes plus longs que la phrase | Alerte de `produire.py` ; allonger la phrase ou scinder l'étape |
| Une ligne ou une barre s'affiche pleine, puis repart de zéro (la progression dorée du circuit montrait tout le parcours validé pendant 1,5 s) | `fromTo` en `scaleX` avec `immediateRender: false` : l'état de départ n'est posé qu'au début du tween | `'immediateRender': True` dans l'état d'arrivée (circuit, trait de l'ouverture, barres de répartition) |
| Crêtes saturées dans la vidéo livrée, pas dans le rendu | `-ac 1` additionne les deux canaux à −3 dB chacun : +3 dB sur une voix identique des deux côtés, puis l'AAC sature | `produire.MONO` (moyenne des canaux), gain mesuré vers −16 LUFS, limiteur à −2 dBFS |
| La planche annoncée n'existe pas | Au-delà d'une planche, HyperFrames écrit `contact-sheet-1.jpg`, `-2.jpg`… | `produire.planche` liste toutes les planches |
| Check en erreur `video_nested_in_timed_element` (mode présentateur) | une `<video>` minutée dans un calque minuté : l'extracteur d'images et la visibilité ne lisent pas le même départ | le médaillon vit dans des conteneurs **non minutés** ; seule la vidéo porte `data-start="0"` |
| Médaillon carré au rendu | `border-radius` + `overflow: hidden` ne rognent pas une vidéo | `clip-path: circle(50% at 50% 50%)` sur la vidéo |
| Lèvres décalées de la voix au fil des scènes | morceaux de piste arrondis chacun à l'image : les écarts s'additionnent | bornes calculées sur la grille des images (`presentateur.piste_video`) |
| Une vidéo montée en cours de route décalée d'une image | décodage qui démarre tard | une seule piste de toute la durée, `data-start="0"`, `data-media-start="0"` |
| Le son d'une vidéo absent du mixage | HyperFrames ne mixe une `<video>` que si `data-has-audio="true"` | voulu pour le médaillon : sa voix est posée en pistes `<audio>`, normalisées comme la synthèse |

## Gestes disponibles

Voir le tableau de `docs/videos/README.md`. Un geste nouveau s'ajoute dans
`moteur.Video._poser` (côté Python) et, s'il demande une opération GSAP
nouvelle, dans `OPS` de `pgest-motion.js`. Tout reste déterministe : pas
d'horloge, pas de hasard.
