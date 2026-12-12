# Voix off

Une phrase par scène fixe (ouverture, poste, circuit, connexion, retenir,
fin) et une par étape de l'écran. Chaque phrase est synthétisée, normalisée
(−16 LUFS, mono 48 kHz), mise en cache, puis posée dans la composition comme
une piste `<audio>` qui démarre 0,45 s après le début de sa scène. La scène
s'allonge si la phrase ne tient pas dans sa durée de base. Sous la voix, la
piste des bruitages de `sons.py` (son d'ouverture, clics), gratuite. À la
compression, le tout est ramené en mono à −16 LUFS, crêtes à −2 dBFS.

**Autres voix** (Azure, Google, Cartesia, voix ElevenLabs à accent
camerounais, voix locales Piper et Pocket TTS, voix clonée d'un membre de
l'équipe) : `voix-off-catalogue.md`, avec prix, licences, essais et
intégration dans `produire.synthetiser`.

## Deux moteurs

| | Kokoro (défaut) | ElevenLabs |
|---|---|---|
| Prix | gratuit | payant (≈ 1 crédit par caractère) |
| Où | local (`../pgest-videos/.venv-tts`) | API distante |
| Voix | `ff_siwis`, française | au choix, clonable ; une voix multilingue pour une série bilingue |
| Commande | `produire.py <profil>` | `produire.py <profil> --moteur-voix elevenlabs --voix-id <ID>` |
| Prérequis | aucun (installé au premier lancement) | clé `ELEVENLABS_API_KEY` (permission *Text to Speech* ; *Voices → Read* facultative, pour lire la fiche de la voix), plan payant pour l'usage commercial |

La clé ElevenLabs vit dans la variable d'environnement ou dans
`../pgest-videos/.env` : jamais dans le dépôt, jamais affichée. Demander à
l'utilisateur de la poser lui-même plutôt que de la coller dans la
conversation ; si elle a été collée, recommander de la régénérer.

Dans un environnement cloud de Claude Code (menu de l'environnement dans la
barre de titre, puis *Edit*, section *Network secrets*), la clé se pose de
préférence en **secret** : type *Bearer*, site autorisé `api.elevenlabs.io`,
pas de préfixe de chemin ; dans *En-têtes personnalisés*, la ligne
pré-remplie `Authorization` / `Bearer` devient nom `xi-api-key`, **préfixe
vide**, valeur `sk_…`. L'*exemple curl résolu* du formulaire doit montrer
`xi-api-key: sk_…` et aucun `Authorization: Bearer`. Le proxy ajoute la clé
aux requêtes ; la session ne la voit jamais, et `produire.py` n'envoie alors
aucun en-tête. À défaut (plans Team ou Enterprise), variable d'environnement
`ELEVENLABS_API_KEY`, lisible par tous les utilisateurs de l'environnement,
valable pour une nouvelle session. L'identifiant de la voix (*My Voices* → la
voix → *Copy voice ID*) n'est pas secret : il se passe en `--voix-id`.

| Réponse d'ElevenLabs | Cause |
|---|---|
| 401 `invalid_api_key` | en-tête `Authorization: Bearer` (le réglage par défaut du secret) ou clé fausse |
| 401 `missing_permissions` … `voices_read` | clé reconnue, sans *Voices → Read* : la synthèse n'en a pas besoin ; `essai_voix.py` vérifie alors la voix par une synthèse à texte vide, sans caractère facturé |
| 401 `missing_permissions` … `user_read` | le solde de crédits n'est pas lisible avec cette clé : le consulter dans ElevenLabs |

Un secret corrigé (l'en-tête) a pris effet dans la session déjà ouverte :
relancer la vérification avant d'en ouvrir une nouvelle. Essayer sans rien
écraser :

```bash
python3 docs/videos/essai_voix.py --voix-id <ID> --verifier-seulement   # sans crédit
python3 docs/videos/essai_voix.py --voix-id <ID>                        # ~500 caractères
python3 docs/videos/produire.py crc --rendu --moteur-voix elevenlabs --voix-id <ID> \
    --sortie ../pgest-videos/essais
```

Une machine neuve n'a pas le Chrome de HyperFrames, qu'il télécharge depuis
`storage.googleapis.com` ; `produire.py` lui désigne le Chromium sans
interface déjà installé (`/opt/pw-browsers`), si bien qu'un accès réseau
restreint suffit.

Estimer avant de dépenser : les quatorze vidéos font 17 574 caractères de
voix off (octobre 2026), de 1 132 (chef d'agence) à 1 486 (Espace Client).
Une phrase commune à plusieurs vidéos (la connexion) n'est synthétisée
qu'une fois : le cache est partagé.

## Prononciation (Kokoro, phonétiseur espeak)

| Écrire | Pas | Parce que |
|---|---|---|
| BÉAC | BEAC | sans accent, lu en anglais « bik » |
| francs CFA | FCFA, CFA seul | « FCFA » lu « fkfa » ; « CFA » épelé seulement après « francs » |
| K Y C | KYC | lu « kik » |
| code à six chiffres | OTP | lu « otp » |
| la banque | BGFI | lu « bgfi » en une syllabe |
| CRC, TRF, PDF, SWIFT, MT103, MT298 | — | bien lus (« MT deux cent quatre-vingt-dix-huit ») |
| Front Desk | — | « Desk » lu à l'anglaise, admis : c'est le nom du service |

Contrôle : `python3 docs/videos/ecouter.py <profil>` (hors ligne). Avec un
accès à huggingface.co, `--transcrire` retranscrit chaque phrase avec
faster-whisper et la compare au texte.

## Écrire une phrase

- Dire ce que l'image montre, sans la lire mot pour mot.
- ~15 caractères par seconde de scène ; une étape dont les gestes durent
  12 s appelle ~180 caractères.
- Pas de chemin, pas d'accolade, pas de référence de dossier lue chiffre à
  chiffre.
- La phrase de fin nomme le guide du poste : deux vidéos ne partagent jamais
  la même phrase (le cache est partagé).
