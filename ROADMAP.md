# AITE HOUSE — Roadmap produit & état d'avancement

**Date : 11 octobre 2026, mis à jour le 14 novembre 2026 (restaurant, lot 1) · Odoo 18 · AITE Consulting**
Référence : étude comparative AITE HOUSE vs marché (10 oct. 2026) — 63 fonctionnalités évaluées, 26 fonctionnalités proposées en 3 vagues.

---

## 1. En un coup d'œil

| | |
|---|---|
| **Modules livrables** | **18** = 12 modules du socle (sept. 2026) + `aite_hotel_gantt` (passerelle Enterprise) + 3 modules de la vague 1 (oct. 2026) + 2 modules du restaurant, lot 1 (nov. 2026 : `aite_pos_restaurant`, passerelle `aite_pos_analytics_hr`) |
| **Restaurant, lot 1** | ✅ **Développé** (6 incréments), **pas encore livré** : caisse de service à table (`aite_pos_restaurant` 18.0.1.0.6), passerelle des analyses (`aite_pos_analytics_hr` 18.0.1.0.0), corrections `aite_pos_credit` 18.0.2.0.6 et `aite_pos_analytics` 18.0.2.1.6 ; restaurant seul installable sans hôtel (4 dossiers) ; 28 points à valider par AITE (`docs/NOTES_DE_VERSION_restaurant_lot1.md`) |
| **Vague 1 (9 fonctionnalités)** | **5 terminées** (F01 à F04, F06) · **1 partielle** (F07 : briques déjà dans le socle) · **3 à faire** (F05, F08, F09) |
| **Vague 2 (8)** | 2 partielles faites en avance (F14 statistiques, F16 objets trouvés) · 6 à faire |
| **Vague 3 (9)** | 1 partielle (F19 checklists d'inspection) · 8 à faire |
| **Grille marché (63 critères)** | avant la vague 1 : 18 couverts / 16 partiels / 29 absents → **aujourd'hui : 26 couverts / 18 partiels / 19 absents** |
| **Qualité** | 613 tests Odoo (`addons/*/tests`) + 143 vérifications de parcours « utilisateur novice » + 28 tests purs, sur Odoo 18 réel ; 33 écrans audités (0 erreur, chaque état vide explique quoi faire) ; restaurant : 447 tests Odoo des 4 modules du restaurant dont 39 tours de caisse joués dans Chrome (+ 43 avec le pont hôtelier et la note de chambre), 155 vérifications de parcours novice, 29 tests purs, 6 écrans audités ; cahier de recette : 250 cas, 18 domaines (A-R) |

Légende des statuts : ✅ **Fait** (livré et testé) · 🟡 **Partiel** (une partie existe, le reste est décrit) · ⬜ **À faire**

---

## 2. Les modules livrés

| # | Module | Version | Rôle | Fichiers | État |
|---|---|---|---|---|---|
| 1 | `aite_hotel_management` | **18.0.1.0.7** | **Socle PMS** : hôtels, étages, chambres, types, équipements, réservations multi-chambres, check-in/out, folios (lignes hébergement/services, paiements, facture unique), main courante, tarifs saisonniers, commissions d'agents, planning Gantt, ménage de base, tableau de bord, cron quotidien (no-show, ménage) | 51 | ✅ corrigé le 11/10 |
| 2 | `aite_slot_booking` | **18.0.1.0.5** | Espaces & prestations au créneau (salles VIP/VVIP, SPA, coiffure, pressing), conflits, no-show, report au folio | 25 | ✅ |
| 3 | `aite_website_booking` | **18.0.1.0.2** | Réservation en ligne (site web) : espaces, prestations, demandes de séjour, acompte | 8 | ✅ |
| 4 | `aite_hotel_pos_link` | **18.0.1.0.3** | **Note de chambre** : moyen de paiement POS → folio du séjour, file de rattachement | 13 | ✅ |
| 5 | `aite_pos_credit` | **18.0.2.0.6** | Crédit clients (ardoises) POS + Ventes : encours et sévérité par âge (pas de plafond par client), remboursements, écritures 411, recouvrement ; ardoise seulement sur commande réglée (AH-01), réservée au manager en restaurant (AH-02) — 18.0.2.0.6 pas encore livrée | 38 | ✅ |
| 6 | `aite_loyalty` | **18.0.1.0.3** | Fidélité unifiée : points, historisation, statut Standard/VIP/VVIP automatique | 16 | ✅ |
| 7 | `aite_pos_analytics` | **18.0.2.1.6** | Analyses ventes POS : CA, marge, CMV, écarts de caisse, heures de pointe, produits ; ventes par famille sur trois niveaux (18.0.2.1.6, pas encore livrée : 18.0.2.1.4 chez le client pilote) | 36 | ✅ |
| 8 | `aite_stock_dashboard` | **18.0.1.1.6** | Stock : valorisation, couverture, ruptures, rotation, coulage, inventaires, dépôts ; seuls les articles suivis en stock (`is_storable`) sont listés (18.0.1.1.6 : un plat vendu en caisse n'est plus une « rupture ») | 19 | ✅ |
| 9 | `aite_purchase_dashboard` | **18.0.1.0.5** | Achats : dettes 401 / balance âgée / échéancier, créances 409, OTIF, hausses de prix | 19 | ✅ |
| 10 | `aite_direction_dashboard` | **18.0.1.1.2** | **Cockpit Direction** consolidé : POS + crédit + stock + achats + **hébergement (TO, ADR, RevPAR, N-1)**, cash à risque, actions | 9 | ✅ |
| 11 | `aite_exec_dashboard` | **18.0.1.1.2** | Tableau de bord exécutif du complexe : hébergement (CA, **TO, ADR, RevPAR, pickup, pace, écarts N-1**), POS, prestations, fidélité | 14 | ✅ |
| 12 | `aite_demo_data` | **18.0.1.2.4** | Jeu de démonstration complet (base de démo uniquement) | 17 | ✅ |
| 13 | `aite_city_tax` | **18.0.1.0.2** | **Taxe de séjour** automatique (barèmes CM/CI/SN/GN par étoiles), ligne auto sur folio hors TVA, état mensuel | 16 | ✅ **nouveau** |
| 14 | `aite_guest_registry` | **18.0.1.0.3** | **Registre des clients** : fiche d'enregistrement au check-in, registre de police, statistiques d'hébergement | 20 | ✅ **nouveau** |
| 15 | `aite_housekeeping` | **18.0.1.0.6** | **Gouvernante & maintenance** : tableau des chambres, « Ma journée » mobile, répartition, inspections, pannes → app Maintenance, hors service auto, objets trouvés | 21 | ✅ **nouveau** |
| 16 | `aite_pos_restaurant` | **18.0.1.0.21** | **Restaurant (service à table)** : code personnel et quatre niveaux, plan verrouillé, personnes, journal des saisies, annulations sous code et leur journal, couleurs des tables, refus des produits épuisés, « Personnes et tables », rapport de fermeture ; caisse « Restaurant » posée d'office ; sans hôtel | 85 | ✅ développé, pas encore livré |
| 17 | `aite_pos_analytics_hr` | **18.0.1.0.0** | Passerelle (auto) : serveur (« ouverte par ») et « encaissée par » dans les analyses AITE | 7 | ✅ développé, pas encore livré |
| 18 | `aite_resto_messager` | **18.0.1.0.6** | **Restaurant Le Messager, production** : ce seul module installe la suite restaurant et les 4 tableaux de bord, puis pose une fois la carte finale (199 produits) et les quatre modes de paiement de la caisse (Orange Money, Mobile Money, Banque, Espèces) ; aucune donnée fictive | 15 | ✅ développé, livré en zip le 14/12 |
| 19 | `aite_resto_messager_demo` | **18.0.1.0.5** | Données de test du Messager (équipe à codes, comptes, coûts, stock, achats, ventes, inventaire) pour une base de démonstration | 10 | ✅ développé, livré en zip le 14/12 |

Dépendances Odoo standard : `point_of_sale`, `sale`, `account`, `purchase`, `stock`, `website`, `portal`, `mail`, `product`, `web`, `maintenance` (Community) et `web_gantt` (**Enterprise**, module passerelle `aite_hotel_gantt` uniquement, auto-installé : le socle s'installe tel quel sur Community, planning en calendrier).

### Correctif du socle livré le 11/10 (18.0.1.0.2 → 18.0.1.0.3)
Défauts trouvés par les tests « novice » :
- l'administrateur n'avait **aucun droit hôtel** après installation (erreur d'accès au premier clic) → profil Responsable attribué à `base.user_admin`, impliqué par `base.group_system` ;
- un utilisateur créé avec le seul profil « Gouvernante » **n'était pas interne** (rien ne s'ouvrait) → les groupes hôtel impliquent `base.group_user` ;
- le **room rack était vide à l'écran** (kanban groupé par étage, colonne « Aucun » repliée) → remplacé par le tableau des chambres de `aite_housekeeping`, menu francisé « Chambres (liste) » ;
- écrans Front Desk / Règlements **muets quand vides** → aides ajoutées.

---

## 3. Suivi des 26 fonctionnalités

### Vague 1 — socle du marché (0-3 mois)

| ID | Fonctionnalité | Statut | Module | Ce qui est fait | Ce qui reste |
|---|---|---|---|---|---|
| **F01** | Housekeeping : statut chambres, affectation, vue mobile | ✅ Fait | `aite_housekeeping` | Tableau des chambres par état (À nettoyer → En cours → À inspecter → Propre) avec phrase d'écran par carte, un bouton par étape ; « Ma journée » mobile (Je commence / C'est fait / Passer la checklist) ; répartition tour de rôle entre équipières ; inspection avec checklist 8 points (non conforme → retour en nettoyage, urgent, même équipière) ; durée mesurée ; colonnes dans l'ordre du travail (18.0.1.0.1). 40/40 vérifications. | — |
| **F02** | Maintenance : ordres de travail liés aux chambres, chambre HS retirée de la vente | ✅ Fait | `aite_housekeeping` (fusionné avec F01, pas de module `aite_hotel_maintenance` séparé) + app **Maintenance** (CE) | « Signaler un problème » depuis la chambre → `maintenance.request` (room_id, hotel_id, blocks_room) ; chambre hors service si demande bloquante ouverte et chambre non occupée ; **remise en vente automatique** + tâche « Remise en service » quand la réparation est terminée ; compteur de pannes sur la carte. | Préventif : utiliser les équipements de l'app Maintenance standard (climatiseurs, groupe) — pas de surcouche prévue. |
| **F03** | Fiche d'enregistrement + registre de police + photo de la pièce + export | ✅ Fait | `aite_guest_registry` | Fiche créée au check-in, pré-remplie depuis le contact ; bandeau « x fiche(s) à compléter » + bouton « Fiches clients x/y » ; liste éditable avec colonne « Il manque » ; photo de la pièce (`id_image`) ; fiche PDF signable ; **registre de police** A4 paysage sur période ; mémorisation de la pièce sur le contact. 35/35 vérifications. | Format officiel DGSN/MINTOUL à confirmer ; e-signature (Odoo Sign, EE) en option. |
| **F04** | Taxe de séjour automatique + état mensuel | ✅ Fait | `aite_city_tax` | 24 barèmes CM/CI/SN/GN (data `noupdate`) ; ligne « Taxe de séjour » ajoutée au folio à la confirmation, recalculée (dates, chambres, occupants, étoiles), figée après facture, hors TVA, exclue de « Services » ; onglet hôtel avec phrase « ce qui sera facturé » ; état mensuel pivot (vue SQL). 35/35 vérifications + 14 tests unitaires. | Articles CGI exacts et clé de répartition 80/20 à confirmer avant usage externe (barèmes modifiables sans code). |
| **F05** | Clôture journalière (night audit) | ⬜ À faire | `aite_hotel_management` (ou `aite_night_audit`) | Point d'accroche existant : cron `_cron_daily_tasks` (no-show, ménage) dans le socle. | Voir §4 — nuitées postées, rapport du jour, contrôles bloquants, verrouillage de la date. |
| **F06** | RevPAR / ADR / TO / pace / pickup | ✅ Fait | `aite_hotel_management` (fournisseur) + `aite_exec_dashboard` + `aite_direction_dashboard` | Fournisseur du PMS : **pickup** (nuitées prises ces 7 j pour les 30 prochains), **pace** (mois en cours vs même date N-1), **même période N-1** et écarts ; CA hébergement calculé **nuit par nuit** depuis les séjours. Tableau exécutif : rangée TO / ADR / RevPAR / pickup / pace, écart N-1 en couleur, une phrase d'explication par indicateur (« ? »). Cockpit Direction : rangée Hébergement (mêmes chiffres, mêmes phrases, clic → tableau exécutif). 33/33 vérifications + 14 tests purs + tests Odoo. | Vue SQL `aite.hotel.kpi.daily` non nécessaire (calcul direct, à reconsidérer au-delà de ~200 chambres). |
| **F07** | Saisons, packages, restrictions, tarifs sociétés/agences | 🟡 Partiel | `aite_hotel_management` | **Tarifs saisonniers** par type de chambre et plage de dates (`aite.hotel.season.price`, priorité hôtel > tous hôtels, prix le plus bas) ; **commissions d'agents** sur la réservation (`agent_id`, taux/montant). | Restrictions (séjour minimum, stop-sell, fermé à l'arrivée), packages pension (PDJ / demi-pension / complète = services auto), tarifs négociés par société/agence. Voir §4. |
| **F08** | Groupes & allotements | ⬜ À faire | `aite_hotel_management` (ou `aite_hotel_groups`) | — | Blocks par type/dates, rooming list importable, dates de release + cron, facture maître. Voir §4. |
| **F09** | Multi-folios & routage des charges | ⬜ À faire | `aite_hotel_management` | Un folio par séjour ; la note de chambre POS sait rattacher au folio ouvert. | Plusieurs folios par réservation (chambre / société / événement), règles de routage, split de facture. À faire **après F08**. Voir §4. |

### Vague 2 — différenciateurs locaux (3-6 mois)

| ID | Fonctionnalité | Statut | Module proposé | Notes |
|---|---|---|---|---|
| F10 | Mobile Money intégré (MTN MoMo, Orange Money via Smobilpay/Maviance) : acompte web, lien de paiement, folio, POS, réconciliation | ⬜ À faire | `aite_momo_payments` | Aujourd'hui : MoMo saisi comme moyen de paiement manuel (folio, POS, ardoises). Passerelle Smobilpay gratuite en CE. |
| F11 | WhatsApp : confirmation, pré-arrivée, facture, relance d'ardoise, avis | ⬜ À faire | `aite_guest_messaging` | EE : WhatsApp natif ; CE : connecteur API Meta. |
| F12 | Pré-check-in en ligne (lien J-2) + check-out express | ⬜ À faire | `aite_online_checkin` | S'appuie sur `aite.guest.registration` (F03) : le client remplit sa fiche depuis le portail. |
| F13 | Channel manager / OTA via connecteur (Channex, WuBook, Beds24) | ⬜ À faire | `aite_channel_connector` | Effort L ; prérequis : F07 (plans tarifaires, restrictions) et F08 (allotements). |
| F14 | Statistiques MINTOUL mensuelles | 🟡 Partiel (fait en avance) | `aite_guest_registry` | Livré : vue « Statistiques d'hébergement » (arrivées, nuitées, résidents / non-résidents, nationalités, motifs). Reste : TO et durée moyenne de séjour, état mensuel imprimable au format officiel, export. |
| F15 | Conformité DGI : FEC, taxation en temps réel, accises/licences par point de vente | ⬜ À faire | `l10n_cm` + `aite_compliance` | Calendrier de la taxation en temps réel (LF 2026, art. L 8 sexies LPF) à suivre. |
| F16 | Objets trouvés + minibar depuis l'app housekeeping | 🟡 Partiel (fait en avance) | `aite_housekeeping` | Livré : **objets trouvés** (`aite.hk.lost.found`, séjour deviné, « Rendu au client »). Reste : minibar (consommation relevée par l'équipière → ligne sur le folio, recharge stock). |
| F17 | Mode dégradé réception (hors connexion) | ⬜ À faire | `aite_offline_desk` | Effort L ; PWA planning + arrivées du jour en cache, saisie différée. |

