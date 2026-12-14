# Volet B — Finances locales, budget, comptabilité et fiscalité d'une commune camerounaise

*Dossier de recherche — consultation du 14/12/2026 — rédigé pour un projet de digitalisation d'une mairie sur Odoo 18.*

> **Avertissement de méthode (à lire avant tout).** Pendant cette recherche, l'environnement n'autorisait **ni le téléchargement ni la lecture directe** des sites officiels camerounais (minddevel.gov.cm, minfi.gov.cm, dgb.cm, prc.cm, spm.gov.cm, impots.cm, bibliotheque.pssfp.net, app.maathis.com : connexions refusées par le réseau de la session). Tous les faits ci-dessous proviennent donc d'**extraits indexés par un moteur de recherche** (y compris des extraits de PDF officiels) et de la presse, des cabinets et des travaux universitaires. **Aucun fait n'est classé « texte lu »**. Niveaux utilisés :
> - **source secondaire** : fait rapporté de façon concordante par un extrait de texte officiel indexé et/ou une source secondaire sérieuse ;
> - **à confirmer** : sources contradictoires, extrait tronqué, ou chiffre non retrouvé dans une source fiable.
>
> **Contre-vérification du 14/12/2026** : ce dossier a été relu et corrigé sur place (corrections signalées par « *[CV]* »). Le tableau des verdicts figure en fin de fichier (§ 8). La contre-vérification n'a pas pu lire de texte primaire non plus. Les sites officiels (minddevel.gov.cm, minfi.gov.cm, spm.gov.cm, prc.cm) refusent toujours la connexion, et le quota de recherches web de la session était épuisé. Elle repose donc sur la cohérence interne et sur un recoupement avec les volets A (institutions), C (état civil) et D (services), qui citent d'autres sources.
>
> Avant toute utilisation contractuelle (cahier des charges, paramétrage des règles dans Odoo), il faut **relire les textes primaires** listés au §2 — en priorité la loi n° 2019/024 (CGCTD), la loi n° 2024/020 (fiscalité locale), l'arrêté conjoint du 15/05/2026 sur les USFL, l'instruction conjointe n° 0000929 du 14/09/2023 et le décret n° 2021/3353/PM.

---

## 1. Synthèse (10 lignes)

