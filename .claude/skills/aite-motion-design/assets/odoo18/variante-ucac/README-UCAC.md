# Guides vidéo — Paie UCAC-ICAM

Une vidéo motion design par guide de la paie (Odoo 18, Cameroun et Congo),
tirée du guide PDF correspondant (`docs/guides/pdf/`). L'interface y est
**rejouée en HTML** avec les couleurs et les libellés de l'instance — jamais
filmée — puis rendue en MP4 par [HyperFrames](https://hyperframes.heygen.com),
avec une voix off française (Kokoro).

Méthode : skill `aite-motion-design-1` (méthode PGest), moteur adapté à
Odoo 18 et aux couleurs UCAC-ICAM. Charte : `DESIGN.md`.

| Ce qui est versionné | Où |
|---|---|
| Les sources : moteur, écrans, scénarios, feuille de style, logos | `docs/videos/` |
| Les vidéos compressées, leurs vignettes et la page de la série | `docs/guides/videos/` |

Les projets HyperFrames, les rendus pleine qualité et les voix sont des
**sorties régénérables** : elles vivent hors du dépôt, dans le dossier de
travail (`../ucac-videos` par défaut).

## Produire

```
python3 docs/videos/produire.py bulletin                 # projet + voix + check
python3 docs/videos/produire.py bulletin --planche       # + planche contact à relire
python3 docs/videos/produire.py bulletin --rendu         # + rendu MP4 et compression
python3 docs/videos/produire.py bulletin --vignettes     # refaire la vignette seule
python3 docs/videos/ecouter.py bulletin                  # contrôle de prononciation
```

Prérequis : Node.js (`npx`), `ffmpeg`, Python 3. Au premier lancement, le
script installe GSAP dans le dossier de travail et Kokoro (voix off locale,
gratuite, voix `ff_siwis`) dans `<dossier>/.venv-tts`. HyperFrames est figé à
la version `0.8.139` pour que les rendus restent reproductibles.

## Les données

Toutes les valeurs affichées viennent de `demo.py` : les fiches fictives de la
base (EXEMPLE Jean au Cameroun, bulletin d'avril 2026 ; EXEMPLE Marie au
Congo, bulletin de mars 2026), avec les montants calculés par la base.
Aucun vrai salarié n'apparaît. La mention « Salaires et profils fictifs »
reste à l'écran de la première à la dernière image.

Les menus et les boutons montrés sont ceux du profil filmé, relevés sur
l'instance (groupes des menus, conditions d'affichage des boutons).

## Les fichiers

| Fichier | Rôle |
|---|---|
| `DESIGN.md` | La charte vidéo : palette, typographie, échelle, données, logos |
| `demo.py` | Les données de démonstration communes à toute la série |
| `ecrans.py` | Les écrans d'Odoo 18 rejoués : connexion, barre du haut (une ou plusieurs applications, `apps`), liste, fiche, onglets, listes déroulantes, icônes d'une fiche modifiée, pagination, tableau de calcul, confirmation, bulletin PDF |
| `moteur.py` | Les scènes, les gestes, la composition HyperFrames |
| `produire.py` | Voix off, projets, contrôles, rendus, compression, page de la série |
| `essai_voix.py` | Essai d'une voix (Kokoro ou ElevenLabs) sur un court échantillon |
| `sons.py` | Les deux bruitages, synthétisés par le code : le son d'ouverture et le clic |
| `presentateur.py` | Mode présentateur : script à lire, découpage de la prise par les silences |
| `ecouter.py` | Contrôle hors ligne de la prononciation des voix off |
| `scenarios/<profil>.py` | Une vidéo par guide |
| `shared/paie.css` | Les jetons de couleur et les composants, à l'échelle vidéo |
| `shared/paie-motion.js` | Le moteur d'animation : lit le plan, construit la timeline GSAP |
| `shared/fonts/` | Inter (licence OFL) |
| `logos/` | `ucac.png` (société), `aite.png` (rédacteur) |

## Le découpage d'une vidéo

1. **Ouverture** — la signature (le logo UCAC-ICAM se pose sur le trait rouge, « Paie » monte, 2,5 s), puis le rôle et sa mission.
2. **Le poste en un coup d'œil** — trois cartes, puis Mission, Périmètre, Ce qui vous arrive, Ce qui repart de vous.
3. **Le circuit** — où le geste se place dans le circuit de la paie (paramétrage, puis chaque mois).
4. **Se connecter** — e-mail, mot de passe, puis le choix de la société.
5. **L'écran** — deux à cinq étapes rejouées dans Odoo, chacune avec sa légende.
6. **À retenir** — la règle du poste.
7. **Fin** — logos UCAC-ICAM et AITE (rédaction), renvoi vers le guide PDF.

