# Volet F — Cadre du numérique, initiatives existantes et références Odoo pour le secteur public

*Dossier de recherche pour la digitalisation d'une mairie camerounaise avec Odoo 18. Rédigé le 14/12/2026.*

> **Contre-vérification du 14/12/2026.** Ce dossier a été relu et corrigé sur place ; les
> corrections sont signalées par « *[CV]* » et le tableau des verdicts figure en fin de fichier
> (§ 8). Côté **Odoo, OCA et dépôt AITE-HOUSE**, chaque fait a été **relu indépendamment** dans le
> code et la documentation (texte lu). Côté **droit camerounais**, la contre-vérification **n'a pu
> lire aucun texte primaire** : le quota de recherches web de la session était épuisé dès la
> première requête, et `cio-mag.com`, `www.spm.gov.cm`, `www.investiraucameroun.com` et
> `lavoixdesentreprises.info` ne se résolvent pas dans la session (hôtes à autoriser). Les
> verdicts juridiques reposent sur la cohérence interne, le recoupement avec les volets A à E et
> les connaissances générales du vérificateur, toujours signalées comme telles.

> **Limites de méthode, à lire en premier.**
>
> 1. **Recherche web épuisée.** Le quota de recherches web de la session (200 recherches, partagé
>    par tous les agents du workflow) était **déjà consommé** au démarrage de ce volet. Aucune des
>    recherches prévues sur les lois n° 2010/012, 2010/021 et 2024/017, ni sur la stratégie
>    « Cameroun numérique 2020 », n'a pu être lancée.
> 2. **Hôtes bloqués.** Les lectures directes ont échoué, faute de résolution DNS dans la session,
>    pour `www.art.cm` (PDF de la loi n° 2010/012), `droitmediasfinance.com` et
>    `www.digitalbusiness.africa` (loi n° 2024/017 et Autorité de protection), et `camgovca.cm`
>    (textes sur la certification électronique). Les volets A à D signalent aussi comme bloqués
>    `minddevel.gov.cm`, `prc.cm`, `spm.gov.cm`, `impots.cm`, `bunec.cm` et `juriafrica.com`.
>    Pour lever ces limites, il faut ajouter ces domaines aux hôtes autorisés de l'environnement
>    et relancer le volet.
> 3. **Ce qui a pu être lu.** Le dépôt **GitHub** était accessible par git. Ont été lus en source
>    primaire : le code source d'Odoo 18 Community installé à `/home/user/odoo18` (localisation
>    `l10n_cm`, `l10n_syscohada`, moyens de paiement), la documentation officielle Odoo 18
>    (`odoo/documentation`, branche 18.0) et les dépôts OCA en branche 18.0 (`dms`,
>    `account-budgeting`, `helpdesk`, `server-ux`, `knowledge`, `mis-builder`, `geospatial`,
>    `social`, `l10n-france`, `field-service`, `web-api`, `website`). Ces faits sont classés
>    **« texte lu »**. Les fichiers téléchargés sont rangés sous `telechargements/` (un dossier par
>    dépôt) et n'ont jamais été exécutés.
> 4. **Faits juridiques camerounais.** Ils sont **repris des volets A, B, C et D** de la même
>    campagne, qui les ont trouvés par moteur de recherche. Ils sont classés « source secondaire »
>    avec la mention *(relayé, non relu ici)*. Tout ce qui vient de connaissances générales, sans
>    source retrouvée dans cette session, est classé **« à confirmer »**, qu'il s'agisse d'un
>    numéro d'article, d'un taux, d'un nom d'autorité ou d'un chiffre. **Aucun article des lois
>    numériques camerounaises n'a été lu dans ce volet.** Les citations « entre guillemets »
>    d'articles camerounais demandées par le cahier des charges n'ont donc pas pu être produites.
>    Seules les sources Odoo et OCA sont citées mot pour mot.

---

## 1. Synthèse

1. Le socle juridique du numérique camerounais tient en trois lois du **21/12/2010** : la loi
   n° 2010/012 sur la **cybersécurité et la cybercriminalité** (preuve électronique, certification,
   ANTIC autorité de certification racine), la loi n° 2010/013 sur les communications
   électroniques (*à confirmer*) et la loi n° 2010/021 sur le **commerce électronique** (écrit et
   signature électroniques, contenu *à confirmer*). S'y ajoute la **loi n° 2024/017 du 23/12/2024
   sur la protection des données à caractère personnel**, applicable depuis le **23/06/2026** après
   un moratoire de 18 mois. Elle crée une Autorité de protection et soumet certains traitements à
   **autorisation préalable** [F1][F2][F3][F4]. *[CV] Date du 23/06/2026 : deux sources
   secondaires concordantes et calcul cohérent (23/12/2024 + 18 mois), mais l'article final n'a pas
   été lu : il reste **à confirmer** s'il s'agit de l'entrée en vigueur de la loi ou de la fin d'un
   délai de mise en conformité. Il reste aussi à vérifier qu'aucun texte de 2024-2026 n'a modifié
   ou remplacé la loi n° 2010/012.*
2. Pour une mairie, la loi de 2024 est **la contrainte la plus structurante** du projet. État civil,
   fichier des contribuables, usagers, agents : tout doit être cartographié et déclaré ou autorisé.
   L'hébergement et les transferts hors du Cameroun restent à arbitrer, leurs règles étant *à
   confirmer* [F3][F4].
3. La **signature électronique** des actes communaux (arrêtés, délibérations, actes d'état civil)
   n'a **aucune base confirmée**. Odoo Sign produit une signature électronique **simple** et sa
   documentation n'a pas de page pour le Cameroun (*[CV]* elle en a pour **51 pays**, dont 8
   africains : Algérie, Angola, Égypte, Éthiopie, Kenya, Maroc, Nigeria, Afrique du Sud). Par
   défaut, on signe sur papier et on archive le scan [F2][F20].
4. L'État a déjà installé des **plateformes obligatoires** que la mairie ne doit pas dupliquer :
   **Trésor Pay** pour le paiement des recettes publiques (arrêté n° 080/CAB/PM du 28/05/2025),
   **COLEPS** pour la passation des marchés (exclusive pour les CTD dès 2025), **SIGEC/SANEC** du
   BUNEC pour l'état civil, **SIM_ba** pour la chaîne budgétaire des communes et **PROBMIS** côté
   État [F5][F6][F7][F8][F9]. *[CV] Trésor Pay : l'application aux **communes** se déduit de la
   formule « autres entités publiques » de l'arrêté ; elle n'est écrite telle quelle dans aucune
   source lue (même constat au volet B) : **à confirmer** auprès du Trésor ou du receveur.*
5. Ces initiatives communales restent **embryonnaires**. Seuls 60 à 64 centres d'état civil
   principaux sur 432 sont informatisés. **68,5 % des CTD n'ont pas de réseau informatique
   structuré**. Le programme **DIGI-CoR** (92 milliards de FCFA, environ 163 M USD) cherche son
   financement, et Trésor Pay ne relie que 17 administrations en 2025 [F7][F10][F11][F5].
6. Le **mobile money** (MTN MoMo, Orange Money) sert déjà à payer les impôts (DGI) et les recettes
   publiques (Trésor Pay). Pour une commune, l'encaissement doit aboutir **sur le compte du
   receveur** (séparation ordonnateur/comptable) et passer par Trésor Pay ou y être raccordé
   [F5][F12].
7. Côté Odoo 18 Community, le moyen de paiement « Mobile money » **existe** : il est déclaré pour le
   Cameroun et le XAF et porté par le fournisseur **Flutterwave**. Il est désactivé par défaut.
   Aucun connecteur MTN ou Orange natif n'existe, et aucun connecteur Trésor Pay [F21][F22].
   *[CV] Nuance (texte lu) : « Mobile money » ne figure **pas** parmi les méthodes que Flutterwave
   active d'office (`DEFAULT_PAYMENT_METHOD_CODES` : card, mpesa, visa, mastercard, amex,
   discover) ; il faut l'activer à la main. Odoo transmet alors `payment_options = "mobile_money"`
   à Flutterwave : que ce code ouvre bien MTN MoMo et Orange Money en XAF au Cameroun est **à
   tester en bac à sable**. Le choix d'un agrégateur reste subordonné au raccordement Trésor Pay
   (point 4).*
8. **l10n_cm** (Odoo 18) installe le plan **SYSCOHADA** des entreprises (ou **SYSCEBNL** des
   associations) et la TVA à 19,25 %. Elle **ne couvre pas la comptabilité publique locale**
   (nomenclature budgétaire et comptable des CTD). Le plan est à reconstruire, avec un budget par
   programme en comptabilité analytique [F23][F24][F25].
9. Pour combler les manques de Community, l'OCA propose en **18.0** la GED (`dms`), le budget
   (`account_budget_oca`), les circuits de validation (`base_tier_validation`), un service
   d'assistance avec portail (`helpdesk_mgmt`, `website_helpdesk_mgmt`), le reporting (`mis_builder`)
   et la cartographie (`base_geoengine`, `web_view_leaflet_map`). En Enterprise, ce sont Documents,
   Sign, Approvals, Helpdesk, Appointment et Budget [F26]–[F33]. *[CV] Deux contraintes
   d'hébergement : `base_geoengine` exige **PostGIS** (README et `pre_init_hook: init_postgis`,
   texte lu) ; les modules OCA et spécifiques ne s'installent pas sur **Odoo Online** (SaaS), seulement
   sur Odoo.sh ou un serveur propre (connaissance générale, **à confirmer** sur odoo.com).*