### Vague 3 — back-office (modèle EISI) & innovation (6-12 mois)

| ID | Fonctionnalité | Statut | Module proposé | Notes |
|---|---|---|---|---|
| F18 | Consommations & énergie (eau, électricité, carburant) par chambre occupée | ⬜ À faire | `aite_utilities` | |
| F19 | Qualité & audits : checklists chambres, HACCP simplifié, audits de standards avec photos | 🟡 Partiel | `aite_quality_audits` | Livré : checklist d'inspection de chambre paramétrable (`aite.hk.checklist.item`). Reste : photos, HACCP, audits de standards. |
| F20 | Incidents & voix du client | ⬜ À faire | `aite_guest_requests` | |
| F21 | Planning des équipes (shifts) | ⬜ À faire | Planning (EE) / module CE | |
| F22 | Upsell pré-arrivée | ⬜ À faire | `aite_online_checkin` | Après F12. |
| F23 | Tarification par règles d'occupation | ⬜ À faire | `aite_revenue` | Après F07. |
| F24 | Assistant IA du gérant + agent WhatsApp | ⬜ À faire | `aite_assistant` | Après F11. |
| F25 | Portail de séjour QR en chambre + bons cadeaux | ⬜ À faire | `aite_guest_portal` | `pos_self_order` (CE) à relier à la chambre. |
| F26 | E-réputation & enquêtes post-séjour | ⬜ À faire | `aite_guest_messaging` | Surveys (CE). |

