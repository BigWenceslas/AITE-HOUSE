# Proposition — Digitaliser une mairie camerounaise avec Odoo 18

*AITE Consulting — proposition au 14/12/2026, mise à jour le 15/12/2026 après vérification des
textes officiels. Commune cliente non encore nommée.
Fondée sur l'étude `ETUDE_FONCTIONNEMENT_MAIRIE_CAMEROUN.md` ; références [n] dans `SOURCES.md`.*

> **Conventions.**
>
> - **Briques** : **C** = Odoo 18 Community (licence LGPL, gratuite) ; **E** = Odoo Enterprise
>   (abonnement par utilisateur) ; **OCA** = module de l'Odoo Community Association, branche 18.0 ;
>   **AITE** = module spécifique `aite_mairie_*`.
> - **Faits Odoo et OCA** : lus dans le code, la documentation 18.0 ou les manifestes OCA (niveau
>   « texte lu »). **Faits juridiques camerounais** : vérifiés le 15/12/2026 sur les textes
>   officiels pour la plupart (niveau « texte lu », article cité) ; les autres restent « source
>   secondaire » ou « à confirmer » (voir l'avertissement de l'étude et le § 18).
> - **Ajustements du 15/12/2026** : la lecture des textes a modifié plusieurs recommandations
>   (compteurs de tutelle, régie, urbanisme, état civil, données personnelles, contrôleur
>   financier, indemnités de session, recrutement, paie). Les principaux sont signalés par « *(ajusté le
>   15/12/2026)* ».
> - **Charges** en jours-homme (j-h). Ce sont toutes des **estimations à affiner** après le lot 0.
>   Ce document ne contient **aucun prix**.

---

## Sommaire

1. Synthèse pour le décideur
2. Principes
3. Ce qu'Odoo fera, ce qu'il ne fera pas
4. Architecture cible
5. Rôles et séparation des fonctions
6. Processus → applications Odoo
7. Modules spécifiques `aite_mairie_*`
8. Lots et feuille de route
9. Estimation des charges
10. Hébergement
11. Édition et licences
12. Paiement mobile
13. Portail citoyen
14. Conduite du changement et formation
15. Risques et parades
16. Prérequis
17. Questions à poser au client avant chiffrage
18. Paramètres légaux livrés et niveau de preuve
19. Annexe — preuves Odoo et OCA

---

## 1. Synthèse pour le décideur

**Le besoin.** La commune perd des recettes en régie, ne maîtrise pas ses délais (courrier, tutelle,
permis), produit ses comptes en retard et pilote sans chiffres fiables (étude, section 13).

**Ce que nous proposons.** Odoo 18 devient l'**outil de gestion interne de la commune** : guichet et suivi des
demandes, régies de recettes, courrier et parapheur, actes et transmissions à la tutelle, conseil
municipal, urbanisme, suivi de la fiscalité locale, comptabilité administrative du maire
ordonnateur, personnel, tableaux de bord.

**Ce que nous ne ferons pas.** Odoo ne tiendra **ni** le registre d'état civil (BUNEC, SIGEC)
[14, 22], **ni** l'émission des impôts locaux (DGI depuis la loi n° 2024/020) [13], **ni**
la passation des marchés (COLEPS) [21]. Il ne remplacera pas d'office l'outil du receveur
municipal [9], et il ne signera aucun acte à la place du maire.

**Le premier lot apporte de la valeur en quatre mois.** Six modules :

1. le socle et la sécurité ;
2. le courrier et le parapheur ;
3. les actes municipaux, avec le registre des transmissions au préfet (compteurs selon le type
   d'acte : délibération exécutoire 15 jours après réception, approbation « réputée acquise » à
   30 jours pour les actes soumis à approbation préalable, budget « réputé adopté » à 15 jours) ;
4. le catalogue des démarches et le suivi des demandes (portail et SMS) ;
5. une **régie pilote sur un marché** : point de vente utilisable hors ligne, quittance
   vérifiable par QR code, arrêté de caisse, versement au receveur ;
6. le tableau de bord du maire.

**Socle technique.** Odoo Community et modules OCA : aucune licence par utilisateur. Enterprise
ne se discute que pour la paie (et la GED si OCA `dms` déçoit). Hébergement retenu : **un serveur au
Cameroun**. **Version** : le support standard d'Odoo 18 s'arrête en septembre 2027 (prévu) [272] ;
le choix de la version (18 ou plus récente) et le plan de migration sont tranchés au lot 0 (R19).

**Charges (estimations à affiner).**

| Périmètre | Charge |
|---|---|
| Premier palier utile (lots 0 et 1) | 125 à 185 j-h |
| Feuille de route complète (lots 0 à 6 et transverse) | 500 à 840 j-h |
| Option « receveur dans Odoo » (mode A) | 30 à 50 j-h de plus |

**Calendrier.** Le scrutin municipal a lieu le 07/02/2027 et le mandat prorogé s'achève le
28/02/2027 [24, 25, 280]. D'où le calendrier suivant :

| Période | Étape |
|---|---|
| 01 – 02/2027 | Cadrage (lot 0), sans mise en service |
| 03/2027 | Présentation au nouvel exécutif |
| 04 – 05/2027 | Pilote |
| 06 – 07/2027 | Généralisation du lot 1 |

**Conditions bloquantes.**

- Avant toute mise en production : les traitements de données personnelles du lot inscrits au
  registre des traitements et **autorisés** par l'Autorité de protection (loi n° 2024/017, art. 19
  al. 1 et 29) ; tout hébergement hors du Cameroun autorisé au titre de l'art. 32 [212, 214, 300].
  *(ajusté le 15/12/2026 : la loi ne connaît pas de simple déclaration)*
- Avant la régie : une délibération tarifaire et l'accord du receveur.
- Avant l'état civil : l'autorisation de l'Autorité de protection des données et un échange avec
  le BUNEC.
- Avant le module budgétaire : les textes de la nomenclature budgétaire.
- Avant la paie : les barèmes lus dans le Code général des impôts 2026 et le décret CNPS
  n° 2016/072, recontrôlés sur un bulletin réel et sur la loi de finances de l'année [281].

---

## 2. Principes

Chaque principe découle d'une contrainte de l'étude. Aucun ne se négocie au paramétrage.

