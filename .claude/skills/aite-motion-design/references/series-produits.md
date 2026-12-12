# Séries par produit

La série YouTube proposée pour chacun des quatre produits, les sources à
lire dans chaque dépôt avant d'écrire un scénario, et les garde-fous propres
à chaque domaine. Les titres ci-dessous sont des **propositions** fondées sur
les modules présents dans le code ; chacun se valide avec l'utilisateur et
dans le code avant tout rendu.

## Principes communs

| Principe | Règle |
|---|---|
| Une section de chaîne par produit | playlists Découvrir, Modules, Tutoriels, plus une playlist de Shorts |
| Une vidéo = un module ou un geste | comme les playlists d'éditeurs (Cloudbeds : une vidéo par module ; Odoo : tutoriels unitaires) |
| Titre | « Module : bénéfice visible », 70 caractères au plus, module en tête |
| Gabarits | `presentation` pour Découvrir, `module` pour Modules, `tutoriel` pour Tutoriels, `short` ; durées de `youtube.md`, sans exception par vidéo |
| Lot | une vidéo longue et 3 ou 4 Shorts tirés des mêmes scènes |
| Ordre de production | entre produits : SIRH, puis ECM, puis House, puis Core Banking (audience relevée sur la chaîne, `youtube.md`, « La chaîne actuelle ») ; dans un produit : présentation, puis modules, puis Shorts (recadrés), puis tutoriels |
| Titre de recherche | la question tapée par l'utilisateur, nom du produit en fin de titre ; relier chaque vidéo aux anciens tutoriels Odoo de la chaîne sur le même sujet |

## Garde-fous (tous produits)

