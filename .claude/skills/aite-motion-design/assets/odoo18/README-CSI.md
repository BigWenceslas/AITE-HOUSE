# Guides vidéo du SIRH CSI SARL

Une vidéo motion design par fonctionnalité ajoutée par AITE Consulting au-dessus
d'Odoo 18 (actions serveur, modèles d'e-mail, rapports QWeb, scripts).
L'interface d'Odoo y est **rejouée en HTML** avec les libellés relevés dans le
dépôt — jamais filmée, jamais capturée — puis rendue en MP4 par
[HyperFrames](https://hyperframes.heygen.com), avec une voix off française.
Méthode : skill `aite-motion-design` (moteur repris de la série PGest d'AITE).

| Ce qui est versionné | Où |
|---|---|
| Les sources : moteur, écrans, scénarios, feuille de style, charte, liste des vidéos, écarts | `docs/videos/` |
| Les vidéos compressées, leurs vignettes et la page de la série | `livrables/videos/` |

Les projets HyperFrames, les rendus pleine qualité, les voix et les versions
muettes sont des **sorties régénérables** : elles vivent hors du dépôt, dans
le dossier de travail (`../csi-videos` par défaut). **Aucun commit ni push de
vidéo sans validation de la planche et de la vidéo par l'utilisateur.**

## Produire

```
python3 docs/videos/produire.py 02-envoi-email                 # projet + voix + check
python3 docs/videos/produire.py 02-envoi-email --planche       # + planche contact à relire
python3 docs/videos/ecouter.py 02-envoi-email                  # prononciation (hors ligne)
python3 docs/videos/produire.py 02-envoi-email --rendu         # + rendu MP4, compression, vignette, page
python3 docs/videos/produire.py --tout --rendu                 # toutes les vidéos dont le scénario est écrit
python3 docs/videos/produire.py envoi_email --muet --rendu     # sans voix off
```

Une vidéo se désigne par son slug (`02-envoi-email`) ou par le nom de son
scénario (`envoi_email`). Prérequis : Node.js (`npx`), `ffmpeg`, Python 3.
Au premier lancement, le script installe GSAP dans le dossier de travail et
Kokoro (voix locale, gratuite) dans `<dossier>/.venv-tts`. HyperFrames est figé
à `0.8.139`. Le rendu utilise le Chromium sans interface de `/opt/pw-browsers`
s'il existe. Voix ElevenLabs (payante) : `--moteur-voix elevenlabs --voix-id
<ID>`, clé dans `ELEVENLABS_API_KEY` ou en secret de l'environnement, jamais
dans le dépôt (`essai_voix.py` pour essayer).

Aucune base Odoo n'est contactée : tout vient du dépôt (`BRIEF.md` donne la
source de chaque libellé, `ECARTS.md` ce qui reste à vérifier sur la base).

## Les fichiers

| Fichier | Rôle |
|---|---|
| `DESIGN.md` | La charte vidéo : AITE pour les scènes, Odoo 18 pour l'interface |
| `BRIEF.md` | Les neuf vidéos prévues, leur contenu, leurs sources (fichier:ligne pour le pilote) |
| `ECARTS.md` | Les libellés standard d'Odoo non attestés par le dépôt, à vérifier sur la base |
| `demo.py` | Les données fictives communes à la série (salariés, bulletins, montants) |
| `ecrans.py` | Les composants d'Odoo 18 rejoués : fenêtre, panneau de contrôle, liste à cases, menu déroulant, fiche et historique, notification, assistant, tableau de bord ; hors d'Odoo : messagerie du salarié, aperçu PDF, bulletin A4 |
| `moteur.py` | Les scènes, les gestes, la composition HyperFrames |
| `produire.py` | Voix off, projets, contrôles, rendus, compression, page de la série |
| `essai_voix.py` | Essai d'une voix ElevenLabs |
| `sons.py` | Les deux bruitages, synthétisés par le code |
| `presentateur.py` | Mode présentateur (script, découpage de la prise, médaillon) |
| `ecouter.py` | Contrôle hors ligne de la prononciation (lexique du SIRH) |
| `scenarios/<nom>.py` | Une vidéo par fonctionnalité |
| `shared/sirh.css` | Jetons AITE et composants Odoo 18, à l'échelle vidéo |
| `shared/sirh-motion.js` | Le moteur d'animation : lit le plan, construit la timeline GSAP |

## Le découpage d'une vidéo

1. **Ouverture** — la signature (carte CSI SARL, trait orange, « SIRH », 2,5 s), puis le titre de la fonctionnalité et sa mission.
2. **La fonctionnalité en un coup d'œil** — trois cartes, puis À quoi elle sert, Qui s'en sert, Ce qu'il faut avant, Ce qui en sort.
3. **Sa place dans le SIRH** — la carte des huit modules, la fonctionnalité en orange.
4. **Se connecter à Odoo** — adresse e-mail, mot de passe (Odoo Online, sans double facteur).
5. **L'écran** — deux à cinq étapes rejouées, chacune avec sa légende.
6. **À retenir** — la règle, et si elle est provisoire, le choix CP-nn à valider.
7. **Fin** — CSI SARL et AITE, renvoi au guide de formation, « SIRH CSI SARL · Odoo 18 · AITE Consulting ».

Chaque scène a une durée de base ; la voix l'allonge si sa phrase est plus
longue. Une étape dont l'image tourne plus de trois secondes sans voix est
signalée : allonger la phrase ou scinder l'étape.

## Écrire un scénario

`scenarios/<nom>.py` définit `SCENARIO` ; partir de `scenarios/envoi_email.py`.

| Clé | Contenu |
|---|---|
| `slug`, `profil` | `NN-nom` (rang dans `produire.ORDRE`), et le nom du fichier |
| `titre`, `kicker`, `mission` | l'ouverture |
| `cartes` | trois (titre, phrase) |
| `poste` | quatre (libellé, valeur) |
| `circuit` | `actifs` et `lies` (modules : recrutement, presences, paie, bulletin, email, livre, dipe, compta), `note` (HTML, `<b>` pour l'accent) |
| `connexion` | `courriel` (fictif), `droits` (facultatif : le troisième point de la connexion) |
| `ecran`, `vues_initiales` | la fenêtre composée avec `ecrans.py` ; la vue de départ `{'odoo': 'v-liste'}` |
| `etapes` | liste de `{titre, texte, voix, gestes}` |
| `retenir` | `regle`, `sous`, `puces` (trois) |
| `voix` | ouverture, poste, circuit, connexion, retenir, fin |
| `guide` | le guide de formation et sa section, cités en fin de vidéo |
| `vignette` | `{'etape': n, 'apres': s}` |

### Les gestes

Posés l'un après l'autre ; `avec=True` les lance en même temps que le
précédent, `decale=` attend avant, `puis=` respire après.

| Geste | Effet |
|---|---|
| `clic(sel)` | amène le curseur sur l'élément et clique (onde orange) |
| `curseur(sel)` | déplace le curseur sans cliquer |
| `saisir(ident, texte)` | tape dans un champ `ecrans.entree` ou `ecrans.zone` |
| `vue(ident, groupe)` | passe d'une vue à l'autre (liste → fiche…) |
| `ouvrir(ident)` / `fermer(ident)` | un assistant `ecrans.assistant` |
| `cocher(sel)` | pose la classe `coche` (case, ligne) |
| `etat(sel, libellé, genre)` | change une pastille d'état (attente, valide, rejete, teal, marine…) |
| `montrer(sel)` / `cacher(sel)` | fait apparaître ou disparaître un élément `masque` |
| `defiler(sel, y)` | fait défiler une feuille (`#<vue>-defil`), y négatif vers le bas |
| `anneau(sel)` | entoure un élément d'un anneau orange, sans cliquer |
| `survol(sel)` | surligne une ligne de liste |
| `compter(sel, de, a)` | fait monter un nombre |
| `notifier(ident)` | affiche une notification `ecrans.toast`, sans bloquer |
| `choisir(ident, valeur)` | remplit un champ (liste déroulante, valeur de fiche vide) |
| `cocher_ligne(ident)` | coche une ligne de `ecrans.vue_liste` : clic sur sa case, case et ligne cochées. Rend une liste : `*cocher_ligne('b-0412')` |
| `surligner(sel, d)` | surligne un morceau de texte (un passage d'une notification) pendant `d` secondes. Rend une liste |
| `pause(d)` | laisse l'image respirer |

## Les règles

- **Rien d'inventé.** Un libellé à l'écran existe dans le code du dépôt
  (`paie/…`) ou dans ses guides (recette, formation, intégrateur) ; sinon il
  figure dans `ECARTS.md`, à vérifier sur la base.
- **Données fictives** (`demo.py`) ; jamais de nom, d'adresse ou de montant de
  `exports/` ; un salarié est cité par son numéro dans les bilans.
- **Taux et règles « à confirmer »** : jamais un taux montré comme définitif ;
  une règle provisoire porte son choix CP-nn.
- **La voix off** dit ce que l'image montre sans la lire ; ~15 caractères par
  seconde ; sigles écrits comme ils se disent (`ecouter.py`).
- **Contrôles avant rendu** : `check` sans erreur, planche relue image par
  image, aucune alerte « image sans voix ».
