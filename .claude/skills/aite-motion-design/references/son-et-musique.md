# Son, musique, voix, sous-titres

Ce qu'il faut ajouter à la chaîne sonore (voix, bruitages, compression
mono à −16 LUFS) pour une chaîne YouTube : sonie par plateforme, lit
musical et licences, ducking, design sonore, voix françaises en 2026 et
sous-titres. Sources consultées le 11/12/2026.

Dans le moteur actuel, seul le profil `web` existe (mono, −16 LUFS, sans
musique). Le profil `youtube`, le mixage musical, `ecrire_srt` et les
contrôles « le check refuse… » de ce fichier sont à ajouter (voir
`SKILL.md`, section « La chaîne YouTube d'AITE »).

## Sonie par plateforme

| Sortie | Cible | Statut |
|---|---|---|
| YouTube | −14 LUFS intégré, crête vraie à −1 dBTP au plus | **non officiel**. YouTube ne publie aucune cible. Des mesures de praticiens situent sa référence vers −14 LUFS depuis 2019 (Meterplugs). YouTube baisse les vidéos plus fortes et ne remonte jamais les plus faibles. Le réglage s'applique à la lecture ; le fichier n'est pas modifié. |
| LinkedIn, Facebook, Instagram | −14 LUFS (choix du skill) | aucune cible publiée relevée |
| Site AITE, portail, WhatsApp (copie légère) | −16 LUFS, mono, crêtes à −2 dBFS | réglage actuel du moteur (`produire.SONIE`) |

À −16 LUFS, une vidéo sonne environ 2 dB plus bas que ses voisines sur
YouTube, qui ne la remonte pas. Ian Shepherd (Production Advice) refuse de
recommander un chiffre intégré. Sa seule limite : « pas plus fort que
−10 LUFS à court terme aux moments les plus forts », crêtes à −1 dBTP au
plus ; sa formule est « optimiser, pas maximiser ». Après publication, on
vérifie la ligne « Content loudness » de Stats for nerds (clic droit sur le
lecteur) : une valeur positive veut dire que YouTube baisse la vidéo.

## Normaliser en deux passes (ffmpeg loudnorm)

En une seule passe, `loudnorm` travaille en mode dynamique : la musique
« pompe ». La correction linéaire demande deux passes (options vérifiées
sur ffmpeg 6.1.1).

```
# 1. mesure
ffmpeg -i mix.wav -af loudnorm=I=-14:TP=-1:LRA=11:print_format=json -f null -
# 2. correction : reprendre input_i, input_tp, input_lra, input_thresh, target_offset du JSON
ffmpeg -i mix.wav -af loudnorm=I=-14:TP=-1:LRA=11:measured_I=<input_i>:measured_TP=<input_tp>:measured_LRA=<input_lra>:measured_thresh=<input_thresh>:offset=<target_offset>:linear=true -ar 48000 mix-14.wav
```

- Contrôle : `ffmpeg -i video-youtube.mp4 -af ebur128=peak=true -f null -`.
  Le check échoue si I sort de −14 ±1 LUFS ou si la crête vraie dépasse
  −1 dBTP.
- Les phrases en cache restent à −16 LUFS : seul le mixage final change.
- HyperFrames fait l'équivalent : `npx hyperframes audio` mesure le LUFS
  intégré, la crête vraie et les attaques ; `normalize-audio` aligne un
  clip sur une référence (EBU R128) et n'écrit qu'avec `--write`.

## Lit musical

### Sources et licences

| Source | Usage commercial | Attribution | Content ID | Règle du skill |
|---|---|---|---|---|
| Bibliothèque audio YouTube (aide 3376882) | oui, sur YouTube | non (licence standard) ; oui pour les titres Creative Commons | les titres « copyright-safe » ne sont pas réclamés | **source par défaut** de la chaîne ; ne pas réutiliser sur LinkedIn ou Facebook (réservés à YouTube selon des sources secondaires) |
| Pixabay (résumé de licence) | oui, avec modification | non | certains titres sont enregistrés par leurs auteurs (pictogramme, certificat .txt à garder pour contester ; sources secondaires) | titres sans pictogramme ; sinon certificat obligatoire |
| Free Music Archive | titre par titre | selon la licence | certains artistes l'utilisent ; voir avec l'artiste | CC0 ou CC BY seulement ; **NC et ND refusés** (une vidéo est déjà une œuvre dérivée) |
| Uppbeat | plan payant | crédit propre à chaque téléchargement sur le plan gratuit | liste blanche : 3 chaînes (Creator), 10 (Pro), seulement pour les vidéos publiées après l'ajout | plan Pro pour une société ; liste blanche **avant** la première publication |
| Epidemic Sound, Artlist | abonnement | non | liste blanche liée à l'abonnement actif ; plus de nouvelle publication après résiliation | seulement pendant l'abonnement ; publicité payante couverte par les plans Pro |
| Musique générée par IA comme élément principal | à éviter | | | entre dans les cas de divulgation de YouTube |

### Le manifeste `musiques.json`

Une entrée par piste utilisée : `titre`, `artiste`, `source`, `licence`,
`url`, `date_telechargement`, `attribution` (texte exact), `content_id`
(true ou false), `certificat` (chemin), `fin_abonnement` (Epidemic ou
Artlist). Le moteur recopie les attributions dans `description-youtube.txt`.

Le check refuse :
- une licence NC ou ND ;
- une piste Pixabay Content ID sans certificat ;
- une piste d'abonnement publiée après `fin_abonnement` ;
- une attribution manquante.

### Ducking : la musique baisse sous la voix

Graphe testé localement sur ffmpeg 6.1.1. Musique à −12 dB, environ 8 dB
d'atténuation pendant la voix, retour dans les silences :

```
ffmpeg -i voix.wav -i musique.wav -filter_complex '[0:a]aformat=channel_layouts=stereo,asplit=2[v][sc];[1:a]volume=-12dB,afade=t=in:d=1.5,afade=t=out:st=<duree-2>:d=2[m];[m][sc]sidechaincompress=threshold=0.03:ratio=8:attack=20:release=400[d];[d][v]amix=inputs=2:duration=first:normalize=0[out]' -map '[out]' -ar 48000 mix.wav
```

- Ordre de `sidechaincompress` : la musique en entrée 0, la voix en entrée
  1 (sidechain).
- `normalize=0` est indispensable : sans lui, `amix` divise le niveau de la
  voix.
- La piste des bruitages (`sons.py`) se mixe avec la voix avant
  `asplit`, ou sur le bus musique pour qu'elle passe sous la voix.
- Plages usuelles : threshold de 0,02 à 0,05, ratio de 4 à 8, release de
  0,4 à 1,5 s.
- Ensuite : `loudnorm` en deux passes.

Réglages dans le scénario :
`'musique': {'fichier': ..., 'gain_db': -12, 'ducking': 8}`.

Alternative HyperFrames : `data-fx-carve` sur la piste musique, **jamais**
sur la voix, avec `sources` (les voix) et `strength` (0,25 par défaut, soit
−6 dB).

Pour caler les coupes sur la musique, `npx hyperframes beats` écrit les
temps de la piste ; on les arrondit pour fixer les entrées et sorties.

## Design sonore

Les bruitages synthétisés par `sons.py` (souffle et carillon d'ouverture,
clic) sont déterministes, gratuits et sans aucun risque de droits : c'est
un atout à garder. Bruitages à ajouter de la même manière (une fonction et
une entrée dans `piste()`) :

| Nom | Usage | Caractère |
|---|---|---|
| `whoosh` | transition, mouvement de caméra | souffle filtré court, sans aigu agressif |
| `pop` | apparition d'une carte ou d'un badge | très court, discret |
| `tick` | compteur, une graine fixe | régulier, bas niveau |
| `valide` | état qui passe à « Validé » | deux notes montantes, plus doux que le carillon |

Si l'on prend des sons enregistrés (Freesound), seulement en CC0, ou en
CC BY avec titre, auteur, lien et licence dans la description. CC BY-NC et
les anciens « Sampling+ » sont refusés. Les bruitages passent sous la voix,
comme la musique.

## Voix françaises en 2026

| Moteur | Licence et coût | Qualité en français | Usage dans le skill |
|---|---|---|---|
| Kokoro-82M, voix `ff_siwis` | Apache 2.0, gratuit, local | seule voix française, féminine, notée B− ; moins de 11 h de données ; faible sur les phrases très courtes | **brouillon et minutage** ; le check signale un rendu `youtube` fait avec Kokoro |
| ElevenLabs `eleven_multilingual_v2` | 0,08 $ les 1 000 caractères (API) ; plan payant obligatoire pour l'usage commercial (le plan gratuit impose « elevenlabs.io » dans le titre) | stable sur les textes longs, normalise bien les nombres | **défaut pour la publication** |
| ElevenLabs `eleven_v4` (sorti le 28/09/2026) | même prix | plus de 90 langues ; balises d'expression `[..]` « pas encore parfaitement fiables » | à essayer avec `essai_voix.py` sur des sigles, des montants FCFA et des libellés Odoo avant d'en faire le défaut ; pas de balise dans une phrase à libellé exact |
| Présentateur filmé | 0 € de voix | la voix d'un membre d'AITE | lancements, bande-annonce, témoignages |
| Voxtral TTS (Mistral) | poids sous CC BY-NC ; API à 0,016 $ les 1 000 caractères | français pris en charge | local exclu ; un moteur `voxtral-api` est une piste à tester |
| F5-TTS, XTTS-v2 | modèles non commerciaux (CPML : « only non-commercial use ») | | **exclus** |
| Chatterbox Multilingual V3 | MIT ; filigrane Perth ; plus maintenu depuis août 2026 | français pris en charge | essai local seulement |
| Piper (voix fr_FR « low ») | GPL-3.0 | perd les voyelles nasales | exclu |

Coût indicatif : une vidéo de 90 s compte environ 1 200 caractères, soit
environ 0,10 $ en API. Limite par requête d'`eleven_v4` : 100 000
caractères selon la doc des modèles, 10 000 selon la page des prix (deux
pages officielles qui se contredisent). Le découpage par phrase du moteur
reste sous toutes les limites.

**Améliorations d'ElevenLabs à brancher** :
- `POST /v1/text-to-speech/{voice_id}/with-timestamps` renvoie l'audio et
  l'alignement par caractère (`character_start_times_seconds`). On le garde
  dans le cache, à côté du MP3, pour les sous-titres.
- `previous_text` et `next_text` (les phrases voisines du scénario) donnent
  une intonation liée.
- `seed` ne garantit pas le déterminisme : celui-ci repose sur le cache.

**Divulgation IA** (aide YouTube 14328491) :
- à signaler : une personne réelle qui semble dire ce qu'elle n'a pas dit,
  une scène réaliste inventée, une musique générée au centre de la vidéo ;
- pas à signaler : cloner sa propre voix pour une voix off, les sous-titres,
  une animation non réaliste ;
- le cas d'une voix TTS de catalogue n'est pas tranché. Le skill écrit
  « Voix de synthèse » dans la description, par transparence. On ne clone
  jamais la voix d'un tiers.

## Sous-titres

**Formats YouTube** (aide 2734698) : SRT et SBV (texte brut UTF-8, sans
style), WebVTT (positionnement), TTML. Les sous-titres automatiques
n'existent que dans la langue par défaut et demandent une relecture : ils
déformeraient « AITE House » ou « Odoo ».

**Génération** (`ecrire_srt`, à ajouter) :
- la source est le texte exact de chaque phrase du scénario, jamais une
  transcription ;
- les instants viennent de `Video.audios` (début et durée de chaque
  phrase), ou de l'alignement ElevenLabs ;
- la coupe se fait à la ponctuation.

| Règle | Valeur | Source |
|---|---|---|
| Caractères par ligne | 42 au plus | Netflix, alphabets latins |
| Lignes | 2 au plus | Netflix |
| Vitesse | 17 car./s au plus (adultes) ; au-delà, scinder en deux événements au prorata des caractères | Netflix (guide portugais ; pas de fiche française trouvée) |
| Durée minimale | 20 images | Netflix |
| Écart entre deux sous-titres | 2 images | Netflix |

Le check signale tout événement hors normes (« sous-titre trop rapide, étape
N »), dans le même esprit que l'alerte « image sans voix ».

**Sous-titres incrustés** (Shorts, déclinaisons réseaux) :
- mêmes événements que le SRT, gros corps, fort contraste, dans la zone
  sûre ;
- jamais par-dessus un libellé d'interface ; un calque à part, avec ses
  propres dérogations ;
- modèles du catalogue : `caption-clip-wipe` (sobre), `caption-highlight` ;
- mots-clés à la couleur du produit.

Pourquoi : 69 % des adultes interrogés regardent sans le son dans les lieux
publics, et 80 % disent finir plus volontiers une vidéo sous-titrée (étude
Verizon Media et Publicis Media, avril 2019, 5 616 adultes américains, via
3Play Media). LinkedIn dit que 79 % des vidéos de son fil sont regardées
sans le son.

Pour contrôler la voix, `npx hyperframes transcribe` (local) peut vérifier
qu'aucun mot dit ne s'écarte du scénario. Il ne sert jamais de source aux
sous-titres.

## Version anglaise

- Un champ `texte_en` par phrase, traduit puis relu par un humain.
- La piste anglaise est calée sur la même timeline : les durées de scène
  sont verrouillées, chaque phrase est ajustée par `atempo` dans ±10 %, et
  au-delà une alerte demande de raccourcir le texte.
- Les libellés d'interface restent ceux de l'application, cités entre
  guillemets.
- Livrables : `voix_en.m4a` (AAC 48 kHz, même sonie, même durée que la
  vidéo) pour Studio > Langues > Doublage, et `<slug>.en.srt`.
- Le doublage automatique de YouTube (du français vers l'anglais) reste en
  « publier manuellement ».

## Les deux profils de sortie audio

| | `web` (actuel) | `youtube` (à ajouter) |
|---|---|---|
| Canaux | mono (moyenne des canaux) | stéréo, voix au centre |
| Fréquence | 48 kHz | 48 kHz |
| Codec | AAC 96 kbit/s | AAC-LC 384 kbit/s |
| Sonie | −16 LUFS, limiteur −2 dBFS | −14 LUFS, crête vraie −1 dBTP, deux passes |
| Musique | aucune | lit ducqué, licence au manifeste |