---

## 4. Reste de la vague 1 — notes de conception

Ordre recommandé : ~~F06~~ (livré) → **F05 → F07 → F08 → F09** (du plus court au plus long ; F09 dépend de F08). Chaque fonctionnalité suit la méthode du §6 : parcours novice joués sur un Odoo réel, audit des menus, captures, puis ajout au cahier de recette.

### F06 — Indicateurs RevPAR / ADR / TO / pace / pickup — ✅ livré le 11/10
- **Choix** : pas de vue SQL `aite.hotel.kpi.daily` ; le fournisseur `aite.hotel.dashboard` calcule à la demande (volumes LAVERANDAH : quelques dizaines de chambres). Le tableau exécutif et le cockpit Direction **relisent** ce fournisseur : aucune formule dupliquée, mêmes chiffres partout.
- **Correction de fond** : la nuitée du folio est une seule ligne datée du jour de confirmation ; le CA hébergement des indicateurs se calcule désormais nuit par nuit depuis les lignes de séjour (`_room_revenue_by_line`), sinon toute période passée — et la comparaison N-1 — était vide.
- **Phrases** : `KPI_HINTS` dans `aite_exec_dashboard` (servies par `get_meta`, reprises par le cockpit).

### F05 — Clôture journalière / night audit (effort M)
- **Où** : Hôtel → Facturation → **Clôture du jour** ; modèle `aite.hotel.night.audit` (date, hôtel, état brouillon/clôturé, lignes de contrôle, totaux).
- **Quoi** : (1) **contrôles** affichés avant clôture, en français courant : réservations attendues non arrivées (→ no-show ou report), départs prévus non partis (→ prolonger ou check-out), folios de départs non soldés, chambres hors service, fiches d'enregistrement incomplètes (F03) ; (2) **nuitées postées** : s'assurer que chaque séjour présent porte sa ligne de la nuit (hébergement + taxe de séjour F04) ; (3) **rapport du jour** PDF : occupation, arrivées/départs, CA hébergement / services / POS note de chambre, encaissements par mode (espèces, MoMo, carte…), taxe de séjour du jour, no-shows, chambres HS ; (4) **verrouillage** : la date d'exploitation avance ; aucune modification de ligne de folio datée d'un jour clôturé sans profil Responsable.
- **Accroche** : le cron existant `_cron_daily_tasks` fait le no-show et le ménage ; la clôture manuelle doit rester possible (le gérant garde la main) avec un cron de rappel « clôture non faite ».

