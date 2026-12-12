---
name: "aite-motion-design"
description: "Produit et met à jour des guides vidéo motion design qui présentent les fonctionnalités d'un outil développé, profil par profil : l'interface rejouée en HTML avec les couleurs et les libellés exacts de l'application, rendue avec HyperFrames, dite par une voix off française (Kokoro gratuit ou ElevenLabs) ou par un présentateur filmé, incrusté en médaillon et synchronisé avec le scénario. Méthode éprouvée sur PGest (Odoo 18, BGFI Bank, quatorze vidéos) et sur le SIRH d'AITE (CSI SARL : neuf vidéos rejouées et douze filmées sur la base de test ; UCAC-ICAM : douze vidéos), avec des séries YouTube par produit (AITE House, AITE ECM, AITE Core Banking, AITE SIRH), réutilisable pour un autre outil grâce au moteur fourni. À utiliser dès qu'il est question de vidéo de présentation, de tutoriel ou de guide vidéo d'une application, de démonstration de fonctionnalités, de voix off, de vidéo où l'on apparaît en incrustation, ou de refaire, corriger ou compléter les guides vidéo de PGest : « refais la vidéo du guide X », « fais une vidéo de présentation de l'outil Y », « je m'enregistre et tu montes la vidéo », « ajoute une vidéo pour le profil Z », « la vidéo du CRC est fausse depuis tel changement », « une vidéo YouTube pour AITE SIRH », « filme l'écran de la base de test », /pgest-motion-guides."
---

# Guides vidéo des fonctionnalités (méthode PGest)

Chaque profil d'un outil a sa vidéo, de 80 à 100 secondes : le rôle, sa place
dans le circuit, la connexion, le geste métier rejoué dans l'application, ce
qu'il faut retenir. L'interface n'est jamais filmée : elle est **rejouée en
HTML**, avec les couleurs et les libellés exacts du code, puis rendue en MP4
par HyperFrames. Ce skill dit comment produire ces vidéos, les corriger quand
l'application change, et les intégrer.

Deux façons de faire parler la vidéo :

| | Voix de synthèse | Présentateur filmé |
|---|---|---|
| Qui parle | Kokoro (gratuit) ou ElevenLabs (payant) | la personne qui s'enregistre face caméra |
| Ce qu'on voit | l'interface seule | l'interface resserrée à gauche, le présentateur en médaillon en haut à droite |
| Ce qui pilote les durées | la longueur de chaque phrase | la longueur de chaque partie de l'enregistrement |
| Détail | `references/voix-off.md` | `references/presentateur.md` |

Avant de commencer, lire `references/methode.md` : les principes, la chaîne de
production, ce qu'elle coûte, et les leçons apprises en produisant la série
PGest. Elles évitent de refaire les mêmes erreurs.

