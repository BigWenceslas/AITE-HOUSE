# La méthode, analysée

Ce qui fait marcher les guides vidéo, ce qu'ils coûtent, où ils s'arrêtent, et
ce qu'il faut savoir avant d'en produire pour un autre outil. Les chiffres sont
ceux de la série PGest (octobre 2026, quatorze vidéos).

## En une phrase

On **décrit** chaque vidéo (un scénario Python : scènes, écrans, gestes,
phrases), un moteur en tire une page HTML animée qui **rejoue l'interface**
avec ses vrais libellés et ses vraies couleurs, HyperFrames la **rend** en MP4
image par image, et la **voix pilote les durées**.

## Pourquoi rejouer l'interface plutôt que la filmer

| | Capture d'écran filmée | Interface rejouée (cette méthode) |
|---|---|---|
| Fidélité des libellés | celle du jour du tournage | celle du code, vérifiée libellé par libellé |
| Données à l'écran | celles de la base de recette (souvent réelles) | fictives, les mêmes dans toute la série |
| Mise à jour après une évolution | tout refilmer | modifier une ligne du scénario, re-rendre (la voix reste en cache) |
| Cohérence d'une série | dépend de chaque prise | garantie : mêmes composants, mêmes durées, même charte |
| Lisibilité sur téléphone | taille de l'écran d'origine | interface agrandie ×1,5, légendes, curseur, anneaux dorés |
| Rendu | temps réel, aléas | déterministe : deux rendus donnent la même vidéo |
| Coût d'entrée | faible | la charte et les composants d'écran, une fois par outil |

## La chaîne de production

```
sources (guides, code, captures, droits)
   → analyse d'un profil (table étapes → écrans → libellés, validée)
   → scénario (scenarios/<profil>.py)
   → voix (synthèse en cache, ou parties d'un enregistrement)
   → moteur (moteur.py : scènes, gestes, durées pilotées par la voix)
   → composition HyperFrames (HTML + plan GSAP + pistes audio)
   → contrôles (check : mise en page, contraste ; planche ; alertes image/voix)
   → rendu 1920×1080 → compression web (H.264, AAC mono −16 LUFS) + vignette
   → intégration (page de la série, liens vers les guides)
```

| Fichier | Rôle | Se refait pour un autre outil ? |
|---|---|---|
| `moteur.py` | les sept scènes, les gestes, le plan | non (quelques textes de marque) |
| `produire.py` | voix, projet, check, planche, rendu, compression, page | non (chemins, liste des profils) |
| `sons.py` | son d'ouverture, clics | non |
| `presentateur.py` | mode présentateur | non |
| `shared/pgest-motion.js` | le plan → timeline GSAP | non |
| `shared/pgest.css` | charte et composants à l'échelle vidéo | **oui** (jetons, composants) |
| `ecrans.py` | les écrans de l'application rejoués | **oui** |
| `demo.py` | les données de démonstration | **oui** |
| `scenarios/*.py` | une vidéo par profil | **oui** |

## Ce que coûte une série (mesuré sur PGest)

| Poste | Mesure |
|---|---|
| Série | 14 vidéos, 20 min 30 s, 58 Mo (3,7 à 4,8 Mo par vidéo) |
| Voix ElevenLabs | 17 574 caractères ≈ 17 600 crédits (`eleven_multilingual_v2`) ; une phrase commune à plusieurs vidéos n'est payée qu'une fois |
| Voix Kokoro | 0 € |
| Synthèse | ~10 min pour 123 phrases |
| Rendu + compression | ~3 min par vidéo sur 4 cœurs, ~45 min la série |
| Correction d'une vidéo | re-rendu seul (~3 min) si les phrases ne changent pas |
| Écriture | la charte et les écrans une fois ; puis un scénario par profil (2 à 5 étapes) |

## Ce qui fait la qualité

- **Rien d'inventé** : chaque libellé vient du code ; chaque règle dite vient
  du guide ou du code ; un écart se signale (`ECARTS.md` pour PGest).
- **Contrôles automatiques** : `hyperframes check` (débordements, textes
  masqués, contraste WCAG AA), alertes « image sans voix », niveaux sonores.
- **Contrôles humains** : planche contact relue image par image, échantillon
  de voix écouté par l'utilisateur.
- **Son homogène** : chaque phrase à −16 LUFS, la vidéo entière ramenée à
  −16 LUFS, crêtes plafonnées.
- **Signature commune** : même ouverture, mêmes bruitages, même fin, mêmes
  données de démonstration d'une vidéo à l'autre.

## Les leçons de la série PGest

| Symptôme | Cause | Correction |
|---|---|---|
| ElevenLabs « Invalid API key » | le secret de l'environnement envoyait `Authorization: Bearer` | en-tête `xi-api-key`, préfixe vide ; vérifier l'exemple curl du formulaire |
| « missing_permissions … voices_read » | clé limitée à la synthèse | sans gravité : vérification par une synthèse à texte vide |
| crêtes saturées dans la vidéo livrée | `-ac 1` additionnait les deux canaux (+3 dB) | moyenne des canaux, gain vers −16 LUFS, limiteur −2 dBFS |
| la progression dorée du circuit pleine, puis vide | `fromTo` sans `immediateRender` | `'immediateRender': True` sur toute animation qui part de zéro |
| « Connecté » invisible à la fin de la connexion | scène plus courte que l'animation | la scène dure jusqu'à 0,8 s de « Connecté » affiché |
| vignette prise pendant une transition | instants absolus réglés pour une autre voix | vignette désignée par son étape (`apres`) |
| une série à moitié refaite si les crédits manquent | synthèse et rendu mêlés | synthétiser toutes les voix, puis rendre |
| historique du dépôt alourdi | vidéos committées puis refaites | contrôler chaque vidéo avant de la committer |
| un secret corrigé « ignoré » | — | il s'applique à la session ouverte : relancer la vérification avant de redémarrer |

## Les limites

- L'interface rejouée n'est pas l'application : si le code change sans que les
  scénarios suivent, la vidéo ment. Relire les scénarios à chaque version qui
  touche un écran filmé.
- Pas d'interaction réelle ni de données réelles : c'est voulu (sécurité,
  cohérence), mais une démonstration « en direct » reste un autre exercice.
- Le coût d'entrée par outil (charte et composants d'écran) ne se rentabilise
  qu'à partir de quelques vidéos.
- Les sigles se prononcent mal sans préparation : les écrire comme ils se
  disent (« K Y C », « BÉAC »), et faire écouter un échantillon.
- Claude n'entend pas le son : la validation de la voix est humaine.

## Voix de synthèse ou présentateur : comment choisir

| Critère | Voix de synthèse | Présentateur filmé |
|---|---|---|
| Incarnation, confiance | neutre | forte : un visage connu de l'équipe |
| Mise à jour d'une phrase | resynthétiser la phrase | ré-enregistrer la partie (ou la vidéo) |
| Cohérence d'une série | parfaite | dépend des prises (lumière, ton, tenue) |
| Coût | 0 € (Kokoro) ou ~1 200 crédits par vidéo | le temps de la prise ; 0 € de voix |
| Langues | une phrase traduite suffit | une prise par langue |
| Préparation | aucune | script, cadrage, son, une prise d'essai |

Pratique : une série de référence en voix de synthèse, et des vidéos
présentateur pour le lancement, la formation des formateurs ou les messages
de la direction.
