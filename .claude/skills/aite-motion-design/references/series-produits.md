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
| Gabarits | `presentation` pour Découvrir, `module` pour Modules, `tutoriel` pour Tutoriels, `short` (voir `youtube.md`) |
| Lot | une vidéo longue et 3 ou 4 Shorts tirés des mêmes scènes |
| Ordre de production | présentation du produit, puis modules, puis Shorts (recadrés), puis tutoriels |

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

**Attention** : le nom du module `aite_pos_analytics` contient le nom d'un
client (« LAVERANDAH »). Il ne doit apparaître ni à l'écran, ni dans la voix,
ni dans un titre.

**Série proposée** :

| # | Vidéo | Gabarit | Modules |
|---|---|---|---|
| 1 | AITE House en 60 secondes (accroche : « Combien de chambres sont libres ce soir ? ») | presentation et short | tableau de bord direction, PMS |
| 2 | Réservations et chambres : du check-in au folio | presentation (90 s) | `aite_hotel_management` (Gantt si Enterprise) |
| 3 | Note de chambre : le restaurant reporté au folio | module | `aite_hotel_pos_link` |
| 4 | Ardoises : la vente à crédit, suivie | module | `aite_pos_credit` |
| 5 | Fidélité unifiée : restaurant, boutique, hébergement | module (60 s) | `aite_loyalty` |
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
| 2 | Enregistrer un courrier entrant | short ou module (30 à 45 s) |
| 3 | L'imputer et le faire circuler | idem |
| 4 | Retrouver un document par son contenu (sans délai chiffré si aucune recette ne le mesure) | idem |
| 5 | Répondre avec un modèle et signer | idem |
| 6 | Garder la trace : dossiers, records management, valeur probante | idem |
| 7 | Synthèse des cinq (`--assembler`) | module (environ 2 min 30) |
| 8 | Explorateur de documents, lecteur réseau et Office ; portail externe | module |
| 9 | Tutoriels par profil (bureau d'ordre, chef de service, direction) | tutoriel |

**Ambiance** : ordonnée ; le courrier entre puis se range ; un geste
`tampon` (à ajouter, en entrée seule) ; une rangée de pastilles d'état
(reçu, imputé, traité). Le mot « conforme » ou une norme ne se dit que si
AITE fournit le document qui l'atteste. Références : DocuWare « Create a
digital mailroom », M-Files « Experience Better Document Management Through
Metadata » (vendre un concept), Odoo « Business Flow: Administrative
Department ».

## AITE Core Banking (système bancaire central)

**Sources à lire** : aucun dépôt Core Banking n'est disponible dans la
session où ce fichier a été écrit. Avant toute vidéo, il faut obtenir de
l'utilisateur :
- le code, ou l'accès au dépôt ;
- la liste des modules ;
- des captures de l'interface réelle ;
- la liste des profils et de leurs droits ;
- tout document qui atteste une conformité.

Si l'interface n'est pas Odoo, il faut une couche d'écrans dédiée dans
`ecrans.py`.

**Série proposée** (sur le modèle des éditeurs bancaires : concept et
architecture, modules, sécurité, témoignage ; références vérifiées : Mambu
« Composable banking », Thought Machine « Vault Core: next-generation
cloud-native core banking » et « Product Talks: Introducing Vault Core 5 »,
Finastra et Tonik, OracleFS FLEXCUBE avec United Bank, Éthiopie) :

| # | Vidéo | Gabarit | Condition |
|---|---|---|---|
| 1 | AITE Core Banking : le système central de votre banque ou de votre microfinance (schéma animé des blocs, puis l'interface pour les preuves) | presentation (90 à 110 s) | |
| 2 | Ouverture de compte et connaissance client | module | si présent dans le code |
| 3 | Le crédit, de la demande au déblocage | module | idem |
| 4 | Opérations de guichet | module | idem |
| 5 | Comptabilité et clôture du jour | module | idem |
| 6 | Sécurité et contrôle : habilitations, double validation, piste d'audit (montrés, pas affirmés) | module (60 s) | idem |
| 7 | Tableaux de bord et reporting | module | seulement si la fonction existe |
| 8 | Tutoriels par profil (guichetier, chargé de clientèle, contrôleur, direction) | tutoriel | |
| 9 | Témoignage d'une banque cliente | présentateur | client réel, accord écrit |

**Garde-fous bancaires, en plus des règles communes** :
- aucun nom de régulateur (COBAC, BEAC) ni conformité annoncée sans
  document d'AITE qui l'atteste ;
- aucun chiffre de performance, de disponibilité ou de délai de migration
  sans source AITE ;
- numéros de compte, RIB et IBAN **visiblement factices** (préfixe de
  démonstration, séquences évidentes), montants en FCFA tirés de `demo.py` ;
- aucun nom de banque réelle à l'écran ;
- ton sobre : fond sombre, schémas, pas de musique entraînante, pas de
  transition « forte » ;
- l'architecture se montre en schéma abstrait (blocs et flux) ; l'interface
  ne se montre que pour les gestes de guichet et de validation.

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

**Série proposée** (sur le modèle BambooHR : une vue d'ensemble plus des
vidéos par fonction, « Performance Reviews Made Simple » étant un titre de
vidéo et non une série ; Personio : des vidéos destinées aux salariés,
séparées de celles pour les administrateurs ; Odoo : tutoriels unitaires,
« Employees Basics ») :

| # | Vidéo | Gabarit |
|---|---|---|
| 1 | AITE SIRH : vos RH et votre paie sur une seule plateforme | presentation |
| 2 | La paie Cameroun et le bulletin, en toute simplicité | module (45 à 60 s) |
| 3 | La paie Congo | module |
| 4 | Prêts et avances sur salaire | module |
| 5 | Du brut au net : comment le bulletin est calculé (règles lues dans le code) | module |
| 6 | Playlist « Pour les salariés » : un geste de libre-service par Short, sur écran de téléphone | short, seulement si le libre-service existe |
| 7 | Playlist « Pour les RH et la direction » : les guides par profil republiés en tutoriels | tutoriel |

Congés, recrutement et évaluations n'entrent dans la série que s'ils font
partie du produit livré (modules Odoo standard installés et configurés) : à
confirmer avec l'utilisateur.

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
