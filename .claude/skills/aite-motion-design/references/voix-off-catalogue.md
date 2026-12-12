# Catalogue des voix off

Ce catalogue complète `voix-off.md`. Il répond à la demande « je veux d'autres voix off » : en plus de Kokoro `ff_siwis` (brouillons) et d'ElevenLabs `eleven_multilingual_v2` (publication), quelles autres voix françaises peut-on utiliser, à quel prix et avec quelle licence, pour la chaîne YouTube d'AITE (monétisée, public camerounais et francophone d'Afrique) ?

Les vérifications datent du 12/12/2026, sur les pages officielles de chaque fournisseur. Quand une information n'a pas pu être relue, elle est marquée **non vérifié**. Les prix et les catalogues changent souvent : on les recontrôle avant d'acheter un forfait.

Base de calcul : une vidéo de 90 s compte environ **1 300 caractères** de voix off, une série de 20 vidéos environ **26 000 caractères**. Ces montants ne comptent ni les reprises ni les essais : prévoir à peu près le double.

## 1. Tableau comparatif

### Services cloud utilisables commercialement

| Moteur | Voix FR exactes (H = homme, F = femme) | Accent | Licence commerciale (YouTube monétisé) | Prix 1 vidéo (1 300 car.) | Prix série de 20 (26 000 car.) | Horodatage pour sous-titres | Clonage |
|---|---|---|---|---|---|---|---|
| **ElevenLabs** (v4, v3, Multilingual v2, Flash v2.5) | Voix de la Voice Library : **Steve** `LyP5UoOYPUqzd2tEP5jc` (H, décrite comme « français avec un accent camerounais »), **Tony** `M4ZqLOXSFqxSkn9RDxFO` (H, « léger accent africain »). Voix populaires de la page FR : Nicolas, Guillaume (narrateurs), Adam, Martin Dupont, Audrey (IDs à copier dans la Voice Library) | **Africain pour Steve et Tony** (description de la fiche, à confirmer à l'écoute). Les autres sont de France | Oui à partir de Starter (6 $/mois). Le forfait gratuit n'est pas commercial. Une voix de la Library peut être retirée par son auteur après un préavis | 1 300 crédits (v4, v3, v2), 650 en Flash | 26 000 crédits, couverts par Starter (30 000 crédits pour 6 $/mois) | **Oui, au caractère** (`/with-timestamps`) | IVC dès Starter, PVC dès Creator (22 $/mois) |
| **Microsoft Azure Speech** | HD : `fr-FR-Vivienne:DragonHDLatestNeural` (F), `fr-FR-Remy:DragonHDLatestNeural` (H). MAI-Voice-2.1 : `fr-FR-Marc` (H), `fr-FR-Grant` (H), `fr-FR-Soleil` (F), `fr-FR-Harper` (F). Multilingues : `fr-FR-VivienneMultilingualNeural`, `fr-FR-RemyMultilingualNeural`, `fr-FR-LucienMultilingualNeural`. Classiques : `fr-FR-DeniseNeural` (F), `fr-FR-HenriNeural` (H), etc. Aussi fr-CA, fr-BE, fr-CH | France, Canada, Belgique, Suisse. **Aucune locale africaine** | Probablement oui (Product Terms non relus : **non vérifié**). Microsoft conseille d'indiquer que la voix est synthétique | Neural : 0,02 $. HD : 0,03 $ | Neural : 0,39 $. HD : 0,57 $. Le palier gratuit F0 couvre 0,5 M caractères neuronaux par mois (pour les voix HD : **non vérifié**) | Voix classiques : oui (WordBoundary). DragonHD et MAI : **non vérifié**, prévoir WhisperX | Personal Voice et CNV : accès limité, sur validation de Microsoft |
| **Google Cloud TTS** | Chirp 3 HD : `fr-FR-Chirp3-HD-Charon`, `-Orus`, `-Iapetus` (H) ; `fr-FR-Chirp3-HD-Kore`, `-Aoede`, `-Despina` (F), parmi 30 voix. Aussi Studio-A (F), Studio-D (H), Neural2-F/G, WaveNet-F/G, fr-CA. Gemini-TTS avec les mêmes 30 noms | France ou Canada. **Aucun accent africain** | Probablement oui (Service Terms non relus : **non vérifié**) | Chirp 3 HD : 0,04 $. Gemini 2.5 Flash TTS : environ 0,02 $ | Chirp 3 HD : 0,78 $, ou **0 $** dans le premier million gratuit chaque mois | Chirp 3 HD : pas de timepoints documentés, prévoir WhisperX | Instant Custom Voice : 60 $ par million de caractères (conditions d'accès **non vérifiées**) |
| **Amazon Polly** | Generative : `Lea` (F), `Remi` (H), `Celine` (F), `Ambre` (F), `Florian` (H) ; fr-BE `Isabelle` ; fr-CA `Gabrielle`, `Liam` | France, Belgique, Canada. **Aucun accent africain** | Probablement oui (« for any other use case at no extra cost ») ; AWS Service Terms **non relus** | Generative : 0,04 $ | 0,78 $ (100 000 caractères gratuits par mois la première année) | Generative : **non** (pas de Speech Marks), prévoir WhisperX. Neural : oui | Voice cloning en preview, sur approbation, tarif Generative |
| **Cartesia Sonic 3.6** | Page FR officielle : Étienne, Josette, Henri, Inès (IDs à prendre dans play.cartesia.ai, filtre French ; l'ID d'Inès est **non vérifié**) | France ou Canada. **Aucun accent africain trouvé** | Oui à partir de Pro (5 $/mois) | 1 300 crédits | 26 000 crédits, couverts par Pro (100 000 crédits pour 5 $/mois) | **Oui, au mot** (WebSocket, `add_timestamps`) | IVC dès Pro, PVC dès Startup (49 $) |
| **MiniMax Speech 2.8** | `French_MaleNarrator`, `French_Male_Speech_New`, `French_CasualMan` (H) ; `French_FemaleAnchor`, `French_Female_News Anchor` (avec une espace), `French_MovieLeadFemale` (F) | Probablement France. **Aucun accent africain** | **Non vérifié** (conditions non relues) | HD : 0,13 $. Turbo : 0,08 $ | HD : 2,60 $. Turbo : 1,56 $ | Oui, au mot (`subtitle_type: "word"`) | Clonage 1,50 $ par voix, Voice Design 3 $ |
| **Fish Audio S3 Pro** | Pas de voix maison : bibliothèque communautaire (`reference_id`) | Variable. Voix africaines **non vérifiées** | Oui à partir de Plus (15 $/mois), **seulement avec des voix vérifiées dont on est propriétaire** (FAQ) | Environ 0,02 $ (15 $ par million d'octets UTF-8) | Environ 0,41 $, plus le forfait Plus | **Non documenté** : ASR Fish ou Whisper | Instantané, à partir de quelques secondes |
| **Murf AI** (Studio et API Falcon) | Victor, Guillaume, Axel, Louis (H) ; Louise, Adélie, Justine (F) | France ou Canada. **Aucun accent africain** | Oui sur les forfaits payants (sources tierces, **non vérifié**) | Falcon : environ 0,01 $ (**non vérifié**) | Environ 0,26 $ en API, ou forfait Creator à 29 $/mois | Export SRT dans le studio. En API : **non vérifié** | Forfait Business (**non vérifié**) |

### À écarter

| Moteur | Raison |
|---|---|
| OpenAI TTS (`gpt-4o-mini-tts`, `tts-1`, `tts-1-hd`) | Modèles dépréciés, **arrêt le 6 janvier 2027**. Voix optimisées pour l'anglais, sans horodatage |
| Hume Octave 2 | API TTS fermée depuis le 13/11/2026 |
| PlayHT / PlayAI | Service fermé (racheté par Meta) |
| WellSaid Labs | Tout sur devis, présence du français non vérifiée |
| Coqui XTTS-v2, F5-TTS français, OmniVoice | Licences **non commerciales** : interdites sur une chaîne monétisée |
| Sesame CSM-1B | Anglais seulement |
| Kyutai TTS 1.6B, Zonos, Orpheus FR | Licences correctes, mais exigent un GPU : inadaptés au conteneur sur CPU |

### Moteurs locaux et gratuits

| Moteur | Voix FR exactes | Accent | Licence commerciale | Prix | Horodatage | Clonage |
|---|---|---|---|---|---|---|
| **Kokoro-82M** (actuel) | `ff_siwis` (F) | France | Apache 2.0, voix CC BY (créditer SIWIS) | Gratuit | Non (WhisperX) | Non |
| **Piper** (piper1-gpl) | `fr_FR-upmc-medium` : locuteur 1 `pierre` (H), locuteur 0 `jessica` (F) ; `fr_FR-siwis-medium` (F) ; `fr_FR-mls-medium` (125 locuteurs) | France | **Seules ces trois voix** sont commerciales (CC BY ou CC BY-SA, créditer). siwis-low, gilles-low, mls_1840-low et tom-medium sont à exclure | Gratuit | Non (WhisperX) | Non (fine-tuning seulement) |
| **Kyutai Pocket TTS** | `estelle` (F, CC0) avec `--language french` ou `french_24l` | France | Poids CC BY 4.0 (créditer Kyutai). Voix Expresso à exclure (non commerciales) | Gratuit | Non (WhisperX) | Oui, à partir d'un WAV, avec consentement |
| **Chatterbox Multilingual V3** | Aucune voix nommée : clonage zero-shot, `language_id='fr'` | Celui de l'extrait de référence, **donc camerounais si l'on clone un locuteur camerounais** | MIT. Filigrane Perth inaudible. **Projet archivé, plus maintenu depuis août 2026** | Gratuit | Non (WhisperX) | Oui, à partir de quelques secondes |
| **MeloTTS French** | Une seule voix, `FR` (F) | France | MIT | Gratuit | Non | Non |

**Accent africain francophone, en bref** : aucun grand fournisseur (Azure, Google, Polly, Cartesia, MiniMax, Murf) ne propose de locale ni de voix africaine. Les seules voix prêtes à l'emploi trouvées sont **Steve** et **Tony** dans la Voice Library d'ElevenLabs. Leur accent est celui qu'indique leur fiche, relevée sur un catalogue tiers : il faut l'écouter avant de s'engager. Pour une voix camerounaise sûre, il faut cloner une voix (section 2c).

## 2. Recommandation

### a) Cinq voix à auditionner en premier pour la chaîne

On fait lire à chaque voix le même texte de test : une phrase avec « Odoo », un sigle (« SIRH », « GED ») et un montant en FCFA. Pour la note de la chaîne, on écoute aussi ce texte sur le haut-parleur d'un téléphone.

1. **ElevenLabs, Steve** (`LyP5UoOYPUqzd2tEP5jc`, H) : la seule voix décrite comme camerounaise. Elle s'intègre sans travail, puisque `produire.py` sait déjà appeler ElevenLabs (`--voix-id`). La fiche annonce les modèles Multilingual v2, Flash et v3 ; la compatibilité avec v4 est **non vérifiée**, il faut l'essayer. Avant de l'adopter pour toute une série, vérifier sur sa fiche qu'elle peut servir commercialement et qu'elle n'est pas en cours de retrait. Variante à écouter : **Tony** (`M4ZqLOXSFqxSkn9RDxFO`, H, accent plus léger, ton d'animateur).
2. **Azure, `fr-FR-Vivienne:DragonHDLatestNeural`** (F) : une voix féminine posée, adaptée à la narration, pour environ 0,03 $ par vidéo. Pour avoir aussi une voix d'homme du même moteur, `fr-FR-Remy:DragonHDLatestNeural`.
3. **Google, `fr-FR-Chirp3-HD-Charon`** (H) : une voix masculine grave, gratuite dans le premier million de caractères du mois. Le volume d'AITE y tient largement.
4. **Google, `fr-FR-Chirp3-HD-Kore`** (F) : à écouter face à Vivienne. Une seule clé Google suffit pour tester toutes les voix Chirp 3 HD.
5. **Cartesia Sonic 3.6, Inès** (F) : l'abonnement payant le moins cher (5 $/mois), avec un horodatage natif au mot qui simplifie les sous-titres.

Les voix déjà gratuites ou presque (Polly `Remi` et `Lea` en generative, MiniMax `French_MaleNarrator`) viennent ensuite, au cas où aucune des cinq ne convient.

### b) Voix locales gratuites pour les brouillons

- **Kokoro `ff_siwis`** (F) : on la garde par défaut.
- **Piper `fr_FR-upmc-medium`, locuteur `pierre`** (H) : la seule voix d'homme locale à la fois commerciale et légère sur CPU. Elle sert à juger le rythme d'un scénario prévu pour une voix masculine. Le timbre est plus plat que celui de Kokoro.
- **Pocket TTS `estelle`** (F) : une seconde voix féminine locale, un peu plus naturelle d'après Kyutai (**non vérifié** à l'écoute). Ne pas oublier `--language french`.

Ces voix ne servent qu'aux brouillons. Si on publie une vidéo avec l'une d'elles, il faut créditer la source dans la description YouTube (SIWIS, UPMC/MaryTTS ou Kyutai).

### c) Option : la voix clonée d'un membre de l'équipe

C'est la façon la plus sûre d'obtenir un accent camerounais authentique, propre à AITE.

- **Consentement écrit d'abord.** Il précise le nom du locuteur, l'usage autorisé (vidéos AITE sur YouTube et réseaux sociaux, sans limite de durée ou jusqu'à révocation), le droit de retrait et le fait que la voix ne sera jamais utilisée pour lui faire dire autre chose que des contenus AITE. On le conserve avec les enregistrements, hors du dépôt. Dans la description des vidéos, on indique « voix de synthèse ».
- **ElevenLabs, clonage professionnel (PVC)** : dès Creator (22 $/mois, un emplacement). Il faut enregistrer au calme, avec un micro correct, une trentaine de minutes de lecture naturelle (durée recommandée **non vérifiée**). C'est la meilleure qualité, et `produire.py` l'utilise déjà par `--voix-id`. Le clonage instantané (IVC, dès Starter, à partir d'environ 10 s d'audio) suffit pour un premier essai.
- **Chatterbox Multilingual V3, en local** : gratuit, licence MIT, 5 à 10 s de référence. La qualité dépend beaucoup de l'extrait. Le projet n'est plus maintenu. Bon pour les brouillons avec la « vraie » voix de la série. **Pocket TTS** permet la même chose (`--voice voix.wav`).
- Autres pistes, plus lourdes : Azure Personal Voice (accès sur validation), Polly Voice cloning (preview), Cartesia PVC.

## 3. Intégration dans `produire.synthetiser`

Principes communs, à respecter pour chaque moteur :

- `--moteur-voix` accepte de nouvelles valeurs : `azure`, `google`, `cartesia`, `piper`, `pocket`, `chatterbox`. `--voix-id` désigne la voix dans chaque moteur.
- La clé du cache contient toujours le moteur, la voix, le modèle et le texte, comme aujourd'hui pour ElevenLabs. La normalisation ffmpeg (`loudnorm=I=-16:TP=-1.5:LRA=7`, mono 48 kHz) ne change pas.
- **Les clés passent toujours par une variable d'environnement ou par un secret de l'environnement cloud, jamais par le dépôt.** Dans un environnement cloud de Claude Code, on déclare la clé comme network secret pour l'hôte, avec l'en-tête indiqué ci-dessous et sans préfixe. Le proxy l'injecte, et le script n'envoie alors aucun en-tête d'authentification (même logique que `cle_elevenlabs`). Si une clé a été collée dans la conversation, il faut la régénérer.
- Pour les moteurs sans horodatage, on garde l'alignement actuel ou WhisperX pour les sous-titres.

### ElevenLabs (déjà en place)

- Rien à changer pour essayer Steve ou Tony : `--moteur-voix elevenlabs --voix-id LyP5UoOYPUqzd2tEP5jc`.
- Ajouter un paramètre `--modele`, qui garde `eleven_multilingual_v2` par défaut et accepte aussi `eleven_v3`, `eleven_v4` et `eleven_flash_v2_5`.
- Option sous-titres : `POST https://api.elevenlabs.io/v1/text-to-speech/{voice_id}/with-timestamps` renvoie du JSON (`audio_base64`, `alignment.characters`, `character_start_times_seconds`, `character_end_times_seconds`). On décode l'audio en base64, puis on regroupe les caractères en mots.
- Clé : `ELEVENLABS_API_KEY` ou secret `xi-api-key` sur `api.elevenlabs.io`.

### Azure Speech

- Endpoint : `POST https://{region}.tts.speech.microsoft.com/cognitiveservices/v1`, avec par exemple `westeurope` ou `eastus` (la région doit proposer les voix HD et MAI).
- En-têtes :
  - `Ocp-Apim-Subscription-Key: <clé>` ;
  - `Content-Type: application/ssml+xml` ;
  - `X-Microsoft-OutputFormat: riff-48khz-16bit-mono-pcm` (ou `audio-48khz-192kbitrate-mono-mp3`) ;
  - `User-Agent: aite-videos`.
- Corps SSML, avec le texte échappé (`&`, `<`, `>`) :
  `<speak version="1.0" xmlns="http://www.w3.org/2001/10/synthesis" xml:lang="fr-FR"><voice name="fr-FR-Vivienne:DragonHDLatestNeural">texte</voice></speak>`
- Les voix DragonHD n'acceptent ni `<prosody>` ni les styles. Elles acceptent `<break>`, `<phoneme>`, `<sub>` et `<say-as>`, qui servent par exemple à faire prononcer « Odoo » correctement.
- Clé et région : `AZURE_SPEECH_KEY` et `AZURE_SPEECH_REGION`. Secret cloud possible : en-tête `Ocp-Apim-Subscription-Key` sur l'hôte `westeurope.tts.speech.microsoft.com`.
- Pas de batch en HD : `synthetiser` appelle déjà une fois par phrase, ce qui convient.

### Google Cloud TTS (Chirp 3 HD)

- Endpoint : `POST https://texttospeech.googleapis.com/v1/text:synthesize`, avec l'en-tête `X-Goog-Api-Key: <clé>`.
- Corps :
  `{"input":{"text":"…"},"voice":{"languageCode":"fr-FR","name":"fr-FR-Chirp3-HD-Charon"},"audioConfig":{"audioEncoding":"LINEAR16","sampleRateHertz":48000}}`
- La réponse JSON contient `audioContent` en base64 : on le décode dans un `.wav`.
- Pour les pauses, on utilise `input.markup` avec `[pause short]` ; la vitesse se règle par `audioConfig.speakingRate`.
- Clé : `GOOGLE_API_KEY`, ou un compte de service par `GOOGLE_APPLICATION_CREDENTIALS` (le fichier JSON reste hors du dépôt). Secret cloud possible : en-tête `X-Goog-Api-Key` sur `texttospeech.googleapis.com`.

### Cartesia Sonic 3.6

- Endpoint : `POST https://api.cartesia.ai/tts/bytes`.
- En-têtes : `X-API-Key: <clé>`, la version d'API (par exemple `2026-08-14`, à passer en en-tête `Cartesia-Version` : **à confirmer dans la doc**) et `Content-Type: application/json`.
- Corps : `{"model_id":"sonic-3.6","transcript":"…","voice":{"mode":"id","id":"<ID de la voix>"},"language":"fr","output_format":{"container":"wav","encoding":"pcm_s16le","sample_rate":44100}}`. Les noms de champs sont à confirmer sur la page de l'API au moment de l'écriture.
- Pour les sous-titres au mot, il faut passer par la WebSocket avec `add_timestamps: true`.
- Clé : `CARTESIA_API_KEY`, ou secret `X-API-Key` sur `api.cartesia.ai`.

### Amazon Polly (si retenu)

- Signature SigV4 : le proxy ne peut pas injecter la clé. Il faut donc `AWS_ACCESS_KEY_ID` et `AWS_SECRET_ACCESS_KEY` dans l'environnement, avec un utilisateur IAM limité à `polly:SynthesizeSpeech`.
- Appel : `boto3.client('polly', region_name='eu-central-1').synthesize_speech(Engine='generative', VoiceId='Remi', LanguageCode='fr-FR', OutputFormat='pcm', SampleRate='16000', Text=texte)`.
- Ne pas choisir les régions Londres, Canada ou Zurich : on n'y trouve que Florian et Ambre.

### Moteurs locaux

- **Piper** : `python -m piper -m <modeles>/fr_FR-upmc-medium.onnx -s 1 -f <brut>.wav -- "<texte>"` (avec `-s 1` pour pierre, `-s 0` pour jessica). On l'installe dans le même venv que Kokoro, à côté.
- **Pocket TTS** : `pocket-tts generate --language french --voice estelle --text "<texte>"`. Sortie à préciser avec l'option du CLI (**à vérifier** par `pocket-tts generate --help`).
- **Chatterbox** : `ChatterboxMultilingualTTS.from_pretrained(device='cpu', t3_model='v3').generate(texte, language_id='fr', audio_prompt_path=<référence>)`, puis `torchaudio.save`. L'extrait de référence (la voix d'un membre de l'équipe) reste dans le dossier de travail, hors du dépôt, avec le consentement. Sur CPU, c'est probablement plus lent que le temps réel : à réserver aux brouillons avec la voix clonée.

## Sources principales

- Azure : learn.microsoft.com/azure/ai-services/speech-service/language-support et high-definition-voices ; prix via prices.azure.com.
- Google : docs.cloud.google.com/text-to-speech/docs/chirp3-hd et list-voices-and-types ; cloud.google.com/text-to-speech/pricing.
- Amazon : docs.aws.amazon.com/polly/latest/dg/available-voices.html ; aws.amazon.com/polly/pricing.
- ElevenLabs : elevenlabs.io/pricing ; elevenlabs.io/docs/api-reference/text-to-speech/convert-with-timestamps ; fiches de Steve et Tony sur json2video.com/ai-voices/elevenlabs.
- Cartesia : cartesia.ai/pricing ; docs.cartesia.ai.
- MiniMax : platform.minimax.io/docs/faq/system-voice-id et guides/pricing-paygo.
- Fish Audio : docs.fish.audio (pricing) ; fish.audio/plan.
- Piper : github.com/OHF-Voice/piper1-gpl/blob/main/docs/COMMERCIAL_USE.md ; huggingface.co/rhasspy/piper-voices.
- Kyutai : huggingface.co/kyutai/pocket-tts et kyutai/tts-voices.
- Chatterbox : github.com/resemble-ai/chatterbox.
- Kokoro : huggingface.co/hexgrad/Kokoro-82M (VOICES.md).

## 4. Essais faits le 12/12/2026 (conteneur, CPU 4 cœurs)

Texte : « Votre paie est prête, mais la DIPE de la CNPS vous prend encore une
journée ? Avec AITE SIRH, elle se génère en quelques clics, directement
depuis vos bulletins validés. Regardez. » Sigles écrits pour l'oral
(« D I P E », « aïte S I R H »). Contrôle par transcription Whisper
(`small`, français), Claude n'entendant pas le son : une transcription juste
ne dit rien du timbre, une transcription fausse signale un mot mal dit.

| Voix | Licence | Transcription | Verdict |
|---|---|---|---|
| Piper `upmc` pierre (H) | CC BY | juste (« AITSI RH ») | brouillon voix d'homme |
| Piper `upmc` jessica (F) | CC BY | juste, « clics » lu « piques » | brouillon |
| Piper `siwis-medium` (F) | CC BY | « CNPS » mal dit | même voix que Kokoro |
| Pocket TTS `estelle`, `french_24l` (F) | CC BY 4.0 + CC0 | **juste** | meilleure voix locale testée |
| Pocket TTS `estelle`, `french` | idem | « DIPE » et « AITE » mal dits | préférer `french_24l` |
| Chatterbox, référence pierre ou siwis | MIT | sigles et « clics » déformés | à écarter pour les sigles |
| Piper `mls-medium` (4 locuteurs) | CC BY | phrases déformées | à écarter |
| Piper `tom`, `gilles` | non commerciales | — | exclues |

Le clonage de Pocket TTS demande les poids sous conditions de Hugging Face
(compte et acceptation) ; la voix intégrée `estelle` n'en a pas besoin.
Hugging Face limite aussi les téléchargements anonymes depuis le conteneur.
Les voix cloud (ElevenLabs Steve et Tony, Azure, Google, Cartesia) n'ont pas
été essayées : il faut une clé, posée en secret de l'environnement.


## 5. Voix ElevenLabs retenues (choix du DG, 12/12/2026)

Le compte ElevenLabs (formule Créateurs, 131 000 crédits/mois) est branché
par le **connecteur claude.ai** (outils `mcp__ElevenLabs__*`) : pas de clé
dans le dépôt ni dans le conteneur. 39 voix ont été auditionnées avec
`eleven_v4` dans le flow « AITE - essais voix off accent africain »
(`FFIMrsUxIcJy14bXSubz`) : 18 voix à accent africain sur une phrase neutre,
puis 11 voix « pub » sur un script publicitaire AITE SIRH.

Le DG a retenu deux voix **marketing / promotion produit** :

| Rôle | Voix | `voice_id` | Profil |
|---|---|---|---|
| Voix féminine promo | Koraly – Promo Video | `rbFGGoDXFHtVghjHuS3E` | jeune, pétillante, pub et promo |
| Voix masculine promo | Paul K – French Ad & Trailer | `ecxPjiGTvAfpGEams6ec` | percutante, style bande-annonce |

Réglages : `model_id` `eleven_v4`, `generations_count` 1 (on ne relance
jamais un appel pour « réessayer » : chaque appel est facturé). Les balises
v4 `[excited]` en accroche et `[confident]` sur la signature marchent avec
ces deux voix. Coût observé : environ 7 crédits par seconde de voix
(un spot de 18 s ≈ 143 crédits, un spot de 30 s ≈ 241).
ElevenLabs renvoie le minutage de chaque mot : on s'en sert pour les
sous-titres SRT et pour caler les animations.

Aucune voix à accent africain du catalogue n'a été retenue pour la promo.
Pour les tutoriels, la question reste ouverte (pistes : Abdoul
`Q2vaiSvbZJ2Kwv5ctJCy`, Steve `LyP5UoOYPUqzd2tEP5jc`, Marco
`jTPvJ3iCi8GhXDwdQHLK`). Une voix féminine africaine « pub » pourrait
être créée avec `creative_design_voice`.

### Voix clonée « Abolo » (compte AITE)

Le compte contient aussi une voix clonée **« Abolo »**
(`ABxRXfvjNSMOS6evwsqF`, catégorie `cloned`, français), ajoutée par
l'utilisateur. Essai du 12/12/2026 sur le spot AITE ECM de 30 s : texte lu
en entier en 27 s, avec un débit un peu plus rapide que Koraly et Paul K.
C'est un clone instantané : l'emplacement de clone professionnel de la
formule Créateurs reste libre. On ne l'utilise que pour des contenus que le
titulaire de la voix a validés.

### Clone professionnel (PVC) en préparation

Texte de lecture : `texte-clone-pro.md` (≈ 30 min). Exigences officielles
relevées le 12/12/2026 : 30 min minimum (1 à 3 h conseillées), un seul
locuteur et un seul style, −23 à −18 dB RMS, pics à −3 dB, MP3 192 kbps ou
plus, deux poings entre la bouche et le micro, pas de bruit ni de musique.
Le titulaire de la voix fait lui-même la vérification vocale (on ne peut
cloner en PVC que sa propre voix). Entraînement : 3 à 6 h en général,
jusqu'à 24 h ; vérifier ensuite qu'Eleven v4 est entraîné pour la voix.
