# SIRH CSI SARL — charte des guides vidéo

Deux registres dans chaque vidéo : les **scènes** (ouverture, la fonctionnalité,
carte des modules, connexion, à retenir, fin) portent la charte d'**AITE
Consulting** ; l'**interface rejouée** reprend l'apparence d'**Odoo 18
Enterprise**, l'application que CSI SARL utilise. Les valeurs complètes sont
dans `shared/sirh.css`.

Sources : skill `template-docs-aite` (couleurs, polices, logo), gabarit de
l'avenant (`livrables/avenant/fonts`, `livrables/avenant/img/aite.png`), et,
pour Odoo, l'interface standard d'Odoo 18 telle que la décrivent les guides
du dépôt (menus, boutons, notification). Aucune capture de la base n'a été
utilisée : les teintes d'Odoo sont à comparer à une capture de la base de test
(`ECARTS.md`).

## Le ton

Un outil de gestion calme et sûr de lui. Le violet porte les scènes, l'orange
ne sert qu'à **désigner** : la fonctionnalité de la vidéo sur la carte des
modules, l'étape en cours, le geste à faire (anneau, surlignage, onde du
clic). Pas d'effet pour l'effet : l'interface est rejouée telle qu'elle est.

## Palette

| Rôle | Valeur | Source |
|---|---|---|
| Fond des scènes | `#2C1031` → `#1B0A1F`, halo `#4A1850` | violet AITE assombri |
| Violet AITE | `#8E2A8E` | charte AITE |
| Orange (désigner) | `#F0921F`, clair `#F7B964`, encre `#2B1600` | charte AITE |
| Bleu AITE | `#2E8CB2` | charte AITE (filet, halo) |
| Odoo : barre supérieure | `#FFFFFF`, filet `#DEE2E6` | Odoo 18, à constater |
| Odoo : bouton principal | `#714B67` | Odoo 18, à constater |
| Odoo : liens, cases cochées | `#017E84`, sélection `#E3F1F2` | Odoo 18, à constater |
| Odoo : pastilles | brouillon `#D6EEF1`, en attente `#FCEBC7`, fait `#D3EFDC` | Odoo 18, à constater |
| Odoo : notification « warning » | bordure `#E99D00` | Odoo 18, à constater |

Toutes les teintes de texte passent le contraste WCAG AA contrôlé par
`hyperframes check` (42/42 sur la vidéo pilote).

## Typographie

Space Grotesk (500 à 700) pour les titres, IBM Plex Sans (400 à 700) pour le
texte des scènes **et** pour l'interface d'Odoo rejouée : la police système
d'Odoo varie d'un poste à l'autre, la vidéo garde une seule police de texte,
embarquée (aucune police téléchargée au rendu). Montants en chiffres
tabulaires, séparateur de milliers en espace fine.

## Échelle

L'interface est rejouée à environ ×1,5 : corps 14 → 21 px, titres de scène
56 px, ouverture 92 px. Lisible sur un téléphone.

## Marques

- **CSI SARL** : aucun fichier de logo du client. Son nom est composé en texte
  (« CSI » en Space Grotesk 700, « SARL » en petites capitales), sur une carte
  blanche (`ecrans.logo_csi`).
- **AITE Consulting** : `livrables/avenant/img/aite.png` (à défaut,
  `aite-logo.jpg` du skill `template-docs-aite`), sur une carte blanche, à la
  fin. Jamais redessiné.

## Ouverture

2,5 s, la même pour toute la série : le filet violet-orange-bleu se trace, la
carte CSI SARL se pose sur un trait orange qu'un reflet parcourt, « SIRH »
monte lettre par lettre, « Paie et ressources humaines · Odoo 18 ». Puis la
signature s'efface vers le haut et le titre de la fonctionnalité entre, avec
la voix.

## Carte des modules (à la place du circuit)

Huit tuiles dans l'ordre du mois de paie, sous trois zones : *En amont*
(Recrutement, Présences), *Le mois de paie* (Paie, Bulletin), *Remettre,
déclarer, comptabiliser* (E-mail, Livre de paie, DIPE, Comptabilité). La
fonctionnalité de la vidéo passe en orange avec le badge « ICI » ; les
modules qu'elle touche sont cerclés en pointillés (`circuit.lies`).

## Connexion

Odoo Online : adresse e-mail et mot de passe, bouton « Se connecter », sans
double facteur. L'adresse est fictive (`exemple.invalid`) ; aucune adresse de
base Odoo n'est montrée.

## Règles dures

- Pas de capture d'écran, pas d'émoji : icônes redessinées en SVG.
- Un changement d'état est un changement de classe (case cochée, pastille,
  surlignage), jamais un fondu de couleur.
- Une seule chose désignée à la fois.
- Un message qui court sur plusieurs lignes se désigne par **surlignage**
  (`surligner`), pas par un anneau (qui entourerait tout le paragraphe).
- Données fictives seulement (`demo.py`) ; un salarié est cité par son numéro
  dans les bilans, comme le fait le code d'AITE.

## Son

La voix off (Kokoro `ff_siwis` pour le pilote), un souffle et deux notes à
l'ouverture, un clic discret à chaque clic du curseur (`sons.py`). Pas de
musique. Mono, −16 LUFS, crêtes à −2 dBFS.

## Fin de vidéo

Cartes CSI SARL et AITE, « SIRH CSI SARL », « Paie et ressources humaines ·
Odoo 18 », le renvoi au guide de formation (section précise), et la signature
« SIRH CSI SARL · Odoo 18 · AITE Consulting ».