10. Contraintes terrain : électricité instable, connectivité inégale hors des grandes villes,
    faibles compétences numériques des agents. La solution doit être **web légère**, utilisable sur
    mobile, avec un hors-ligne partiel (le point de vente Odoo fonctionne hors ligne) et une
    formation lourde. Ces contraintes sont relevées par les sources des volets A et C ; les
    chiffres précis sont *à confirmer* [F10][F13].

---

## 2. Cadre juridique

| # | Texte (numéro, date) | Objet | Statut | URL | Niveau |
|---|---|---|---|---|---|
| L1 | **Loi n° 2010/012 du 21/12/2010** relative à la cybersécurité et à la cybercriminalité au Cameroun | Sécurité des réseaux et systèmes d'information, preuve électronique, certification électronique, infractions ; l'**ANTIC** y est « autorité de certification racine » et autorité de certification de l'administration | En vigueur (modifications *à confirmer*) | https://www.art.cm/sites/default/files/documents/loi_2010-012_cybersecurite_cybercriminalite.pdf (bloqué) ; https://antic.cm/index.php/fr/cybersecurite/cybercriminalite/96-l-agence | source secondaire (relayé par le volet C, non relu ici) |
| L2 | **Loi n° 2010/021 du 21/12/2010** régissant le commerce électronique au Cameroun | Commerce électronique, écrit et signature électroniques, contrats en ligne (contenu exact *à confirmer*) | En vigueur (*à confirmer*) | https://camgovca.cm/fr/reglementation-politique/lois-et-reglements.html (bloqué) | à confirmer |
| L3 | Loi n° 2010/013 du 21/12/2010 régissant les communications électroniques (modifiée en 2015, *à confirmer* ; *[CV]* par la loi n° 2015/006 du 20/04/2015 selon les connaissances générales du vérificateur, non lue) | Opérateurs, régulateur (ART), interconnexion | En vigueur (*à confirmer*) | — | à confirmer |
| L4 | **Loi n° 2024/017 du 23/12/2024** relative à la protection des données à caractère personnel | Autorité de protection, **autorisation préalable** de certains traitements, données sensibles, droits des personnes | **Applicable depuis le 23/06/2026** (moratoire de 18 mois) ; décret d'application et nomination de l'Autorité *à confirmer* | https://droitmediasfinance.com/index.php/actualites/droit-tech-fintech/1297-... (bloqué) ; https://www.digitalbusiness.africa/cameroun-lautorite-de-protection-des-donnees-a-caractere-personnel-creee/ (bloqué) ; https://cio-mag.com/?p=59861 | source secondaire (relayé par les volets B et C) |
| L5 | Texte créant l'**Autorité de protection des données à caractère personnel** (dénomination, numéro et date *à confirmer*) | Contrôle, autorisations, sanctions | Annoncée comme « créée » par Digital Business Africa | voir L4 | à confirmer |
| L6 | Décret portant création et organisation de l'**ANTIC** (n° 2002/092 du 08/04/2002, réorganisé ensuite : *à confirmer* ; *[CV]* piste : décret n° 2012/180 du 10/04/2012 portant organisation et fonctionnement de l'ANTIC, connaissance générale non lue) | Agence nationale des TIC : régulation de la sécurité, certification électronique (CamGovCA, *à confirmer*), audits de sécurité | En vigueur (*à confirmer*) | https://antic.cm | à confirmer |
| L7 | **Loi n° 2024/016 du 23/12/2024** sur l'enregistrement des faits d'état civil | Fichier national, **UPIN**, actes électroniques, **centres entièrement informatisés (art. 70)**, automatisation avec signature numérique (art. 80, contenu *à confirmer*) | En vigueur ; textes d'application non retrouvés | impots.cm (PDF, bloqué) ; juriafrica | source secondaire (relayé par le volet C) |
| L8 | Ordonnance n° 81/02 du 29/06/1981 et loi n° 2011/011 du 06/05/2011 (état civil) | Ancien régime de l'état civil | **Remplacées** par L7 (*à confirmer* pour l'abrogation expresse) | — | source secondaire (volet C) |
| L9 | **Loi n° 2024/001 du 24/07/2024** régissant les archives | Archives publiques « inaliénables, insaisissables, intangibles et imprescriptibles » ; délais de communication ; 18 mois de mise en conformité | En vigueur ; **abroge la loi n° 2000/010** selon la DGB (article d'abrogation non lu). *[CV]* « Intangibles » interdit d'altérer un document d'archives ; cela n'interdit pas, en soi, l'élimination réglementée des archives courantes et intermédiaires à l'échéance de leur durée de conservation. Règles de tri, d'élimination et de valeur probante d'une copie numérique : **à confirmer** dans la loi et ses textes d'application | https://www.juriafrica.com/lex/loi-2024-001-24-juillet-2024-55989.htm ; https://www.dgb.cm/la-gestion-des-archives-relookee/ | source secondaire (relayé par le volet D) |
| L10 | Loi n° 2000/010 du 19/12/2000 régissant les archives, et décret n° 2001/958/PM du 01/11/2001 | Le décret prévoit qu'un document d'archives ne perd pas sa valeur probante du seul fait de son support électronique | Loi **abrogée** par L9 (*à confirmer*) ; décret : statut *à confirmer* | https://www.camerlex.com/cameroun-loi-n-2000010-19-decembre-2000-regissant-archives/ | à confirmer |
| L11 | **Arrêté n° 080/CAB/PM du 28/05/2025** instituant la plateforme **TRESOR PAY** | Recouvrement des recettes et paiement des dépenses de l'État « et des autres entités publiques » par voie électronique ; délai de 3 mois ; fermeture progressive des plateformes non connectées | En vigueur ; *[CV]* application aux CTD **déduite** de « autres entités publiques », **à confirmer** | https://www.spm.gov.cm/site/?q=fr%2Fcontent%2Farrete-n%C2%B0-080cabpm-du-28-mai-2025-instituant-une-plateforme-%C3%A9lectronique-d%C3%A9nomm%C3%A9e-tresor-pay ; https://tresorpublic.cm/fr/faq | source secondaire (relayé par les volets A et B) |
| L12 | Décret n° 2018/366 du 20/06/2018 portant Code des marchés publics ; décret de janvier 2018 sur la passation électronique (n° 2018/0002/PM, *à confirmer*) | Passation des marchés ; base de **COLEPS** | En vigueur | ARMP ; SPM | source secondaire (volet D) |
| L13 | **Arrêté n° 333/A/MINMAP/CAB du 27/12/2024** | Passation **exclusivement électronique** sur COLEPS : CTD dès 2025, tous les maîtres d'ouvrage en 2027 (*[CV]* le volet D cite une phase intermédiaire en 2026 : sous-préfectures, établissements publics, projets) | En vigueur (phases divergentes selon les sources ; arrêté non lu) | https://www.investiraucameroun.com/gestion-publique/1401-21562-marches-publics-plus-de-200-administrations-astreintes-a-la-passation-exclusive-par-voie-electronique | source secondaire (volet D) |
| L14 | **Loi n° 2019/024 du 24/12/2019** portant Code général des CTD | Cadre des communes ; abroge les lois de décentralisation de 2004 (2004/017, 2004/018, 2004/019) et la loi n° 2009/011 (*[CV]* ne pas y ajouter la loi n° 2009/019 sur la fiscalité locale : selon les volets A et B, elle n'a été abrogée que par la loi n° 2024/020, L16 ; à confirmer sur les deux articles d'abrogation) | En vigueur ; *[CV]* numéro de l'article d'abrogation non lu | minddevel.gov.cm (bloqué) | source secondaire (volet A) |
| L15 | Loi n° 2004/017, loi n° 2004/018 et loi n° 2004/019 du 22/07/2004 (décentralisation, communes, régions) | — | **Abrogées** par L14 | FAOLEX | source secondaire (volet A) |
| L16 | **Loi n° 2024/020 du 23/12/2024** portant fiscalité locale ; arrêté conjoint n° 0043/AC/MINDDEVEL/MINFI du 15/05/2026 (USFL) | Émission et recouvrement des impôts locaux confiés à la DGI ; commune limitée au suivi (USFL) ; collecte transitoire de redevances « dans l'attente de la finalisation du dispositif de digitalisation » | En vigueur (mise en œuvre progressive) ; **abroge la loi n° 2009/019** | volet B | source secondaire (volet B) |
| L17 | Règlement CEMAC relatif aux services de paiement (n° 04/18/CEMAC/UMAC/COBAC du 21/12/2018, *à confirmer* ; *[CV]* intitulé « relatif aux services de paiement dans la CEMAC » selon les connaissances générales du vérificateur, non lu) | Cadre de la monnaie électronique (mobile money) dans la zone CEMAC | *À confirmer* | — | à confirmer |
| L18 | Plan stratégique « **Cameroun numérique 2020** » (MINPOSTEL, 2016, *à confirmer*) et Stratégie nationale de développement **SND30** (2020-2030, volet numérique, *à confirmer*) | Documents de politique publique (e-gouvernement, infrastructures, compétences) | Échu en 2020 ; texte de suite *à confirmer* | — | à confirmer |
| L19 | Schéma directeur d'informatisation de l'état civil (SDIEC, 2018) et **PSMSEF 2025-2029** (BUNEC) | Informatisation de l'état civil (SIGEC) | Documents de politique en cours | https://edea.cm/wp-content/uploads/2025/09/PSMSEF-ETAT-CIVIL-2025-2029.pdf | source secondaire (volet C) |

**Textes abrogés ou remplacés à retenir.** Lois de décentralisation de 2004 → CGCTD (2019).
Loi n° 2009/011 (régime financier des CTD) → CGCTD. Loi n° 2009/019 (fiscalité locale) → loi
n° 2024/020. Loi n° 2000/010 (archives) → loi n° 2024/001. Ordonnance n° 81/02 et loi n° 2011/011
(état civil) → loi n° 2024/016 [volets A à D].

---

## 3. Fonctionnement détaillé (sous forme de processus)

### 3.1 Acteurs du numérique public

| Acteur | Rôle pour une mairie | Source | Niveau |
|---|---|---|---|
| **MINPOSTEL** | Politique du numérique, stratégie e-gouvernement | — | à confirmer |
| **ANTIC** | Sécurité des systèmes d'information publics ; **autorité de certification racine** et autorité de certification de l'administration (L1) ; audits de sécurité | antic.cm ; volet C | source secondaire (volet C) |
| **ART** | Régulation des télécommunications (opérateurs, mobile money côté télécoms) | — | à confirmer |
| **Autorité de protection des données personnelles** (L4/L5) | Reçoit les déclarations, délivre les **autorisations préalables**, contrôle, sanctionne | volets B et C | source secondaire (nom et procédure *à confirmer*) |
| **MINDDEVEL** | Tutelle des CTD ; « Code des CTD digitalisé » ; porte le programme DIGI-CoR (rattachement *à confirmer*) | volet A [S5][S66] | source secondaire |
| **MINFI / Trésor / DGI / DGB** | Trésor Pay, sous-compte du CUT pour les fonds des CTD, paiement des impôts par mobile money, PROBMIS | volet B | source secondaire |
| **BUNEC** | Seul maître des logiciels d'état civil : **SIGEC** (saisie) et **SANEC** (reprise des registres anciens) ; fichier national | volet C | source secondaire |
| **MINMAP / ARMP** | **COLEPS** (passation électronique obligatoire) | volet D | source secondaire |
| **PNDP / AIMF** | Déploiement de **SIM_ba** (budget et comptabilité) : 53 communes pilotes en 2012, puis 276 autres | volets A et B | source secondaire |
| **FEICOM** | Péréquation et financement des CTD (financeur possible du projet, *à confirmer*) | volet B | source secondaire |
| **CAMTEL** | Opérateur public : fibre optique, centres de données nationaux (*à confirmer*) | — | à confirmer |
| **MTN, Orange** | Mobile money (MoMo, Orange Money) | volet B | source secondaire |
| **Agrégateurs** | Raccordement d'un site à plusieurs portefeuilles mobiles (Flutterwave, présent dans Odoo ; d'autres acteurs locaux existent, noms *à confirmer*) | code Odoo [F21] | texte lu (pour Flutterwave) |

