# Volet E — Personnel communal, paie, gouvernance et contrôle

*Dossier de recherche pour la digitalisation d'une mairie camerounaise avec Odoo 18. Rédigé le 14/12/2026.*

> **Limite de méthode, à lire en premier.**
> Ce volet a été rédigé **sans accès au web**. Le quota de recherches web de la session était épuisé
> avant son démarrage (les volets A à D l'avaient consommé). Les hôtes des sources visées ne sont
> pas autorisés par le réseau de la session : la lecture directe a échoué (`villesetcommunes.info`,
> `inflexion.cd`, `camerounweb.com`, `oidp-afrique.org`). Le volet A signalait déjà le même blocage
> pour `minddevel.gov.cm` et `lex.cameroun.cc`.
> Le contenu repose donc sur deux bases, signalées à chaque ligne :
> - **les faits sourcés des volets A (institutions) et B (finances)** de la même recherche, notés
>   « source secondaire » avec la source d'origine (repère `[A-Sxx]` ou `[B-Sxx]`, voir §7) ;
> - **les connaissances générales de l'analyste** sur le droit camerounais (CGI, CNPS, Code du
>   travail, organes de contrôle). Elles n'ont pas été revérifiées dans une source pendant cette
>   session : elles sont **toutes notées « à confirmer »**, même quand elles sont probablement
>   exactes. C'est particulièrement vrai pour **les taux et barèmes de paie** du §3.4.
>
> **Aucun fait juridique n'est noté « texte lu ».** Avant tout usage contractuel ou paramétrage de
> paie, il faut relire les textes signalés au §7 (« À lire en priorité »).
>
> **Contre-vérification du 14/12/2026 (§8).** Elle a été faite elle aussi **sans web** : le quota de
> recherches était épuisé, et `bdd.pseau.org` et `www.fao.org` n'étaient pas autorisés. Elle repose
> sur le recoupement avec les volets A, B, C, D et F, sur la cohérence interne des dates, des
> institutions et des catégories de collectivités, et sur la lecture locale de la documentation et
> du code d'Odoo 18. Les corrections sont signalées dans le texte par *[CV]*. Seul le fait Odoo
> passe au niveau « texte lu ».
>
> **Vérification sur textes officiels du 15/12/2026 (§9).** Les sites officiels ont été rouverts :
> CGCTD (PDF MINDDEVEL), CGI édition officielle 2026 (DGI, qui reproduit aussi le décret CNPS
> n° 2016/072, l'ordonnance sur la redevance audiovisuelle et la loi sur le Crédit foncier et le
> FNE), RGCP (décret n° 2020/375), loi n° 2003/005 (Chambre des comptes), loi n° 2006/017
> (tribunaux régionaux des comptes), décrets n° 2023/422 (SG), n° 2006/088 (CONAC),
> n° 2013/287 (CONSUPE), n° 2013/159, n° 78/484, arrêté n° 00136 et arrêté conjoint de 2020 sur
> les receveurs (lu par OCR). Les passages corrigés ou confirmés portent la marque *[VT]* et sont
> récapitulés au §9, avec l'article et une citation. **Ce paragraphe remplace l'avertissement
> ci-dessus pour tous les points cités au §9** ; les autres points restent au niveau indiqué.

---

## 1. Synthèse