### F07 — Plans tarifaires : restrictions, packages, tarifs négociés (effort M)
- **Existant** : `aite.hotel.season.price` (prix / nuit par type et plage) ; `agent_id` + commission sur la réservation.
- **Restrictions** : sur la saison (ou une nouvelle entité « règle de vente ») : séjour minimum, stop-sell, fermé à l'arrivée / au départ, par type de chambre et plage de dates ; appliquées à la **création de réservation** (message clair : « Séjour minimum 2 nuits du 20 au 31 décembre ») et au moteur web (`aite_website_booking`).
- **Packages (pension)** : sur le type de chambre ou la réservation : Chambre seule / PDJ / Demi-pension / Pension complète → services (`aite.hotel.service`) ajoutés automatiquement au folio par nuit × personne, comme la taxe de séjour (modèle à réutiliser : `_sync_room_lines`).
- **Tarifs négociés** : `aite.hotel.rate.plan` lié à un partenaire société/agence (remise % ou grille par type), sélectionné automatiquement quand le payeur est cette société ; commission d'agence déjà en place.

### F08 — Groupes & allotements (effort M)
- **Modèle** `aite.hotel.group` : nom, hôtel, organisateur (société/agence), dates, **blocks** par type de chambre (quantité réservée, quantité confirmée), **date de release** (les chambres non confirmées retournent à la vente ; cron + alerte J-3), **rooming list** (import xlsx : nom, prénom, type, arrivée, départ → crée les réservations liées), **facture maître** (folio du groupe) vs factures individuelles.
- **Intuitif** : un assistant en 3 écrans (Qui / Combien de chambres et quand / Qui dort où), état d'avancement « 12 chambres bloquées · 7 nommées · release le 15/12 ».

### F09 — Multi-folios & routage des charges (effort M, après F08)
- `aite.hotel.folio` : plusieurs folios par réservation (`folio_ids`, un folio **principal**) avec un **payeur** chacun (client, société, groupe).
- **Règles de routage** sur la réservation : hébergement → folio société ; extras/POS → folio client ; taxe de séjour → suit l'hébergement. La note de chambre (`aite_hotel_pos_link`) route vers le folio « extras ».
- **Split de facture** : assistant « Déplacer ces lignes vers… » ; facture par folio ; facture maître du groupe (F08).

---

## 5. Hors fonctionnalités : livrables produits et documentation

| Livrable | État |
|---|---|
| Plaquette commerciale AITE HOUSE (19 pages, générateur WeasyPrint) + flyer | ✅ (11 emplacements de captures réelles restent à fournir) |
| Guides utilisateur PDF (Note de chambre, Réservation en ligne, Fidélité, Espaces & prestations, Tableau de bord Direction) | ✅ |
| Fiches produit POS Analytics, POS Crédit | ✅ |
| Étude comparative (19 pages) + benchmarks | ✅ |
| Cahier de recette (250 cas, 18 domaines A-R, dont 104 cas du restaurant) + plan de recette (24 pages) | ✅ |
| Restaurant, lot 1 : `docs/INSTALLATION.md` §9 « Restaurant seul », notes de version, 23 captures (`captures/restaurant/`), environnement `dev/setup_env.sh --restaurant` et `dev/run_tests.sh restaurant` | ✅ |
| Kit éditorial (relance chaîne, contenu #1, 5 articles de blog) | ✅ |
| Guides utilisateur des 3 nouveaux modules | ⬜ À produire (captures disponibles dans `captures/`) |

---

### Restaurant Le Messager : carte finale, deux livraisons (14/12/2026)

Le client a envoyé le menu final (PDF, 6 pages) : il fait foi pour la liste et les prix ; l'ancien
fichier Excel précise seulement les tailles du bar et de la sole ; sur décision du client, les 6 produits
présents seulement dans l'Excel (Sardine, Salade au thon, Pizza Trois fromages, Bordeaux blanc, Bleu
label, Bière importée 33 cl) sont repris, notés « à confirmer ».