- **Rien d'inventé.** Chaque libellé vient du code : `string=` des vues XML
  et des champs, menus, `i18n/fr.po` (et `en.po` pour l'anglais). Un écart
  entre la vidéo et le code se signale dans `ECARTS.md`, jamais corrigé en
  douce. Une fonction absente du code n'apparaît pas, même si la plaquette
  commerciale la cite.
- **Aucun chiffre de gain** (« deux fois plus rapide », « 5 secondes pour
  retrouver un document ») sans source fournie par AITE ou sans recette qui
  le mesure. Sinon, on reformule sans chiffre.
- **Données fictives**, centralisées dans un `demo.py` public par produit,
  en FCFA, identiques dans toute la série, avec la mention « données de
  démonstration » à l'écran quand un chiffre est mis en avant.
- **Aucun client à l'écran ni dans la voix** : ni nom, ni logo, ni salarié,
  ni module nommé d'après un client. On retire tout nom de client des écrans
  rejoués.
- **Témoignage** : seulement un client réel, filmé en mode présentateur,
  avec son accord écrit archivé. Jamais d'avatar ni de voix de synthèse
  présentés comme un client.
- **Pas de chiffre de clientèle** (« 50 hôtels équipés ») tant qu'AITE ne
  l'a pas fourni par écrit.
- **Musique** : seulement avec une licence au manifeste (voir
  `son-et-musique.md`).

## AITE House (hôtellerie et restauration, Odoo 18)

**Sources à lire** (dépôt `AITE-HOUSE`) :

| Source | Ce qu'on y prend |
|---|---|
| `addons/aite_hotel_management` (« AITE — Gestion Hôtelière (PMS) ») | chambres, réservations, check-in et check-out, folios |
| `addons/aite_hotel_gantt` | planning Gantt des chambres, **seulement si l'édition Enterprise** est installée chez le client visé |
| `addons/aite_hotel_pos_link` (« Note de chambre (POS → folio) ») | report des consommations au folio |
| `addons/aite_pos_credit` (« Crédit clients (Ardoises POS & Ventes) ») | vente à crédit |
| `addons/aite_loyalty` (« Fidélité unifiée & segmentation ») | fidélité multi-services |
| `addons/aite_slot_booking`, `addons/aite_website_booking` | espaces et prestations par créneaux, réservation en ligne |
| `addons/aite_exec_dashboard`, `addons/aite_direction_dashboard` | tableaux de bord direction |
| `addons/aite_stock_dashboard`, `addons/aite_purchase_dashboard`, `addons/aite_pos_analytics` | stock, achats, analyse du point de vente |
| `addons/aite_demo_data` (« Jeu d'essai démonstration », FCFA / XAF) | base du `demo.py` public, à relire pour en retirer tout nom réel |
| `documentation/AITE_Guide_*.pdf`, `CAHIER_RECETTE_AITE_HOUSE.pdf`, `documentation/captures` | règles métier, parcours, couleurs réelles |

**Attention** : le nom affiché du module `aite_pos_analytics` (son
`__manifest__.py` : « AITE — POS Analytics (… ) ») contient le nom d'un
client (« LAVERANDAH »). Il ne doit apparaître ni à l'écran, ni dans la voix,
ni dans un titre.

**Série proposée** :

| # | Vidéo | Gabarit | Modules |
|---|---|---|---|
| 1 | AITE House en 60 secondes (accroche : « Combien de chambres sont libres ce soir ? ») | presentation et short | tableau de bord direction, PMS |
| 2 | Réservations et chambres : du check-in au folio | presentation (90 s) | `aite_hotel_management` (Gantt si Enterprise) |
| 3 | Note de chambre : le restaurant reporté au folio | module | `aite_hotel_pos_link` |
| 4 | Ardoises : la vente à crédit, suivie | module | `aite_pos_credit` |
| 5 | Fidélité unifiée : restaurant, boutique, hébergement | module | `aite_loyalty` |
| 6 | Espaces VIP et prestations réservés en ligne | module | `aite_slot_booking`, `aite_website_booking` |
| 7 | Tableau de bord Direction : occupation et chiffre d'affaires du jour | module, avec graphiques animés | `aite_exec_dashboard`, `aite_direction_dashboard` |
| 8 | Tutoriels tirés des guides PDF ; stock, achats et inventaire | tutoriel | guides, `aite_stock_dashboard`, `aite_purchase_dashboard` |
| 9 | Shorts : enregistrer une arrivée, reporter une note en chambre, mettre sur l'ardoise, réserver un espace, lire l'occupation | short | |

**Ambiance** : chaleureuse, rythme vif, parcours du client. Références
vérifiées : la playlist Cloudbeds « Cloudbeds Platform » (une vidéo par
module, titres orientés bénéfice), Mews « How Guest Check-in and Check-out
Works with Mews » (un seul geste métier), Oracle « Transform economy hotels
with OPERA Cloud Property Management » (une vidéo par segment).

## AITE ECM (courrier et documents, Odoo)

**Sources à lire** (dépôt `AITE-COURRIER`, avec `README.md` et
`CONVENTIONS.md`) :

| Module | Domaine |
|---|---|
| `aite_courrier_base` (Socle), `aite_courrier_workflow`, `aite_courrier_validation` | enregistrement, circuit, validation |
| `aite_courrier_ocr` (OCR et recherche plein texte) | recherche |
| `aite_courrier_reponse` (modèles de réponse), `aite_courrier_sign` (signature électronique) | réponse |
| `aite_courrier_portal` (portail externe) | correspondants externes |
| `aite_courrier_ged`, `aite_courrier_ged_documents`, `aite_ecm`, `aite_ecm_documents` (explorateur) | GED |
| `aite_ecm_dossier` (dossiers métier), `aite_ecm_records` (records management), `aite_ecm_sae` (valeur probante) | archivage, preuve |
| `aite_ecm_webdav` (lecteur réseau, Office), `aite_ecm_nextcloud*`, `aite_ecm_api` | intégrations |
| `aite_ecm_demo` (jeu de données de test) | base du `demo.py` public |

**Série proposée** (sur le modèle DocuWare : cinq vidéos courtes, une par
bénéfice, puis une synthèse ; le kit partenaires d'avril 2023 ne donne
aucune durée, celles-ci sont un choix) :

| # | Vidéo | Gabarit |
|---|---|---|
| 1 | Du courrier papier au dossier numérique (fil rouge : un courrier entrant, de l'enregistrement à l'archive) | presentation |
| 2 | Enregistrer un courrier entrant | short (30 à 45 s) |
| 3 | L'imputer et le faire circuler | idem |
| 4 | Retrouver un document par son contenu (sans délai chiffré si aucune recette ne le mesure) | idem |
| 5 | Répondre avec un modèle et signer | idem |
| 6 | Garder la trace : dossiers, records management, valeur probante | idem |
| 7 | Synthèse des cinq (assemblage à ajouter au moteur : `produire.py` n'a pas d'option `--assembler`) | module (environ 2 min 30) |
| 8 | Explorateur de documents, lecteur réseau et Office ; portail externe | module |
| 9 | Tutoriels par profil (bureau d'ordre, chef de service, direction) | tutoriel |

**Ambiance** : ordonnée ; le courrier entre puis se range ; un geste
`tampon` (à ajouter, en entrée seule) ; une rangée de pastilles d'état
(reçu, imputé, traité). Le mot « conforme » ou une norme ne se dit que si
AITE fournit le document qui l'atteste. Références : DocuWare « Create a
digital mailroom », M-Files « Experience Better Document Management Through
Metadata » (vendre un concept), Odoo « Business Flow: Administrative
Department ».

## AITE Core Banking (microfinance CEMAC, Odoo 18 Community)

**Sources à lire** (dépôt `aite-core-banking`) :

| Source | Ce qu'on y prend |
|---|---|
| `Docs/modules_odoo/README_AITE.md` | liste des modules, statut de chacun (complet ou squelette), ordre d'installation, contenu de la démo |
| `Docs/modules_odoo/aite_core_banking` (« AITE Core Banking — Socle ») | menus Établissement, Agences, Caisses physiques, Plan comptable PCEC, Clôtures EOD / SOD, Journal d'audit ; les 11 groupes de droits (`security`) |
| `Docs/modules_odoo/aite_cif` (« AITE Core Banking — Clientèle (CIF) ») | Tous les clients, KYC à compléter, Revues KYC ; parcours KYC et validation quatre yeux |
| `Docs/modules_odoo/aite_product`, `aite_account` (« Produits financiers », « Comptes ») | catalogue de produits ; Tous les comptes, Épargne, Dépôts à terme, assistant Ouvrir un compte |
| `Docs/modules_odoo/aite_operation` (« AITE Core Banking — Caisse & Opérations ») | Opérations du jour, Nouvelle opération, Arrêté de caisse ; contrôles de solde, de plafond et quatre yeux |
| `Docs/modules_odoo/aite_credit` (« AITE Core Banking — Crédit ») | Dossiers de crédit, En instruction ; cycle du dossier, comité, échéancier |
| `Docs/modules_odoo/aite_compliance` (« Conformité (LBC/FT & COBAC) ») | Alertes LBC/FT, Règles LBC/FT, Déclarations ANIF, Ratios prudentiels |
| `Docs/modules_odoo/aite_cobac_reporting` (« Reporting COBAC ») | États à transmettre, Tous les états ; génération du fichier XML et statuts |
| `planification/ETAT_AVANCEMENT_PREVU_VS_REALISE.md` | ce qui est fait, partiel ou non fait, exigence par exigence |
| `planification/RECETTE_UAT_ETAT_REEL.md` | cas de recette (passant, réserve, bloqué, non testable) et anomalies ANO-01 à ANO-19 ; section 6 sur les contrastes de la charte |
| `planification/PLAN_DE_TESTS.md`, `RAPPORT_VALIDATION_ODOO18.md` | instance de validation (Odoo 18.0, PostgreSQL 16, thème `muk_web_theme`), données de démonstration chargées |

**État du produit** (d'après le code et les deux documents de
planification) : 8 modules sont implémentés (`aite_core_banking`,
`aite_cif`, `aite_product`, `aite_account`, `aite_operation`, `aite_credit`,
`aite_compliance`, `aite_cobac_reporting`). Les 11 autres (`aite_dashboard`,
`aite_collection`, `aite_digital`, `aite_monetique`, `aite_field_collection`,
`aite_agency`, `aite_treasury`, `aite_fixed_assets`, `aite_njangi`,
`aite_islamic`, `aite_network`) sont des squelettes installables : un
modèle générique de sept champs, sans méthode, ni contrainte, ni workflow
(section 3.2 de la recette). Aucune écriture comptable n'est générée, et le
traitement de fin de journée ne contient aucune étape. Les statuts de
recette du document UAT sont déduits du code, sans exécution : chaque cas
montré se rejoue d'abord sur la base de test.

**Série proposée** (sur le modèle des éditeurs bancaires : concept,
modules, sécurité ; références vérifiées : Mambu « Composable banking »,
Thought Machine « Vault Core: next-generation cloud-native core banking »
et « Product Talks: Introducing Vault Core 5 », Finastra et Tonik,
OracleFS FLEXCUBE avec United Bank, Éthiopie). Seuls les gestes dont les
cas de recette sont passants entrent dans une vidéo ; le reste est marqué
« après recette » :

| # | Vidéo | Gabarit | Modules | Condition |
|---|---|---|---|---|
| 1 | AITE Core Banking : clientèle, comptes, caisse, crédit et conformité dans un seul outil (schéma des 8 modules implémentés, puis l'interface pour les preuves) | presentation (90 s) | les 8 modules implémentés | aucun squelette dans le schéma |
| 2 | Clientèle : un nouveau client validé en quatre yeux (création, parcours KYC, refus si le créateur valide, blocage si le filtrage sanctions est « Correspondance », message de vigilance pour un client PPE) | module | `aite_cif` | cas UAT-M02-01 à 06 passants ; pas de pièces justificatives à l'écran (ANO-14) ; le filtrage sanctions se saisit à la main (ANO-17), la voix ne le dit pas automatique |
| 3 | Comptes : ouvrir un compte d'épargne ou un dépôt à terme avec l'assistant | module | `aite_product`, `aite_account` | cas UAT-M03-01 à 05 passants ; ni compte en devise (ANO-12), ni retrait anticipé d'un dépôt à terme (ANO-13) |
| 4 | Caisse : versement et retrait au guichet, avec double validation (refus si le disponible ou le plafond est dépassé, compte bloqué, quatre yeux au-delà du seuil) | module | `aite_operation` | cas UAT-M05-01 à 05 passants |
| 5 | Crédit : de la demande au comité, puis l'échéancier (Soumettre, Présenter au comité, Approuver (comité), Générer l'échéancier ; amortissement dégressif seulement) | module | `aite_credit` | cas UAT-M04-01 à 05 passants ; ni décaissement, ni remboursement, ni mode constant |
| 6 | Conformité : de l'alerte LBC/FT à la déclaration de soupçon (alerte levée par une opération, Démarrer l'investigation, Faux positif avec conclusion, Escalader, Déclarer à l'ANIF ; seuils réglables dans Règles LBC/FT) | module | `aite_operation`, `aite_compliance` | cas UAT-M05-06, 07 et UAT-M07-01 à 04 passants ; sans les ratios prudentiels |
| 7 | Reporting COBAC : générer un état et suivre ses statuts (Générer le fichier, Valider, jours restants avant échéance) | module | `aite_cobac_reporting` | cas UAT-M08-01 à 04 passants ; la transmission et le format restent après recette (ANO-06) |
| 8 | Sécurité et contrôle : les 11 profils, la double validation, le journal d'audit (montrés, pas affirmés) | module | `aite_core_banking`, `aite_cif`, `aite_operation` | cas UAT-M09-06, UAT-M02-03, UAT-M05-05 passants ; pas de cloisonnement par société ni par agence (ANO-07) |
| 9 | Arrêté de caisse : théorique, physique, écart | module | `aite_operation` | après recette (ANO-18 : l'écart ne bloque jamais la validation) |
| 10 | Ratios prudentiels | module | `aite_compliance` | après recette (ANO-05 : trois ratios sur cinq affichent une valeur figée, le ratio de couverture n'est pas pondéré) |

**Shorts** (tirés des vidéos 2, 4, 5 et 6) : valider en quatre yeux un
client créé par un collègue ; un retrait refusé parce que le disponible
est insuffisant ; une alerte LBC/FT levée par un versement important ;
l'échéancier dégressif généré à la validation du dossier.

**Tutoriels par profil**, avec les noms de groupes du socle : Agent
guichet (vidéo 4), Agent crédit et Comité crédit (vidéo 5), Valideur
(quatre yeux) (vidéos 2 et 4), Responsable conformité (vidéos 6 et 7),
Auditeur (lecture seule) et Chef d'agence (vidéo 8, et la consultation
des agences, caisses et du plan comptable PCEC). Les profils Agent
recouvrement, Responsable risques et Direction Générale n'ont pas de
tutoriel tant que le recouvrement, les ratios et les tableaux de bord ne
sont pas livrés.

**Hors série tant que le code ne le permet pas** :
- comptabilité, clôture du jour (EOD / SOD) et tableaux de bord :
  aucune écriture générée, aucune étape de clôture, `aite_dashboard` est
  un squelette ;
- virement interne (ANO-02), annulation d'une opération (ANO-03),
  décaissement et remboursement d'un crédit (ANO-04), échéancier constant
  (ANO-09) : après recette ;
- les 11 modules squelettes (banque digitale, monétique, collecte
  terrain, tontine, finance islamique, trésorerie, etc.) et le module
  M19 du PoC, absent du dépôt : ni vidéo, ni mention dans le schéma ;
- témoignage : le go-live (sprint 17) n'a pas commencé ; aucun témoignage
  tant qu'aucun établissement n'utilise le produit, puis seulement un
  client réel, filmé, avec son accord écrit.

**Garde-fous bancaires, en plus des règles communes** :
- **clients et comptes fictifs**, tirés d'un `demo.py` public. La démo du
  dépôt ne se reprend pas telle quelle : celle du socle cite une banque
  correspondante réelle, un cabinet d'audit réel, des noms de dirigeants,
  un numéro d'agrément et un RIB ; les noms des clients de démonstration
  se remplacent aussi ;
- **aucun vrai RIB ni IBAN** : numéros de compte, RIB et IBAN visiblement
  factices (préfixe de démonstration, séquences évidentes), montants en
  FCFA tirés de `demo.py` ;
- **reporting COBAC sans chiffres réels** : états remplis avec les seules
  données de démonstration, mention « données de démonstration » à
  l'écran. La voix dit « un fichier XML est généré », jamais « au format
  COBAC » ni « transmis à la COBAC » : le format est propre au projet et
  la transmission est simulée (ANO-06). Même règle pour « Transmettre à
  l'ANIF » ;
- **aucune certification, homologation ou conformité réglementaire
  annoncée** : aucun document du dépôt ne l'atteste, et la recette dit le
  contraire. « Reporting COBAC » ou « Déclarations ANIF » peuvent
  apparaître comme libellés de menu, pas comme promesse dans la voix ;
- le statut « Comptabilisée » d'une opération s'affiche tel quel, mais la
  voix ne dit pas que l'opération est passée en comptabilité ;
- ni « 19 modules » ni « 43 tests au vert » dans une vidéo (section 7.4
  de la recette) ; aucun chiffre de performance, de disponibilité ou de
  délai de migration sans source AITE ;
- les seuils cités (quatre yeux, alerte LBC/FT) se relisent dans le code
  au moment du tournage ;
- libellés en français seulement : le dépôt n'a aucun fichier
  `i18n/*.po`, donc pas de version anglaise rejouée sans traduction
  validée ;
- couleurs relevées sur l'instance (thème `muk_web_theme`, absent du
  dépôt), pas sur le PoC ; un statut ne se lit jamais à la seule couleur
  (la section 6.2 de la recette mesure un vert et un orange trop pâles) ;
- ton sobre : fond sombre, schémas, pas de musique entraînante, pas de
  transition « forte » ; l'architecture se montre en schéma abstrait,
  l'interface seulement pour les gestes de guichet, de validation et de
  conformité.

## AITE SIRH (ressources humaines et paie, Odoo)

**Sources à lire** :

| Dépôt | Modules |
|---|---|
| `cis-sarl-sirh/Modele-SIRH-odoo-AITE` (et `readMe.txt`) | `l10n_cm_payroll` (paie Cameroun), `l10n_cg_hr_payroll` (paie Congo), `hr_loan_advance` (prêts et avances) |
| `aite-ucac-cm-cng/Modules_odoo` (et `docs/`) | mêmes modules, déploiement UCAC-ICAM |

Les règles de paie (cotisations, barèmes) se lisent dans les règles
salariales et les données XML des modules. Aucun taux ne se cite de mémoire.
Les guides et vidéos déjà produits pour CSI SARL et UCAC-ICAM sont des
bases de scénario, **pas des sources de données** : noms de salariés, de
clients et logos sont retirés et remplacés par un `demo.py` public.

**Moteurs de départ** (détail dans `odoo18-sirh.md` et
`tournage-reel.md`) :
- `assets/odoo18/` : moteur et neuf scénarios rejoués de la série CSI SARL
  (dépôt `cis-sarl-sirh`, branche `claude/hopeful-gates-2wv5a9`,
  `docs/videos/`) ;
- `assets/odoo18/variante-ucac/` : composants de la série UCAC-ICAM (dépôt
  `aite-ucac-cm-cng`, `docs/videos/`), dont le choix de la société CM ou CG ;
- `assets/reel/` : les douze tournages sur la base de test CSI
  (`docs/videos/reel/` de la même branche), pour les tutoriels.

Avant d'en tirer une vidéo de la chaîne : retirer `logo_csi`, le nom du
client et toute règle « à confirmer » (CP-nn) propre à ce client.

**Série proposée** (sur le modèle BambooHR : une vue d'ensemble plus des
vidéos par fonction, « Performance Reviews Made Simple » étant un titre de
vidéo et non une série ; Personio : des vidéos destinées aux salariés,
séparées de celles pour les administrateurs ; Odoo : tutoriels unitaires,
« Employees Basics ») :

| # | Vidéo | Gabarit |
|---|---|---|
| 1 | AITE SIRH : vos RH et votre paie sur une seule plateforme | presentation |
| 2 | La paie Cameroun et le bulletin | module |
| 3 | La paie Congo | module |
| 4 | Prêts et avances sur salaire | module |
| 5 | Du brut au net : comment le bulletin est calculé (règles lues dans le code) | module |
| 6 | Playlist « Pour les salariés » : un geste de libre-service par Short, sur écran de téléphone | short, seulement si le libre-service existe |
| 7 | Playlist « Pour les RH et la direction » : les guides par profil republiés en tutoriels | tutoriel |

Congés, présences, recrutement et évaluations n'entrent dans la série que
s'ils font partie du produit livré (modules Odoo standard installés et
configurés) : à confirmer avec l'utilisateur. La série CSI SARL a des
scénarios pour les congés et jours fériés, le kiosque des présences et le
recrutement (`conges_feries`, `presences_kiosque`, `recrutement`), mais ils
reposent sur le paramétrage propre à ce client (dossier `paie/` de la
branche CSI) : ils ne prouvent pas que le produit les contient.

**Ambiance** : humaine, avatars fictifs, téléphone du salarié, simplicité.

## Avant d'écrire un scénario de la série

1. Confirmer avec l'utilisateur la liste des vidéos et le gabarit de
   chacune.
2. Lire les modules concernés et dresser la table étapes → écrans →
   libellés (phase 2 du SKILL.md), avec la source de chaque libellé.
3. Écrire l'accroche, la promesse, le fil rouge et l'appel ; vérifier que
   chaque affirmation est montrée à l'écran ou sourcée.
4. Construire ou relire le `demo.py` du produit (aucun nom réel).
5. Produire, contrôler (check, planche réduite, sous-titres, sonie), puis
   livrer le paquet de publication (`youtube.md`).