1. **Le statut de la fonction publique locale n'est pas en vigueur.** Le CGCTD (loi n° 2019/024 du 24/12/2019) le prévoit : « L'Etat met en place une fonction publique locale dont le statut est fixé par un décret du Président de la République » (art. 22 al. 3, **texte lu**). En attendant, « les modalités de gestion du personnel obéissent aux mécanismes actuellement en vigueur » (art. 498, texte lu). Un projet a été examiné en juillet 2020 ; aucun décret signé n'a été retrouvé, ni dans la liste des décrets d'application du CGCTD publiée par le MINDDEVEL (consultée le 15/12/2026) — **toujours à confirmer** auprès du MINDDEVEL. *[VT]* Le personnel communal relève du **Code du travail** : « Le Maire recrute, suspend et licencie le personnel régi par la législation du travail et les conventions collectives » (art. 209 al. 1, texte lu). Le **décret n° 82/100 du 03/03/1982** n'est **pas un statut du personnel communal** : il « modifi[e] le décret n° 78/484 du 9 novembre 1978 fixant les dispositions communes applicables aux Agents de l'Etat relevant du Code du Travail » (visa de l'arrêté n° 00136 et du décret n° 2023/422, texte lu). Son application aux agents communaux se fait par référence (visa de l'arrêté 00136), pas par un texte propre aux communes — portée exacte **à confirmer**.
2. Une mairie emploie **trois populations** aux règles différentes : (a) les **agents communaux** recrutés par la commune, sous Code du travail (grille de référence : décret n° 78/484 modifié) ; (b) les **agents de l'État affectés, détachés ou mis à disposition** « à la demande » de la commune (CGCTD art. 22 al. 2, texte lu) ; (c) des **agents en poste nommés par l'État** : le **secrétaire général de mairie**, « nommé par arrêté du Ministre chargé des collectivités territoriales, sur proposition du Maire » (décret n° 2023/422, art. 3 al. 3, texte lu), et le **receveur municipal**. *[VT]* Le receveur n'est **pas toujours un agent de l'État** : hors communautés urbaines, il est nommé « au sein du personnel des collectivités territoriales ou, le cas échéant, au sein du personnel des services civils et financiers de l'Etat » (CGCTD art. 439 al. 3, texte lu) ; l'arrêté conjoint de 2020 nomme plusieurs « Contractuel[s] Communal[aux] » receveurs de communes d'arrondissement (texte lu, OCR).
3. Les **emplois** sont cadrés par les **tableaux-types des emplois communaux et organigrammes-types** de l'arrêté n° 00136/A/MINATD/DCTD du 24/08/2009, que chaque commune adapte [A-S15] — source secondaire.
4. **Plafond de la masse salariale** : *[VT]* c'est la **loi** qui le fixe : « Le budget de la commune et de la communauté urbaine est élaboré dans le respect des ratios ci-après : [...] investissement [...] taux minimum de 40% des dépenses totales ; [...] fonctionnement [...] ne doivent pas excéder le taux de 60% [...] ; les dépenses de personnel ne doivent pas excéder 35% des dépenses de fonctionnement » (CGCTD **art. 417 al. 1**, **texte lu**). Pour la région : 60 % / 40 % / 30 % (art. 417 al. 2). Les lettres-circulaires annuelles (ex. n° 00000025 du 03/10/2023) ne font que **rappeler** ces « ratios légaux » [B-S14]. La correction *[CV]* précédente (« plafond fixé par circulaire, pas par la loi ») est **annulée**.
5. **Paie** : une commune employeur retient et reverse la part salariale **CNPS** (4,2 % pension) et paie la part patronale CNPS (pension 4,2 %, prestations familiales 7 %, accidents du travail 1,75 % pour les CTD, classées en groupe A) ; elle retient l'**IRPP** et ses **CAC** (10 % du principal), la **part salariale du CFC** (1 %), la **redevance audiovisuelle** et la **taxe de développement local** (barème annuel de 3 000 F à 30 000 F). *[VT]* **Les communes sont exonérées de la part patronale du CFC et du FNE** : « sont exonérés de la contribution patronale au Crédit Foncier et au Fonds National de l'Emploi : L'Etat ; les communes ; [...] » (loi n° 77/10 modifiée par la loi n° 90/050 du 19/12/1990, art. 3 al. 3, reproduite dans le CGI 2026, **texte lu**). Détail et articles : §3.5.
6. **Élus** : *[VT]* les membres de l'exécutif « bénéficient d'une rémunération mensuelle, d'une indemnité de fonction et d'une indemnité de représentation dont les modalités d'attribution sont définies par voie réglementaire » ; les montants des **indemnités**, à la charge du budget de la collectivité, « sont fixés par délibération approuvée par le Ministre chargé des Collectivités Territoriales » (CGCTD art. 134, texte lu). L'**indemnité de session** des conseillers est fixée « par voie réglementaire » (art. 125, texte lu), **pas** par délibération ; seule l'indemnité des **membres de commissions** est fixée « par délibération approuvée par le Ministre » (art. 140 al. 2). Le texte d'application est le **décret n° 2020/528 du 02/12/2020** « fixant les modalités de rémunération, des indemnités et des autres avantages alloués aux membres des organes exécutifs et délibérants des régions, communautés urbaines et communes » (cité dans les visas du décret de répartition de la DGD 2023, texte lu ; **contenu non lu**, montants **à confirmer**). L'« incohérence » relevée en *[CV]* est **levée** : le décret de septembre 2015 fixait 400 000 F pour le **délégué du gouvernement** ; la presse de 2020 l'applique aux « maires de ville (anciennement délégués du gouvernement) » (250 000 F maire, 200 000 F adjoint au maire de ville, 150 000 F adjoint) [A-S32] — source secondaire. La CONAC a relevé des indemnités **auto-attribuées au-delà des seuils** [A-S75].
7. **Contrôles empilés** : tutelle (préfet et MINDDEVEL ; approbation tacite à 30 jours, CGCTD art. 76 al. 3 ; budget transmis sous 7 jours et approuvé sous 15 jours, art. 425-426 ; *[VT]* le **recrutement du personnel** fait partie des actes soumis à **approbation préalable**, art. 76 al. 1, texte lu) ; **contrôleur financier** (visa préalable des engagements) ; **receveur municipal** (contrôle de régularité avant paiement) ; **Chambre des comptes** de la Cour suprême (jugement des comptes de gestion, audits) ; **CONSUPE** et Conseil de discipline budgétaire et financière ; **CONAC** (corruption) ; ARMP et MINMAP (marchés) [A-S7][B-S9][B-S79][A-S74].
8. **Redevabilité** : droit d'accès des habitants aux procès-verbaux, budgets, « rapports annuels de performance », plans, comptes et arrêtés (« Tout habitant ou contribuable [...] peut, à ses frais, demander communication [...] », CGCTD **art. 40 al. 2**), actes « également publiés sur le site électronique de la Collectivité Territoriale » (art. 40 al. 3) ; budget « élaboré et contrôlé de manière participative » (**art. 386 al. 4**) — *[VT]* **texte lu**.
9. **Irritants documentés** : arriérés de salaires (30 communes sur 34 en tension de trésorerie à l'Est, arriérés au-delà de 150 mois) ; procédures RH non formalisées ; comptes de gestion longtemps non produits ; contrôle interne « inopérant » ; corruption de guichet [A-S73][A-S65][A-S70][A-S72][A-S74].
10. **Ce qu'Odoo peut porter** : dossier agent et organigramme (Employés), présences et congés, **paie camerounaise à paramétrer** (*[CV]* **texte lu** : la documentation officielle d'Odoo 18 ne cite pas le Cameroun parmi les localisations de paie, et le module `l10n_cm` ne couvre que la comptabilité SYSCOHADA/SYSCEBNL ; voir §8), contrôle du ratio de 35 %, parapheur et approbations, registre des contrôles et des recommandations, publication des actes et tableaux de bord de redevabilité. **Ne peuvent pas être dématérialisés** : les déclarations et paiements CNPS et DGI (portails de l'État), la signature de l'arrêté de nomination, le dépôt du compte de gestion, ni le jugement des comptes.

---

## 2. Cadre juridique

Légende des niveaux : **SS** = source secondaire (fait sourcé dans les volets A ou B) ; **AC** = à confirmer (connaissance de l'analyste, non vérifiée en séance, ou source contradictoire).

### 2.1 Personnel communal

| # | Texte (numéro, date) | Objet | Statut | URL | Niveau |
|---|---|---|---|---|---|
| E-J1 | **Loi n° 2019/024 du 24/12/2019** — CGCTD | *[VT]* Art. 22 : libre recrutement (« recrutent et gèrent librement le personnel nécessaire ») ; affectation, détachement ou mise à disposition d'agents de l'État ; « fonction publique locale dont le statut est fixé par un décret du Président de la République » (al. 3). Art. 209 : le maire « recrute, suspend et licencie le personnel régi par la législation du travail ». Art. 210 : tableau-type des emplois par arrêté ministériel ; « mode et [...] taux de rémunération du personnel communal [...] déterminés par voie réglementaire ». Art. 185 : délibérations plus avantageuses que la réglementation « illégales ». Art. 497-498 : transfert des personnels de l'État et régime transitoire | En vigueur | minddevel PDF [A-S1] | **Texte lu** |
| E-J2 | Lois n° 2004/017 et 2004/018 du 22/07/2004 | Ancien cadre (dispositions sur le personnel communal) | **Abrogées** par la loi 2019/024, **art. 500** (*[VT]* texte lu) | CGCTD [A-S1] | Texte lu |
| E-J3 | **Décret n° 82/100 du 03/03/1982** | *[VT]* **Corrigé** : il **modifie le décret n° 78/484 du 09/11/1978** « fixant les dispositions communes applicables aux agents de l'Etat relevant du Code du Travail » (conditions d'emploi, classification, rémunération). Ce n'est pas un statut du personnel communal ; l'arrêté 00136 le vise pour les emplois communaux | En vigueur ; application aux agents communaux par référence (portée **à confirmer**) | Visas de l'arrêté 00136 et du décret 2023/422 ; décret 78/484 (MINFI) | Texte lu (objet) / AC (portée) |
| E-J4 | Projet de décret portant **statut général de la fonction publique locale** | Carrières, recrutement, grilles des agents des CTD | **Projet examiné en juillet 2020 ; signature non retrouvée** | Villes et Communes [A-S29] | AC |
| E-J5 | **Arrêté n° 00136/A/MINATD/DCTD du 24/08/2009** | Rend exécutoires les **tableaux-types des emplois communaux** (annexes : organigrammes des communes, communes d'arrondissement et communautés urbaines ; répertoire des métiers). *[VT]* Art. 2 : une délibération précise l'organisation et « le nombre de postes de travail » ; art. 5 : recrutements « autorisés par voie de délibération » ; « le recrutement des personnels à partir de la 7ème catégorie reste soumis à l'approbation du Ministre » | Encore cité ; aucun remplaçant trouvé | CVUC [A-S15] | Texte lu |
| E-J6 | Lettre circulaire n° 1306/MINATD/DCTD du 23/01/2010 | Application de l'arrêté 00136 | À confirmer | — | AC |
| E-J7 | **Décret n° 2023/422 du 19/09/2023** | Attributions des **secrétaires généraux** des CTD : nommé par arrêté du ministre chargé des CTD sur proposition du maire ; « anime les services d'administration » ; reçoit « les délégations de signature nécessaires » | En vigueur | PSSFP [A-S16] ; Journal du Cameroun [A-S17] | **Texte lu** (*[VT]*). Art. 3 : SG de région nommé « par décret du Président de la République » ; SG de communauté urbaine « par arrêté du Président de la République » ; SG de mairie (communes et communes d'arrondissement) « par arrêté du Ministre chargé des collectivités territoriales, sur proposition du Maire ». Art. 7 : « anime les services de l'administration [...] sous l'autorité du Chef de l'exécutif » |
| E-J8 | **Loi n° 92/007 du 14/08/1992** — Code du travail | Contrat, salaire minimum, congés, licenciement pour les agents communaux non fonctionnaires | En vigueur (à confirmer : une réforme du Code du travail a été annoncée à plusieurs reprises) | — | AC |
| E-J9 | Décret n° 94/199 du 07/10/1994, modifié (décret n° 2000/287 du 12/10/2000) — statut général de la fonction publique de l'État | Position de **détachement** et de **mise à disposition** des fonctionnaires de l'État affectés aux communes. *[VT]* Le CGCTD (art. 143 al. 3) place « de plein droit en position de détachement » le fonctionnaire élu maire ou adjoint | En vigueur (cité en visa du décret 2023/422, texte lu ; ce visa date le modificatif du « 17 octobre 2000 », date **à confirmer** : 12 ou 17/10/2000) | Décret 2023/422 | Texte lu (existence) / AC (date du modificatif) |
| E-J10 | Décret de revalorisation du **SMIG** (2023 ; montant cité : 41 875 F/mois) | Salaire plancher des agents sous Code du travail. Le décret CNPS n° 2016/072 dispose que la rémunération moyenne retenue pour les pensions « ne saurait être inférieure au [...] SMIG » (art. 6 al. 2, texte lu) | **Toujours à confirmer**. *[VT]* La presse cite aussi un décret n° 2024/0168/PM du 23/02/2024 (43 969 F pour les agents de l'État relevant du Code du travail) et une annonce de revalorisation au 01/05/2026, sans texte retrouvé | — | AC |
| E-J11 | Textes de création et d'organisation du **CEFAM** (Centre de formation pour l'administration municipale, Buéa), rattaché au MINDDEVEL par le décret d'organisation de 2018 | Formation initiale et continue des cadres communaux | En vigueur (à confirmer) | FAOLEX [A-S91] | AC |

### 2.2 Paie et prélèvements

| # | Texte | Objet | Statut | URL | Niveau |
|---|---|---|---|---|---|
| E-J12 | **Code général des impôts**, **édition officielle 2026** (« Mis à jour au 1er janvier 2026 », DGI) | *[VT]* IRPP : abattement de 500 000 F (art. 29), frais professionnels de 30 % plafonnés à 4 800 000 F/an et déduction des cotisations retraite CNPS (art. 34), barème 10/15/25/35 % (art. 69), retenue à la source, dispense sous 62 000 F brut (art. 81), reversement « au plus tard le 15 du mois suivant » (art. 82) avec le DIPE (art. 83). CAC 10 % (art. C 83). TDL (art. C 86-88). Annexes : ordonnance n° 89/004 (RAV), loi n° 77/10 modifiée par la loi n° 90/050 (CFC, FNE), décret n° 2016/072 (CNPS) | En vigueur ; mises à jour annuelles | impots.cm (CGI 2026) | **Texte lu** |
| E-J13 | **Loi n° 2024/020 du 23/12/2024** portant fiscalité locale (*[VT]* date **23 décembre 2024** confirmée par l'en-tête reproduit dans le CGI 2026, texte lu) | Impôts locaux, CAC, **taxe de développement local** (*[VT]* **maintenue** : « Il est institué, au profit des communes, une taxe communale appelée taxe de développement local », art. C 86, barème annuel par tranches de salaire de base, perçue avec l'IRPP, art. C 87), administration par la DGI. *[CV]* L'émission et le recouvrement des impôts locaux par la DGI (centres CFLP) sont organisés par l'arrêté conjoint du 15/05/2026 (n° « 0043 » ou « 00000043 », à confirmer). La commune garde à titre transitoire la collecte de certaines **redevances**. Les **CAC sur l'IRPP** étaient déjà perçus par la DGI avec l'impôt d'État : ce n'est pas une nouveauté de 2024 | En vigueur, mise en œuvre progressive | CGI 2026 (livre troisième) ; legecam [A-S47] ; volet B | Texte lu (loi, TDL) / AC (arrêté) |
| E-J14 | Loi n° 2009/019 du 15/12/2009 (fiscalité locale) | Ancien barème de la taxe communale / TDL | **Abrogée** par la loi 2024/020 : « La présente loi, qui abroge les dispositions de la loi n° 2009/019 » (art. C 151, texte lu) | CGI 2026 | Texte lu |
| E-J15 | Textes CNPS : ordonnance n° 73/17 du 22/05/1973 (organisation de la prévoyance sociale), loi n° 69/LF/18 du 10/11/1969 (pensions), **décret n° 2016/072 du 15/02/2016** (taux et plafond des cotisations) | *[VT]* Décret 2016/072 : prestations familiales 7 % (régime général), 5,65 % (agricole), 3,7 % (enseignement privé) (art. 2) ; pension 8,4 % « dont 4,2 % à la charge de l'employeur ; 4,2 % à la charge du travailleur » (art. 3) ; plafond « sept cent cinquante mille (750.000) francs par mois » pour ces deux branches (art. 4) ; accidents du travail 1,75 / 2,5 / 5 % selon le groupe (art. 8), sur « l'ensemble des rémunérations [...] déduction faite des frais professionnels » ; « Collectivités territoriales décentralisées » classées en **groupe A** (annexe) ; taux « révisables tous les deux (2) ans » (art. 11) | En vigueur (reproduit dans le CGI 2026 ; aucune révision postérieure retrouvée, **à vérifier auprès de la CNPS**) | CGI 2026 (annexe) | Texte lu (décret 2016/072) / AC (ordonnance 73/17, loi 69/LF/18 non relues) |
| E-J16 | Loi n° 2018/012 du 11/07/2018 — régime financier de l'État et des autres entités publiques | Exécution de la dépense (y compris la paie) ; s'applique aux CTD « sous réserve de leurs spécificités » | En vigueur | Cour suprême [B-S8] ; MINFI [B-S7] | SS |
| E-J17 | Décret n° 2020/375 du 07/07/2020 — RGCP | Séparation ordonnateur/comptable : la paie est mandatée par le maire et payée par le receveur | En vigueur | MINFI [B-S10] | SS |
| E-J18 | Décret n° 2021/3352/PM et décret n° 2021/3353/PM du 17/06/2021 | Plan comptable et nomenclature budgétaire des CTD (comptes et lignes de charges de personnel) | En vigueur | [B-S12][A-S41] | SS |
| E-J19 | Lettres-circulaires annuelles de préparation des budgets des CTD (ex. n° 00000025 du 03/10/2023, pour les budgets 2024) | Rappel du plafond « dépenses de personnels ≤ 35 % des dépenses de fonctionnement » ; apurement des arriérés | Annuelles. *[VT]* Le plafond est **légal** (CGCTD art. 417, texte lu) ; la DGB résume la circulaire 2027 : « La circulaire rappelle les ratios légaux » (60 % / 35 % pour les communes) | MINFI [B-S14] ; DGB (circulaire 2027) | Texte lu (circulaire 2023) / SS (2027) |

### 2.3 Élus locaux

| # | Texte | Objet | Statut | URL | Niveau |
|---|---|---|---|---|---|
| E-J20 | CGCTD, livre II « statut de l'élu local » (art. 115 et suivants) | *[VT]* **Corrigé** : indemnité de session « dont le montant est fixé par voie réglementaire » (art. 125) ; exécutif : « rémunération mensuelle, [...] indemnité de fonction et [...] indemnité de représentation », montants des indemnités « fixés par délibération approuvée par le Ministre » (art. 134) ; commissions : indemnité « fixée par délibération approuvée par le Ministre » (art. 140 al. 2) ; assurance facultative : la collectivité « peut souscrire une police d'assurance » (art. 128) ; protection (art. 129) ; non-cumul de la rémunération de l'exécutif avec une solde publique (art. 143 al. 2) ; devoirs d'« impartialité, objectivité, diligence, dignité, probité, loyalisme et intégrité » (**art. 145 al. 2**, et non art. 142) | En vigueur | CGCTD (PDF MINDDEVEL) | **Texte lu** |
| E-J21 | Décret de septembre 2015 sur la rémunération des magistrats municipaux (n° 2015/405 du 16/09/2015 selon la presse ; date « 16 septembre 2015 » confirmée par Cameroon Tribune, numéro **à confirmer**) | Traitement de base, indemnité de fonction, indemnité de représentation (art. 2) ; non-cumul (art. 4). Montants de base selon la presse : 400 000 F (délégué du gouvernement, puis « maire de ville »), 250 000 F (maire), 200 000 F (adjoint au maire de ville), 150 000 F (adjoint) | *[VT]* **Remplacé** en pratique par le **décret n° 2020/528 du 02/12/2020** « fixant les modalités de rémunération, des indemnités et des autres avantages alloués aux membres des organes exécutifs et délibérants des régions, communautés urbaines et communes » (visa du décret de répartition de la DGD 2023, texte lu ; **contenu non lu**). L'anachronisme *[CV]* est levé : 400 000 F visait le délégué du gouvernement. La fourchette de 100 000 à 600 000 F reste **à confirmer**. Le traitement de base est financé par la **DGD** (ligne « Rémunération des Magistrats Municipaux » du décret DGD 2023, texte lu) | Cameroon Tribune [A-S32] ; décret DGD 2023 (prc.cm) | SS (montants) / Texte lu (existence du décret 2020/528) |
| E-J22 | Loi n° 2006/003 du 25/04/2006 relative à la **déclaration des biens et avoirs** (art. 66 de la Constitution) | Assujettit notamment les maires et les gestionnaires de crédits | Votée ; **mise en œuvre non effective** (commission non installée, à confirmer) | — | AC |

### 2.4 Contrôle, transparence et participation

| # | Texte | Objet | Statut | URL | Niveau |
|---|---|---|---|---|---|
| E-J23 | CGCTD, titre V du livre I (art. 73 et suivants) — **tutelle** | Transmission « par courrier recommandé ou par dépôt [...] contre accusé de réception » ; *[VT]* « La transmission par voie électronique des actes au représentant de l'Etat est admise » (art. 74 al. 2) ; actes exécutoires 15 jours après réception (art. 74 al. 4) ; approbation préalable pour budgets, comptes, emprunts… et « le recrutement du personnel » (art. 76 al. 1) ; approbation « réputée acquise » à 30 jours (**art. 76 al. 3**) | En vigueur | CGCTD (PDF MINDDEVEL) | **Texte lu** |
| E-J24 | Loi n° 2003/005 du 21/04/2003 — **Chambre des comptes** de la Cour suprême | *[VT]* « contrôle et juge les comptes [...] des collectivités territoriales décentralisées » (art. 2) ; rapport annuel « publié au Journal Officiel » (art. 3) ; amende pour retard de compte, au plus « la moitié de l'indemnité mensuelle de responsabilité du comptable [...] par mois de retard » (art. 54). **Loi n° 2006/017 du 29/12/2006** : tribunaux régionaux des comptes compétents pour les comptes des CTD (art. 9) ; « En attendant la mise en place » de ces tribunaux, la Chambre des comptes « exerce leurs attributions » (art. 67) | En vigueur. Installation effective des tribunaux régionaux : **à confirmer**. Effet de la loi constitutionnelle n° 2026/002 du 14/04/2026 sur le juge des comptes : **à confirmer** (seule la page 1 est publiée en image sur prc.cm) | Cour suprême [B-S79] ; PSSFP (loi 2006/017) | Texte lu |
| E-J25 | Loi n° 2006/016 du 29/12/2006 (organisation de la Cour suprême) | Rattachement de la Chambre des comptes | En vigueur (à confirmer) | — | AC |
| E-J26 | **CONSUPE** : *[VT]* **décret n° 2013/287 du 04/09/2013** portant organisation des services du Contrôle supérieur de l'État (abroge le décret n° 2005/374) ; **CDBF** : organisation par « un texte particulier » (décret n° 2008/028 du 17/01/2008 selon les sources secondaires, non lu) ; loi n° 74/18 du 05/12/1974 modifiée (non lue) ; décret n° 2013/159 du 15/05/2013 (régime du contrôle administratif des finances publiques, applicable aux CTD) | CONSUPE : « institution supérieure de contrôle des finances publiques », vérification « des collectivités territoriales décentralisées » (art. 2) ; « concourent à la sanction des ordonnateurs » ; le ministre délégué au CONSUPE « préside le conseil de discipline budgétaire et financière » (art. 3). Décret 2013/159 : fautes de gestion relevées a posteriori → « saisine de l'organe chargé de la discipline budgétaire et financière » (art. 15 al. 2) | En vigueur | prc.cm (décret 2013/287) ; PSSFP (décret 2013/159) | Texte lu (2013/287, 2013/159) / AC (2008/028, 74/18) |
| E-J27 | Décret n° 2006/088 du 11/03/2006 — création de la **CONAC** | *[VT]* « organisme public indépendant chargé de contribuer à la lutte contre la corruption » (art. 2) ; peut se saisir d'office ou être saisie « par toute personne physique ou morale » (art. 3) ; résultats des investigations transmis au Président de la République (art. 22) | En vigueur (texte reproduit par la bibliothèque PSSFP) | PSSFP ; conac.cm [A-S74][A-S75] | Texte lu (décret) / SS (rapports) |
| E-J28 | Loi n° 2018/011 du 11/07/2018 — **Code de transparence et de bonne gouvernance** dans la gestion des finances publiques | Publication des informations budgétaires, redevabilité (transposition d'une directive CEMAC) | En vigueur ; application aux CTD à confirmer | — | AC |
| E-J29 | Décret n° 2018/366 du 20/06/2018 — **Code des marchés publics** | Commissions de passation, contrôle a priori et a posteriori (MINMAP, ARMP) ; le maire est maître d'ouvrage | En vigueur | MINFI [B-S95] | SS |
| E-J30 | Décret n° 2020/6635/PM du **21/12/2020** — **CONAFIL** | *[VT]* Décret du Premier ministre « portant organisation et fonctionnement du Comité National des Finances Locales » ; il abroge le décret n° 2011/1732/PM. Le comité est **créé par le CGCTD** : « Il est créé un Comité National des Finances Locales » (art. 90). Il « examine et valide le rapport annuel sur les finances locales » | En vigueur | SPM [B-S93] ; MINDDEVEL (liste des décrets) | Texte lu |
| E-J31 | CGCTD — **participation et accès aux documents** : « Tout habitant ou contribuable [...] peut, à ses frais, demander communication ou prendre copie totale ou partielle des procès-verbaux des organes délibérants, des budgets, projets et rapports annuels de performance, plans de développement, comptes ou arrêtés » (**art. 40 al. 2**) ; actes « également publiés sur le site électronique de la Collectivité » (art. 40 al. 3) ; « Le budget est élaboré et contrôlé de manière participative » (**art. 386 al. 4**) | Transparence, budget participatif | En vigueur | CGCTD (PDF MINDDEVEL) | **Texte lu** (*[VT]*) |
| E-J32 | **Loi n° 2024/017 du 23/12/2024** — protection des données à caractère personnel | Dossiers du personnel, données de paie et de santé = données personnelles, parfois sensibles | Applicable depuis le 23/06/2026 (moratoire de 18 mois) | Droit, Médias & Finance [C-S99] ; CIO Mag [B-S94] | SS |

**Textes abrogés ou remplacés à ne plus citer comme base** : lois n° 2004/017, 2004/018, 2004/019 et loi n° 2009/011 (régime financier des CTD), abrogées par la loi n° 2019/024 ; loi n° 2009/019 (fiscalité locale, donc ancien barème de la taxe communale sur salaires), abrogée par la loi n° 2024/020 (art. C 151) et **non** par le CGCTD (*[CV]*, confirmé *[VT]*) ; loi n° 74/23 du 05/12/1974 (organisation communale), déjà remplacée en 2004. *[VT]* L'article d'abrogation du CGCTD est l'**art. 500** : « Sont abrogées les dispositions antérieures contraires, notamment : [...] La loi n° 2009/011 du 10 Juillet 2009 portant régime financier des collectivités territoriales décentralisées » (texte lu) ; l'art. 501 est la formule de publication.

---

## 3. Fonctionnement détaillé (processus)

### 3.1 Acteurs de la gestion du personnel et du contrôle

| Acteur | Rôle RH / paie / contrôle | Niveau |
|---|---|---|
| **Maire** (exécutif) | Chef du personnel communal : « recrute, suspend et licencie le personnel régi par la législation du travail » et « affecte et gère le personnel placé sous son autorité » (CGCTD art. 209) ; ordonnateur du budget (RGCP art. 160 al. 2) | *[VT]* Texte lu |
| **Conseil municipal** | Vote les crédits de personnel ; précise par délibération l'organisation et « le nombre de postes de travail » (arrêté 00136, art. 2) ; autorise les recrutements « par voie de délibération » (art. 5) ; fixe les indemnités de l'exécutif et des commissions par délibération approuvée par le ministre (CGCTD art. 134 al. 2, 140 al. 2) | *[VT]* Texte lu |
| **Secrétaire général** | « anime les services d'administration [...] sous l'autorité du chef de l'exécutif » ; coordonne la préparation du budget et du compte administratif ; reçoit des délégations de signature (décret 2023/422) | SS [A-S16] |
| **Service du personnel / affaires générales** | Dossiers des agents, états de présence, préparation des états de paie | SS (organigramme-type [A-S15]) |
| **Contrôleur financier** (MINFI) | « nommé auprès de l'ordonnateur principal [...] par le ministre chargé des finances » (CGCTD art. 436 al. 1) ; **visa préalable** : « Tous les projets d'actes des ordonnateurs portant engagement de dépenses [...] arrêtés [...] sont soumis au visa préalable du contrôleur financier » (RGCP art. 116 al. 1) ; rejet motivé sous 72 heures (CGCTD art. 436 al. 5). *[VT]* **Cumul confirmé** : « Lorsqu'une collectivité territoriale ne dispose pas de contrôleur financier, cette fonction est assurée par le comptable public » (CGCTD art. 439 al. 7) ; dans les communes autres que CU et communes d'arrondissement, « les comptables font office de contrôleurs financiers » (RGCP art. 5 al. 6) | Texte lu |
| **Receveur municipal** (comptable public principal) | Contrôle de régularité des mandats de paie, paiement des salaires (virement, caisse), reversement des retenues ; « astreint à la production d'un compte de gestion » (RGCP art. 162 al. 2). *[VT]* **Nomination — les textes divergent** : CGCTD art. 439 : receveur auprès d'une **communauté urbaine** nommé « par arrêté conjoint du ministre chargé des collectivités territoriales et du ministre des finances » ; **autres receveurs municipaux** nommés « au sein du personnel des collectivités territoriales ou, le cas échéant, [...] de l'Etat, par arrêté du ministre chargé des collectivités territoriales ». RGCP art. 5 : comptables des régions, CU et communes d'arrondissement « nommés par le Ministre chargé des finances » parmi les comptables du Trésor (al. 5) ; autres communes : « arrêté conjoint » MINFI/MINDDEVEL (al. 6). **Pratique** : l'arrêté de 2020 (référencé n° 000409 du 03/09/2020) est un « ARRÊTÉ CONJOINT [...] /MINDDEVEL/MINFI » nommant les receveurs « dans les Communautés Urbaines et les Communes d'Arrondissements », dont des contractuels communaux. La correction *[CV]* « MINFI seul » est **fausse** | Texte lu (CGCTD, RGCP, arrêté de 2020 par OCR) |
| **Préfet / MINDDEVEL** (tutelle) | Approbation du budget (donc des crédits de personnel) ; contrôle de légalité des actes (arrêtés de recrutement, délibérations) | SS [A-S7] |
| **CNPS** | Immatriculation de l'employeur et des agents, encaissement des cotisations (taux du décret n° 2016/072, texte lu), prestations | Texte lu (taux) / AC (procédures) |
| **DGI** (centre des impôts de rattachement) | Reçoit l'IRPP « au plus tard le 15 du mois suivant à la Recette des Impôts du centre des impôts de rattachement de l'employeur » (CGI art. 82), avec un bulletin tiré du « Document d'Information sur le Personnel Employé (DIPE) » (art. 83) ; la TDL est « perçue en même temps que l'Impôt sur le Revenu des Personnes Physiques » (art. C 87). Les textes d'origine du CFC et de la RAV prévoient un reversement « dans les vingt premiers jours du mois » au comptable du Trésor ; le circuit unifié par le DIPE est **à confirmer** sur un bulletin réel | *[VT]* Texte lu (IRPP, DIPE, TDL) / AC (CFC, RAV en pratique) |
| **Chambre des comptes** | Juge le compte de gestion du receveur ; audits de gestion (ex. Nkongsamba, Garoua, Makenene) | SS [B-S79][A-S72] |
| **CONSUPE / CDBF** | Missions de vérification ; sanction des fautes de gestion des ordonnateurs | AC |
| **CONAC** | Enquêtes, rapport annuel (corruption dans les communes) | SS [A-S74] |
| **ARMP / MINMAP** | Régulation et contrôle des marchés publics de la commune | SS [B-S95] / AC |
| **CONAFIL** | Rapport annuel sur les finances locales | SS [B-S93] |
| **Citoyens, société civile** | Accès aux documents, budget participatif, dénonciations | SS [A-S28] |

### 3.2 Processus R1 — Recrutement d'un agent communal

*Reconstitué à partir des sources et de la pratique administrative ; à valider avec la mairie (niveau AC sauf mention).*

| Étape | Qui | Quoi / document | Contrôle |
|---|---|---|---|
| 1. Besoin | Chef de service, SG | Note de besoin référencée à un **emploi du tableau-type** (arrêté 00136) | Emploi prévu dans l'organigramme adapté |
| 2. Crédit | Service financier | Vérification de la ligne « personnel » du budget et du **ratio de 35 %** | Plafond de la circulaire budgétaire (SS [B-S14]) |
| 3. Autorisation | Conseil municipal | **Délibération** autorisant le recrutement (*[VT]* arrêté 00136, art. 5 al. 1 : recrutements « autorisés par voie de délibération », texte lu) | Approbation du budget ; *[VT]* à partir de la **7e catégorie**, « approbation du Ministre » (arrêté 00136, art. 5 al. 2, texte lu) |
| 4. Sélection | Maire, commission | Avis de recrutement ou test ; en pratique, souvent recrutement direct (irritant I3) | Aucune règle de concours connue faute de statut de fonction publique locale (AC) |
| 5. Engagement | Maire | **Arrêté** ou **contrat de travail** (Code du travail), décision d'engagement | **Visa du contrôleur financier** (SS [B-S9]) |
| 6. Prise de service | Agent, service du personnel | PV de prise de service, constitution du dossier (pièces d'état civil, diplômes, casier judiciaire, certificat médical) | — |
| 7. Affiliation | Service du personnel | **Immatriculation CNPS** de l'agent ; déclaration d'embauche à l'inspection du travail (AC) | — |
| 8. Transmission | Maire | Acte transmis au préfet ; *[VT]* « le recrutement du personnel » figure parmi les actes soumis à **approbation préalable** du représentant de l'État (CGCTD art. 76 al. 1, texte lu), « suivant les modalités fixées par voie réglementaire » (texte d'application non lu) | Approbation « réputée acquise » faute de notification sous 30 jours (art. 76 al. 3, texte lu). L'approbation précède en principe l'exécution : l'étape 8 doit être placée **avant** la prise de service |

### 3.3 Processus R2 — Carrière, présence, discipline

- **Grilles** : faute de statut de la fonction publique locale, les agents sous Code du travail sont classés par **catégories et échelons**, souvent calqués sur la convention collective ou la grille des agents de l'État relevant du Code du travail. **Aucune convention collective propre aux communes n'a été retrouvée** — AC.
- **Avancement** : à l'ancienneté (échelons) et au choix (catégorie) par arrêté du maire ; dépend des crédits — AC.
- **Notation annuelle**, congés annuels (1,5 jour ouvrable par mois de service effectif sous Code du travail — AC), absences, sanctions (avertissement, blâme, mise à pied, licenciement) : par décision du maire, après explication écrite — AC.
- **Fonctionnaires détachés** : carrière gérée par leur ministère d'origine (MINFOPRA), traitement payé par l'État ou remboursé selon la convention de détachement ; la commune peut verser des **primes et indemnités** (à confirmer).
- **Formation** : CEFAM (Buéa) ; formations PNDP, FEICOM, CVUC — AC.

### 3.4 Processus R3 — Paie mensuelle (circuit de la dépense appliqué aux salaires)

| Étape | Qui | Document | Délai indicatif | Base |
|---|---|---|---|---|
| 1. Collecte des variables | Service du personnel | États de présence, heures, primes, avances, oppositions et saisies | Du 15 au 20 du mois (AC) | — |
| 2. Calcul | Service du personnel / financier | **États de solde** (bulletins, récapitulatif par ligne budgétaire) | — | Barèmes §3.5 |
| 3. Engagement et liquidation | Maire (ordonnateur), SG | Bordereau et **mandat de paiement** collectif ; état nominatif | — | SS [B-S10] |
| 4. Visa | Contrôleur financier | Visa budgétaire (disponibilité des crédits) | — | SS [B-S9] |
| 5. Prise en charge | Receveur municipal | Contrôle de régularité ; rejet possible | — | SS [B-S10] |
| 6. Paiement | Receveur municipal | Virement bancaire ou caisse ; quittances | Fin de mois (en pratique : retards, irritant I1) | SS [A-S73] |
| 7. Reversements | Receveur / ordonnateur | **Déclaration CNPS** et **déclaration fiscale mensuelle** (DIPE : IRPP, CAC, CFC salarial, RAV, TDL), paiement | IRPP : « au plus tard le 15 du mois suivant » (CGI art. 82, *[VT]* texte lu) ; CFC et RAV : « dans les vingt premiers jours du mois » selon leurs textes d'origine ; CNPS : AC | Texte lu (IRPP) / AC (CNPS) |
| 8. Annuel | Service du personnel | Déclaration annuelle des salaires (DSF ou équivalent, à confirmer), attestations de salaire, certificats de travail | — | AC |

### 3.5 Retenues et charges sur salaire (à paramétrer dans la paie)

> *[VT]* **Tableau vérifié le 15/12/2026 sur le CGI édition officielle 2026** (DGI, « Mis à jour
> au 1er janvier 2026 ») et sur le **décret CNPS n° 2016/072** qu'il reproduit en annexe. Les taux
> sont donc au niveau « texte lu » à cette date. Avant la mise en production : contrôler sur un
> bulletin réel de la mairie, et vérifier qu'aucun texte postérieur (loi de finances 2027, révision
> des taux CNPS « révisables tous les deux (2) ans ») ne les a modifiés.

| Prélèvement | Part salariale | Part patronale | Assiette / plafond | Bénéficiaire | Niveau |
|---|---|---|---|---|---|
| CNPS — pension vieillesse, invalidité, décès | 4,2 % | 4,2 % | « salaire cotisable », plafonné à 750 000 F/mois (9 000 000 F/an) | CNPS | Texte lu (décret 2016/072, art. 3 et 4) |
| CNPS — prestations familiales | — | 7 % (régime général ; 5,65 % agricole ; 3,7 % enseignement privé) | Même plafond | CNPS | Texte lu (art. 2, 4 et 10) |
| CNPS — accidents du travail et maladies professionnelles | — | **1,75 %** pour une commune : les « Collectivités territoriales décentralisées » sont en **groupe A** (2,5 % groupe B ; 5 % groupe C) | « l'ensemble des rémunérations versées par l'employeur, déduction faite des frais professionnels » ; le plafond de l'art. 4 ne vise que les art. 2 et 3 | CNPS | Texte lu (art. 8, 10 et annexe) |
| **IRPP** (traitements et salaires) | Barème annuel : 10 % jusqu'à 2 M ; 15 % de 2 à 3 M ; 25 % de 3 à 5 M ; 35 % au-delà (art. 69). Base : brut moins **frais professionnels de 30 %**, plafonnés à 4 800 000 F/an, et cotisations retraite CNPS (art. 34), puis **abattement de 500 000 F/an** (art. 29). Retenue non opérée sur les salaires de « moins de 62 000 F CFA brut par mois » (art. 81) | — | Revenu net imposable | État (DGI) | Texte lu (CGI 2026) |
| **CAC sur IRPP** | 10 % « du principal de l'impôt sur le revenu des personnes physiques » | — | IRPP en principal (et majorations) | Réparti entre l'État, l'organisme de péréquation (FEICOM) et les communes (art. C 84) | Texte lu (art. C 82 à C 84) |
| **Crédit foncier (CFC)** | 1 % | **0 % pour une commune** (1,5 % pour les employeurs non exonérés) : « sont exonérés de la contribution patronale au Crédit Foncier et au Fonds National de l'Emploi : L'Etat ; les communes ; [...] » | Salaires, indemnités et émoluments, y compris avantages en nature ; base arrondie au millier inférieur | Crédit foncier du Cameroun | Texte lu (loi n° 77/10 modifiée par la loi n° 90/050, art. 3 al. 3 et art. 6) |
| **Fonds national de l'emploi (FNE)** | — | **0 % pour une commune** (exonérée ; 1 % pour les employeurs assujettis) | Même base | FNE | Texte lu (même loi, art. 3 al. 2-3 et 6 al. 2) |
| **Redevance audiovisuelle (RAV)** | Montants mensuels forfaitaires : 0 F de 0 à 50 000 F ; 750 F (50 001-100 000) ; 1 950 F ; 3 250 F ; 4 550 F ; 5 850 F ; 7 150 F ; 8 450 F ; 9 750 F ; 11 050 F ; 12 350 F (900 001-1 000 000) ; 13 000 F au-delà de 1 000 000 F | — | *[VT]* **Corrigé** : « le montant brut des salaires perçus » (et non le salaire de base) | CRTV | Texte lu (ordonnance n° 89/004, art. 3, modifiée par la LF 2003/017) |
| **Taxe de développement local (TDL)** | **Barème annuel** (art. C 86) : 3 000 F (salaire de base de 62 000 à 75 000 F) ; 6 000 F (75 001-100 000) ; 9 000 F (100 001-125 000) ; 12 000 F (125 001-150 000) ; 15 000 F (150 001-200 000) ; 18 000 F (200 001-250 000) ; 24 000 F (250 001-300 000) ; 27 000 F (300 001-500 000) ; 30 000 F au-delà de 500 000 F. Rien en dessous de 62 000 F. La borne haute « 2 500 F/mois, soit 30 000 F/an » est **confirmée** | — | « salaire de base mensuel » | Commune | Texte lu (loi n° 2024/020 intégrée au CGI 2026, art. C 86 à C 88) |

Points d'attention propres à une commune employeur :
- la commune **collecte des impôts locaux sur ses propres salariés** (CAC, TDL) : flux à tracer dans le suivi des recettes ;
- *[VT]* la commune **ne paie ni CFC patronal ni FNE** (exonération légale) : ne pas reprendre le paramétrage d'une entreprise privée ;
- les **élus** perçoivent un traitement ou des indemnités : leur assujettissement à l'IRPP et à la CNPS est à vérifier ; *[VT]* la rémunération de l'exécutif « ne peut être cumulée avec la solde de fonctionnaire ou tout autre traitement salarial servi par un employeur public ou parapublic » (CGCTD art. 143 al. 2, texte lu) : contrôle à prévoir ;
- les **dettes sociales et fiscales** (CNPS, DGI) sont un point d'audit récurrent (à confirmer par la mairie).

### 3.6 Processus R4 — Indemnités des élus

1. *[VT]* **Corrigé** : l'**indemnité de session** est fixée « par voie réglementaire » (CGCTD art. 125, texte lu), donc par le décret n° 2020/528 (non lu), et non par délibération. Le conseil fixe par **délibération approuvée par le ministre** les **indemnités de l'exécutif** (art. 134 al. 2) et l'indemnité des **membres de commissions** (art. 140 al. 2) — texte lu.
2. Rémunération mensuelle, indemnité de fonction et indemnité de représentation de l'exécutif : modalités « définies par voie réglementaire » (art. 134 al. 1) — **décret n° 2020/528 du 02/12/2020** (existence : texte lu ; contenu : à lire). Montants de base publiés par la presse (2020) : maire de ville 400 000 F, maire 250 000 F, adjoint au maire de ville 200 000 F, adjoint 150 000 F [A-S32] — SS. *[VT]* L'incohérence *[CV]* est levée : en 2015, les 400 000 F visaient le délégué du gouvernement, devenu « maire de ville ». **Ne pas paramétrer ces montants** avant d'avoir lu le décret n° 2020/528. Le traitement de base est porté par la **DGD** (ligne « Rémunération des Magistrats Municipaux » du décret DGD 2023, texte lu).
3. Mandat, visa et paiement suivent le circuit R3. Le traitement de base, financé par la DGD, et les indemnités, à la charge du budget communal (art. 134 al. 2), sont deux flux à distinguer.
4. **Risque documenté** : à Tombel, la CONAC (rapport 2020) a relevé des indemnités auto-attribuées au-delà des seuils [A-S75] — SS.
5. Assurance des élus : la collectivité « peut souscrire une police d'assurance » (art. 128, texte lu) ; congé annuel de l'exécutif de 30 jours francs, sans autre indemnité que la rémunération (art. 137, texte lu) ; non-cumul avec une solde publique (art. 143 al. 2, texte lu).

### 3.7 Processus G1 — Contrôle de tutelle (rappel du volet A)

Transmission au préfet « par courrier recommandé ou par dépôt [...] contre accusé de réception » (art. 74 al. 1) ; *[VT]* « La transmission par voie électronique des actes au représentant de l'Etat est admise dans les conditions fixées par la législation et la réglementation en vigueur » (art. 74 al. 2) ; actes exécutoires « quinze (15) jours après réception » (art. 74 al. 4) → pour les actes soumis à approbation préalable (budgets, comptes, emprunts, « le recrutement du personnel »…, art. 76 al. 1), approbation « réputée acquise » faute de notification « dans un délai maximal de trente (30) jours » (*[VT]* **art. 76 al. 3**, et non art. 74) → budget transmis sous 7 jours (**art. 425**) et approuvé par arrêté « dans un délai de quinze (15) jours [...]. Passé ce délai, le budget est réputé adopté » (**art. 426**) → nullité constatée par arrêté du représentant de l'État en cas d'irrégularité → recours devant le juge administratif [A-S7][A-S6][A-S3][A-S80]. Sur les organes : suspension du conseil par arrêté motivé du ministre, « ne peut excéder deux (02) mois » (**art. 186**), dissolution par décret (**art. 187**), suspension des maires et adjoints par arrêté du ministre « pour une période n'excédant pas trois (03) mois », révocation par décret (**art. 225**) — *[VT]* texte lu.

### 3.8 Processus G2 — Contrôle des comptes (Chambre des comptes)

| Étape | Qui | Document | Délai | Niveau |
|---|---|---|---|---|
| 1. Arrêté des comptes | Receveur + ordonnateur | Compte de gestion (receveur) ; compte administratif (maire) ; « Le compte de gestion est soumis à l'organe délibérant en même temps que le compte administratif. Les deux (02) comptes doivent être concordants » (CGCTD art. 474 al. 3) | *[VT]* Compte administratif « adopté par l'organe délibérant au plus tard le 31 Mars » N+1 et « approuvé au plus tard le 30 Avril » (CGCTD **art. 468 al. 1**, et non art. 441) | Texte lu |
| 2. Dépôt | Receveur municipal | Compte de gestion + pièces justificatives à la juridiction des comptes | *[VT]* « Les comptes de gestion des comptables publics principaux sont produits à la Juridiction des comptes au plus tard le 31 mai de l'exercice suivant » (RGCP **art. 26 al. 1**) ; en cas de retard, amendes (art. 26 al. 2 ; loi n° 2003/005, art. 54 : au plus la moitié de l'indemnité mensuelle de responsabilité par mois de retard). L'échéance « fin août » n'a aucune base dans les textes lus. Le délai de « 6 mois » pour le comptable « en défaut » reste **à confirmer** | Texte lu (31 mai) / AC (6 mois) |
| 3. Jugement | Chambre des comptes (en attendant les tribunaux régionaux des comptes, loi n° 2006/017, art. 67) | Arrêts : décharge, quitus ou **mise en débet** du comptable ; « Les comptes des comptables publics des collectivités territoriales sont jugés par la juridiction des comptes » (CGCTD art. 475 al. 2) | — | Texte lu |
| 4. Audits de gestion | Chambre des comptes | Rapports publiés (**communauté urbaine** de Nkongsamba 2020-2023, Garoua — *[CV]* entité à préciser : communauté urbaine ou commune d'arrondissement Garoua I à III —, Makenene, Ngomedzap) | — | SS [A-S71][A-S72] |
| 5. Suivi | Commune | Mise en œuvre des recommandations | — | AC |

Chiffres : production des comptes de gestion inférieure à 10 % pendant plus de 10 ans, puis supérieure à 70-80 % avec l'appui du PNDP ; en 2015, 110 comptes produits sur 3 282 attendus ; 77,2 % des comptes de gestion 2024 produits selon l'observatoire de la Chambre (chiffre incohérent avec un autre de la même page) [A-S70][A-S93][B-S78] — SS. *[CV]* Les taux post-PNDP **divergent** : 71 % selon le volet B, « au-delà de 80 % » selon EcoMatin. Les **3 282 comptes attendus** sont forcément un **cumul pluriannuel**, puisque le pays compte environ 374 communes et communautés urbaines (360 + 14, à confirmer). Les 77,2 % mesurent l'avancement **à la date de la publication** (non relevée), pas un taux final. Ne citer qu'avec leur source et leur date.

### 3.9 Processus G3 — CONSUPE, CDBF, CONAC

- **CONSUPE** : *[VT]* les services du Contrôle supérieur de l'État « relèvent de l'autorité directe du Président de la République » (décret n° 2013/287, art. 1er) ; ils vérifient notamment « des collectivités territoriales décentralisées » (art. 2 a) ; ils « concourent à la sanction des ordonnateurs et des gestionnaires des deniers publics » et leur ministre délégué « préside le conseil de discipline budgétaire et financière, dont l'organisation et le fonctionnement sont fixés par un texte particulier » (art. 3) — **texte lu**. Le régime du contrôle administratif des finances publiques s'applique « aux collectivités territoriales décentralisées » (décret n° 2013/159, art. 1er al. 2, texte lu). Sanctions du CDBF (amendes, déchéance) et renvoi au Tribunal criminel spécial : **à confirmer** (texte du CDBF non lu).
- **CONAC** : rapport annuel public ; les rapports 2020 et 2021 citent des **pots-de-vin pour obtenir la signature du maire**, l'**extorsion de commerçants** par les équipes techniques, l'« arnaque dans l'établissement des actes de naissance » et des indemnités auto-attribuées [A-S74][A-S75][D-S107] — SS.
- **Cellules de lutte contre la corruption** dans les administrations publiques ; leur existence dans les communes est à confirmer — AC.

### 3.10 Processus G4 — Transparence et participation citoyenne

1. **Accès aux documents** : tout habitant ou contribuable peut demander copie des PV, budgets, comptes et arrêtés, à ses frais [A-S28] — SS.
2. **Publicité des séances** : *[VT]* « Les séances du Conseil Municipal sont publiques », huis clos possible ou de droit (art. 178) ; « Le compte-rendu de la séance est dans un délai maximal de huit (08) jours, affiché par extraits à l'Hôtel de Ville ou à la Mairie » (**art. 180**, et non art. 173) — texte lu.
3. **Budget participatif** : le budget « est élaboré et contrôlé de manière participative, en vue de prendre en compte les besoins exprimés et les suggestions formulées par les populations » (CGCTD art. 386 al. 4, *[VT]* texte lu) ; comités de quartier ou de village (art. 182) [A-S24][A-S28]. Expériences connues portées par des ONG, par exemple ASSOAL et quelques communes de Yaoundé et des régions — AC.
4. **PCD participatif** : diagnostic participatif par village, comités de concertation, validation par le conseil (guide MINDDEVEL/PNUD 2024 ; PNDP) [A-S58][A-S61] — SS.
5. **Redevabilité financière** : publication du budget et du compte administratif (pratique variable) ; rapport annuel du CONAFIL [B-S93] — SS ; Code de transparence de 2018 — AC.

### 3.11 Indicateurs de performance des communes

| Indicateur / dispositif | Porteur | Contenu | Niveau |
|---|---|---|---|
| Taux de production des comptes de gestion | Chambre des comptes (observatoire des CTD) | % de comptes déposés par exercice | SS [A-S70] |
| Rapport annuel sur les finances locales | CONAFIL | Recettes propres, transferts, dépenses par CTD | SS [B-S93] |
| Indicateurs PNDP (phases I à III) | PNDP | Production du compte administratif, PCD à jour, taux de réalisation des microprojets, recettes propres | SS (programme [A-S61][A-S62]) / AC (liste exacte) |
| Ratios budgétaires | Loi (CGCTD art. 417), rappelés par les circulaires MINFI / MINDDEVEL | Investissement ≥ 40 %, fonctionnement ≤ 60 %, personnel ≤ 35 % du fonctionnement (commune et communauté urbaine, art. 417 al. 1) | *[VT]* Texte lu |
| Taux de recouvrement | Chambre des comptes (audits) | Ex. communauté urbaine de Nkongsamba : de 31,66 % à 69,34 % (2020-2023) | SS [A-S71] |
| Prix et classements des communes (FEICOM, MINDDEVEL, programmes Banque mondiale à évaluation annuelle de performance) | divers | Existence et méthode **à confirmer** | AC |
| Budget-programme : rapport annuel de performance | Commune | Indicateurs par programme (obligatoire pour les budgets 2026) | SS [B-S16] |

### 3.12 Effectifs typiques

- **Aucune statistique nationale fiable retrouvée** sur les effectifs communaux. L'arrêté 00136 module les tableaux-types d'emplois selon la **taille de la commune** (détail des seuils : à confirmer) [A-S15].
- Ordre de grandeur indicatif (AC, à demander à la mairie) : quelques dizaines d'agents pour une commune rurale ; plusieurs centaines pour une commune d'arrondissement urbaine ; davantage pour une communauté urbaine.
- Cumul de fonctions dans les petites communes : un même agent tient l'état civil et l'hygiène (Garoua 1er) [A-S30] — SS ; personnel « peu formé » (PCD) [A-S96] — SS.

---

## 4. Problèmes et irritants constatés

| # | Irritant | Constat (source, niveau) | Valeur de la digitalisation |
|---|---|---|---|
| I1 | **Arriérés de salaires**, tension de trésorerie | Région de l'Est : 30 communes sur 34 en tension, arriérés au-delà de 150 mois [A-S73] (SS ; *[CV]* « 150 mois » est ambigu, entre l'arriéré d'un agent et un cumul ; date de l'article à relever) ; le Premier ministre reconnaît de « graves tensions de trésorerie » (19/12/2025) [B §1] (SS) | Prévision de masse salariale, plan de trésorerie, registre des arriérés par agent avec échéancier d'apurement |
| I2 | **RH non formalisées** | « absence de procédures formalisées de gestion des ressources humaines » (étude sur les communautés urbaines) [A-S65] (SS ; *[CV]* le constat porte sur les **communautés urbaines** et date d'avant 2018, puisque l'étude est signée MINATD ; ne pas le généraliser aux communes sans le vérifier auprès de la mairie) | Dossier agent unique, workflows de recrutement, d'avancement et de sanction, modèles d'arrêtés |
| I3 | Recrutements hors cadre, masse salariale excessive | Plafond légal de 35 % (CGCTD art. 417, texte lu), rappelé chaque année par circulaire, ce qui suppose des dépassements (SS [B-S14]) ; recrutements « clientélistes » évoqués dans la doctrine (AC) | Contrôle bloquant : aucun recrutement sans poste au tableau des emplois et sans crédit ; alerte sur le ratio de 35 % |
| I4 | **Absence de statut** : pas de carrière lisible | Fonction publique locale non adoptée [A-S29] (SS / AC) | Grilles paramétrables (catégories, échelons) remplaçables le jour où le statut paraît |
| I5 | Indemnités d'élus irrégulières | Tombel : indemnités auto-attribuées au-delà des seuils (CONAC 2020) [A-S75] (SS) | Barème des indemnités verrouillé par délibération, contrôle avant mandat |
| I6 | Agents fictifs, doublons | Problème connu de la fonction publique de l'État (opérations de comptage physique) ; dans les communes : à confirmer (AC) | Contrôle biométrique ou présence, identifiant unique, rapprochement paie / effectif présent |
| I7 | **Comptes de gestion non produits**, contrôle interne inopérant | Moins de 10 % pendant plus de 10 ans [A-S93] ; fonction d'inspection « inopérante » (Garoua) [A-S72] (SS) | Piste d'audit, séparation des rôles, états de fin d'exercice générés |
| I8 | **Corruption de guichet** | Signature du maire monnayée ; extorsion de commerçants (CONAC 2021) [A-S74] (SS) | Demandes tracées et horodatées, paiement sans espèces, publication des délais |
| I9 | Opacité financière | « aucune information sur l'encours de la dette de la CUN n'est disponible dans ses comptes » (Nkongsamba) [A-S71] (SS) | Tableaux de bord publiés, registre des engagements et des dettes |
| I10 | Dettes sociales et fiscales (CNPS, DGI) | Non documenté dans les sources consultées (AC) | Calcul automatique des retenues, échéancier des déclarations, alertes |
| I11 | Recommandations des contrôles sans suivi | Récurrence des mêmes observations d'un audit à l'autre (AC, à vérifier dans les rapports de la Chambre) | Registre des contrôles et plan d'action avec responsables et échéances |
| I12 | Fracture numérique | 68,5 % des CTD sans réseau informatique structuré [A-S66] (SS) | Solution web légère, saisie mobile, modules à déployer par étapes |
| I13 | Changement d'exécutif possible | Scrutin municipal du 07/02/2027 (décret n° 2026/345 du 09/11/2026, non lu) [A-S35] (SS) ; *[CV]* l'exécutif **peut** changer, puisque le maire sortant peut être réélu | Passation tracée : historique des décisions, délégations et habilitations à révoquer ou réattribuer |