- **Production** — `aite_resto_messager` 18.0.1.0.0, sur une **base neuve sans données de
  démonstration** : activer ce seul module installe `aite_house_restaurant` et
  `aite_direction_dashboard` (qui tire Stock, Achats, analyse de la caisse et ardoise ; jamais
  `aite_exec_dashboard` ni `aite_demo_data`, qui tirent l'hôtel), puis pose une fois la carte :
  199 produits en 41 familles, FCFA sans taxe, 8 bières 65 cl à 2 000 F, 56 boissons suivies en
  stock en coût moyen sans coût, choix sans supplément, caisse « Restaurant » et salle de 12 tables
  (à ajuster ; **63 tables en 7 blocs, comme sur le dessin du client, depuis 18.0.1.0.2**, 16/12/2026 ; **numérotées 1 à 35 sans 13 depuis 18.0.1.0.4**, 18/12/2026 ; **depuis 18.0.1.0.5, deux salles : « Salle » 58 tables en 6 blocs et « À emporter » 30 tables 300 à 329**, 18/12/2026 ; **depuis 18.0.1.0.6, quatre modes de paiement saisis à la main : Orange Money, Mobile Money, Banque, Espèces**, 18/12/2026). Ni équipe, ni compte, ni stock, ni vente. Registre « posé une fois » : une mise à
  niveau ne modifie rien d'existant et ne crée jamais de caisse (en 18.0.1.0.6, elle ajoute une fois les
  modes Orange Money et Banque, avec leur journal si besoin, et range une fois l'ordre des boutons de paiement). `excludes` +
  `pre_init_hook` : jamais avec l'ancienne carte `aite_resto_carte_messager` (non modifiée).
- **Démonstration** — `aite_resto_messager_demo` 18.0.1.0.0 : la même chose + équipe à codes,
  comptes `caisse` / `manager` / `chef` (mot de passe = identifiant), coûts et stock de départ
  fictifs, 4 achats, 6 journées de caisse, un inventaire : les 4 tableaux de bord ont des chiffres.
  Une seule société reçoit ces données.
- Revue et essai client avant livraison : caisse jamais recréée par une mise à niveau, garde-fou
  aussi en installation simultanée, menu limité aux sociétés de l'utilisateur, nom de société
  jamais en doublon, produit homonyme signalé dans le bilan ; `aite_stock_dashboard` 18.0.1.1.6
  (plats non suivis exclus des ruptures) ; `aite_pos_restaurant` 18.0.1.0.15 (« Personne n'a
  encore de code de caisse… » au lieu de « Code inconnu » sur une base sans équipe).
- Livraison : `AITE_Messager_PRODUCTION_18.0.1.0.0.zip` et
  `AITE_Messager_AVEC_DONNEES_TEST_18.0.1.0.0.zip` (dossiers complets, LISEZMOI) ; points à
  confirmer par le client : `CARTE_FINALE_a_confirmer.md` (20 points, dont les lignes surlignées en
  rouge du menu et le doublon possible « Gambas » / « Grillé de gambas »).

---

## 6. Méthode de développement et de test (à conserver)

1. **Odoo 18 réel** dans l'environnement de développement (Community + PostgreSQL) ; jamais de validation « statique » seule.
2. Pour chaque fonctionnalité : un scénario `tests/<module>/scenario_*.py` joué dans `odoo-bin shell`, écrit **du point de vue d'un utilisateur qui découvre l'écran** (réceptionniste, équipière, gouvernante, gérant) ; `env.cr.rollback()` à la fin ; sortie 1 si un contrôle échoue.
3. Logique pure dans des `@staticmethod` testées sans Odoo (`tests/*/test_*_logic.py`).
4. **Audit des menus** (`dev/audit_menus.py`) : chaque action s'ouvre, chaque état vide a une aide d'au moins 120 caractères, pas d'anglais résiduel.
5. **Installation à froid** sur une base vierge avant livraison.
6. **Captures** Playwright (`tests/shots.py`) pour la documentation ; attendre des sélecteurs, jamais `networkidle`.
7. Ajout des cas au **cahier de recette** (`recette/cas_de_test.py` → `build_xlsx.py` → `build_plan.py`).
8. Règles d'intuitivité : chaque réglage porte une phrase « ce qui va se passer » ; les états vides disent quoi faire ; aucune saisie demandée à la réception pour la conformité ; un bouton = une étape ; s'accrocher aux écrans existants plutôt que créer des menus.

---

## 7. Questions ouvertes / décisions à prendre

| Sujet | Question | Impact |
|---|---|---|
| Fiche de police CM | Format officiel DGSN / MINTOUL à confirmer (la fiche livrée reprend les champs des registres usuels) | F03 — ajustement du PDF |
| Taxe de séjour | Articles CGI exacts, clé de répartition 80/20 commune/État, calendrier de la taxation en temps réel | F04 / F15 — texte légal dans l'onglet |
| Édition Odoo | ✅ Réglé : le socle s'installe sur Community (planning calendrier) ; `aite_hotel_gantt` ajoute le Gantt sur Enterprise | — |
| Plaquette | Mentions légales page Contact : RC/DLA/2022/A/80 · NUI P029416901505B (ancienne brochure) ou RC/DLA/2019/B/1043 · NUI M021912751893C (offre 2025) ? | Documentation commerciale |
| Restaurant (service à table) | Demande d'un client reçue le 12/11, hors des 26 fonctionnalités : périmètre, lots et questions dans `docs/PERIMETRE_FONCTIONNEL_RESTAURANT.md`. **Lot 1 développé** (spécification arbitrée, 6 incréments, 14/11) ; les deux corrections prévues sont faites (ardoise sur commande réglée : AH-01 ; serveur dans les analyses : AH-03). Reste à trancher : les 28 points de `docs/NOTES_DE_VERSION_restaurant_lot1.md` (§10), dont l'écart à Q17, « Tableau » au lieu de « Table » (aussi sans hôtel), la TVA de la carte, l'essai sur Enterprise ; lot 2 ensuite | `aite_pos_restaurant`, `aite_pos_analytics_hr`, `aite_pos_credit`, `aite_pos_analytics` |
| POS LAVERANDAH | Impression du ticket : les 4 informations de diagnostic n'ont pas été reçues (modèle d'imprimante, mode d'impression, navigateur, message d'erreur) | Support client |

---

## 8. Historique

