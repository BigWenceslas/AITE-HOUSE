# PGest — charte des guides vidéo

Source de vérité : `addons/pgest_transfer/static/src/scss/bgfi_tokens.scss`,
`bgfi_primary_variables.scss` et `bgfi_portal.scss`, et les captures de
recette (`docs/captures/roles`, `docs/captures/portail_v3`) pour la forme
des écrans. Cette fiche les transpose en vidéo, sans rien inventer ; les
valeurs complètes sont dans `shared/pgest.css`.

## Le ton

Un outil de banque, calme et sûr de lui. Le marine porte tout, l'or ne sert
qu'à désigner : le poste dont parle la vidéo, l'étape en cours, le geste à
faire. Pas d'effet pour l'effet : l'interface est rejouée telle qu'elle est.

## Palette

| Rôle | Valeur | Jeton de l'application |
|---|---|---|
| Fond des scènes | `#0A1F37` → `#0E2A4A` | `--bgfi-navy-900` |
| Marine des boutons et en-têtes | `#14345C` | `--bgfi-navy-700` |
| Bleu d'action | `#1B5AA0` | `--bgfi-navy-500` |
| Bleu du portail | `#00558C`, `#003454` | `--bgfi-primary`, `-900` |
| Or (désigner) | `#C9A227`, `#E4C464` | `--bgfi-gold-500`, `-300` |
| Diagonale sable des en-têtes | `#B6AE84` | portail et formulaires |
| Validé | `#0B7A55` | `--bgfi-success` foncé pour le contraste AA |
| En cours / information | `#0E6E78` | `--bgfi-info` foncé |
| À corriger / en attente | `#E08A00`, texte `#2B1A00` | `--bgfi-warning` |
| Rejeté | `#C81E1E` | `--bgfi-danger` foncé |
| Barre du haut d'Odoo | `#243341` | relevée sur les captures |

Toutes les teintes de texte passent le contraste WCAG AA vérifié par
`hyperframes check`.

## Typographie

Inter, la police que l'application embarque
(`static/src/fonts/Inter-*.woff2`), seule. Graisses 400 à 800. Les montants
en chiffres tabulaires.

## Échelle

L'interface est rejouée à environ ×1,5 de sa taille d'écran : corps 14 → 21 px,
libellés de champ 15 px en capitales, titres de scène 56 px, ouverture 92 px.
Assez grand pour se lire sur un téléphone.

## Règles dures

- Pas de capture d'écran, pas d'émoji : les icônes des boutons (✅ 📤 ↩️ 🖨️)
  sont redessinées en SVG.
- Un changement d'état est un changement de classe (pastille, bouton coché),
  jamais un fondu de couleur.
- Une seule action désignée à la fois : un clic, ou un anneau doré.
- Les boutons d'une bande suivent les conditions d'affichage du code
  (« Contrôle de provision » disparaît quand les transmissions apparaissent).

## Données de démonstration

Une seule source, `demo.py`, pour que la même demande traverse toute la
série : `TRF0000128`, Kalari Négoce SARL, 6 300 USD vers EURO SUPPLIES GMBH
(Frankfurt), motif « Achat de biens » (BIEN), cotée à 568,50 soit
3 581 550 FCFA, domiciliation `DOM-B-2026-0042`, référence d'exécution
`SWIFT2610070128`.

Les personnes sont **fictives**, un collaborateur par poste. Le jeu d'essai
de recette porte des noms et des adresses de personnes réelles : il
n'apparaît jamais à l'écran. Les agences (GRENAT, TURQUOISE, AMÉTHYSTE) sont
celles du jeu d'essai, sans équivoque possible.

## Logos

`docs/generateur/logos/logo_bgfi.png` et `logo_aite.png`, posés sur une carte
blanche (ils ont un fond blanc). Jamais redessinés.

## Ouverture

La signature PGest, 2,5 s, la même pour les quatorze vidéos : le filet d'or
du haut se trace, la carte BGFI se pose au centre sur un trait d'or qu'un
reflet parcourt, « PGest » monte lettre par lettre, « Transferts
internationaux & domiciliations » en or clair. Puis la signature s'efface vers
le haut et le titre du rôle entre, avec la voix.

## Son

La voix off d'abord. Deux bruitages seulement, synthétisés par `sons.py` : à
l'ouverture, un souffle qui monte puis deux notes de carillon (sol, ré) quand
la carte BGFI se pose, nettement sous la voix ; à chaque clic du curseur, un
clic qui s'entend à peine. Pas de musique.

## Fin de vidéo

Logos BGFI et AITE, « PGest », le titre du guide PDF du poste, et la
signature « BGFI Bank Cameroun · Transformation digitale · AITE Consulting ».