### 3.2 Processus N1 — Mettre un traitement de données en conformité (loi n° 2024/017)

*Étapes reconstituées à partir de la logique de la loi telle que la décrivent les volets B et C ;
les obligations précises (formulaires, délais, DPO, notification des violations) sont **à
confirmer** dans le texte.*

| Étape | Qui | Quoi | Document | Niveau |
|---|---|---|---|---|
| 1 | Secrétaire général (responsable de traitement pour le maire, *à confirmer*) | Inventorier les traitements : état civil (service), contribuables (USFL), usagers (courrier, demandes), agents (RH, paie), vidéosurveillance éventuelle | Registre des traitements | à confirmer |
| 2 | SG et prestataire | Classer les données : sensibles (santé, *probablement* état civil ou identifiants, *à confirmer*), ordinaires | Cartographie | à confirmer |
| 3 | Maire | Déclarer, ou demander l'**autorisation préalable**, auprès de l'Autorité | Dossier de demande | source secondaire (principe) / à confirmer (forme) |
| 4 | Prestataire | Choisir et justifier l'hébergement (au Cameroun ou à l'étranger : règles de transfert *à confirmer*) | Note d'architecture | à confirmer |
| 5 | Commune | Informer les personnes (mentions sur les formulaires, affichage au guichet, page du portail) | Mentions d'information | à confirmer |
| 6 | Commune | Sécuriser : droits par rôle, journalisation, sauvegardes, chiffrement | Politique de sécurité | à confirmer |
| 7 | Commune | Traiter les demandes d'accès et de rectification ; notifier les violations (délai *à confirmer*) | Registre des demandes et incidents | à confirmer |

### 3.3 Processus N2 — Encaisser une redevance communale par mobile money

| Étape | Qui | Quoi | Document / outil | Niveau |
|---|---|---|---|---|
| 1 | Usager (commerçant de marché, demandeur de permis…) | Reçoit un avis ou un titre de recette | Avis, référence unique | source secondaire (volet B) |
| 2 | Usager | Paie par **Trésor Pay** (code unique, Mobile Money, dépôt CAMPOST, virement) | Quittance imprimable Trésor Pay | source secondaire (volet B) [F5] |
| 3 | Receveur municipal (comptable, MINFI) | Constate l'encaissement sur le compte du Trésor (sous-compte CUT) | Relevé | source secondaire (volet B) |
| 4 | Ordonnateur (régie, USFL) | Rapproche titre et paiement ; suit les restes à recouvrer | Tableau de suivi | source secondaire (volet B) |

*Pour les impôts locaux, ce circuit appartient désormais à la DGI* (codes USSD relevés : MTN MoMo
`*206*1#`, Orange Money `#150*3*4*2#`) [F12]. *Une passerelle « maison » non raccordée à Trésor Pay
expose la commune à la « fermeture progressive des plateformes non connectées »* (L11) [F5].

### 3.4 Processus N3 — Faire signer et archiver un acte communal

| Étape | Qui | Quoi | Valeur juridique | Niveau |
|---|---|---|---|---|
| 1 | Service rédacteur | Projet d'arrêté ou de décision dans le système | Aucune (brouillon) | — |
| 2 | Chef de service puis SG | Visas électroniques successifs (parapheur) | Interne : trace de validation | texte lu (capacité Odoo : `base_tier_validation`) [F28] |
| 3 | Maire ou adjoint délégataire | **Signature manuscrite** sur l'original papier | Valeur pleine | source secondaire (volets A et D : signature électronique non confirmée) |
| 4 | Bureau du courrier | Numérotation, enregistrement, transmission au préfet contre accusé de réception (art. 74 CGCTD) | Le dépôt physique reste la règle tant qu'aucun texte n'autorise la voie électronique | source secondaire (volet A) / à confirmer |
| 5 | Archives | Scan dans la GED, original conservé (archives publiques « intangibles », L9) | La copie numérique est une copie de travail ; sa valeur probante dépend des textes d'application de L9 | source secondaire (volet D) / à confirmer |

*Option future : une signature électronique **qualifiée**, avec un certificat de l'autorité de
certification de l'administration (ANTIC, L1), pourrait remplacer l'étape 3 pour certains actes.
Conditions, coût et interopérabilité avec Odoo : **à confirmer** auprès de l'ANTIC.*

### 3.5 Processus N4 — Enregistrer un fait d'état civil (rappel du volet C)

Formation sanitaire ou parents → secrétaire d'état civil → officier (maire ou adjoint) → registre
(ou **SIGEC** dans un centre informatisé) → BUNEC (fichier national, **UPIN**). L'acte n'existe que
dans le registre ou le fichier national : **Odoo ne peut pas être un registre d'état civil**
[F7].

### 3.6 Processus N5 — Passer un marché public (rappel du volet D)

Expression du besoin → plan de passation → publication et procédure **sur COLEPS** (obligatoire
pour les CTD dès 2025) → attribution → exécution, réception, décomptes. Odoo peut préparer l'amont
et suivre l'aval, **sans doubler COLEPS** [F6]. *Le projet de digitalisation lui-même sera
probablement un marché public de la commune, au-delà du seuil de 5 M FCFA des commissions (volet
D).*

### 3.7 Processus N6 — Héberger et exploiter la plateforme

| Option | Avantages | Risques / points à confirmer |
|---|---|---|
| Serveur local à la mairie | Données sur place, pas de transfert | Électricité (onduleur, groupe), sauvegardes hors site, compétences d'exploitation |
| Centre de données national (CAMTEL, *à confirmer*) | Souveraineté, conformité probable à L4 | Offre, prix et SLA *à confirmer* |
| Cloud privé d'un hébergeur au Cameroun | Compromis | Certification et sécurité (audit ANTIC ?) *à confirmer* |
| Odoo Online / Odoo.sh (hors Cameroun) | Exploitation simplifiée, mises à jour | **Transfert hors du Cameroun** de données sensibles : autorisation *à confirmer* (L4) ; dépendance à la connexion internationale. *[CV]* **Odoo Online exclut les modules OCA et spécifiques** (connaissance générale, *à confirmer*) : seule Odoo.sh reste possible pour ce projet ; disponibilité de PostGIS sur Odoo.sh (pour `base_geoengine`) *à confirmer* |

### 3.8 Ce que fournit Odoo 18 (lu dans le code et la documentation)

