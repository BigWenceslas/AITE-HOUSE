# Volet D — Services aux usagers, urbanisme, domaine, marchés, courrier et archives

*Dossier de recherche pour la digitalisation d'une mairie camerounaise avec Odoo 18. Rédigé le 14/12/2026.*

> **Limites de méthode, à lire en premier.**
> 1. Le réseau de cette session **bloque** les hôtes des sources primaires : `faolex.fao.org`,
>    `minhdu.gov.cm`, `minddevel.gov.cm`, `pridesoft.armp.cm`, `minfi.gov.cm`,
>    `douala.eregulations.org`, `bibliotheque.pssfp.net`. Aucun PDF de loi ou de décret n'a pu
>    être téléchargé ni lu en entier. Toute la recherche repose sur un moteur de recherche
>    approfondi, qui cite souvent **mot pour mot** des articles (art. 7, 41, 42 et 45 du décret
>    n° 2008/0739/PM, art. 101, 102, 114 et 121 de la loi n° 2004/003, par exemple).
> 2. **Aucun fait n'est donc classé « texte lu ».** Un fait dont l'extrait reprend littéralement le
>    texte officiel est classé « source secondaire » avec la mention *(citation du texte)*. Tout
>    chiffre, délai, tarif ou numéro d'article sans confirmation est classé « à confirmer ».
> 3. Le **quota de recherches web** de ce tour a été épuisé en cours de travail (limite partagée
>    entre tous les agents). Quatre recherches prévues n'ont pas pu être faites : seuils de
>    passation des marchés des communes, décret n° 2008/0740/PM sur les sanctions d'urbanisme,
>    gestion des gares routières et abattoirs, circuit d'avis technique MINHDU. Ces points sont
>    marqués « à confirmer » ou figurent dans les **lacunes** (§ 5.4 et § 6).
> 4. Avant toute utilisation contractuelle, il faut relire les PDF officiels : loi n° 2004/003,
>    décret n° 2008/0739/PM, CGCTD, décret n° 2018/366, loi n° 2024/001 sur les archives, loi
>    n° 2024/020. Les adresses figurent dans les sources (§ 7).
>
> **Contre-vérification du 14/12/2026.** Ce dossier a été relu et corrigé sur place ; les
> corrections sont signalées par « *[CV]* » et le tableau des verdicts figure en fin de fichier
> (§ 8). La contre-vérification **n'a pu lire aucun texte primaire** : le proxy de la session
> refuse `faolex.fao.org`, `minhdu.gov.cm`, `impots.cm`, `prc.cm`, `juriafrica.com`,
> `minddevel.gov.cm`, `armp.cm`, `conac.cm`, `archivesnationales.cm`, `dgb.cm`, `edea.cm`,
> `limbe.cm`, `cameroon-tribune.cm`, `ecomatin.net`, `investiraucameroun.com`, etc., et le quota
> de recherches web de la session (200, partagé entre tous les agents) était épuisé dès la
> première requête. Elle repose sur la **cohérence interne** et le **recoupement avec les volets
> A, B, C, E et F** — qui reprennent parfois les mêmes sources que ce volet : un recoupement ne
> vaut donc pas « texte lu », et **aucun verdict « confirmé » n'est prononcé**.

---

## 1. Synthèse