1. Les finances d'une commune relèvent du **Code général des CTD** (loi n° 2019/024 du 24/12/2019, qui a abrogé la loi n° 2009/011 sur le régime financier des CTD et les lois de 2004), encadré par la **loi n° 2018/012** (régime financier de l'État et des autres entités publiques) et le **RGCP** (décret n° 2020/375 du 07/07/2020).
2. **Séparation stricte** : le maire est **ordonnateur** (engage, liquide, ordonnance, émet les titres de recette) ; le **receveur municipal**, comptable public nommé par le MINFI (seul pour les communautés urbaines et les communes d'arrondissement d'après l'arrêté MINFI n° 000409 du 03/09/2020 cité au volet A ; par arrêté conjoint avec le MINDDEVEL pour les autres communes, **à confirmer** dans le RGCP) *[CV]*, encaisse, paie, tient la caisse et rend un **compte de gestion** à la Chambre des comptes.
3. Le budget, désormais **en mode programme** (obligatoire pour les budgets 2026), est voté **au plus tard le 15 décembre** de l'année N-1, transmis au représentant de l'État sous 7 jours et approuvé par arrêté sous 15 jours ; règle d'or : **investissement ≥ 40 %**, fonctionnement ≤ 60 % (art. 417 CGCTD), personnel ≤ 35 % du fonctionnement.
4. Nomenclature budgétaire (décret n° 2021/3353/PM) et **plan comptable des CTD** (décret n° 2021/3352/PM, 17/06/2021) imposent une **comptabilité en droits constatés et patrimoniale** (instruction conjointe n° 0000929 du 14/09/2023).
5. **Rupture majeure en cours** : la loi n° 2024/020 du 23/12/2024 (date à confirmer au JO : l'URL JuriAfrica porte « 24 décembre 2024 » *[CV]* ; abroge la loi n° 2009/019) et l'arrêté conjoint du **15/05/2026** confient l'**émission et le recouvrement des impôts locaux à la DGI** (centres CFLP) ; la commune ne garde qu'une **Unité de suivi de la fiscalité locale (USFL)** et, à titre transitoire, la collecte de quelques **redevances** (abattage, fourrière, loyers de marchés, permis de bâtir, stationnement…) « dans l'attente de la finalisation du dispositif de digitalisation ».
6. Les transferts (CAC via FEICOM, IGS reversé via comptes CAMPOST, DGD) pèsent lourd et arrivent **en retard** : arriérés de salaires dans une majorité de communes selon la presse, « graves tensions de trésorerie » reconnues par le Premier ministre (19/12/2025).
7. La **DGD** devrait atteindre 15 % des recettes de l'État (art. 25 CGCTD) ; elle en reste loin (≈ 7 % en 2021, < 5 % en 2025 selon la presse).
8. Outils existants : **SIM_ba** (progiciel budgétaire et comptable offert par l'AIMF, déployé par le PNDP depuis 2012) côté ordonnateur, applications locales côté receveur **sans interface**, SIM_ba jugé inadapté au budget-programme ; **Trésor Pay** (arrêté n° 080/CAB/PM du 28/05/2025) est la plateforme **obligatoire** de paiement des recettes publiques (l'application aux **CTD** se déduit de la formule « autres entités publiques » et reste **à confirmer** sur le texte ; la presse parle surtout des recettes non fiscales des administrations *[CV]*).
9. Irritants documentés : fuite des recettes de régie (tickets papier), dépôt tardif des comptes de gestion (< 10 % pendant des années avant l'appui du PNDP ; taux récents divergents selon les sources *[CV]*), double saisie ordonnateur/receveur, irrégularités relevées par la Chambre des comptes, USFL non installées.
10. **Valeur d'Odoo** : budget-programme et suivi d'exécution, chaîne engagement → mandat avec contrôle de disponibilité, régies et redevances (encaissement mobile, quittances numérotées, rapprochement Trésor Pay), fichier des contribuables pour l'USFL, préparation du compte administratif et des annexes ; à condition de **respecter la séparation ordonnateur/comptable**, la **compétence fiscale de la DGI** et l'**obligation Trésor Pay**.

---

## 2. Cadre juridique

| # | Texte | Date | Objet | Statut | URL (source) |
|---|---|---|---|---|---|
| J1 | Loi n° 2019/024 portant **Code général des collectivités territoriales décentralisées** (CGCTD) | 24/12/2019 | Cadre général de la décentralisation, organisation, **régime financier des CTD** (livre consacré au régime financier — numéro du livre à confirmer : « livre IV » selon FAOLEX, « livre cinquième », art. 372 à 486, selon d'autres sources. *[CV]* Le livre III porte sur les communes (site de Limbé) et le code compte 501 articles en 7 livres (volet A) : « livre IV » paraît donc douteux, mais rien n'a été lu) | **En vigueur** | [S1], [S2], [S3], [S4] |
| J2 | Loi n° 2009/011 portant régime financier des CTD | 10/07/2009 | Ancien régime financier (budget, CA, délais) | **Abrogée** par J1 (liste « notamment ») | [S3], [S22] |
| J3 | Lois n° 2004/017 (orientation de la décentralisation), 2004/018 (règles applicables aux communes), 2004/019 (régions) | 22/07/2004 | Ancien cadre des communes | **Abrogées** par J1 | [S2], [S3] |
| J4 | Loi n° 2018/012 portant **régime financier de l'État et des autres entités publiques** | 11/07/2018 | Règles des lois de finances, exécution et contrôle ; s'applique aux CTD « sous réserve de leurs spécificités » | **En vigueur** | [S6], [S7], [S8] |
| J5 | Décret n° 2020/375 portant **Règlement général de la comptabilité publique** (RGCP) | 07/07/2020 | Séparation ordonnateur/comptable, comptables des CTD (receveurs municipaux et régionaux), fonds des CTD au CUT | **En vigueur** | [S10], [S11] |
| J6 | Décret n° 2021/3353/PM fixant la **nomenclature budgétaire des CTD** | 17/06/2021 | Classification des recettes/dépenses, présentation du budget, budget-programme | **En vigueur** ; modifié par décret n° 2023/0486/PM (**à confirmer**). *[CV]* Les numéros 3352 et 3353 n'ont pas été vérifiés un à un : une inversion entre nomenclature et plan comptable n'est pas exclue (**à confirmer** au JO) | [S14], [S18], [S26] |
| J7 | Décret n° 2021/3352/PM fixant le **plan comptable des CTD** | 17/06/2021 | Principes comptables (16 principes selon une copie), nomenclature des comptes | **En vigueur** | [S12], [S13] |
| J8 | Instruction conjointe n° 0000929/IC/MINFI/MINDDEVEL relative à la **tenue de la comptabilité des CTD** | 14/09/2023 | Comptabilité générale en droits constatés, patrimoine, immobilisations, stocks, trésorerie ; ordres de recettes émis depuis le système d'information | **En vigueur** (numérotation différente selon les copies : « N° 23/IC ») | [S12], [S13] |
| J9 | Instruction conjointe MINFI/MINDDEVEL portant **nomenclature des pièces justificatives** (CTD) | **à confirmer** | Pièces exigées par le comptable à chaque dépense | **à confirmer** | [S12] (bibliothèque PSSFP) |
| J10 | Loi n° 2024/020 portant **fiscalité locale** | 23/12/2024 ou 24/12/2024 : **à confirmer** au JO (LEGECAM : 23 ; URL JuriAfrica et certaines annexes : 24) *[CV]* | Impôts, CAC, taxes et redevances des communes et régions ; création des CFLP et des USFL ; IGS ; transposition progressive dans le CGI. *[CV]* Le volet A présente l'art. C 151 comme l'article qui **abroge la loi 2009/019** : le contenu exact de cet article (abrogation et/ou transposition) est **à confirmer** | **En vigueur, mise en œuvre progressive** | [S27], [S28], [S29], [S30] |
| J11 | Loi n° 2009/019 portant fiscalité locale | 15/12/2009 | Ancienne fiscalité locale (patente, droits de place, OTVP, taxe d'hygiène…) | **Abrogée** par J10 | [S27], [S96] |
| J12 | Code général des impôts, livre III « fiscalité locale » (art. C 1er à C 149) — édition 2024 | 2024 | Version **antérieure** à J10 ; mise en cohérence par étapes via les lois de finances (LF 2026 : fusion RSI + IL dans l'IGS) | **En cours de transposition** | [S31], CGI 2024 impots.cm |
| J13 | Arrêté conjoint n° 0043 (ou 0000043)/AC/MINDDEVEL/MINFI fixant les modalités de création et d'organisation des **Unités de suivi de la fiscalité locale** (USFL) | 15/05/2026 | Création d'une USFL par délibération dans chaque CTD ; art. 13 : dessaisissement des ordonnateurs et comptables communaux de l'émission et du recouvrement des impôts locaux ; art. 14 : convention USFL–centre des impôts | **En vigueur** (une source le date de 2025 : **à confirmer**) | [S38]–[S44] |
| J14 | Circulaire conjointe « FILOC » précisant les modalités d'application de la loi n° 2024/020 | 04/07/2025 | Dispositions transitoires (CFLP pas encore déployés) | **En vigueur** (texte non lu) | [S40] |
| J15 | Communiqués conjoints MINFI/MINDDEVEL sur la fiscalité locale | 03/03/2025 et 01/06/2026 | Régime transitoire : les communes continuent de percevoir certaines redevances | **En vigueur** (liste exacte : **à confirmer**) | [S36], [S37], [S38] |
| J16 | Décret n° 2011/1731/PM modifié par le décret n° **2018/3633/PM** du 09/05/2018 — centralisation, répartition et reversement des **impôts communaux soumis à péréquation** | 18/07/2011 ; 09/05/2018 | CAC : retenue de base 28 % pour la commune du lieu de recouvrement, 42 % centralisés au FEICOM pour péréquation. *[CV]* La destination des 30 % restants n'est pas expliquée ; les pourcentages viennent d'extraits et n'ont pas été lus dans le décret (**à confirmer**) | **En vigueur** (à vérifier après J10, qui étend l'assiette des CAC) | [S50], [S51] |
| J17 | Décret n° 2009/248 fixant les modalités d'évaluation et de répartition de la **DGD** | 05/08/2009 | Critères fixés chaque année par décret du PM après avis du Conseil national de la décentralisation (art. 4) ; décrets annuels (ex. 2020/1730) | **En vigueur** (antérieur au CGCTD : à vérifier) | [S61], [S62] |
| J18 | Arrêté n° 080/CAB/PM instituant la plateforme **TRESOR PAY** | 28/05/2025 | Recouvrement des recettes et paiement des dépenses de l'État **et des autres entités publiques** par voie électronique ; délai de 3 mois ; fermeture progressive des plateformes non connectées. *[CV]* L'inclusion des CTD se déduit de « autres entités publiques » : **à confirmer** sur le texte | **En vigueur** (numéro et date concordants avec le volet A) | [S71], [S72], [S73] |
| J19 | Décret n° 2020/6635/PM (organisation et fonctionnement du **Comité national des finances locales**, CONAFIL). *[CV]* Il s'agit d'un décret du Premier ministre, d'où le suffixe /PM (**à confirmer**). Le décret **organise** le comité ; sa **création** relève probablement du CGCTD (**à confirmer**) | décembre 2020 (jour **à confirmer**) | Mobilisation optimale des recettes des CTD, statistiques, rapport annuel sur les finances locales | **En vigueur** | [S93] |
| J20 | Décret n° 2023/475 précisant les attributions et fixant les avantages des **comptables publics placés auprès des CTD** | 07/11/2023 | Receveurs municipaux | **à confirmer** (cité par un mémoire) | [S81], [S82] |
| J21 | Décret n° 2024/244 (serment, cautionnement, indemnités des comptables publics) | 20/06/2024 | Comptables publics | **En vigueur** (non lu) | [S83] |
| J22 | Loi n° 2003/005 fixant les attributions, l'organisation et le fonctionnement de la **Chambre des comptes** de la Cour suprême | 21/04/2003 | Jugement des comptes des comptables des CTD ; rapport annuel | **En vigueur** (statut de la Chambre à vérifier depuis la réforme de 2018) | [S79] |
| J23 | Décret n° 2018/366 portant **Code des marchés publics** | 20/06/2018 | Passation, exécution, contrôle des marchés (le maire est maître d'ouvrage) | **En vigueur** | [S95] |
| J24 | Loi n° 2024/017 relative à la **protection des données à caractère personnel** | 23/12/2024 | Fichier des contribuables, usagers ; autorité de protection ; mise en conformité évoquée au 23/06/2026 | **En vigueur** ; applicable depuis le 23/06/2026 (délai de 18 mois), d'après deux autres sources citées au volet C *[CV]* | [S94] |
| J25 | Lettres-circulaires conjointes annuelles de **préparation des budgets des CTD** (ex. n° 00000025 du 03/10/2023 pour 2024 ; 11/08/2025 pour 2026 ; circulaire 2027) et d'**exécution** (31/12/2025 pour 2026) | annuelles | Calendrier, ratios, annexes, mode programme | **En vigueur pour l'exercice visé** | [S14]–[S17], [S20] |

**Textes abrogés ou remplacés à ne plus citer comme base** : loi n° 2009/011 (régime financier des CTD), lois n° 2004/017-018-019, loi n° 2009/019 (fiscalité locale), loi n° 74/23 du 05/12/1974 et décret n° 77/91 du 25/03/1977 (anciennes règles communales : vote du budget au 15 mars, CA au 15 janvier — obsolètes).

---

## 3. Fonctionnement détaillé (processus)

### 3.1 Acteurs

| Acteur | Rôle financier | Source |
|---|---|---|
| **Maire** (exécutif communal) | **Ordonnateur** du budget : prépare et propose le budget, engage, liquide, ordonnance les dépenses ; liquide les recettes et émet les ordres de recette ; présente le **compte administratif** ; maître d'ouvrage des marchés | [S2], [S10], [S81] |
| **Conseil municipal** | Vote le budget, les modifications (autorisations spéciales / décisions modificatives), le **compte administratif** et se prononce sur le compte de gestion ; ne peut pas modifier les chiffres du compte administratif | [S1], [S5], tradition 77/91 |
| **Commission des finances** du conseil | Examine le budget et le CA ; son président présente le CA (art. 176 cité par une source communale) | [S5] (limbe.cm, à confirmer) |
| **Receveur municipal** (comptable public) | Prise en charge des titres, **recouvrement**, contrôle de régularité avant paiement, **paiement**, garde des fonds, tenue de la comptabilité, **compte de gestion** ; responsabilité personnelle et pécuniaire « de même nature que celle du comptable de l'État » | [S10], [S11], [S81] |
| **Contrôleur financier** (MINFI) | Visa budgétaire préalable des engagements ; dans les CTD sans contrôleur financier, cumul possible des fonctions de contrôleur financier et de comptable (loi 2018/012 + CGCTD, selon la doctrine ; *[CV]* la source principale est un mémoire : **à confirmer** sur le texte) | [S9], [S81] |
| **Représentant de l'État** (préfet ; gouverneur pour les régions) | Tutelle : approbation du budget par arrêté, approbation du compte administratif (après avis du ministre selon une instruction), contrôle de légalité | [S15], [S16] |
| **MINDDEVEL / MINFI** | Circulaires annuelles, textes, nomination des receveurs, supervision | [S14]–[S17] |
| **DGI** (CFLP — centres de fiscalité locale et des particuliers) | Depuis la loi n° 2024/020 : **assiette, émission et recouvrement des impôts locaux** et des CAC ; reverse aux CTD | [S30], [S38], [S39] |
| **USFL** (unité interne à la commune) | Identification des contribuables, transmission des fichiers aux services fiscaux (avant le 31/01), suivi du recouvrement, **rapports mensuels** à l'exécutif | [S43], [S44] |
| **FEICOM** | Centralisation et **péréquation** des impôts communaux soumis à péréquation (CAC, droit de timbre automobile, part de la redevance forestière), redistribution trimestrielle ; financement de projets | [S50]–[S54], [S63] |
| **Trésor public** (Trésor Pay, CUT) | Plateforme de paiement obligatoire ; fonds des CTD dans un **sous-compte du Compte unique du Trésor** | [S10], [S71], [S91] |
| **Chambre des comptes** | Juge les comptes de gestion, audits de communes, sanction des fautes de gestion | [S75], [S79] |
| **CONAFIL** | Rapport annuel sur les finances locales, statistiques | [S93] |

### 3.2 Calendrier budgétaire annuel (exercice N = année civile)

| Période | Étape | Qui | Document | Source / niveau |
|---|---|---|---|---|
| Cadre | *[CV]* Le **calendrier budgétaire des CTD** est fixé par l'arrêté conjoint n° 00031/AC/MINDDEVEL/MINFI du 03/03/2021 (volet A, d'après la DGB). Il comporte 4 phases : CDMT au plus tard le 30/06, transmis à l'organe délibérant le 15/07 ; débat d'orientation budgétaire au plus tard le 30/09. Ces dates sont **à confirmer** pour les années postérieures à 2021 | MINFI + MINDDEVEL | Arrêté conjoint | source secondaire (volet A) |
| Juillet–octobre N-1 | Publication de la **lettre-circulaire conjointe** de préparation des budgets CTD (ex. 03/10/2023 pour 2024 ; 11/08/2025 pour 2026) en application de l'art. 416 al. 2 CGCTD | MINFI + MINDDEVEL | Lettre-circulaire (≈ 92 points en 2026) | [S14], [S16] — source secondaire |
| Sept.–nov. N-1 | Préparation du projet de budget **en mode programme** (programmes cohérents avec ceux de la région de rattachement), annexes légales (art. 418 et 420 CGCTD), inventaire du patrimoine **cosigné ordonnateur + comptable** (exigé pour 2027) | Maire, services financiers, receveur | Projet de budget + annexes, plan de développement, état de l'endettement | [S15], [S16] — source secondaire |
| Avant le vote | Débat ; le budget ne peut être examiné avant le vote du compte administratif de l'exercice précédent (art. 468 CGCTD, cité par la presse — **à confirmer**) | Conseil | — | [S24] |
| **≤ 15 décembre N-1** | **Vote du budget primitif** (12 exemplaires pour 2027) | Conseil municipal | Délibération + budget | [S4], [S15] — source secondaire, concordante avec la circulaire de 2023 citée au volet A *[CV]* ; l'article du CGCTD qui fixe cette date reste **à confirmer** (l'ancien régime disait 15 novembre ; l'ancienne loi 2004/018, 20 décembre) |
| ≤ 7 jours après le vote | **Transmission** au représentant de l'État (art. 425 CGCTD, cité par la circulaire 2021) | Maire | Bordereau + budget | [S20] — source secondaire |
| ≤ 15 jours (au plus tard le 30/12) | **Approbation** par arrêté du représentant de l'État | Préfet | Arrêté d'approbation | [S15], [S18] — source secondaire |
| Janvier N | Lettre-circulaire d'**exécution** du budget (ex. 31/12/2025 pour 2026) ; ouverture de l'exercice | MINFI/MINDDEVEL | Lettre-circulaire | [S17] |
| En cours d'exercice | **Modifications** : autorisations spéciales de recettes et de dépenses / décisions modificatives / virements de crédits, votées par le conseil et approuvées par la tutelle | Conseil, préfet | Délibération modificative | Délais précis **à confirmer** (anciennes sources : 15 ou 30 jours) |
| 31/12 N | Clôture de l'exercice (comptabilité en droits constatés) | Receveur, ordonnateur | Balance, états financiers | [S12] |
| **≤ 31 mars N+1** | Vote du **compte administratif** (ordonnateur) et examen du **compte de gestion** (receveur) en session du conseil (sous la loi 2009/011, art. 92 : vote ≤ 31/03, approbation ≤ 30/04) ; l'instruction de 2023 cite l'art. 441 CGCTD pour un arrêté des comptes au 31 mars N+1 | Maire, conseil, receveur | Compte administratif, compte de gestion | [S12], [S23] — **à confirmer** sous le CGCTD |
| ≤ 30 avril N+1 (ancien régime) | Approbation du CA par la tutelle (avis préalable du ministre selon une instruction MINAT citée ; *[CV]* le MINATD a cédé la tutelle des CTD au **MINDDEVEL** en 2018 : cette instruction est ancienne et sa validité est **à confirmer**) | Préfet / ministre | Arrêté | **à confirmer** |
| **≤ 31 mai N+1** (*[CV]* « 31/05 ou fin août selon les sources » d'après le volet A) | **Dépôt du compte de gestion** à la Chambre des comptes ; comptable « en défaut » 6 mois après l'échéance | Receveur municipal | Compte de gestion + pièces | [S76], [S77] — **à confirmer** (échéance divergente ; texte de base non identifié) |

### 3.3 Structure et règles du budget

- **Unité, universalité, équilibre réel** : budget unique en deux sections (fonctionnement / investissement), présenté selon la nomenclature du décret n° 2021/3353/PM — source secondaire [S18], [S26].
- **Ratios** (art. 417 CGCTD cité par Ecomatin ; repris par la circulaire 2024) : « les prévisions des dépenses d'investissement doivent être fixées à un taux minimum de 40 % des dépenses totales ; les prévisions des dépenses de fonctionnement ne doivent pas excéder le taux de 60 % des dépenses totales » ; et « les dépenses de personnels n'excéderont pas 35 % des dépenses de fonctionnement » (circulaire 2024). Pour les régions : investissement ≥ 60 % — source secondaire [S14], [S19].
- **Budget-programme** : la circulaire pour 2026 exige que « toutes les CTD s'arriment au budget programme » ; 30 communes pilotes avaient été retenues en 2019 — source secondaire [S16], [S66]. Une part minimale de 30 % des crédits pour l'apurement des arriérés a été signalée pour 2026 — **à confirmer**.
- **Annexes** : plan de développement, sources de financement, niveau d'endettement global de la CTD et de ses établissements publics ; inventaire du patrimoine cosigné (2027) — source secondaire [S15], [S16].

### 3.4 Chaîne de la dépense (processus)

| Étape | Acteur | Ce qui se passe | Document | Contrôle |
|---|---|---|---|---|
| 1. Expression du besoin | Service demandeur | Demande d'achat / bon de commande, ou procédure de marché public (décret 2018/366 : commission de passation, ARMP) | Demande, DAO, contrat | Disponibilité des crédits sur la ligne/programme |
| 2. **Engagement** | Maire (ordonnateur) | Acte créant l'obligation ; réservation de crédit | Bon d'engagement / contrat | **Visa du contrôleur financier** (ou du comptable s'il cumule) : sans visa, « suspension absolue de paiement » |
| 3. Service fait | Service / commission de réception | Réception des fournitures ou travaux | PV de réception, bordereau de livraison | — |
| 4. **Liquidation** | Ordonnateur | Vérification de la dette et arrêt du montant | Facture certifiée, décompte | Pièces justificatives (nomenclature J9) |
| 5. **Ordonnancement** | Ordonnateur | Émission du **mandat de paiement** | Mandat + bordereau d'émission | — |
| 6. Prise en charge et contrôle | Receveur municipal | Contrôle de régularité (qualité de l'ordonnateur, disponibilité des crédits, imputation, pièces, service fait, caractère libératoire) ; peut rejeter ; l'ordonnateur peut le **réquisitionner** selon le RGCP | Mandat visé ou note de rejet | Responsabilité personnelle et pécuniaire du comptable |
| 7. **Paiement** | Receveur municipal | Virement (sous-compte CUT, banque autorisée, Trésor Pay) ou caisse | Quittance / ordre de virement | Comptabilité auxiliaire des paiements |

Comptabilités tenues : l'ordonnateur tient « une comptabilité auxiliaire des liquidations et des ordonnancements », le comptable « une comptabilité auxiliaire des encaissements et des paiements » — source secondaire [S10], [S12].

### 3.5 Chaîne de la recette (processus)

**a) Impôts locaux et CAC (régime 2024/020 + arrêté du 15/05/2026)**
1. L'**USFL** recense les contribuables (marchés, commerces, immeubles) et transmet les fichiers à la DGI (avant le 31 janvier).
2. Le **CFLP** (DGI) fait l'assiette, émet les avis et **recouvre** (paiement en ligne/mobile possible : MTN MoMo `*206*1#`, Orange Money `#150*3*4*2#`, Trésor Pay — *[CV]* codes USSD tirés d'un seul article de presse [S74], **à confirmer** avant toute documentation utilisateur).
3. La DGI/le Trésor **reverse** : IGS reversé directement sur les comptes des communes à **CAMPOST** (10,3 milliards FCFA pour 2025, communiqué MINFI n° 702 du 18/05/2026) ; CAC répartis (28 % retenue de base / 42 % FEICOM pour péréquation selon le décret 2018/3633) ; centralisation FEICOM puis redistribution trimestrielle.
4. L'USFL produit un **rapport mensuel** à l'exécutif ; le receveur comptabilise les reversements.
→ La commune **n'émet plus** de titres pour ces impôts (art. 13 de l'arrêté du 15/05/2026 — source secondaire, **à confirmer** sur le texte).

**b) Redevances et produits du domaine (restent communaux, au moins à titre transitoire)**
Liste rapportée par la presse à partir de la loi 2024/020 et du communiqué conjoint : **droits d'abattage du bétail, droits de fourrière, loyers des espaces aménagés des marchés, droits sur les permis de bâtir ou d'implanter, droits d'occupation des parkings, parcs de stationnement et quais**, plus d'autres redevances (au total « six » ou « neuf » selon les articles — **à confirmer**) [S36], [S37].
1. **Liquidation** par l'ordonnateur (délibération fixant les tarifs) ; émission d'un **ordre de recette** (titre) « à partir du système d'information budgétaire et comptable » (instruction 2023) [S12].
2. **Prise en charge** par le receveur, puis recouvrement : au comptant par **régisseur / agent intermédiaire de recettes** contre « délivrance d'un reçu » (logique de la loi 2009/019 pour les droits journaliers) [S97], ou paiement direct.
3. **Versement** des fonds de la régie au receveur ; comptabilisation ; rapprochement.
4. Depuis l'arrêté 080/CAB/PM, le paiement électronique des recettes publiques doit passer par **Trésor Pay** (code unique, quittance imprimable ; Mobile Money, dépôt CAMPOST, virement) [S71], [S72].

**c) Transferts** : DGD (décret annuel de répartition), dotations de fonctionnement et d'investissement, crédits transférés par les ministères sectoriels (143,79 milliards FCFA en 2026, dont 134,09 milliards aux communes — presse), FEICOM (péréquation, prêts, subventions), coopération décentralisée.

### 3.6 Ressources de la commune — panorama

| Ressource | Régime actuel | Qui émet / recouvre | Niveau |
|---|---|---|---|
| **Impôt général synthétique (IGS)** | Créé par la loi 2024/020, **libératoire**, remplace l'impôt libératoire et le régime simplifié (RSI) ; intègre la patente des petits contribuables et plusieurs taxes communales (dont la **taxe d'hygiène et salubrité**) ; seuil de CA de 50 M FCFA. *[CV]* Le même dossier (J12) attribue la **fusion RSI + IL** à la **LF 2026**. Hypothèse : la loi 2024/020 aurait remplacé l'IL dès 2025 (des reversements d'IGS existent pour l'exercice 2025), puis la LF 2026 aurait absorbé le RSI, ce qui expliquerait le seuil de 50 M. **À confirmer** sur les deux textes | DGI → reversé aux communes (CAMPOST) | source secondaire (périmètre exact et seuil : **à confirmer**) |
| **Centimes additionnels communaux (CAC)** | Historiquement 10 % sur TVA, IS, IRPP, IRCM ; **étendus** par la loi 2024/020 aux droits d'accises, à la TSR et aux droits d'enregistrement sur la commande publique (≈ +43 Mds FCFA estimés par la DGI) | DGI → Trésor → FEICOM / commune | source secondaire |
| **Taxe foncière** | Impôt local ; exonérations (écoles, formations sanitaires, biens publics) | DGI | source secondaire |
| **Taxe de développement local (TDL)** | Maintenue ; forfait selon salaire (ex. 3 000 FCFA/an pour 62 000–75 000 FCFA/mois) | Retenue par l'employeur / DGI | **à confirmer** |
| Droit de timbre automobile | Soumis à péréquation : 50 % commune de localisation / 50 % FEICOM, sans retenue | DGI → FEICOM | source secondaire (régime ancien, à vérifier) |
| Redevance forestière annuelle (RFA) | Part communale (20 % commune, 20 % FEICOM, 10 % communautés riveraines, 50 % État selon un arrêté) | DGI | **à confirmer** (versions divergentes) |
| Taxe de séjour, droit de timbre sur la publicité | Instituées/maintenues par la loi 2024/020 | DGI ou commune selon le cas | **à confirmer** |
| **Redevances communales** (abattage, fourrière, loyers de marchés, permis de bâtir/implanter, parkings et stationnement, quais…) | Maintenues ; collecte communale **transitoire** jusqu'à la digitalisation. *[CV]* D'après le volet D, l'art. C 102 de la loi 2024/020 prévoit que les loyers des espaces aménagés des marchés sont « liquidés et collectés par les services fiscaux de l'État ». La collecte communale n'est donc qu'une **dérogation provisoire** | Commune (régie + receveur), à titre transitoire | source secondaire (liste : **à confirmer**) |
| Droits de place sur les marchés (ancien régime) | Supprimés ou absorbés selon certaines analyses ; seul le loyer des « espaces aménagés » est cité dans la liste 2024 | — | **à confirmer** |
| Occupation temporaire de la voie publique (OTVP) | Supprimée selon la presse | — | **à confirmer** |
| Permis de bâtir | Ancien taux : 1 % de la valeur de la construction (CGI 2023) | Commune | **à confirmer** sous 2024/020 |
| Taxe de stationnement (transport urbain de personnes) | Ancien régime CGI | Commune | **à confirmer** |
| Produits du domaine et des services | Location de salles, état civil (droits de timbre), cimetières, etc. | Commune | à recenser chez le client |
| **DGD** | ≥ 15 % des recettes de l'État (art. 25 CGCTD) — non atteint | État | source secondaire |
| FEICOM | Péréquation CAC (145,1 Mds FCFA redistribués aux CTD en 2023) ; budget 2026 de 367,2 Mds FCFA | FEICOM | source secondaire |

### 3.7 Ordres de grandeur

- DGD : 252,6 Mds FCFA en 2023 (annexe LF) ; 2026 : 1 106,22 Mds FCFA annoncés pour l'ensemble des transferts « décentralisation » (804,11 investissement / 302,11 fonctionnement) contre 292,7 Mds dans un autre tableau — périmètres différents, **à confirmer** [S18], [S59], [S60].
- Fiscalité transférée attendue en 2026 : 603,59 Mds FCFA, dont 485,8 Mds pour les communes et 117,8 Mds pour les régions (annexes LF 2026, presse) — source secondaire.
- Transferts 2019-2024 : 2 312 Mds FCFA, « en deçà des 15 % » — source secondaire [S56].
- Recettes propres : 42,7 % des recettes totales des communes en moyenne (étude sur 360 communes, *Région et Développement* n° 58-2023) — source secondaire [S84]. *[CV]* Cette moyenne porte sur une période **antérieure à la loi 2024/020**. Depuis, les impôts locaux sont émis et recouvrés par la DGI : la notion de « recettes propres » a changé, et le chiffre ne doit pas servir à dimensionner les recettes actuelles.
- Trésor Pay : 16,2 Mds FCFA de recettes de services en 2025, 17 administrations seulement — source secondaire [S73].

---

## 4. Problèmes et irritants constatés

| # | Problème | Constat (citation courte) | Source | Niveau |
|---|---|---|---|---|
| P1 | **Retards de reversement des CAC** → arriérés de salaires | « plus de 70 % des communes camerounaises font actuellement face à des arriérés de salaires » ; jusqu'à 12 mois de retard (Santchou, Foumban, Galim) | [S47] | source secondaire (presse, source unique ; *[CV]* l'article, dont le titre porte sur les communes de l'Ouest, est la seule source de ce chiffre national : **à confirmer**) |
| P2 | Tensions de trésorerie reconnues officiellement | Communiqué du PM du 19/12/2025 : « graves tensions de trésorerie » liées au « non-reversement automatique des recettes fiscales » | [S47] | source secondaire |
| P3 | **Recentralisation fiscale mal outillée** | CFLP « pas encore déployés » ; arrêté du 15/05/2026 sans délai explicite ; « 80 collectivités n'ont pas achevé la mise en place de leurs unités de suivi » ; l'arrêté « ne dit pas d'où viendront leurs moyens de fonctionnement » | [S39], [S40], [S44], [S46] | source secondaire |
| P4 | Comptes CAMPOST promis mais peu alimentés | « après un dépôt initial symbolique, plus rien » | [S92] | **à confirmer** (tribune) |
| P5 | **Double saisie ordonnateur / receveur** | Ordonnateur sur SIM_ba, recette municipale sur « des applications développées localement, sans aucune interface entre les deux comptabilités » ; sous-utilisation à Douala et Yaoundé | [S67] | source secondaire (étude CVUC/MINATD, **antérieure à 2018** puisqu'elle cite le MINATD avant sa scission : le constat est peut-être **périmé** *[CV]*) |
| P6 | SIM_ba inadapté au **budget-programme** | « se révèle insuffisant pour répondre aux exigences de la réforme du budget-programme » ; utilisé « en monoposte » (Martap) | [S66] | source secondaire |
| P7 | **Dépôt tardif des comptes de gestion** | Taux de dépôt < 10 % avant 2019, 71 % après accompagnement PNDP ; en 2015, 110 comptes produits sur 3 282 attendus. *[CV]* Les chiffres divergent : le volet A cite « au-delà de 80 % » après l'appui du PNDP (EcoMatin) et 77,2 % pour 2024. Les 3 282 comptes attendus correspondent vraisemblablement à un **cumul pluriannuel**, puisque le pays compte environ 374 communes (**à confirmer**) | [S76], [S77], [S78] | source secondaire (taux récent : **à confirmer**) |
| P8 | Irrégularités relevées par la Chambre des comptes | Audit CU de Nkongsamba (2020-2023) : « nombreuses irrégularités et faiblesses structurelles », irrégularités dans la commande publique ; poursuites maire + receveur à Ngomedzap (2023) | [S75] | source secondaire |
| P9 | **Fuites de recettes en régie (tickets papier)** | Pas d'étude communale chiffrée trouvée ; analogie : péages routiers, ≈ 28 % des recettes potentielles échappent au circuit, dus à « un système de contrôle vétuste et largement manuel » et à « de faux tickets » (étude INS 2024) | [S87] | **à confirmer** pour les communes |
| P10 | Faible capacité de recouvrement | Un responsable de la recette municipale de Douala évoque une « incapacité à assurer le recouvrement efficace de leurs recettes propres » | [S85] | source secondaire |
| P11 | Volatilité des recettes | Douala 3e : émissions de 5,92 Mds (2022) à 4,59 Mds FCFA (2023), –22 % | [S89] | source secondaire |
| P12 | DGD très en deçà du plancher légal | ≈ 7 % des recettes de l'État en 2021 ; « moins de 5 % » en 2025 (4,51 % selon EcoMatin, volet A *[CV]*) | [S56], [S57] | source secondaire |
| P13 | Conflits de compétence sur la nomination des receveurs | 2020 : nominations à Yaoundé 6e/7e par le seul MINDDEVEL contestées par le MINFI | [S80] | source secondaire |
| P14 | Trésor Pay faiblement adopté | 17 administrations connectées en 2025 malgré l'obligation à 3 mois | [S73] | source secondaire |
| P15 | Retards de calendrier | Sessions de CA tenues en novembre (Dibombari 2024) ; rappels préfectoraux « à respecter les échéances légales » | [S24], [S98] | source secondaire |

---

## 5. Processus qui se prêtent à la digitalisation — et limites légales

### 5.1 Processus digitalisables (avec la brique Odoo 18 pressentie)

| # | Processus | Apport attendu | Brique Odoo (indicative) |
|---|---|---|---|
| D1 | **Préparation du budget-programme** (programmes → actions → activités → lignes de la nomenclature 2021/3353) avec contrôle automatique des ratios 40/60/35 et production des annexes | Supprime les tableurs, contrôle « règle d'or » avant le vote | Comptabilité analytique (plans analytiques = programmes/actions), `account_budget` (Enterprise) ou module spécifique `aite_mairie_budget` |
| D2 | **Modifications budgétaires** (virements, autorisations spéciales) avec circuit délibération → approbation et historique | Traçabilité des versions de crédits | Module spécifique (révisions de budget), Approbations, Documents |
| D3 | **Engagement** avec contrôle de disponibilité des crédits et circuit de visa (contrôleur financier) | Empêche l'engagement sans crédit | Achats + Approbations + contrôle budgétaire spécifique |
| D4 | **Liquidation / mandatement** : facture fournisseur, service fait (PV de réception), pièces justificatives jointes, bordereau d'émission | Dossier de mandat complet et numérique | Comptabilité fournisseurs, Documents, Signature |
| D5 | **Interface ordonnateur ↔ receveur** : transmission des mandats et titres, motif de rejet, suivi des paiements | Fin de la double saisie (P5) — cœur de la valeur | Portail ou rôle « receveur » cloisonné dans la même base, journaux distincts |
| D6 | **Régies et redevances** (marchés, abattoir, fourrière, parkings, permis de bâtir) : registre des emplacements/assujettis, tarifs par délibération, **quittances numérotées** imprimées ou SMS, encaissement mobile, arrêté de caisse quotidien du régisseur, versement au receveur | Réduction des fuites (P9, P10), recettes prévisibles | PdV/Point de vente mobile, Facturation récurrente (loyers de marché), Location, module spécifique « Régies » |
| D7 | **Paiement électronique** via **Trésor Pay** (ou Mobile Money connecté) et rapprochement automatique des encaissements | Conformité à l'arrêté 080/CAB/PM, traçabilité | Fournisseur de paiement spécifique / import des relevés Trésor Pay, rapprochement bancaire |
| D8 | **Fichier des contribuables pour l'USFL** (recensement géolocalisé, transmission à la DGI avant le 31/01, suivi des avis et des reversements, rapport mensuel) | Rôle légal de la commune après 2026 | Contacts + Field Service / formulaires mobiles, Tableaux de bord, Feuille de calcul |
| D9 | **Suivi des transferts** (CAC trimestriels, IGS, DGD, FEICOM) : attendus vs reçus, relances | Visibilité sur la trésorerie (P1, P2) | Comptabilité + tableau de bord spécifique |
| D10 | **Comptabilité générale en droits constatés** (plan comptable 2021/3352) avec immobilisations et stocks (matières) | Conformité instruction 2023 | Comptabilité, Immobilisations, Inventaire |
| D11 | **Compte administratif et données du compte de gestion** : états d'exécution (prévisions / émissions / recouvrements / restes à recouvrer ; engagements / mandats / paiements), export pour le conseil et la tutelle | Respect des délais (P7, P15) | Rapports QWeb spécifiques, Feuille de calcul |
| D12 | **Marchés publics communaux** : plan de passation, suivi des contrats, cautions, décomptes | Réduction des irrégularités (P8) | Achats, Projets, Documents |
| D13 | **Paie du personnel communal** et suivi des arriérés | Respect du plafond 35 % | Paie (localisation Cameroun à étudier) |
| D14 | **Tableau de bord du maire** et publication (transparence) | Pilotage, redevabilité | Tableaux de bord, Site web |

### 5.2 Ce qui ne peut pas (ou ne doit pas) être digitalisé — contraintes

| # | Contrainte | Conséquence pour la solution |
|---|---|---|
| C1 | **Séparation ordonnateur / comptable** (RGCP ; fonctions « incompatibles ») | Le maire et ses services ne doivent **jamais** pouvoir valider un paiement ni modifier une écriture du receveur ; droits Odoo cloisonnés, journaux et caisses du receveur hors de portée de l'ordonnateur ; le receveur peut avoir son propre outil (MINFI) → prévoir une interface plutôt qu'imposer Odoo. |
| C2 | **Compétence fiscale de la DGI** (loi 2024/020, arrêté du 15/05/2026) | La commune ne peut plus émettre de titres ni encaisser les **impôts** (IGS, taxe foncière, CAC…) : Odoo sert au **suivi** (USFL), pas au recouvrement de ces impôts. Seules les redevances et produits du domaine restent encaissables, et parfois seulement à titre transitoire. |
| C3 | **Trésor Pay obligatoire** et fermeture des plateformes non connectées | Pas de passerelle de paiement « maison » pour les recettes publiques sans connexion à Trésor Pay ; à valider avec le Trésor (API ? fichiers ?). |
| C4 | **Fonds au CUT** (sous-compte), ouverture de comptes bancaires soumise à autorisation du MINFI | Les encaissements mobiles doivent aboutir sur le compte du receveur, pas sur un compte de l'ordonnateur. |
| C5 | **Actes délibératifs et de tutelle** : vote du budget et du CA, approbation préfectorale, 12 exemplaires papier | Odoo prépare et archive ; le vote, la signature et l'approbation restent des actes formels (valeur de la signature électronique pour ces actes : **à confirmer**). |
| C6 | **Formats imposés** : nomenclature budgétaire, plan comptable, compte de gestion déposé à la Chambre des comptes avec pièces | Plan comptable et nomenclature à paramétrer à l'identique ; dépôt des pièces originales probablement encore papier (**à confirmer**). |
| C7 | **Nomenclature des pièces justificatives** | Le dossier numérique ne remplace pas la pièce originale exigée par le comptable tant que les textes ne le prévoient pas. |
| C8 | **Code des marchés publics** et plateformes nationales (ARMP, COLEPS/marchés publics en ligne) | Odoo ne remplace pas la publicité légale ni les commissions de passation. |
| C9 | **Protection des données** (loi n° 2024/017) | Fichier des contribuables = données personnelles : déclaration/autorisation auprès de l'autorité, hébergement, durée de conservation. |
| C10 | Outils étatiques existants (SIM_ba, PROBMIS, SIGIT DGI) | Risque de doublon : clarifier si la tutelle impose SIM_ba ou un futur système intercommunal du MINFI ; prévoir import/export. |

---

## 6. Questions à poser à la mairie cliente

**Organisation et outils**
1. Quel est le nom de la commune, son type (commune, commune d'arrondissement, communauté urbaine) et sa population ? Y a-t-il un contrôleur financier affecté ou le receveur cumule-t-il ?
2. Quel logiciel utilisent aujourd'hui l'ordonnateur (SIM_ba ? version, monoposte ou réseau ?) et le receveur ? Comment circulent les mandats et les titres entre les deux ?
3. Le receveur municipal accepte-t-il de travailler dans la même plateforme (avec un espace cloisonné) ou faut-il une interface avec son outil ?
4. La tutelle (préfecture, MINDDEVEL, MINFI) impose-t-elle un outil ou un format d'échange ?

**Budget**
5. Le budget 2026 a-t-il été élaboré en mode programme ? Pouvez-vous fournir le budget 2026, le budget 2027 voté, les deux derniers comptes administratifs et comptes de gestion, et les lettres-circulaires reçues ?
6. Combien de modifications budgétaires par an ? Quel circuit et quels délais d'approbation constatez-vous ?
7. Les ratios 40/60/35 sont-ils respectés ? Quels arriérés (fournisseurs, salaires) ?

**Recettes**
8. Quelles redevances la commune encaisse-t-elle encore en 2026 (abattoir, fourrière, marchés, parkings, permis de bâtir, état civil, location de salles…) ? Montants annuels par nature ?
9. Comment sont organisés les régies et les collecteurs (nombre, tickets pré-numérotés, fréquence des versements au receveur, contrôles) ? Pertes estimées ?
10. L'USFL est-elle créée (délibération, approbation) ? Qui la compose ? Le fichier des contribuables existe-t-il et sous quelle forme ?
11. Quels montants de CAC, IGS, DGD et FEICOM ont été reçus en 2025-2026, avec quels retards ? Le compte CAMPOST est-il alimenté ?
12. La commune est-elle connectée à Trésor Pay ? Utilise-t-elle Mobile Money (compte marchand ? au nom de qui ?) ?

**Dépenses, comptabilité, contrôles**
13. Volume annuel de mandats, de fournisseurs et de marchés ? Existe-t-il un plan de passation et une commission interne ?
14. La comptabilité en droits constatés (plan comptable 2021) et l'inventaire du patrimoine sont-ils en place ?
15. Quels ont été les observations de la Chambre des comptes, du contrôle supérieur de l'État ou de la tutelle lors des derniers contrôles ?
16. Quelles sont les dates réelles de vote du budget, du CA et de dépôt du compte de gestion les trois dernières années ?

**Contraintes techniques et juridiques**
17. Connexion internet et électricité à la mairie et sur les marchés ; smartphones des collecteurs ?
18. Les actes signés électroniquement sont-ils acceptés par la préfecture et le receveur ?
19. Qui sera propriétaire des données et où seront-elles hébergées (loi n° 2024/017) ?
20. Quels financements (budget communal, FEICOM, PNDP, coopération) pour le projet ? Le projet doit-il passer par un marché public (seuils) ?

---

## 7. Sources numérotées

*Date de consultation de toutes les sources : 14/12/2026. Niveau : « SS » = source secondaire (extrait indexé de texte officiel ou presse/doctrine) ; « AC » = à confirmer. Aucune source n'a pu être lue intégralement (sites bloqués par le réseau de la session).*

| # | Titre / auteur | URL | Niveau |
|---|---|---|---|
| S1 | Loi n° 2019/024 du 24/12/2019 portant CGCTD — PDF MINDDEVEL | https://www.minddevel.gov.cm/wp-content/uploads/2022/08/LOI_N%C2%B0_2019_024_DU_24_DECEMBRE_2019_PORTANT_CODE_GENERAL_DES_COLLECTIVITES.pdf | SS (non lu, bloqué) |
| S2 | FAOLEX — notice de la loi n° 2019/024 | https://www.fao.org/faolex/results/details/en/c/LEX-FAOC192567 | SS |
| S3 | InforMEA — notice de la loi n° 2019/024 (textes abrogés) | https://www.informea.org/en/content/legislation/loi-ndeg-2019024-du-24-decembre-2019-portant-code-general-des-collectivites | SS |
| S4 | MINDDEVEL — Code des CTD digitalisé | https://minddevel.gov.cm/index.php/code-des-ctd-digitalise | SS |
| S5 | MINDDEVEL — Code en langage convivial ; Commune de Limbé, livre III CGCTD | https://www.minddevel.gov.cm/code-en-langage-convivial/ ; https://www.limbe.cm/livre-troisieme-des-regles-applicables-aux-communes-loi-2019024-du-24-dec-2019-portant-code-general-des-collectivites-territoriale.html | SS |
| S6 | La Base Lextenso — Cameroun : loi portant régime financier de l'État et des autres entités publiques (2018) | https://www.labase-lextenso.fr/l-essentiel-droits-africains-des-affaires/2018-n11/cameroun-loi-portant-regime-financier-de-l-etat-et-des-autres-entites-publiques-DAA111u7 | SS |
| S7 | MINFI — Régime financier de l'État et des autres entités publiques (collection Essentiels) | https://minfi.gov.cm/wp-content/uploads/2023/06/REGIME_FINANCIER_ETAT_AUTRES_ENTITES_PUBLIQUES_COLLECTION_ESSENTIELS_REFORME-1.pdf | SS |
| S8 | Cour suprême — Loi n° 2018/012 du 11/07/2018 | https://coursupreme.cm/publication/detail/ND/loi-n%C2%B02018012-du-11-juillet-2018-portant-regime-financier-de-letat-et-des-autres-entites-publiques | SS |
| S9 | Cairn — « Le contrôle financier spécialisé en droit camerounais » (GFP 2021) | https://shs.cairn.info/article/GFP_2102_0090?lang=fr&ID_ARTICLE=GFP_2102_0090 | SS |
| S10 | MINFI — RGCP, décret n° 2020/375 (intégral) | https://minfi.gov.cm/wp-content/uploads/2023/06/INTEGRAL_RGCP_ULTIMATE.pdf | SS |
| S11 | Présidence — décret n° 2020/375 (PDF) | https://www.prc.cm/files/56/93/2a/28010b37bc420823946fdfc95e4ba7cc.pdf | SS |
| S12 | PSSFP — Instruction conjointe n° 0000929 MINFI/MINDDEVEL du 14/09/2023 (comptabilité des CTD) | https://bibliotheque.pssfp.net/index.php/institutions/institutions-internationales/cdeao/les-collectivites-territoriales-decentralisees/instructions-1/2033-instruction-conjointe-n-0000929-minfi-minddevel-du-14-septembre-2023-relative-a-la-tenue-de-la-comptabilite-des-ctd/file | SS |
| S13 | Scribd — même instruction (résumé) | https://www.scribd.com/document/728820752/instruction-conjointe-n-0000929-MINFI-MINDDEVEL-du-14-septembre-2023-relative-a-la-tenue-de-la-comptabilite-des-CTD-1 | SS |
| S14 | MINFI — Lettre-circulaire conjointe n° 00000025 du 03/10/2023 (budgets CTD 2024) | https://minfi.gov.cm/wp-content/uploads/2023/10/lettre_circulaire_conjointe_N0000025_du_03_oct_2023_preparation_budget_CTD_2024.pdf | SS |
| S15 | DGB — « Budget 2027 des CTD » | https://www.dgb.cm/budget-2027-des-ctd-le-cameroun-mise-sur-des-collectivites-plus-autonomes-plus-efficaces-et-plus-proches-des-populations/ | SS |
| S16 | DGB — « Préparation des budgets des CTD pour l'exercice 2026 » | https://www.dgb.cm/preparation-des-budgets-des-ctd-pour-lexercice-2026-les-orientations-de-la-lettre-circulaire-y-relative-sont-connues/ | SS |
| S17 | MINFI — Lettre-circulaire relative à l'exécution des budgets des CTD 2026 | https://minfi.gov.cm/en/circular-letter-on-the-execution-monitoring-and-control-of-the-execution-of-ctd-budgets-for-fiscal-year-2026/ | SS |
| S18 | DGB — Documents annexes relatifs à la décentralisation, LF 2026 | https://www.dgb.cm/wp-content/uploads/2025/12/DOCUMENTS-ANNEXES-RELATIF-A-LA-DECENTRALISATION-LF-2026_fr.pdf | SS |
| S19 | Ecomatin — « L'investissement fixé à 60 % dans le budget régional » (art. 417) | https://ecomatin.net/decentralisation-linvestissement-fixe-a-60-dans-le-budget-regional | SS |
| S20 | MINFI — Lettre-circulaire conjointe n° 00007497 du 11/11/2020 (budgets 2021) | https://minfi.gov.cm/lettre-circulaire-conjointe-n-00007497-lc-minddevel-minfi-du-11-nov-2020/ | SS |
| S21 | MINFI — Le régime financier des CTD (guide, ancien régime) | https://www.minfi.gov.cm/wp-content/uploads/2017/01/Le_regime_financier_des_collectivites_territoriales_decentralisees.pdf | SS (abrogé) |
| S22 | Loi n° 2009/011 du 10/07/2009 (régime financier des CTD) | https://www.droitcamerounais.info/files/128.07.09-loi-du-10-juillet-2009_Collectivites-territoriales_regime-financier.pdf | SS (abrogée) |
| S23 | Villes et Communes — Garoua 2e, adoption des comptes (art. 92 loi 2009/011) | https://www.villesetcommunes.info/actu/commune-de-garoua-2eme-examen-adoption-comptes-administratifs-de-gestion/ | SS |
| S24 | La Voix de la Cité — Dibombari, adoption du CA (art. 468 CGCTD) | https://lavoixdelacite.com/2024/12/01/commune-de-dibombari-adoption-du-compte-administratif-sur-fond-de-brouille/ | SS |
| S25 | SPM — Décret n° 2019/3187/PM (nomenclature budgétaire de l'État) | https://www.spm.gov.cm/site/sites/default/files/decret_3187_pm_nomenclature_budgetaire.pdf | SS |
| S26 | Cameroon Tribune — « Il y a un problème de ressources humaines pour porter la réforme » | https://www.cameroon-tribune.cm/article.html/52131/fr.html/ | SS |
| S27 | JuriAfrica — Loi n° 2024/020 (Journal officiel) | https://www.juriafrica.com/lex/link/loi-2024-020-24-decembre-2024/56223.htm | SS |
| S28 | Présidence — Law n° 2024/020 (version anglaise) | https://www.prc.cm/files/32/ea/43/0fa8ce2deb1f947cbcaaf39c32d044a9.pdf | SS |
| S29 | MINMIDT — Loi 2024 sur la fiscalité locale (PDF) | https://www.minmidt.cm/wp-content/uploads/2025/06/LOI-2024-SUR-LA-FISCALITE-LOCALE.pdf | SS |
| S30 | DGI/MINFI — « La nouvelle loi portant fiscalité locale : enjeux et perspectives » (conférence 2025) | https://minfi.gov.cm/wp-content/uploads/2025/02/DGI_EXPOSE_CONFERENCE_ANNUELLE_2025.pdf | SS |
| S31 | DGB — Exposé des motifs LF 2026 | https://www.dgb.cm/wp-content/uploads/2025/12/Expose-des-Motifs_LF-2026_fr.pdf | SS |
| S32 | La Base Lextenso — « Cameroun : réforme de la loi portant fiscalité locale » (2025) | https://www.labase-lextenso.fr/l-essentiel-droits-africains-des-affaires/2025-n2/cameroun-reforme-de-la-loi-portant-fiscalite-locale-DAA202v3 | SS |
| S33 | Dayspring Law Firm — « The 2024 law on local taxation » | https://dayspringlaw.com/the-2024-law-on-local-taxation/ | SS |
| S34 | Bitanga Law Firm — « À propos de la nouvelle loi portant fiscalité locale » | https://bitanga-lawfirm.com/a-propos-de-la-nouvelle-loi-portant-fiscalite-locale-au-cameroun/ | SS |
| S35 | Haurizon News — vulgarisation de la loi de fiscalité locale (Douala) | https://haurizonnews.com/cameroun-vulgarisation-de-la-loi-portant-fiscalite-locale-la-caravane-se-deploie-a-douala | SS |
| S36 | Ecomatin — « Les communes conservent provisoirement la collecte de neuf taxes » | https://ecomatin.net/cameroun-les-communes-conservent-provisoirement-la-collecte-de-neuf-taxes | SS |
| S37 | Komiaza — synthèse du communiqué conjoint MINFI-MINDDEVEL | https://www.komiaza.com/single/256/fiscalit%C3%A9-locale-voici-la-synth%C3%A8se-du-communiqu%C3%A9-conjoint-minfi-minddevel | SS |
| S38 | MINFI — « Fiscalité locale : le MINFI et le MINDDEVEL renforcent la mobilisation des recettes des CTD » | https://minfi.gov.cm/fiscalite-locale-le-minfi-et-le-minddevel-renforcent-la-mobilisation-des-recettes-des-ctd/ | SS |
| S39 | allAfrica — « Les communes perdent le contrôle de leurs impôts » (19/05/2026) | https://fr.allafrica.com/stories/202605190174.html | SS |
| S40 | allAfrica — « Les paradoxes d'une décentralisation sous tutelle » (01/06/2026) | https://fr.allafrica.com/stories/202606010390.html | SS |
| S41 | Économie du Cameroun — « Le maire ordonnateur, le receveur comptable, dépouillés… » (25/05/2026) | https://economieducameroun.info/2026/05/25/gestion-publique-le-maire-en-tant-quordonnateur-le-receveur-municipal-en-tant-que-comptable-depouilles-de-leur-pouvoir-de-decision-sur-la-fiscalite-locale/ | SS |
| S42 | 237online — « Fiscalité locale : ce qui change après l'arrêté du 15 mai 2026 » | https://www.237online.com/fiscalite-locale-arrete-mai-2026-cameroun/ | SS |
| S43 | Reproduction de l'arrêté conjoint n° 0043/MINDDEVEL/MINFI du 15/05/2026 (site tiers) | https://groupelimmigrant.com/article.php?slug=republique-du-cameroun-paix-travail-patrie-arrete-conjoint-n-0043-mindevel-minfi-du-15-mai-2026-fixant-les-modalites-de-creation-et-d-organisation-des-unites-de-suivi-de-la-fiscalite-locale-au-sein-des-collectivites-territoriales-decentralisees | AC |
| S44 | Investir au Cameroun — « 80 collectivités n'ont pas achevé la mise en place de leurs unités de suivi » | https://www.investiraucameroun.com/fiscalite/1611-24125-fiscalite-locale-80-collectivites-n-ont-pas-acheve-la-mise-en-place-de-leurs-unites-de-suivi | SS |
| S45 | News du Cameroun / Actu Cameroun — « Les mairies demandent l'instauration d'une période transitoire » (22/12/2025) | https://actucameroun.info/2025/12/22/recouvrement-des-recettes-fiscales-les-mairies-demandent-linstauration-dune-periode-transitoire/ | SS |
| S46 | Stopblablacam — « La centralisation de la collecte relance le débat sur l'autonomie des communes » | https://www.stopblablacam.com/economie/2605-16247-fiscalite-locale-la-centralisation-de-la-collecte-relance-le-debat-sur-l-autonomie-des-communes | SS |
| S47 | Data Cameroon — « Retards des CAC : les communes de l'Ouest au bord de l'asphyxie financière » | https://datacameroon.com/retards-des-cac-les-communes-de-louest-au-bord-de-lasphyxie-financiere/ | SS |
| S48 | Ecomatin — « L'État reverse 10,3 milliards FCFA aux communes au titre de l'IGS » | https://ecomatin.net/cameroun-letat-reverse-103-milliards-fcfa-aux-communes-au-titre-de-limpot-general-synthetique | SS |
| S49 | Cameroun24 — « Près de 15 milliards de FCFA collectés avec l'IGS » | https://cameroun24.net/article/75805-pres-de-15-milliards-de-fcfa-collectes-avec-ligs-la-bonne-nouvelle-qui-cache-un-casse-tete-pour-les-pme.html | SS |
| S50 | SPM — Décret n° 2018/3633/PM du 09/05/2018 | https://www.spm.gov.cm/site/sites/default/files/PM_3633.pdf | SS |
| S51 | INS — Cahiers de l'Observatoire, financement du développement local 2006-2020 | https://ins-cameroun.cm/wp-content/uploads/2025/06/Cahiers-de-lObservatoire-Financement-du-developpement-local-au-Cameroun-de-2006-a-2020-18.11.2020.pdf | SS |
| S52 | L'Économie — « Les CTD ont reçu 145 milliards de FCFA du Feicom en 2023 » | https://leconomie.info/article/redistribution-des-centimes-additionnels-communaux-les-collectivites-territoriales-decentralisees-ont-recu-145-milliards-de-fcfa-du-feicom-en-2023 | SS |
| S53 | Investir au Cameroun — entretien P. C. Akoa (FEICOM), critère démographique | https://www.investiraucameroun.com/gestion-publique/1502-12152-philippe-camille-akoa-le-feicom-est-plus-que-jamais-engage-dans-le-developpement-du-secteur-productif-au-niveau-local | SS |
| S54 | Camerlex — « La répartition des centimes additionnels » ; circulaire d'application (bmtravel) | https://www.camerlex.com/la-repartition-des-centimes-additionnels-3909/ ; http://bmtravel.unblog.fr/circulaire-precisant-les-modalites-dapplication-de-la-loi-sur-la-fidcalite-locale/ | AC |
| S55 | Osidimbea — CAC | https://www.osidimbea.cm/memoires-sectorielles/fiscalite/cac/ | AC |
| S56 | Investir au Cameroun — « 2 312 milliards FCFA transférés aux CTD entre 2019 et 2024, en deçà des 15 % » | https://www.investiraucameroun.com/gouvernance/0812-22845-decentralisation-2-312-milliards-fcfa-transferes-aux-cdt-entre-2019-et-2024-en-deca-des-15-du-budget-de-l-etat | SS |
| S57 | Ecomatin — « Moins de 5 % des recettes de l'État consacrés à la décentralisation en 2025 » | https://ecomatin.net/cameroun-moins-de-5-des-recettes-de-letat-consacres-a-la-decentralisation-en-2025 | SS |
| S58 | Stopblablacam — seuil légal de 15 % sans échéance | https://www.stopblablacam.com/politique/2611-17052-decentralisation-le-cameroun-ne-fixe-toujours-pas-d-echeance-pour-l-application-du-seuil-legal-de-15 | SS |
| S59 | La Voix de l'Afrique — « plus de 1 100 milliards de FCFA pour les territoires en 2026 » | https://lavoixdelafrique.info/decentralisation-au-cameroun-lheure-du-grand-bond-en-avant-avec-plus-de-1-100-milliards-de-fcfa-pour-les-territoires-en-2026-3/29/01/2026/ | AC |
| S60 | News du Cameroun — « 804 milliards FCFA à investir dans les CTD en 2026 » | https://www.newsducamer.com/decentralisation-804-milliards-fcfa-a-investir-dans-les-ctd-en-2026/ | AC |
| S61 | MINDDEVEL — Décret n° 2009/248 (modalités d'évaluation et de répartition de la DGD) | https://www.minddevel.gov.cm/wp-content/uploads/2024/09/Decret-2009-248-modalites-evaluation-et-repartition-DGD.pdf | SS |
| S62 | SPM — Décret n° 2020/1730/PM (répartition de la DGD) | https://www.spm.gov.cm/site/sites/default/files/decret_2020_1730_pm.pdf | SS |
| S63 | Investir au Cameroun — budget 2026 du FEICOM (367,2 Mds FCFA) | https://www.investiraucameroun.com/politique/2212-22918-decentralisation-le-feicom-adopte-un-budget-2026-de-367-2-milliards-de-fcfa-en-hausse-de-18 | SS |
| S64 | PNDP — Les Échos du PNDP n° 91, « La révolution SIM_ba en marche » | https://www.pndp.org/documents/web_Les_Echos_PNDP_091.pdf | SS |
| S65 | AIMF — Modernisation de la chaîne budgétaire et comptable des communes du Cameroun | https://www.aimf.asso.fr/actions/modernisation-de-la-chaine-budgetaire-et-comptable-des-communes-du-cameroun/ | SS |
| S66 | News du Cameroun — « Sim_Ba, un frein à l'arrimage des CTD au budget-programme » | https://www.newsducamer.com/gestion-des-finances-locales-sim-_-ba-un-frein-a-larrimage-des-ctd-au-budget-programme/ | SS |
| S67 | CVUC/MINATD — Étude diagnostic des communautés urbaines (rapport final ; antérieure à 2018, date exacte **à confirmer**) | https://www.cvuc-uccc.com/national/images/stories/fichiers/Rapport_final_Etude_diagnostic_des_CU.pdf | SS |
| S68 | DGB — « PROBMIS : pour un système d'informations plus performant » | https://www.dgb.cm/probmis-pour-un-systeme-dinformations-plus-performant/ | SS |
| S69 | Business & Finance International — PROBMIS IA (2026) | https://businessfinanceint.com/au-cameroun-la-nouvelle-plateforme-de-gestion-budgetaire-bloque-linvestissement-public/ | SS |
| S70 | RFP/MINFI — Plan stratégique de réformes de la GFP 2024-2027 | https://rfp.cm/wp-content/uploads/2024/11/Plan-Strategique-de-Reformes-GFP_2024-2027.pdf | SS |
| S71 | SPM — Arrêté n° 080/CAB/PM du 28/05/2025 (TRESOR PAY) | https://www.spm.gov.cm/site/?q=fr%2Fcontent%2Farrete-n%C2%B0-080cabpm-du-28-mai-2025-instituant-une-plateforme-%C3%A9lectronique-d%C3%A9nomm%C3%A9e-tresor-pay | SS |
| S72 | Trésor public — FAQ Trésor Pay | https://tresorpublic.cm/fr/faq | SS |
| S73 | La Voix des Entreprises — « Trésor Pay franchit le cap des 16 milliards FCFA en 2025 » ; Digital Business Africa — Trésor Pay obligatoire | https://lavoixdesentreprises.info/2026/10/11/finances-publiques-tresor-pay-franchit-le-cap-des-16-milliards-fcfa-de-recettes-en-2025/ ; https://www.digitalbusiness.africa/recettes-non-fiscales-au-cameroun-tresor-pay-devient-obligatoire-le-pm-limpose-et-donne-trois-mois-pour-son-application/ | SS |
| S74 | Digital Business Africa — paiement des avis d'imposition via MoMo, Orange Money, Trésor Pay | https://www.digitalbusiness.africa/cameroun-la-dgi-simplifie-le-paiement-des-avis-dimposition-via-mtn-momo-orange-money-otp-et-tresor-pay/ | SS |
| S75 | Chambre des comptes — Rapports et avis (audits Nkongsamba, Makenene) | https://chambredescomptes.cm/en/publications/categories/rapports-et-avis | SS |
| S76 | Cameroon-Info — « Les receveurs municipaux formés au dépôt des comptes de gestion » | https://www.cameroon-info.net/article/cameroun-les-receveurs-municipaux-formes-a-lelaboration-et-au-depot-des-comptes-de-gestion-409614.html | SS |
| S77 | Stopblablacam — « Le PNDP forme les receveurs municipaux au dépôt des comptes de gestion » | https://www.stopblablacam.com/societe/2107-9147-decentralisation-le-pndp-forme-les-receveurs-municipaux-au-depot-des-comptes-de-gestion-des-communes | SS |
| S78 | Le Droit — « La Chambre des Comptes présente son rapport 2015 » | https://journal-ledroit.net/index.php/2016-02-15-05-17-51/nouveau-numero-nd031/208-n-43/1564-finances-publiques-la-chambre-des-comptes-presente-son-rapport-2015 | SS |
| S79 | Cour suprême — Loi n° 2003/005 du 21/04/2003 (Chambre des comptes) | https://coursupreme.cm/images/webcsc_medias/files/Loi_n%C2%B0_2003-005_du_21_Avril_2003_fixant_les_attributions_l_organisation_et_le_fonctionnement_de_la_Chambre_des_Comptes_de_la_Cour_Supr%C3%AAme.pdf | SS |
| S80 | Cameroon-Info — conflit MINFI/MINDDEVEL sur la nomination des receveurs municipaux | http://www.cameroon-info.net/article/cameroun-nomination-des-receveurs-municipaux-le-decret-du-president-paul-biya-portant-reglement-general-377334.html | SS |
| S81 | Mémoire Online — « Le contrôle de l'exécution du budget des collectivités territoriales » (2024) | https://www.memoireonline.com/07/24/14633/m_Le-controle-de-lexecution-du-budget-des-collectivites-territoriales-de15.html | SS (mémoire) |
| S82 | La Base Lextenso — « Un nouveau cadre juridique pour les comptables publics des CTD » (2024) | https://www.labase-lextenso.fr/l-essentiel-droits-africains-des-affaires/2024-n2/cameroun-un-nouveau-cadre-juridique-pour-les-comptables-publics-des-ctd-DAA202b9 | AC |
| S83 | JuriAfrica — Décret n° 2024/244 du 20/06/2024 | https://www.juriafrica.com/lex/decret-2024-244-20-juin-2024-56009.htm | SS |
| S84 | Région et Développement n° 58-2023 — Onana, transferts et recettes propres des communes | https://regionetdeveloppement.univ-tln.fr/wp-content/uploads/5-Onana.pdf | SS |
| S85 | La Voix du Koat — « Développement local : la piètre performance des communes (3) » | https://lavoixdukoat.com/developpement-local-la-pietre-performance-des-communes-3/ | SS |
| S86 | Villes et Communes — entretien J. R. Wafo, impôts communaux détournés | https://www.villesetcommunes.info/actu/jean-robert-wafo-centaines-de-milliards-destines-aux-communes-detournes-2011/ | AC (opinion) |
| S87 | Cameroun Actuel — « 3,43 milliards FCFA de recettes de péage se sont évaporés en 2023 » | https://camerounactuel.com/cameroun-343-milliards-fcfa-de-recettes-de-peage-se-sont-evapores-en-2023/ | SS (analogie) |
| S88 | PEFA — Évaluation de la performance de la GFP du Cameroun (2023) | https://www.pefa.org/sites/default/files/2023-12/CM-Sep23-PFMPR+GRPFM+CRPFM-Public%20with%20PEFA%20Check_0.pdf | SS |
| S89 | Économie du Cameroun — Douala 3e, recettes 2022-2024 | http://www.economieducameroun.info/en-chiffres-a-la-commune-darrondissement-de-douala-3e-les-recettes-ont-baisse-de-5-milliards-en-2023-a-4-milliards-de-fcfa-en-2024/ | SS |
| S90 | Afrilex — « Le recouvrement forcé de l'impôt contre les personnes publiques » (CUT, comptes bancaires) | https://afrilex.u-bordeaux.fr/wp-content/uploads/2025/02/Afrilex_MAOH-MAOH-Maurice-Le-recouvrement-force-de-limpot-contre-les-personnes-publiques-en-droit-fiscal-camerounais.pdf | SS |
| S91 | MINFI — Communication sur la nouvelle architecture du CUT | https://www.minfi.gov.cm/wp-content/uploads/2020/11/nouvelle_architecture_CUT_3.pdf | SS |
| S92 | Journal du Cameroun — « Centres fantômes et comptes vides » | https://fr.journalducameroun.com/centres-fantomes-et-comptes-vides-la-fiscalite-locale-au-bord-de-la-faillite-institutionnelle/ | AC (tribune) |
| S93 | SPM — Décret n° 2020/6635 (CONAFIL) ; Lextenso 2021 | https://www.spm.gov.cm/site/sites/default/files/decret_2020_6635.pdf ; https://www.labase-lextenso.fr/l-essentiel-droits-africains-des-affaires/2021-n9/cameroun-la-mise-en-place-d-un-comite-national-des-finances-locales-DAA200i3 | SS |
| S94 | CIO Mag — Loi n° 2024/017 du 23/12/2024 (données personnelles) | https://cio-mag.com/?p=59861 | SS |
| S95 | MINFI — Code des marchés publics, décret n° 2018/366 (intégral) | https://minfi.gov.cm/wp-content/uploads/2023/06/INTEGRAL_Code_des_marches_publics_ULTIMATE.pdf | SS |
| S96 | PSSFP — Loi n° 2009/019 du 15/12/2009 (fiscalité locale, abrogée) | https://bibliotheque.pssfp.net/index.php/textes-et-lois/lois/1519-loi-n-2009-019-du-15-dec-2009/file | SS (abrogée) |
| S97 | OpenCamer — Loi n° 2009/019 (droits de place, agent intermédiaire de recettes) | http://opencamer.blogspot.com/2013/09/loi-n-2009019-du-15-decembre-2009.html | SS (abrogée) |
| S98 | Kamer Infos + — Dibang, CA 2025 ; Cameroon Tribune — comptes communaux 2025 du Littoral | https://kamerinfosplus.com/2026/08/27/cameroun-commune-de-dibang-unanimite-autour-du-compte-administratif-2025-presente-par-lexecutif-communal/ ; http://www.cameroon-tribune.cm/article.html/77675/fr.html/littoral-comptes-communaux-2025-valides | SS |

---

### Textes primaires à obtenir en priorité (pour passer de « source secondaire » à « texte lu »)
1. Loi n° 2019/024 (CGCTD), articles 22-26, 372-486 (notamment 416-420, 425, 441, 466, 468) — Journal officiel ou MINDDEVEL.
2. Loi n° 2024/020 (fiscalité locale) — liste exacte des redevances communales, IGS, TDL, art. C 151.
3. Arrêté conjoint n° 0043/AC/MINDDEVEL/MINFI du 15/05/2026 (USFL, art. 13 et 14) et communiqué conjoint du 01/06/2026 (liste transitoire).
4. Décrets n° 2021/3352/PM et 2021/3353/PM (+ décret modificatif de 2023), instruction conjointe n° 0000929 du 14/09/2023, instruction sur les pièces justificatives.
5. Lettre-circulaire de préparation des budgets 2027 et lettre-circulaire d'exécution 2026.
6. Arrêté n° 080/CAB/PM du 28/05/2025 (Trésor Pay) et documentation technique d'intégration.
7. Décret n° 2018/3633/PM (péréquation) et décret annuel de répartition de la DGD.

---

## 8. Contre-vérification (14/12/2026)

**Méthode et limites.** La contre-vérification devait retrouver chaque source primaire **indépendamment** de celle citée par le chercheur. Elle n'a pas pu le faire :
- les hôtes officiels (minddevel.gov.cm, minfi.gov.cm, spm.gov.cm, prc.cm) restent injoignables ;
- le quota de recherches web de la session était épuisé dès la première requête ;
- les dossiers `telechargements/` (cgctd, rgcp_prc, regime_fin_minfi, instruction_2023…) sont **vides**.

Aucun fait n'atteint donc le niveau « texte lu ». Les verdicts reposent sur trois contrôles :
1. le **recoupement** avec les volets A, C et D, qui citent d'autres sources (circulaire de 2023, arrêté MINFI n° 000409/2020, EcoMatin, Droit Médias & Finance, LEGECAM) ;
2. la **cohérence interne** des numéros, des dates et des chiffres ;
3. les connaissances générales sur le droit camerounais, pour les seuls textes de référence anciens et largement documentés.

Sens des verdicts :
- **confirmé** : concordance d'au moins deux sources indépendantes, ou texte de référence notoire. Niveau maintenu à « source secondaire ».
- **corrigé** : valeur ou formulation à modifier ; le fichier a été corrigé sur place.
- **non vérifiable** : aucune source indépendante n'a pu être consultée ; le fait reste au niveau indiqué ou passe « à confirmer ».

Aucune affirmation n'a été **réfutée**.

| # | Affirmation (résumé) | Verdict | Correction / commentaire | Sources du recoupement |
|---|---|---|---|---|
| V1 | CGCTD (loi 2019/024 du 24/12/2019) ; abroge les lois 2009/011, 2004/017 et 2004/018 | **confirmé** | Abroge aussi la loi 2004/019 (régions). Le livre du régime financier n'est pas le « livre IV » de FAOLEX : le livre III porte sur les communes et le code compte 7 livres. Numéro exact et article d'abrogation **à confirmer** | Volet A [S22][S25] ; volet C (limbe.cm) ; FAOLEX/InforMEA |
| V2 | Loi 2018/012 du 11/07/2018 applicable aux CTD « sous réserve de leurs spécificités » | **confirmé** | Numéro et date notoires ; formule exacte et article **à confirmer** | S6, S7, S8 (Lextenso, MINFI, Cour suprême) |
| V3 | RGCP (décret 2020/375 du 07/07/2020) : séparation ordonnateur/comptable, receveurs municipaux et régionaux, sous-compte du CUT | **confirmé** | Numéro, date et principe d'incompatibilité concordants avec le volet A. Articles **à confirmer** | Volet A [S45] ; S10, S11, S91 |
| V4 | Comptables des régions, CU et CA nommés par le MINFI ; ceux des autres communes par arrêté conjoint ; conflit MINFI/MINDDEVEL en 2020 | **non vérifiable** (cohérent) | Le volet A cite un arrêté **MINFI seul**, n° 000409 du 03/09/2020, nommant les receveurs des CU et des CA, ce qui va dans le sens de la répartition annoncée. Ailleurs, il parle d'un arrêté conjoint en général. Le conflit de 2020 (Yaoundé 6e/7e) est concordant. Article du RGCP **à confirmer** | Volet A [S43][S44][S101] |
| V5 | Budget voté ≤ 15/12 N-1, approuvé sous 15 jours (≤ 30/12), 12 exemplaires, inventaire cosigné | **confirmé** (date et délais) / **non vérifiable** (12 exemplaires, inventaire) | Le 15/12 et les 15 jours se retrouvent aussi dans la circulaire de 2023 (volet A). L'article du CGCTD qui fixe la date reste **à confirmer**. Ajout : le calendrier est fixé par l'arrêté conjoint n° 00031 du 03/03/2021 | Volet A [S37][S38][S39] ; S15 |
| V6 | Transmission au représentant de l'État sous 7 jours (art. 425) | **confirmé** (délai) / **non vérifiable** (article) | Le délai de 7 jours se retrouve aussi dans le volet A. Numéro d'article non recoupé | Volet A [S38][S39] ; S20 |
| V7 | Art. 417 : investissement ≥ 40 %, fonctionnement ≤ 60 % ; personnel ≤ 35 % du fonctionnement (circulaire) ; régions ≥ 60 % | **non vérifiable** | Une seule source de presse (Ecomatin) et la circulaire de 2024. Le plafond de 35 % vient d'une **circulaire**, pas de la loi, et peut changer chaque année. La règle des 60 % pour les régions figure-t-elle à l'art. 417 ou dans la circulaire ? **À confirmer** | S14, S19 |
| V8 | Budgets 2026 en mode programme (circulaire du 11/08/2025, art. 416 al. 2, art. 418 et 420) | **non vérifiable** | Le volet A note que la bascule reste « approximative » en 2026 | S16 ; volet A [S41][S42] |
| V9 | Nomenclature budgétaire : décret 2021/3353/PM ; plan comptable : décret 2021/3352/PM (17/06/2021) | **non vérifiable** | Les deux numéros consécutifs n'ont pas été vérifiés un à un : une **inversion** n'est pas exclue. Le décret modificatif 2023/0486/PM est **à confirmer** | S18, S12 |
| V10 | Instruction conjointe n° 0000929 du 14/09/2023 : droits constatés, ordres de recettes émis depuis le système d'information | **non vérifiable** | Source unique (Scribd/PSSFP). La numérotation varie selon les copies (« N° 23/IC ») | S12, S13 |
| V11 | Délai du compte administratif sous le CGCTD incertain (ancien art. 92 de la loi 2009/011 : 31/03 et 30/04 ; art. 441 cité) | **non vérifiable** (« à confirmer » maintenu) | Le volet A n'est pas plus précis : « CA : 30/04 (loi 2009, à confirmer) » | Volet A [S40] |
| V12 | Compte de gestion ≤ 31/05 N+1 ; < 10 % avant 2019, 71 % après le PNDP ; 110/3 282 en 2015 | **corrigé** | Échéance divergente (« 31/05 ou fin août », volet A) : **à confirmer**. Taux après le PNDP : « au-delà de 80 % » (EcoMatin) contre 71 % ; 77,2 % pour 2024. Les 3 282 comptes sont probablement un cumul pluriannuel | Volet A [S70][S93][S94] |
| V13 | Loi 2024/020 du 23/12/2024 ; abroge la loi 2009/019 ; transposition au CGI (art. C 151) ; CGI 2024 antérieur | **corrigé** | Date : 23 **ou 24**/12/2024 (LEGECAM : 23 ; URL JuriAfrica : 24), **à confirmer** au JO. Selon le volet A, l'art. C 151 est l'article d'**abrogation** de la loi 2009/019 ; la clause de transposition est **à confirmer** | Volet A [S47][S48] ; volet D (J8) ; S27 |
| V14 | La loi 2024/020 crée l'IGS, qui remplace l'IL et le RSI ; CAC étendus (+43 Mds) ; CDI → CFLP | **corrigé** (nuance) | Contradiction interne : le § J12 attribue la fusion RSI + IL à la **LF 2026**. La loi 2024/020 a sans doute remplacé l'IL dès 2025 et la LF 2026 absorbé le RSI ; **à confirmer**. La transformation en CFLP résulte de l'arrêté n° 0000314/MINFI du 25/03/2025 (volet A) | Volet A [S52] ; S30, S31 |
| V15 | Arrêté conjoint n° 0043 du 15/05/2026 : USFL créée par délibération ; art. 13 : impôts locaux retirés aux ordonnateurs et comptables | **non vérifiable** | Concordant avec le volet A, mais à partir des mêmes sources. Une source date l'arrêté de 2025. L'art. 13 n'a pas été lu | S38–S43 ; volet A [S50] |
| V16 | Redevances encore collectées par les communes « en attendant la digitalisation » (6 ou 9) | **non vérifiable** (« à confirmer » maintenu) | Précision du volet D : selon l'art. C 102 de la loi 2024/020, les loyers des marchés sont « liquidés et collectés par les services fiscaux de l'État ». La collecte communale est donc une **dérogation provisoire** | Volet D (J8) ; S36, S37 |
| V17 | Taxe d'hygiène et salubrité intégrée à l'IGS ; OTVP supprimée ; droits de place incertains | **non vérifiable** (« à confirmer » maintenu) | Le volet D reprend l'intégration dans l'IGS, mais à partir de ce même volet B : ce n'est pas un recoupement indépendant | S35 |
| V18 | 10,3 Mds FCFA d'IGS reversés aux communes pour 2025 (communiqué MINFI n° 702 du 18/05/2026) | **non vérifiable** | Source unique. À rapprocher des « près de 15 Mds collectés avec l'IGS » [S49] (collecte ≠ reversement) | S48, S49 |
| V19 | Décret 2018/3633/PM du 09/05/2018 : 28 % de retenue de base, 42 % au FEICOM ; 145,1 Mds de CAC redistribués en 2023 | **non vérifiable** | Destination des 30 % restants non expliquée. La répartition est peut-être modifiée depuis la loi 2024/020. Le chiffre FEICOM 2023 (145 Mds) est cohérent avec le titre de S52 | S50, S51, S52 |
| V20 | Art. 25 CGCTD : DGD ≥ 15 % des recettes de l'État ; ≈ 7 % en 2021, < 5 % en 2025 | **confirmé** | Le volet A précise 4,51 % en 2025 (EcoMatin) | Volet A [S53][S54] ; S56, S57, S58 |
| V21 | DGD et transferts 2026 : 1 106,22 Mds ou 292,7 Mds (périmètres différents) | **non vérifiable** (« à confirmer » maintenu) | Sources de presse contradictoires ; seul un tableau de la LF 2026 (S18) tranchera | S18, S59, S60 |
| V22 | Arrêté n° 080/CAB/PM du 28/05/2025 (Trésor Pay), CTD comprises ; délai de 3 mois ; 17 administrations et 16,2 Mds en 2025 | **confirmé** (numéro, date, objet) / **corrigé** (champ) | Numéro et date concordants avec le volet A (tresorpublic.cm). L'inclusion des CTD est une **déduction** à partir de « autres entités publiques » ; la presse parle des recettes non fiscales des administrations. **À confirmer** | Volet A [S69] ; S71–S73 |
| V23 | SIM_ba (AIMF/PNDP) : 2012, 53 communes pilotes puis 276 ; aucune interface avec le receveur ; inadapté au budget-programme | **non vérifiable** | L'étude CVUC/**MINATD** sur l'absence d'interface date d'avant 2018 (le MINATD a été scindé en 2018 au profit du MINDDEVEL) : le constat peut être **périmé**. Le reproche lié au budget-programme est récent (S66) | S64–S67 |
| V24 | Plus de 70 % des communes en arriérés de salaires ; PM, 19/12/2025 : « graves tensions de trésorerie » | **non vérifiable** | Source unique (Data Cameroon) ; le titre de l'article porte sur l'Ouest. Le chiffre national est **à confirmer** | S47 |
| V25 | En 2026, 80 CTD sans USFL achevée ; CFLP pas encore déployés | **non vérifiable** | Tension apparente avec l'arrêté du 25/03/2025 qui crée les CFLP (volet A) : création sur le papier ≠ déploiement effectif | S39, S40, S44 ; volet A [S52] |
| V26 | Recettes propres = 42,7 % des recettes totales des communes | **non vérifiable** | Étude unique, sur une période antérieure à la loi 2024/020 : à ne plus utiliser pour dimensionner les recettes actuelles | S84 |
| V27 | Sans visa du contrôleur financier, le receveur suspend le paiement ; cumul possible des deux fonctions dans les CTD sans contrôleur | **non vérifiable** | Sources doctrinales (mémoire, Cairn) ; article du texte **à confirmer** | S9, S81 |
| V28 | Décret 2020/6635 (décembre 2020) « crée » le CONAFIL | **corrigé** (nuance) | Décret du Premier ministre (suffixe /PM), qui **organise** le comité ; sa création relèverait du CGCTD. Jour exact et article créateur **à confirmer** | S93 |
| V29 | Loi 2024/017 du 23/12/2024 (données personnelles) ; mise en conformité au 23/06/2026 | **confirmé** | Le volet C le confirme par deux autres sources : la loi est applicable depuis le 23/06/2026, après un délai de 18 mois, avec autorisation préalable des traitements. Son application au fichier de l'USFL est une déduction du chercheur | Volet C [S99][S100] ; S94 |

**Autres points du dossier corrigés ou signalés**
- Le constat de double saisie (P5) vient d'une étude CVUC/MINATD antérieure à 2018 : il est marqué comme peut-être périmé.
- L'instruction « MINAT » sur l'approbation du compte administratif est antérieure au transfert de la tutelle au MINDDEVEL (2018) : sa validité est **à confirmer**.
- Les codes USSD MTN/Orange (§ 3.5 a) viennent d'une source unique : **à confirmer**.
- L'arrêté conjoint n° 00031 du 03/03/2021 (calendrier budgétaire des CTD) et l'arrêté n° 0000314/MINFI du 25/03/2025 (CFLP) sont à ajouter à la liste des textes primaires à lire.

**Pour passer au niveau « texte lu »**, il faut faire autoriser `www.minddevel.gov.cm`, `minfi.gov.cm`, `www.spm.gov.cm`, `www.prc.cm` et `www.dgb.cm` dans les réglages réseau de la session. Il faut ensuite relire en priorité :
- les art. 25, 416-420, 425, 441, 468 et les dispositions finales du CGCTD ;
- les articles du RGCP sur la nomination des comptables des CTD ;
- l'art. C 151 de la loi 2024/020 ;
- l'arrêté n° 0043 du 15/05/2026 ;
- l'arrêté n° 080/CAB/PM ;
- les décrets 2021/3352/PM et 2021/3353/PM.