---

## 5. Processus digitalisables et contraintes légales

### 5.1 Ce qui se digitalise (priorité décroissante, avec la piste Odoo 18)

| # | Processus | Fonctions | Piste Odoo 18 |
|---|---|---|---|
| E1 | **Référentiel du personnel** | Dossier agent (statut : Code du travail / décret 82/100 / détaché / mis à disposition), pièces scannées, contrat, arrêté, poste du tableau-type 00136, service, historique de carrière | Employés + champs propres à la commune ; Documents |
| E2 | **Organigramme et tableau des emplois** | Organigramme adapté, postes budgétés / pourvus / vacants | Employés (départements, postes) + module spécifique « tableau des emplois » |
| E3 | **Recrutement sous contrôle** | Demande → contrôle du poste et du crédit → délibération → visa du contrôleur financier → arrêté → prise de service | Recrutement + Approbations ; contrôle bloquant spécifique |
| E4 | **Présences et congés** | Pointage (badge, tablette, QR), congés annuels, absences, états de présence pour la paie | Présences, Congés |
| E5 | **Paie camerounaise** | Grilles, primes, retenues CNPS / IRPP / CAC / CFC / RAV / TDL, avances, saisies ; bulletins ; états de solde ; **mandat collectif** vers la comptabilité publique ; fichiers de virement | Paie (Enterprise) avec structure de paie camerounaise **à développer** (*[CV]* texte lu : pas de localisation de paie Cameroun dans la documentation d'Odoo 18 ; `l10n_cm` = comptabilité seulement. Modules tiers de l'App Store non examinés) |
| E6 | **Pilotage de la masse salariale** | Ratio personnel / fonctionnement (≤ 35 %), projection annuelle, arriérés par agent et plan d'apurement | Tableaux de bord ; rapport spécifique |
| E7 | **Déclarations sociales et fiscales (préparation)** | États CNPS et DGI pré-remplis, échéancier, rapprochement des paiements | Rapports et exports (le dépôt reste sur les portails de l'État) |
| E8 | **Indemnités et frais des élus** | Barème voté, feuilles de présence aux sessions, calcul des indemnités de session, contrôle des plafonds | Module spécifique lié à la gestion des séances (volet A) |
| E9 | **Registre des contrôles** | Missions (tutelle, Chambre des comptes, CONSUPE, CONAC, ARMP), rapports, recommandations, plan d'action, preuves de mise en œuvre | Projets / Tâches + Documents ; modèle « recommandation » |
| E10 | **Contrôle interne** | Séparation des rôles (ordonnateur, comptable, contrôleur financier), piste d'audit, circuits de visa | Groupes et droits, journal des modifications, Approbations |
| E11 | **Transparence** | Publication des délibérations, du budget, du compte administratif, des marchés attribués, de tableaux de bord simplifiés | Site web (pages publiques), Documents partagés |
| E12 | **Participation citoyenne** | Recueil de propositions par quartier, vote ou priorisation du budget participatif, suivi des projets retenus, plaintes et doléances | Site web, Formulaires, Assistance (Helpdesk) ou module spécifique, Sondages |
| E13 | **Indicateurs de performance** | Taux de production des comptes, délais de paie, taux de recouvrement, réalisation du PCD, indicateurs du budget-programme | Tableaux de bord (Spreadsheet / Dashboard) |
| E14 | **Formation et compétences** | Plan de formation (CEFAM, PNDP), compétences, évaluations annuelles | Évaluations, eLearning, Compétences |

### 5.2 Ce qui ne peut pas (ou pas encore) être dématérialisé

| Contrainte | Explication | Niveau |
|---|---|---|
| **Actes de nomination et sanctions** | Arrêté signé du maire (signature manuscrite) et transmis au préfet « contre accusé de réception » (art. 74 al. 1). *[VT]* La loi admet déjà « La transmission par voie électronique des actes au représentant de l'Etat [...] dans les conditions fixées par la législation et la réglementation en vigueur » (art. 74 al. 2) : la dématérialisation de l'envoi est possible en droit, sous réserve des textes sur la signature et la preuve électroniques. Odoo produit et trace l'acte | Texte lu (art. 74) / AC (signature électronique) |
| **Paiement des salaires** | Exécuté par le **receveur municipal**, comptable public (*[VT]* agent de l'État ou de la collectivité selon la catégorie de commune, CGCTD art. 439), avec ses propres outils. « Le recouvrement des recettes et le paiement des dépenses locales sont effectués par le comptable public » (art. 438, texte lu). Odoo prépare le mandat ; le paiement reste au comptable. Fonds des CTD dans un sous-compte du Compte unique du Trésor | SS [B-S10][B-S91] |
| **Visa du contrôleur financier** | Acte d'un agent de l'État ; il peut être tracé dans Odoo (scan, date) mais pas délégué | SS [B-S9] |
| **Déclarations CNPS et DGI** | Dépôt et paiement sur les portails de l'État ; Odoo ne prépare que les états et fichiers | AC |
| **Compte de gestion et jugement des comptes** | Produit par le receveur, déposé avec les pièces originales (papier, à confirmer) ; jugé par la Chambre des comptes | SS [B-S76] / AC (support) |
| **Carrière des fonctionnaires détachés** | Gérée par l'État (MINFOPRA) ; la commune ne fait que suivre | AC |
| **Données personnelles** | Loi n° 2024/017 : déclaration ou autorisation des traitements, données de santé (arrêts maladie, accidents) sensibles, accès restreint, durée de conservation | SS [B-S94] |
| **Statut juridique instable** | Fonction publique locale attendue, nouvelle fiscalité locale, révision constitutionnelle d'avril 2026 : **paramétrer** (grilles, taux, barèmes en données modifiables, `noupdate`) plutôt que coder | SS [A-S29][A-S87] |

---

## 6. Questions à poser à la mairie cliente

**Personnel et statut**
1. Combien d'agents, et dans quelle répartition : agents communaux sous Code du travail, agents sous décret 82/100, fonctionnaires détachés ou mis à disposition, temporaires et journaliers, stagiaires ?
2. Pouvez-vous fournir le **tableau des emplois** et l'organigramme adaptés de l'arrêté 00136, avec les postes budgétés, pourvus et vacants ?
3. Existe-t-il une **grille salariale** communale (catégories, échelons), une convention collective appliquée ou un règlement intérieur du personnel ?
4. Comment se fait aujourd'hui un recrutement : délibération, avis, test, arrêté ? Qui vise : contrôleur financier ou receveur ?
5. Avez-vous un dossier physique par agent ? Les pièces sont-elles complètes ? Un recensement physique du personnel a-t-il été fait récemment ?

**Paie**
6. Avec quel outil la paie est-elle calculée (Excel, logiciel, cabinet) ? Qui la calcule, qui la vérifie, qui la paie (virement, caisse) ?
7. Quelles retenues appliquez-vous exactement (CNPS, IRPP, CAC, CFC, RAV, TDL, syndicat, mutuelle, prêts) ? Pouvez-vous fournir **trois bulletins réels anonymisés** et un état de solde ?
8. Êtes-vous à jour de vos déclarations CNPS et DGI ? Existe-t-il un moratoire ou des dettes sociales ?
9. Avez-vous des **arriérés de salaires** ? Combien de mois, combien d'agents, pour quel montant ? Existe-t-il un plan d'apurement ?
10. Quelle est la part du personnel dans les dépenses de fonctionnement (ratio de 35 %) ?
11. Payez-vous des primes (rendement, recouvrement, astreinte, état civil) ? Sur quelle base (délibération, arrêté) ?

**Élus**
12. Quels traitements et indemnités perçoivent le maire, les adjoints et les conseillers ? Sur quelle base (décret, délibération) ? Comment les présences aux sessions sont-elles constatées ?
13. Après les élections du 07/02/2027, comment organiser la passation : comptes utilisateurs, délégations, signatures ?

**Contrôles**
14. Quels contrôles avez-vous reçus depuis 2020 (Chambre des comptes, CONSUPE, CONAC, tutelle, ARMP, bailleurs) ? Pouvez-vous transmettre les rapports et les recommandations ?
15. Le compte de gestion et le compte administratif des trois derniers exercices sont-ils produits et déposés ?
16. Un contrôleur financier est-il affecté à la commune, ou le receveur cumule-t-il ?
17. Existe-t-il une cellule de lutte contre la corruption, un auditeur interne ou un service d'inspection ?

**Transparence et participation**
18. Publiez-vous le budget, le compte administratif, les délibérations, les marchés attribués ? Par quels canaux (affichage, site, réseaux sociaux, radio) ?
19. Pratiquez-vous le budget participatif ou des assemblées de quartier ? Avec quel partenaire (ONG, PNDP) ?
20. Comment recevez-vous les plaintes et les doléances des habitants ?

**Performance et projet**
21. Quels indicateurs vous demandent la tutelle, le PNDP, le FEICOM ou les bailleurs ? Participez-vous à un concours ou à un classement des communes ?
22. Qui sera le référent RH et paie pour le projet ? Le personnel a-t-il déjà utilisé un logiciel de gestion ?
23. Les données du personnel peuvent-elles être hébergées hors de la commune (cloud) ? La loi 2024/017 a-t-elle déjà donné lieu à une démarche ?

---

## 7. Sources

Date de consultation : **14/12/2026**. Faute d'accès au web pendant ce volet, les sources sont celles des volets A, B, C et D de la même recherche, consultées ce jour-là via un moteur de recherche. Le repère `[A-Sxx]` renvoie à la source Sxx du volet A (`recherche/A_institutions.md`), `[B-Sxx]` au volet B (`B_finances.md`), etc. Niveaux : **SS** = source secondaire ; **SS-cit** = l'extrait reproduit littéralement le texte officiel ; **AC** = à confirmer.

| # | Repère | Titre | URL | Niveau |
|---|---|---|---|---|
| 1 | A-S1 | Loi n° 2019/024 du 24/12/2019 portant CGCTD (PDF MINDDEVEL) | https://www.minddevel.gov.cm/wp-content/uploads/2022/08/LOI_N%C2%B0_2019_024_DU_24_DECEMBRE_2019_PORTANT_CODE_GENERAL_DES_COLLECTIVITES.pdf | SS-cit (PDF non ouvert : hôte bloqué) |
| 2 | A-S3 | Assemblée nationale — loi n° 2019/024 (copie pS-Eau) | https://bdd.pseau.org/outils/ouvrages/assemblee_nationale_du_cameroun_loi_n_2019_024_du_24_dec_2019_portant_code_general_des_collectivites_territoriales_decentralisees_2019.pdf | SS-cit |
| 3 | A-S5 | MINDDEVEL — Code des CTD digitalisé | https://www.minddevel.gov.cm/code-des-ctd-digitalise/ | SS-cit |
| 4 | A-S6 | MINDDEVEL — Code en langage convivial | https://www.minddevel.gov.cm/code-en-langage-convivial/ | SS |
| 5 | A-S7 | MINDDEVEL — Titre V : de la tutelle et de l'appui-conseil | https://www.minddevel.gov.cm/titre-v-de-la-tutelle-et-de-lappui-conseil/ | SS-cit |
| 6 | A-S8 | MINDDEVEL — La tutelle de l'État | https://www.minddevel.gov.cm/la-tutelle-de-letat-2/ | SS |
| 7 | A-S15 | Arrêté n° 00136/A/MINATD/DCTD du 24/08/2009 (CVUC) | https://www.cvuc-uccc.com/minat/textes/224.pdf | SS |
| 8 | A-S16 | Décret n° 2023/422 du 19/09/2023 (bibliothèque PSSFP) | https://bibliotheque.pssfp.net/index.php/institutions/institutions-nationales/senat/les-collectivites-territoriales-decentralisees/les-decrets/2015-decret-n-2023-422-du-19-sept-2023-precisant-les-attributions-des-secretaires-generaux-des-collectivites-territoriales-decentralisees-1/file | SS-cit |
| 9 | A-S17 | Journal du Cameroun — attributions des SG | https://fr.journalducameroun.com/cameroun-collectivites-decentralisees-paul-biya-precise-les-attributions-des-secretaires-generaux/ | SS |
| 10 | A-S22 | FAOLEX — notice loi n° 2019/024 (abrogations) | https://www.fao.org/faolex/results/details/en/c/LEX-FAOC192567 | SS |
| 11 | A-S23 | InforMEA — notice loi n° 2019/024 (statut de l'élu local) | https://www.informea.org/en/content/legislation/loi-ndeg-2019024-du-24-decembre-2019-portant-code-general-des-collectivites | SS |
| 12 | A-S24 | DGB — Les innovations du CGCTD (budget participatif) | https://www.dgb.cm/news/les-innovations-du-code-general-des-collectivites-territoriales-decentralisees-du-cameroun/ | SS |
| 13 | A-S26 | NASLA — Le fonctionnement de la commune (2020) | https://nasla.cm/wp-content/uploads/2020/08/LE-FONCTIONNEMENT-DE-LA-COMMUNE-Final.pdf | SS |
| 14 | A-S28 | OIDP Afrique — fiche Cameroun (participation, accès aux documents) | https://oidp-afrique.org/cameroun-2/ | SS-cit (lecture directe échouée le 14/12/2026 : hôte non autorisé) |
| 15 | A-S29 | Villes et Communes — vers la fonction publique locale | https://www.villesetcommunes.info/actu-cameroun/decentralisation-cameroun-sachemine-t-enfin-vers-fonction-publique-locale/ | SS (lecture directe échouée : hôte non autorisé) |
| 16 | A-S30 | Inflexion — Les métiers de proximité et la fonction publique locale au Cameroun (2025) | https://inflexion.cd/wp-content/uploads/2025/08/Les-metiers-de-proximite-et-la-fonction-publique-locale-au-Cameroun.pdf | SS (lecture directe échouée) |
| 17 | A-S31 | Camerounweb — rémunération des magistrats municipaux | https://www.camerounweb.com/CameroonHomePage/NewsArchive/Une-bonne-nouvelle-pour-les-magistrats-municipaux-409915 | SS (lecture directe échouée) |
| 18 | A-S32 | Cameroon Tribune — droits et obligations des maires | https://www.cameroon-tribune.cm/article.html/31284/fr.html/droits-obligations-maires-le-rappel-lordre-du | SS |
| 19 | A-S35 | C2A Compliance — législatives et municipales du 07/02/2027 | https://c2acompliance.com/actualites/detail/95 | SS |
| 20 | A-S43 | MINFI — arrêté n° 000409 du 03/09/2020 (receveurs municipaux) | https://minfi.gov.cm/arrete-n-000409-du-03-septembre-2020-portant-nomination-des-receveurs-municipaux/ | SS |
| 21 | A-S58 | Local2030 — guide méthodologique PCD nouvelle génération | https://www.local2030.org/library/788/Guide-mthodologique-dlaboration-du-Plan-communal-de-dveloppement-PCD-de-nouvelle-gnration.pdf | SS |
| 22 | A-S61 | PNDP — manuel d'exécution PNDP III | https://www.pndp.org/documents/Manuel_Execution_PNDP_III.pdf | SS |
| 23 | A-S62 | PNDP — rapport annuel 2019 | https://www.pndp.org/documents/RAA_2019_Final.pdf | SS |
| 24 | A-S65 | CVUC/MINATD — étude diagnostic des communautés urbaines | https://www.cvuc-uccc.com/national/images/stories/fichiers/Rapport_final_Etude_diagnostic_des_CU.pdf | SS |
| 25 | A-S66 | Afrimag — DIGI-CoR (68,5 % des CTD sans réseau) | https://afrimag.net/administration-territoriale-digi-cor-le-cameroun-cherche-92-milliards-fcfa-pour-revolutionner-ses-collectivites-locales/ | SS |
| 26 | A-S70 | Chambre des comptes — observatoire des CTD (comptes de gestion 2024) | https://chambredescomptes.cm/en/news/observatoire-des-collectivités-territoriales-décentralisées-77-2-des-comptes-de-gestion-de-2024-déjà-produits | SS (chiffres incohérents) |
| 27 | A-S71 | Investir au Cameroun — Chambre des comptes, CU de Nkongsamba | https://www.investiraucameroun.com/gestion-publique/3009-22540-budgets-irrealistes-dettes-opaques-la-chambre-des-comptes-etrille-la-gestion-la-communaute-urbaine-de-nkongsamba | SS |
| 28 | A-S72 | Chambre des comptes — publications (Garoua, Makenene, Ngomedzap) | https://chambredescomptes.cm/publications | SS |
| 29 | A-S73 | Datacameroon — 30 communes sur 34 en tension de trésorerie à l'Est | https://datacameroon.com/tension-de-tresorerie-30-communes-sur-34-en-difficulte-a-lest/ | SS |
| 30 | A-S74 | CONAC — rapport 2021 | https://conac.cm/fr/wp-content/uploads/sites/3/2022/11/CONAC-2021-Rapport.pdf | SS |
| 31 | A-S75 | CONAC — rapport 2020 | https://conac.cm/wp-content/uploads/sites/3/2021/09/RAPPORT-CONAC-2020.pdf | SS |
| 32 | A-S80 | camer.be — le conflit dans l'exercice de la tutelle | https://www.camer.be/amp/82725/30:27/cameroun-comprendre-le-conflit-dans-lexercice-de-la-tutelle-de-letat-sur-les-collectivites-territoriales-cameroon.html | SS |
| 33 | A-S87 | Fondemos — révision constitutionnelle d'avril 2026 | https://www.fondemos.com/fr/revision-constitutionnelle-au-cameroun/ | SS |
| 34 | A-S91 | FAOLEX — décret portant organisation du MINDDEVEL (CEFAM) | https://faolex.fao.org/docs/pdf/Cmr183044.pdf | AC |
| 35 | A-S93 | EcoMatin — les receveurs municipaux à l'école des comptes | https://ecomatin.net/comptes-publics-les-receveurs-municipaux-sont-a-lecole-des-comptes | SS |
| 36 | A-S96 | PNDP — PCD de Biyouha (2019) | http://www.pndp.org/documents/PCD_Biyouha_2019_CFD.pdf | SS |
| 37 | B-S7 | MINFI — Régime financier de l'État et des autres entités publiques | https://minfi.gov.cm/wp-content/uploads/2023/06/REGIME_FINANCIER_ETAT_AUTRES_ENTITES_PUBLIQUES_COLLECTION_ESSENTIELS_REFORME-1.pdf | SS |
| 38 | B-S8 | Cour suprême — loi n° 2018/012 du 11/07/2018 | https://coursupreme.cm/publication/detail/ND/loi-n%C2%B02018012-du-11-juillet-2018-portant-regime-financier-de-letat-et-des-autres-entites-publiques | SS |
| 39 | B-S9 | Cairn — « Le contrôle financier spécialisé en droit camerounais » (GFP 2021) | https://shs.cairn.info/article/GFP_2102_0090?lang=fr&ID_ARTICLE=GFP_2102_0090 | SS |
| 40 | B-S10 | MINFI — RGCP, décret n° 2020/375 (intégral) | https://minfi.gov.cm/wp-content/uploads/2023/06/INTEGRAL_RGCP_ULTIMATE.pdf | SS |
| 41 | B-S14 | MINFI — lettre-circulaire conjointe n° 00000025 du 03/10/2023 (ratio de 35 %) | https://minfi.gov.cm/wp-content/uploads/2023/10/lettre_circulaire_conjointe_N0000025_du_03_oct_2023_preparation_budget_CTD_2024.pdf | SS |
| 42 | B-S16 | DGB — préparation des budgets des CTD pour 2026 | https://www.dgb.cm/preparation-des-budgets-des-ctd-pour-lexercice-2026-les-orientations-de-la-lettre-circulaire-y-relative-sont-connues/ | SS |
| 43 | B-S19 | Ecomatin — investissement fixé à 60 % dans le budget régional (art. 417) | https://ecomatin.net/decentralisation-linvestissement-fixe-a-60-dans-le-budget-regional | SS |
| 44 | B-S76 | Cameroon-Info — receveurs municipaux formés au dépôt des comptes de gestion | https://www.cameroon-info.net/article/cameroun-les-receveurs-municipaux-formes-a-lelaboration-et-au-depot-des-comptes-de-gestion-409614.html | SS |
| 45 | B-S78 | Le Droit — rapport 2015 de la Chambre des comptes | https://journal-ledroit.net/index.php/2016-02-15-05-17-51/nouveau-numero-nd031/208-n-43/1564-finances-publiques-la-chambre-des-comptes-presente-son-rapport-2015 | SS |
| 46 | B-S79 | Cour suprême — loi n° 2003/005 du 21/04/2003 (Chambre des comptes) | https://coursupreme.cm/images/webcsc_medias/files/Loi_n%C2%B0_2003-005_du_21_Avril_2003_fixant_les_attributions_l_organisation_et_le_fonctionnement_de_la_Chambre_des_Comptes_de_la_Cour_Supr%C3%AAme.pdf | SS |
| 47 | B-S81 | Mémoire Online — le contrôle de l'exécution du budget des CTD (2024) | https://www.memoireonline.com/07/24/14633/m_Le-controle-de-lexecution-du-budget-des-collectivites-territoriales-de15.html | SS (mémoire) |
| 48 | B-S91 | MINFI — nouvelle architecture du Compte unique du Trésor | https://www.minfi.gov.cm/wp-content/uploads/2020/11/nouvelle_architecture_CUT_3.pdf | SS |
| 49 | B-S93 | SPM — décret n° 2020/6635 (CONAFIL) | https://www.spm.gov.cm/site/sites/default/files/decret_2020_6635.pdf | SS |
| 50 | B-S94 | CIO Mag — loi n° 2024/017 (données personnelles) | https://cio-mag.com/?p=59861 | SS |
| 51 | B-S95 | MINFI — Code des marchés publics, décret n° 2018/366 | https://minfi.gov.cm/wp-content/uploads/2023/06/INTEGRAL_Code_des_marches_publics_ULTIMATE.pdf | SS |
| 52 | A-S47 | LEGECAM — loi n° 2024/020 portant fiscalité locale | https://legecam.cm/sdm_downloads/loi-n2024-020-du-23-dec-2024-portant-fiscalite-locale/ | SS |
| 53 | A-S48 | Bitanga Law Firm — la nouvelle loi portant fiscalité locale | https://bitanga-lawfirm.com/a-propos-de-la-nouvelle-loi-portant-fiscalite-locale-au-cameroun/ | SS |
| 54 | C-S99 | Droit, Médias & Finance — loi n° 2024/017 applicable le 23/06/2026 | https://droitmediasfinance.com/index.php/actualites/droit-tech-fintech/1297-cameroun-la-loi-sur-la-protection-des-donnees-a-caractere-personnel-entre-en-vigueur-ce-23-juin-2026 | SS |
| 55 | D-S107 | CONAC — rapport 2021 (signature monnayée en mairie) | https://conac.cm/fr/wp-content/uploads/sites/3/2022/11/CONAC-2021-Rapport.pdf | SS |
| 56 | CV-O1 | Documentation Odoo 18 — « Payroll localizations » (dépôt odoo/documentation, branche 18.0, lu en local) | content/applications/hr/payroll/payroll_localizations.rst | Texte lu (contre-vérification) |
| 57 | CV-O2 | Odoo 18 Community — module `l10n_cm` (« Cameroon - Accounting », SYSCOHADA), lu en local | /home/user/odoo18/addons/l10n_cm/__manifest__.py | Texte lu (contre-vérification) |

### À lire en priorité (textes non consultés ; tous les faits qui en dépendent sont « à confirmer »)

> *[VT]* Au 15/12/2026, les priorités 1 à 4 et 7 (en partie) ont été lues : voir §9. Restent à lire :
> décret n° 2020/528 (élus), texte de la fonction publique locale (s'il existe), texte du CDBF
> (décret n° 2008/028 ?), lois n° 2006/003 et 2018/011, décret SMIG en vigueur, rapports
> PNDP / FEICOM.

| Priorité | Texte | Où le chercher | Pour vérifier |
|---|---|---|---|
| 1 | **CGI à jour (édition 2026)**, IRPP, CAC, CFC, RAV, FNE | impots.cm (le dossier `telechargements/cgi2024/` est vide) | Tout le tableau §3.5 avant de paramétrer la paie |
| 2 | Loi n° 2024/020 (fiscalité locale) : TDL | legecam.cm [52], minfi.gov.cm | Maintien et barème de la TDL |
| 3 | Textes CNPS (décret n° 2016/072 ; taux d'accidents du travail) | cnps.cm | Taux et plafond |
| 4 | CGCTD : articles sur la fonction publique locale, le livre II (élus) et la participation (accès aux documents, budget participatif) | minddevel.gov.cm [1], pS-Eau [2] | Numéros d'articles |
| 5 | Décret n° 82/100 du 03/03/1982 ; projet de statut de la fonction publique locale | prc.cm, minddevel.gov.cm, Villes et Communes [15] | Statut actuel du personnel |
| 6 | Décret fixant les indemnités des élus locaux après 2019 | prc.cm, spm.gov.cm | Remplacement éventuel du décret n° 2015/405 |
| 7 | Textes du CONSUPE, du CDBF et de la CONAC ; loi n° 2006/003 ; loi n° 2018/011 | prc.cm, consupe.gov.cm, conac.cm | Numéros, dates, champ d'application aux CTD |
| 8 | Décret SMIG en vigueur | spm.gov.cm, mintss.gov.cm | Montant |
| 9 | Rapports PNDP, FEICOM et CONAFIL : indicateurs et classements des communes | pndp.org, feicom.cm | §3.11 |

**À faire dès que le réseau le permet** : rétablir le quota de recherches web et ajouter aux hôtes autorisés `www.minddevel.gov.cm`, `www.prc.cm`, `www.spm.gov.cm`, `www.impots.cm`, `www.cnps.cm`, `www.conac.cm`, `www.chambredescomptes.cm`, `www.pndp.org`, `www.feicom.cm`, `www.villesetcommunes.info`, `oidp-afrique.org`, `inflexion.cd` et `www.camerounweb.com`. Relire ensuite les textes ci-dessus et faire monter les faits concernés au niveau « texte lu ».

---

## 8. Contre-vérification

*Réalisée le 14/12/2026. Mission : chercher à réfuter chaque affirmation clé à partir d'une source primaire indépendante.*

> *[VT]* Section conservée pour l'historique. Ses verdicts sont **remplacés par le §9** pour V1,
> V3, V5, V6, V7, V8, V9, V10, V11, V12, V13, V14, V15, V22 et V23 ; deux corrections *[CV]* se
> sont révélées fausses à la lecture des textes (V6 : le plafond de 35 % est légal, art. 417 ;
> V7 : l'arrêté de 2020 sur les receveurs est un arrêté **conjoint** MINDDEVEL/MINFI).

**Conditions.** Aucune source primaire juridique n'a pu être ouverte : le quota de recherches web de la session (200, partagé entre tous les agents) était épuisé dès la première requête, et les hôtes `bdd.pseau.org` (copie du CGCTD) et `www.fao.org` (FAOLEX) ne sont pas autorisés par le réseau de la session. Les dossiers `telechargements/` des textes (`cgctd`, `cgi2024`, `instruction_2023`…) sont vides. Les verdicts reposent donc sur :
1. le **recoupement** avec les volets A, B, C, D et F, en signalant quand ils citent la même source que ce volet (le recoupement ne prouve alors rien) ;
2. la **cohérence interne** des dates, des institutions et des catégories de collectivités (commune, commune d'arrondissement, communauté urbaine) ;
3. la **lecture locale** de la documentation officielle d'Odoo 18 (dépôt `odoo/documentation`, branche 18.0, commit `bd84c8c`) et du code d'Odoo 18 Community (`/home/user/odoo18`, commit `2b8691a`). C'est le seul fait qui passe au niveau « texte lu ».

Aucun verdict « confirmé » n'est donc prononcé sur le droit camerounais. « Corrigé » signifie qu'une erreur ou une imprécision est établie par recoupement ou par cohérence, même si la bonne valeur reste parfois à confirmer.

| # | Affirmation | Verdict | Correction / commentaire | Source de la vérification |
|---|---|---|---|---|
| V1 | Le CGCTD (loi n° 2019/024 du 24/12/2019) abroge les lois 2004/017, 2004/018, 2004/019 et 2009/011 | Non vérifiable | Concordant avec les volets A et B, qui citent toutefois les mêmes notices (FAOLEX, InforMEA). Article d'abrogation (501 ?) **à confirmer**. La loi n° 2009/019 (fiscalité locale) n'a **pas** été abrogée par le CGCTD mais par la loi n° 2024/020 : précision ajoutée au §2.4 | A_institutions.md (n° 2, lignes J3-J7) ; B_finances.md (J2, J3, V1) ; FAOLEX et pS-Eau non joignables |
| V2 | Statut de la fonction publique locale non en vigueur (projet examiné en 07/2020, signature non retrouvée) | Non vérifiable | L'absence de signature n'est pas démontrée. **À confirmer auprès du MINDDEVEL** avant de concevoir la paie | Volet A (n° 14), même source S29 |
| V3 | Le personnel communal relève encore du décret n° 82/100 du 03/03/1982 | Non vérifiable | Source unique (Inflexion, 2025, non lue). Intitulé exact du décret **à confirmer**. L'application parallèle du Code du travail (loi n° 92/007) est elle aussi à confirmer | Volet A (n° 10, 14) |
| V4 | Arrêté n° 00136/A/MINATD/DCTD du 24/08/2009 : tableaux-types des emplois et organigrammes-types, sans remplaçant | Non vérifiable | Le sigle MINATD est cohérent avec la date (le MINDDEVEL date de 2018). Une deuxième copie existe (PSSFP, volet D). L'absence de remplaçant n'est pas démontrable | Volet A (n° 13) ; volet D (J23) |
| V5 | Décret n° 2023/422 du 19/09/2023 : SG nommé par arrêté du ministre chargé des CTD sur proposition du maire ; anime les services ; reçoit des délégations de signature | Non vérifiable | Concordant avec le volet A, mais sur la même source. Le mode de nomination est **à confirmer** pour la communauté urbaine et la région | Volet A (n° 12) |
| V6 | Personnel ≤ 35 % du fonctionnement ; fonctionnement ≤ 60 % ; investissement ≥ 40 % (art. 417 CGCTD) | **Corrigé** (nuance) | Le plafond de **35 %** vient de la **lettre-circulaire annuelle** (n° 00000025 du 03/10/2023, budgets 2024), pas de la loi : il est à revérifier pour chaque exercice. L'**art. 417** n'est cité que par un article d'Ecomatin sur le **budget régional** (investissement ≥ 60 %) ; l'article applicable aux communes est **à confirmer** | Volet B (V7, §ratios) ; titre de la source B-S19 |
| V7 | Receveur municipal : comptable public nommé par le MINFI (arrêté conjoint avec le MINDDEVEL) ; contrôle la régularité puis paie ; le maire est ordonnateur | **Corrigé** | Pour les **communautés urbaines et communes d'arrondissement**, la nomination se fait par arrêté du **MINFI seul** (arrêté n° 000409 du 03/09/2020). L'arrêté conjoint ne vaudrait que pour les autres communes (**à confirmer** dans le RGCP). La séparation ordonnateur/comptable est concordante (RGCP, décret n° 2020/375) | Volet B (synthèse 2, V4) ; volet A (S43) |
| V8 | Contrôleur financier : visa budgétaire préalable ; cumul possible avec le comptable dans certaines CTD | Non vérifiable | Le visa préalable est concordant (Cairn, GFP 2021). Le **cumul** ne repose que sur un mémoire (2024) : article **à confirmer** | Volet B (V27) |
| V9 | CNPS : pension 4,2 % + 4,2 % (plafond de 750 000 F/mois) ; prestations familiales 7 % ; accidents du travail 1,75, 2,5 ou 5 % | Non vérifiable | Valeurs cohérentes avec le régime connu du décret n° 2016/072, mais non relues. Le taux de 7 % vaut pour le **régime général** : les régimes agricole et de l'enseignement privé ont des taux différents (à confirmer). L'application du plafond aux accidents du travail est à confirmer | Aucune source accessible (cnps.cm non joignable) |
| V10 | IRPP 10/15/25/35 % après abattements de 30 % et de 500 000 F/an ; exonération jusqu'à 62 000 F/mois ; CAC 10 % ; CFC 1 % + 1,5 % ; FNE 1 % ; RAV et TDL par tranches | Non vérifiable | Valeurs cohérentes avec le CGI antérieur à 2025, mais non relues. Il faut vérifier les lois de finances 2025 et 2026 et la loi n° 2024/020 (TDL). La borne haute de la TDL (« environ 1 000 F/mois ») semble **sous-estimée** : de mémoire, l'ancien barème montait à environ 2 500 F/mois (30 000 F/an) au-delà de 500 000 F, **à confirmer** | CGI 2024 non téléchargé (dossier vide) |
| V11 | Loi n° 2024/020 du 23/12/2024 : abroge la loi 2009/019 ; confie l'assiette et le recouvrement des impôts locaux et des CAC à la DGI | **Corrigé** (nuance) | Date : **23 ou 24/12/2024**, à confirmer au JO. Le transfert de l'émission et du recouvrement à la DGI (centres CFLP) passe aussi par l'**arrêté conjoint du 15/05/2026** (numéro à confirmer), avec une collecte communale **transitoire** de certaines redevances. Les **CAC sur l'IRPP** étaient déjà recouvrés par la DGI : pas de nouveauté. L'abrogation de la loi 2009/019 est concordante (art. C 151, contenu à confirmer) | Volet A (n° 8, 17) ; volet B (J10, V13, synthèse 5) |
| V12 | Décret n° 2015/405 : maire 250 000 F, adjoint 150 000 F, maire de ville 400 000 F ; indemnités de fonction de 100 000 à 600 000 F | Non vérifiable (**incohérence établie**) | **Anachronisme** : en 2015, la communauté urbaine était dirigée par un **délégué du gouvernement** nommé (loi n° 2004/018). Le **maire de la ville**, élu, n'existe que depuis le CGCTD de 2019. Le numéro ou la date du décret, ou la catégorie visée, est donc inexact. La fourchette de 100 000 à 600 000 F ne s'accorde pas non plus avec les montants. **Ne rien paramétrer** avant d'avoir lu le texte en vigueur | Cohérence institutionnelle (lois 2004/018 et 2019/024) ; volet A (n° 14) |
| V13 | Livre II du CGCTD : indemnité de session, assurance (art. 128), protection pénale (art. 129), devoirs (art. 142) | Non vérifiable | Source unique (InforMEA, non relue) ; numéros d'articles à relire | Volet A (§ élus) |
| V14 | Tutelle (art. 73-74) : transmission contre accusé de réception ; approbation réputée acquise à 30 jours ; budget approuvé sous 15 jours | Non vérifiable | Citations concordantes (page MINDDEVEL « Titre V », non rouverte). Le rattachement de la règle des 30 jours à l'**art. 74** est **à confirmer**. Les délais budgétaires (transmission sous 7 jours, approbation sous 15 jours) viennent des circulaires | Volet A (n° 9, § P2) ; volet B (synthèse 3) |
| V15 | Chambre des comptes (loi n° 2003/005 du 21/04/2003) : jugement des comptes de gestion ; dépôt au 31/05 N+1 ; comptable « en défaut » 6 mois après | **Corrigé** (nuance) | Loi et compétence concordantes. L'**échéance de dépôt diverge** (« 31/05 ou fin août ») et aucun texte de base n'est identifié : **à confirmer**. L'effet éventuel de la révision constitutionnelle d'avril 2026 sur le juge des comptes est à vérifier | Volet B (V12, calendrier) ; volet A |
| V16 | Comptes de gestion produits à moins de 10 % pendant plus de 10 ans (110 sur 3 282 en 2015), puis à plus de 70 % ; 77,2 % pour 2024 | **Corrigé** | Le taux post-PNDP **diverge** : 71 % (volet B) contre « au-delà de 80 % » (EcoMatin, volet A). Avec environ 374 communes et communautés urbaines, les **3 282 comptes sont un cumul pluriannuel**, pas l'effectif d'une année. Les 77,2 % sont un avancement à la date de la publication. Chaque chiffre doit être cité avec sa source et sa date | Volet B (P7, V12) ; calcul de cohérence |
| V17 | Chambre des comptes : inspection « inopérante » à Garoua, marchés irréguliers à Makenene, Nkongsamba sans information sur la dette, recouvrement de 31,66 % à 69,34 % | **Corrigé** (nuance) | Nkongsamba est une **communauté urbaine** (CUN), sur la période 2020-2023 : à préciser pour ne pas confondre avec une commune. Pour « Garoua », il faut préciser l'entité (communauté urbaine ou commune d'arrondissement Garoua I à III). Les chiffres sont non relus | Volet A (I2, I3, n° 24 ; liste des 14 CU) |
| V18 | CONAC : pots-de-vin pour la signature du maire, extorsion de commerçants (2021) ; indemnités auto-attribuées à Tombel (2020) | Non vérifiable | Concordant avec les volets D et F, mais sur les mêmes rapports (conac.cm non joignable) | Volet D (n° 15) ; volet F (I7) |
| V19 | Est : 30 communes sur 34 en tension de trésorerie ; arriérés de plus de 150 mois | Non vérifiable | Source unique (Datacameroon). « 150 mois » est ambigu (arriéré individuel ou cumul) ; la date de l'article est à relever | Volet A (I6) |
| V20 | « absence de procédures formalisées de gestion des ressources humaines » | Non vérifiable | Le constat porte sur les **communautés urbaines**, dans une étude antérieure à 2018 (signée MINATD) : il ne faut pas le généraliser aux communes | Volet A (I5) ; sigle MINATD |
| V21 | Droit d'accès des habitants aux PV, budgets et comptes ; budget « élaboré et contrôlé de manière participative » | Non vérifiable | Citations concordantes (OIDP, DGB) ; numéros d'articles toujours **à confirmer** | Volet A (n° 20) |
| V22 | CONSUPE, CDBF (décret n° 2008/028) et CONAC (décret n° 2006/088 du 11/03/2006) contrôlent et sanctionnent les ordonnateurs | Non vérifiable | Numéros et dates cohérents avec la connaissance générale, mais non relus. Le texte d'organisation du CONSUPE n'est pas cité : **à confirmer** | Aucune source accessible |
| V23 | CONAFIL (décret n° 2020/6635) : rapport annuel sur les finances locales | **Corrigé** (nuance) | Décret n° **2020/6635/PM** du Premier ministre (décembre 2020, jour à confirmer), qui **organise** le comité. Sa création relèverait du CGCTD (à confirmer) | Volet B (J19, V28) |
| V24 | Loi n° 2024/017 du 23/12/2024 (données personnelles) applicable depuis le 23/06/2026 ; dossiers du personnel concernés | Non vérifiable (concordant) | Concordant dans les volets B, C, D et F, avec des sources partiellement distinctes ; le calcul 23/12/2024 + 18 mois = 23/06/2026 est juste. Nuance : l'autorisation préalable ne vise que **certains** traitements, les autres relèvent d'une déclaration. Décrets d'application à confirmer | Volet C (T7, V27) ; volet B (V29) ; volet D (J26) |
| V25 | 68,5 % des CTD sans réseau informatique structuré ; DIGI-CoR (92 Md FCFA) en recherche de financement | Non vérifiable | Source unique pour 68,5 %. Le montant est cohérent avec les 163 M USD du volet F. « En recherche de financement » vaut à la date de l'article | Volet A (n° 26) ; volet D (n° 30) |
| V26 | Scrutin municipal du 07/02/2027 (décret n° 2026/345) qui changera l'exécutif | **Corrigé** (nuance) | Dates cohérentes : convocation le 09/11/2026, soit 90 jours avant le scrutin, et mandat prorogé jusqu'au 28/02/2027 ; décret non lu. L'exécutif **peut** changer : le maire sortant peut être réélu. Prévoir la passation dans tous les cas | Volet A (n° 19) ; calcul de dates |
| V27 | Aucune localisation de paie Cameroun dans Odoo 18 ; structure de paie à développer en données paramétrables | **Confirmé** (texte lu) | La page « Payroll localizations » de la documentation d'Odoo 18 donne la liste des pays couverts (Australie, Belgique, Bangladesh, Égypte, Hong Kong, Inde, Indonésie, Jordanie, Kenya, Lituanie, Luxembourg, Malaisie, Mexique, Maroc, Pays-Bas, Pakistan, Pologne, Roumanie, Arabie saoudite, Slovaquie, Suisse, Türkiye, Émirats arabes unis, États-Unis) : **ni le Cameroun ni aucun pays de la CEMAC**. Le module `l10n_cm` de la version 18 est « Cameroon - Accounting » (SYSCOHADA, dépend de `l10n_syscohada` et `account`) et ne contient aucune règle de paie. Réserve : les modules tiers de l'App Store n'ont pas été examinés | `odoo/documentation` 18.0, `content/applications/hr/payroll/payroll_localizations.rst` ; `/home/user/odoo18/addons/l10n_cm/__manifest__.py` |

**Autres points du dossier contrôlés** : décret n° 94/199 du 07/10/1994 et décret n° 2000/287 (fonction publique de l'État), loi n° 2006/003 (déclaration des biens), loi n° 2018/011 (Code de transparence), décret n° 2018/366 (marchés publics), loi n° 2018/012 et décret n° 2020/375. Leurs numéros et dates sont cohérents avec la connaissance générale et avec les volets A et B, mais **aucun n'a été relu** : leur niveau reste inchangé. Le SMIG de 41 875 F (2023) reste **à confirmer** (numéro du décret, montant, revalorisation éventuelle).

**À relire en premier dès que le réseau le permettra** : (1) un bulletin de paie réel et le CGI 2026 (tableau §3.5) ; (2) le texte en vigueur sur la rémunération des maires, des adjoints et du maire de la ville (incohérence V12) ; (3) l'article d'abrogation du CGCTD et l'art. 417 ; (4) le texte de nomination des receveurs (RGCP) ; (5) la confirmation, ou non, de la signature du statut de la fonction publique locale.

---

## 9. Vérification sur textes officiels (15/12/2026)

*Réalisée le 15/12/2026 sur les textes officiels ou leur reproduction intégrale. Les fichiers sont
conservés hors du dépôt, dans le dossier de travail de la session (`scratchpad/mairie/textes/`).
Niveaux : **texte lu** (article lu dans le texte officiel ou sa reproduction intégrale) ;
**source secondaire** ; **à confirmer**. Les sites `cnps.cm`, `conac.cm` et la page 2 et
suivantes de la loi constitutionnelle n° 2026/002 n'étaient pas accessibles ; `juriafrica.com` a
coupé la connexion.*

### 9.1 Textes lus

| Texte | Source (URL) | Remarque |
|---|---|---|
| Loi n° 2019/024 du 24/12/2019 (CGCTD) | https://www.minddevel.gov.cm/wp-content/uploads/2022/08/LOI_N%C2%B0_2019_024_DU_24_DECEMBRE_2019_PORTANT_CODE_GENERAL_DES_COLLECTIVITES.pdf | PDF texte |
| CGI, édition officielle 2026 (DGI), avec annexes : décret n° 2016/072 (CNPS), ordonnance n° 89/004 (RAV), loi n° 77/10 modifiée par la loi n° 90/050 (CFC, FNE) | https://www.impots.cm (CGI 2026, édition officielle) | 906 pages, extraction texte |
| Décret n° 2020/375 du 07/07/2020 (RGCP) | https://minfi.gov.cm/wp-content/uploads/2023/06/INTEGRAL_RGCP_ULTIMATE.pdf | |
| Loi n° 2003/005 du 21/04/2003 (Chambre des comptes) | https://coursupreme.cm/images/webcsc_medias/files/Loi_n%C2%B0_2003-005_du_21_Avril_2003_fixant_les_attributions_l_organisation_et_le_fonctionnement_de_la_Chambre_des_Comptes_de_la_Cour_Supr%C3%AAme.pdf | |
| Loi n° 2006/017 du 29/12/2006 (tribunaux régionaux des comptes) | https://bibliotheque.pssfp.net/index.php/institutions/institutions-nationales/senat/les-collectivites-territoriales-decentralisees/les-decrets/965-loi-de-2006-organisant-les-tribunaux-des-comptes-au-cameroun-2/file | reproduction PSSFP |
| Décret n° 2023/422 du 19/09/2023 (SG des CTD) | https://bibliotheque.pssfp.net/index.php/institutions/institutions-nationales/senat/les-collectivites-territoriales-decentralisees/les-decrets/2015-decret-n-2023-422-du-19-sept-2023-precisant-les-attributions-des-secretaires-generaux-des-collectivites-territoriales-decentralisees-1/file | copie certifiée scannée |
| Arrêté n° 00136/A/MINATD/DCTD du 24/08/2009 | https://www.cvuc-uccc.com/minat/textes/224.pdf | |
| Arrêté conjoint MINDDEVEL/MINFI de septembre 2020 (receveurs des CU et communes d'arrondissement) | https://minfi.gov.cm/arrete-n-000409-du-03-septembre-2020-portant-nomination-des-receveurs-municipaux/ | PDF image, lu par OCR (tesseract, fra) |
| Décret n° 78/484 du 09/11/1978 (agents de l'État relevant du Code du travail) | https://minfi.gov.cm/wp-content/uploads/2023/11/DECRET_N_78_484_DU_9_NOVEMBRE_1978_FIXANT_LES_DISPOSITIONS_COMMUNES_APPLICABLES-_AUX_AGENTS_DE_LETAT_RELEVANT_DU_CODE_DU_TRAVAIL.pdf | |
| Décret n° 2006/088 du 11/03/2006 (CONAC) | https://bibliotheque.pssfp.net/index.php/institutions/institutions-nationales/senat/les-collectivites-territoriales-decentralisees/les-decrets/969-decret-n-2006-088-du-11-mars-2006-portant-creation-organisation-et-fonctionnement-de-la-conac-1/file | reproduction PSSFP |
| Décret n° 2013/287 du 04/09/2013 (CONSUPE) | https://www.prc.cm/files/df/8a/90/8b94b0aea18ccf757da905d87940e7df.pdf | |
| Décret n° 2013/159 du 15/05/2013 (contrôle administratif des finances publiques) | https://bibliotheque.pssfp.net/index.php/institutions/institutions-nationales/senat/les-collectivites-territoriales-decentralisees/les-decrets/958-decret-n-2013-159-du-15-mai-2013-fixant-le-regime-particulier-du-controle-administratif-des-finances-publiques/file | reproduction PSSFP |
| Décret de répartition de la DGD 2023 (visa du décret n° 2020/528) | https://www.prc.cm/files/80/e6/b5/4670b6269dc7512f36eb7fd852b0af0c.pdf | |
| Décret n° 2020/6635/PM du 21/12/2020 (CONAFIL) | https://www.spm.gov.cm/site/sites/default/files/decret_2020_6635.pdf | |
| Lettre-circulaire n° 00000025 du 03/10/2023 (budgets CTD 2024) | https://minfi.gov.cm/wp-content/uploads/2023/10/lettre_circulaire_conjointe_N0000025_du_03_oct_2023_preparation_budget_CTD_2024.pdf | |

### 9.2 Points tranchés

| # | Point | Avant | Après | Article et URL |
|---|---|---|---|---|
| T1 | Fonction publique locale | Prévue par le CGCTD, « numéros d'articles non retrouvés » ; non en vigueur | **Confirmé**, article trouvé : « L'Etat met en place une fonction publique locale dont le statut est fixé par un décret du Président de la République » ; régime transitoire « mécanismes actuellement en vigueur ». Décret de statut : **toujours à confirmer** (absent de la liste MINDDEVEL des décrets d'application) | CGCTD art. 22 al. 3 et art. 498 — minddevel.gov.cm (CGCTD) |
| T2 | Décret n° 82/100 | « Statut du personnel communal » | **Corrigé** : décret « modifiant le décret n° 78/484 du 9 novembre 1978 fixant les dispositions communes applicables aux Agents de l'Etat relevant du Code du Travail » ; base communale = Code du travail (« Le Maire recrute, suspend et licencie le personnel régi par la législation du travail ») | Visa de l'arrêté 00136 ; visa du décret 2023/422 ; CGCTD art. 209 |
| T3 | Plafond de 35 % et ratios 40/60 | « vient d'une circulaire annuelle, pas de la loi » ; art. 417 « à confirmer » pour les communes | **Corrigé** : « les dépenses de personnel ne doivent pas excéder 35% des dépenses de fonctionnement » ; investissement ≥ 40 %, fonctionnement ≤ 60 % pour « la commune et la communauté urbaine » ; région 60/40/30 | CGCTD art. 417 — minddevel.gov.cm (CGCTD) |
| T4 | Article d'abrogation du CGCTD | « art. 501 ? » à confirmer | **Corrigé** : « Sont abrogées les dispositions antérieures contraires, notamment » lois 2004/017, 2004/018, 2004/019, 2009/011 | CGCTD art. 500 |
| T5 | Abrogation de la loi 2009/019 | Par la loi 2024/020 (art. C 151, contenu à confirmer) | **Confirmé** : « La présente loi, qui abroge les dispositions de la loi n° 2009/019 » | Loi n° 2024/020, art. C 151 (CGI 2026) |
| T6 | Date de la loi n° 2024/020 | 23 ou 24/12/2024 | **Confirmé** : « LOI N° 2024/020 DU 23 DÉCEMBRE 2024 » | CGI 2026, livre troisième |
| T7 | Nomination du SG | Arrêté MINDDEVEL sur proposition du maire ; à confirmer pour CU et région | **Confirmé et complété** : région par « décret du Président de la République » ; CU par « arrêté du Président de la République » ; mairie par « arrêté du Ministre chargé des collectivités territoriales, sur proposition du Maire » | Décret n° 2023/422, art. 3 |
| T8 | Nomination du receveur | « MINFI seul » pour CU et communes d'arrondissement (arrêté n° 000409) ; arrêté conjoint ailleurs | **Corrigé** : l'arrêté de 2020 est un « ARRÊTÉ CONJOINT [...] /MINDDEVEL/MINFI ». Textes divergents : CGCTD (CU : arrêté conjoint ; autres communes : arrêté du ministre des CTD) ; RGCP (CU et communes d'arrondissement : ministre des Finances ; autres : arrêté conjoint). Le receveur peut être un agent communal | Arrêté conjoint de 2020 (OCR) ; CGCTD art. 439 ; RGCP art. 5 al. 5-6 |
| T9 | Cumul contrôleur financier / comptable | Repose sur un mémoire ; article à confirmer | **Confirmé** : « Lorsqu'une collectivité territoriale ne dispose pas de contrôleur financier, cette fonction est assurée par le comptable public » | CGCTD art. 439 al. 7 ; RGCP art. 5 al. 6 et art. 115 al. 2 |
| T10 | Taux CNPS | 4,2 + 4,2 % (plafond 750 000 F) ; PF 7 % ; AT 1,75/2,5/5 % — à confirmer | **Confirmé** ; CTD en **groupe A** (AT 1,75 %) ; AT sans plafond, sur les rémunérations « déduction faite des frais professionnels » | Décret n° 2016/072, art. 2, 3, 4, 8 et annexe (CGI 2026) |
| T11 | IRPP | Barème 10/15/25/35 %, abattements 30 % et 500 000 F, exonération ≤ 62 000 F | **Confirmé**, précisé : frais professionnels de 30 % plafonnés à 4 800 000 F/an ; dispense de retenue pour les salaires de « moins de 62 000 F CFA brut par mois » | CGI 2026, art. 29, 34, 69, 81 |
| T12 | CAC | 10 % de l'IRPP | **Confirmé** : « dix pour cent (10 %) du principal de l'impôt sur le revenu des personnes physiques » | CGI 2026, art. C 83 |
| T13 | CFC | 1 % salarié + 1,5 % employeur | **Corrigé** pour une commune : 1 % salarié ; **part patronale nulle** (« sont exonérés de la contribution patronale au Crédit Foncier et au Fonds National de l'Emploi : L'Etat ; les communes ») | Loi n° 77/10 modifiée par la loi n° 90/050, art. 3 al. 3 et art. 6 (CGI 2026) |
| T14 | FNE | 1 % patronal payé par la commune | **Corrigé** : commune **exonérée** | Même texte, art. 3 al. 3 |
| T15 | RAV | 0 F jusqu'à 50 000 F, puis 750 à 13 000 F/mois ; assiette « salaire de base » | **Montants confirmés** ; **assiette corrigée** : « le montant brut des salaires perçus » | Ordonnance n° 89/004, art. 3 (CGI 2026) |
| T16 | TDL | Maintien et barème à vérifier ; 250 F à environ 2 500 F/mois | **Confirmé** : TDL maintenue ; barème annuel 3 000 F (62 000-75 000 F) à 30 000 F (> 500 000 F) sur le « salaire de base mensuel » ; perçue avec l'IRPP | Loi n° 2024/020, art. C 86 et C 87 (CGI 2026) |
| T17 | Délai de reversement | « Avant le 15 du mois suivant (AC) » ; DIPE à confirmer | **Confirmé pour l'IRPP** : « au plus tard le 15 du mois suivant » ; DIPE confirmé. CFC et RAV : « dans les vingt premiers jours du mois » dans leurs textes d'origine | CGI 2026, art. 82-83 ; loi n° 77/10 modifiée art. 7 ; ordonnance n° 89/004 art. 7 |
| T18 | Indemnité de session | Fixée par délibération de l'organe délibérant | **Corrigé** : « dont le montant est fixé par voie réglementaire » ; seules les indemnités de l'exécutif et des commissions sont fixées par délibération approuvée par le ministre | CGCTD art. 125, 134 al. 2, 140 al. 2 |
| T19 | Rémunération des élus | Décret n° 2015/405 incohérent (« maire de ville » en 2015) ; statut après 2019 à confirmer | **Corrigé** : texte en vigueur = **décret n° 2020/528 du 02/12/2020** (existence lue ; contenu à lire). En 2015, 400 000 F visaient le délégué du gouvernement (presse : « maires de ville (anciennement délégués du gouvernement) »). Traitement de base financé par la DGD | Visa du décret DGD 2023 (prc.cm) ; Cameroon Tribune [A-S32] |
| T20 | Devoirs de l'élu | Art. 142 | **Corrigé** : art. 145 al. 2 (« impartialité, objectivité, diligence, dignité, probité, loyalisme et intégrité ») ; art. 142 = liste des obligations | CGCTD art. 142, 145 |
| T21 | Assurance et protection des élus | Art. 128 et 129, source unique | **Confirmé** : la collectivité « peut souscrire une police d'assurance » (art. 128) ; protection (art. 129) | CGCTD art. 128-129 |
| T22 | Approbation tacite à 30 jours | Art. 74 (à confirmer) | **Corrigé** : art. 76 al. 3 ; l'art. 74 traite de la transmission et admet la voie électronique (al. 2) | CGCTD art. 74, 76 |
| T23 | Délais budgétaires | 7 et 15 jours tirés des circulaires | **Confirmé dans la loi** : transmission sous 7 jours ; approbation sous 15 jours, sinon « réputé adopté » | CGCTD art. 425-426 |
| T24 | Recrutement soumis à la tutelle | Contrôle de légalité, 30 jours | **Précisé** : « le recrutement du personnel » est soumis à **approbation préalable** du représentant de l'État ; recrutements autorisés par délibération ; à partir de la 7e catégorie, approbation du ministre | CGCTD art. 76 al. 1 ; arrêté 00136, art. 5 |
| T25 | Compte administratif | 31/03 N+1, art. 441 cité par l'instruction de 2023 | **Corrigé** : adopté au plus tard le 31 mars, approuvé au plus tard le 30 avril | CGCTD art. 468 al. 1 |
| T26 | Dépôt du compte de gestion | 31/05 ou fin août, aucun texte | **Confirmé : 31 mai** N+1 ; amende par mois de retard | RGCP art. 26 ; loi n° 2003/005, art. 54 |
| T27 | Juge des comptes | Chambre des comptes (loi 2003/005) | **Confirmé et complété** : tribunaux régionaux des comptes compétents pour les CTD ; la Chambre exerce leurs attributions « en attendant » leur mise en place | Loi n° 2003/005, art. 2 ; loi n° 2006/017, art. 9 et 67 |
| T28 | CONSUPE et CDBF | Textes non relus | **Confirmé (CONSUPE)** : décret n° 2013/287 ; vérification des CTD ; préside le CDBF. CDBF : texte particulier **non lu** | Décret n° 2013/287, art. 1-3 ; décret n° 2013/159, art. 1 et 15 |
| T29 | CONAC | Décret n° 2006/088 à confirmer | **Confirmé** : « organisme public indépendant chargé de contribuer à la lutte contre la corruption » ; saisine par toute personne | Décret n° 2006/088, art. 2-3 (PSSFP) |
| T30 | CONAFIL | Décret 2020/6635/PM, jour à confirmer ; création par le CGCTD à confirmer | **Confirmé** : décret du 21/12/2020 ; « Il est créé un Comité National des Finances Locales » | Décret n° 2020/6635/PM ; CGCTD art. 90 |
| T31 | Accès aux documents, budget participatif | Articles à confirmer (art. 40-41 ?) | **Confirmé** : art. 40 al. 2 (accès), al. 3 (publication sur le site électronique) ; art. 386 al. 4 (budget participatif) | CGCTD art. 40, 386 |
| T32 | Publicité des séances | Art. 173 ; délai d'affichage à confirmer | **Corrigé** : séances publiques (art. 178) ; compte rendu affiché sous 8 jours (art. 180) | CGCTD art. 178, 180 |
| T33 | Suspension et révocation | Articles à confirmer | **Confirmé** : suspension du conseil ≤ 2 mois (art. 186) ; dissolution par décret (art. 187) ; suspension du maire ≤ 3 mois et révocation par décret (art. 225) | CGCTD art. 186, 187, 225 |

### 9.3 Toujours à confirmer

1. Existence d'un décret signé portant statut de la fonction publique locale (CGCTD art. 22 al. 3).
2. Contenu du décret n° 2020/528 du 02/12/2020 : montants des rémunérations, indemnités de fonction, de représentation et de session ; fourchette « 100 000 à 600 000 F ».
3. Numéro du décret de septembre 2015 (2015/405 ?) et son abrogation par le décret n° 2020/528.
4. Montant du SMIG en vigueur (décret n° 2024/0168/PM cité par la presse ; annonce du 01/05/2026).
5. Révision éventuelle des taux CNPS après 2016 (taux « révisables tous les deux (2) ans ») ; délais de déclaration CNPS.
6. Circuit réel de reversement du CFC et de la RAV (DIPE au 15 ou 20 premiers jours).
7. Texte du CDBF (décret n° 2008/028 ?) et loi n° 74/18 modifiée ; seuil du Tribunal criminel spécial.
8. Effet de la loi constitutionnelle n° 2026/002 du 14/04/2026 sur le juge des comptes ; installation des tribunaux régionaux des comptes.
9. Divergence CGCTD / RGCP sur l'autorité de nomination des receveurs ; texte réglementaire d'application de l'art. 76 al. 1 (recrutement).
10. Lois n° 2006/003 (déclaration des biens) et n° 2018/011 (Code de transparence) ; loi n° 2006/016 (Cour suprême) ; date du décret n° 2000/287 (12 ou 17/10/2000).