1. **Urbanisme : la mairie délivre les actes, l'État fixe les règles.** La loi n° 2004/003 du 21/04/2004 régissant l'urbanisme et le décret n° 2008/0739/PM du 23/04/2008 sur l'utilisation du sol et la construction encadrent cinq actes délivrés par le **maire** : certificat d'urbanisme, permis d'implanter, permis de construire, permis de démolir, certificat de conformité. Le CGCTD (loi n° 2019/024) range ces actes parmi les **compétences transférées** aux communes [S1][S5][S36]. *[CV]* Article probable : **art. 158** (planification, aménagement, urbanisme, habitat), et non 156 (action économique) d'après le découpage du volet A — **à confirmer**.
2. **Délais réglementaires, souvent avec accord tacite** : certificat d'urbanisme 15 jours ; permis d'implanter 15 jours (réputé acquis) ; permis de construire 45 jours (réputé acquis) ; permis de démolir 45 jours (réputé acquis) ; certificat de conformité 45 jours après la déclaration d'achèvement. Ces délais sont **mesurables**, et un logiciel peut les compter [S5][S9][S11][S7].
3. **Écart massif entre le texte et la pratique** : selon la Communauté urbaine de Douala, environ **10 %** seulement des constructions ont un permis. Des praticiens annoncent 3 à 12 mois de délai réel au lieu de 45 jours. La presse relève de la corruption « au comptoir » [S21][S19][S20].
4. **Douala montre la voie** : guichet unique des actes d'urbanisme, puis dépôt et **suivi en ligne** annoncés à partir de juillet 2025 (logiciel OCI Urbanisme). Objectifs affichés : moins de 14 jours pour un certificat d'urbanisme, moins de 30 jours pour un permis [S29][S30][S31][S34].
5. **Démarches courantes à la mairie** : copies certifiées conformes, légalisations de signature, certificats de domicile ou de résidence, certificats de vie (pensionnés CNPS), copies d'actes d'état civil. Les tarifs reposent sur des **timbres fiscaux et communaux**. Ils varient d'une commune à l'autre et donnent lieu à des surfacturations [S43][S45][S48][S55].
6. **Manifestations publiques** : la déclaration préalable se fait au **sous-préfet**, pas au maire (loi n° 90/055 du 19/12/1990). La mairie n'intervient que pour l'occupation du domaine public communal (procédure non documentée) [S56][S58].
7. **Domaine et équipements marchands** : marchés, boutiques, cimetières et voies d'intérêt local relèvent du domaine communal. La loi n° 2024/020 maintient les **loyers des espaces aménagés des marchés**. Leur collecte reste communale « à titre transitoire » (arrêté de mai 2026). Un contrat de location est obligatoire et la sous-location interdite (décret n° 2002/2175/PM, ancien) [S41][S95][S97][S98]. *[CV]* Ce décret appliquait l'ancienne fiscalité communale, remplacée deux fois depuis (loi 2009/019, puis loi 2024/020) : sa validité est **à confirmer** ; le contrat écrit reste une bonne pratique, pas une obligation démontrée.
8. **Hygiène, salubrité et police** : le maire exerce la police municipale (CGCTD). Le **décret n° 2022/354 du 09/08/2022** fixe les modalités : agents non armés, constat par **procès-verbal**, sous l'autorité du maire. Le barème des amendes n'a pas été retrouvé [S100][S101][S102].
9. **Commande publique** : Code des marchés publics (décret n° 2018/366 du 20/06/2018). Commission interne de passation auprès de la commune, sinon commission départementale auprès du préfet, à partir de 5 M FCFA. La passation est **exclusivement électronique sur COLEPS** pour les CTD dès 2025 (arrêté n° 333/A/MINMAP/CAB du 27/12/2024, selon la presse) [S75][S78][S80][S84][S85].
10. **Courrier et archives** : l'organigramme-type (arrêté n° 00136 du 24/08/2009) place un « Bureau d'ordre et du courrier » sous le secrétaire général (*[CV]* le volet A range le courrier dans le service des affaires générales : rattachement exact **à confirmer** sur l'annexe). La **loi n° 2024/001 du 24/07/2024 régissant les archives** remplace la loi n° 2000/010 : archives publiques inaliénables et imprescriptibles, 18 mois pour se conformer. Le BUNEC estime qu'environ la moitié des souches d'actes d'état civil est inexploitable [S60][S61][S67][S71].

---

## 2. Cadre juridique

| # | Texte (numéro, date) | Objet | Statut | URL | Niveau |
|---|---|---|---|---|---|
| J1 | **Loi n° 2004/003 du 21/04/2004** régissant l'urbanisme au Cameroun | Documents d'urbanisme, certificat d'urbanisme (art. 101-102), permis d'implanter, permis de construire, permis de démolir (art. 114 et suivants, numérotation variable), certificat de conformité (art. 121-123), sanctions | **En vigueur** (aucune abrogation trouvée) | FAOLEX [S1] ; MINHDU [S2] ; eRegulations [S3] ; Bascheo [S4] | source secondaire (citations du texte) |
| J2 | **Décret n° 2008/0739/PM du 23/04/2008** fixant les règles d'utilisation du sol et de la construction | Procédures et délais : certificat d'urbanisme (art. 5-7), permis de construire (art. 28 et suivants), permis de démolir (art. 41-42), certificat de conformité (art. 45) | **En vigueur**, modifié par le décret n° 2013/0042/PM (art. 33, affichage). Une copie en ligne porte le numéro **2008/0736/PM** : numéro exact **à confirmer** au JO | PSSFP [S5] ; FAOLEX [S6][S7] ; Camerlex [S8] | source secondaire |
| J3 | Décret n° 2013/0042/PM (date à confirmer) | Modifie l'art. 33 du décret 2008/0739 (affichage du permis sur le chantier) | En vigueur (à confirmer) | Résultats de recherche (extraits) | à confirmer |
| J4 | Décret n° 2008/0740/PM du 23/04/2008 | Régime des sanctions aux infractions aux règles d'urbanisme | Cité par une source ; contenu **non lu** | Limbé / Édéa [S11][S12] | à confirmer |
| J5 | **Loi n° 2019/024 du 24/12/2019** — CGCTD | Compétences transférées aux communes : « délivrance des certificats d'urbanisme, des autorisations de lotir, des permis d'implanter, des permis de construire et de démolir » ; domaine public et privé des CTD (art. 57) ; police municipale (art. 118 et suivants dans une version, numérotation à confirmer ; *[CV]* le volet A situe les pouvoirs du maire aux art. 206 et suivants : « art. 118 » et « art. 124 » pourraient venir d'un texte abrogé, **à confirmer**) | **En vigueur**. Abroge les lois n° 2004/017, 2004/018 et 2004/019 (voir volet A) | MINDDEVEL [S36][S37] ; pS-Eau [S38] ; Limbé [S39] | source secondaire ; n° d'article de la liste urbanisme **à confirmer** — *[CV]* pas l'art. 156 (action économique, volet A § 3.7) mais probablement l'**art. 158** (planification, aménagement, urbanisme, habitat) |
| J6 | Loi n° 2004/018 du 22/07/2004 (règles applicables aux communes) | Ancien régime communal | **Abrogée** par J5 | droitcamerounais [—] | source secondaire |
| J7 | Loi n° 74-23 du 05/12/1974 (organisation communale) | Domaine public et privé communal (art. 79-80) | **Abrogée** (remplacée successivement par les lois de 2004 puis le CGCTD) | CVUC [S42] | source secondaire |
| J8 | **Loi n° 2024/020 du 23/12/2024** portant fiscalité locale (*[CV]* date **à confirmer** au JO : 23/12 selon LEGECAM et le nom du PDF de la DGI, 24/12 dans l'URL JuriAfrica — même doute aux volets A et B) | Impôts, taxes et **redevances** des CTD ; loyers des espaces aménagés des marchés (art. C 102 : « liquidés et collectés par les services fiscaux de l'État ») ; droits sur permis de construire ou d'implanter (1 % de la valeur de la construction — *[CV]* le volet B ne retrouve ce taux que dans l'ancien CGI 2023 : maintien sous la loi 2024/020 **à confirmer**) ; droits d'occupation des parkings et des quais | **En vigueur** depuis le 01/01/2025 ; abroge la loi n° 2009/019 (art. C 151 selon le volet A) | DGI [S95] ; Juriafrica [S96] | source secondaire |
| J9 | Arrêté conjoint de **mai 2026** (n° 0043 du 15/05/2026 selon le volet A) | Modalités transitoires : les communes continuent de percevoir certaines redevances (dont les loyers de marchés) | En vigueur | 237online [S97] | source secondaire |
| J10 | Loi n° 2009/019 du 15/12/2009 (fiscalité locale) | Droits de place sur les marchés : 100 à 500 F par jour et par vendeur occasionnel, fixés par délibération | **Abrogée** par J8 | OpenCamer [S99] | source secondaire |
| J11 | Décret n° 2002/2175/PM du 20/12/2002 | Taux maxima et recouvrement des taxes communales indirectes ; contrat de location obligatoire pour les boutiques, sous-location interdite | **Probablement caduc** après J10 puis J8 (à confirmer) | jimcontent [S98] | à confirmer |
| J12 | **Décret n° 2022/354 du 09/08/2022** fixant les modalités d'exercice de la police municipale | Police municipale sous l'autorité du maire ; agents sans arme ; constat des contraventions par procès-verbal ; 36 articles en 7 chapitres | **En vigueur** | PRC [S100] ; LEGECAM [S101] ; presse [S102][S103] | source secondaire |
| J13 | Décret n° 77/91 du 25/03/1977 | Ancien texte sur les pouvoirs de police (hygiène et salubrité) | Ancien ; statut **à confirmer**. *[CV]* Le volet B le classe parmi les textes **obsolètes à ne plus citer comme base** (ancien régime communal de 1974) | CVUC [S106] | à confirmer |
| J14 | **Loi n° 90/055 du 19/12/1990** fixant le régime des réunions et des manifestations publiques | Déclaration préalable au **sous-préfet** ou au chef de district (art. 4 et 6) ; interdiction possible pour trouble à l'ordre public | **En vigueur** (modifications éventuelles **à confirmer**) | OpenCamer [S56] ; Juriafrica [S57] ; Cameroon Tribune [S58][S59] | source secondaire ; délai **à confirmer**. *[CV]* Hypothèse à vérifier : les deux chiffres ne se contredisent pas, la loi distinguant les **réunions publiques** (3 jours francs) et les **manifestations sur la voie publique** (7 jours francs) |
| J15 | **Décret n° 2018/366 du 20/06/2018** portant Code des marchés publics | Passation, exécution et contrôle ; le maire est maître d'ouvrage ; commissions internes, départementales et régionales ; seuil de 5 M FCFA pour l'intervention des commissions | **En vigueur** (modifications ultérieures **à confirmer**) | ARMP [S75] ; MINFI [S76] ; analyses [S77][S78] | source secondaire |
| J16 | Décret n° 2018/355 du 12/06/2018 | Marchés des **entreprises publiques** | Ne vise pas les communes | Camerlex [S119] | source secondaire |
| J17 | Décret de **janvier 2018** fixant les conditions et modalités de la passation électronique (n° 2018/0002/PM du 05/01/2018 selon une source) | Base de COLEPS | En vigueur ; numéro **à confirmer** | SPM [S82] ; LEGECAM [S83] | à confirmer |
| J18 | **Arrêté n° 333/A/MINMAP/CAB du 27/12/2024** | Calendrier de la passation **exclusivement électronique** sur COLEPS : CTD dès 2025, sous-préfectures, établissements publics et projets en 2026, tous les maîtres d'ouvrage en 2027 | En vigueur ; détail des phases **divergent** selon les sources | Investir au Cameroun [S84] ; La Base Lextenso [S85] | source secondaire |
| J19 | Circulaire n° 000002 du 19/02/2026 (MINMAP) | « Tolérance zéro » : traitement obligatoire sur COLEPS ; une préqualification hors COLEPS est nulle | En vigueur (à confirmer) | 4mlegaltax [S86] | à confirmer |
| J20 | **Loi n° 2024/001 du 24/07/2024** régissant les archives au Cameroun | 6 chapitres, 58 articles ; archives publiques « inaliénables, insaisissables, intangibles et imprescriptibles » ; délais de communication (30 ans pour les dossiers électoraux, art. 21) ; 18 mois de mise en conformité | **En vigueur** ; abroge la loi n° 2000/010 selon la DGB (article d'abrogation **non lu**) | Juriafrica [S60] ; DGB [S61] ; Itamba [S62] ; Archives nationales [S63] | source secondaire |
| J21 | Loi n° 2000/010 du 19/12/2000 régissant les archives | Archives des CTD = archives publiques ; destruction d'archives classées interdite | **Abrogée** par J20 (à confirmer) | Camerlex [S64] ; MINFI [S65] ; Juriafrica [S125] | source secondaire |
| J22 | Décret n° 2001/958/PM du 01/11/2001 | Application de la loi 2000/010 : un document d'archives ne perd pas sa valeur probante du seul fait de son support électronique | Statut après J20 **à confirmer** | Résultats de recherche [S64] | à confirmer |
| J23 | **Arrêté n° 00136/A/MINATD/DCTD du 24/08/2009** | Tableaux-types des emplois communaux et organigrammes-types : « Bureau d'ordre et du courrier » rattaché au secrétaire général ; regroupement possible des structures (art. 3) | Toujours cité ; aucun remplaçant trouvé | CVUC [S71] ; PSSFP [S72] | source secondaire |
| J24 | Loi n° 2024/016 du 23/12/2024 (état civil) | Régime de l'état civil (voir le volet état civil) | En vigueur | voir volet A | source secondaire |
| J25 | Lois n° 2010/012 (cybersécurité) et n° 2010/021 (commerce électronique) | Valeur de la signature et des échanges électroniques | Numéros et portée **à confirmer** (voir volet A) | — | à confirmer |
| J26 | *[CV]* **Loi n° 2024/017 du 23/12/2024** relative à la protection des données à caractère personnel | Autorisation préalable de certains traitements, droits des personnes, Autorité de protection | Applicable depuis le **23/06/2026** selon le volet F (moratoire de 18 mois) ; décrets d'application **à confirmer** | voir volet F (L4) | source secondaire (volet F) |

**Textes cherchés et non retrouvés** : le texte national sur la **légalisation des signatures et la certification des copies** (une source cite le décret n° 2008/377 sur les attributions des chefs de circonscriptions administratives) ; le texte sur les **cimetières** et les concessions funéraires ; le barème des **amendes** d'hygiène ; un texte national sur le **certificat de domicile** ou le **certificat de vie**.

---

## 3. Fonctionnement détaillé (processus)

### 3.1 Acteurs

| Acteur | Rôle dans le volet D | Source |
|---|---|---|
| **Maire** (ou maire de ville en communauté urbaine) | Délivre les actes d'urbanisme ; police municipale ; maître d'ouvrage des marchés ; signe les certifications et légalisations (ou ses adjoints) ; gestionnaire du domaine communal | [S1][S5][S36][S75][S100] |
| **Secrétaire général** | Pilote l'administration ; le Bureau d'ordre et du courrier lui est rattaché ; impute le courrier | [S71] ; volet A |
| **Service technique / urbanisme** de la commune | Instruit les dossiers d'urbanisme, fait les visites de terrain, prépare les actes | [S15][S123] |
| **Services locaux de l'urbanisme de l'État** (délégation MINHDU) | **Avis technique** préalable au certificat d'urbanisme (art. 102 de la loi 2004/003) | [S1] |
| **Conservation foncière** (État, MINDCAF) | Délivre le **certificat de propriété**, pièce du dossier de permis | [S16] |
| **Receveur municipal** et régisseurs | Encaissent droits, loyers et redevances ; délivrent les quittances | [S97] ; volet B |
| **Services fiscaux de l'État** (DGI, CFLP) | Liquident et collectent une partie des recettes locales depuis la loi 2024/020 | [S95][S97] |
| **Police municipale** | Constate les contraventions (hygiène, occupation de la voie publique, constructions) par procès-verbal | [S100][S101] |
| **Commission interne de passation des marchés** (ou commission départementale auprès du préfet) | Ouvre et évalue les offres, propose l'attribution | [S78][S79][S80] |
| **MINMAP / ARMP** | Contrôle externe, régulation, recours, plateforme COLEPS | [S84][S91] |
| **Sous-préfet** | Reçoit les déclarations de manifestation ; légalise des signatures (compétence partagée ou exclusive selon les sources) | [S56][S51] |
| **Préfet** | Tutelle ; commission départementale de passation des marchés | [S78] ; volet A |
| **Archives nationales** | Reçoivent le versement des archives historiques | [S64][S63] |
| **BUNEC** | Numérisation et sécurisation des registres d'état civil | [S67][S110] |

### 3.2 Certificat d'urbanisme

*Définition* : « Le Certificat d'Urbanisme est un document d'information sur les règles d'urbanisme et les servitudes administratives auxquelles est assujetti un terrain » (loi 2004/003, art. 101) [S1] *(citation du texte)*. Il est exigé pour toute transaction immobilière et joint à toute demande d'utilisation du sol (source secondaire).

| Étape | Qui | Document | Délai / coût | Source |
|---|---|---|---|---|
| 1. Dépôt | Demandeur | Demande sur **formulaire timbré** : identité du demandeur et du propriétaire, adresse, superficie, références du titre foncier, nature du projet ; **plan de situation** (art. 5). Les communes ajoutent un plan de masse au 1/500 et des photos du terrain (Édéa) | Timbre fiscal 1 000 F (Douala, eRegulations) | [S5][S10][S14] |
| 2. Récépissé et enregistrement | Service urbanisme | Récépissé de dépôt | — | [S15] |
| 3. Visite de terrain | Service technique | Rapport de visite | 5 à 10 jours après le dépôt (Douala, page ancienne) | [S15] |
| 4. Avis technique | Services locaux de l'urbanisme (État) | Avis | « après avis technique des services locaux de l'urbanisme » (art. 102) | [S1] |
| 5. Paiement | Demandeur → régie ou receveur | Quittance | **15 000 F** de frais à Douala (total estimé 16 200 F, eRegulations, à actualiser) | [S14] |
| 6. Délivrance | **Maire**, si la commune a un document de planification | Certificat | « délivré par le Maire dans un délai de quinze (15) jours à compter de la date de dépôt du dossier » (décret 2008/0739, art. 7) | [S5][S9] *(citation du texte)* |
| 7. Validité | — | — | « six (6) mois et un (1) an maximum », prorogeable une fois de 6 mois (formulation ambiguë, **à confirmer**) | [S9][S10] |

### 3.3 Permis d'implanter

*Objet* : constructions **non éligibles au permis de construire** (critères exacts **à confirmer** dans le décret 2008/0739). *[CV]* L'ancienne formulation « constructions légères, sans fondation lourde » est retirée : elle contredit l'article cité au § 3.4, selon lequel le permis de construire est exigé « même si [la construction] ne comporte pas de fondation ». Le critère d'éligibilité n'est donc pas l'absence de fondation (zone, nature ou taille de l'ouvrage : à vérifier). « Quiconque désire entreprendre une construction non éligible au permis de construire […] doit au préalable obtenir un permis d'implanter délivré par le Maire » (loi 2004/003, formulation rapportée) [S11][S12].

1. Dépôt en **deux exemplaires** contre récépissé : demande timbrée sur formulaire, certificat d'urbanisme, croquis du projet, devis descriptif et estimatif sommaire, photos du site (Édéa).
2. **Affichage** de l'avis de demande en mairie par le maire dans les **5 jours** du dépôt.
3. Instruction par le service technique.
4. Décision : permis « réputé acquis » au bout de **15 jours** sans notification.
5. Validité : périmé si les travaux ne sont pas réalisés dans **1 an**.
Droits : 1 % de la valeur de la construction (loi 2024/020, source secondaire ; *[CV]* taux de l'ancien CGI selon le volet B, maintien **à confirmer**).
Niveau : source secondaire (guides communaux de Limbé et d'Édéa) [S11][S12].

### 3.4 Permis de construire (« permis de bâtir »)

*Définition* : « acte administratif qui autorise une construction après vérification de sa conformité avec les règles de l'art et les règles d'urbanisme en vigueur ». « Quiconque désire entreprendre une construction, même si celle-ci ne comporte pas de fondation, doit, au préalable, obtenir un Permis de Construire délivré par le Maire de la Commune concernée » (loi 2004/003) [S1][S3] *(citation du texte)*.

| Étape | Qui | Document | Délai / coût | Source |
|---|---|---|---|---|
| 0. Préalables | Demandeur, géomètre, conservation foncière, commune | **Plan de masse et de situation** (10 étapes, environ 37 250 F à Douala) ; **certificat de propriété** (8 étapes, environ 4 000 F) ; **certificat d'urbanisme** | Plusieurs semaines | [S14][S16] |
| 1. Dépôt | Demandeur | Demande timbrée ; certificat d'urbanisme ; certificat de propriété ; plan de masse timbré ; **devis estimatif** ; plans d'architecte. À Douala : certificat d'accessibilité en plus (praticien) | Timbre 1 000 F | [S14][S18] |
| 1 bis. Condition foncière | — | Le permis n'est délivré que si le terrain est **titré** (eRegulations Douala) | — | [S14] (à confirmer dans le décret) |
| 2. Récépissé | Département construction / service urbanisme | Récépissé | — | [S18] |
| 3. Instruction | Service technique, commission technique (art. 39 du décret évoque une commission « sur convocation de son président ») | Rapport d'instruction, avis | Attente de 15 à 30 jours (Douala) | [S7][S15] |
| 4. Paiement des droits | Demandeur → receveur | Quittance | **1 % de la valeur de la construction** (loi 2024/020 ; *[CV]* **à confirmer** : le volet B ne trouve ce taux que dans l'ancien CGI) | [S96][S14] |
| 5. Décision | **Maire** | Arrêté de permis ou refus motivé | « Le délai d'instruction […] est fixé à quarante cinq (45) jours à compter de la date de dépôt du dossier » ; « réputé acquis à l'issue du délai de quarante cinq (45) jours, si aucune décision de rejet n'a été notifiée » | [S5][S8][S13] *(citation du texte)* |
| 6. Affichage | Bénéficiaire | Panneau de chantier (art. 33 modifié par le décret 2013/0042/PM) | Pendant les travaux | [S8] |
| 7. Péremption | — | — | « périmé si la construction n'est pas entreprise dans un délai de deux (2) ans » ; également si les travaux sont interrompus plus d'un an | [S1][S13] |

### 3.5 Permis de démolir

« Le permis de démolir est un acte administratif qui autorise la destruction partielle ou totale d'un immeuble bâti » (loi 2004/003, art. 114 selon une version ; numérotation variable). Les démolitions prévues aux art. 125-126 (démolitions administratives) n'y sont pas soumises. Le décret 2008/0739 fixe l'instruction à **45 jours**, avec permis réputé acquis (art. 41), et une péremption à **1 an** si la démolition n'a pas commencé (art. 42) [S1][S4][S7] (source secondaire).

### 3.6 Certificat de conformité

« Le certificat de conformité est l'acte par lequel le maire constate la conformité de l'ouvrage » aux documents du permis de construire ou d'implanter (loi 2004/003, art. 121). Des plans de récolement peuvent être exigés (art. 122) [S1][S4]. Procédure (décret 2008/0739, art. 45) : le propriétaire **déclare l'achèvement dans les 30 jours** de la fin des travaux, puis le maire délivre le certificat **dans les 45 jours** du dépôt de la déclaration [S7] (source secondaire). Visite de récolement : modalités **à confirmer**.

### 3.7 Contrôle des constructions et sanctions

* Constat : police municipale ou agents assermentés, par procès-verbal (décret 2022/354) [S100].
* Sanctions : décret n° 2008/0740/PM (**non lu**, à confirmer) ; démolitions administratives (art. 125-126 de la loi 2004/003) [S4].
* Pratique à Douala : démolitions pour défaut de permis à partir de février 2023, contestées par les riverains ; une centaine d'immeubles menacés ; suspension d'un processus de contrôle par le maire de la ville [S23][S24][S35][S117].

### 3.8 Démarches courantes à la mairie

| Démarche | Pièces | Coût observé | Qui signe | Niveau |
|---|---|---|---|---|
| **Copie certifiée conforme** | Original + photocopie | 200 à 500 F par document (guide) ; pour un acte de naissance, timbre fiscal 1 000 à 1 500 F + timbre communal 200 à 500 F selon la commune | Maire ou adjoint (ou sous-préfet) | source secondaire [S43][S44][S46][S47] |
| **Légalisation de signature** | Document signé **en présence de l'agent**, pièce d'identité | 500 à 1 000 F (à la sous-préfecture) ; certaines pages parlent de légalisation gratuite (à propos de la CNI) | Compétence **contestée** : maire ou adjoint selon un guide, sous-préfet seul selon une autre source (décret n° 2008/377) | à confirmer [S43][S51][S122] |
| **Certificat de domicile** | Photocopie de la CNI ; justificatif de domicile (facture d'eau, d'électricité ou de téléphone, ou bail) ; plan de localisation | Douala : timbre fiscal **1 500 F** + timbre communal **500 F** ; Yaoundé : 1 000 F + 200 F | Officier d'état civil / maire | source secondaire [S48][S46][S49]. *[CV]* Les deux sources ne sont pas de la même date (fiche eRegulations Yaoundé ancienne, page CUD non datée) : l'écart peut venir d'un **tarif périmé** plutôt que d'une différence entre communes. La page S48 est celle de la **communauté urbaine** ; à Douala, la délivrance relève en principe des **communes d'arrondissement** (à confirmer). Montants **à confirmer** auprès du client |
| **Certificat de résidence** | Distinct du certificat de domicile ; exigé pour le mariage ; pour les étrangers, délivré par « le commissariat d'arrondissement, la mairie ou la sous-préfecture » | Non trouvé | Mairie (concurrence avec d'autres autorités) | source secondaire [S50] |
| **Certificat de vie (pensionnés CNPS)** | Formulaire CNPS à faire **légaliser par la mairie** de résidence ; numéro de pension ; campagne annuelle **du 1er octobre au 31 décembre** | Non trouvé | Maire. La CNPS accepte une attestation sur l'honneur si la mairie refuse. Depuis 2026, l'appli CNPS permet la preuve de vie à distance | source secondaire (pratique 2018) [S53][S54][S55] |
| **Manifestation publique** | Déclaration signée par les organisateurs | Gratuit | **Sous-préfet** (récépissé), pas le maire ; occupation de la voie publique : autorisation municipale (procédure non trouvée) | source secondaire [S56][S58] |
| **Copies d'actes d'état civil** | Voir le volet état civil | — | Officier d'état civil | — |

### 3.9 Domaine et patrimoine communal

* **Composition** : « les domaines public et privé » d'une CTD « sont constitués de biens meubles et immeubles acquis à titre onéreux ou gratuit » (CGCTD, art. 57) [S37] (source secondaire). Le domaine public communal comprend notamment rues, places, **marchés**, **cimetières** et voies d'intérêt local [S41]. Il est **inaliénable et imprescriptible** (principe de 1974, à vérifier dans le CGCTD) [S42].
* **Marchés et boutiques** : un **contrat de location** est obligatoire, la sous-location formellement interdite (décret 2002/2175, ancien) [S98]. Loyers : « identiques pour tous les marchands », seule la **superficie** les différencie (loi 2024/020, d'après la presse) [S97]. Collecte : services fiscaux de l'État selon l'art. C 102, mais la commune continue de percevoir « selon les canaux habituels » en attendant la digitalisation (arrêté de mai 2026) [S95][S97].
* **Droits de place** : 100 à 500 F par jour et par vendeur sous la loi 2009/019 (**abrogée**). Leur régime sous la loi 2024/020 est **à confirmer** [S99].
* **Gares routières, abattoirs, fourrière, parkings, quais** : redevances maintenues (droits d'abattage, de fourrière, d'occupation des parkings et des quais) [S96] ; volet B. Mode de gestion (régie ou délégation) **non documenté**.
* **Cimetières** : aucune source camerounaise trouvée (tarifs, concessions, autorisation d'inhumer). **À collecter auprès de la mairie.**
* **Processus type « location d'une boutique »** (reconstitué, à valider avec la mairie) : (1) demande du commerçant → (2) vérification de la disponibilité par le service des marchés → (3) attribution par le maire (délibération pour les tarifs) → (4) contrat de bail signé → (5) émission mensuelle de l'avis de loyer → (6) paiement à la régie, quittance → (7) relance et recouvrement des impayés → (8) résiliation ou expulsion.

### 3.10 Hygiène et salubrité

* La police municipale vise « le bon ordre, la sûreté, la tranquillité, la sécurité et la salubrité publics » (CGCTD, d'après une version consolidée) [S105].
* Les maires « peuvent nommer des agents assermentés, chargés, sous le contrôle du service d'hygiène, de fonctions relatives à la police sanitaire de la commune » (texte rapporté, référence exacte **à confirmer**).
* Le représentant de l'État peut se **substituer** au maire défaillant (art. 124 dans une version) [S105]. *[CV]* La page S105 ne dit pas sur quel texte elle s'appuie ; ce numéro pourrait venir de la loi n° 2004/018 (abrogée) : **à confirmer** dans le CGCTD.
* Décret 2022/354 : les agents « constatent sur procès-verbal et sous l'autorité directe du maire, les contraventions relevant de la compétence de celui-ci ». Ils « ne peuvent faire usage de la force » sauf légitime défense [S100][S103].
* La **taxe d'hygiène et de salubrité** est intégrée à l'**impôt général synthétique** collecté par la DGI (loi 2024/020, volet B ; *[CV]* périmètre exact de l'IGS **à confirmer**, volet B).
* Processus type : (1) arrêté municipal → (2) tournée de contrôle (établissements, marchés, débits de boissons) → (3) procès-verbal → (4) mise en demeure → (5) amende ou fermeture (barème **à confirmer**) → (6) encaissement → (7) contentieux.

### 3.11 Commande publique de la commune

| Étape | Acteur | Document | Source / niveau |
|---|---|---|---|
| 1. Programmation | Maire (maître d'ouvrage), services | Plan de passation des marchés (PPM), aligné sur le budget | [S80] source secondaire |
| 2. Publication | Maître d'ouvrage | Avis d'appel d'offres **sur COLEPS** (obligatoire pour les CTD dès 2025 selon l'arrêté 333 du 27/12/2024) | [S84][S85] source secondaire |
| 3. Ouverture et évaluation | **Commission interne de passation** de la commune ; à défaut, **commission départementale** auprès du préfet, avec un représentant de la commune ayant voix délibérative | PV d'ouverture, rapport d'analyse | [S78][S79] source secondaire |
| 4. Seuil | — | Commissions saisies pour les marchés **≥ 5 M FCFA** ; en dessous, bons de commande ou lettres-commandes (règles **à confirmer**) | [S78][S80] |
| 5. Attribution et signature | Maire | Décision d'attribution, marché | [S75] |
| 6. Exécution | Maître d'œuvre, ingénieur du marché | Ordres de service, décomptes, réception | à confirmer |
| 7. Recours et régulation | ARMP | Recours, audits, sanctions | [S91][S92][S93] |

Chiffres : 1 173 marchés attribués via COLEPS en 2025 contre 365 en 2024 (MINMAP, d'après la presse) [S89]. En 2021, 104 contrats seulement avaient été attribués sur la plateforme pour 7 800 marchés programmés [S87].

### 3.12 Courrier, parapheur et archives

* **Organisation** : l'organigramme-type place un « Bureau d'ordre et du courrier » directement sous le secrétaire général [S71] (*[CV]* le volet A, sur la même source, range le courrier dans le service des affaires générales : **à confirmer** sur l'annexe, le rattachement peut varier selon la catégorie de commune). Dans les ministères, on trouve des bureaux « courrier arrivée » et « courrier départ » distincts ; dans une mairie étudiée, un « Service d'ordre et du courrier » comprend trois bureaux : arrivée, transmission et suivi, départ [S74].
* **Processus type** (reconstitué, à valider avec la mairie) : (1) réception et cachet d'arrivée → (2) enregistrement au registre (n° d'ordre, date, expéditeur, objet) → (3) transmission au SG, qui **impute** le courrier → (4) traitement par le service → (5) projet de réponse au **parapheur** (visa du chef de service, puis du SG) → (6) signature du maire ou de l'adjoint délégataire → (7) enregistrement au départ, expédition → (8) classement et archivage.
* **Archives** : les archives des CTD sont des **archives publiques** [S64]. Avec la loi 2024/001, elles sont « inaliénables, insaisissables, intangibles et imprescriptibles », soumises à des délais de communication, et les détenteurs disposent de **18 mois** pour se mettre en conformité, soit jusqu'à environ **janvier 2026** (calcul à confirmer) [S61]. Les archives historiques sont versées aux Archives nationales [S64].

---

## 4. Problèmes et irritants constatés

| # | Irritant | Constat (source) | Valeur de la digitalisation |
|---|---|---|---|
| P1 | **Constructions sans permis** | « 80 000 à 100 000 » constructions en règle sur 800 000 à 1 million à Douala, soit environ 10 % ; 85 % d'illégalité selon un ancien délégué [S21][S22] | Registre géolocalisé des permis, contrôle terrain sur mobile, croisement avec les procès-verbaux |
| P2 | **Délais réels très supérieurs aux délais légaux** | 45 jours dans le texte, « 3 à 12 mois » selon un cabinet d'architectes (*[CV]* source commerciale, **à confirmer**) ; 6 mois avant la réforme de Douala, ramenés à 21 jours [S19][S28]. *[CV]* Incohérence à lever : si la CUD affichait déjà 21 jours (S28, non daté), l'objectif 2025 de « moins de 30 jours » serait un recul ; les deux chiffres ne mesurent sans doute pas la même chose (délai de signature ou délai total) | Horodatage du dépôt, compteur du délai et alerte d'**accord tacite** (15 ou 45 jours) |
| P3 | **Corruption au guichet** | Le dossier n'avance qu'« après une démarche de corruption » (avocat cité) ; la CONAC relève l'« arnaque dans l'établissement des actes de naissance » et le « monnayage de la signature des dossiers » en mairie [S20][S107][S108] | Suivi en ligne par l'usager, file d'attente transparente, paiement tracé, quittance unique |
| P4 | **Surfacturation des timbres** | Écart de 1 000 F au-dessus des prix homologués (1 500 F fiscal, 500 F communal) [S45]. *[CV]* Le volet C relève un timbre fiscal de **1 000 F** pour les copies d'actes : valeur « homologuée » du timbre fiscal **à confirmer** (CGI en vigueur) | Tarifs publiés et figés dans le système, reçu imprimé, paiement mobile |
| P5 | **Tarifs hétérogènes et opaques** | Timbre communal à 200 F à Yaoundé, 500 F à Douala ; certification de 200 à 2 000 F selon la source [S43][S46][S48] | Catalogue des services avec pièces, délai et prix, publié sur le site de la commune |
| P6 | **Multiplicité des guichets et des allers-retours** | 4 procédures préalables au permis (plan de masse 10 étapes, certificat de propriété 8 étapes, certificat d'urbanisme 8 étapes) [S14][S16] ; la CUD a dû créer un **guichet unique** [S25][S26] | Dossier unique, pièces déposées une seule fois et réutilisées |
| P7 | **Archives dégradées** | Environ la moitié des souches d'actes d'état civil inexploitable (BUNEC) ; actes non retournés en mairie, « documents introuvables » (maire de Soa) [S67][S68] ; archives « mal entretenues » (directeur des Archives nationales) [S69] ; incendies [S70] | GED, numérisation, plan de classement, sauvegardes hors site |
| P8 | **Absence de réflexion sur l'archivage numérique** | Enquête : pas de politique de conservation des données des plateformes d'e-gouvernement [S66] | Plan de conservation dans la GED (durées, sort final) conforme à la loi 2024/001 |
| P9 | **Faible appropriation de COLEPS** | 104 marchés attribués sur 7 800 programmés (2021) ; montée à 1 173 en 2025 [S87][S89] | Préparation interne des dossiers (PPM, suivi des contrats) en amont de COLEPS |
| P10 | **Irrégularités dans les marchés** | 3 772 irrégularités (rapport ARMP 2022), 3 136 en 2023, 131 contrats résiliés ; recours visant la CUD [S91][S92] | Workflow de validation, pièces obligatoires, traçabilité des délais |
| P11 | **Fuites de recettes domaniales** | Collecte « transitoire » des loyers de marchés « selon les canaux habituels » faute de dispositif digital déployé [S97] ; volet B | Registre des emplacements, avis de loyer mensuels, encaissement mobile |
| P12 | **Démolitions conflictuelles** | Oppositions des populations ; suspension d'un processus de contrôle [S35][S117] | Historique opposable (mises en demeure, PV, notifications) |
| P13 | **Conflits de compétence** | Légalisation : maire ou sous-préfet ? [S51][S52] ; certificat de résidence : mairie, commissariat ou sous-préfecture [S50] | Fiches de procédure validées juridiquement, orientation de l'usager |
| P14 | **Contraintes d'usage du numérique** | Coût de la data, méfiance envers le paiement en ligne, pénétration d'Internet de 41,9 % ; communes sans personnel qualifié [S111] | Canaux hybrides : guichet assisté, SMS, paiement mobile, mode hors ligne |
| P15 | **Digitalisation nationale encore embryonnaire** | Programme DIGI-CoR (environ 92 Md FCFA) sans financeur signé ; plus de 335 portails municipaux mais pas de canal usager dédié [S112][S113][S116] | Une commune pilote peut prendre de l'avance, en restant interopérable |

---

## 5. Ce qui se prête à la digitalisation (et ce qui ne le peut pas)

### 5.1 Processus digitalisables (proposition Odoo 18)

| # | Processus | Ce que fait la plateforme | Briques Odoo 18 envisagées (Community / Enterprise) |
|---|---|---|---|
| D1 | **Catalogue des services aux usagers** | Fiche par démarche : pièces, délai légal, tarif voté, service responsable, base légale | Site web (pages, formulaires) — C |
| D2 | **Guichet unique et suivi des demandes** | Dépôt au guichet ou en ligne ; n° de dossier ; étapes ; SMS ou courriel à chaque étape ; tableau des délais | Module spécifique « Demandes usagers » (C), ou Assistance/Helpdesk (E), Site web, SMS |
| D3 | **Instruction des actes d'urbanisme** (certificat d'urbanisme, permis d'implanter, de construire, de démolir, certificat de conformité) | Workflow par étapes ; pièces obligatoires ; affichage en mairie (5 jours) ; visites de terrain ; **compteur 15 / 45 jours avec alerte d'accord tacite** ; calcul des droits (1 %) ; génération de l'arrêté ; registre public des permis | Module spécifique `aite_mairie_urbanisme` (C) ; Documents et Signature (E) en option ; Field Service (E) ou activités planifiées (C) pour les visites |
| D4 | **Contrôle des constructions et police municipale** | Tournées, PV sur mobile avec photo et GPS, mises en demeure, suivi jusqu'à régularisation ou démolition | Module spécifique ; Field Service (E) ; application mobile Odoo |
| D5 | **Certifications, légalisations et certificats** (domicile, résidence, vie) | File d'attente, enregistrement de chaque acte au registre, quittance, statistiques par agent | Module spécifique (registre numéroté) ; Point de vente pour l'encaissement (C) |
| D6 | **Patrimoine et domaine communal** | Inventaire des biens (bâtiments, marchés, boutiques, hangars, terrains) ; registre des emplacements | Immobilisations (comptabilité E), ou module spécifique ; Maintenance (C/E) |
| D7 | **Baux et loyers des marchés et boutiques** | Contrat par occupant, avis de loyer mensuel, encaissement, relances, impayés, interdiction de sous-location tracée | Facturation récurrente / Abonnements (E), Location (E), ou module spécifique (C) |
| D8 | **Droits de place, gares routières, abattoir, fourrière** | Encaissement mobile avec reçu numéroté, arrêté de caisse du régisseur | Point de vente (C) ; voir volet B |
| D9 | **Hygiène et salubrité** | Répertoire des établissements, inspections, PV, amendes, relances | Module spécifique ; Inspections Qualité (E) en option |
| D10 | **Commande publique (amont et aval de COLEPS)** | PPM, expression des besoins, bons de commande sous le seuil, suivi des marchés, cautions, décomptes, réception | Achats (C), Projet (C), Documents (E) ; **pas de passation dans Odoo** au-dessus du seuil (COLEPS) |
| D11 | **Courrier arrivée / départ et parapheur** | Enregistrement, numérotation, scan, imputation par le SG, délais de réponse, parapheur électronique (visas), registre départ | Module spécifique `aite_mairie_courrier` (C) ; Documents et Signature (E) ; Approbations (E) |
| D12 | **Archives et GED** | Plan de classement, durées de conservation, versements, prêts, numérisation | Documents (E) ou module spécifique (C) avec pièces jointes |
| D13 | **Réclamations et plaintes des usagers** | Formulaire, accusé de réception, délai de traitement, statistiques publiées | Assistance/Helpdesk (E) ou module spécifique (C) |
| D14 | **Cimetières** | Plan des emplacements, concessions, autorisations d'inhumer, échéances | Module spécifique (C) |
| D15 | **Tableaux de bord** | Délais moyens par acte, recettes par service, permis délivrés, PV dressés | Tableaux de bord / Feuilles (E) ou rapports (C) |

### 5.2 Ce qui ne peut pas être digitalisé, ou seulement en partie (contraintes légales)

| # | Contrainte | Conséquence pour le projet | Niveau |
|---|---|---|---|
| C1 | **Légalisation de signature** : signature apposée « en présence de l'agent », vérification de l'identité, original requis | Odoo enregistre et encaisse ; l'acte reste **physique** | source secondaire |
| C2 | **Copie certifiée conforme** : comparaison avec l'**original** | Pas de certification à distance ; on peut seulement pré-enregistrer et tracer | source secondaire |
| C3 | **Signature électronique des arrêtés de permis** et des actes administratifs : valeur juridique **non confirmée** | Par défaut, signature manuscrite puis scan archivé ; Odoo Signature (E) réservé aux documents internes | à confirmer |
| C4 | **Avis technique de l'État** (MINHDU) et **certificat de propriété** (conservation foncière) | Hors périmètre de la commune : Odoo suit l'attente, il n'y a pas d'échange automatique | source secondaire |
| C5 | **Passation des marchés** : publication et procédure **exclusivement sur COLEPS** au-dessus du seuil | Odoo ne double pas COLEPS ; il prépare et suit (D10) | source secondaire |
| C6 | **Manifestations publiques** : compétence du **sous-préfet** | La commune ne gère que l'occupation du domaine public | source secondaire |
| C7 | **Archives** : originaux papier « intangibles » ; la valeur probante d'une copie numérique dépend des textes d'application de la loi 2024/001 (non lus) | Numériser **sans détruire** les originaux ; GED = copie de travail | à confirmer |
| C8 | **Recettes collectées par la DGI** (impôt général synthétique, dont la taxe d'hygiène ; loyers de marchés selon l'art. C 102) | Ne pas encaisser dans Odoo ce qui relève de la DGI ; suivre seulement (voir volet B) | source secondaire |
| C9 | **Accord tacite** : un permis est « réputé acquis » à 15 ou 45 jours | Le système doit **alerter** avant l'échéance, et non bloquer l'usager | source secondaire |
| C10 | **Données personnelles** : *[CV]* loi n° 2024/017 du 23/12/2024 relative à la protection des données à caractère personnel, applicable depuis le 23/06/2026 selon le volet F (voir J26) | Hébergement, autorisation préalable de certains traitements, droits d'accès à vérifier | source secondaire (volet F) |

### 5.3 Priorisation suggérée (à valider avec la mairie)

1. **Courrier et parapheur (D11)** et **catalogue des services (D1)** : rapides, visibles, peu de risque juridique.
2. **Urbanisme (D3)** : forte valeur (recettes de 1 % et délais légaux mesurables), modèle prouvé à Douala.
3. **Loyers et droits de marché (D7, D8)** : recettes immédiates (fuites P11), en lien avec le volet B.
4. **Contrôle terrain (D4, D9)** et **archives (D12)**.
5. **Commande publique (D10)** : en complément de COLEPS, après clarification du seuil.

### 5.4 Lacunes de recherche

Voir aussi la liste de lacunes retournée avec ce dossier.
* Seuils exacts de passation pour une commune et compétences de la commission interne (articles du décret 2018/366) : non lus.
* Décret n° 2008/0740/PM (sanctions d'urbanisme) : non lu.
* Barème des amendes d'hygiène et de salubrité : non trouvé.
* Cimetières (texte camerounais, tarifs) : non trouvé.
* Gares routières et abattoirs (mode de gestion, tarifs) : non recherché (quota épuisé).
* Texte national sur la légalisation et la certification conforme : non trouvé.
* Textes d'application de la loi 2024/001 sur les archives (décret, durées de conservation, valeur du numérique) : non trouvés.

---

## 6. Questions à poser à la mairie cliente

**Généralités**
1. Quel type de commune êtes-vous : commune, commune d'arrondissement ou communauté urbaine ? Si vous êtes une commune d'arrondissement, quels actes d'urbanisme délivre la communauté urbaine et lesquels délivrez-vous ?
2. Quel est votre organigramme réel (délibération) ? Qui dirige le service technique, le service des marchés, le bureau du courrier, les archives ?
3. Combien d'usagers recevez-vous par jour, et pour quelles démarches ? Disposez-vous de statistiques ?

**Démarches courantes**
4. Liste et **tarifs votés** (délibération) de chaque démarche : certification, légalisation, certificat de domicile, de résidence, de vie, de célibat, etc. Montant du timbre communal ?
5. Qui signe les certifications et légalisations : maire, adjoints, SG ? Existe-t-il des arrêtés de délégation de signature ?
6. Tenez-vous un **registre** des actes certifiés ou légalisés ? Sous quelle forme ?

**Urbanisme**
7. Disposez-vous d'un **document de planification** (POS, PDU, PSU) ? Condition pour délivrer le certificat d'urbanisme (art. 102).
8. Combien de certificats, permis d'implanter, de construire, de démolir et de certificats de conformité avez-vous délivrés par an ? Quel est le délai moyen réel ?
9. Quelle est la composition de la commission technique ? Comment obtenez-vous l'avis de la délégation MINHDU ?
10. Combien de dossiers dépassent-ils 15 ou 45 jours ? Gérez-vous l'**accord tacite** ?
11. Comment calculez-vous les droits (1 % de quelle valeur : devis déclaré ou barème) ? Qui encaisse ?
12. Avez-vous des plans ou un cadastre numérisé (SIG, coordonnées) ?
13. Comment se déroulent les contrôles de chantier ? Combien de PV, de mises en demeure et de démolitions par an ?

**Domaine et équipements**
14. Inventaire des biens : marchés, boutiques, hangars, comptoirs, gares routières, abattoir, cimetières, salles, terrains. Existe-t-il une liste à jour ?
15. Avez-vous des contrats écrits avec chaque occupant ? Montants des loyers ? Taux de recouvrement ? Y a-t-il de la sous-location ?
16. Depuis la loi 2024/020 et l'arrêté de mai 2026, **quelles recettes encaissez-vous encore**, et lesquelles sont passées à la DGI ?
17. Gestion en régie ou déléguée (gare routière, abattoir, parkings) ?
18. Cimetières : plan des tombes, concessions, tarifs, registre des inhumations ?

**Hygiène et police**
19. Effectif de la police municipale et des agents d'hygiène ? Sont-ils assermentés ?
20. Existe-t-il des arrêtés municipaux d'hygiène ? Barème des amendes ? Comment sont-elles encaissées ?

**Commande publique**
21. Avez-vous une commission interne de passation ou relevez-vous de la commission départementale ?
22. Utilisez-vous déjà **COLEPS** ? Qui en a les accès ? Quelles difficultés ?
23. Volume annuel de marchés au-dessus et en dessous de 5 M FCFA ? Comment suivez-vous l'exécution (décomptes, cautions, réceptions) ?

**Courrier, archives, relation usagers**
24. Volume de courrier par jour, à l'arrivée et au départ ? Registre papier ? Délai moyen de réponse ?
25. Existe-t-il un parapheur ? Combien de niveaux de visa ?
26. État des archives : local, classement, sinistres passés, numérisation déjà faite (BUNEC, PNDP, autre) ?
27. Avez-vous engagé la mise en conformité avec la **loi 2024/001** (délai de 18 mois) ?
28. Comment recevez-vous les plaintes des usagers ? Existe-t-il une boîte à suggestions ou un numéro vert ?
29. Moyens de paiement acceptés (espèces, Mobile Money, banque) ? Le receveur accepte-t-il le paiement mobile ?
30. Infrastructure : connexion Internet, électricité, groupe électrogène, nombre de postes, compétences informatiques du personnel ?

---

## 7. Sources

Date de consultation de toutes les sources : **14/12/2026**. Niveaux : **TL** = texte lu (aucune ici), **SS** = source secondaire (y compris les extraits mot pour mot d'un texte officiel obtenus via le moteur de recherche), **AC** = à confirmer (source fragile, ancienne ou contradictoire). Les sources primaires (FAOLEX, MINHDU, MINDDEVEL, ARMP, MINFI, PSSFP, eRegulations) ont été **identifiées mais pas ouvertes** : hôtes bloqués par le réseau de la session.

| # | Titre | URL | Niveau |
|---|---|---|---|
| S1 | FAOLEX — Loi n° 2004/003 du 21/04/2004 régissant l'urbanisme | https://faolex.fao.org/docs/pdf/cmr50066.pdf | SS |
| S2 | MINHDU — Loi n° 2004/003 (PDF officiel) | https://www.minhdu.gov.cm/wp-content/uploads/2023/08/loi-no-2004-003-du-21-04-2004-regissant-l-urbanisme-au-Cameroun.pdf | SS |
| S3 | eRegulations Douala — Loi d'urbanisme | https://douala.eregulations.org/media/loi_urbanisme_cameroun.pdf | SS |
| S4 | Bascheo — L'exercice de la police d'utilisation du sol : actes d'urbanisme | https://bascheo.cm/wp-content/uploads/2025/09/Lexercice-de-la-police-dutilisation-du-sol-Actes-durbanisme.pdf | SS |
| S5 | PSSFP — Décret n° 2008/0739/PM du 23/04/2008 | https://bibliotheque.pssfp.net/index.php/textes-et-lois/decrets/417-decret-n-2008-0739-pm-du-23-avrl-2008-fixant-les-regles-dutilisation-du-sol-et-de-la-construction-au-cameroun-1/file | SS |
| S6 | FAOLEX — Guide de référence Gouvernance locale : textes | https://faolex.fao.org/docs/pdf/cmr151431.pdf | SS |
| S7 | FAOLEX — Décret de 2008 (règles d'utilisation du sol) | https://faolex.fao.org/docs/pdf/Cmr176630.pdf | SS |
| S8 | Camerlex — Le permis de construire au Cameroun | https://www.camerlex.com/le-permis-de-construire-au-cameroun-317/ | SS |
| S9 | Commune d'arrondissement de Yaoundé 2 — Certificat d'urbanisme | https://yaounde2.cm/ova_doc/certificat-durbanisme/ | SS |
| S10 | Communauté urbaine d'Édéa — Certificat d'urbanisme | https://edea.cm/wp-content/uploads/2025/08/CERTIFICAT-DURBANISME.pdf | SS |
| S11 | Communauté urbaine d'Édéa — Le permis d'implanter | https://edea.cm/wp-content/uploads/2025/08/Le-permis-dimplanter.pdf | SS |
| S12 | Commune de Limbé — Le permis d'implanter | https://limbe.cm/le-permis-dimplanter.html | SS |
| S13 | Communauté urbaine d'Édéa — Permis de bâtir/construire | https://www.edea.cm/ova_doc/permis-de-batir-construire/ | SS |
| S14 | eRegulations Douala — Procédure du permis de construire | https://douala.eregulations.org/procedure/57/48?l=fr | AC (données 2015) |
| S15 | eRegulations Douala — Département du permis de bâtir (étape) | https://douala.eregulations.org/procedure/57/48/step/198?l=fr | AC |
| S16 | eRegulations Douala — Plan de masse et de situation ; certificat de propriété | https://douala.eregulations.org/procedure/54/46?l=fr ; https://douala.eregulations.org/procedure/56/47?l=fr | AC |
| S17 | Camerlex — Guide de l'usager sur le certificat d'urbanisme (MINHDU) | https://www.camerlex.com/cameroun-guide-de-l-usager-sur-le-certificat-d-urbanisme-au-ministere-du-developpement-urbain-et-de-l-habitat-24046/ | SS |
| S18 | 2T Engineering — Étapes pour obtenir un permis de construire | https://www.2tengineeringbtp.com/etapes-cles-pour-obtenir-un-permis-de-construire-au-cameroun/ | AC |
| S19 | FAZ Architecte — Permis de construire en 2026 (délais réels) | https://fazarchitecte.com/comment-obtenir-un-permis-de-construire-au-cameroun-en-2026-etapes-delais-cout/ | AC |
| S20 | Camerounweb — Le chemin de croix pour l'obtention du permis de bâtir | https://www.camerounweb.com/CameroonHomePage/features/Le-chemin-de-croix-pour-l-obtention-du-permis-de-b-tir-345407 | SS (ancien) |
| S21 | Ecomatin — Seulement 10 % des constructions sont en règle à Douala | https://ecomatin.net/seulement-10-de-constructions-sont-en-regle-a-douala | SS |
| S22 | Camer.be — Seulement 10 % de constructions en règle à Douala | https://www.camer.be/80814/11:1/cameroun-seulement-10-de-constructions-sont-en-regle-a-douala-cameroon.html | SS |
| S23 | Cameroon Tribune — Défaut de permis : les démolitions ont commencé | https://cameroon-tribune.cm/article.html/55260/fr.html/details_2 | SS |
| S24 | Cameroon Tribune — Constructions non conformes : la fin de la récréation | https://cameroon-tribune.cm/article.html/55304/fr.html/details_2 | SS |
| S25 | Cameroon Tribune — Actes d'urbanisme : le guichet unique simplifie les procédures | https://www.cameroon-tribune.cm/article.html/45431/en.html/details_2 | SS |
| S26 | Cameroon Tribune — Actes d'urbanisme : les guichets se rapprochent des usagers | https://cameroon-tribune.cm/article.html/48542/fr.html/details_2 | SS |
| S27 | Cameroon Tribune — Permis de bâtir : des usagers qui résistent | https://cameroon-tribune.cm/article.html/59227/fr.html/details_2 | SS |
| S28 | Cameroun24 — Délais du permis ramenés de 6 mois à 21 jours (CUD) | https://cameroun24.net/article/52145-reduction-des-delais-de-delivrance-du-permis-de-construire-de-6-mois-a-21-jours-par-la-communaute-urbaine-de-douala.html | SS |
| S29 | Camer.be — SAGO 2025 : la CUD dévoile la dématérialisation des actes d'urbanisme | https://www.camer.be/actualites/societe/cameroun-sago-2025-la-communaute-urbaine-de-douala-devoile-la-dematerialisation-des-actes-durbanisme-cameroon.html | SS |
| S30 | Cities Hebdo — Permis de construire à Douala (11/06/2025) | https://citieshebdo.com/2025/06/11/permis-de-construire-a-douala-vers-une-gestion-plus-moderne-transparente-et-inclusive/ | SS |
| S31 | Cities Hebdo — Entretien sur l'urbanisme à Douala (19/06/2025) | https://citieshebdo.com/2025/06/19/urbanisme-a-douala-et-dans-les-villes-camerounaises-vision-et-innovations-avec-marc-marcellin-manga/ | SS |
| S32 | Global Infos News — SAGO 2025, innovations de la CUD | https://globalinfosnews.com/sago-2025-les-innovations-et-realisations-majeures-de-la-communaute-urbaine-de-douala-revelees-au-public/ | SS |
| S33 | Cameroon-Info — La CUD veut digitaliser les actes d'urbanisme (2017) | http://www.cameroon-info.net/article/cameroun-urbanisation-la-communaute-urbaine-de-douala-veut-digitaliser-les-procedures-dobtention-des-actes-302769.html | SS |
| S34 | Cameroon Tribune — « Nous avons une amélioration du climat des affaires » | http://www.cameroon-tribune.cm/article.html/77753/fr.html/-nous-avons-une-amelioration-du-climat-affaires | SS |
| S35 | Ecomatin — Permis de construire : le maire de Douala suspend le processus de contrôle | https://ecomatin.net/permis-de-construire-le-maire-de-douala-suspend-le-processus-de-controle/ | SS |
| S36 | MINDDEVEL — Titre II : des compétences transférées aux communes | https://www.minddevel.gov.cm/titre-ii-des-competences-transferees-aux-communes/ | SS |
| S37 | MINDDEVEL — Loi n° 2019/024 (CGCTD), PDF | https://www.minddevel.gov.cm/wp-content/uploads/2022/08/LOI_N%C2%B0_2019_024_DU_24_DECEMBRE_2019_PORTANT_CODE_GENERAL_DES_COLLECTIVITES.pdf | SS |
| S38 | pS-Eau — CGCTD (copie de l'Assemblée nationale) | https://bdd.pseau.org/outils/ouvrages/assemblee_nationale_du_cameroun_loi_n_2019_024_du_24_dec_2019_portant_code_general_des_collectivites_territoriales_decentralisees_2019.pdf | SS |
| S39 | Commune de Limbé — Livre III du CGCTD | https://www.limbe.cm/livre-troisieme-des-regles-applicables-aux-communes-loi-2019024-du-24-dec-2019-portant-code-general-des-collectivites-territoriale.html | SS |
| S40 | Investir au Cameroun — Bilan 2018-2025 de la décentralisation | https://www.investiraucameroun.com/gestion-publique/0110-22552-bilan-2018-2025-decentralisation-les-collectivites-territoriales-dans-l-action-economique | SS |
| S41 | Foncier & développement — Fiche pays Cameroun | https://www.foncier-developpement.fr/wp-content/uploads/fiche-pays-cameroun.pdf | SS |
| S42 | CVUC — Loi n° 74-23 du 05/12/1974 | https://www.cvuc-uccc.com/minat/textes/30.pdf | SS (abrogée) |
| S43 | Infospratiques.cm — Légalisation de documents au Cameroun | https://infospratiques.cm/legalisation-documents-cameroun/ | AC |
| S44 | Infospratiques.cm — Acte de naissance et duplicata 2026 | https://infospratiques.cm/acte-de-naissance-cameroun/ | AC |
| S45 | DataCameroon — Surfacturation : filouterie autour des timbres dans les mairies | https://datacameroon.com/surfacturation-filouterie-autour-des-timbres-dans-les-mairies/ | SS |
| S46 | eRegulations Yaoundé — Résumé de procédure (état civil, domicile) | https://yaounde.eregulations.org/procedure/print/81/69/step/0?showRecourses=true&showCertification=false&l=fr | AC |
| S47 | Osidimbea — Production des documents d'état civil (tarifs) | https://osidimbea-bacasable.jimdofree.com/services-publics/etat-civil/ | AC |
| S48 | Communauté urbaine de Douala — Poste d'état civil | https://douala.cm/etat_civil.php | SS |
| S49 | Cameroun Blog — Certificat de domicile 2026 | https://camerounblog.com/certificat-de-domicile-au-cameroun/ | AC |
| S50 | Kamerdocs — Carte de séjour (certificat de résidence) | https://www.kamerdocs.com/guide/carte-sejour-cameroun | AC |
| S51 | SGRO — À qui s'adresser ? (légalisation, décret n° 2008/377) | https://sgro.cm/a-qui-sadresser/ | AC |
| S52 | Camer.be — Municipales 2027 : refus de légalisation | https://www.camer.be/actualites/politique/cameroun-municipales-2027-massangam-yaounde-vi-deux-refus-et-un-meme-mecanisme | AC |
| S53 | CNPS — Pièces à fournir (pensions) | https://www.cnps.cm/images/pdf/pieceafournir.pdf | SS |
| S54 | Journal Intégration — CNPS : trois mois pour prouver que l'on existe | https://journalintegration.net/cnps-trois-mois-pour-prouver-que-lon-existe/ | SS |
| S55 | LAGACO — Attestations annuelles CNPS du Cameroun (2018) | https://www.lagaco.net/PDF/Circulaire_cameroun-2018.pdf | AC (ancien) |
| S56 | OpenCamer — Loi n° 90/055 du 19/12/1990 | http://opencamer.blogspot.com/2013/09/loi-n90-055-du-19-decembre-1990-fixant.html | SS |
| S57 | Juriafrica — Loi n° 90/055 (JO) | https://www.juriafrica.com/lex/loi-90-055-19-dec-1990-17501.htm | SS |
| S58 | Cameroon Tribune — Manifestations et réunions publiques : ce que dit la loi | https://www.cameroon-tribune.cm/article.html/44554/fr.html/manifestations-reunions-publiques-ce-que-dit-la-loi | SS |
| S59 | Cameroon Tribune — « Les manifestations non déclarées sont sanctionnées » | https://www.cameroon-tribune.cm/article.html/21803/fr.html/-les-manifestations-non-declarees-sont-sanctionnees- | SS |
| S60 | Juriafrica — Loi n° 2024/001 du 24/07/2024 régissant les archives (JO) | https://www.juriafrica.com/lex/loi-2024-001-24-juillet-2024-55989.htm | SS |
| S61 | DGB — La gestion des archives relookée | https://www.dgb.cm/la-gestion-des-archives-relookee/ | SS |
| S62 | Itamba — Loi régissant les archives (LEX-2024/001) | https://itamba.net/doc/lex-2024-001-1d9ff528ac664773baadf9d751b95ee4 | SS |
| S63 | Archives nationales du Cameroun — Loi (PDF) | https://archivesnationales.cm/images/loi.pdf | SS |
| S64 | Camerlex — Loi n° 2000/010 du 19/12/2000 régissant les archives | https://www.camerlex.com/cameroun-loi-n-2000010-19-decembre-2000-regissant-archives/ | SS (abrogée) |
| S65 | MINFI — Loi régissant les archives | https://minfi.gov.cm/loi-regissant-les-archives/ | SS |
| S66 | Association Aristote — Enquête e-government et archivage au Cameroun | https://www.association-aristote.fr/wp-content/uploads/2024/10/pres_Webinaire-PIN3_Enquete-e.government-archivage-Cameroun.pdf | SS |
| S67 | Ecomatin — Le BUNEC envisage la numérisation des archives de l'état civil | https://ecomatin.net/le-bunec-envisage-la-numerisation-des-archives-des-actes-detat-civil | SS |
| S68 | Cameroon Tribune — Archivage : point sur la numérisation de l'état civil | https://www.cameroon-tribune.cm/article.html/49326/fr.html/archivage-point-sur-la-numerisation-de-letat-civil | SS |
| S69 | Cameroun24 — Archives : la numérisation fait débat | https://cameroun24.net/article/21664-ArihivUs__3A_Li_nim_C3_A9risiiion_fiii_d_C3_A9bii.html | SS |
| S70 | Africa Top Success — Une bonne partie des archives réduite en cendres | https://www.africatopsuccess.com/cameroun-une-bonne-partie-des-archives-du-pays-reduite-en-cendres/ | AC |
| S71 | CVUC — Arrêté n° 00136/A/MINATD/DCTD du 24/08/2009 | https://www.cvuc-uccc.com/minat/textes/224.pdf | SS |
| S72 | PSSFP — Arrêté n° 00136 (copie) | https://bibliotheque.pssfp.net/index.php/institutions/institutions-internationales/cdeao/les-collectivites-territoriales-decentralisees/les-arretes/493-arrete-n-00136aminatd-dctd-du-24-aout-2009-rendant-executoire-les-tableaux-type/file | SS |
| S73 | Commune de Mbankomo — PCD (organigramme) | https://communedembankomo.cm/uploads/1757078338_PCD-MBANKOMO.pdf | SS |
| S74 | DICAMES — Rapport de stage en mairie (service du courrier) | https://dicames.online/jspui/bitstream/20.500.12177/10641/1/AZANG%20OWOUNDI%20Nicole.pdf | AC (mémoire) |
| S75 | ARMP — Décret n° 2018/366 du 20/06/2018 (Code des marchés publics) | https://pridesoft.armp.cm/_lib/file/doc/SiteWeb/Documents/Decret_N_2018_366_du_20_juin_2018_portant_code_des_Marches_Publics.pdf | SS |
| S76 | MINFI — Code des marchés publics, version intégrale | https://minfi.gov.cm/wp-content/uploads/2023/06/INTEGRAL_Code_des_marches_publics_ULTIMATE.pdf | SS |
| S77 | Investir au Cameroun — Implications du décret n° 2018/366 | https://www.investiraucameroun.com/gestion-publique/1807-11134-cameroun-les-implications-du-decret-presidentiel-n-2018/366-du-20-juin-2018-portant-code-des-marches-publics | SS |
| S78 | C'est tout droit — Réforme du Code des marchés publics | https://cesttoutdroit.com/article-droit-des-marches-publics/reforme-du-code-des-marches-public-au-cameroun/ | SS |
| S79 | ARMP — Circulaire d'application du Code des marchés publics | http://pridesoft.armp.cm/_lib/file/doc/SiteWeb/Documents/CIRCULAIRE%20CODE%20MARCHES%20PUBLICS_compressed.pdf | SS |
| S80 | Lefisk — Procédure de passation des marchés publics 2026 | https://lefisk.cm/blog/procedure-passation-marches-publics-cameroun-types-commissions-manuel-pdf | AC |
| S81 | Sangobids — Réglementation des marchés publics : textes, procédures, seuils | https://sangobids.com/guide/soumissionner/reglementation | AC |
| S82 | SPM — Décret fixant les conditions et modalités de passation électronique | https://www.spm.gov.cm/site/sites/default/files/Decret%20fixant%20les%20conditions%20et%20modalit%C3%A9s%20de%20passation.pdf | AC (numéro non vérifié) |
| S83 | LEGECAM — Décret portant création d'une plateforme (marchés) | https://legecam.cm/wp-content/uploads/2024/05/bb-mpp-05-decret-portant-creation-dune-plateforme.pdf | AC |
| S84 | Investir au Cameroun — Plus de 200 administrations astreintes à la passation électronique | https://www.investiraucameroun.com/gestion-publique/1401-21562-marches-publics-plus-de-200-administrations-astreintes-a-la-passation-exclusive-par-voie-electronique | SS |
| S85 | La Base Lextenso — La passation des marchés publics à partir de 2025 | https://www.labase-lextenso.fr/l-essentiel-droits-africains-des-affaires/2025-n3/la-passation-des-marches-publics-au-cameroun-a-partir-de-2025-amorce-t-elle-l-ere-d-une-revolution-numerique-DAA202w3 | SS |
| S86 | 4M Legal & Tax — Tolérance zéro pour l'e-procurement | https://4mlegaltax.com/fr/tolerance-zero-pour-le-procurement-electronique/ | AC |
| S87 | TechGriot — Le Cameroun lance la numérisation des marchés publics avec COLEPS | https://techgriot.co/english/kmer-tech/2025/01/le-cameroun-lance-la-numerisation-des-marches-publics-avec-coleps/ | SS |
| S88 | COLEPS — Portail PPS (marchespublics.cm) | https://www.marchespublics.cm/pt/singlescreen/selectPtSingleScreen1.do?menuId=PT02010100 | SS |
| S89 | Cameroon Tribune — Marchés publics : cap sur les défis de 2026 | http://www.cameroon-tribune.cm/article.html/75092/fr.html/marches-publics-cap-sur-les-defis-de-2026 | SS |
| S90 | RFP — PforR/IMPACT : le MINMAP accélère la digitalisation via COLEPS | https://rfp.cm/pforr-impact-minmap-digitalisation-de-la-commande-publique-via-coleps/ | SS |
| S91 | ARMP — Rapport sur la situation générale des marchés publics 2022 | http://pridesoft.armp.cm/_lib/file/doc/SiteWeb/Documents/RSGMP%202022%20FINAL.09.01.2024(1).pdf | SS |
| S92 | ARMP — Rapport 2023 | http://pridesoft.armp.cm/_lib/file/doc/SiteWeb/Documents/RSGMP%202023%20Final%20-%2022-08-2024.pdf | SS |
| S93 | ARMP — Rapport SGMP exercice 2024 | http://pridesoft.armp.cm/_lib/file/doc/SiteWeb/Documents/Rapport_SGMP-Cameroun-Exercice_2024-VF.pdf | SS |
| S94 | ARMP — Page des rapports | https://www.armp.cm/rapports | SS |
| S95 | DGI — Loi n° 2024/020 du 23/12/2024 portant fiscalité locale (PDF) | https://impots.cm/sites/default/files/documents/loi_n_2024_020_du_23_12_2024%20PORTANT%20FISCALITE%20LOCALE.pdf | SS |
| S96 | Juriafrica — Loi n° 2024/020 (JO) | https://www.juriafrica.com/lex/link/loi-2024-020-24-decembre-2024/56223.htm | SS |
| S97 | 237online — Fiscalité locale : les communes rassurées (arrêté de mai 2026) | https://www.237online.com/fiscalite-locale-communes-cameroun-arrete-mai-2026/ | SS |
| S98 | Décret n° 2002/2175/PM du 20/12/2002 (taxes communales indirectes) | https://s838bf36235b72870.jimcontent.com/download/version/1625211445/module/10837606171/name/DECRET_N_2OO2_2175_PM_DU_2O_DECEMBRE_20O2_FIXANT_LES_TAUX_MAXIMA_ET_LES_MODALITES_DE_RECOUVREMENT_DES_TAXES_COMMUNALES_INDIRECTES_.pdf | AC |
| S99 | OpenCamer — Loi n° 2009/019 du 15/12/2009 | http://opencamer.blogspot.com/2013/09/loi-n-2009019-du-15-decembre-2009.html | SS (abrogée) |
| S100 | Présidence de la République — Décret sur la police municipale (PDF) | https://www.prc.cm/files/32/39/c5/3144ccad96a0961f555db848b3ab59dc.pdf | SS |
| S101 | LEGECAM — Décret police municipale, août 2022 | https://legecam.cm/wp-content/uploads/2024/05/reg-add-05-decret-police-municipale-aout-2022.pdf | SS |
| S102 | Journal du Cameroun — Paul Biya encadre l'exercice de la police municipale | https://fr.journalducameroun.com/cameroun-paul-biya-encadre-lexercice-de-la-police-municipale/ | SS |
| S103 | Lebledparle — Police municipale : usage de la force interdit | https://www.lebledparle.com/police-municipale-lusage-de-la-force-interdit-sauf-en-cas-de-legitime-defense/ | SS |
| S104 | ASSN — Réforme de la police municipale et droits humains au Cameroun | https://www.africansecuritynetwork.org/assn/wp-content/uploads/2025/03/Reforme-de-la-police-municipale-et-droits-humains-au-Cameroun-Article-Steve-Tametong.pdf | SS |
| S105 | Camerlex — Les pouvoirs de police du maire | https://www.camerlex.com/les-pouvoirs-de-police-du-maire-5478/ | SS |
| S106 | CVUC — Décret n° 77/91 du 25/03/1977 | https://www.cvuc-uccc.com/minat/textes/103.pdf | AC |
| S107 | CONAC — Rapport sur l'état de la lutte contre la corruption 2021 | https://conac.cm/fr/wp-content/uploads/sites/3/2022/11/CONAC-2021-Rapport.pdf | SS |
| S108 | News du Camer — Littoral : administration, justice, éducation les plus corrompues selon la CONAC | https://www.newsducamer.com/littoral-administration-justice-education-les-plus-corrompus-selon-la-conac/ | SS |
| S109 | CONAC — Rapport 2020 | https://conac.cm/wp-content/uploads/sites/3/2021/09/RAPPORT-CONAC-2020.pdf | SS |
| S110 | PNUD — Digitalisation de l'état civil dans l'Est (août 2026) | https://www.undp.org/cameroon/stories/dans-lest-du-cameroun-la-digitalisation-de-letat-civil-transforme-progressivement-lacces-lidentite-legale-bertoua-cameroun-aout-2026 | SS |
| S111 | TechGriot — Administration digitale au Cameroun : progrès réels, défis persistants (03/2026) | https://techgriot.co/francais/cameroun/2026/03/administration-digitale-au-cameroun-progres-reels-defis-persistants/ | SS |
| S112 | We Are Tech — Programme de 163 M$ pour numériser les collectivités locales | https://www.wearetech.africa/fr/fils/actualites/tech/cameroun-un-programme-de-163-millions-pour-numeriser-les-collectivites-locales | SS |
| S113 | Afrimag — DIGI-CoR : 92 milliards FCFA pour les collectivités locales | https://afrimag.net/administration-territoriale-digi-cor-le-cameroun-cherche-92-milliards-fcfa-pour-revolutionner-ses-collectivites-locales/ | SS |
| S114 | Osiris — Le Cameroun lance un programme de numérisation des communes | https://www.osiris.sn/le-cameroun-lance-un-programme-de-numerisation-des-communes-et-villes.html | SS |
| S115 | Digital Business Africa — Cameroon Public Service Forum 2026 | https://www.digitalbusiness.africa/cameroon-public-service-forum-2026-le-modele-kenyan-ecitizen-presente-comme-source-dinspiration-pour-le-service-public-numerique-camerounais/ | SS |
| S116 | Data Landscapers — Cameroon progress report (10/2026) | https://corpus.data-landscapers.io/reports/CMR/CMR-progress-2026-10-25.pdf | AC (source inconnue) |
| S117 | Ecomatin — Douala : une centaine d'immeubles menacés de démolition | https://ecomatin.net/douala-une-centaine-dimmeubles-menaces-de-demolition | SS |
| S118 | Ecomatin — Communautés urbaines : fini l'arnaque autour des documents domaniaux | https://ecomatin.net/communautes-urbaines-finie-de-larnaque-autour-des-documents-domaniaux | SS |
| S119 | Camerlex — Décret n° 2018/355 du 12/06/2018 (marchés des entreprises publiques) | https://www.camerlex.com/cameroun-decret-n2018355-du-12-juin-2018-regles-communes-applicables-aux-marches-des-entreprises-publiques/ | SS |
| S120 | Timbre-naissance — Quel timbre pour certifier un acte de naissance | https://www.timbre-naissance.com/article/quel-timbre-pour-certifier-l-acte-de-naissance-au-cameroun-34.html | AC |
| S121 | CAW & Partners — Permis de construire : portée juridique réelle | https://www.cawandpartners.com/permis-de-construire-au-cameroun-quelle-portee-juridique-reelle | AC |
| S122 | Lefisk — CNI 2025 (légalisation gratuite) | https://lefisk.cm/blog/nouvelle-cni-cameroun-pieces-fournir | AC |
| S123 | Ville de Nkongsamba — Service d'urbanisme | https://villedenkongsamba.com/service-urbanisme/ | SS |
| S124 | Leap Ahead — Loi n° 2000/010 (PDF) | https://leapahead.cm/french/legislations/cameroon/archiving/Loi-2000-010_18_DEC_2000.pdf | SS (abrogée) |
| S125 | Juriafrica — Loi n° 2000/010 (JO) | https://www.juriafrica.com/lex/loi-2000-010-19-dec-2000-17683.htm | SS (abrogée) |
| S126 | PIAF — Lois et archives : Cameroun | https://www.piaf-archives.org/lois-et-archives/cameroun | SS |
| S127 | Cameroon List — Permis de construire : obtention, exemption | https://www.cameroonlist.com/Blog/Post?id=1 | AC |
| S128 | Sai La Toile — Comment obtenir un permis de construire | https://sai-latoile.com/fr/comment-obtenir-un-permis-de-construire/ | AC |
| S129 | Nimmo-auto — L'obtention du permis de bâtir au Cameroun | https://www.nimmo-auto.com/fr/blog/view/24 | AC |

---

## 8. Contre-vérification (14/12/2026)

**Conditions.** Aucune source primaire n'a pu être ouverte : le proxy de la session refuse la connexion à tous les hôtes utiles (`faolex.fao.org`, `minhdu.gov.cm`, `impots.cm`, `prc.cm`, `juriafrica.com`, `minddevel.gov.cm`, `armp.cm`, `conac.cm`, `dgb.cm`, `archivesnationales.cm`, `edea.cm`, `limbe.cm`, `cameroon-tribune.cm`, `ecomatin.net`, `investiraucameroun.com`, `legecam.cm`, `spm.gov.cm`, `camerlex.com`, `cvuc-uccc.com`, `bdd.pseau.org`). Le quota de recherches web (200 par session, partagé entre tous les agents) était épuisé dès la première requête. Les dossiers `telechargements/` sont vides. Les verdicts reposent donc sur la **cohérence interne** (dates, calculs, logique des textes) et sur le **recoupement avec les volets A, B, C, E et F**. Ces volets citent parfois les mêmes sources que ce volet (signalé ci-dessous) : **aucun verdict « confirmé » n'est prononcé**, faute de source primaire lue.

| # | Affirmation | Verdict | Correction ou observation | Source de la contre-vérification |
|---|---|---|---|---|
| 1 | Loi n° 2004/003 du 21/04/2004 (urbanisme) ; définition du certificat d'urbanisme (art. 101) | Non vérifiable | Numéro et date concordants dans toutes les sources du dossier ; aucune abrogation signalée. Citation à relire dans le PDF | S1, S2, S3 non ouverts (hôtes bloqués) |
| 2 | Certificat d'urbanisme délivré par le maire si document de planification, après avis des services locaux de l'urbanisme (art. 102) | Non vérifiable | Cohérent avec la répartition des rôles (compétence transférée, avis technique de l'État) | S1, S3 non ouverts |
| 3 | Délai de 15 jours (décret n° 2008/0739/PM du 23/04/2008, art. 7) | Non vérifiable | Numéro du décret toujours **à confirmer** (une copie porte 2008/0736/PM, cf. J2) | S5, S9 non ouverts |
| 4 | Permis de construire exigé même sans fondation, délivré par le maire | Non vérifiable | **Incohérence interne corrigée** au § 3.3 : le permis d'implanter y était décrit pour les constructions « sans fondation lourde », ce qui contredit cette citation | Cohérence interne (§ 3.3 / § 3.4) |
| 5 | Instruction du permis de construire en 45 jours ; réputé acquis faute de rejet notifié | Non vérifiable | Concordance de deux sources indépendantes (Camerlex, commune d'Édéa), mais pas de texte lu | S8, S13 non ouverts |
| 6 | Péremption du permis de construire à 2 ans | Non vérifiable | — | S1, S13 non ouverts |
| 7 | Permis d'implanter : 2 exemplaires, affichage en 5 jours, acquis à 15 jours, caduc à 1 an | Non vérifiable | Sources communales (Limbé, Édéa) ; base réglementaire non citée. Critère d'éligibilité **à confirmer** (pas « sans fondation ») | S11, S12 non ouverts |
| 8 | Permis de démolir : 45 jours, accord tacite (art. 41) ; péremption à 1 an (art. 42) | Non vérifiable | — | S7 non ouvert |
| 9 | Certificat de conformité : déclaration d'achèvement sous 30 jours, délivrance sous 45 jours (décret art. 45 ; loi art. 121-123) | Non vérifiable | — | S4, S7 non ouverts |
| 10 | Droits de permis de construire ou d'implanter : 1 % de la valeur (loi n° 2024/020 du 23/12/2024) | Non vérifiable | **Divergence avec le volet B**, qui ne retrouve le taux de 1 % que dans l'ancien CGI 2023 et le marque « à confirmer » sous la loi 2024/020. Date de la loi : **23 ou 24/12/2024**, à confirmer au JO (même doute aux volets A et B) | B_finances.md § 3 (permis de bâtir) ; A_institutions.md J8 ; S95, S96 non ouverts |
| 11 | CGCTD : délivrance des actes d'urbanisme parmi les compétences transférées ; art. 156 ? | **Corrigé** | L'art. 156 porte sur l'**action économique** (volet A, citation du texte) ; la liste urbanisme relève très probablement de l'**art. 158** (planification, aménagement du territoire, urbanisme et habitat). Numéro **à confirmer** dans le PDF | A_institutions.md § 3.7 (S11) ; S36 non ouvert |
| 12 | Douala : 80 000 à 100 000 constructions avec permis sur 800 000 à 1 million (≈ 10 %) | Non vérifiable | Calcul cohérent (8 à 12,5 %). Date de l'article non relevée : chiffre possiblement **ancien** | S21, S22 non ouverts |
| 13 | Délais réels de 3 à 12 mois | Non vérifiable | Source commerciale (cabinet d'architectes) ; « à confirmer » maintenu. Tension relevée avec le « 21 jours » de la CUD (P2) | S19 non ouvert |
| 14 | CUD : dépôt et suivi en ligne à partir de juillet 2025 (OCI Urbanisme) ; objectifs < 14 j (CU) et < 30 j (permis) | Non vérifiable | Le volet F reprend les mêmes sources (pas de recoupement indépendant). Il s'agit d'une **communauté urbaine** : le modèle n'est pas directement transposable à une commune d'arrondissement | F_numerique.md I11 (F16 = S29, S30) |
| 15 | CONAC : « arnaque dans l'établissement des actes de naissance », « monnayage de la signature des dossiers » | Non vérifiable | Le volet E cite le même rapport 2021 (même URL) ; formulation concordante (« signature du maire monnayée ») | E_rh_gouvernance.md § 3.9 ; S107 non ouvert |
| 16 | Timbres surfacturés d'environ 1 000 F (1 500 F fiscal, 500 F communal homologués) | Non vérifiable | **Divergence avec le volet C** : timbre fiscal de 1 000 F pour les copies d'actes. Valeur « homologuée » du timbre fiscal **à confirmer** dans le CGI en vigueur | C_etat_civil.md § 3 (copies) ; S45 non ouvert |
| 17 | Certificat de domicile : Douala 1 500 F + 500 F ; Yaoundé 1 000 F + 200 F | Non vérifiable | Sources de dates différentes (fiche eRegulations Yaoundé ancienne) : l'écart peut être un **tarif périmé**. Page de la **communauté urbaine** de Douala, alors que la délivrance relève en principe des communes d'arrondissement | Cohérence interne ; S46, S48 non ouverts |
| 18 | Certificat de vie CNPS du 1er/10 au 31/12, légalisé en mairie ; preuve de vie à distance | Non vérifiable | Calendrier tiré d'une circulaire de 2018 : à vérifier pour la campagne en cours | S53, S54, S55 non ouverts |
| 19 | Manifestations déclarées au sous-préfet ou chef de district (loi n° 90/055, art. 4 et 6) ; délai 3 ou 7 jours | Non vérifiable | Hypothèse à vérifier : la loi distingue les **réunions publiques** (3 jours francs) et les **manifestations sur la voie publique** (7 jours francs) ; les deux chiffres ne seraient alors pas contradictoires | Cohérence interne ; S56, S57 non ouverts |
| 20 | Légalisation de signature : maire/adjoint ou sous-préfet seul (décret n° 2008/377) | Non vérifiable | « À confirmer » maintenu ; à trancher avec le client et ses arrêtés de délégation | S43, S51 non ouverts |
| 21 | Décret n° 2022/354 du 09/08/2022 : police municipale sous l'autorité du maire, agents non armés, PV | Non vérifiable | Aucun autre volet ne le cite. « 36 articles en 7 chapitres » non vérifié. Les numéros d'articles du CGCTD sur la police (118, 124) pourraient venir de la loi 2004/018 abrogée (le volet A cite les art. 206 et suivants) | A_institutions.md § 3.6 ; S100, S101 non ouverts |
| 22 | Loyers des espaces aménagés des marchés : art. C 102 (collecte par l'État) ; collecte communale transitoire (arrêté de mai 2026) | Non vérifiable | Concordant avec les volets A et B (arrêté conjoint n° 0043 du 15/05/2026), mais le volet B reprend l'art. C 102 **d'après ce volet** : pas de recoupement indépendant sur C 102 | A_institutions.md J9 ; B_finances.md § 3 ; S95, S97 non ouverts |
| 23 | Décret n° 2002/2175/PM : contrat de location obligatoire, sous-location interdite | Non vérifiable | Probablement **caduc** : il appliquait une fiscalité communale remplacée par la loi 2009/019 puis la loi 2024/020. Ne pas le présenter comme une obligation en vigueur (synthèse corrigée) | B_finances.md § 2 (textes abrogés) ; S98 non ouvert |
| 24 | Décret n° 2018/366 du 20/06/2018 : commission interne, sinon départementale ; seuil de 5 M FCFA | Non vérifiable | Décret cité comme en vigueur par les volets B et E (source MINFI distincte) ; seuil et organisation des commissions non recoupés. Modifications depuis 2018 **à confirmer** | B_finances.md J23 ; E_rh_gouvernance.md E-J29 |
| 25 | Arrêté n° 333/A/MINMAP/CAB du 27/12/2024 : passation exclusivement électronique sur COLEPS (CTD dès 2025) ; 365 marchés en 2024, 1 173 en 2025 | Non vérifiable | Le volet F reprend la même source. Phases du calendrier **divergentes** selon les sources (déjà signalé J18) | F_numerique.md L13, I3 (= S84) |
| 26 | ARMP : 3 772 irrégularités en 2022, 3 136 en 2023, 131 contrats résiliés | Non vérifiable | Rapports ARMP identifiés mais non ouverts | S91, S92 non ouverts |
| 27 | Loi n° 2024/001 du 24/07/2024 (archives, 58 articles) remplace la loi n° 2000/010 ; 18 mois de mise en conformité | Non vérifiable | Le volet F reprend les mêmes sources. Article d'abrogation **non lu**. Échéance calculée (≈ 24/01/2026) juste si l'entrée en vigueur suit la promulgation : **à confirmer** | F_numerique.md L9, L10 (= S60, S61) |
| 28 | Arrêté n° 00136/A/MINATD/DCTD du 24/08/2009 : « Bureau d'ordre et du courrier » rattaché au SG | Non vérifiable | Sigle MINATD cohérent avec la date (avant la scission de 2018 au profit du MINDDEVEL). **Divergence** avec le volet A, qui range le courrier dans le service des affaires générales : rattachement **à confirmer** sur l'annexe | A_institutions.md § 3.6 (S15 = S71) |
| 29 | BUNEC : environ la moitié des souches de 9 à 11 millions d'actes inexploitable | Non vérifiable | Le volet F reprend ce volet ; le volet C ne donne pas ce chiffre. Date de l'article Ecomatin non relevée | F_numerique.md I5 ; S67, S68 non ouverts |
| 30 | Freins : coût de la data, méfiance envers le paiement en ligne, pénétration d'Internet de 41,9 % ; DIGI-CoR (≈ 92 Md FCFA) sans financeur signé | Non vérifiable | Montant DIGI-CoR concordant avec le volet A (Afrimag) et cohérent avec 163 M USD (volet F). Le taux de 41,9 % n'est repris par aucun autre volet ; « sans financeur signé » vaut **à la date de l'article** | A_institutions.md I10 ; F_numerique.md I1 ; S111, S113 non ouverts |

**Autres points du dossier relevés pendant la relecture**

| Point | Verdict | Correction | Source |
|---|---|---|---|
| C10 / J25 : loi sur les données personnelles « numéro et date à confirmer » | **Corrigé** | Loi n° 2024/017 du 23/12/2024 relative à la protection des données à caractère personnel, applicable depuis le 23/06/2026 (ajoutée en J26) | F_numerique.md L4 (source secondaire) |
| J13 : décret n° 77/91 du 25/03/1977, statut « à confirmer » | Corrigé (statut) | Classé **obsolète** par le volet B (ancien régime communal) ; ne pas l'utiliser comme base | B_finances.md § 2 |
| § 3.10 et J5 : substitution du maire « art. 124 », police « art. 118 » | Non vérifiable | Numérotation possiblement issue d'un texte abrogé (loi 2004/018) ; à relire dans le CGCTD | A_institutions.md § 3.6 |
| § 3.10 : taxe d'hygiène intégrée à l'IGS | Non vérifiable | Périmètre de l'IGS **à confirmer** (volet B) | B_finances.md § 3 |
| P2 : 21 jours (CUD, réforme) contre objectif 2025 de « moins de 30 jours » | Non vérifiable | Chiffres probablement non comparables (délai mesuré différent) ; à éclaircir | Cohérence interne |

**À faire dès que le réseau le permet** : autoriser au moins `faolex.fao.org`, `www.minhdu.gov.cm`, `impots.cm`, `www.prc.cm`, `www.minddevel.gov.cm`, `pridesoft.armp.cm` et `www.juriafrica.com`, rétablir le quota de recherches web, puis relire en priorité : loi n° 2004/003 (art. 101 à 126), décret n° 2008/0739/PM (art. 5 à 45, numéro exact), CGCTD (art. 156 à 163, pouvoirs de police du maire), loi n° 2024/020 (art. C 102, droits sur les permis, date au JO), décret n° 2018/366 (commissions et seuils), loi n° 2024/001 (article d'abrogation, entrée en vigueur), loi n° 90/055 (délais), décret n° 2022/354.