| Besoin public | Odoo 18 Community (lu) | Odoo 18 Enterprise | OCA 18.0 (lu) |
|---|---|---|---|
| Comptabilité | `account` + `l10n_cm` : modèle « SYSCOHADA for Companies » (`code_digits: 6`), TVA vente par défaut `tva_sale_19_25` (19,25 %) ; variante `cm_syscebnl` « SYSCEBNL for Associations » [F23][F24] | idem + rapports | `account-financial-reporting`, `mis_builder` [F31] |
| Budget | **absent** de l'arborescence Community lue | `account_budget` (deviné à partir de l'exclusion déclarée par le module OCA : `"excludes": ["account_budget"]`) [F27] ; documentation : budgets analytiques avec colonnes « Committed » et « Achieved » [F25] | `account_budget_oca` 18.0.1.4.0 ; `mis_builder_budget` [F27][F31] |
| GED / archives | pièces jointes seulement | Documents (absent de Community, lu) | `dms` 18.0.1.3.2, `dms_auto_classification`, `dms_user_role` [F26] ; `document_page`, `document_page_approval` [F30] |
| Parapheur / visas | — | Approvals, Sign (absents de Community, lu) | `base_tier_validation` 18.0.3.5.2, avec délégation et transfert [F28] |
| Signature | — | Sign : signature électronique **simple** [F20] | — |
| Demandes des usagers | `portal`, `website`, `survey`, `mail` | Helpdesk, Appointment | `helpdesk_mgmt`, `helpdesk_mgmt_sla`, `website_helpdesk_mgmt`, `helpdesk_type`, `helpdesk_motive` [F29] |
| Paiement en ligne | `payment` : méthode « Mobile money » pour `base.cm` en `XAF`, désactivée par défaut ; fournisseur `payment_flutterwave` (XAF accepté) [F21][F22]. *[CV]* Méthode absente des méthodes activées d'office par Flutterwave : activation manuelle, comportement réel à tester | idem | — |
| Terrain / carte | `base_geolocalize` ; point de vente avec mode hors ligne | Field Service | `fieldservice*` (18.0.5.15.0), `base_geoengine` (18.0.1.2.4, *[CV]* **exige PostGIS**), `web_view_leaflet_map` (18.0.1.1.2) [F32][F33][F42] |
| SMS | `sms` (via IAP, crédits Odoo) [F34] | idem | `mail_gateway_whatsapp`, `mail_gateway_telegram` [F35] |
| Interopérabilité (Trésor Pay, SIGEC, COLEPS) | API XML-RPC/JSON-RPC | idem | `endpoint`, `webservice` (web-api), `rest-framework` [F36] |
| Mobile / PWA | manifeste `/web/manifest.webmanifest` (application installable) [F37] | Application mobile | — |

**Référence publique vérifiée :** la seule trace d'usage d'Odoo par le secteur public trouvée
dans les sources lues est le module OCA `l10n_fr_chorus_account` (« Generate Chorus-compliant
e-invoices and transmit them »). Il raccorde Odoo à la plateforme française de facturation aux
entités publiques ; il s'agit donc d'une interopérabilité, **pas** d'une gestion de collectivité
[F38]. *[CV] Correction : la documentation Odoo 18 mentionne aussi la facturation électronique
**B2G** (entreprise vers administration) pour de nombreux pays (Autriche, Belgique, Croatie,
Danemark, Estonie, Finlande, Irlande, Colombie…) : ce sont toujours des interopérabilités côté
fournisseur, jamais une gestion de collectivité ; le constat de fond tient.* La documentation Odoo
Sign consacre une page à la légalité au **Maroc** (loi n° 53-05), pas au Cameroun [F20] (*[CV]* et
à 50 autres pays, dont 7 autres pays africains ; aucune pour un pays de la CEMAC). **Aucune référence de commune ou d'administration sous Odoo** (Afrique
francophone, Maroc, Sénégal, Côte d'Ivoire, Belgique, France) n'a pu être vérifiée dans cette
session : *à confirmer* (piste : catalogue clients d'Odoo SA filtré sur « administration
publique », partenaires Odoo du Maroc et du Sénégal, OCA Days).

---

## 4. Problèmes et irritants constatés

| # | Irritant | Constat (source) | Valeur de la digitalisation | Niveau |
|---|---|---|---|---|
| I1 | **Fracture numérique des CTD** | « 68,5 % des CTD sans réseau informatique structuré » ; DIGI-CoR (92 milliards de FCFA, environ 163 M USD) en recherche de financement [F10][F11] | Solution web légère, peu de postes, mobile d'abord | source secondaire (volet A) |
| I2 | **Outil budgétaire inadapté et double saisie** | SIM_ba « se révèle insuffisant pour répondre aux exigences de la réforme du budget-programme », utilisé « en monoposte » ; recette municipale sur « des applications développées localement, sans aucune interface entre les deux comptabilités » [F9]. *[CV]* Le constat « sans interface » vient d'une étude CVUC/**MINATD**, donc antérieure à la scission de 2018 (création du MINDDEVEL) : il est peut-être **périmé**, à reconfirmer auprès du receveur | Plateforme unique avec rôles cloisonnés ordonnateur / receveur, ou interface | source secondaire (volet B) |
| I3 | **Adoption faible des plateformes de l'État** | Trésor Pay : 16,2 milliards de FCFA en 2025 (*[CV]* le titre de la source dit « le cap des 16 milliards » ; le chiffre 16,2 n'a pas été relu : **à confirmer**) et **17 administrations** connectées malgré l'obligation à 3 mois ; COLEPS : 104 marchés attribués sur 7 800 programmés en 2021, 365 en 2024, 1 173 attribués en 2025 (*[CV]* chiffres repris du volet D, qui les tire de deux articles distincts [S87][S89], et non du seul article d'Investir au Cameroun) [F5][F6] | Préparer la commune à s'y raccorder (références, rapprochements) plutôt que les contourner | source secondaire (volets B et D) |
| I4 | **État civil peu informatisé** | « 60 des 432 centres principaux, soit un taux d'exécution de 13,9 % » ; 52 milliards de FCFA recherchés ; « le système […] reste encore manuel » [F7] | Accueil, index, suivi, statistiques, préparés pour le SIGEC | source secondaire (volet C) |
| I5 | **Archives dégradées, pas de politique d'archivage numérique** | Environ la moitié des souches d'état civil inexploitable (BUNEC) ; l'enquête Aristote ne trouve aucune politique de conservation des données des plateformes d'e-gouvernement [F14] | GED avec plan de classement et durées de conservation alignés sur la loi n° 2024/001 | source secondaire (volet D) |
| I6 | **Fuite des recettes de régie** | Tickets papier, faible capacité de recouvrement (recette municipale de Douala) [F12] | Quittances numérotées, paiement sans espèces, arrêté de caisse | source secondaire (volet B) |
| I7 | **Corruption de guichet** | CONAC : pots-de-vin pour obtenir la signature du maire, extorsion de commerçants [F15] | Demandes horodatées, file d'attente visible, paiement électronique | source secondaire (volet A) |
| I8 | **Vide sur la signature électronique des actes publics** | Aucune source ne confirme la valeur d'une signature électronique pour un arrêté, une délibération ou un acte d'état civil [F2][F20] | Parapheur électronique pour les visas, signature finale manuscrite | à confirmer |
| I9 | **Conformité « données personnelles » nouvelle** | Loi applicable depuis le 23/06/2026 ; Autorité et procédures récentes [F3][F4] | Registre des traitements, droits par rôle, journalisation intégrés dès la conception | source secondaire |
| I10 | **Électricité et connectivité** | Le volet C relève la fracture numérique, la faible littératie numérique et l'accès Internet limité (Ndiyun et Mukonza, 2025) ; les délestages électriques sont connus mais non chiffrés ici [F13] | Onduleurs, mode hors ligne (point de vente), synchronisation, SMS | source secondaire / à confirmer (chiffres) |
| I11 | **Projets pilotes isolés** | Douala : dépôt et suivi en ligne des actes d'urbanisme (logiciel OCI Urbanisme, juillet 2025) ; état civil informatisé à Yaoundé 1er, Dschang, Garoua II, Bikok [F16][F7] | Réutiliser les mêmes identifiants et référentiels pour une interconnexion future | source secondaire (volets C et D) |
| I12 | **Changement d'exécutif en 2027** | Élections municipales du 07/02/2027 [F17] | Projet documenté, propriété des données et des comptes au nom de la commune, pas du maire | source secondaire (volet A) |

---

## 5. Ce qui se prête à la digitalisation, et ce qui ne le peut pas

### 5.1 Processus digitalisables (avec la brique Odoo 18)

