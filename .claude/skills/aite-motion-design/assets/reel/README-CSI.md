# Vidéos de la paie filmées sur l'écran réel

Douze vidéos, une par fonctionnalité de la paie, tournées dans le navigateur sur la **copie de test**
(`cisest2.odoo.com`), avec des salariés fictifs « DEMO ». `odoo.js` refuse toute autre base : la
production `csi-sarl.odoo.com` n'est jamais ouverte.

| N° | Scénario | Sujet |
|----|----------|-------|
| 01 | `01-creer-salarie` | Créer la fiche du salarié |
| 02 | `02-contrat` | Le contrat et ses éléments de paie |
| 03 | `03-conges` | Congés et jours fériés |
| 04 | `04-absences` | Absences et prestations du mois |
| 05 | `05-lot` | Générer les bulletins du mois (lot) |
| 06 | `06-bulletin` | Contrôler et compléter un bulletin |
| 07 | `07-bulletin-pdf` | Le bulletin imprimé |
| 08 | `08-email` | Envoyer les bulletins par e-mail |
| 09 | `09-livre` | Le livre de paie |
| 10 | `10-dipe` | La DIPE et son état de contrôle |
| 11 | `11-valider` | Valider la paie et préparer l'écriture |
| 12 | `12-analyse` | L'analyse de la paie |

## Chaîne

Les fichiers de travail et les vidéos sont écrits hors du dépôt, dans `$REEL_DOSSIER`
(défaut `../csi-videos/reel`). Les vidéos finales sont dans `_livrees/`.

```bash
OD_LOGIN=… OD_PASS=… node docs/videos/reel/donnees.js creer      # salariés DEMO 2 à 6, contrats
node docs/videos/reel/tourner.js 05-lot --textes                 # textes de la voix off
python3 docs/videos/reel/voix.py 05-lot                          # voix Kokoro
OD_LOGIN=… OD_PASS=… node docs/videos/reel/tourner.js 05-lot     # tournage (REEL_RAPIDE=1 : essai sans voix)
python3 docs/videos/reel/montage.py 05-lot                       # montage ffmpeg, vignette, planche
OD_LOGIN=… OD_PASS=… node docs/videos/reel/donnees.js nettoyer   # retire toutes les données DEMO
```

`--captures` à la place du tournage ne prend que les captures du guide
(`livrables/formation/captures_guide_paie/`).

Les identifiants ne passent que par les variables d'environnement, jamais dans un fichier.

## Protections

- `page.js` masque les noms, e-mails et téléphones des salariés réels, et floute tout montant de
  paie réel (lignes de liste de salaires sans « DEMO », agrégats par lot).
- Le rideau (`rideau`, `garderRideau`) couvre l'écran pendant qu'une liste se filtre sur « DEMO ».
- `flouter_cachet.py` floute la zone cachet et signature du bulletin imprimé.
- Les scénarios ne cliquent jamais « Payer », « Publier » ni « Envoyer maintenant », et ne lancent
  aucune action planifiée. Ce qu'un scénario valide pour le film (bulletin, écriture brouillon,
  pièces jointes, e-mails en file) est remis en état à la fin de la vidéo. Seule exception : un
  bulletin passé « Fait » valide les prestations du mois, et Odoo interdit ensuite de les modifier
  ou de les supprimer, même à l'administrateur. `nettoyer` archive alors les salariés et contrats
  DEMO qui les portent (cas du 08/12/2026 : 247 prestations de décembre restées sur cisest2).

Le tableau de bord de la Paie n'est pas filmé : il affiche les montants réels.
