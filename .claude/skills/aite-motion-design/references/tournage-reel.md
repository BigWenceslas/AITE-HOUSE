# Filmer l'écran réel d'une base de test (`assets/reel/`)

Quand rejouer l'interface coûte trop cher (beaucoup d'écrans, un client qui
veut « son » Odoo), on peut filmer la vraie application dans Chromium piloté
par Playwright, sur une **copie de test**, avec des données fictives. Méthode
éprouvée sur le SIRH CSI SARL : douze vidéos, de la fiche du salarié à
l'analyse de la paie (`README-CSI.md`, scénarios dans
`scenarios-exemple-csi/`).

| | Interface rejouée (`moteur/`, `odoo18/`) | Écran réel (`reel/`) |
|---|---|---|
| Fidélité | à vérifier (`ECARTS.md`) | exacte par construction |
| Données | 100 % fictives, maîtrisées | fictives (« DEMO ») au milieu de vraies : masquage obligatoire |
| Mise à jour | re-rendu, voix en cache | re-tournage sur la base |
| Mise en scène | libre (zooms, cartes, cascades) | curseur, anneau, légende, cartes d'ouverture et de fin |
| Risque | aucun accès à une base | identifiants, écritures sur la base de test |

## La chaîne

```bash
export REEL_BASES_TEST=https://client-test.odoo.com   # liste blanche, virgules
export REEL_CLIENT='CLIENT|SARL' REEL_PIED='SIRH · Odoo 18 · AITE Consulting'
export REEL_DOSSIER=../aite-videos/reel               # hors du dépôt
OD_LOGIN=… OD_PASS=… node reel/donnees.js creer       # salariés DEMO, contrats
node reel/tourner.js 05-lot --textes                  # textes de la voix off
python3 reel/voix.py 05-lot                           # voix Kokoro, durées
OD_LOGIN=… OD_PASS=… node reel/tourner.js 05-lot      # tournage (REEL_RAPIDE=1 : essai muet)
python3 reel/montage.py 05-lot                        # ffmpeg, vignette, planche
OD_LOGIN=… OD_PASS=… node reel/donnees.js nettoyer    # retire les données DEMO
```

`tourner.js` attend la durée de chaque phrase avant l'action suivante :
la voix est synthétisée **avant** le tournage. Le screencast CDP sort en
1920 × 1080 (fenêtre 1440 × 810, échelle 4/3 forcée).

`donnees.js` porte des ids propres à la base CSI (`SOCIETE`,
`TYPE_STRUCTURE`) : les relever sur la nouvelle base avant tout `creer`.

## Les protections (à garder telles quelles)

- `odoo.js` refuse toute adresse absente de `REEL_BASES_TEST` : jamais la
  production. Identifiants par variables d'environnement seulement.
- `page.js` remplace à l'écran les noms, e-mails et téléphones des vrais
  salariés et utilisateurs (« Salarié n°id »), floute leurs photos et tout
  montant de paie réel ; seuls les « DEMO » restent lisibles.
- Le **rideau** couvre l'écran pendant qu'une liste se filtre sur « DEMO ».
- `flouter_cachet.py` floute cachet et signature d'un PDF imprimé.
- Ne jamais cliquer « Payer », « Publier », « Envoyer maintenant », ni lancer
  une action planifiée ; remettre en état ce que le film a validé. Exception
  connue : un bulletin « Fait » verrouille les prestations du mois (Odoo
  interdit ensuite de les supprimer) : `nettoyer` archive alors les salariés
  et contrats DEMO qui les portent.
- Un tableau de bord qui affiche des montants réels n'est pas filmé.

## Pour YouTube

Les vidéos filmées servent aux tutoriels longs (série « Prise en main »).
Pour les vidéos de présentation et les Shorts, préférer l'interface rejouée :
elle permet le zoom sur le chiffre, la cascade et l'absence de tout vrai
nom à l'écran.