| Date | Événement |
|---|---|
| 2026-08 | Incident « field is undefined » résolu : bundle complet des 12 modules |
| 2026-09 | Paquet `AITE_HOUSE_suite_complete` (12 modules, documentation) ; plaquette 19 pages ; kit éditorial |
| 2026-10-10 | Étude comparative (63 critères, 26 fonctionnalités, 3 vagues) ; cahier de recette 114 cas (domaines A-M) |
| 2026-10-11 | **Vague 1 — livraison 1** : `aite_city_tax`, `aite_guest_registry` 18.0.1.0.0, `aite_housekeeping` 18.0.1.0.1 ; socle 18.0.1.0.3 ; cahier de recette 139 cas ; export développement pour Claude Code |
| 2026-10-11 | Dépôt git unifié (`BigWenceslas/AITE-HOUSE`) : export vague 1 + campagne de tests de septembre ; environnement Odoo 18 reproductible (`dev/`) |
| 2026-10-11 | **F06 livré** : RevPAR, pickup, pace, écarts N-1 (tableau exécutif 18.0.1.1.0, cockpit Direction 18.0.1.1.0) ; correctifs trouvés en campagne : droits admin POS/Crédit, fuseau des créneaux, jeu d'essai ; cahier de recette 146 cas (domaine Q) |
| 2026-11-14 | **Restaurant, lot 1 développé** (incréments 1 à 6) : `aite_pos_restaurant` 18.0.1.0.6, `aite_pos_analytics_hr` 18.0.1.0.0, `aite_pos_credit` 18.0.2.0.6, `aite_pos_analytics` 18.0.2.1.6 ; outillage « restaurant seul » (`dev/setup_env.sh --restaurant`, `dev/run_tests.sh restaurant`, graine `dev/seeds/seed_restaurant.py`) ; cahier de recette 250 cas (domaine R) ; pas encore livré |
| 2026-11-25 | Caisse du restaurant `aite_pos_restaurant` **18.0.1.0.11** : « Addition » sur une table divisée montre et imprime toutes les additions encore ouvertes (un ticket par addition ; sans imprimante, une fenêtre qui les empile) ; recette R105 |
| 2026-11-26 | Carte Le Messager `aite_resto_carte_messager` **18.0.1.3.5** : une fois posée, la carte appartient au client — une mise à niveau (ou le menu « Poser la carte Le Messager ») ne modifie plus aucun produit, famille ni catégorie existante, ne retire rien de la caisse et ne pose que ce que la base n'a jamais reçu ; procédure d'import Excel des produits dans les notes de version du restaurant |
| 2026-11-26 | Caisse du restaurant `aite_pos_restaurant` **18.0.1.0.12** : partager l'addition à parts égales entre les personnes qui paient (« Combien de personnes paient ? », bandeau « Part 1 sur 3 », la dernière part = le reste dû, monnaie à rendre d'une part en espèces, arrondi des espèces respecté, « Partagée en 3 parts égales » sur le ticket) ; recette R106 |
| 2026-11-27 | Caisse du restaurant `aite_pos_restaurant` **18.0.1.0.13** : « Nombre d'exemplaires du bon » par imprimante de préparation (1 à 5, « Exemplaire 1/3 »… ; annulations et notes seules en un exemplaire ; une seule alerte si l'imprimante ne répond pas), un bon par imprimante tout en français, notes de commande fiables (note sur une ligne en partie envoyée sans gonfler l'addition ni le journal des saisies, « Ignorer » ne change rien, « Note au client » sur un plat parti, note générale seule imprimée et absente de l'addition et de l'écran client, « Note retirée ») ; recette R107 à R109 |
| 2026-11-27 | Caisse du restaurant `aite_pos_restaurant` **18.0.1.0.14** : les familles de la carte — imprimante « Autre » (« Prend tout ce qu'aucune autre imprimante ne prend », une par caisse ; annulations et note générale suivent), familles orphelines signalées sur l'imprimante et dans les réglages, dépendance à `pos_epson_printer` (envoi direct aux Epson en Wi-Fi), réglage « Grouper les produits par famille sur l'addition et le ticket » (sous-totaux par famille, pourboire et remise globale hors rubrique ; coché par la carte Le Messager 18.0.1.3.6) ; après relecture : cadre des familles orphelines à jour pendant la saisie, « Autre » limitée au service à table contrôlé et signalée ailleurs, récompenses et menus jamais seuls sur « Autre », conseil du certificat https ; recette R110 à R112 |
| 2026-12-14 | **Restaurant Le Messager, carte finale** : `aite_resto_messager` 18.0.1.0.0 (production, installe tout + les 4 tableaux de bord, 199 produits, aucune donnée fictive) et `aite_resto_messager_demo` 18.0.1.0.0 (données de test) ; `aite_stock_dashboard` 18.0.1.1.6, `aite_pos_restaurant` 18.0.1.0.15 ; deux zips de livraison (voir §5) |
| 2026-12-16 | **Restaurant Le Messager : plan réel de la salle (63 tables en 7 blocs), écrans de cuisine, serveur au plus simple** — `aite_resto_messager` et `aite_resto_messager_demo` **18.0.1.0.2** : une salle, 63 tables placées comme sur le dessin du client (Comptoir 1 à 4, Hall 1 5 à 17, Bridge 18 à 21, Hall 2 22 à 34, VIP 2 100 à 111, VIP 1 200 à 211, À emporter 300 à 304), noms des blocs sur l'image de fond, toutes visibles sans défilement sur tablette en paysage ; une base qui avait la salle de 12 tables passe au plan réel à la mise à niveau sans toucher aux tables modifiées par le client ; sur Odoo Enterprise, les quatre écrans de cuisine Chaud, Pizza, Froid, Bar sont créés avec leurs familles à la pose de la carte (**non essayé sur Enterprise** : essayé avec un module factice, `tests/restaurant/factice_enterprise/`). `aite_pos_restaurant` **18.0.1.0.17** : numéros de table gros, table basse lisible (numéro, durée et pastille sur une ligne), rangée « Salle » masquée avec une seule salle, légende sur une ligne, liste compacte sur petit écran, « Table » / « Ouvrir », « J'envoie » toujours écrit. Notes : `docs/NOTES_DE_VERSION_restaurant_lot1.md` (entrée du 16/12/2026). |
| 2026-12-16 | **Restaurant Le Messager : deux groupes sur une même table, deux additions** (demande du client : « sur une table, deux groupes qui consomment et peuvent avoir deux factures séparées ») — `aite_pos_restaurant` **18.0.1.0.17** (version inchangée, pas encore livrée) : réglage de la caisse « Plusieurs groupes sur une même table » (décoché d'office) ; sur l'écran d'une table, « Actions » → « Nouveau groupe à cette table » ouvre « 12B » (puis « 12C », « 12D » : quatre groupes au plus), avec ses bons (« Table 12B »), son addition et son paiement ; pastille sombre « ×2 » sur le plan ; après le code, fenêtre « Table 12 — quel groupe ? » seulement quand la table a plusieurs groupes ; la table ne se libère que quand tous ses groupes sont payés ; le nom d'une part divisée suit la même règle (« 1B », jamais le numéro d'une autre table). `aite_resto_messager` **18.0.1.0.2** : coche le réglage une fois sur la caisse du Messager, à l'installation comme à la mise à niveau. **Non essayé sur Odoo Enterprise** : ce que l'écran de cuisine affiche pour « 12B » est à vérifier chez le client avant le premier service. Notes : `docs/NOTES_DE_VERSION_restaurant_lot1.md` (entrée « deux groupes sur une même table » du 16/12/2026). |
| 2026-12-16 | **Restaurant Le Messager : la rangée « J'envoie / J'encaisse » ne déborde plus avec une famille au nom long** (constat à l'essai, après la livraison de la 18.0.1.0.17) — `aite_pos_restaurant` **18.0.1.0.18** : sur une tablette de 1 024 pixels, « Sodas & jus en bouteille » sortait du bouton d'envoi, les compteurs passaient sur « J'encaisse » et la rangée dépassait du volet de gauche (422 px pour 400) ; correction de style seulement (`restaurant.scss`, limitée au service à table contrôlé) : les familles à envoyer sont écrites sous le mot « J'envoie », sur toute la largeur du bouton (141 px par nom à 1 024 px au lieu de 46), un nom très long est coupé par des points de suspension, le mot et les compteurs restent entiers, la rangée garde sa hauteur ; hors du mode, rendu d'Odoo inchangé. Tests : `TestToursEnvoiNomLong` (3 tours, fenêtres de 1 024 × 768 et 1 280 × 800). `aite_resto_messager` et `aite_resto_messager_demo` **18.0.1.0.3** : numéro seul, aucun changement de contenu. Mise à niveau : redémarrer Odoo, mettre à niveau `aite_pos_restaurant`, recharger les tablettes. Notes : `docs/NOTES_DE_VERSION_restaurant_lot1.md` (« Corrections après livraison », entrée du 16/12/2026). |
| 2026-12-17 | **Restaurant Le Messager : le plan de salle en plein écran sur la tablette du client** (Lenovo Tab 3 8 Plus, 8 pouces, Chrome sur Android 7, 960 × 600 points : la caisse y affichait la liste des tables au lieu du plan) — `aite_pos_restaurant` **18.0.1.0.19** : en service à table contrôlé, le plan dessiné (tables et noms des blocs) est mis à l'échelle de l'écran sur une tablette, en paysage comme en portrait, sans défilement (échelle 0,755 en plein écran, 0,591 en portrait) ; numéro, durée, « ×2 » et pastille rouge gardent une taille lisible à l'écran (11 points au moins ; durée non écrite sous l'échelle 0,5, avant le plein écran) ; la liste ne reste que sur un téléphone (écran de moins de 480 points de petit côté), et suit sa rotation ; le choix et l'échelle suivent la rotation et le plein écran sans recharger ; plein écran demandé au premier toucher, après l'ouverture de la table touchée (jamais sur un ordinateur à la souris) ; hors du mode, rien ne change. `aite_resto_messager` : textes seulement, version inchangée (18.0.1.0.3). Mise à niveau : redémarrer Odoo, mettre à niveau `aite_pos_restaurant`, recharger les tablettes. Tests (bases neuves, 412 tests avec le nouveau `test_plan_tablette`) : Odoo du client 3 échecs, Odoo récent 4 échecs, les mêmes qu'avant le correctif (aucun nouveau) ; banc de mesure : 14 cas par version, aucun en défaut. **Non essayé sur la vraie tablette** (premier toucher, rotation, bouton retour) ni sur Odoo Enterprise. Notes : `docs/NOTES_DE_VERSION_restaurant_lot1.md` (« Corrections après livraison », entrée du 17/12/2026). |
| 2026-12-18 | **Restaurant Le Messager : plus de table 13** (demande du client : « après 12 c'est 14 jusqu'à 35 ») — `aite_resto_messager` **18.0.1.0.4** : toujours 63 tables aux mêmes places ; Hall 1 de haut en bas 18 17 16 15 14 12 … 5, Bridge 19 20 / 22 21, Hall 2 35 à 23 ; Comptoir, VIP 1, VIP 2, À emporter inchangés ; image des noms des blocs inchangée. Base neuve et reprise depuis 12 tables : posées directement sans 13. Base qui avait le plan 1 à 34 (18.0.1.0.2 ou 18.0.1.0.3, le cas du client : zips « 18.0.1.0.4 » du 17/12) : à la mise à niveau, chaque table 13 à 34 restée à sa place (place et taille ; places assises et forme ignorées) prend le numéro suivant, du plus grand au plus petit (même enregistrement, même place, additions ouvertes, de groupe ou payées toujours dessus) ; une table modifiée par le client garde son numéro ; un numéro cible encore pris met la table et celles de numéro plus petit en attente (jamais de doublon) : la notification dit quel numéro libérer et la pose suivante finit ; la notification ne dit « sans 13 » que quand c'est vrai, et nomme les groupes et parts ouverts. Odoo n'a pas de contrainte d'unicité sur le numéro de table ; une addition pointe la table (pas son numéro) : les bons déjà imprimés, le journal des saisies et annulations et le nom d'un groupe déjà ouvert (« 20B ») gardent l'ancien numéro. Aucun autre module ne change. Tests : sans Odoo 71 (tous passent) ; bases neuves, 416 tests : Odoo du client 3 échecs, Odoo récent 4 échecs, les mêmes qu'avant (aucun nouveau) ; mise à niveau réelle 18.0.1.0.3 → 18.0.1.0.4 sur les deux versions (addition ouverte, groupe et part sur la 20, payée sur la 34) vérifiée en SQL, seconde mise à niveau sans effet ; cas bloqué (34 déplacée) repris après libération du numéro. Livraison : zips **18.0.1.0.5** du 18/12. **Non essayé** sur la base du client ni sur Odoo Enterprise. Notes : `docs/NOTES_DE_VERSION_restaurant_lot1.md` (« Corrections après livraison », entrée du 18/12/2026). |
| 2026-12-18 | **Restaurant Le Messager : une deuxième salle « À emporter » de 30 tables** (demande du client : « une deuxième plan avec au moins 30 table pour les emporter ») — `aite_resto_messager` **18.0.1.0.5** : la caisse a deux salles, un onglet chacune : « Salle » (58 tables en 6 blocs, aux mêmes places ; le bloc « À emporter » et son nom quittent l'image des noms des blocs) et « À emporter » (300 à 329, une place, 5 rangées de 6, tables de 148 × 105 de dessin, même emprise 1 016 × 621 que la salle, donc même échelle à l'écran, sans image). Base neuve : les deux salles directement (88 tables, 88 numéros, aucune 13). Mise à niveau depuis 18.0.1.0.3 ou 18.0.1.0.4 : salle créée une fois et ajoutée à la caisse (une salle « À emporter » du client avec des tables est gardée, rien n'est posé ; vide, elle est reprise) ; les tables 300 à 304 restées à leur place changent de salle (même enregistrement, additions ouvertes, payées et groupe « 302B » toujours dessus) ; 305 à 329 créées ; une table modifiée par le client reste, un numéro déjà pris n'est pas créé (jamais de doublon), la notification dit quoi faire et la pose suivante finit ; l'image n'est remplacée que si c'est encore celle du module ; renumérotation sans 13 faite avant. `aite_pos_restaurant` **18.0.1.0.20** : avec plusieurs salles, la phrase d'état est écrite dans la rangée des onglets (le plan garde la place) ; chaque salle à l'échelle de son dessin, refaite au changement de salle, jamais montrée à l'échelle de l'autre (plan jamais masqué en changeant de salle) ; rangée des onglets plus basse (44 points au lieu de 66, onglets de 36 points) pour garder la taille des tables ; durée écrite selon la hauteur de chaque table à l'écran. Après deux revues : salle « À emporter » archivée ou hors de la caisse jamais reprise, tables réunies laissées jusqu'à l'encaissement, salle du module supprimée par le client jamais recréée, salle aussi posée sur les autres caisses qui partagent « Salle », table 300 archivée signalée, textes de la notification corrigés. `aite_resto_messager_demo` **18.0.1.0.4** (suit). Tests : sans Odoo 84 (tous passent) ; bases neuves, 429 tests : Odoo du client 3 échecs, Odoo récent 4 échecs, les mêmes qu'avant (aucun nouveau) ; mise à niveau réelle depuis 9a9fee2 (18.0.1.0.3) et d7490a9 (18.0.1.0.4) sur les deux versions, additions ouvertes sur 302 et 20, vérifiée en SQL (63 tables gardées, 25 créées, seules 300 à 304 changent de salle), seconde mise à niveau sans effet ; deux essais à pièges (salle archivée, tables réunies, table archivée, deuxième caisse, salle du module supprimée) ; captures 960 × 600 : échelle 0,749 dans les deux salles (0,755 avec une seule salle), plus petite table de « Salle » 5,5 mm de haut, aucun chevauchement. **Non essayé** sur la base du client, la vraie tablette ni Odoo Enterprise. Notes : `docs/NOTES_DE_VERSION_restaurant_lot1.md` (« Corrections après livraison », entrée « deuxième salle » du 18/12/2026). |
| 2026-12-18 | **Restaurant Le Messager : les quatre modes de paiement du client** (réponse du client à Q56 : « Orange money / Mobile money / Banque / Espèce / Voici les différents mode de paiement ») — `aite_resto_messager` **18.0.1.0.6** : la caisse « Restaurant » a quatre modes saisis à la main (ni liaison avec l'opérateur ni terminal), dans cet ordre à l'écran de paiement : Orange Money, Mobile Money, Banque, Espèces (puis « Ardoise client », réservée au manager). Espèces et Mobile Money gardés tels quels (mêmes enregistrements, mêmes journaux). Orange Money sur un journal de banque « Orange Money » à lui (repris s'il existe, créé sinon). Banque sur le journal de banque de la société posé par le plan comptable (les encaissements par carte ou virement s'y rapprochent des relevés du compte bancaire) ; à défaut, un journal « Banque » repris ou créé ; aucun journal existant modifié, un journal créé ne prend jamais le nom d'un journal existant (« Orange Money (2) »). Un mode créé par le client est reconnu par son nom (sans casse ni accents, dans toutes les langues de la base : « Orange money », « OM », « MoMo », « Bank », « Banque Atlantique »…) et repris s'il peut servir tel quel ; sinon il reste hors de la caisse et la notification dit pourquoi ; un mode non reconnu (« Carte bancaire ») reste sur la caisse, nommé dans la notification. Jamais renommé ni supprimé ; rien n'est retiré de la caisse. Ordre écrit une fois dans la séquence des modes (une autre caisse qui partage un mode est nommée) ; ensuite, un mode retiré (reconnu par son id) ou un ordre changé par le client est gardé. Mise à niveau avec la caisse ouverte : Odoo refuse de changer ses modes, donc rien n'est fait, la mise à niveau réussit, la notification dit de fermer la caisse puis de relancer « Poser la carte Le Messager » (ou la mise à niveau), et rien n'est noté avant que ce soit fait. Écran de paiement (premier fichier d'affichage du module) : à partir de 720 points de large, les boutons sur une seule rangée (quatre, cinq avec l'ardoise), moins hauts sous 500 points de haut : « Restant / Monnaie » de nouveau visible à 960 × 430. Après deux revues (logique et comptabilité ; caisse et textes), toutes les remarques corrigées sauf un garde-fou à « Valider » (toucherait la caisse générique ; le guide dit de taper le montant exact). `aite_resto_messager_demo` **18.0.1.0.5** : modes reconnus par leur nom, chaque journée de test a une addition en Orange Money et une en Banque. `aite_pos_restaurant` **18.0.1.0.21** : un test seulement (la caisse générique garde Espèces et Mobile Money). Guide du restaurant : écran de paiement, monnaie, fermeture du soir. Tests : sans Odoo 95 (tous passent) ; bases neuves, 449 tests : Odoo du client 3 échecs, Odoo récent 4 échecs, les mêmes qu'avant (aucun nouveau) ; démonstration : 12 tests, aucun échec, sur les deux. Mise à niveau réelle depuis 639b1f6 (18.0.1.0.5) sur les deux versions, caisse ouverte avec une addition en Espèces et une en Mobile Money : deux mises à niveau caisse ouverte sans changement et notification, fermeture (contrôle avec les modes d'avant), mise à niveau qui ajoute Orange Money et Banque, suivante sans effet, vérifiée en SQL (paiements passés identiques). Ventes à l'écran (960 × 600) dans les quatre modes, contrôle de fermeture : chaque mode à son montant ; paiements comptables dans les journaux « Orange Money » et « Banque » vérifiés par les tests. **Non essayé** sur la base du client, la vraie tablette ni Odoo Enterprise. Notes : `docs/NOTES_DE_VERSION_restaurant_lot1.md` (« Corrections après livraison », entrée « quatre modes de paiement » du 18/12/2026). |