| # | Processus | Brique Odoo (C = Community, E = Enterprise, OCA) | Condition |
|---|---|---|---|
| D1 | **Courrier arrivée / départ et parapheur** (enregistrement, scan, imputation par le SG, visas, délais) | `mail` + module spécifique (C), `base_tier_validation` (OCA), `dms` (OCA) ; ou Documents, Approvals (E) | Signature finale manuscrite |
| D2 | **GED et archives** (plan de classement, durées, versements, prêts) | `dms`, `dms_auto_classification` (OCA) ; Documents (E) | Original papier conservé (L9) |
| D3 | **Demandes des usagers en ligne** (formulaires, suivi, délais, SLA) | `portal`, `website` (C) ; `helpdesk_mgmt`, `helpdesk_mgmt_sla`, `website_helpdesk_mgmt` (OCA) ; Helpdesk, Appointment (E) | Mentions d'information (L4) |
| D4 | **Budget par programme et exécution** (engagement → liquidation → mandat) | `account` + plan de comptes public à construire, comptabilité analytique (programme / action / activité), `account_budget_oca` (OCA) ou Budget (E), `mis_builder_budget` | Séparation ordonnateur / receveur ; position de la tutelle sur SIM_ba |
| D5 | **Régies et redevances** (marchés, parkings, abattoir, permis) | Point de vente (hors ligne), facturation, `payment` + mobile money | Raccordement à **Trésor Pay** ; fonds sur le compte du receveur |
| D6 | **Fichier des contribuables (USFL)**, géolocalisé | Contacts, `base_geolocalize`, `base_geoengine`, `web_view_leaflet_map` (OCA), Field Service (E) ou `fieldservice` (OCA) | Données personnelles (L4) |
| D7 | **Conseil municipal** (convocations, quorum, procès-verbaux, délibérations publiées) | Calendrier, `sms`, Site web, module spécifique | Registre papier coté et paraphé maintenu |
| D8 | **Tableau de bord du maire** et transparence | `spreadsheet_dashboard` (C), `mis_builder` (OCA), Site web | — |
| D9 | **Back-office de l'état civil** (accueil, rendez-vous, suivi des copies, stock de registres, statistiques) | module spécifique, `portal` | Jamais registre ; identifiant d'acte national prévu pour le SIGEC |
| D10 | **Amont et aval des marchés** (plan de passation, suivi des contrats et décomptes) | Achats, Projet (C) | Passation sur COLEPS |
| D11 | **Conformité « données personnelles »** (registre des traitements, demandes d'accès, incidents) | module spécifique léger, journal d'audit (`mail`/chatter) | — |

### 5.2 Ce qui ne peut pas (ou ne doit pas) être digitalisé dans Odoo

| # | Contrainte | Conséquence | Niveau |
|---|---|---|---|
| C1 | Acte d'état civil = registre ou fichier national du BUNEC (L7) | Odoo n'émet **aucun acte**, aucun UPIN, aucune signature d'acte | source secondaire (volet C) |
| C2 | Signature électronique non reconnue (à ce jour) pour les actes administratifs (L1, L2 *à confirmer*) ; Odoo Sign = signature simple [F20] | Pas de signature électronique d'arrêtés, de délibérations ou de permis sans avis juridique et certificat ANTIC | à confirmer / texte lu (Odoo) |
| C3 | Trésor Pay obligatoire (L11) | Pas de passerelle mobile money autonome pour les recettes publiques ; intégration Trésor Pay (API ? fichiers ?) **à confirmer** | source secondaire |
| C4 | Compétence fiscale de la DGI (L16) | Odoo suit les impôts locaux (USFL), il ne les émet pas et ne les recouvre pas | source secondaire (volet B) |
| C5 | COLEPS exclusif (L13) | Pas de passation dans Odoo | source secondaire (volet D) |
| C6 | Archives publiques « intangibles » (L9) | Numériser **sans détruire** les originaux (*[CV]* toute élimination suit la procédure légale de tri, à confirmer ; la GED ne vaut pas substitution) | source secondaire (volet D) |
| C7 | Autorisation préalable et transferts (L4) | Pas de mise en production de données sensibles (état civil, identifiants) avant la décision de l'Autorité ; hébergement hors du Cameroun à valider | source secondaire / à confirmer |
| C8 | Transmission au préfet par dépôt contre accusé de réception (art. 74 CGCTD) | Odoo trace la transmission, il ne la remplace pas | source secondaire (volet A) |

---

## 6. Questions à poser à la mairie cliente

**Données personnelles et sécurité**
1. La commune a-t-elle désigné un responsable (SG ? DPO ?) pour la loi n° 2024/017 ? A-t-elle déjà pris contact avec l'Autorité de protection ? Quels traitements existent déjà (fichiers Excel, logiciels) ?
2. Accepte-t-elle un hébergement hors du Cameroun (Odoo.sh / Odoo Online) ou exige-t-elle un hébergement local ou national (CAMTEL) ? Qui sera propriétaire du serveur, des comptes et du nom de domaine ?
3. A-t-elle déjà subi un audit de sécurité ANTIC, ou en a-t-elle reçu la demande ?

**Signature et actes**
4. Quels actes la commune voudrait-elle signer électroniquement ? Dispose-t-elle de certificats ANTIC (CamGovCA) ? Le préfet accepte-t-il déjà des transmissions électroniques ?

**Paiements**
5. La commune est-elle raccordée à **Trésor Pay** ? Qui détient les comptes marchands MoMo et Orange Money éventuels (commune, receveur, collecteur) ? Quelles recettes encaisse-t-elle encore après le 15/05/2026 ?
6. Le receveur municipal accepterait-il un rapprochement automatique (import de relevés Trésor Pay, MoMo, Orange Money) ?

**Outils existants**
7. Quels logiciels sont en place : SIM_ba (version, monoposte ou réseau), logiciel du receveur, SIGEC (la commune est-elle parmi les centres informatisés ?), COLEPS (qui a les accès ?), site web, messagerie ?
8. La commune est-elle concernée par DIGI-CoR, un projet PNDP, PNUD, UNICEF ou un projet de coopération décentralisée (équipement, connectivité) ?

**Terrain**
9. Électricité : fréquence et durée des coupures, onduleurs, groupe électrogène, panneaux solaires ?
10. Connectivité : fournisseur, débit, coût mensuel ; couverture 3G/4G sur les marchés et dans les centres secondaires d'état civil ?
11. Équipement : nombre de postes, imprimantes, scanners ; smartphones des collecteurs et agents de terrain ?
12. Compétences : agents à l'aise avec un ordinateur ? Existe-t-il un informaticien communal ? Langues de travail (français, anglais) ?

**Projet**
13. Financement (budget communal, FEICOM, PNDP, bailleur) et mode d'achat (marché public, seuil, COLEPS) ?
14. Édition Odoo souhaitée : Community + OCA (sans licence) ou Enterprise (Documents, Sign, Approvals, Helpdesk, Budget) ?
15. Calendrier face aux élections du 07/02/2027 : qui porte le projet côté administration (SG) pour assurer la continuité ?

---

## 7. Sources numérotées

*Date de consultation : 14/12/2026. Niveaux : **TL** = texte lu (source primaire lue dans cette
session) ; **SS** = source secondaire ; **SS-r** = source secondaire relayée par un autre volet de
la campagne, non relue ici ; **AC** = à confirmer.*

### 7.1 Sources primaires lues (Odoo, OCA)

| # | Source | URL / emplacement | Niveau |
|---|---|---|---|
| F20 | Documentation Odoo 18 — Sign, « Validity of electronic signatures » (« Odoo generates the first type, **simple electronic signatures**; these signatures are legally valid in the EU, as stated in the eIDAS regulation ») ; page « Odoo Sign legality in Morocco » (loi n° 53-05) ; *[CV]* 51 pages pays dans `sign/`, aucune pour le Cameroun ni la CEMAC ; identification forte itsme® limitée à la Belgique et aux Pays-Bas | https://github.com/odoo/documentation/blob/18.0/content/applications/productivity/sign.rst ; …/sign/morocco.rst | TL |
| F21 | Odoo 18 — `payment/data/payment_method_data.xml`, enregistrement `payment_method_mobile_money` (`active` False ; pays dont `base.cm` ; devises dont `base.XAF`) et `payment_provider_data.xml` (Flutterwave : card, mpesa, mobile_money…) | /home/user/odoo18/addons/payment/data/ (Odoo 18.0, commit 2b8691a3) | TL |
| F22 | Odoo 18 — `payment_flutterwave/const.py` (« SUPPORTED_CURRENCIES » contient `XAF` ; méthodes par défaut : card, mpesa, visa, mastercard, amex, discover) ; manifeste : « A Nigerian payment provider covering several African countries. » | /home/user/odoo18/addons/payment_flutterwave/ | TL |
| F23 | Odoo 18 — `l10n_cm/__manifest__.py` (« The Chart of Accounts is from SYSCOHADA. », dépend de `l10n_syscohada`, `auto_install`) ; `models/template_cm.py` (« SYSCOHADA for Companies », `code_digits: 6`, taxes par défaut `tva_sale_19_25` et `tva_purchase_good_19_25`) ; `template_cm_syscebnl.py` (« SYSCEBNL for Associations ») | /home/user/odoo18/addons/l10n_cm/ | TL |
| F24 | Odoo 18 — `l10n_cm/data/template/account.tax-cm.csv` (TVA 19,25 % sur ventes, biens et services ; 0 % export, import, exonéré) ; `l10n_syscohada` (1 135 lignes de comptes SYSCOHADA, 453 SYSCEBNL) | /home/user/odoo18/addons/l10n_cm/data ; …/l10n_syscohada/data/template | TL |
| F25 | Documentation Odoo 18 — Accounting, « Budgets » (budgets analytiques et financiers ; « Reset to Draft » / « Revise » ; colonnes « Committed » et « Achieved ») | https://github.com/odoo/documentation/blob/18.0/content/applications/finance/accounting/reporting/budget.rst | TL |
| F26 | OCA `dms` 18.0 — « Document Management System », version 18.0.1.3.2 ; modules `dms_auto_classification`, `dms_field`, `dms_user_role`, `hr_dms_field` | https://github.com/OCA/dms/tree/18.0 | TL |
| F27 | OCA `account-budgeting` 18.0 — `account_budget_oca` « Budgets Management », 18.0.1.4.0, `"excludes": ["account_budget"]`, auteurs « Odoo S.A., Odoo Community Association (OCA) » ; *[CV]* **aucun `development_status` déclaré** dans le manifeste (le « statut Beta » n'y figure pas ; c'est la valeur que l'OCA affiche par défaut, à confirmer sur le README) | https://github.com/OCA/account-budgeting/tree/18.0 | TL |
| F28 | OCA `server-ux` 18.0 — `base_tier_validation` (« Implement a validation process based on tiers. », 18.0.3.5.2), `_delegation`, `_forward`, `_formula` ; `date_range`, `sequence_reset_period` | https://github.com/OCA/server-ux/tree/18.0 | TL |
| F29 | OCA `helpdesk` 18.0 — `helpdesk_mgmt`, `helpdesk_mgmt_sla`, `website_helpdesk_mgmt`, `helpdesk_type`, `helpdesk_motive`, `helpdesk_mgmt_portal_follower` | https://github.com/OCA/helpdesk/tree/18.0 | TL |
| F30 | OCA `knowledge` 18.0 — `document_page`, `document_page_approval`, `attachment_preview`, `document_url` | https://github.com/OCA/knowledge/tree/18.0 | TL |
| F31 | OCA `mis-builder` 18.0 — `mis_builder`, `mis_builder_budget` | https://github.com/OCA/mis-builder/tree/18.0 | TL |
| F32 | OCA `geospatial` 18.0 — `base_geoengine`, `geoengine_partner`, `web_view_leaflet_map` | https://github.com/OCA/geospatial/tree/18.0 | TL |
| F33 | OCA `field-service` 18.0 — `fieldservice`, `fieldservice_route`, `fieldservice_geoengine`, `fieldservice_portal`… | https://github.com/OCA/field-service/tree/18.0 | TL |
| F34 | Odoo 18 — `sms/__manifest__.py` (dépend de `iap_mail` : envoi par crédits IAP) | /home/user/odoo18/addons/sms/ | TL |
| F35 | OCA `social` 18.0 — `mail_gateway_whatsapp`, `mail_gateway_telegram` | https://github.com/OCA/social/tree/18.0 | TL |
| F36 | OCA `web-api` 18.0 — `endpoint`, `endpoint_auth_api_key`, `webservice` ; dépôt `rest-framework` (branche 18.0 présente) | https://github.com/OCA/web-api/tree/18.0 | TL |
| F37 | Odoo 18 — `web/controllers/webmanifest.py`, route `/web/manifest.webmanifest` ; point de vente avec gestion hors ligne (`point_of_sale/static/src/app/navbar/`) | /home/user/odoo18/addons/web/ ; …/point_of_sale/ | TL |
| F38 | OCA `l10n-france` 18.0 — `l10n_fr_chorus_account` (« Generate Chorus-compliant e-invoices and transmit them… ») | https://github.com/OCA/l10n-france/tree/18.0 | TL |
| F39 | Odoo 18 Community — absence, dans `/home/user/odoo18/addons`, des modules `documents`, `sign`, `approvals`, `helpdesk`, `appointment`, `knowledge` et `account_budget` (applications Enterprise) | /home/user/odoo18/addons | TL (absence constatée) |
| F40 | Dépôt AITE-HOUSE — encaissement « MTN Mobile Money » / « Orange Money » déjà modélisé comme mode de paiement avec référence (`hotel_folio.py`) ; agrégateur à brancher (`aite_website_booking/controllers/main.py`, commentaire « Brancher ici un payment.provider (agrégateur OM / MoMo) ») | /home/user/AITE-HOUSE/addons/ | TL |
| F41 | Documentation Odoo 18 — liste des localisations fiscales (« Cameroon » présent, sans page dédiée) | https://github.com/odoo/documentation/blob/18.0/content/applications/finance/fiscal_localizations.rst | TL |
| F42 | *[CV]* OCA `geospatial` 18.0 — `base_geoengine/README.rst` (« PostGIS installed ») et `__manifest__.py` (`pre_init_hook: init_postgis`, dépendances Python `shapely`, `geojson`) | https://github.com/OCA/geospatial/tree/18.0/base_geoengine | TL |
| F43 | *[CV]* Versions relues des manifestes OCA 18.0 : `helpdesk_mgmt` 18.0.1.19.6 (Production/Stable), `website_helpdesk_mgmt` 18.0.1.0.0, `mis_builder_budget` 18.0.2.0.0 (Production/Stable), `base_tier_validation` 18.0.3.5.2 (Mature), `fieldservice` 18.0.5.15.0, `l10n_fr_chorus_account` 18.0.1.2.0 | dépôts OCA, branche 18.0 (clones du 14/12/2026) | TL |
| F44 | *[CV]* Odoo 18 — `payment_flutterwave/const.py` : `DEFAULT_PAYMENT_METHOD_CODES` sans `mobile_money` ; `PAYMENT_METHODS_MAPPING` ne traduit que `bank_transfer` ; `models/payment_transaction.py` envoie le code de méthode tel quel dans `payment_options` | /home/user/odoo18/addons/payment_flutterwave/ | TL |
| F45 | *[CV]* Documentation Odoo 18 — facturation électronique B2G (`customer_invoices/electronic_invoicing/*.rst` : Autriche, Belgique, Croatie, Danemark, Estonie, Finlande, Irlande, Colombie, etc.) | https://github.com/odoo/documentation/tree/18.0/content/applications/finance/accounting/customer_invoices/electronic_invoicing | TL |

### 7.2 Sources secondaires relayées par les volets A à D (non relues dans ce volet)

| # | Source | URL | Niveau |
|---|---|---|---|
| F1 | ANTIC — page « L'agence » (cybercriminalité) ; loi n° 2010/012 (PDF ART) | https://antic.cm/index.php/fr/cybersecurite/cybercriminalite/96-l-agence ; https://www.art.cm/sites/default/files/documents/loi_2010-012_cybersecurite_cybercriminalite.pdf | SS-r (volet C) |
| F2 | CAMGOVCA — lois et règlements (loi n° 2010/021) | https://camgovca.cm/fr/reglementation-politique/lois-et-reglements.html | AC (hôte bloqué) |
| F3 | Droit, Médias & Finance — « Cameroun : la loi sur la protection des données à caractère personnel entre en vigueur ce 23 juin 2026 » | https://droitmediasfinance.com/index.php/actualites/droit-tech-fintech/1297-cameroun-la-loi-sur-la-protection-des-donnees-a-caractere-personnel-entre-en-vigueur-ce-23-juin-2026 | SS-r (volet C) |
| F4 | Digital Business Africa — « L'Autorité de protection des données à caractère personnel créée » ; CIO Mag — loi n° 2024/017 | https://www.digitalbusiness.africa/cameroun-lautorite-de-protection-des-donnees-a-caractere-personnel-creee/ ; https://cio-mag.com/?p=59861 | SS-r (volets B et C) |
| F5 | SPM — arrêté n° 080/CAB/PM du 28/05/2025 (TRESOR PAY) ; Trésor public — FAQ ; La Voix des Entreprises (16 milliards de FCFA, 2025) ; Digital Business Africa (Trésor Pay obligatoire) | https://www.spm.gov.cm/site/?q=fr%2Fcontent%2Farrete-n%C2%B0-080cabpm-du-28-mai-2025-instituant-une-plateforme-%C3%A9lectronique-d%C3%A9nomm%C3%A9e-tresor-pay ; https://tresorpublic.cm/fr/faq ; https://lavoixdesentreprises.info/2026/10/11/finances-publiques-tresor-pay-franchit-le-cap-des-16-milliards-fcfa-de-recettes-en-2025/ ; https://www.digitalbusiness.africa/recettes-non-fiscales-au-cameroun-tresor-pay-devient-obligatoire-le-pm-limpose-et-donne-trois-mois-pour-son-application/ | SS-r (volets A et B) |
| F6 | Investir au Cameroun — passation exclusive sur COLEPS (arrêté n° 333 du 27/12/2024) ; chiffres COLEPS 2021 et 2025 | https://www.investiraucameroun.com/gestion-publique/1401-21562-marches-publics-plus-de-200-administrations-astreintes-a-la-passation-exclusive-par-voie-electronique | SS-r (volet D) |
| F7 | Financial Afrik (22/09/2026) ; Business & Finance International ; Digital Business Africa (Dschang, SIGEC, SANEC) ; PNUD (Est, août 2026) — informatisation de l'état civil | https://www.financialafrik.com/2026/09/22/cameroun-letat-recherche-environ-91-millions-usd-pour-digitaliser-letat-civil/ ; https://businessfinanceint.com/le-cameroun-cherche-52-milliards-de-fcfa-pour-digitaliser-letat-civil/ ; https://www.digitalbusiness.africa/cameroun-la-commune-de-dschang-delivre-ses-premiers-actes-de-naissance-informatises/ ; https://www.undp.org/cameroon/stories/dans-lest-du-cameroun-la-digitalisation-de-letat-civil-transforme-progressivement-lacces-lidentite-legale-bertoua-cameroun-aout-2026 | SS-r (volet C) |
| F8 | DGB — « PROBMIS : pour un système d'informations plus performant » ; Business & Finance International — PROBMIS (2026) | https://www.dgb.cm/probmis-pour-un-systeme-dinformations-plus-performant/ ; https://businessfinanceint.com/au-cameroun-la-nouvelle-plateforme-de-gestion-budgetaire-bloque-linvestissement-public/ | SS-r (volet B) |
| F9 | AIMF — modernisation de la chaîne budgétaire et comptable des communes (SIM_ba) ; News du Camer — « SIM_ba, un frein… » ; CVUC/MINATD — étude diagnostic des communautés urbaines ; PNDP — Échos n° 91 | https://www.aimf.asso.fr/actions/modernisation-de-la-chaine-budgetaire-et-comptable-des-communes-du-cameroun/ ; https://www.newsducamer.com/gestion-des-finances-locales-sim-_-ba-un-frein-a-larrimage-des-ctd-au-budget-programme/ ; https://www.cvuc-uccc.com/national/images/stories/fichiers/Rapport_final_Etude_diagnostic_des_CU.pdf ; https://www.pndp.org/documents/web_Les_Echos_PNDP_091.pdf | SS-r (volets A et B) |
| F10 | Afrimag — « DIGI-CoR : le Cameroun cherche 92 milliards FCFA pour révolutionner ses collectivités locales » | https://afrimag.net/administration-territoriale-digi-cor-le-cameroun-cherche-92-milliards-fcfa-pour-revolutionner-ses-collectivites-locales/ | SS-r (volet A) |
| F11 | Afrique IT News — « Cameroun : 163 millions de dollars pour accélérer la numérisation des collectivités locales » ; Digital Business Africa — « CTD : digitaliser pour moderniser » | https://afriqueitnews.com/tech-media/cameroun-163-millions-de-dollars-pour-accelerer-numerisation-collectivites-locales/ ; https://www.digitalbusiness.africa/cameroun-ctd-digitaliser-pour-moderniser/ | SS-r (volet A) |
| F12 | Digital Business Africa — la DGI simplifie le paiement des avis d'imposition via MTN MoMo, Orange Money et Trésor Pay | https://www.digitalbusiness.africa/cameroun-la-dgi-simplifie-le-paiement-des-avis-dimposition-via-mtn-momo-orange-money-otp-et-tresor-pay/ | SS-r (volet B) |
| F13 | R. K. Ndiyun et R. M. Mukonza, « Digital Transformation of Civil Registration System in Cameroon », *Journal of Digital Technologies and Law*, vol. 3, n° 1 (2025) | https://www.lawjournal.digital/jour/article/view/507 | SS-r (volet C) |
| F14 | Association Aristote — enquête e-government et archivage au Cameroun (2024) ; Ecomatin — numérisation des archives de l'état civil | https://www.association-aristote.fr/wp-content/uploads/2024/10/pres_Webinaire-PIN3_Enquete-e.government-archivage-Cameroun.pdf ; https://ecomatin.net/le-bunec-envisage-la-numerisation-des-archives-des-actes-detat-civil | SS-r (volet D) |
| F15 | Rapports CONAC 2020-2021 (cités par le volet A) | voir volet A [S74][S75] | SS-r (volet A) |
| F16 | Camer.be — SAGO 2025 : dématérialisation des actes d'urbanisme à Douala ; Cities Hebdo (11/06/2025) | https://www.camer.be/actualites/societe/cameroun-sago-2025-la-communaute-urbaine-de-douala-devoile-la-dematerialisation-des-actes-durbanisme-cameroon.html ; https://citieshebdo.com/2025/06/11/permis-de-construire-a-douala-vers-une-gestion-plus-moderne-transparente-et-inclusive/ | SS-r (volet D) |
| F17 | Volet A — convocation des élections législatives et municipales du 07/02/2027 | voir volet A [S34][S35] | SS-r (volet A) |
| F18 | Juriafrica — loi n° 2024/001 du 24/07/2024 régissant les archives ; DGB — « La gestion des archives relookée » ; Archives nationales (PDF) | https://www.juriafrica.com/lex/loi-2024-001-24-juillet-2024-55989.htm ; https://www.dgb.cm/la-gestion-des-archives-relookee/ ; https://archivesnationales.cm/images/loi.pdf | SS-r (volet D) |
| F19 | MINDDEVEL — « Code des CTD digitalisé » | https://www.minddevel.gov.cm/code-des-ctd-digitalise/ | SS-r (volet A) |

### 7.3 Points à confirmer en priorité (aucune source lue dans cette session)

| # | Point | Où vérifier |
|---|---|---|
| AC1 | Articles de la loi n° 2010/012 : ANTIC autorité de certification racine, preuve électronique, audit de sécurité obligatoire, conservation des données de connexion | PDF officiel (art.cm, antic.cm, prc.cm) |
| AC2 | Contenu de la loi n° 2010/021 : équivalence écrit papier / électronique, signature électronique sécurisée, certificat qualifié | camgovca.cm, prc.cm |
| AC3 | Loi n° 2024/017 : nom de l'Autorité, régime déclaration / autorisation, données sensibles (état civil ?), transferts hors du Cameroun, DPO, notification des violations, sanctions | JO, prc.cm, site de l'Autorité |
| AC4 | Plan « Cameroun numérique 2020 » (MINPOSTEL, 2016) et stratégie qui lui succède ; volet numérique de la SND30 | minpostel.gov.cm |
| AC5 | Offre de centre de données national (CAMTEL) pour les administrations | camtel.cm |
| AC6 | Agrégateurs mobile money agréés (BEAC/COBAC) et API d'intégration de Trésor Pay | tresorpublic.cm, beac.int |
| AC7 | Références d'Odoo dans des collectivités ou administrations (Afrique francophone, Maroc, Sénégal, Côte d'Ivoire, Belgique, France) | odoo.com (catalogue clients), partenaires Odoo, OCA |
| AC8 | Taux d'accès à l'électricité et à Internet, délestages, couverture 4G par région | ARSEL, ENEO, ART, INS, Banque mondiale |

**À faire dès que le réseau le permet** : ajouter `www.art.cm`, `antic.cm`, `camgovca.cm`,
`droitmediasfinance.com`, `www.digitalbusiness.africa`, `www.prc.cm`, `www.spm.gov.cm`,
`www.minpostel.gov.cm`, `tresorpublic.cm` et `www.odoo.com` aux hôtes autorisés de
l'environnement. Puis relancer ce volet avec un quota de recherche web disponible.

---

## 8. Contre-vérification (14/12/2026)

**Méthode et limites.** La contre-vérification devait retrouver chaque source primaire
**indépendamment** de celle citée par le chercheur.

1. **Odoo, OCA, dépôt AITE-HOUSE : relu indépendamment.** Code d'Odoo 18 Community
   (`/home/user/odoo18`, commit 2b8691a3), clone de `odoo/documentation` (branche 18.0, commit
   bd84c8c), manifestes OCA lus dans les objets git des clones (branche 18.0), fichiers du dépôt
   AITE-HOUSE (branche `claude/mairie-cameroun-odoo`). Ces verdicts sont de niveau **texte lu**.
2. **Droit et chiffres camerounais : aucune source primaire lue.** Le quota de recherches web de la
   session était épuisé dès la première requête (4 recherches tentées, 0 exécutée). Les hôtes
   `cio-mag.com`, `www.spm.gov.cm`, `www.investiraucameroun.com` et `lavoixdesentreprises.info` ne
   se résolvent pas dans la session ; les dossiers `telechargements/cgctd*`, `loi2024016` et
   `cv_ec_loi2024016` sont vides. Les verdicts reposent sur la cohérence interne (dates, calculs,
   conversions), le recoupement avec les volets A à E (qui citent parfois d'autres sources) et les
   connaissances générales du vérificateur, signalées comme telles. **Aucun fait juridique
   camerounais n'atteint le niveau « texte lu ».**

| # | Affirmation | Verdict | Correction ou observation | Source de la contre-vérification |
|---|---|---|---|---|
| V1 | Loi n° 2024/017 du 23/12/2024 (données personnelles) applicable depuis le 23/06/2026 après 18 mois | **non vérifiable** | Numéro et date concordants dans les volets B, C, D, E ; 23/12/2024 + 18 mois = 23/06/2026. Reste **à confirmer** sur l'article final : entrée en vigueur différée, ou délai de mise en conformité | Volet C [S99][S100], volet B [S94] ; hôtes bloqués |
| V2 | La loi crée une Autorité de protection ; autorisation préalable de certains traitements ; nom, procédure, transferts, sanctions à confirmer | **non vérifiable** | Formulation prudente correcte. Le volet C précise que les autres traitements relèveraient d'une **déclaration** (à confirmer) | Volet C (V27) ; F4 non relu (hôte bloqué) |
| V3 | Loi n° 2010/012 du 21/12/2010 (cybersécurité) : preuve et certification électroniques ; ANTIC autorité de certification racine et de l'administration | **non vérifiable** | Numéro, date et rôle de l'ANTIC concordants avec les connaissances générales du vérificateur (article probable : art. 7, **à confirmer**). Vérifier aussi qu'aucun texte de 2024-2026 ne l'a modifiée | Connaissances générales ; PDF ART bloqué |
| V4 | Loi n° 2010/021 du 21/12/2010 (commerce électronique), contenu non vérifié | **non vérifiable** | Numéro et date conformes aux connaissances générales. La répartition « écrit et signature électroniques » entre les lois 2010/012 et 2010/021 reste **à confirmer** | Connaissances générales ; camgovca.cm bloqué |
| V5 | Aucune source ne confirme la valeur d'une signature électronique pour un arrêté, une délibération ou un acte d'état civil ; par défaut, visas électroniques et signature manuscrite | **confirmé** (en tant que constat d'absence) | Aucune source contraire dans les volets A à E. La loi n° 2024/016 (art. 80, non lu) évoquerait une signature numérique pour l'état civil **dans le système du BUNEC**, pas dans un outil communal | Volets A, C (V15), D |
| V6 | Odoo Sign : signature électronique simple ; page de légalité Maroc (loi 53-05), aucune pour le Cameroun | **corrigé** (précision) | Citation exacte confirmée. Mais la documentation compte **51 pages pays** (dont 8 africaines : Algérie, Angola, Égypte, Éthiopie, Kenya, Maroc, Nigeria, Afrique du Sud), aucune pour le Cameroun ni la CEMAC. Le Maroc n'est pas un cas isolé | `sign.rst` l. 39-46 et 88-150 ; `git ls-tree` de `productivity/sign/` (texte lu) |
| V7 | Arrêté n° 080/CAB/PM du 28/05/2025 : Trésor Pay pour l'État « et les autres entités publiques », délai de 3 mois, fermeture des plateformes non connectées | **non vérifiable** | Numéro et date concordants (volets A et B). L'application aux **CTD** est une **déduction**, à confirmer | Volet B (V22) ; spm.gov.cm bloqué |
| V8 | Trésor Pay : 16,2 milliards de FCFA en 2025, 17 administrations connectées | **corrigé** (prudence) | Le titre de la source dit « le cap des 16 milliards » : 16,2 **à confirmer** ; « 17 administrations » repose sur une source unique | Volet B (S73) ; lavoixdesentreprises.info bloqué |
| V9 | Avis d'imposition payables par MTN MoMo `*206*1#`, Orange Money `#150*3*4*2#`, Trésor Pay ; impôts locaux émis et recouvrés par la DGI depuis la loi 2024/020 et l'arrêté du 15/05/2026 ; la commune suit (USFL) | **non vérifiable** | Codes USSD tirés d'un seul article : **à confirmer** avant tout document utilisateur. Arrêté conjoint numéroté 0043 ou 00000043 ; une source le date de 2025. Collecte communale **transitoire** de certaines redevances (volets A, B) | Volets A (n° 18), B (V15, J13) |
| V10 | COLEPS exclusif pour les CTD dès 2025 (arrêté n° 333/A/MINMAP/CAB du 27/12/2024) ; 104 marchés sur 7 800 en 2021, 1 173 en 2025 | **corrigé** (attribution) | Chiffres concordants avec le volet D, qui les tire de deux articles distincts [S87][S89] et ajoute **365 marchés en 2024** ; le calendrier des phases (2025 / 2026 / 2027) **diverge** selon les sources ; arrêté non lu | Volet D (J18, n° 25) ; investiraucameroun.com bloqué |
| V11 | Le BUNEC conçoit et déploie SIGEC et SANEC ; 60 des 432 centres principaux informatisés (13,9 %) ; 52 milliards recherchés ; une mairie ne peut pas créer son propre registre numérique | **non vérifiable** | Calculs cohérents (60 / 432 = 13,9 % ; 52 Mds ≈ 91 M USD). « Ne peut pas créer son propre registre » est une **déduction** de la loi n° 2024/016 (non lue) ; le décompte des centres est incohérent entre sources (volet C, V17) | Volet C (V17, V18, V19) |
| V12 | 68,5 % des CTD sans réseau structuré ; DIGI-CoR 92 milliards de FCFA (≈ 163 M USD) cherche son financement | **non vérifiable** | Conversion cohérente (≈ 565 FCFA/USD). 68,5 % : source unique. « Cherche son financement » vaut **à la date de l'article** | Volets A (n° 26), D (n° 30) |
| V13 | SIM_ba (AIMF/PNDP) : 53 communes pilotes en 2012 puis 276 ; insuffisant pour le budget-programme ; monoposte ; aucune interface avec le receveur | **corrigé** (datation) | L'absence d'interface vient d'une étude CVUC/**MINATD**, donc **antérieure à 2018** (scission MINATD → MINDDEVEL et MINAT) : constat peut-être **périmé**. Le reproche lié au budget-programme est récent | Volets A (n° 22), B (V23) |
| V14 | Loi n° 2024/001 du 24/07/2024 (archives) : archives publiques « inaliénables, insaisissables, intangibles et imprescriptibles » ; abroge la loi 2000/010 ; donc conserver les originaux | **corrigé** (portée) | Référence non vérifiable (article d'abrogation non lu). La conséquence est trop large : « intangibles » interdit d'altérer, pas l'élimination réglementée des archives courantes et intermédiaires. Règle retenue : **pas de destruction d'originaux hors procédure légale de tri**, la GED n'a pas valeur de substitution sans texte | Volet D (n° 27) ; juriafrica bloqué |
| V15 | Loi n° 2019/024 du 24/12/2019 (CGCTD) abroge les lois 2004/017, 2004/018, 2004/019 et 2009/011 | **confirmé** (concordance) | Concordant dans les volets A, B et C et avec les connaissances générales. N'y ajouter **pas** la loi 2009/019 (abrogée par la loi 2024/020). Numéro de l'article d'abrogation **à confirmer** | Volets A, B (V1), C ; FAOLEX |
| V16 | l10n_cm dépend de l10n_syscohada ; « SYSCOHADA for Companies » (code_digits 6) ; TVA 19,25 % par défaut ; variante SYSCEBNL ; pas de plan public des CTD | **confirmé** (texte lu) | Précisions : `auto_install` sur `account` ; la variante SYSCEBNL utilise aussi la TVA 19,25 % par défaut (`syscebnl_tva_sale_19_25`) ; 1 135 lignes SYSCOHADA et 453 SYSCEBNL | `l10n_cm/__manifest__.py`, `models/template_cm.py`, `template_cm_syscebnl.py`, `account.tax-cm.csv` ; `l10n_syscohada/data/template/` |
| V17 | « Mobile money » déclaré pour `base.cm` et XAF, inactif par défaut, porté par Flutterwave (XAF accepté) ; aucun fournisseur MTN, Orange ou Trésor Pay natif | **confirmé** (texte lu), avec nuance | Mobile money n'est **pas** dans les méthodes activées d'office par Flutterwave : activation manuelle. Odoo envoie `payment_options = "mobile_money"` tel quel : prise en charge réelle de MoMo et Orange Money au Cameroun **à tester**. Aucun des 17 modules `payment_*` ne vise MTN, Orange ou Trésor Pay | `payment_method_data.xml` l. 2000-2031 ; `payment_provider_data.xml` l. 216-235 ; `payment_flutterwave/const.py`, `models/payment_transaction.py` |
| V18 | Documents, Sign, Approvals, Helpdesk, Appointment, Knowledge et account_budget absents de Community : applications Enterprise | **confirmé** | Absence constatée des 7 dossiers (et de `web_gantt`) parmi les 633 dossiers de `addons` ; leur caractère Enterprise est de connaissance générale, corroboré par `"excludes": ["account_budget"]` | `/home/user/odoo18/addons` ; manifeste `account_budget_oca` |
| V19 | OCA 18.0 : dms 18.0.1.3.2, account_budget_oca 18.0.1.4.0, base_tier_validation 18.0.3.5.2, helpdesk_mgmt, website_helpdesk_mgmt, mis_builder_budget, base_geoengine, web_view_leaflet_map, fieldservice | **confirmé** (texte lu), une correction | Versions exactes relues. **Correction** : le manifeste d'`account_budget_oca` ne déclare **aucun** `development_status` (le « statut Beta » de F27 n'y figure pas). Ajout : `base_geoengine` exige **PostGIS** | Manifestes lus dans les clones OCA (F26-F33, F42, F43) |
| V20 | Documentation Odoo 18 : budgets analytiques, « Reset to Draft » / « Revise », colonnes « Committed » et « Achieved » ; base d'un budget programme / action / activité | **confirmé** (texte lu) | Les quatre libellés figurent l. 48-59 de `budget.rst`. L'usage pour un budget-programme est une **proposition de conception**, pas un fait documenté | `accounting/reporting/budget.rst` |
| V21 | Seule trace d'Odoo dans le secteur public : `l10n_fr_chorus_account` ; aucune référence de commune vérifiée | **corrigé** | La documentation Odoo 18 décrit aussi la facturation électronique **B2G** pour de nombreux pays (Autriche, Belgique, Croatie, Danemark, Estonie, Finlande, Irlande, Colombie…). Ce sont aussi des interopérabilités côté fournisseur : la conclusion « aucune référence de gestion de collectivité vérifiée » tient | `electronic_invoicing/*.rst` (F45) ; manifeste `l10n_fr_chorus_account` 18.0.1.2.0 |
| V22 | « Cameroun numérique 2020 » (MINPOSTEL, 2016) et volet numérique de la SND30 ; bilan et suite inconnus | **non vérifiable** | Existence conforme aux connaissances générales du vérificateur ; aucune source lue | — |
| V23 | Fracture numérique, faible littératie, accès Internet limité documentés pour l'état civil ; chiffres à établir | **non vérifiable** | Article relayé par le volet C, non relu. Le volet D cite un taux de pénétration d'Internet de 41,9 % (source unique, à confirmer) | Volets C, D (n° 30) |
| V24 | AITE-HOUSE modélise MTN Mobile Money et Orange Money comme modes de paiement avec référence ; l'agrégateur (`payment.provider`) n'est qu'un commentaire | **confirmé** (texte lu) | Sélection `('mtn', "MTN Mobile Money")`, `('orange', "Orange Money")` et champ de référence (`hotel_folio.py` l. 570-581) ; commentaire « Brancher ici un payment.provider (agrégateur OM / MoMo) » (`controllers/main.py` l. 216) ; aucun modèle n'hérite de `payment.provider` dans `addons/` | `addons/aite_hotel_management/models/hotel_folio.py` ; `addons/aite_website_booking/controllers/main.py` |

**Autres corrections apportées dans le corps du dossier** (*[CV]*) : L3 (piste loi n° 2015/006 du
20/04/2015, à confirmer) ; L6 (piste décret n° 2012/180 du 10/04/2012 sur l'ANTIC, à confirmer) ;
L9 et C6 (portée de « intangibles ») ; L11 (CTD déduites) ; L13 (phase 2026) ; L14 (pas de loi
2009/019) ; L17 (intitulé) ; § 3.7 (Odoo Online exclut les modules OCA et spécifiques, à
confirmer ; PostGIS) ; § 3.8 (Flutterwave, PostGIS, références B2G) ; I2 (datation SIM_ba) ; I3
(16 milliards, attribution COLEPS) ; F20, F27 ; nouvelles sources F42 à F45.

**Hôtes à autoriser pour une vraie contre-vérification juridique** : `www.prc.cm`, `www.spm.gov.cm`,
`www.art.cm`, `antic.cm`, `camgovca.cm`, `www.minpostel.gov.cm`, `tresorpublic.cm`,
`cio-mag.com`, `droitmediasfinance.com`, `www.digitalbusiness.africa`,
`www.investiraucameroun.com`, `lavoixdesentreprises.info`, `www.juriafrica.com`, `www.odoo.com`.
Priorités de relecture : article final et chapitre « Autorité » de la loi n° 2024/017 ; articles
sur l'ANTIC et la signature électronique des lois n° 2010/012 et 2010/021 ; texte de l'arrêté
n° 080/CAB/PM (champ « autres entités publiques ») ; arrêté n° 333/A/MINMAP/CAB (calendrier) ;
dispositions de la loi n° 2024/001 sur le tri, l'élimination et la copie numérique.