| # | Principe | Fondement | Traduction dans Odoo |
|---|---|---|---|
| P1 | **Ne pas informatiser contre la loi.** Une pièce préparée par Odoo n'est jamais un acte légal. Aucun acte d'état civil, aucun NIPU, aucune signature d'acte dans Odoo | Les actes n'existent que dans les registres tenus par les officiers d'état civil ou dans le fichier national tenu par le BUNEC (loi n° 2024/016, art. 30 et 77) ; rectification seulement par jugement (art. 58) [14, 22, 105] | Gabarit commun « acte préparé » : bandeau permanent ; un acte ne passe à l'état « signé » que si le scan de l'original est joint |
| P2 | **Aucun impôt local émis ni recouvré par la commune** | Loi n° 2024/020, art. C 4 (émission et recouvrement par l'administration fiscale) ; arrêté conjoint du 15/05/2026 [10, 13, 97] | Suivi de l'USFL seulement ; un tarif marqué « DGI : interdit » ne peut produire ni vente ni titre |
| P3 | **Séparation de l'ordonnateur et du comptable**, verrouillée dans le code | RGCP [9] | Groupes d'utilisateurs incompatibles, contrôlés à l'enregistrement ; le receveur garde son outil par défaut (mode B) |
| P4 | **Fonds publics sur le compte du receveur**, Trésor Pay comme cible | Arrêté n° 080/CAB/PM du 28/05/2025, art. 1er al. 2, 3 al. 2 et 5, et loi n° 2018/012, art. 2 : Trésor Pay est la « plateforme unique » des autres entités publiques, CTD comprises (texte lu ; les CTD ne sont pas nommées) ; modalités pratiques à obtenir du Trésor [20, 68] | Référence de paiement mobile tracée et rapprochée ; aucun compte marchand au nom du maire ; aucune plateforme de paiement propre : toute plateforme existante doit être interconnectée à Trésor Pay, sous peine de fermeture *(ajusté le 15/12/2026)* |
| P5 | **Pas de passation hors COLEPS** | Arrêté n° 0333/A/MINMAP/CAB du 27/12/2024 (cité par le MINMAP) : obligatoire dès 2025 pour les communautés urbaines et les communes d'arrondissement des chefs-lieux de région, en 2027 pour les autres communes ; décret n° 2018/0002/PM, art. 1 et 34 (texte lu) [21, 291, 292] | Odoo prépare (plan de passation) et suit l'exécution (contrats, cautions, décomptes) ; référence COLEPS obligatoire. Pour une commune ordinaire, l'obligation joue à partir de 2027, soit dès le début du projet : le principe ne change pas |
| P6 | **Signature manuscrite, original papier conservé, dépôt au préfet contre accusé de réception** | CGCTD, art. 74 al. 1 à 3 : la transmission électronique est admise « dans les conditions fixées par la législation et la réglementation en vigueur », conditions encore à identifier [1, 7] ; loi n° 2024/001 sur les archives [189, 293] ; aucun texte lu ne donne valeur à une signature électronique d'acte communal (étude, § 11) ; Odoo Sign n'a aucune page de légalité pour le Cameroun [216] | Parapheur pour les **visas** ; scan de l'original signé ; registre des transmissions prêt pour un envoi électronique tracé, doublé du dépôt contre accusé de réception tant que les conditions réglementaires ne sont pas identifiées *(ajusté le 15/12/2026)* |
| P7 | **Toute valeur légale est un paramètre** (délai, taux, seuil) | Cadre instable : réforme fiscale, statut du personnel, redécoupage [11, 197] | Table de paramètres : valeur, texte, article, **niveau de preuve**, date de vérification ; le client les modifie sans code |
| P8 | **Délais légaux comptés et visibles** | Délais de tutelle, d'urbanisme, d'état civil [1, 7, 14, 17, 18, 113] | Compteur commun (jours calendaires, francs ou ouvrables ; jours fériés) ; issue « réputée acquise » calculée automatiquement |
| P9 | **Données personnelles protégées dès la conception** | Loi n° 2024/017 du 23/12/2024 : délai de mise en conformité de 18 mois échu le 23/06/2026 (art. 73) ; tout traitement soumis à autorisation (art. 19) ; registre des traitements (art. 29), notification des violations (art. 22), évaluation d'impact (art. 33) [212, 214, 300] | Registre des traitements, droits par rôle, journal des modifications, durées de conservation, registre des incidents ; aucun module (pas seulement les modules sensibles) ne passe en production sans numéro d'autorisation *(ajusté le 15/12/2026)* |
| P10 | **Identifiants nationaux prévus, jamais attribués** | État civil, DGI, COLEPS, Trésor Pay | Champs pour le numéro d'acte national, le NIU fiscal, la référence COLEPS, la référence Trésor Pay, le numéro CNPS |
| P11 | **Hors ligne là où c'est vital** | 68,5 % des CTD sans réseau informatique structuré [227] | Point de vente utilisable hors ligne pour la collecte [246] ; application web installable [247] ; procédure papier de secours numérotée |
| P12 | **Le système appartient à la commune, pas au maire** | Scrutin du 07/02/2027 [25] | Comptes nominatifs, rôles réattribuables, mandats d'élus datés, nom de domaine et contrats au nom de la commune |
| P13 | **Utilisable par un agent qui n'a jamais vu Odoo** | Méthode AITE | Une phrase « ce qui va se passer » sur chaque réglage ; aide sur chaque écran vide ; un bouton = une étape (« J'encaisse », « Je transmets au receveur », « C'est signé ») ; dates JJ/MM/AAAA ; montants en FCFA |

---

## 3. Ce qu'Odoo fera, ce qu'il ne fera pas

| Domaine | Odoo fait | Odoo ne fait pas | Acteur de référence |
|---|---|---|---|
| État civil | Pré-déclarations, dossiers de mariage (publication, oppositions), demandes de copies, suivi des registres, journal anti-fraude, statistiques | Tenir le registre, attribuer le NIPU (loi n° 2024/016, art. 81), produire un acte valable, rectifier | BUNEC (SIGEC, SANEC), juge [22, 112] |
| Impôts locaux | Fichier des contribuables de l'USFL, transmission à la DGI, suivi des avis et des reversements, rapport mensuel | Émettre ou recouvrer un impôt local | DGI (CFLP) [13, 75] |
| Redevances transitoires | Régie, quittances, versements au receveur | Encaisser au-delà de la période transitoire | Commune, puis DGI [12, 97] |
| Comptabilité | Comptabilité administrative de l'ordonnateur : budget, engagement, liquidation, mandat, titre, bordereaux, compte administratif | Tenir la comptabilité du receveur sans son accord | Receveur municipal, comptable public [9] |
| Marchés | Plan de passation, suivi des contrats, cautions, décomptes, réceptions | Publier, ouvrir, attribuer | COLEPS, commissions [21, 183] |
| Actes | Préparation, visas, numérotation, registre, transmission, compteurs | Signer à la place du maire | Maire, préfet [7] |
| Paiement | Référence tracée, rapprochement, import de relevés | Encaisser sur un compte du maire | Receveur, Trésor Pay [20] |

---

## 4. Architecture cible

### 4.1 Applications et flux

```mermaid
flowchart LR
  subgraph USAGERS["Usagers et partenaires"]
    U1["Habitant / commerçant"]
    U2["Maternités"]
    U3["Conseillers municipaux"]
  end
  subgraph CANAUX["Canaux"]
    W["Site web + portail"]
    S["SMS / WhatsApp"]
    G["Guichet de la mairie"]
    T["Collecteur au marché<br/>point de vente hors ligne"]
  end
  subgraph ODOO["Odoo 18 Community + OCA — serveur au Cameroun"]
    BASE["aite_mairie_base<br/>rôles, paramètres légaux, tarifs votés,<br/>délais, numérotation, données personnelles"]
    GOUV["courrier · actes et tutelle · conseil · archives"]
    SERV["guichet · régie · domaine · urbanisme · état civil"]
    FIN["fiscalité USFL · budget · exécution · marchés"]
    RH["rh · paie"]
    TB["tableau de bord"]
    IF["interfaces<br/>fichiers puis API"]
  end
  subgraph ETAT["Acteurs et plateformes de l'État (hors Odoo)"]
    REC["Receveur municipal"]
    TP["Trésor Pay"]
    BUNEC["BUNEC — SIGEC"]
    DGI["DGI — CFLP"]
    COLEPS["COLEPS"]
    PREF["Préfet"]
    CNPS["CNPS / DGI"]
  end
  U1 --> W & G
  U1 -- paie --> T
  U2 & U3 --> W
  W & G & T --> SERV
  S <--> SERV
  GOUV -- bordereau + accusé de réception scanné --> PREF
  SERV -- versements de régie --> REC
  FIN -- mandats, titres, bordereaux --> REC
  REC -- prise en charge ou rejet --> FIN
  TP -- relevés --> IF --> FIN
  FIN -- fichier des contribuables --> DGI
  DGI -- avis, reversements --> FIN
  SERV -- pré-déclarations --> BUNEC
  FIN -- référence COLEPS --> COLEPS
  RH -- états pré-remplis --> CNPS
  BASE --- GOUV & SERV & FIN & RH
  GOUV & SERV & FIN & RH --> TB
```

### 4.2 Circuit de la régie (lot 1)

```mermaid
sequenceDiagram
  participant U as Commerçant
  participant C as Collecteur (point de vente, hors ligne possible)
  participant R as Régisseur
  participant RM as Receveur municipal
  participant M as Maire / SG
  U->>C: paie (espèces ou référence MTN MoMo / Orange Money)
  C->>U: quittance : référence de ticket + QR de vérification
  C-->>R: synchronisation au retour du réseau
  R->>R: arrêté de caisse (théorique, compté, écart), numéro de registre annuel
  R->>RM: bordereau de versement + fonds
  RM->>R: « Versement reçu » ou observation
  R->>M: écart attendu / encaissé par marché, collecteur et jour
```

**Numérotation des quittances.** Hors ligne, le navigateur ne peut pas obtenir de numéro du
serveur. Chaque quittance porte donc deux numéros :

- une **référence de ticket** produite sur le téléphone (session, collecteur, rang), unique même
  hors ligne, imprimée avec le QR de vérification ;
- un **numéro de registre annuel**, attribué par le serveur à la synchronisation.

Le dispositif sera validé en maquette au lot 1.

**Comptabilité du point de vente.** Le point de vente d'Odoo installe la comptabilité ; pour une
société camerounaise, le plan SYSCOHADA des entreprises s'installe d'office [200]. Au lot 1, ces
écritures ne sont qu'une **comptabilité technique de régie**. Elles sont passées dans un journal
dédié et inaltérable [248], dont les menus sont réservés à l'administrateur. La pièce qui fait foi
est le **bordereau de versement visé par le receveur**. Un bandeau le rappelle sur les écrans de
régie.

### 4.3 Chaîne de la dépense et de la recette en mode B (lot 4)

```
Dépense : besoin → ENGAGEMENT (contrôle de crédit bloquant ; visas SG → maire → contrôleur financier)
→ SERVICE FAIT → LIQUIDATION → MANDAT (n° annuel) → BORDEREAU d'émission
→ [receveur, hors Odoo] prise en charge ou rejet motivé → retour saisi ou importé → PAYÉ

Recette : TARIF voté → TITRE (n° annuel, référence de paiement unique) → BORDEREAU
→ [receveur] prise en charge → recouvrement (régie ou Trésor Pay) → rapprochement → reste à recouvrer
```

**Mode B (par défaut).** Odoo tient la comptabilité administrative de l'ordonnateur. Il produit
les bordereaux et les fichiers. Le receveur valide les versements de régie et renvoie la prise en
charge.

**Mode A (option `aite_mairie_compta_ctd`).** Le receveur tient sa comptabilité dans Odoo, sur un
plan comptable des CTD. Cette option exige l'accord écrit du receveur et du Trésor : le receveur,
comptable public principal nommé par les ministres chargés des CTD et des Finances (CGCTD,
art. 439 ; RGCP, art. 5), est personnellement et pécuniairement responsable [1, 9, 70].

### 4.4 Couches

1. **Socle** (`aite_mairie_base`) : installé partout, sans dépendance comptable.
2. **Modules métier** : chacun s'installe seul sur le socle. Une commune peut démarrer par le
   courrier et la régie sans la comptabilité budgétaire.
3. **Pilotage** (`aite_mairie_tableau_bord`) : il affiche une tuile par module installé.
4. **Interfaces** (`aite_mairie_interfaces`) : échanges par fichiers d'abord, par API ensuite
   (OCA `endpoint`, `webservice`) [249].

---

## 5. Rôles et séparation des fonctions

Chaque rôle est un groupe d'utilisateurs Odoo. Les incompatibilités sont contrôlées à
l'enregistrement de l'utilisateur. Après le scrutin, les rôles se réattribuent avec OCA
`base_user_role` [250].

| Rôle | Qui | Incompatible avec |
|---|---|---|
| Agent | Tout agent | — |
| Guichet | Accueil, guichet unique, certifications | — |
| Courrier | Bureau d'ordre | — |
| SG | Secrétaire général, porteur administratif | Receveur |
| Exécutif | Maire, adjoints (ordonnateur, officiers d'état civil) | Receveur, contrôleur financier |
| Finances | Service financier de l'ordonnateur | Receveur, contrôleur financier |
| Contrôleur financier | Visa des engagements (MINFI) | Exécutif, finances ; receveur, sauf là où le comptable fait office de contrôleur financier : « Lorsqu'une collectivité territoriale ne dispose pas de contrôleur financier, cette fonction est assurée par le comptable public » (CGCTD, art. 439 al. 7 ; RGCP, art. 5 al. 6 pour les communes autres que les communautés urbaines et communes d'arrondissement). Le cumul receveur et contrôleur financier est alors un paramètre de la commune *(ajusté le 15/12/2026)* [1, 9, 71] |
| Receveur | Receveur et fondés de pouvoir : validation des versements, retour de prise en charge, lecture | Exécutif, finances, SG, régisseur |
| Régisseur, collecteur | Régisseur titulaire, agents de collecte | Receveur |
| État civil | Secrétaires et officiers d'état civil | — |
| Urbanisme | Instructeurs, contrôleurs de terrain | — |
| USFL | Unité de suivi de la fiscalité locale | — |
| Domaine et marchés | Patrimoine, baux, commande publique | — |
| RH, paie | Service du personnel | Receveur |
| Référent données personnelles | Registre des traitements, demandes de droits | — |
| Auditeur | Tutelle, Chambre des comptes, audit : **lecture seule tracée** | Tout rôle d'écriture |
| Conseiller | Conseillers municipaux, par le portail : convocations, dossiers de séance | — |
| Administrateur fonctionnel | Utilisateurs, droits, tarifs, numérotations | — |

---

## 6. Processus → applications Odoo

**Nature du travail** :

- **Standard** : fonction d'Odoo Community utilisée telle quelle ;
- **Paramétrage** : configuration sans code ;
- **OCA** : module communautaire ;
- **Spécifique** : développement AITE.

### 6.1 Gouvernance et administration

| Processus | Application Odoo | Nature | Module AITE | Lot |
|---|---|---|---|---|
| Courrier arrivée et départ, imputation par le SG, délais de réponse | Discussion (`mail`), pièces jointes ; validation par niveaux `base_tier_validation` [251] | Standard + OCA + Spécifique | `aite_mairie_courrier` | 1 |
| Parapheur : visas successifs, délégation, signature manuscrite finale | `base_tier_validation` ; Approbations et Sign (E) non retenus [252] | OCA + Spécifique | `aite_mairie_courrier` | 1 |
| Arrêtés municipaux numérotés, délégations de signature | Séquences à plages annuelles [248] | Standard + Spécifique | `aite_mairie_actes` | 1 |
| Registre des délibérations (copie numérique ; le registre coté reste l'original) | idem | Spécifique | `aite_mairie_actes` | 1 |
| Transmission à la tutelle : bordereau, accusé de réception scanné, compteurs selon le type d'acte (délibération exécutoire 15 jours après réception, art. 74 al. 4 ; approbation tacite à 30 jours pour les actes de l'art. 76 ; budget transmis sous 7 jours et réputé adopté à 15 jours, art. 425-426 ; décisions de police et de gestion quotidienne transmises sous 15 jours, art. 75) *(ajusté le 15/12/2026)* [1, 7] | Automatisations à échéance (`base_automation`) [248] | Standard + Spécifique | `aite_mairie_actes` | 1 |
| Séances du conseil : convocations en jours francs, ordre du jour, présences, quorum (deux tiers ; moitié en 2e convocation), votes, PV, affichage du compte rendu sous 8 jours, publication ; sessions de 7 jours au plus, sans visioconférence (art. 170, 171, 174, 180) [1, 6, 28] | Calendrier, SMS, site web, portail | Standard + Spécifique | `aite_mairie_conseil` | 2 |
| Indemnités de session (présences × montant fixé « par voie réglementaire », CGCTD, art. 125, et non voté par le conseil) *(ajusté le 15/12/2026)* | — | Spécifique | `aite_mairie_conseil`, puis engagement au lot 4 | 2 / 4 |
| Publication des délibérations, du budget, du compte administratif, des marchés attribués (CGCTD, art. 40 al. 3 : publication sur le site de la collectivité) [1, 53] | Publication sur le site | Standard + Paramétrage | `conseil`, `budget` | 2 / 4 |
| GED, plan de classement, durées de conservation, versements, prêts [189] | OCA `dms` (Beta) [253] | OCA + Spécifique | `aite_mairie_archives` | 3 |
| Registre des contrôles et recommandations (Chambre des comptes, CONSUPE, CONAC, ARMP) | Activités planifiées | Standard + Spécifique | `aite_mairie_actes` | 4 |
| Piste d'audit, contrôle interne | Groupes ; OCA `auditlog` [254] | Paramétrage + OCA | `aite_mairie_base` | 1 |

### 6.2 Services aux usagers et domaine

| Processus | Application Odoo | Nature | Module AITE | Lot |
|---|---|---|---|---|
| Catalogue des démarches : pièces, délai, tarif voté, base légale | Site web | Standard + Spécifique | `aite_mairie_guichet` | 1 |
| Dépôt et suivi des demandes, numéro unique, SMS à chaque étape | Portail, SMS par crédits IAP [255] (acheminement vers les opérateurs camerounais **à confirmer**) | Standard + Spécifique | `aite_mairie_guichet` | 1 |
| Copies certifiées, légalisations, certificats (domicile, résidence, vie) : registre numéroté et quittance du droit de timbre local de 500 F (loi n° 2024/020, art. C 89) ; l'acte reste sur papier [163, 166, 281] | Point de vente ou encaissement au guichet | Standard + Spécifique | `aite_mairie_guichet` (+ `regie`) | 1 |
| Plaintes, doléances, demandes d'accès aux documents | Portail (un type de demande) | Spécifique | `aite_mairie_guichet` | 1 |
| Rendez-vous (état civil, mariages, urbanisme) | Calendrier ; moteur de créneaux repris d'`aite_slot_booking` après découplage [256] | Standard + Spécifique | `aite_mairie_guichet` | 2 |
| Régies des redevances encore collectées par la commune à titre transitoire, dans la liste limitative de l'art. C 91 : loyers des espaces aménagés des marchés, parkings et gares routières, abattoir, fourrière ; les droits de place ne sont plus une redevance communale et les droits sur permis sont recouvrés par l'administration fiscale *(ajusté le 15/12/2026)* [12, 97, 283] | Point de vente hors ligne [246] ; QR du ticket de caisse : le point de vente imprime nativement un QR vers le portail (prévu pour la facturation en libre-service), à rediriger vers la page de vérification par un développement spécifique [273] | Standard + OCA + Spécifique | `aite_mairie_regie` | 1 |
| Patrimoine, emplacements, baux (contrat obligatoire, sous-location interdite, loi n° 2024/020, art. C 99), avis de loyer selon la grille légale de superficie (art. C 100), impayés, mise en demeure de 15 jours puis scellés, cimetières [1, 96, 97] | Maintenance (C) ; OCA `account_asset_management` au lot 4 | Standard + OCA + Spécifique | `aite_mairie_domaine` | 2 |
| Instruction des cinq actes d'urbanisme : affichage, avis de l'État (facultatif pour le certificat d'urbanisme, sous 72 h), commission d'examen du permis de construire, visite, délais de 15 et 45 jours, accord tacite, contrôle de la quittance des droits payés à l'administration fiscale avant délivrance (art. C 106), registre [17, 18, 97] | Automatisations ; carte OCA `web_view_leaflet_map` (sans PostGIS) [258] | Standard + OCA + Spécifique | `aite_mairie_urbanisme` | 2 |
| Contrôle des constructions : PV sur mobile (photo, GPS), mises en demeure, suites | Navigateur mobile | Spécifique | `aite_mairie_urbanisme` | 2 |
| Hygiène et salubrité : répertoire, inspections, PV (aucun barème national d'amendes ; amendes fixées par arrêté du maire pour les empiètements, décret n° 2008/0740/PM, art. 19) [174, 290] | — | Spécifique | `aite_mairie_urbanisme` | 6 |
| Participation citoyenne, budget participatif [40] | Sondages (`survey`), site web | Standard + Paramétrage | `aite_mairie_guichet` | 6 |

### 6.3 État civil : un outil de gestion interne, jamais un registre

| Processus | Application Odoo | Nature | Lot |
|---|---|---|---|
| Pré-déclaration de naissance ou de décès ; contrôle des délais (90 jours ; 30 jours pour une formation sanitaire ou un établissement) ; de 90 jours à 12 mois : orientation vers la réquisition du procureur ou du sous-préfet ; au-delà de 12 mois : jugement déclaratif (loi n° 2024/016, art. 10-13, 21-22) *(ajusté le 15/12/2026)* [14, 113, 125] | Formulaire web, portail | Spécifique | 3 |
| Dossier de mariage : pièces, déclaration d'intention (au moins 30 jours avant), publication (30 jours), oppositions (transmises au président du tribunal de première instance), dispense ; **date de célébration impossible avant la fin des 30 jours** ; transcription du mariage coutumier (30 jours) (loi n° 2024/016, art. 16-20, 42-46, 49-50) [14, 108, 134] | Calendrier | Spécifique | 3 |
| Demandes de copies : recherche, statut, retrait, droits (droit de timbre local, loi n° 2024/020, art. C 89 ; gratuité de l'original et de la copie initiale, loi n° 2024/016, art. 5) [14, 281] | Portail, régie | Spécifique | 3 |
| Index des actes anciens (sans valeur probante, aligné sur SANEC), mentions marginales, jugements à transcrire | OCA `dms`, activités | OCA + Spécifique | 3 |
| Stock et cycle de vie des registres : dotation, clôture au 31/12, transmission au procureur au plus tard le 31/01, répartition des trois exemplaires (loi n° 2024/016, art. 72), accusés de réception [14, 110, 121] | — | Spécifique | 3 (peut démarrer au lot 2 : aucune donnée personnelle) |
| Journal anti-fraude des délivrances, trous de numérotation, demandes d'authentification ; statistiques [241, 242] | OCA `auditlog` ; QR natif des rapports (`/report/barcode`) [273] ; tableaux | OCA + Spécifique | 3 |
| Relances aux parents et aux maternités avant le 90e jour | SMS | Standard + Spécifique | 3 |

Module : `aite_mairie_etat_civil`. Il n'entre en production qu'après l'autorisation de l'Autorité
de protection et un échange avec le BUNEC.

### 6.4 Finances, fiscalité, commande publique

| Processus | Application Odoo | Nature | Module AITE | Lot |
|---|---|---|---|---|
| Fichier des contribuables de l'USFL, recensement géolocalisé, transmission à la DGI au plus tard le 31/01 (circulaire FILOC, pt 10), avis, **rapport mensuel** [13, 75, 282] | Contacts, géolocalisation ; carte OCA | Standard + OCA + Spécifique | `aite_mairie_fiscalite` | 2 |
| Transferts attendus et reçus : CAC (28 % retenus à la base, 42 % par péréquation du FEICOM), IGS (CAMPOST), TDL, timbre automobile, DGD [76, 93, 97] | Saisie ou import de relevés | Spécifique | `aite_mairie_fiscalite` | 2 |
| Calendrier budgétaire : CDMT, DOB, vote, transmission, approbation (arrêté n° 00031 ; CGCTD, art. 374, 422, 425-426) [1, 82, 83, 276] | Activités, automatisations | Standard + Spécifique | `aite_mairie_budget` | 4 |
| Budget-programme : nomenclature (texte à obtenir), programmes, actions, activités, ratios légaux 40/60/35 (CGCTD, art. 417), modifications votées et approuvées, virements par arrêté dans la limite de 2 % (art. 413), lien avec le PCD [1, 73, 84] | Plans analytiques obligatoires [248] ; OCA `date_range` | Standard + OCA + Spécifique | `aite_mairie_budget` | 4 |
| Engagement bloquant, visa du contrôleur financier, service fait, liquidation, mandat, bordereau, rejet [9, 71] | Achats (C) ; `base_tier_validation` | Standard + OCA + Spécifique | `aite_mairie_execution` | 4 |
| Titres de recette, prise en charge, restes à recouvrer ; référence de paiement unique [55] | Comptabilité (C), en mode A seulement | Spécifique | `aite_mairie_execution` | 4 |
| Compte administratif, situations d'exécution, ratios, concordance avec le compte de gestion | OCA `report_xlsx` [257], `mis_builder` [259] | OCA + Spécifique | `aite_mairie_execution` | 4 |
| Plan de passation, contrats (référence COLEPS), cautions, décomptes, réceptions [181] | Achats, appels d'offres (C) | Standard + Spécifique | `aite_mairie_marches` | 4 |
| Comptabilité du receveur en droits constatés, plan comptable des CTD [60] | Comptabilité (C) ; OCA `account_financial_report`, `account_reconcile_oca` | Standard + OCA + Spécifique | `aite_mairie_compta_ctd` (**option mode A**) | option |
| Patrimoine en immobilisations, inventaire cosigné [72] | OCA `account_asset_management` | OCA + Paramétrage | `aite_mairie_domaine` | 4 |

Écartés comme cœur budgétaire :

- **Budget Enterprise** : il ne bloque pas un engagement qui dépasse le crédit ; la ligne du bon de
  commande est seulement surlignée en rouge, et l'« engagé » ne compte que les bons de commande
  confirmés [260].
- **OCA `account_budget_oca`** : il n'a pas de notion d'engagement (montants prévu, réalisé et
  théorique seulement) [261].

Budget Enterprise sait réviser un budget (« Revise » crée une nouvelle version et marque l'original
« Revised ») [260], mais aucun des deux ne gère le cycle voté → transmis → approuvé par la tutelle,
ni les autorisations spéciales et décisions modificatives.

### 6.5 Personnel

| Processus | Application Odoo | Nature | Module AITE | Lot |
|---|---|---|---|---|
| Dossier agent (Code du travail, CGCTD art. 209 ; agent détaché ; receveur agent de l'État ou communal), tableau des emplois, organigramme [1, 34, 198] | Employés, contrats, organigramme (C) | Standard + Spécifique | `aite_mairie_rh` | 5 |
| Recrutement sous contrôle : emploi vacant, crédit, plafond légal de 35 % (CGCTD, art. 417), délibération, approbation préalable du préfet (art. 76 al. 1) et du ministre à partir de la 7e catégorie (arrêté n° 00136, art. 5), visa, arrêté *(ajusté le 15/12/2026)* | Recrutement (C), `base_tier_validation` | Standard + OCA + Spécifique | `aite_mairie_rh` | 5 |
| Présences (borne), congés | Présences, congés (C) | Paramétrage | — | 5 |
| Paie camerounaise, états de solde, mandat collectif, exports CNPS et DGI | OCA `payroll` (Beta) [262] **ou** Paie Enterprise ; aucune localisation camerounaise dans Odoo [199] | OCA ou E + Spécifique | `aite_mairie_paie_cm` | 5 |
| Masse salariale, arriérés et plan d'apurement [236] | Tableaux (C) | Standard + Spécifique | `aite_mairie_rh` | 5 |

### 6.6 Transverse

| Processus | Application Odoo | Nature | Module AITE | Lot |
|---|---|---|---|---|
| Conformité à la loi n° 2024/017 : registre des traitements, demandes de droits, incidents, verrou des modules sensibles | `privacy_lookup` (C), OCA `auditlog` | Standard + OCA + Spécifique | `aite_mairie_base` | 0 – 1 |
| Tableau de bord du maire : recettes de régie, courriers en retard, actes en attente de tutelle, demandes hors délai ; puis exécution budgétaire, transferts, permis, état civil, masse salariale | Tableaux (C) ; motif du tableau de bord AITE existant | Standard + Spécifique | `aite_mairie_tableau_bord` | 1 → 5 |
| Interfaces avec Trésor Pay, SIGEC, SIM_ba, COLEPS, CNPS et DGI | Import (C) ; OCA `endpoint`, `webservice`, `queue_job` [249] | OCA + Spécifique | `aite_mairie_interfaces` | 6 |
| Sécurité : double authentification, mots de passe, sauvegardes | `auth_totp` et `auth_totp_mail_enforce` (C : double authentification imposée, par courriel à défaut d'application) ; OCA `auth_totp_enforce` (application obligatoire), `password_security`, `auto_backup` [254, 274] | Paramétrage + OCA | — | 1 |

### 6.7 Hors périmètre à ce stade

Les autres compétences transférées (environnement, action sociale, éducation, santé, jeunesse,
sports et culture, art. 157 à 163 du CGCTD, numéros à confirmer) [57, 58] n'ont pas de module
métier dans cette proposition : leurs dépenses passent par la chaîne budgétaire du lot 4 et leurs
projets par le suivi du PCD. Un module (par exemple le registre des aides sociales) ne sera proposé
qu'après le lot 0, si la commune en exprime le besoin (question 4).

---

## 7. Modules spécifiques `aite_mairie_*`

Dix-huit modules, plus un optionnel. Six seulement au lot 1.

Ils suivent les conventions du dépôt AITE-HOUSE :

- version `18.0.x.y.z`, licence LGPL-3, interface en français, FCFA, dates JJ/MM/AAAA ;
- règles métier isolées et testées sans Odoo ;
- tests Odoo dans chaque module ;
- un **scénario « utilisateur novice »** écrit avant le code ;
- données de référence modifiables par le client sans code.

| # | Module | Lot | Rôle | Objets principaux | Règles testées |
|---|---|---|---|---|---|
| 1 | `aite_mairie_base` | 1 | Socle : commune (type, compétences exercées, mode du receveur A/B), services, rôles, paramètres légaux, tarifs votés avec statut juridique, délais, numérotation, données personnelles | commune, service, paramètre, tarif (brouillon → voté → en vigueur → abrogé), mandat d'élu, traitement, demande de droit, incident | rôles incompatibles ; calcul d'échéance (jours calendaires, francs, ouvrables, fériés) ; tarif autorisé selon son statut ; module autorisé selon le traitement |
| 2 | `aite_mairie_courrier` | 1 | Courrier et parapheur | courrier (arrivée : enregistré → imputé → en traitement → répondu ou classé ; départ : projet → visé → signé, scan exigé → expédié), imputation | retard de réponse |
| 3 | `aite_mairie_actes` | 1 (+4) | Arrêtés, délégations, registre des délibérations, transmissions à la tutelle ; registre des contrôles au lot 4 | arrêté, délégation, délibération, transmission (à transmettre → déposée → accusé reçu → approuvée, **réputée approuvée**, observations ou annulée), mission de contrôle, recommandation | échéance de tutelle selon le type d'acte ; état tacite |
| 4 | `aite_mairie_guichet` | 1 (+2, 6) | Catalogue, demandes (socle de tous les dossiers usagers), certifications, plaintes ; rendez-vous (lot 2) ; participation (lot 6) | démarche publiée ; demande avec numéro unique (déposée → complète → en traitement → prête → remise ou rejetée) ; certification ; créneau ; proposition | pièces manquantes ; conflit de créneaux |
| 5 | `aite_mairie_regie` | 1 | Régies de recettes, quittances vérifiables, versements au receveur ; module **séparable** si la collecte passe à la DGI | régie (régisseur, plafond d'encaisse) ; emplacement (marché, numéro, assujetti, tarif) ; vente du point de vente enrichie (référence de ticket, référence MoMo/OM, numéro de registre) ; arrêté de caisse ; versement (préparé → transmis → **reçu par le receveur** ou observation) ; page publique de vérification sans donnée personnelle | écart de caisse ; dépassement du plafond ; recette attendue par jour ; format de la référence de l'opérateur |
| 6 | `aite_mairie_tableau_bord` | 1 → 5 | Pilotage de l'exécutif | tableau de bord, une tuile par module installé | indicateurs calculés dans chaque module |
| 7 | `aite_mairie_conseil` | 2 | Séances, quorum, votes, PV, indemnités, publication | session (planifiée → convoquée → tenue → close), convocation, point, commission, présence, vote, PV | échéance en jours francs ; quorum (2/3, puis 1/2 en 2e convocation) ; durée de session (7 jours) ; affichage sous 8 jours ; résultat d'un vote |
| 8 | `aite_mairie_domaine` | 2 (+4) | Biens, baux, loyers, cimetières, inventaire cosigné | bien, occupation (active → mise en demeure → sous scellés → suspendue → résiliée), contrat, concession, inventaire | loyer selon la grille légale de superficie (art. C 100) ; contrat obligatoire (art. C 99) ; impayés |
| 9 | `aite_mairie_urbanisme` | 2 (+6) | Instruction des cinq actes, registre, contrôle terrain ; hygiène au lot 6 | dossier (déposé → complet → affiché → en instruction → avis attendu → visite → décision proposée → signé → délivré, refusé, **réputé acquis** ou périmé), PV de contrôle, mise en demeure | échéance tacite ; droits sur permis (1 %, art. C 104, payés à l'administration fiscale : quittance exigée avant délivrance, art. C 106) ; validité du certificat d'urbanisme (6 mois à 1 an, une prorogation) ; péremption |
| 10 | `aite_mairie_fiscalite` | 2 | Suivi de l'USFL et des transferts. **Aucun titre d'impôt** | contribuable (NIU fiscal, activité, emplacement), campagne, transmission, avis, transfert (attendu → partiellement reçu → reçu ou en retard) | écart de transfert ; rapport mensuel |
| 11 | `aite_mairie_etat_civil` | 3 | Gestion interne de l'état civil (jamais le registre) | centre, registre, pré-déclaration (pré-déclarée → vérifiée → saisie au registre ou au SIGEC, numéro d'acte reporté ; ou hors délai → orientée vers la réquisition du procureur, de 90 jours à 12 mois, ou vers le jugement déclaratif, au-delà), mariage (intention publiée → célébrable → célébré), opposition, copie, index, mention, jugement, délivrance, authentification | hors délai (90 jours, 12 mois) ; fin du délai de 30 jours après publication ; trous de numérotation |
| 12 | `aite_mairie_archives` | 3 | Plan de classement, durées, boîtes, prêts, versements, éliminations visées | série, boîte, prêt, versement (préparé → visé → remis), élimination | date de sort final |
| 13 | `aite_mairie_budget` | 4 | Exercice, calendrier, nomenclature configurable, programmes, budget et modifications, ratios, CDMT, PCD | exercice, nomenclature, programme, budget (brouillon → voté → transmis → approuvé, réputé adopté ou rejeté), ligne (ouvert, engagé, liquidé, mandaté, pris en charge, payé, disponible), CDMT, projet du PCD | disponible ; contrôle des ratios ; dates limites ; modification applicable |
| 14 | `aite_mairie_execution` | 4 | Comptabilité administrative de l'ordonnateur (mode B), états de fin d'exercice | engagement (brouillon → visé SG → signé → **visé par le contrôleur financier** → partiellement liquidé → soldé ou annulé), service fait, liquidation, mandat (émis → sur bordereau → pris en charge ou rejeté → payé), titre, bordereau, rejet | engageable ; liquidable ; pièces manquantes ; résultat de section ; concordance compte administratif / compte de gestion |
| 15 | `aite_mairie_marches` | 4 | Amont et aval de COLEPS | plan de passation, contrat (référence COLEPS ; signé → en exécution → réceptionné → soldé ou résilié), caution, avenant, décompte, réception | COLEPS obligatoire au-delà du seuil ; caution échue |
| 16 | `aite_mairie_rh` | 5 | Dossier agent, tableau des emplois, recrutement sous contrôle, arriérés | agent, emploi, demande de recrutement (besoin → contrôlé → délibéré → visé → arrêté → prise de service), arriéré | emploi vacant ; ratio de personnel |
| 17 | `aite_mairie_paie_cm` | 5 | Structure de paie camerounaise, états de solde, mandat collectif, exports | règles de paie en données (taux datés et sourcés), état de solde (calculé → engagé → mandaté → payé) | IRPP, CNPS, TDL, RAV (barèmes lus dans le CGI 2026 et le décret CNPS n° 2016/072 ; pas de CFC patronal ni de FNE pour une commune) |
| 18 | `aite_mairie_interfaces` | 6 | Échanges avec Trésor Pay, SIGEC, SIM_ba, COLEPS, CNPS et DGI | échange (à préparer → envoyé → accepté ou rejeté) | format de chaque plateforme |
| opt. | `aite_mairie_compta_ctd` | option | **Mode A** : plan comptable des CTD, journaux du receveur, validation des écritures réservée au receveur | modèle de plan, correspondance nomenclature → comptes | compte à utiliser selon la nature |

**Réemploi de modules AITE**, par motif et non tels quels :

- `aite_pos_credit` : choix MTN ou Orange et saisie de la référence [263]. Il sert à la
  référence de paiement de la régie.
- `aite_slot_booking` : moteur de créneaux. Il dépend aujourd'hui du module hôtelier et sera
  extrait dans un module générique [256].
- Le tableau de bord de direction AITE : il sert de modèle au tableau de bord du maire.

---

## 8. Lots et feuille de route

Hypothèses : une commune (pas une communauté urbaine), un site, 1 à 3 marchés, 20 à 60
utilisateurs internes.

| Lot | Contenu | Conditions d'entrée | Critères de sortie | Période indicative |
|---|---|---|---|---|
| **0. Cadrage, conformité, ligne de base** | Diagnostic sur site (questions de la section 17) ; **ligne de base** sur 4 semaines ; référentiels (tarifs votés, emplacements, organigramme) ; registre des traitements (art. 29) et demandes d'autorisation (art. 19) pour l'Autorité de protection ; position du receveur (mode A ou B) ; collecte des textes primaires ; choix de l'hébergement et de la version d'Odoo (R19) ; mode d'achat et financement | Accord écrit de l'exécutif sortant ; SG désigné porteur | Rapport de cadrage ; paramètres « à confirmer » relus ; maquette du lot 1 sur données fictives | 01 – 02/2027, sans mise en service |
| **1. Socle et gains rapides** | Socle et sécurité ; courrier et parapheur ; actes et tutelle ; guichet (catalogue, demandes, certifications, plaintes, portail, SMS) ; **régie pilote sur un marché**, puis généralisation ; tableau de bord v1 | Délibération tarifaire jointe à chaque tarif ; accord du receveur sur le circuit du versement ; traitements du lot 1 (usagers du guichet, assujettis des marchés, agents) autorisés par l'Autorité de protection (loi n° 2024/017, art. 19) ; serveur de production en service ; matériel (smartphones, imprimantes de quittances, onduleurs) | Parallèle papier et numérique de 2 à 4 semaines, daté ; indicateurs recalculés à 3 et 6 mois ; tests verts ; installation à froid réussie | Présentation au nouvel exécutif en 03/2027 ; pilote 04 – 05/2027 ; généralisation 06 – 07/2027 |
| **2. Services à délais légaux et conseil** | Conseil municipal ; urbanisme et contrôle terrain (si la commune exerce la compétence) ; fiscalité USFL et transferts ; domaine ; rendez-vous ; portail étendu | Délibération du nouveau conseil sur le projet ; liste des pièces par acte d'urbanisme ; USFL créée ; fichier des contribuables autorisé par l'Autorité de protection (loi n° 2024/017, art. 19) | Compteurs de délais en production ; rapport mensuel de l'USFL produit par Odoo | 09 – 12/2027 |
| **3. État civil (gestion interne) et archives** | État civil ; archives et GED | **Autorisation de l'Autorité de protection** ; échange avec le BUNEC (la commune est-elle au SIGEC ?) ; textes d'application de la loi n° 2024/016 s'ils sont publiés | Aucun gabarit d'acte ; journal anti-fraude actif ; registre des registres à jour | Dès que les conditions sont réunies (cible 01 – 04/2028) |
| **4. Finances de l'ordonnateur (mode B)** | Budget (nomenclature, programmes, ratios, modifications, CDMT, PCD) ; exécution (engagement → mandat, titres, bordereaux, compte administratif) ; marchés ; registre des contrôles ; immobilisations | Textes de la nomenclature et des pièces justificatives obtenus ; position sur SIM_ba (remplacer ou interfacer) [90] ; mode A ou B décidé | Budget 2029 préparé dans Odoo (CDMT validé au plus tard le 30/07/2028, documents de cadrage transmis avant le 01/08/2028 selon l'art. 374 du CGCTD — 15/08 selon l'arrêté n° 00031 —, DOB au plus tard le 30/09/2028) [83, 276] ; essai à blanc sur 2028 ; exécution 2029 dans Odoo | 01 – 06/2028, pour le cycle 2029 |
| **5. Personnel et paie** | RH ; paie camerounaise ; présences et congés | Barèmes CNPS, IRPP, CAC, CFC, RAV et TDL (lus dans le CGI 2026) recontrôlés sur la loi de finances de l'année et un bulletin réel ; choix entre OCA et Enterprise ; statut de la fonction publique locale clarifié ; dossiers du personnel autorisés par l'Autorité de protection (loi n° 2024/017, art. 19) | Trois mois de paie en parallèle sans écart ; mandat collectif généré | S2 2028 |
| **6. Interfaces et extensions** | Trésor Pay ; export vers SIGEC ; carte et SIG du PCD ; participation citoyenne ; hygiène | **Spécifications officielles** des plateformes (inconnues à ce jour) | Échanges journalisés ; rapprochement automatique | Selon la disponibilité des spécifications |
| **Transverse** | Pilotage, conduite du changement, garantie et assistance de 3 mois après chaque mise en service | — | Revues d'adoption à 1, 3 et 6 mois | Continu |

**Pourquoi la régie au lot 1.** Les fuites de recettes en régie sont l'irritant le plus coûteux
[231]. Leur collecte communale est provisoire : la loi prévoit déjà que les loyers des marchés sont
« liquidés et collectés par les services fiscaux de l'État » (art. C 102 de la loi n° 2024/020) ;
la commune ne les collecte qu'« à titre transitoire », sans date de fin (communiqué conjoint
n° 000006 du 03/03/2025) [12, 97, 283]. Le module de régie est donc **séparable**.
Chaque tarif porte une date de fin paramétrable.

**Pourquoi l'état civil au lot 3.** Le lot 3 se déclenche sur une condition, pas sur une date. Le
dossier « données personnelles » part dès le lot 0 ; la mise en production attend l'autorisation
et l'échange avec le BUNEC. Le développement peut commencer plus tôt sur des données fictives.

**Pourquoi les finances au lot 4.** Le module budgétaire dépend de textes dont seuls certains ont
été lus : le décret n° 2021/3353/PM (nomenclature) n'est connu que par sa première page ; le décret
n° 2021/3352/PM (plan comptable) et l'instruction n° 000028 du 07/10/2019 (pièces justificatives)
ne l'ont pas été [55, 60, 278]. Le lot 4 vise un cycle
budgétaire complet : le budget 2029 sera préparé dans Odoo.

**Indicateurs du lot 1** (comparés à la ligne de base) :

- recettes de régie par jour et par marché ;
- écart entre recette attendue et recette encaissée ;
- part des paiements sans espèces ;
- délai de versement au receveur ;
- délai moyen de traitement du courrier ;
- nombre d'actes « réputés approuvés » ;
- délai moyen par démarche et part des demandes traitées dans le délai affiché ;
- écart entre tarif affiché et montant perçu (il doit être nul).

**Ligne de base** relevée au lot 0, sur 4 semaines et sur papier :

- recettes de régie par marché et par jour ;
- emplacements réellement occupés ;
- délais de trois démarches témoins (certificat de domicile, copie d'acte, permis de bâtir) ;
- stock de courriers sans réponse ;
- délais d'approbation des 10 derniers actes transmis au préfet.

Odoo recalcule les mêmes indicateurs à 3 et 6 mois.

---

## 9. Estimation des charges

**Toutes les charges sont des estimations à affiner après le lot 0.** Elles comprennent l'analyse,
le scénario novice, le développement, les tests, l'installation à froid, la formation et la
documentation. Elles ne comprennent ni le matériel, ni l'hébergement, ni d'éventuelles licences.

| Lot | Détail | Charge (j-h) |
|---|---|---|
| 0 | Cadrage, conformité, ligne de base | 20 – 30 |
| 1 | Socle et sécurité 15 – 20 ; courrier 15 – 20 ; actes 10 – 15 ; guichet 20 – 30 ; régie 35 – 50 ; tableau de bord 5 – 10 ; formation et accompagnement du pilote 5 – 10 | 105 – 155 |
| 2 | Conseil 20 – 30 ; urbanisme 45 – 75 ; fiscalité 15 – 25 ; domaine 15 – 25 ; rendez-vous et portail 10 – 15 | 105 – 170 |
| 3 | État civil 40 – 60 ; archives et GED 15 – 25 | 55 – 85 |
| 4 | Budget et exécution 70 – 120 ; marchés 10 – 20 ; registre des contrôles 5 – 10 ; immobilisations 5 | 90 – 155 |
| 4 option | Mode A (comptabilité du receveur dans Odoo) | + 30 – 50 |
| 5 | RH 15 – 25 ; paie 35 – 60 | 50 – 85 |
| 6 | Trésor Pay 15 – 35 ; SIGEC 10 – 25 ; carte et SIG 15 – 30 ; participation, hygiène 10 – 20 | 50 – 110 |
| Transverse | Pilotage, conduite du changement, garantie | 25 – 50 |
| **Total** | | **500 – 840** (+ 30 – 50 en mode A) |
| **Premier palier utile** | Lots 0 et 1 | **125 – 185** |

Facteurs de hausse :

- une communauté urbaine plutôt qu'une commune ;
- plusieurs sites ou marchés ;
- la reprise de données anciennes ;
- les spécifications des plateformes de l'État, inconnues aujourd'hui (lot 6) ;
- le choix du mode A ;
- une migration de version d'Odoo pendant le projet (R19).

---

## 10. Hébergement

| Option | Verdict | Raison |
|---|---|---|
| **Hébergeur ou centre de données au Cameroun** (offres et noms à identifier) | **Retenu** pour la production, sous réserve de l'autorisation des traitements (loi n° 2024/017, art. 19) | Les données restent dans le pays : pas de transfert international soumis à l'autorisation de l'art. 32 de la loi n° 2024/017 ; faible latence ; serveur hors des locaux de la mairie [300] |
| Serveur dans la mairie | Secours ou cache seulement | Électricité, climatisation, vol, incendie ; des archives communales ont déjà brûlé [195] |
| Odoo.sh | **Exclu tant qu'on reste en Community** | Exige un code d'abonnement Enterprise [264] ; tout transfert de données hors du Cameroun est soumis à autorisation préalable (loi n° 2024/017, art. 32 ; amende de 10 à 50 M FCFA, art. 60) |
| Odoo Online | **Exclu** | Incompatible avec les modules spécifiques et les modules OCA [265] |
| Serveur privé virtuel à l'étranger | Recette et maquette, sans données réelles | Avec des données réelles, ce serait un transfert soumis à autorisation (art. 32) |

**Architecture technique** :

- un serveur de production (Odoo 18, PostgreSQL ; PostGIS seulement si un module cartographique
  avancé est retenu) [266] ;
- une base de recette ;
- des sauvegardes chiffrées, quotidiennes et hors site (OCA `auto_backup` ou sauvegarde système)
  [254] ;
- HTTPS ;
- la double authentification obligatoire pour l'exécutif, les finances, le receveur, le
  régisseur, l'état civil et l'administrateur ;
- une application web installable sur téléphone [247] ;
- côté mairie : des onduleurs, une liaison principale et une 4G de secours.

Le contrat d'exploitation (supervision, mises à jour) reste à définir avec AITE ou l'hébergeur.

---

## 11. Édition et licences

- **Community et OCA pour tous les lots.** Il n'y a aucune licence à payer, quel que soit le
  nombre d'agents, d'élus et de collecteurs.
- **Enterprise est envisagé seulement pour la paie** (lot 5), et pour la GED si OCA `dms` déçoit
  au lot 3.
  - La décision sera prise après le lot 1, sur le nombre d'utilisateurs internes.
  - Le régime de licence des utilisateurs du portail est **à confirmer** auprès de l'éditeur.
  - Si Enterprise est retenu, Odoo.sh redevient une option d'hébergement, sous la contrainte de
    localisation des données.
- Fonctions absentes de Community et non requises : Documents, Sign, Approbations, Helpdesk,
  Rendez-vous, Paie, Budget [252]. Chacune a un équivalent OCA ou spécifique dans la
  section 6.
- **Maturité des modules OCA** (README relus) : beaucoup sont affichés « Beta », dès le lot 1 :
  `auditlog`, `auto_backup`, `auth_totp_enforce`, `password_security` (lot 1),
  `web_view_leaflet_map` (lot 2), `dms` (lot 3), `account_financial_report`,
  `account_reconcile_oca`, `account_statement_import_sheet_file` (lot 4 et option),
  `payroll` (lot 5), `endpoint`, `mail_gateway_whatsapp` (lot 6). Sont « Mature » :
  `base_tier_validation`, `date_range`, `report_xlsx`, `queue_job`, `account_asset_management` ;
  « Production/Stable » : `base_user_role`, `mis_builder`, `webservice`, `helpdesk_mgmt`
  [250, 251, 253, 262, 274]. Tous sont couverts par les tests de non-régression d'AITE.
- **Licences** : plusieurs modules OCA retenus sont sous licence **AGPL-3** (`auditlog`,
  `base_tier_validation`, `mis_builder`, `web_view_leaflet_map`, `account_financial_report`,
  `account_asset_management`…) [274]. Aucune redevance, mais toute version **modifiée** doit
  être mise à la disposition, en code source, de ses utilisateurs en réseau. AITE ne modifie pas
  ces modules (elle les étend par ses propres modules, sous LGPL-3).

---

## 12. Paiement mobile

**Contraintes.**

- L'argent public doit arriver sur un compte **du receveur** ou du Trésor, jamais sur un compte
  de l'ordonnateur [79].
- Trésor Pay est la « plateforme unique » des recettes et dépenses de l'État et des autres
  entités publiques, dont les CTD (arrêté n° 080/CAB/PM, art. 1er al. 2 ; loi n° 2018/012, art. 2).
  Toute plateforme de paiement existante doit lui être interconnectée (art. 3 al. 2), sous peine de
  fermeture (art. 5) [20, 68, 215]. Les modalités de raccordement d'une commune restent à obtenir
  du Trésor.

| Étape | Mécanisme | État vérifié | Lot |
|---|---|---|---|
| **A. Référence tracée** | L'usager paie par MTN MoMo ou Orange Money sur le numéro marchand **du receveur**. L'agent saisit l'opérateur et la référence. Odoo rapproche avec le relevé importé : Community n'a pas d'import de fichiers de relevés (CSV, OFX, CAMT) ; import générique de lignes, OCA `account_statement_import_sheet_file` ou import spécifique dans `aite_mairie_regie` [274] | Motif déjà en production chez AITE [263] | 1 |
| **B. Trésor Pay** | Odoo produit un titre ou un avis avec référence. L'usager paie sur Trésor Pay. Odoo importe le relevé ou reçoit une notification | Aucune spécification technique trouvée | 6 (spécification à obtenir) |
| **C. Paiement dans le portail** | Méthode « Mobile money » d'Odoo 18 déclarée pour le Cameroun, **inactive par défaut**, via le fournisseur Flutterwave qui accepte le franc CFA (XAF) [267, 268] ; comportement réel à tester | Code lu ; non testé au Cameroun | Seulement avec l'accord écrit du Trésor et un compte au nom du receveur |
| **D. API directes des opérateurs** | Connecteur vers les API marchandes MTN et Orange | Disponibilité non vérifiée | Non prioritaire : ferait doublon avec Trésor Pay |

Codes USSD publiés par la presse : source unique, **à confirmer** avant toute documentation à
l'usager [92].

---

## 13. Portail citoyen

**Contenu et calendrier de mise en ligne**

| Service en ligne | Lot |
|---|---|
| Catalogue des démarches : pièces, délai, tarif voté, lieu, horaires | 1 |
| Dépôt et **suivi de dossier** par numéro, avec ou sans compte | 1 |
| Plaintes et doléances, avec accusé de réception et délai | 1 |
| Rendez-vous (état civil, urbanisme) et réservation de la salle des mariages | 2 |
| Publication des délibérations, du budget et du compte administratif (droit d'accès des habitants) [53] | 2 |
| Espace des conseillers : convocations, dossiers de séance | 2 |
| Demande de copie d'acte d'état civil ; pré-déclaration de naissance ou de décès avec contrôle des 90 jours ; dossier de mariage avec date impossible avant la fin des 30 jours de publication | 3 |
| Budget participatif et sondages | 6 |

**Briques** : site web, portail, formulaires du site vers un modèle autorisé [248], SMS [255] ;
WhatsApp par OCA `mail_gateway_whatsapp`, avec un compte WhatsApp Business de la commune
[269] ; application web installable [247].

**Règles**

- **Canaux hybrides** : le portail ne remplace pas le guichet. La pénétration d'Internet et le
  coût des données limitent l'usage [245].
- Version française et anglaise si la commune est en zone anglophone.
- Pages légères.
- Une mention d'information sur chaque formulaire (loi n° 2024/017).
- **Jamais** un acte téléchargeable présenté comme valable.
- La page de vérification d'une quittance n'affiche aucune donnée personnelle.

---

## 14. Conduite du changement et formation

### 14.1 Gouvernance

- **Délibération** du conseil approuvant le projet et son financement. Elle ancre le projet
  au-delà du scrutin. Elle sera prise à la première session utile du nouveau conseil, après le
  07/02/2027 (décision modificative, autorisation spéciale, FEICOM, PNDP ou partenaire).
- **Porteur administratif** : le secrétaire général, dès le lot 0 [5]. **Sponsor politique** :
  le maire ou un adjoint délégué.
- **Comité de pilotage mensuel** : SG, chefs de service concernés, **receveur municipal**,
  référent informatique, AITE. Le BUNEC et la tutelle sont invités ponctuellement.
- **Administrateur fonctionnel** désigné côté mairie dès le lot 0.

### 14.2 Formation par rôle, courte, sur les écrans réels

| Public | Contenu | Format |
|---|---|---|
| Agents de guichet | Créer un dossier, encaisser, remettre la quittance, répondre au suivi | 2 demi-journées d'atelier et une fiche plastifiée par démarche |
| Collecteurs et régisseurs | Encaisser hors ligne, clôturer la journée, verser au receveur | Sur le terrain, au marché, avec le téléphone de travail |
| Bureau du courrier, chefs de service | Enregistrer, imputer, viser, relancer | Une demi-journée d'atelier |
| SG, maire, adjoints | Lire le tableau de bord, viser au parapheur, suivre la tutelle | Séance individuelle d'une heure |
| Receveur | Recevoir les bordereaux, valider les versements, exporter | Séance individuelle |
| Administrateur fonctionnel | Utilisateurs, droits, tarifs, numérotations, sauvegardes | Formation de transfert sur plusieurs jours répartis |

Supports :

- des guides PDF illustrés et de courtes vidéos ;
- sur chaque écran vide, une aide qui dit quoi faire.

### 14.3 Bascule

1. **Pilote** sur un marché et un guichet avant la généralisation.
2. **Parallèle papier et numérique de 2 à 4 semaines, daté**, puis arrêt du carnet papier. Seule
   la procédure de secours numérotée reste sur papier.
3. **Communication aux usagers** : affichage des tarifs et du message « pas de quittance, pas de
   paiement », radio locale, page du site.
4. **Résistance des collecteurs** : expliquer les contrôles et organiser la rotation. Étudier avec
   l'exécutif un intéressement au recouvrement, si une base réglementaire existe.
5. **Assistance de proximité** pendant les quatre premières semaines : présence sur place, puis
   groupe de messagerie et ligne d'assistance.
6. **Mesure de l'adoption** à 1, 3 et 6 mois : part des encaissements passés par Odoo, part des
   courriers enregistrés, part des démarches suivies.

---

## 15. Risques et parades

P = probabilité, I = impact (F faible, M moyen, É élevé).

| # | Risque | P | I | Parade |
|---|---|---|---|---|
| R1 | Un écran ou un imprimé Odoo pris pour un acte (état civil, permis, arrêté) | M | É | P1 : bandeau « acte préparé », aucun gabarit d'acte d'état civil ; état civil en production seulement après l'autorisation et l'échange avec le BUNEC |
| R2 | Valeur probante d'une signature électronique contestée | M | É | Signature manuscrite et scan ; Odoo Sign (signature électronique « simple ») exclu pour les actes [216] ; piste ANTIC à instruire (autorité de certification de l'Administration publique, décret n° 2019/150, art. 5 al. 2) [210, 301] |
| R3 | Traitement de données personnelles sans autorisation (5 à 50 M FCFA, loi n° 2024/017, art. 55), transfert hors du Cameroun sans autorisation (10 à 50 M FCFA, art. 60) | M | É | Registre des traitements au lot 0 ; verrou des modules sensibles ; hébergement au Cameroun ; journal des modifications ; démarrer par les traitements les moins sensibles |
| R4 | Doublon avec Trésor Pay, SIGEC, SIM_ba ou COLEPS ; fermeture des plateformes non connectées à Trésor Pay (arrêté n° 080/CAB/PM, art. 5) [20, 215] | É | É | Odoo en amont et en aval ; identifiants nationaux prévus ; interfaces au lot 6 ; aucune passerelle de paiement propre |
| R5 | Refus ou indifférence du receveur | M | É | **Mode B par défaut** ; receveur au comité de pilotage ; bordereaux et exports à son format |
| R6 | Collecte des redevances transférée à la DGI pendant le projet [97] | M | M | Module de régie séparable ; tarifs avec date de fin ; emplacements et baux repris par le domaine et la fiscalité |
| R7 | Coupures d'électricité et de réseau | É | M | Point de vente hors ligne (à tester en pilote) ; onduleurs ; 4G de secours ; serveur hors de la mairie ; procédure papier numérotée et ressaisie sous 48 h |
| R8 | Contournement et corruption : espèces hors système, tarifs arrangés [173, 204] | É | É | Tarifs figés et publiés ; quittance vérifiable par QR ; écart attendu / encaissé visible du maire ; rotation et contrôles inopinés ; « pas de quittance, pas de paiement » affiché |
| R9 | Résistance des agents, faible aisance numérique | É | M | Formation par rôle sur le terrain ; écrans pensés pour un novice ; référents ; assistance de proximité pendant 4 semaines |
| R10 | Changement d'exécutif le 07/02/2027 | M | É | SG porteur ; délibération du nouveau conseil ; comptes et contrats au nom de la commune ; démonstration au nouvel exécutif en mars |
| R11 | Instabilité réglementaire : fiscalité, statut du personnel, textes d'application des lois de 2024 non publiés (la révision constitutionnelle d'avril 2026 ne touche pas le titre X) [27, 279] | É | M | P7 : paramètres datés et sourcés ; rapport des paramètres « à confirmer » |
| R12 | Module budgétaire mal paramétré faute de textes | É | É | Lot 4 conditionné à l'obtention de la nomenclature ; nomenclature configurable |
| R13 | Confusion entre la comptabilité technique du point de vente et la comptabilité publique | M | M | Journal technique dédié, menus comptables réservés à l'administrateur, bordereau visé comme pièce de référence |
| R14 | Maturité et migrations des modules OCA | M | M | Peu de modules OCA ; liste des modules « Beta » tenue à jour (§ 11), y compris ceux du lot 1 (`auditlog`, `auto_backup`) ; tests de non-régression AITE ; repli sur une fonction native ou spécifique si un module n'est pas migré [274] |
| R15 | Dépendance au prestataire | M | M | Licence LGPL-3 pour les modules AITE (AGPL-3 pour plusieurs modules OCA, § 11) ; code source et tests remis ; administrateur fonctionnel formé ; export des données prévu au contrat |
| R16 | Achat public du projet (seuil, COLEPS) et absence de ligne de crédit en 2027 | É | M | Vérifier au lot 0 ; prévoir le délai d'une procédure ; décision modificative |
| R17 | SMS mal acheminés ou coûteux vers les opérateurs camerounais | M | F | Test au lot 1 ; repli sur un agrégateur SMS local ou sur WhatsApp [269] |
| R18 | Capacité de l'équipe AITE face à 18 modules | M | É | Séquencement strict : un lot en production avant le suivant ; réemploi des composants du socle |
| R19 | Fin du support standard d'Odoo 18 en septembre 2027 (prévu) : plus de correctifs de sécurité de l'éditeur, alors que les lots 2 à 6 courent jusqu'en 2028 [272] | É | É | Décision au lot 0 : démarrer sur une version plus récente si les modules OCA retenus y sont migrés, sinon démarrer sur Odoo 18 avec une migration chiffrée et planifiée avant la fin du lot 2 ; tests AITE rejoués à chaque migration |
| R20 | Incident de sécurité ou perte de données : téléphone de collecte volé, compte partagé, rançongiciel, panne du serveur | M | É | Comptes nominatifs, double authentification, sauvegardes chiffrées hors site **restaurées à l'essai** chaque trimestre, fermeture à distance des sessions du point de vente, journal des modifications [254] |
| R21 | Coûts récurrents non soutenables (hébergement, crédits SMS, forfaits de données des collecteurs, maintenance) dans une commune en tension de trésorerie [236] | M | É | Coûts récurrents chiffrés au lot 0 et inscrits au budget ; options sobres (SMS limités aux étapes utiles, WhatsApp) ; contrat d'exploitation au nom de la commune |

---

## 16. Prérequis

**Juridiques et institutionnels** (à obtenir au lot 0)

1. Type de collectivité et compétences réellement exercées. Une commune d'arrondissement peut ne
   pas exercer l'urbanisme [39, 42].
2. Délibérations tarifaires en vigueur ; liste des redevances encore collectées après le
   15/05/2026.
3. Accord écrit du receveur municipal (mode B au minimum ; mode A éventuel).
4. Registre des activités de traitement (art. 29) et dossiers de demande d'autorisation auprès de
   l'Autorité de protection (art. 19), avec évaluation d'impact pour les traitements à risque élevé
   (art. 33) ; l'Autorité doit d'abord être créée par décret (art. 53).
5. Textes primaires : déjà lus le 15/12/2026 (CGCTD, RGCP, lois n° 2024/016, 2024/017, 2024/020
   et 2024/001, loi n° 2004/003 et décret n° 2008/0739/PM, Code des marchés publics, arrêté
   n° 080/CAB/PM, instruction n° 0000929) ; restent à obtenir : arrêté conjoint du 15/05/2026 et
   communiqué du 01/06/2026 ; décret n° 2021/3352/PM et corps du décret n° 2021/3353/PM ;
   instruction n° 000028 du 07/10/2019 (pièces justificatives) ; arrêté n° 0333/A/MINMAP/CAB ;
   décret n° 2020/528 (élus) ; textes d'application des lois n° 2024/016, 2024/017 et 2024/001.
6. Mode d'achat du projet (marché public, seuil, COLEPS). Ligne de crédit : le budget 2027 est déjà
   voté, donc décision modificative, autorisation spéciale ou financement extérieur.

**Organisationnels** :

- un SG porteur ;
- un administrateur fonctionnel côté mairie ;
- des référents par service ;
- le comité de pilotage mensuel.

**Techniques** :

- un serveur de production et un de recette ;
- une liaison principale et une 4G de secours ;
- des onduleurs aux postes clés ;
- des smartphones Android pour les collecteurs ;
- des imprimantes thermiques de quittances ;
- un scanner au bureau du courrier ;
- un nom de domaine au nom de la commune.

**Données** :

- les emplacements des marchés, recensés ;
- l'organigramme et les effectifs ;
- le catalogue des démarches (pièces, délais, tarifs) ;
- la liste des conseillers ;
- les actes en attente de tutelle.

---

## 17. Questions à poser au client avant chiffrage

**Bloquantes pour chiffrer**

1. Nom, type (commune, commune d'arrondissement, communauté urbaine), population, nombre d'agents
   qui utiliseront Odoo, nombre de sites (mairie, centres secondaires, marchés).
2. Périmètre attendu : lot 1 seul ou feuille de route complète ? Qui est le client contractuel (la
   commune, un partenaire, un bailleur) ?
3. Financement et mode d'achat : budget communal (ligne 2027 ?), FEICOM, PNDP, coopération ;
   marché public, seuil, passage par COLEPS ?
4. Compétences exercées (urbanisme, marchés, abattoir, gares routières ; action sociale,
   éducation, santé) ; nombre de marchés, d'emplacements et de collecteurs.
5. Redevances encore collectées en 2026, montants annuels, délibérations tarifaires disponibles.
6. Position du receveur municipal : accepte-t-il de valider des versements dans Odoo (mode B) ? De
   tenir sa comptabilité dans Odoo (mode A) ? Quel est son outil ?
7. SIM_ba : est-il utilisé ? Est-il imposé par la tutelle ou le PNDP ? Faut-il le remplacer ou
   l'interfacer ?
8. Hébergement : existe-t-il une exigence d'hébergement au Cameroun ? Une demande d'autorisation
   est-elle engagée auprès de l'Autorité de protection (si elle est créée) ?
9. Équipement existant : postes, réseau, électricité (coupures, onduleurs, groupe électrogène),
   connexion, smartphones, imprimantes.
10. Volumes : courriers par mois, démarches par mois et par type, permis par an, actes d'état civil
    et copies par an, mandats et marchés par an, agents payés par la commune.

**À instruire pendant le lot 0**

11. Organigramme actuel, effectifs par service, SG en poste, délégations de signature.
12. Circuit actuel de transmission des actes au préfet ; la préfecture accepte-t-elle déjà un
    envoi électronique (CGCTD, art. 74 al. 2) ? Délais réels ; actes réputés approuvés ou annulés.
    Le receveur fait-il office de contrôleur financier ?
13. Sessions du conseil, commissions, règlement intérieur, publication des délibérations.
14. L'USFL est-elle créée ? Existe-t-il un fichier des contribuables (Excel, papier) ? Quels
    transferts ont été reçus en 2025 et 2026 (CAC, IGS, DGD, FEICOM), avec quels retards ?
15. État civil : le centre est-il au SIGEC ? Quels centres secondaires et spécialisés ? Quels droits
    sont perçus sur les copies ? Y a-t-il eu des affaires de fraude ? Quelle est la position du
    BUNEC sur un logiciel communal connecté ?
16. Raccordement à Trésor Pay ? Comptes marchands MTN MoMo ou Orange Money existants, et à quel
    titulaire ?
17. Budget-programme en place ? Derniers budgets, comptes administratifs, comptes de gestion,
    observations de la Chambre des comptes ?
18. Paie : comment est-elle faite ? Y a-t-il des arriérés ? Quels sont les statuts des agents ?
19. Partenaires actifs (PNUD, UNICEF, PNDP, DIGI-CoR, coopération décentralisée), pour éviter les
    doublons.
20. Langues de travail et des usagers (français, anglais) ; compétences numériques des agents ;
    présence d'un informaticien communal.
21. Préférence d'édition (Community et OCA recommandés ; Enterprise pour la paie) ; choix de
    l'administrateur fonctionnel.
22. Porteur politique après le 07/02/2027 : qui présentera le projet au nouveau conseil ?
23. Pour une commune d'arrondissement : quelles compétences et quels outils partage-t-elle avec la
    communauté urbaine (urbanisme, marchés, fiscalité) ? La communauté urbaine a-t-elle déjà un
    logiciel ou un portail (cas de Douala, étude § 12) ?
24. Données existantes à reprendre : fichiers Excel, base SIM_ba, registres papier, fichier des
    emplacements ; dans quel état et sur combien d'années ?
25. Coûts récurrents : la commune peut-elle inscrire chaque année l'hébergement, les crédits SMS,
    les forfaits de données et la maintenance ? Qui paie après la période de garantie ?
26. Autres compétences à couvrir plus tard (action sociale, éducation, santé, environnement) ?

---

## 18. Paramètres légaux livrés et niveau de preuve

Aucune de ces valeurs n'est codée en dur. Chacune est livrée dans la table des paramètres avec
son niveau de preuve, et le client peut la corriger sans développement. Les valeurs « texte lu »
ont été vérifiées le 15/12/2026 sur le texte officiel ; les autres restent à confirmer avant
paramétrage définitif.

| Paramètre | Valeur de départ | Source | Niveau |
|---|---|---|---|
| Convocation du conseil | 15 jours francs ; 3 jours en urgence ; 2 jours en cas de nécessité | CGCTD, art. 173 [1, 28] | texte lu |
| Quorum | deux tiers des membres présents ; à défaut, 2e convocation au moins 3 jours plus tard et délibération valable si la moitié des membres est présente | CGCTD, art. 174 [1] | texte lu |
| Durée d'une session ; affichage du compte rendu | 7 jours au plus ; affichage sous 8 jours | CGCTD, art. 171 et 180 [1] | texte lu |
| Transmission des actes au préfet | délibérations : pas de délai légal, exécutoires 15 jours après réception ; décisions de police et de gestion quotidienne : 15 jours ; budget : 7 jours | CGCTD, art. 74 al. 4, 75 al. 2, 425 [1, 28] | texte lu |
| Approbation tacite des actes soumis à approbation préalable (liste de l'art. 76 al. 1 et 2) | 30 jours après réception | CGCTD, art. 76 al. 3 [1, 7] | texte lu |
| Budget : transmission, approbation | 7 jours ; 15 jours, sinon « réputé adopté » | CGCTD, art. 425 et 426 [1, 8, 85] | texte lu |
| Vote du budget | au plus tard le 15/12 N-1 | CGCTD, art. 422 ; arrêté n° 00031, art. 24 [1, 84, 276] | texte lu |
| Calendrier budgétaire | CDMT validé au plus tard le 30/07 ; documents de cadrage transmis avant le 01/08 (CGCTD) ou au plus tard le 15/08 (arrêté) ; DOB au plus tard le 30/09 ; conférences budgétaires du 01 au 15/10 ; projet aux conseillers au plus tard le 30/11 | CGCTD, art. 374 ; arrêté n° 00031, art. 17 à 23 [1, 276] | texte lu ; écart entre l'art. 374 et l'arrêté à confirmer en pratique |
| Ratios | investissement ≥ 40 % ; fonctionnement ≤ 60 % ; personnel ≤ 35 % du fonctionnement (régions : 60 / 40 / 30) | CGCTD, art. 417 al. 1 et 2 [1, 84, 89] | texte lu ; fixés par la loi, non variables par exercice |
| Modifications budgétaires | autorisations spéciales et budget rectificatif dans les formes du budget ; virements entre programmes par délibération approuvée, ou par arrêté de l'exécutif dans la limite de 2 % | CGCTD, art. 378, 413, 430 [1] | texte lu ; articulation des art. 378 et 413 à confirmer |
| Compte administratif, compte de gestion | CA adopté au plus tard le 31/03 N+1, approuvé au plus tard le 30/04 ; CG produit à l'ordonnateur au plus tard le 28/02, soumis au conseil avec le CA, déposé à la juridiction des comptes au plus tard le 31/05 N+1 | CGCTD, art. 468 et 474 ; RGCP, art. 26 ; instruction n° 0000929 [1, 9, 55] | texte lu |
| Urbanisme | CU 15 j (avis facultatif de l'État sous 72 h ; validité 6 mois, 1 an au plus, une prorogation de 6 mois) ; PI 15 j, tacite ; PC 45 j, tacite ; PD 45 j, tacite ; CC 45 j après la déclaration d'achèvement ; affichage sous 5 j | loi n° 2004/003 ; décret n° 2008/0739/PM, art. 6 à 49 [17, 18, 155] | texte lu |
| Droits sur permis | 1 % de la valeur de la construction, payés à l'administration fiscale avant délivrance | loi n° 2024/020, art. C 104 à C 106 [97, 162] | texte lu |
| Timbres | timbre de dimension 1 500 F ; droit de timbre local 500 F (A4), 1 000 F au-delà | CGI, art. 547 ; loi n° 2024/020, art. C 89 [281] | texte lu ; mode de collecte du timbre local à confirmer |
| Redevances communales transitoires | liste limitative de six (art. C 91) ; plafonds : abattage 2 500 F par bovin, gare routière 250 F par chargement, parking 100 F par heure ; loyers des marchés de 5 000 à 70 000 F par mois selon la superficie | loi n° 2024/020, art. C 91 à C 109 [97, 281] | texte lu |
| Déclaration de naissance | 90 jours (formation sanitaire : 30 jours) ; de 90 jours à 12 mois : réquisition du procureur ; au-delà : jugement déclaratif | loi n° 2024/016, art. 10 à 13 [14, 113] | texte lu |
| Déclaration de décès | 90 jours ; 30 jours (+ 60) en établissement sanitaire ou pénitentiaire | loi n° 2024/016, art. 21-22 [14] | texte lu |
| Publication de l'intention de mariage | 30 jours ; opposition jugée sous 10 jours | loi n° 2024/016, art. 16 et 42 à 44 [14] | texte lu |
| Transmission des registres d'état civil | au procureur au plus tard le 31/01 ; répartition des exemplaires dans les 3 mois | loi n° 2024/016, art. 72 [14] | texte lu |
| Seuil des commissions de marchés | 5 M FCFA ; en dessous, bons de commande ; lettre-commande de 5 M à moins de 50 M FCFA | décret n° 2018/366, art. 3, 5 et 9 [179, 183] | texte lu |
| Obligation de COLEPS | 2025 : régions, communautés urbaines, communes d'arrondissement des chefs-lieux de région ; 2027 : autres communes | arrêté n° 0333/A/MINMAP/CAB, cité par le MINMAP [21, 292] | source secondaire |
| Transmission du fichier USFL | au plus tard le 31/01 | circulaire FILOC, pt 10 [13, 282] | texte lu |
| Paie (CNPS, IRPP, CAC, CFC, FNE, RAV, TDL) | CNPS 4,2 % + 4,2 % (plafond 750 000 F), 7 %, 1,75 % (groupe A) ; IRPP 10 / 15 / 25 / 35 % après 30 % de frais (plafond 4 800 000 F) et 500 000 F d'abattement ; CAC 10 % ; CFC salarial 1 % ; pas de CFC patronal ni de FNE pour une commune ; RAV 0 à 13 000 F ; TDL 3 000 à 30 000 F par an ; IRPP reversé au plus tard le 15 du mois suivant | CGI 2026, art. 29, 34, 69, 81-83, C 83, C 86 ; décret n° 2016/072 ; loi n° 77/10 modifiée [281] | texte lu au 15/12/2026, à recontrôler sur la loi de finances de l'année et un bulletin réel ; délais CNPS à confirmer |
| Indemnités des élus | indemnité de session fixée par voie réglementaire ; indemnités de l'exécutif par délibération approuvée par le ministre ; modalités : décret n° 2020/528 du 02/12/2020 | CGCTD, art. 125, 134, 140 [1, 299] | texte lu (règles) ; montants **non paramétrés** tant que le décret n° 2020/528 n'est pas lu |
| Durées de conservation des archives | — ; registres d'état civil communicables après 100 ans | loi n° 2024/001, art. 22 [189, 293] | à confirmer (texte réglementaire attendu) |
| Données personnelles | autorisation préalable de chaque traitement ; autorisation de tout transfert à l'étranger | loi n° 2024/017, art. 19 et 32 [300] | texte lu ; Autorité non encore créée (à confirmer) |

---

## 19. Annexe — preuves Odoo et OCA

| Affirmation | Preuve (texte lu) |
|---|---|
| Odoo.sh exige un abonnement Enterprise | [264] |
| Odoo Online refuse les modules spécifiques et OCA | [265] |
| Le point de vente fonctionne temporairement hors ligne | [246] |
| `l10n_cm` (SYSCOHADA) s'installe d'office avec la comptabilité pour une société camerounaise ; TVA à 19,25 % | [200, 270] |
| Méthode « Mobile money » déclarée, inactive ; Flutterwave accepte le XAF | [267, 268] |
| Aucune localisation de paie camerounaise | [199] |
| Documents, Sign, Approbations, Helpdesk, Rendez-vous, Paie et Budget absents de Community | [252] |
| Budget Enterprise non bloquant ; `account_budget_oca` sans engagement | [260, 261] |
| Signature électronique d'Odoo Sign : niveau « simple » | [216] |
| Séquences à plages annuelles, journaux inaltérables, automatisations à échéance, plans analytiques, formulaires du site | [248] |
| SMS par crédits IAP | [255] |
| Application web installable | [247] |
| Versions OCA 18.0 : `base_tier_validation` 18.0.3.5.2 (Mature), `dms` 18.0.1.3.2 (Beta selon le README), `helpdesk_mgmt` 18.0.1.19.6, `mis_builder` 18.0.1.10.0, `payroll` 18.0.1.4.3, `report_qr` 18.0.1.0.0, `auditlog` 18.0.2.0.10, `base_user_role` 18.0.1.2.3, `mail_gateway_whatsapp` 18.0.2.2.2 | [250, 251, 253, 254, 257, 259, 262, 269, 271] |
| `base_geoengine` exige PostGIS | [266] |
| Fin du support standard d'Odoo 18 : septembre 2027 (prévu) | [272] |
| Ticket du point de vente avec QR natif vers le portail ; QR des rapports par `/report/barcode` | [273] |
| Maturité (README) et licences des modules OCA ; pas d'import de relevés dans Community ; `auth_totp_mail_enforce` natif | [274] |
| Modules AITE réutilisables : `aite_pos_credit`, `aite_slot_booking` | [256, 263] |

**Non vérifié (à confirmer)** :

- les API ou formats de Trésor Pay, SIGEC, SIM_ba et COLEPS ;
- l'acheminement des SMS d'Odoo au Cameroun ;
- les offres d'hébergement au Cameroun ;
- le régime de licence des utilisateurs du portail ;
- le comportement du point de vente après une longue coupure ;
- la disponibilité des modules OCA retenus dans la version d'Odoo qui succédera à la 18 ;
- les faits juridiques camerounais encore « à confirmer » (voir l'étude et `SOURCES.md`).