Chaque scène a une durée de base ; la voix off l'allonge si sa phrase est plus
longue. Une étape dont l'image tourne plus de trois secondes sans voix est
signalée au moment de produire.

## Le son

La voix off, un son d'ouverture et un clic discret à chaque clic du curseur :
rien d'autre, pas de musique. À la compression, la piste est ramenée en mono,
à −16 LUFS, crêtes plafonnées à −2 dBFS.

## Écrire un scénario

`scenarios/<profil>.py` définit un dictionnaire `SCENARIO`. Partir de
`scenarios/bulletin.py`, puis ajouter le profil à `GUIDES` et `RANGS` dans
`produire.py`.

| Clé | Contenu |
|---|---|
| `slug` | `NN-profil`, NN étant le rang du guide |
| `profil` | le nom du fichier |
| `titre`, `kicker`, `mission` | l'ouverture |
| `cartes` | trois (verbe, phrase) |
| `poste` | quatre (libellé, valeur) : Mission, Périmètre, Ce qui vous arrive, Ce qui repart de vous |
| `circuit` | `actifs` (nœuds : admin, catalogue, contrat, pret, bulletin, validation, paiement, declarations), `note` |
| `connexion` | `items` (facultatif) |
| `ecran` | le HTML de la fenêtre, composé avec `ecrans.py` |
| `vues_initiales` | la vue affichée au départ, par groupe : `{'odoo': 'v-liste'}` |
| `etapes` | liste de `{titre, texte, voix, gestes}` |
| `retenir` | `regle`, `sous` (facultatif), `puces` (trois) |
| `voix` | les phrases des scènes fixes : ouverture, poste, circuit, connexion, retenir, fin |
| `guide` | le titre du guide PDF cité en fin de vidéo |
| `vignette` | `{'etape': n}` ou `{'etape': n, 'apres': 2.2}` (secondes après le début de l'étape) |

### Les gestes

Posés l'un après l'autre ; `avec=True` les lance en même temps que le
précédent, `decale=` attend avant, `puis=` respire après.

| Geste | Effet |
|---|---|
| `clic(sel)` | amène le curseur sur l'élément et clique (onde rouge) |
| `curseur(sel)` | déplace le curseur sans cliquer |
| `saisir(ident, texte)` | tape dans un champ `ecrans.entree` |
| `choisir(ident, valeur)` | remplit un champ relationnel ou une liste |
| `vue(ident, groupe)` | passe d'une vue à l'autre (liste → fiche, onglet → onglet) |
| `ouvrir(ident)` / `fermer(ident)` | un calque : confirmation, menu des sociétés, PDF |
| `entete(fiche, de, a)` | change l'en-tête d'une fiche (boutons et barre d'état) : `<fiche>-h1` → `<fiche>-h2` |
| `deplier(sel, h)` | fait apparaître une ligne repliée ; les cibles qui la suivent sont recalées |
| `animer(sel, de, a)` | anime des propriétés CSS sans pousser le reste |
| `montrer(sel)` / `cacher(sel)` | fait apparaître ou disparaître un élément `masque` |
| `classe(sel, ajouter, retirer)` / `texte(sel, apres)` | change une classe, un texte |
| `cocher(sel)` | coche une case |
| `etat(sel, libellé, genre)` | change une pastille d'état |
| `defiler(sel, y)` | fait défiler une feuille (`#<vue>-defil`), y négatif vers le bas |
| `anneau(sel)` | entoure un élément d'un anneau rouge, sans cliquer |
| `survol(sel)` | surligne une ligne de liste |
| `compter(sel, de, a)` | fait monter un nombre |
| `notifier(ident)` | affiche une notification `ecrans.toast` |
| `pause(d)` | laisse l'image respirer |

## Les règles

- **Rien d'inventé.** Un libellé à l'écran existe mot pour mot sur
  l'instance ou dans les modules (`addons/`). Une règle dite par la voix se
  retrouve dans le guide PDF ou dans le code.
- **Personnes fictives.** Seules les fiches EXEMPLE apparaissent ; les
  salaires ne sont pas masqués.
- **La voix off** dit ce que l'image montre sans la lire mot pour mot ;
  environ 15 caractères par seconde ; les sigles (CNPS, CNSS, CAMU, IRPP…)
  sont réécrits pour la prononciation par `ecouter.py`.
- **Contrôles avant rendu** : `check` sans erreur (`produire.py` l'exécute),
  planche contact relue, aucune alerte « image sans voix », `ecouter.py`
  sans mot suspect.