Pour une nouvelle ouverture, un nouveau type de scène ou la série d'un nouvel
outil, chercher l'inspiration dans `references/inspiration.md` : des sites
vérifiés (vidéos de lancement, motion faite avec Claude, écrans
d'applications, principes du mouvement, catalogue HyperFrames) et la façon de
s'en servir sans rien copier ni sortir de la charte.

## Où vit le code

- **Dans le dépôt PGest** : `docs/videos/` (moteur, écrans, scénarios) ; les
  vidéos livrées dans `docs/dsi/guides/videos/` ; les sorties lourdes hors du
  dépôt, dans `../pgest-videos`. Lire `docs/videos/README.md` avant toute
  chose : format d'un scénario, gestes, règles.
- **Pour un autre outil** : partir du moteur de référence livré avec ce skill,
  `assets/moteur/` (il contient aussi le mode présentateur), et suivre
  `references/nouvel-outil.md` : ce qui se garde tel quel, ce qui se refait
  (charte, écrans, données, scénarios), dans quel ordre.
- **Pour Odoo 18 et le SIRH d'AITE** : partir de `assets/odoo18/` (moteur
  de la série CSI SARL, la bibliothèque d'écrans Odoo 18 la plus complète),
  compléter au besoin avec `assets/odoo18/variante-ucac/` (multi-société,
  onglets, barre d'états) : `references/odoo18-sirh.md`. Les séries livrées
  sont dans les dépôts `cis-sarl-sirh` (branche
  `claude/hopeful-gates-2wv5a9`, `docs/videos/`) et `aite-ucac-cm-cng`
  (`docs/videos/`).
- **Filmer la vraie application** sur une base de test, avec masquage des
  vraies personnes : `assets/reel/` et `references/tournage-reel.md`.
- **Pour la chaîne YouTube d'AITE** (présentation des produits, Shorts,
  tutoriels longs) : `references/youtube.md`, `references/mise-en-scene.md`,
  `references/son-et-musique.md`, `references/series-produits.md`.
- **Le mode présentateur dans le dépôt PGest** n'est pas encore intégré : le
  correctif complet est `assets/mode-presentateur.diff` (à appliquer depuis la
  racine du dépôt, `git apply`), seulement quand l'utilisateur le demande.

## Les principes

**On n'invente rien.** Un libellé à l'écran existe mot pour mot dans le code
de l'application ; une règle dite par la voix ou une légende se retrouve dans
le guide du poste ou dans le code. Ce qui est flou est **signalé** à
l'utilisateur, jamais écrit.

**Personnes fictives.** Les jeux d'essai de recette portent souvent des noms
et des adresses réels : ils n'apparaissent jamais. Une seule source de données
de démonstration (`demo.py`), pour qu'une même demande traverse toute la série.

**La voix pilote les durées.** Chaque scène dure le temps de sa phrase (ou de
la partie de l'enregistrement) ; les gestes se posent depuis le début de leur
étape. Une étape dont l'image tourne plus de trois secondes sans voix est
signalée : allonger la phrase ou scinder l'étape.

**Un point de validation par phase** quand l'utilisateur suit : montrer la
planche contact, attendre le « ok ». Ne modifier le dépôt que pour ce qui est
demandé : un essai, un banc de test, une nouvelle option se montent d'abord
hors du dépôt. Commit et push sur la branche de travail quand la tâche le
demande ; jamais de merge ni de déploiement sans demande.

```
0. Prérequis → 1. Charte → 2. Analyse → 3. Scénarios → 4. Contrôles → 5. Rendu + compression → 6. Intégration → 7. Voix
```

## La chaîne YouTube d'AITE

Une vidéo de chaîne ne présente pas un poste : elle part d'un problème,
montre le résultat et appelle à une démonstration. Détail dans
`references/youtube.md`, `references/mise-en-scene.md`,
`references/son-et-musique.md` et, produit par produit,
`references/series-produits.md`.

0. **La chaîne** : https://www.youtube.com/@aiteconsulting. Relire le relevé
   « La chaîne actuelle » de `references/youtube.md` (le refaire avec
   `yt-dlp` s'il date) : ce qui y a marché décide de l'ordre des produits et
   de la forme des titres.
1. **Un gabarit** : `short` (20 à 60 s, 9:16, un geste), `presentation`
   (60 à 110 s, visée 90 s), `module` (2 à 5 min, chapitres), `tutoriel`
   (5 à 20 min, chapitres).
2. **Le script** : une accroche de moins de 5 s (question ou problème, le
   résultat déjà à l'écran), une promesse (la phrase du titre et de la
   miniature), un fil rouge (un seul objet du début à la fin), trois preuves
   montrées à l'écran, un seul appel à l'action, dit et écrit, avant 75 % de
   la durée, puis un écran de fin de 12 à 20 s.
3. **Le paquet de publication** : master `youtube`, copie web, sous-titres
   SRT tirés du texte du scénario, chapitres, description, trois miniatures,
   `musiques.json` si une musique est posée.
4. **Le moteur de départ** :

| Produit | Partir de |
|---|---|
| AITE SIRH | `assets/odoo18/` (écrans rejoués), `variante-ucac/` au besoin ; `assets/reel/` pour un tutoriel filmé |
| AITE House, AITE ECM | les composants Odoo 18 de `assets/odoo18/ecrans.py`, plus les écrans propres au produit, à créer d'après ses modules |
| AITE Core Banking | les composants Odoo 18 de `assets/odoo18/ecrans.py` (le produit tourne sous Odoo 18 Community avec `muk_web_theme`), plus les écrans propres d'après le dépôt `aite-core-banking` ; seulement les fonctions passantes en recette : `references/series-produits.md` |

Toujours sans client : ni `logo_csi`, ni nom, ni règle propre à un client.

**Ce qui existe, ce qui reste à écrire** (relevé dans `assets/moteur/` et
`assets/odoo18/`). Existe : rendu 16:9 en 1920×1080 seulement (`LARGEUR,
HAUTEUR`), copie web mono à −16 LUFS (`produire.SONIE`), voix Kokoro ou
ElevenLabs, son d'ouverture et clic (`sons.py`), `compter`, vignette `.jpg`,
planche contact, mode présentateur, tournage réel. N'existe que dans les
références : scène d'accroche et écran de fin, `camera()`, `cadrer()`,
`isoler()`, courbes `EASE`, formats 9:16, 1:1 et 4:5, profil `youtube`
(stéréo, −14 LUFS en deux passes), lit musical et ducking, `ecrire_srt`,
chapitres, `description-youtube.txt`, `publication.json`, miniatures,
`--assembler`, et tous les contrôles « le check refuse » de ces fichiers.
En attendant, le master, le mixage et les sous-titres se font à la main
avec les commandes ffmpeg des références, à partir du rendu du moteur ; le
reste se signale à l'utilisateur comme à faire.

**Son et voix** : la copie web reste à −16 LUFS mono ; le master YouTube et
les déclinaisons réseaux visent −14 LUFS. Pas de musique dans un guide de
formation ; sur la chaîne, seulement un lit baissé sous la voix, licence au
manifeste. Kokoro sert au brouillon et au minutage ; une vidéo publiée est
dite par ElevenLabs ou par un présentateur.

## Phase 0 — Prérequis

1. `node`/`npx`, `ffmpeg`, `python3` (sans dépendance Python externe).
2. HyperFrames figé : `npx --yes hyperframes@0.8.139 --help`. Navigateur de
   rendu : `produire.py` désigne le Chromium sans interface déjà installé
   (`/opt/pw-browsers`) ; sinon `npx hyperframes browser ensure`.
3. GSAP **local** : le CDN peut être bloqué ; `produire.py` l'installe depuis
   npm dans le dossier de travail. Ne jamais remettre la balise CDN.
4. Voix : Kokoro s'installe au premier lancement ; ElevenLabs demande une clé
   (réglage d'un environnement cloud : `references/voix-off.md`).
5. Réseau, selon les options : huggingface.co pour la transcription
   (`hyperframes transcribe`), github.com pour le détourage
   (`hyperframes remove-background`). Ni l'un ni l'autre n'est indispensable.
6. Les skills HyperFrames de référence sont livrés avec le paquet :
   `~/.npm/_npx/*/node_modules/hyperframes/dist/skills/`. Les lire en cas de
   doute sur une règle de composition.

## Phase 1 — La charte

`DESIGN.md` et `shared/pgest.css`, tirés des jetons de couleur de
l'application (pour PGest : `bgfi_tokens.scss`) et des captures de recette.
Si l'application change de couleurs, on change **les jetons**, puis on re-rend
tout. Police et logos : ceux de l'application, jamais redessinés. Le ton : un
outil calme et sûr de lui ; l'or (la couleur d'accent) ne sert qu'à désigner.

## Phase 2 — L'analyse d'un profil (lecture seule)

Pour chaque profil, réunir (exemple PGest ; l'équivalent pour un autre outil
est dans `references/nouvel-outil.md`) :

| Source | Ce qu'on y prend |
|---|---|
| le guide du poste (PDF, `pdftotext -layout`) | les trois cartes du poste, Mission / Périmètre / Ce qui vous arrive / Ce qui repart de vous, le verrou du poste, les étapes du geste métier |
| les captures de recette | la forme exacte des écrans (modèle visuel, jamais incrusté) |
| la matrice des droits par profil | les menus et les boutons que le profil voit vraiment |
| les vues, assistants, modèles | les libellés exacts, les titres d'assistants, les états, et les conditions qui disent quels boutons apparaissent à quel moment |
| la description du circuit | les blocages (ce que la vidéo doit montrer comme refusé) |

Sortie : une table profil → étapes (2 à 5) → écrans → libellés, à faire
valider avant d'écrire.

## Phase 3 — Le scénario

`scenarios/<profil>.py`, sur le modèle de `crc.py` (poste de back-office) ou
`client.py` (portail client). Règles qui ont coûté des itérations — détail
dans `references/composition.md` :

- l'interface est rejouée avec les composants de `ecrans.py` ; un écran
  manquant se compose avec `vue_libre` et les classes de la feuille de style ;
- une bande de boutons qui change après un geste : `boutons_apres`, avec les
  conditions d'affichage du code ;
- une animation qui part de zéro (une barre, une ligne) porte
  `'immediateRender': True`, sinon elle s'affiche pleine avant de partir ;
- la vignette se désigne par son étape : `{'etape': n}` ou
  `{'etape': n, 'apres': 2.2}` (secondes après le début de l'étape), hors des
  transitions et des déplacements du curseur ;
- la voix dit ce que l'image montre, sans la lire ; ~15 caractères par
  seconde ; prononciation : `references/voix-off.md`.

## Phase 4 — Les contrôles

```
python3 docs/videos/produire.py <profil> --planche
python3 docs/videos/ecouter.py <profil>          # voix Kokoro seulement
```

1. `hyperframes check` : **Check passed**, 0 erreur. Les avertissements
   `nested_structure_needs_subcomposition` (calques imbriqués, voulus) et
   `duplicate_media_discovery_risk` (logos répétés) sont attendus.
2. Aucune alerte « ⚠ étape N : … d'image pour … de voix ».
3. Planche contact relue **image par image** (une ou plusieurs planches,
   `contact-sheet*.jpg`) : rien ne déborde, rien ne se chevauche, le curseur
   tombe sur sa cible, la légende correspond à ce qu'on voit, « Connecté »
   s'affiche en entier à la fin de la connexion. La première image est la
   signature d'ouverture.
4. Prononciation : `ecouter.py` pour Kokoro ; pour ElevenLabs, un échantillon
   écouté par l'utilisateur (`essai_voix.py`) — Claude n'entend pas le son.

## Phase 5 — Rendu et compression

```
python3 docs/videos/produire.py <profil> --rendu      # ou --tout --rendu
python3 docs/videos/produire.py <profil> --vignettes  # refaire une vignette sans rendu
```

Rendu 1920×1080 (~2 s de calcul par seconde de vidéo), puis copie web H.264
CRF 28 + AAC mono à −16 LUFS, crêtes à −2 dBFS, dans le dossier des vidéos
livrées, avec sa vignette `.jpg`. Cette copie ne s'envoie pas à YouTube : le
master se fait à part (section « La chaîne YouTube d'AITE »). Les originaux restent dans
`../pgest-videos/fr/<slug>/renders/`.

Pour une série avec une voix payante : **synthétiser d'abord toutes les voix**
(`produire.py --tout` sans `--rendu`), puis rendre. Si les crédits manquent en
route, aucune vidéo livrée n'est encore remplacée. Contrôler chaque vidéo
(planche, vignette, niveaux) avant de la committer ; une vidéo refaite après
coup alourdit l'historique du dépôt.

## Phase 6 — Intégration

- La page de la série (`docs/dsi/guides/videos/index.html` pour PGest) est
  régénérée par `produire.py --rendu` quand les vidéos sortent dans le dossier
  livré, jamais par un essai (`--sortie` ailleurs).
- L'aide contextuelle dans l'application (une icône « ? » qui ouvre la vidéo
  du bon écran) est une évolution du module, à décider à part :
  `references/aide-contextuelle.md`.

## Phase 7 — La voix

**Voix de synthèse.** Kokoro par défaut pour les guides (gratuit, local) ;
pour une vidéo publiée sur YouTube, il ne sert qu'au brouillon. ElevenLabs sur
demande : `--moteur-voix elevenlabs --voix-id <ID>`, clé dans
`ELEVENLABS_API_KEY`, le `.env` du dossier de travail ou un secret de
l'environnement cloud — **jamais dans le dépôt, jamais affichée**. Essayer
avant de dépenser : `essai_voix.py`, puis une vidéo avec `--sortie`. Annoncer
le coût exact avant de synthétiser une série (1 crédit par caractère avec
`eleven_multilingual_v2`), puis ce qui a été réellement consommé. Détail,
réglages et erreurs : `references/voix-off.md`.

**La série PGest livrée est dite par une voix ElevenLabs** : refaire une vidéo
avec la même voix (demander l'identifiant à l'utilisateur, il n'est pas dans
le dépôt), jamais avec Kokoro seul, qui détonnerait dans la série.

**Présentateur filmé.** Le script de la vidéo se lit face caméra, d'une
traite, deux secondes de silence entre deux parties ; l'enregistrement
remplace la voix de synthèse et s'incruste en médaillon :

```
python3 docs/videos/produire.py <profil> --script
python3 docs/videos/produire.py <profil> --presentateur prise.mp4 \
    --presentateur-nom "Prénom Nom" --presentateur-fonction "Fonction" --planche
python3 docs/videos/produire.py <profil> --presentateur prise.mp4 ... --rendu
```

Découpage par les silences (aucun modèle), voix normalisée, médaillon calé à
l'image près ; sortie par défaut hors du dossier livré. Préparation de la
prise, réglages, limites : `references/presentateur.md`.

**Bruitages.** Sous la voix, un son d'ouverture et un clic à chaque clic du
curseur, synthétisés par `sons.py` : rien à installer, rien à payer.
Pas de musique dans un guide ; pour la chaîne YouTube, voir
`references/son-et-musique.md`.

## Garde-fous

- Le code de l'application se lit, il ne se modifie pas ; les modules tiers
  (`vendor/`) non plus.
- Une incohérence relevée en écrivant (un libellé qui contredit le guide, un
  bouton annoncé qui n'existe pas) se **signale** à l'utilisateur ; elle ne se
  corrige pas en douce dans la vidéo.
- Aucun `.mp4` hors du dossier des vidéos livrées dans le dépôt, et seulement
  les versions compressées ; jamais l'enregistrement brut d'un présentateur.
- Aucune clé d'API, aucun identifiant de voix personnel dans le dépôt.
- Ne pas contourner un refus du réseau ou d'une API : le signaler, avec le
  réglage qui le lèverait.

## Fin de mission

Rendre un récap court : la table profil → vidéo → durée → poids, les contrôles
passés (check, planche, niveaux sonores, prononciation), les crédits de voix
consommés, les incohérences relevées dans l'application, et ce qui reste à
faire.
