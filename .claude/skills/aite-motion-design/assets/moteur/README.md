# Guides vidéo PGest

Une vidéo motion design par profil, tirée du guide PDF du poste
(`docs/dsi/guides/`). L'interface y est **rejouée en HTML** avec les couleurs
et les libellés de l'application — jamais filmée, jamais capturée — puis
rendue en MP4 par [HyperFrames](https://hyperframes.heygen.com), avec une
voix off française.

La méthode est celle du skill `pgest-motion-guides`
(`.claude/skills/pgest-motion-guides/`), adapté de `saas-motion-docs`.

| Ce qui est versionné | Où |
|---|---|
| Les sources : moteur, écrans, scénarios, feuille de style | `docs/videos/` |
| Les vidéos compressées et leurs vignettes | `docs/dsi/guides/videos/` |

Les projets HyperFrames, les rendus pleine qualité, les voix et les versions
muettes sont des **sorties régénérables** : elles vivent hors du dépôt, dans
le dossier de travail (`../pgest-videos` par défaut).

## Produire

```
python3 docs/videos/produire.py crc                  # projet + voix + check
python3 docs/videos/produire.py crc --planche        # + planche contact à relire
python3 docs/videos/produire.py crc --rendu          # + rendu MP4 et compression
python3 docs/videos/produire.py --tout --rendu       # les quatorze
python3 docs/videos/produire.py crc --muet --rendu    # sans voix off
```

Prérequis : Node.js (`npx`), `ffmpeg`, Python 3. Au premier lancement, le
script installe GSAP dans le dossier de travail et Kokoro (voix off locale,
gratuite) dans `<dossier>/.venv-tts`. HyperFrames est figé à la version
`0.8.139` pour que les rendus restent reproductibles.

Avec une voix ElevenLabs (payant) : la clé dans `ELEVENLABS_API_KEY`, ou en
« API credential » d'un environnement cloud, jamais dans le dépôt ;
l'identifiant de la voix en argument. Essayer d'abord, sans rien écraser :
`essai_voix.py --voix-id <ID>`, puis une vidéo avec `--sortie
../pgest-videos/essais` ; enfin `produire.py --tout --rendu --moteur-voix
elevenlabs --voix-id <ID>`. Le détail, y compris les réglages d'un
environnement cloud, est dans
`.claude/skills/pgest-motion-guides/references/voix-off.md`.

**La série livrée est dite par une voix ElevenLabs** (octobre 2026). Une
vidéo refaite seule se relance avec `--moteur-voix elevenlabs --voix-id <ID>`
et la même voix, sans quoi elle serait dite par Kokoro et détonnerait dans la
série. L'identifiant de la voix ne vit pas dans le dépôt : le reprendre dans
ElevenLabs (*My Voices*).

Les écarts relevés entre les guides PDF et le code de l'application, en
écrivant les scénarios, sont dans `ECARTS.md`.

## Les fichiers

| Fichier | Rôle |
|---|---|
| `DESIGN.md` | La charte vidéo : palette, typographie, échelle, données de démo |
| `BRIEF.md` | La liste des vidéos et les décisions prises |
| `demo.py` | Les données de démonstration communes à toute la série |
| `ecrans.py` | Les écrans de PGest rejoués : fenêtre Odoo, liste, fiche, assistant, tableau de bord, Espace Client |
| `moteur.py` | Les scènes, les gestes, la composition HyperFrames |
| `produire.py` | Voix off, projets, contrôles, rendus, compression |
| `essai_voix.py` | Essai d'une voix ElevenLabs : accès vérifié sans crédit, puis un court échantillon |
| `sons.py` | Les deux bruitages, synthétisés par le code : le son d'ouverture et le clic |
| `presentateur.py` | Mode présentateur : script à lire, découpage de la prise par les silences, piste du médaillon |
| `ecouter.py` | Contrôle hors ligne de la prononciation des voix off |
| `scenarios/<profil>.py` | Une vidéo par profil |
| `shared/pgest.css` | Les jetons de couleur et les composants, à l'échelle vidéo |
| `shared/pgest-motion.js` | Le moteur d'animation : lit le plan, construit la timeline GSAP |

## Le découpage d'une vidéo

Le même pour les quatorze, de 78 à 104 secondes :

1. **Ouverture** — la signature PGest (la carte BGFI se pose sur le trait d'or, « PGest » monte, 2,5 s), puis le rôle et sa mission.
2. **Le poste en un coup d'œil** — trois cartes, puis Mission, Périmètre, Ce qui vous arrive, Ce qui repart de vous.
3. **Le circuit** — où le poste intervient dans le parcours d'une demande.
4. **Se connecter** — matricule, mot de passe, code à six chiffres.
5. **L'écran** — deux à cinq étapes rejouées dans l'application, chacune avec sa légende.
6. **À retenir** — le verrou du poste.
7. **Fin** — logos, renvoi vers le guide PDF.

Chaque scène a une durée de base ; la voix off l'allonge si sa phrase est plus
longue. Une étape dont l'image tourne plus de trois secondes sans voix est
signalée au moment de produire : allonger la phrase ou scinder l'étape.

## Le mode présentateur

Une personne lit le script face caméra, d'une traite, deux secondes de silence
entre deux parties ; sa prise remplace la voix de synthèse et s'incruste en
médaillon en haut à droite, les scènes resserrées à gauche.

```
python3 docs/videos/produire.py crc --script                    # le texte à lire
python3 docs/videos/produire.py crc --presentateur prise.mp4 \
    --presentateur-nom "Prénom Nom" --presentateur-fonction "Fonction" --planche
python3 docs/videos/produire.py crc --presentateur prise.mp4 ... --rendu
```

La vidéo sort dans `<dossier>/presentateur/`, jamais à la place d'une vidéo
livrée sans `--sortie` explicite. Détail : `references/presentateur.md` du
skill.

## Le son

La voix off, un son d'ouverture (un souffle, puis deux notes de carillon quand
la carte BGFI se pose) et un clic discret à chaque clic du curseur : rien
d'autre, pas de musique. Les bruitages sont synthétisés par `sons.py`, sans
fichier son dans le dépôt, et posés sur une piste de la durée de la vidéo ;
une vidéo `--muet` n'en a pas. À la compression, la piste est ramenée en mono
par la moyenne des deux canaux, à −16 LUFS, crêtes plafonnées à −2 dBFS.

## Écrire un scénario

`scenarios/<profil>.py` définit un dictionnaire `SCENARIO`. Partir de
`scenarios/crc.py`, qui sert de modèle.

| Clé | Contenu |
|---|---|
| `slug` | `NN-profil`, NN étant le rang dans `produire.ORDRE` |
| `profil` | le nom du fichier, et la clé de `demo.PERSONNES` |
| `titre`, `kicker`, `mission` | l'ouverture |
| `cartes` | trois (verbe, phrase) — repris de « Votre poste en un coup d'œil » |
| `poste` | quatre (libellé, valeur) : Mission, Périmètre, Ce qui vous arrive, Ce qui repart de vous |
| `circuit` | `actifs` (nœuds : client, crc, chef, fd, treso, ops, apu, fin), `mode` (`etape` ou `transverse` + `loupe`), `note` (HTML, `<b>` pour l'accent) |
| `connexion` | `mode` (`interne` ou `client`), `matricule`, `courriel` masqué |
| `ecran` | le HTML de la fenêtre, composé avec `ecrans.py` |
| `vues_initiales` | la vue affichée au départ, par groupe : `{'odoo': 'v-liste'}` ou `{'portail': 'p-accueil'}` |
| `etapes` | liste de `{titre, texte, voix, gestes}` |
| `retenir` | `regle`, `sous` (facultatif), `puces` (trois) |
| `voix` | les phrases des scènes fixes : ouverture, poste, circuit, connexion, retenir, fin |
| `guide` | le titre du guide PDF cité en fin de vidéo |
| `vignette` | l'étape montrée en vignette : `{'etape': n}` (milieu de l'étape n) ou `{'etape': n, 'apres': 2.2}` (secondes après le début de l'étape : les gestes ne dépendent pas de la voix) ; `produire.py <profil> --vignettes` la refait sans nouveau rendu |

### Les gestes

Posés l'un après l'autre ; `avec=True` les lance en même temps que le
précédent, `decale=` attend avant, `puis=` respire après.

| Geste | Effet |
|---|---|
| `clic(sel)` | amène le curseur sur l'élément et clique (onde dorée) |
| `curseur(sel)` | déplace le curseur sans cliquer |
| `saisir(ident, texte)` | tape dans un champ `ecrans.entree` ou `ecrans.zone` |
| `vue(ident, groupe)` | passe d'une vue à l'autre (liste → fiche…) |
| `ouvrir(ident)` / `fermer(ident)` | un assistant `ecrans.assistant` |
| `cocher(sel)` | coche un bouton radio |
| `etat(sel, libellé, genre)` | change une pastille d'état (attente, valide, rejete, teal, marine…) |
| `montrer(sel)` / `cacher(sel)` | fait apparaître ou disparaître un élément `masque` |
| `defiler(sel, y)` | fait défiler une feuille (`#<vue>-defil`), y négatif vers le bas |
| `anneau(sel)` | entoure un élément d'un anneau doré, sans cliquer |
| `survol(sel)` | surligne une ligne de liste |
| `compter(sel, de, a)` | fait monter un nombre |
| `notifier(ident)` | affiche une notification `ecrans.toast`, sans bloquer |
| `choisir(ident, valeur)` | remplit un champ (liste déroulante, valeur de fiche vide) |
| `valider_ligne(ident)` | valide une pièce d'un tableau `ecrans.documents` : clic, pastille « Validé », puis « Valider » et « Rejeter » s'effacent, comme dans l'application. Rend une liste : `*valider_ligne('doc-1')` |
| `pause(d)` | laisse l'image respirer |

Une fiche dont la bande change plusieurs fois reçoit la liste de ses états
successifs : `vue_fiche(..., boutons_apres=[APRES, TRANSMIS])` donne les
groupes `#<vue>-gb`, `#<vue>-gc`, que la timeline révèle avec `cacher` et
`montrer`. `nouveau=False` retire le bouton « Nouveau » quand l'action
l'interdit. Un assistant plus haut que l'écran défile, comme dans
l'application : son corps dans une fenêtre `overflow: hidden`, puis
`defiler` (voir la cotation de `scenarios/tresorerie_agent.py`).

## Les règles

- **Rien d'inventé.** Un libellé à l'écran existe mot pour mot dans
  l'application : vues (`addons/pgest_transfer/views`, `wizards`), modèles
  (`string=`, sélections), `docs/generateur/donnees/fonctions_par_profil.json`
  pour les menus et les boutons de chaque profil. Une règle dite par la voix
  ou une légende se retrouve dans le guide PDF du poste ou dans le code.
- **Les émojis des libellés** (✅, 📤, ↩️) sont rendus par des icônes SVG :
  le rendu ne dépend d'aucune police d'émojis.
- **Personnes fictives.** Le jeu d'essai de recette porte des noms et des
  adresses réels : il n'apparaît jamais. Noms, matricules et montants viennent
  de `demo.py`, communs à toute la série.
- **La voix off** dit ce que l'image montre sans la lire mot pour mot ; une
  phrase prononçable, sans sigle obscur ni chemin ; environ 15 caractères par
  seconde.
- **Contrôles avant rendu** : `check` sans erreur (`produire.py` l'exécute),
  planche contact relue, aucune alerte « image sans voix ».
