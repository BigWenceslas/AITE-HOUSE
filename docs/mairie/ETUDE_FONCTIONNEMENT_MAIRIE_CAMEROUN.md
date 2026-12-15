# Étude — Comment fonctionne une mairie au Cameroun

*AITE Consulting — étude préalable à la digitalisation d'une commune camerounaise avec Odoo 18.
Commune cliente non encore nommée. Sources consultées le 14/12/2026 ; points juridiques vérifiés
sur les textes officiels le 15/12/2026.*

> **À lire avant tout : niveau de preuve.**
>
> - **Première campagne (14/12/2026).** Les hôtes officiels étaient inaccessibles : les faits
>   venaient d'extraits indexés par un moteur de recherche, de la presse, de rapports et de travaux
>   universitaires.
> - **Vérification du 15/12/2026.** Les textes officiels ont ensuite été téléchargés sur les sites
>   du MINDDEVEL, du MINFI, des Services du Premier ministre, de la Présidence, de la DGI, de la DGB,
>   de la Cour suprême, de l'ARMP, du MINHDU, de FAOLEX et de la bibliothèque du PSSFP, puis lus à
>   l'article cité. Textes lus en entier ou sur les articles utiles : CGCTD (loi n° 2019/024) [1] ;
>   RGCP (décret n° 2020/375) [9] ; loi n° 2024/016 sur l'état civil [14] ; loi n° 2024/017 sur les
>   données personnelles [300] ; loi n° 2024/020 sur la fiscalité locale et Code général des impôts
>   2026 [97, 281] ; loi n° 2024/001 sur les archives [293] ; loi n° 2004/003 et décret
>   n° 2008/0739/PM sur l'urbanisme [17, 18] ; Code des marchés publics [179] ; décrets n° 2023/422,
>   2022/354, 2020/6635/PM, 2019/150, 2018/3633/PM, 2013/031 ; arrêtés n° 00136, 00031, 000409 et
>   080/CAB/PM ; instruction n° 0000929 ; lettre-circulaire de 2023 ; loi constitutionnelle
>   n° 2026/002 et décret n° 2026/166. La liste complète figure dans `SOURCES.md` (niveau « texte
>   lu »). Les PDF scannés ont été lus à l'écran ou par reconnaissance de caractères.
> - **Restent non lus** : lois n° 2010/012 et 2010/021 (hôtes non autorisés), loi n° 90/055,
>   décret n° 2008/377, arrêté n° 0333/A/MINMAP/CAB, arrêté conjoint du 15/05/2026 sur l'USFL,
>   décret n° 2020/528 (élus), décrets n° 2021/3352/PM et 2024/328, textes d'application des lois
>   n° 2024/016, 2024/017 et 2024/001, décret de création de l'Autorité de protection des données,
>   statut de la fonction publique locale. Le Journal officiel n'a pas été consulté.
> - Chaque fait porte un renvoi numéroté **[n]** vers la bibliographie commune (`SOURCES.md`), où
>   figure le niveau de chaque source.
> - Niveaux employés dans le texte :
>   - **texte lu** : texte officiel ou reproduction intégrale fidèle lu à l'article cité (et code ou
>     documentation d'Odoo) ;
>   - **source secondaire** : fait rapporté par un extrait de texte officiel ou une source sérieuse ;
>     « citation du texte » signale un extrait qui reproduit mot pour mot un article ;
>   - **à confirmer** : sources contradictoires, extrait tronqué, source unique fragile, ou chiffre
>     non retrouvé. Ces points sont signalés en gras dans le texte et repris dans `SOURCES.md`.
> - Avant tout usage contractuel (cahier des charges, paramétrage de règles), il faut lever les
>   points encore « à confirmer » listés dans `SOURCES.md`.

---

## Sommaire

1. Synthèse
2. Institutions communales
3. Finances et fiscalité
4. État civil
5. Services aux usagers et urbanisme
6. Patrimoine, domaine et équipements marchands
7. Commande publique
8. Courrier et archives
9. Personnel et paie
10. Contrôle et gouvernance
11. Cadre du numérique
12. Initiatives existantes
13. Irritants constatés

---

## 1. Synthèse

1. **Texte de référence.** La loi n° 2019/024 du 24/12/2019 portant Code général des
   collectivités territoriales décentralisées (CGCTD) organise les communes. Elle a abrogé les lois
   de décentralisation de 2004 (n° 2004/017, 2004/018, 2004/019) et la loi n° 2009/011 sur le
   régime financier des CTD [1, 2, 3] : « Sont abrogées les dispositions antérieures contraires,
   notamment » ces lois (art. 500, texte lu).
2. **Deux organes.** Le conseil municipal délibère. Le maire et ses adjoints forment l'exécutif ; le
   maire est ordonnateur du budget, le maire et ses adjoints sont officiers d'état civil. Un
   secrétaire général anime l'administration (décret n° 2023/422 du 19/09/2023) [4, 5, 6].
3. **Tutelle.** Le préfet représente l'État dans la commune. Les actes lui sont transmis contre
   accusé de réception ; la voie électronique est admise par la loi, dans des conditions encore à
   identifier (art. 74). Les délibérations sont exécutoires 15 jours après réception ; pour les actes
   soumis à approbation préalable, l'approbation est réputée acquise au bout de 30 jours (art. 76) ;
   le budget, transmis sous 7 jours, est approuvé sous 15 jours, sinon « réputé adopté »
   (art. 425-426) [1, 7, 8].
4. **Ordonnateur et comptable séparés.** Le maire engage, liquide et ordonnance ; le receveur
   municipal, comptable public principal (nommé selon des règles que le CGCTD, art. 439, et le RGCP,
   art. 5, fixent différemment), encaisse, paie et produit son compte de gestion à la juridiction des
   comptes au plus tard le 31 mai N+1 (RGCP, art. 26) [1, 9].
5. **Rupture fiscale de 2025-2026.** La loi n° 2024/020 du 23/12/2024 portant fiscalité locale
   confie l'émission et le recouvrement des impôts locaux à l'administration fiscale (art. C 4) ;
   l'arrêté conjoint du 15/05/2026 (date confirmée par le MINFI, numéro **à confirmer**) organise le
   suivi par la commune [97, 284]. La commune garde une **Unité de suivi de la fiscalité locale**
   (USFL) et, à titre transitoire, la collecte de six redevances [10, 11, 12, 13, 283].
6. **État civil.** Depuis la loi n° 2024/016 du 23/12/2024, les actes « sont contenus soit dans les
   registres d'état civil, soit dans le fichier national » (art. 30), tenu par l'organisme chargé de
   l'état civil (le BUNEC). Environ 60 à 64 centres principaux sur 432 étaient
   informatisés en 2025-2026 [14, 15, 16].
7. **Urbanisme.** Le maire délivre cinq actes (certificat d'urbanisme, permis d'implanter, de
   construire, de démolir, certificat de conformité) dans des délais réglementaires, souvent avec
   accord tacite [17, 18, 19].
8. **Plateformes de l'État déjà en place** : Trésor Pay (paiement des recettes publiques), COLEPS
   (passation des marchés), SIGEC et SANEC (état civil), SIM_ba (budget et comptabilité des
   communes) [20, 21, 22, 23].
9. **Calendrier politique.** Scrutin municipal le 07/02/2027 ; mandat des conseillers prorogé
   jusqu'au 28/02/2027 [24, 25, 280]. L'exécutif qui lance le projet peut changer.
10. **Irritants majeurs** : fuites de recettes en régie, corruption de guichet, délais réels très
    supérieurs aux délais légaux, comptes de gestion longtemps non produits, arriérés de salaires,
    archives dégradées, fracture numérique (section 13).

---

## 2. Institutions communales

### 2.1 Cadre juridique

| Texte | Objet | Statut | Niveau |
|---|---|---|---|
| Constitution du 18/01/1996, titre X | Régions et communes sont des CTD | En vigueur ; révisée par la loi n° 2026/002 du 14/04/2026, qui modifie seulement les art. 5, 6, 7, 10, 53 et 66 : le titre X n'est pas modifié [26, 27, 279] | texte lu |
| **Loi n° 2019/024 du 24/12/2019** (CGCTD) | Code unique de la décentralisation | En vigueur [1, 6, 28] | texte lu (PDF du MINDDEVEL) |
| Lois n° 2004/017, 2004/018, 2004/019 du 22/07/2004 | Ancien cadre (orientation, communes, régions) | **Abrogées** par l'art. 500 de la loi n° 2019/024 [1, 2, 3] | texte lu |
| Loi n° 2009/011 du 10/07/2009 | Ancien régime financier des CTD | **Abrogée** par l'art. 500 de la loi n° 2019/024 [1, 29, 30] | texte lu |
| Loi n° 74/23 du 05/12/1974 ; décret n° 77/91 du 25/03/1977 | Ancienne organisation communale | Obsolètes : ne plus citer comme base [31] | source secondaire |
| Décret n° 2023/422 du 19/09/2023 | Attributions des secrétaires généraux des CTD | En vigueur [5, 32, 33] | texte lu |
| Arrêté n° 00136/A/MINATD/DCTD du 24/08/2009 | Tableaux-types des emplois et organigrammes-types des communes | Publié sur le site du MINDDEVEL ; aucun remplaçant trouvé [34, 35] | texte lu |
| Décret n° 2008/0752/PM du 24/04/2008 | Organisation des organes délibérants et exécutifs | Non abrogé expressément, mais il parle encore du délégué du Gouvernement et son art. 8 (commissions créées à la « première » session) contredit l'art. 181 du CGCTD (« dernière » session) : applicabilité après 2019 **à confirmer** [36] | texte lu ; applicabilité à confirmer |
| Décret n° 2020/676 du 03/11/2020 | Conseil national de la décentralisation | En vigueur [37, 277] | texte lu |
| Décret n° 2018/449 du 01/08/2018 | Organisation du MINDDEVEL, qui exerce la tutelle sur le FEICOM, le CEFAM et le BUNEC | En vigueur [275] | texte lu |

Le CGCTD compte 501 articles en 7 livres (livre préliminaire et livres I à VI) [1, 38]. Le livre III
porte sur les communes (à partir de l'art. 147) [6] ; le livre V, sur le régime financier des CTD
(art. 372 à 486) ; le statut spécial du Nord-Ouest et du Sud-Ouest relève du livre IV, titre V
(texte lu).

### 2.2 Les types de collectivités

| Type | Organe délibérant | Exécutif | Particularités |
|---|---|---|---|
| Commune | Conseil municipal | Maire et adjoints | Collectivité de base (art. 147) [6] |
| Commune d'arrondissement | Conseil municipal | Maire et adjoints | Affaires de proximité dans le ressort d'une communauté urbaine (compétences : art. 250) [1, 39] |
| Communauté urbaine | Conseil de communauté (10 conseillers par commune d'arrondissement, art. 251) | Maire de la ville (élu depuis 2020, il remplace le délégué du Gouvernement ; art. 246) et ses adjoints (art. 247) [1, 40, 41] | Compétences exclusives (art. 241) ; une délibération de commune d'arrondissement qui leur est contraire est nulle (art. 254 al. 3) [1, 39, 42] |
| Région | Conseil régional | Président et bureau de 7 membres (art. 307) [1] | Premières élections le 06/12/2020 [43] |

- **Effectifs** : 10 régions, 360 communes (communes d'arrondissement comprises) et 14 communautés
  urbaines, soit « 374 collectivités territoriales décentralisées, soit 360 communes et 14
  communautés urbaines » (discours du Premier ministre), et 384 avec les régions (texte lu)
  [44, 45].
- Les 14 communautés urbaines : Douala, Yaoundé, Bafoussam, Bamenda, Bertoua, Ebolowa, Edéa,
  Garoua, Kribi, Kumba, Limbé, Maroua, Ngaoundéré, Nkongsamba [40, 46].
- Un redécoupage vers environ 400 communes a été annoncé par la presse sans décret retrouvé
  [47] : **à confirmer**.
- **Conséquence pour le projet** : il faut savoir dès le premier rendez-vous si le client est une
  commune, une commune d'arrondissement ou une communauté urbaine. Les compétences exercées
  (urbanisme, marchés) en dépendent.

### 2.3 Les organes et l'administration

- **Conseil municipal** : session ordinaire une fois par trimestre, d'une « durée maximale de sept
  (07) jours » (art. 171) ; « Les séances du Conseil Municipal sont publiques » (art. 178) [1, 6].
  Le nombre de conseillers est fixé par l'art. 166 du CGCTD (et non par le Code électoral) : 25 sous
  50 000 habitants, 31 de 50 000 à 100 000, 35 jusqu'à 200 000, 41 jusqu'à 300 000, 61 au-delà ;
  le nombre d'adjoints par l'art. 197 : 2 adjoints de 25 à 31 conseillers, 4 de 35 à 41, 6 pour 61
  (texte lu) [1, 48].
- **Maire et adjoints** : « le Maire et ses Adjoints sont officiers d'état civil » ; le maire est
  ordonnateur, représente la commune et exerce la police municipale (art. 216) [1, 4, 6].
- **Secrétaire général** : « nommé par arrêté du Ministre chargé des collectivités territoriales,
  sur proposition du Maire » ; « anime les services d'administration [...] sous l'autorité du chef
  de l'exécutif » ; coordonne la préparation du budget et du compte administratif ; reçoit « les
  délégations de signature nécessaires » (décret n° 2023/422) [5, 32]. Dans une communauté
  urbaine, le SG est « nommé par arrêté du Président de la République, sur proposition du Ministre
  chargé des collectivités territoriales » ; dans une région, par décret (art. 3, texte lu).
- **Organigramme-type** (arrêté n° 00136 de 2009) : maire et adjoints, secrétaire général, puis
  services (affaires générales, services techniques, finances, hygiène et salubrité, action
  sociale, etc.). L'état civil et l'« Unité documentation et archives » sont des unités du service
  des affaires générales ; la cellule informatique et le bureau d'ordre et du courrier sont
  rattachés au secrétaire général ; la recette municipale et la police municipale, au maire
  (annexes 1 à 3, texte lu). Chaque commune l'adapte à sa taille [34, 49].
- **Receveur municipal** : comptable public principal (RGCP, art. 162). Les textes divergent : le
  CGCTD (art. 439 al. 1 et 3) prévoit un arrêté conjoint MINDDEVEL/MINFI pour le receveur d'une
  communauté urbaine, et un arrêté du seul ministre chargé des CTD pour les autres receveurs
  municipaux, choisis « au sein du personnel des collectivités territoriales ou, le cas échéant,
  [...] de l'Etat » ; le RGCP (art. 5 al. 5 et 6) prévoit le ministre des Finances seul pour les
  régions, communautés urbaines et communes d'arrondissement, et un arrêté conjoint pour les autres
  communes. L'arrêté n° 000409 du 03/09/2020 est un arrêté conjoint MINDDEVEL/MINFI qui nomme aussi
  des contractuels communaux : le receveur n'est donc pas toujours un agent de l'État. Le texte qui
  prévaut est **à confirmer**. Ce point a opposé le ministère des Finances (MINFI) et le ministère
  de la Décentralisation (MINDDEVEL) en 2020 [1, 9, 50, 51, 52].

### 2.4 Circuit — session du conseil municipal

| Étape | Qui | Document | Délai | Niveau |
|---|---|---|---|---|
| 1. Planification | Maire, SG | Calendrier des sessions | Une session ordinaire par trimestre (art. 171) [1, 6] | texte lu |
| 2. Convocation | Maire | Convocation inscrite au registre des délibérations, affichée, envoyée « par tout moyen laissant trace écrite » | 15 jours francs ; 3 jours en urgence ; 2 jours « en cas de nécessité » (art. 173) [1, 28] | texte lu |
| 3. Préparation | Commissions, facultatives : le conseil « peut former, au cours de la dernière session annuelle » des commissions (art. 181) ; aucun minimum légal | Rapports de commission | — | texte lu [1] |
| 4. Quorum | Président de séance | Feuille de présence ; 2e convocation si quorum non atteint | Deux tiers des membres présents ; à défaut, 2e convocation à 3 jours au moins d'intervalle, délibération valable si la moitié des membres est présente (art. 174) [1] | texte lu |
| 5. Séance | Conseil | Débats publics, votes | Durée maximale d'une session : « sept (07) jours » (art. 171 al. 1) [1] | texte lu |
| 6. Procès-verbal | SG, maire | PV, compte rendu affiché, mention au registre des délibérations, coté et paraphé par le représentant de l'État | Compte rendu affiché « dans un délai maximal de huit (08) jours » (art. 180) [1] | texte lu |
| 7. Transmission | Maire | Délibérations au préfet (voir 2.5) | — | texte lu |
| 8. Accès du public | Habitants | « Tout habitant ou contribuable [...] peut, à ses frais, demander communication ou prendre copie totale ou partielle des procès-verbaux des organes délibérants, des budgets [...] » ; publication sur le site électronique de la collectivité [53] | — | texte lu (CGCTD, art. 40 al. 2 et 3) [1] |

Le CGCTD ne prévoit pas la visioconférence : le conseil siège à l'hôtel de ville ou dans un local du
territoire communal (art. 170) et le quorum se compte en membres « présents » (art. 174) [1].

### 2.5 Circuit — transmission des actes et contrôle de légalité (tutelle)

1. **Autorité de tutelle** : le ministre chargé des CTD et le représentant de l'État ; « Le Préfet
   est le représentant de l'Etat dans la Commune » (art. 73) [7, 54].
2. **Envoi** : « Les actes pris par les Collectivités Territoriales sont transmis au représentant de
   l'Etat [...] par courrier recommandé ou par dépôt auprès du service compétent, contre accusé de
   réception » (art. 74 al. 1) ; « La transmission par voie électronique des actes au représentant
   de l'Etat est admise dans les conditions fixées par la législation et la réglementation en
   vigueur », la preuve de réception se faisant « par tout moyen » (al. 2 et 3) [1, 7].
3. **Délai de transmission** : le CGCTD ne fixe pas de délai de transmission pour les délibérations
   ordinaires ; elles deviennent exécutoires 15 jours après leur réception par le représentant de
   l'État, délai qu'il peut réduire (art. 74 al. 4). Le délai de 15 jours de transmission (au préfet
   et au responsable local du MINDDEVEL) vise les décisions de police et de gestion quotidienne
   (art. 75 al. 2). Budget : transmission sous 7 jours (art. 425) [1, 28].
4. **Approbation tacite** : « réputée acquise lorsqu'elle n'a pas été notifiée [...] dans un délai
   maximal de trente (30) jours à compter de la réception » [7]. Elle figure à l'art. 76 al. 3 et
   ne vaut que pour les actes soumis à approbation préalable [1].
5. **Budget** : approuvé par le représentant de l'État dans les 15 jours de sa réception ; « Passé
   ce délai, le budget est réputé adopté » (art. 426) [1, 8].
6. **Actes soumis à approbation préalable** (art. 76 al. 1) : budgets, comptes et autorisations
   spéciales de dépenses ; emprunts et garanties d'emprunts ; conventions de coopération
   internationale ; affaires domaniales ; délégations de services publics au-delà du mandat ;
   conventions relatives aux marchés publics au-dessus des seuils ; recrutement du personnel ; plus
   la délibération sur le plan communal de développement (al. 2). Les dons et legs n'y figurent pas
   [1, 8, 55].
7. **Sanction et recours** : nullité constatée par arrêté du représentant de l'État ; le maire peut
   saisir le juge administratif [28, 56].
8. **Tutelle sur les organes** : suspension du conseil municipal pour 2 mois au plus (art. 186) ;
   dissolution par décret (art. 187) ; délégation spéciale (art. 192) ; suspension du maire pour
   3 mois au plus et révocation par décret (art. 225) ; élection d'un nouveau maire dans les
   60 jours (art. 205 et 235) [1, 4, 57].

Documents produits à chaque étape : bordereau d'envoi, accusé de réception, arrêté d'approbation
ou observations. La loi admet la transmission électronique (art. 74 al. 2), mais le texte qui en
fixe les conditions n'a pas été trouvé : tant qu'il ne l'est pas, le dépôt contre accusé de
réception reste la voie sûre (**à confirmer**).

### 2.6 Compétences transférées

| Article | Domaine | Niveau |
|---|---|---|
| 156 | Action économique (activités agricoles, artisanales, sites touristiques communaux) [58] | source secondaire (citation du texte) |
| 157 | Environnement et ressources naturelles | à confirmer |
| 158 | Planification, aménagement, urbanisme, habitat, dont « la délivrance des certificats d'urbanisme, des autorisations de lotir, des permis d'implanter, des permis de construire et de démolir » [1, 58] | texte lu |
| 160 | Santé, population, action sociale, dont « l'état civil » et « la création, l'entretien et la gestion des cimetières publics » [1, 57] | texte lu (état civil, cimetières) |
| 161 | Éducation, alphabétisation, formation professionnelle | source secondaire |
| 162-163 | Jeunesse, sports, culture, langues nationales | à confirmer |

Fin 2024, deux compétences communales n'avaient pas encore de texte d'application (annexe au projet
de loi de finances 2025) [59]. À actualiser avec la loi de finances 2026 [60].

### 2.7 Plan communal de développement (PCD)

Un guide « nouvelle génération » MINDDEVEL/PNUD, présenté le 16/10/2024, fixe 8 étapes : préparation,
diagnostic participatif, prospective, choix stratégiques, coût et cadrage budgétaire, mise en œuvre
et suivi-évaluation, validation par le conseil, diffusion. Il comporte un volet cartographique (SIG)
[61, 62, 63, 64]. La délibération sur le PCD est soumise à l'approbation préalable du représentant
de l'État (CGCTD, art. 76 al. 2) [1]. Le lien obligatoire entre PCD, cadre de dépenses à moyen terme
et budget est **à confirmer**.

### 2.8 Calendrier politique

- Conseils élus le 09/02/2020 ; mandat prorogé « du 1er juin 2026 au 28 février 2027 » (décret
  n° 2026/166 du 04/05/2026, texte lu), après une première prorogation (décret n° 2024/328 du
  24/07/2024, connu par le visa) [24, 65, 280].
- Double scrutin législatif et municipal le 07/02/2027 (décret n° 2026/345 du 09/11/2026)
  [25, 66] : décret absent de la rubrique « décrets » de prc.cm à la date de lecture ; source
  secondaire [287].
- Élection des maires et adjoints entre février et mars 2027. Décrets non lus.

---

## 3. Finances et fiscalité

### 3.1 Cadre et acteurs

Textes : CGCTD (livre cinquième « Du régime financier des collectivités territoriales »,
art. 372 à 486) [1] ; loi n° 2018/012 du 11/07/2018 (régime financier de l'État et des autres
entités publiques, dont l'art. 2 range les CTD parmi les entités publiques) ; décret n° 2020/375 du
07/07/2020 (règlement général de la comptabilité publique, RGCP) ; décret n° 2021/3352/PM du
17/06/2021 fixant le plan comptable des CTD (non lu, cité en visa) et décret n° 2021/3353/PM du
17/06/2021 fixant la nomenclature budgétaire des CTD (première page lue) ; instruction conjointe
n° 0000929 du 14/09/2023 (en-tête « N° 23/IC/MINFI/MINDDEVEL » ; comptabilité en droits
constatés) ; instruction conjointe n° 000028 du 07/10/2019 sur les pièces justificatives (citée
par l'instruction de 2023, non lue) [9, 55, 60, 67, 68, 278].

| Acteur | Rôle financier |
|---|---|
| Maire | Ordonnateur : prépare le budget, engage, liquide, ordonnance ; émet les titres de recette ; présente le compte administratif [9, 69] |
| Conseil municipal | Vote le budget, ses modifications et le compte administratif [8] |
| Receveur municipal | Comptable : prise en charge, recouvrement, contrôle de régularité, paiement, compte de gestion ; responsabilité personnelle et pécuniaire [9, 70] |
| Contrôleur financier (MINFI) | Visa préalable des engagements ; nommé par le ministre des Finances (CGCTD, art. 436). Lorsqu'une CTD n'en dispose pas, « cette fonction est assurée par le comptable public » (art. 439 al. 7) ; dans les communes autres que les communautés urbaines et communes d'arrondissement, « les comptables font office de contrôleurs financiers » (RGCP, art. 5 al. 6) [1, 9, 69, 71] |
| Préfet | Approuve le budget et le compte administratif [72, 73] |
| DGI — centres de fiscalité locale et des particuliers (CFLP) | Assiette, émission et recouvrement des impôts locaux depuis la loi n° 2024/020 [11, 74] |
| USFL (interne à la commune) | Recense les contribuables, transmet la contribution de la commune au fichier des contribuables au plus tard le 31/01 (circulaire FILOC, pt 10), suit le recouvrement, rapport mensuel [13, 75, 282] |
| FEICOM | Centralise et redistribue les impôts soumis à péréquation ; finance des projets [76, 77, 78] |
| Trésor public | Trésor Pay ; fonds des CTD dans un sous-compte du Compte unique du Trésor [20, 79] |
| Chambre des comptes | Juge les comptes de gestion, audite les communes ; exerce les attributions des tribunaux régionaux des comptes « en attendant » leur mise en place (loi n° 2006/017, art. 67) [80, 81, 294] |

### 3.2 Calendrier budgétaire

| Période | Étape | Qui | Document | Niveau |
|---|---|---|---|---|
| Cadre | Calendrier fixé par l'arrêté conjoint n° 00031/AC/MINDDEVEL/MINFI du 03/03/2021 | MINFI, MINDDEVEL | Arrêté | texte lu [82, 276] |
| ≤ 30/07 et 15/08 N-1 | CDMT validé au plus tard le 30 juillet ; documents transmis à l'organe délibérant au plus tard le 15 août selon l'arrêté, alors que le CGCTD exige la transmission des documents de cadrage « avant le 1er Août » (art. 374) : la loi prime | Exécutif | CDMT | texte lu (arrêté n° 00031, art. 17-18 ; CGCTD, art. 374) [1, 83, 276] |
| ≤ 30/09 N-1 | Débat d'orientation budgétaire, en séance publique, sans vote, à la 3e session ; puis conférences budgétaires du 1er au 15/10 et projet remis aux conseillers au plus tard le 30/11 | Conseil | — | texte lu (arrêté n° 00031, art. 18, 21, 23 ; CGCTD, art. 374) [83, 276] |
| ≤ 15/08 N-1 selon l'arrêté (art. 20) ; en pratique d'août à octobre | Lettre-circulaire conjointe de préparation (ex. 03/10/2023 pour 2024, tardive au regard de l'arrêté ; 11/08/2025 pour 2026) | MINFI, MINDDEVEL | Lettre-circulaire | texte lu [73, 84, 276] |
| Sept. à nov. N-1 | Projet de budget en mode programme, annexes, inventaire du patrimoine cosigné ordonnateur et comptable (exigé pour 2027) | Maire, SG, services, receveur | Projet de budget | source secondaire [72, 73] |
| **≤ 15/12 N-1** | Vote du budget primitif (12 exemplaires) | Conseil | Délibération et budget | texte lu : CGCTD, art. 422 al. 1 ; arrêté n° 00031, art. 24 [1, 72, 84] |
| ≤ 7 jours après le vote | Transmission au préfet | Maire | Bordereau et budget | texte lu : CGCTD, art. 425 [1, 85] |
| ≤ 15 jours | Approbation ; « Passé ce délai, le budget est réputé adopté » | Préfet | Arrêté | texte lu : CGCTD, art. 426 [1, 8, 60] |
| Exercice N | Modifications : autorisations spéciales votées et approuvées « dans les mêmes formes que le budget » (7 jours + 15 jours) ; budget rectificatif dans les mêmes formes ; virements entre programmes par délibération approuvée (art. 378 al. 2) ou, dans la limite de 2 % des crédits de chaque programme, par arrêté de l'exécutif (art. 413) ; virements internes à un programme par décision de l'exécutif (art. 378 al. 3) | Conseil, exécutif, préfet | Délibérations, arrêtés, décisions | texte lu (art. 378, 388, 413, 430) [1] ; articulation des art. 378 et 413 **à confirmer** |
| ≤ 31/03 N+1 (approbation ≤ 30/04) | Adoption du compte administratif ; le compte de gestion, produit à l'ordonnateur pour le 28/02, est soumis au conseil en même temps et doit être concordant ; la séance est présidée par le président de la commission des finances, le maire se retire au moment du vote | Maire, conseil, receveur | Compte administratif, compte de gestion | texte lu : CGCTD, art. 468 al. 1, 474 al. 3, 176 al. 1 ; instruction n° 0000929 [1, 55, 86] |
| ≤ 31/05 N+1 | Dépôt du compte de gestion à la juridiction des comptes (Chambre des comptes, en attendant les tribunaux régionaux des comptes) | Receveur | Compte de gestion et pièces ; amende par mois de retard | texte lu : RGCP, art. 26 al. 1 (« au plus tard le 31 mai de l'exercice suivant ») ; loi n° 2003/005, art. 54 ; loi n° 2006/017, art. 67 ; la variante « fin août » est écartée [9, 81, 87, 88, 294] |

### 3.3 Règles du budget

- Budget unique en deux sections (fonctionnement, investissement), présenté selon la nomenclature
  budgétaire des CTD [60].
- Ratios fixés par la **loi** pour « la commune et la communauté urbaine » : investissement au
  moins 40 % des dépenses totales, fonctionnement au plus 60 % ; « les dépenses de personnel ne
  doivent pas excéder 35% des dépenses de fonctionnement » (CGCTD, art. 417 al. 1) ; région :
  60 % / 40 % / 30 % (al. 2). Les circulaires annuelles ne font que les rappeler. En cas de
  non-respect, le représentant de l'État modifie d'office le budget (art. 427) [1, 84, 89].
- Budget-programme exigé pour les budgets 2026 ; 30 communes pilotes avaient été retenues en 2019
  [73, 90]. La bascule reste « approximative » selon la presse [91].

### 3.4 Circuit — chaîne de la dépense

| Étape | Qui | Document | Contrôle |
|---|---|---|---|
| 1. Besoin | Service demandeur | Demande, bon de commande ou procédure de marché | Crédit disponible |
| 2. Engagement | Maire | Bon d'engagement, contrat | Visa du contrôleur financier, ou du comptable qui en fait office (CGCTD, art. 439 al. 7) [1, 71] |
| 3. Service fait | Service, commission de réception | PV de réception, bordereau de livraison | — |
| 4. Liquidation | Maire | Facture certifiée, décompte | Pièces justificatives (nomenclature de l'instruction conjointe n° 000028 du 07/10/2019, non lue) [55] |
| 5. Ordonnancement | Maire | Mandat de paiement, bordereau d'émission | — |
| 6. Prise en charge | Receveur | Mandat visé ou note de rejet | Contrôle de régularité ; réquisition écrite possible, sauf si le refus de visa est motivé par l'indisponibilité des crédits, l'absence de service fait, le caractère non libératoire du paiement ou l'absence de visa obligatoire du contrôleur financier (RGCP, art. 72 et 160) [9] |
| 7. Paiement | Receveur | Virement, quittance | Comptabilité des paiements |

L'ordonnateur tient la comptabilité des liquidations et ordonnancements ; le comptable celle des
encaissements et paiements [9, 55].

### 3.5 Circuit — chaîne de la recette

**a) Impôts locaux (depuis la loi n° 2024/020 et l'arrêté du 15/05/2026)**

1. L'USFL recense les contribuables (marchés, commerces, immeubles) et transmet la contribution de
   la commune au fichier des contribuables au plus tard le 31 janvier (circulaire FILOC, pt 10)
   [13, 75, 282].
2. Le CFLP fait l'assiette, émet les avis et recouvre (loi n° 2024/020, art. C 4). Paiement
   possible par mobile money ou Trésor Pay [92, 97]. Les codes USSD publiés par la presse viennent d'une source unique : **à confirmer**.
3. Reversements : impôt général synthétique (IGS) versé sur des comptes des communes à CAMPOST
   (10,3 milliards de FCFA pour 2025, source unique : **à confirmer**) ; centimes additionnels
   communaux (CAC) répartis selon le décret n° 2018/3633/PM, art. 6 : 10 % à l'État (frais
   d'assiette et de recouvrement), 20 % au FEICOM (intercommunalité), 70 % aux communes, dont 28 %
   de retenue à la base pour la commune du lieu de recouvrement et 42 % centralisés au FEICOM pour
   péréquation. Répartition reprise par la loi n° 2024/020 (art. C 4, C 122) et la circulaire FILOC
   (pt 303), applicable depuis le 01/01/2025 (texte lu) [76, 93, 97, 282].
4. L'USFL produit un rapport mensuel à l'exécutif ; le receveur comptabilise les reversements
   [10, 94].

La commune n'émet plus de titres pour ces impôts : le transfert de l'émission et du recouvrement à
l'administration fiscale découle de la loi elle-même (art. C 4 al. 1 ; circulaire FILOC, pt 9)
[97, 282]. L'arrêté conjoint du 15/05/2026 (date confirmée par la page officielle du MINFI [284])
n'a pas été trouvé sur les sites officiels : son numéro (« 0043 » ou « 00000043 ») et le contenu de
ses art. 13 et 14, connus par une reproduction sur un site tiers [13], restent **à confirmer**.

**b) Redevances communales (collecte transitoire)**

- La loi fixe une liste limitative de six redevances (art. C 91) : droits d'abattage du bétail,
  droits de fourrière, loyers d'espaces aménagés des marchés, droits sur les permis de bâtir ou
  d'implanter, droits d'occupation des parkings, parcs de stationnement et quais, droit d'accises
  communal sur les activités polluantes. Le chiffre « neuf » de la presse vient du détail de ce
  dernier droit en quatre sous-rubriques. Le communiqué conjoint n° 000006 du 03/03/2025 laisse les
  CTD les collecter « à titre transitoire », « en attendant la mise en place effective des CFLP et
  le déploiement des outils digitaux », sans date de fin (texte lu) [12, 95, 96, 97, 283].
- L'art. C 102 de la loi n° 2024/020 dispose que « Les loyers d'espaces aménagés des marchés sont
  liquidés et collectés par les services fiscaux de l'État » ; il en va de même des droits
  d'abattage (C 94), des droits sur les permis (C 106) et du droit d'accises communal (C 113) [97] :
  la collecte communale n'est donc qu'une tolérance provisoire.
- Circuit : délibération fixant le tarif → liquidation par l'ordonnateur et ordre de recette
  « à partir du système d'information budgétaire et comptable » [55] → prise en charge par le
  receveur → encaissement au comptant par un régisseur ou un agent intermédiaire contre reçu
  [98], ou paiement direct → versement de la régie au receveur → rapprochement.

**c) Transferts** : dotation générale de la décentralisation (DGD), dotations, crédits transférés
par les ministères, FEICOM, coopération décentralisée [60, 99]. La loi de finances fixe chaque année
la fraction des recettes de l'État affectée à la DGD, qui « ne peut être inférieure à quinze pour
cent (15%) » (CGCTD, art. 25 al. 2-3) ; la base est constituée des « recettes budgétaires base
caisse du budget général de l'Etat, nettes des remboursements des crédits TVA », hors emprunts,
dons, recettes d'ordre et recettes affectées (loi n° 2024/020, art. C 149) (texte lu) [1, 97]. La
DGD était sous 5 % en 2025 selon la presse [100, 101].

### 3.6 Panorama des ressources

| Ressource | Qui émet et recouvre | Niveau |
|---|---|---|
| Impôt général synthétique (IGS), créé par la loi n° 2024/020 en remplacement de l'impôt libératoire et du régime simplifié ; libératoire de la patente, de la TVA et de l'IRPP (BIC, BA ; BNC depuis la LF 2026) ; chiffre d'affaires inférieur à 50 M FCFA (30 M pour les professions libérales depuis la LF 2026) | DGI, reversé aux communes | texte lu (art. C 38-C 39 ; circulaire FILOC, pt 137) [74, 97, 102, 281, 282] ; absorption de la taxe d'hygiène et salubrité non retrouvée dans les textes : **à confirmer** |
| Centimes additionnels communaux (CAC) : 10 % du principal de l'IRPP, de l'IS et de la TVA ; 5 % du principal des droits d'accises, de la TSR et des droits d'enregistrement sur la commande publique | DGI, Trésor, FEICOM | texte lu (art. C 82-C 83) [74, 97, 281] |
| Taxe foncière | DGI | source secondaire [74] |
| Taxe de développement local : barème forfaitaire annuel selon le salaire de base (C 86) ; TDL des agents publics et des grandes entreprises centralisée à 100 % pour péréquation (C 122) | Perçue avec l'IRPP, la patente et l'IGS (C 87) | texte lu [281] |
| Redevances, liste limitative de six (art. C 91) : abattage, fourrière, loyers des espaces aménagés des marchés, permis de bâtir ou d'implanter, parkings et quais, droit d'accises communal | Services fiscaux selon la loi (C 94, C 102, C 106, C 113) ; collecte communale à titre transitoire | texte lu [12, 97, 283] |
| Droit de timbre automobile | État ; affecté en totalité à la péréquation, « pour redistribution intégrale aux communes » (C 118, C 122) | texte lu [281] |
| Redevance forestière annuelle (quote-part communale fixée par la loi de finances) | État ; 50 % à la commune de localisation, 50 % à la péréquation (C 116) | texte lu [281] |
| Taxe de séjour ; droit de timbre sur la publicité | Perçus par l'État (C 7) ; taxe de séjour : 20 % à la commune de l'hébergement (C 119) ; publicité : quote-part de 20 %, moitié à la commune du siège, moitié à la péréquation (C 117) | texte lu [281] |
| Droit de timbre local (copies, extraits, légalisations, certifications) | 500 F pour un document A4 au plus, 1 000 F au-delà (C 89) ; mode de collecte (régie ou DGI) **à confirmer** | texte lu [281] |
| Produits du domaine et des services (salles, cimetières, etc.) | Commune | à recenser chez le client |
| DGD, FEICOM, transferts sectoriels | État, FEICOM | source secondaire [60, 77] |

### 3.7 Ordres de grandeur

- FEICOM : 145,1 milliards de FCFA de CAC redistribués aux CTD en 2023 ; budget 2026 de
  367,2 milliards de FCFA [77, 78].
- Transferts aux CTD de 2019 à 2024 : 2 312 milliards de FCFA, en deçà du seuil de 15 % [103].
- Transferts : les chiffres ne se contredisent pas, ils mesurent des périmètres différents.
  292,7 milliards de FCFA = DGD de 2024 (111,8 en 2020, 252,6 en 2023) ; 1 106,22 milliards =
  volume global des ressources transférées aux CTD en 2026 (804,11 en investissement, 302,11 en
  fonctionnement) ; fiscalité transférée en 2026 : 603,59 milliards (485,83 aux communes, 117,76
  aux régions) (document annexe de la LF 2026) [60].
- Recettes propres : 42,7 % des recettes totales des communes en moyenne, sur une période antérieure
  à la loi n° 2024/020 [104]. Ce chiffre ne doit plus servir à dimensionner les recettes.

---

## 4. État civil

### 4.1 Cadre juridique

| Texte | Objet | Statut | Niveau |
|---|---|---|---|
| **Loi n° 2024/016 du 23/12/2024** | Système d'enregistrement des faits d'état civil : registre et fichier national, numéro personnel d'identification unique, actes électroniques, centres spécialisés dans les formations sanitaires, transcription du mariage coutumier | En vigueur ; aucun texte d'application trouvé sur prc.cm (décrets de 09/2023 à 11/2026) ni sur minddevel.gov.cm [14, 105, 106, 287] | texte lu (copie certifiée conforme de la Présidence) ; date du 23/12/2024 confirmée (« Yaoundé, le 23 DEC 2024 ») : le 12/12/2024 d'une base [107] est erroné |
| Ordonnance n° 81/02 du 29/06/1981 | Ancien régime | **Abrogée en ses aspects relatifs à l'état civil** : « Sont abrogées, toutes dispositions antérieures contraires, notamment celles de l'ordonnance n°81-02 du 29 juin 1981 [...], modifiée et complétée par la loi n° 2011/011 du 06 mai 2011, en ses aspects relatifs à l'état civil » (loi n° 2024/016, art. 129) ; ses dispositions sur l'état des personnes (conditions du mariage, nom) restent en vigueur [14, 108, 109] | texte lu |
| Loi n° 2011/011 du 06/05/2011 | Centres principaux et secondaires, création du BUNEC, délais | **Abrogée** avec l'ordonnance « en ses aspects relatifs à l'état civil » (loi n° 2024/016, art. 129) [14, 110, 111] | texte lu |
| Décret n° 2013/031 du 13/02/2013 | Organisation du BUNEC : établissement public administratif (art. 2) « placé sous la tutelle technique du ministère en charge des collectivités territoriales décentralisées et sous la tutelle financière du ministère en charge des finances » (art. 3) | En vigueur à défaut du décret présidentiel prévu par l'art. 104 de la loi n° 2024/016, qui confie la gestion, la supervision, la régulation, le contrôle et l'évaluation de l'état civil à « un organisme » sans le nommer ; aucun nouveau décret trouvé (**à confirmer**) [14, 112] | texte lu (reproduction Camerlex) |
| CGCTD, art. 160 et 212 | « l'état civil » figure parmi les compétences transférées aux communes (art. 160) ; « Le Maire et ses Adjoints sont officiers d'état civil » (art. 212). Les officiers sont placés « sous l'autorité du Ministre chargé de l'état civil » (loi n° 2024/016, art. 98 al. 1) et exercent « sous le contrôle du Procureur de la République » (art. 91 al. 3) | En vigueur [1, 6, 14] | texte lu |

L'état civil est donc une **compétence transférée aux communes, exercée dans un cadre fixé par
l'État**. Le numéro personnel d'identification attribué à la naissance est appelé « UPIN » dans les
sources anglophones [113, 114]. Son nom officiel est « Numéro d'Identification Personnel Unique »,
en abrégé « NIPU » : il « est généré et attribué à chaque personne à l'enregistrement de sa
naissance dans le fichier national de l'état civil » (loi n° 2024/016, art. 3 et 81 al. 1) [14].
Il ne faut pas le confondre avec le NIU, identifiant fiscal de la DGI.

### 4.2 Acteurs et centres

| Acteur | Rôle |
|---|---|
| Maire et adjoints | Officiers d'état civil du centre principal ; reçoivent les déclarations, signent les actes, célèbrent les mariages [6] |
| Secrétaire d'état civil | Assiste l'officier, qui est assisté « d'un (01) ou de plusieurs secrétaires d'état civil » (loi n° 2024/016, art. 99) ; signe avec lui les actes de naissance et de décès [14, 111, 115] |
| Officier de centre secondaire ou spécialisé | Désigné « par arrêté du Ministre chargé de l'état civil pour un mandat de cinq (05) ans renouvelable » (loi n° 2024/016, art. 93 al. 1) : en pratique le ministre du MINDDEVEL (arrêtés de 2026 visant la loi) ; « allocation mensuelle » fixée par un texte particulier (art. 103) ; intérim par un adjoint au maire en cas de vacance (art. 93 al. 3) [14, 111, 116, 285] |
| Formation sanitaire | Déclare les naissances et les décès survenus dans l'établissement dans les 30 jours (loi n° 2024/016, art. 11 al. 2 et 22 al. 1) ; centres spécialisés créés par arrêté dans les formations de 1re à 4e catégorie, « uniquement compétents pour l'enregistrement des naissances et des décès » qui y surviennent (art. 87) [14, 117, 118] |
| Procureur, tribunal de première instance | Cote et paraphe des registres, visa de clôture, contrôle des officiers (art. 91 al. 3), réquisitions pour les naissances déclarées de 90 jours à 12 mois, jugements déclaratifs, supplétifs, rectificatifs et reconstitutifs [14, 108, 119] |
| BUNEC | Fournit les registres, contrôle les centres, tient le fichier national, conçoit les logiciels SIGEC et SANEC ; fournit le certificat électronique qualifié des actes électroniques (art. 34). La loi parle d'« un organisme » chargé de l'état civil, à organiser par décret présidentiel (art. 104) [14, 22, 112] |

Nombre de centres : chiffres officiels du BUNEC au 11/09/2024 : 2 923 centres sur le territoire,
dont 374 centres principaux et 2 549 centres secondaires (1 901 fonctionnels, 648 non fonctionnels,
surtout faute de personnel) (texte lu) [286]. Le directeur général du BUNEC cite pour 2026 432
centres principaux (dont 49 à l'étranger), 2 439 secondaires et 149 spécialisés [120] (source
secondaire) ; le plan stratégique 2025-2029 parle de 2 886 centres [121]. Beaucoup de centres
secondaires ne fonctionnent pas [118, 122].

### 4.3 Circuit — les registres (pratique des centres non informatisés)

1. Trois catégories de registres : naissances, mariages, décès [108].
2. Depuis 2011, chaque catégorie compte trois registres à souche, cotés et paraphés par le président
   du tribunal, fournis par le BUNEC [110, 112].
3. Un acte occupe une page à souche : l'original reste au registre, un volet est remis au déclarant.
4. Clôture au 31/12 par l'officier et le secrétaire ; registres des centres secondaires transmis au
   centre principal dans les 15 jours ; registres du centre principal et des centres rattachés
   transmis au procureur « au plus tard le 31 janvier de l'année suivante » (loi n° 2024/016,
   art. 72) [14, 108].
5. Répartition dans les 3 mois, après visa : 1er exemplaire au centre principal « aux fins de
   conservation, d'archivage et de délivrance des copies », 2e au BUNEC, 3e au greffe du tribunal
   (art. 72). Un centre entièrement informatisé est dispensé de registres (art. 70 al. 2)
   [14, 110, 123].
6. Faiblesse constatée : « non-transmission systématique des registres » au BUNEC [121].

### 4.4 Circuit — déclaration de naissance

| Étape | Qui | Document | Délai | Niveau |
|---|---|---|---|---|
| 1 | Formation sanitaire | Déclaration de naissance | 30 jours : le responsable « est tenu de déclarer la naissance dans les trente (30) jours suivant l'accouchement » (loi n° 2024/016, art. 11 al. 2) | texte lu [14, 117] |
| 2 | Parents (naissance hors établissement ou non déclarée) | Déclaration au centre du lieu de naissance, pièces d'identité | **90 jours** « suivant l'accouchement » (art. 10 al. 1) ; 60 jours supplémentaires pour les parents si la formation sanitaire n'a pas déclaré (art. 11 al. 3) | texte lu [14, 113, 114] |
| 3 | Secrétaire d'état civil | Rédaction dans le registre, ou saisie dans le SIGEC | — | source secondaire [22] |
| 4 | Officier et secrétaire | Signature | — | source secondaire (citation du texte) [111] |
| 5 | Usager | Remise de l'acte ; gratuité de la déclaration, de l'enregistrement, de l'original et de la copie initiale issue du fichier national (loi n° 2024/016, art. 5 al. 2) | — | texte lu [14, 114, 124] |
| 6 | BUNEC | Intégration au fichier national, attribution du NIPU « à l'enregistrement de sa naissance dans le fichier national » (art. 81 al. 1) | — | texte lu [14, 113] |

**Hors délai** : de 90 jours à 12 mois, la naissance « peut être enregistrée par l'officier d'état
civil dans les douze (12) mois suivant l'accouchement, sur réquisition du Procureur de la
République » (ou du sous-préfet si le tribunal est éloigné) (loi n° 2024/016, art. 12) ; au-delà de
12 mois, il faut un **jugement déclaratif** (art. 13 et 61), rendu dans les 6 mois au plus
(art. 64). Le « jugement supplétif » de l'usage courant désigne, dans la loi, le jugement qui
remplace un acte ayant existé (art. 3) [14]. Circuit du jugement : requête au tribunal
(souvent avec un certificat de non-inscription), audience, jugement transcrit par l'officier dans le
registre [125, 126, 127]. En avril 2024, des audiences foraines visaient 80 000 élèves ;
48 232 jugements favorables ont été rendus [118, 128]. Environ 1,6 million d'écoliers sans
acte ont été recensés en 2022-2023 [118].

### 4.5 Circuit — mariage civil

| Étape | Qui | Document | Délai |
|---|---|---|---|
| 1 | Futurs époux | Dossier (pièces d'identité, actes de naissance, certificats, témoins) ; liste propre à chaque commune | — |
| 2 | Officier | Publication de la déclaration d'intention de mariage par affichage au centre et, le cas échéant, sur le site internet de la commune ; avis aux centres de naissance et de domicile | Déclaration « au moins trente (30) jours avant la célébration » ; célébration « à l'expiration du délai de trente (30) jours après la publication » (loi n° 2024/016, art. 16, 17, 46 al. 2) [14, 108] |
| 3 | Toute personne ayant qualité | Opposition « oralement, par écrit ou par voie électronique » ; l'officier sursoit et transmet au président du tribunal de première instance, qui statue « dans le délai de dix (10) jours » (art. 42-44) | Pendant la publication et jusqu'à la célébration [14, 129, 130] |
| 4 | Procureur | Dispense « totale ou partielle » « pour des motifs graves requérant la célérité » ; aucune dispense si une opposition a été formulée (art. 18-20) | — [14, 129] |
| 5 | Officier | Célébration, acte contresigné par les parties ; l'acte indique la forme du mariage (polygamie ou monogamie) et le régime des biens (art. 41) | — [14, 131] |
| 6 | Officier | Avis de mention marginale aux centres de naissance des époux | 15 jours (régime de 1981) ; la loi de 2024 impose la transmission de toute décision modifiant un acte à l'officier compétent, avec copie au BUNEC, « dans un délai de trente (30) jours » (art. 36 al. 5) ; règle propre au mariage civil non trouvée : **à confirmer** [14, 132] |

La loi de 2024 reprend la publication, l'opposition et la dispense (art. 16-20, 42-46) ; la
célébration a lieu devant l'officier du lieu de naissance ou de résidence de l'un des futurs époux
(art. 46 al. 1) [14]. Des mariages collectifs célébrés sans publication sont menacés d'annulation
[133]. La transcription du mariage coutumier (art. 49-50) intervient après un délai d'opposition de
30 jours « suivant la demande de transcription », à l'expiration de 30 jours après la publication,
avec mention en marge des actes de mariage et de naissance (texte lu) [14, 134, 135].

### 4.6 Circuit — décès

Déclaration par un proche « dans les quatre-vingt-dix (90) jours », « attestée par deux (02)
témoins » (loi n° 2024/016, art. 21) ; dans un établissement sanitaire ou pénitentiaire, le
responsable déclare dans les 30 jours, puis la famille dispose de 60 jours (art. 22). L'officier
dresse l'acte et avise le BUNEC pour la mention marginale [14, 108, 136, 137]. Moins de 10 % des décès seraient
enregistrés [138, 139].

### 4.7 Copies et extraits

- Demande au guichet, recherche manuelle dans le registre, copie, signature de l'officier, timbres
  [140].
- Montants rapportés : timbre fiscal 1 000 F et timbre communal 500 F, soit 1 500 F ; 1 500 à
  2 000 F selon les communes ; intermédiaires à partir de 2 000 F [140, 141, 142].
- Montants légaux (texte lu) : la loi n° 2024/016 dispose que la délivrance des copies et extraits
  « donne lieu à la perception d'un droit dont le montant est fixé par la législation et la
  réglementation relatives au timbre » (art. 5 al. 3) et ne prévoit aucun droit communal ; le
  timbre de dimension est de 1 500 F quel que soit le format (CGI, art. 547), ce que donnait déjà
  la source [173] ; la loi n° 2024/020 remplace le timbre communal de la loi n° 2009/019 par un
  droit de timbre local de 500 F pour un document A4 au plus (1 000 F au-delà), applicable à « la
  copie ou l'extrait d'acte d'état civil » (art. C 89) [14, 97, 281]. Son mode de collecte (régie
  ou DGI) reste **à confirmer** auprès du receveur.
- Dans un centre informatisé, l'acte s'imprime « en quelques secondes » [143] ; dans l'Est, le
  PNUD rapporte un passage d'environ 45 à 15 minutes par acte [144].

### 4.8 Rectification, reconstitution, mentions marginales

La rectification et la reconstitution d'un acte relèvent du juge (art. 22-23 de l'ordonnance de
1981). Les mentions marginales sont portées et signées par l'officier ; avis au centre de
conservation sous 15 jours [115, 119, 132]. Loi n° 2024/016 : rectification, reconstitution et
déclarations tardives seulement « en vertu d'un jugement rectificatif, reconstitutif ou
déclaratif » (art. 58), jugement rendu dans les 6 mois au plus (art. 64) ; toute décision modifiant
un acte est transmise à l'officier avec copie au BUNEC dans les 30 jours (art. 36 al. 5) ; la
mention est « portée d'office ou à l'initiative de toute partie intéressée » (art. 66 al. 2)
(texte lu) [14].

### 4.9 Informatisation conduite par le BUNEC

- Schéma directeur d'informatisation validé en septembre 2018 [145].
- Logiciels du BUNEC : **SIGEC** (saisie des faits) et **SANEC** (reprise des registres anciens)
  [22].
- Déploiements : 8 communes de l'Extrême-Nord avec le PNUD [145] ; Yaoundé 1er (novembre 2025)
  [146] ; Dschang (17/12/2025) [22] ; Garoua II et Bikok (28/03/2025, source unique, **à
  confirmer**) [147] ; Est (Bertoua, Batouri) en 2026 [144].
- Plan stratégique de modernisation 2025-2029 (PSMSEF) [121].
- Avancement : 60 centres principaux sur 432 (13,9 %) ; 64 au bilan 2025. Besoin de financement :
  52 milliards de FCFA (environ 91 M USD) [15, 16, 148].
- La loi de 2024 donne aux actes électroniques la même valeur que les actes papier et prévoit
  l'automatisation avec signature numérique dans le système national [149, 150, 151] :
  équivalence et « même force probante » (art. 29 al. 3) ; actes établis « au moyen d'un certificat
  électronique qualifié mis à la disposition par l'organisme en charge de la gestion de l'état
  civil » (art. 34) ; procédés automatisés (art. 80) ; centre entièrement informatisé dispensé de
  registres (art. 70 al. 2) ; actes des opérations pilotes valides (art. 126) (texte lu) [14].

**Conséquence** : un acte tiré d'un logiciel communal n'a aucune valeur juridique. Les actes « sont
contenus soit dans les registres d'état civil, soit dans le fichier national » (art. 30) ; toute
inscription ailleurs expose à des dommages et intérêts et à des sanctions pénales (art. 36 al. 7,
74, 115) ; les « bases de données d'état civil communales » sont tenues et exploitées par
l'organisme en charge de la gestion de l'état civil (art. 78 al. 2-3). Le NIPU, le fichier national
et le logiciel relèvent du BUNEC ; la rectification relève du juge [14, 22, 105, 110]. La possibilité, pour une commune, de connecter un logiciel de gestion au
SIGEC n'est évoquée par aucune source, ni par la loi de 2024 : **à confirmer** avec le BUNEC.

---

## 5. Services aux usagers et urbanisme

### 5.1 Les cinq actes d'urbanisme

Base : loi n° 2004/003 du 21/04/2004 régissant l'urbanisme ; décret n° 2008/0739/PM du 23/04/2008
fixant les règles d'utilisation du sol et de la construction (numéro confirmé sur la copie du PSSFP,
la reproduction de FAOLEX et les visas du décret n° 2014/1005/PM ; le PDF de FAOLEX cité jusqu'ici
[152] est en réalité le décret n° 2008/0738/PM sur l'aménagement foncier) (texte lu) [17, 18, 152,
288, 289]. La délivrance de ces actes est une compétence transférée aux communes (CGCTD, art. 158 :
« la délivrance des certificats d'urbanisme, des autorisations de lotir, des permis d'implanter,
des permis de construire et de démolir » ; art. 241 pour les communautés urbaines) [1, 153].

| Acte | Délivré par | Délai | Issue faute de réponse | Validité | Niveau |
|---|---|---|---|---|---|
| Certificat d'urbanisme | Maire ; la loi prévoit l'avis technique des services de l'urbanisme de l'État (art. 102), mais le décret le rend facultatif (« peut requérir éventuellement ») et le limite à 72 heures (art. 6) | 15 jours après dépôt (art. 7 du décret) | — | 6 mois par défaut ; durée plus longue possible, « en aucun cas » plus d'un an (art. 9) ; une seule prorogation de 6 mois, demandée un mois au moins avant l'expiration (art. 12) | texte lu [17, 18, 154] |
| Permis d'implanter | Maire | 15 jours ; affichage en mairie « dans les cinq (5) jours » (art. 18) | Réputé acquis à l'issue des 15 jours (art. 19) | 1 an | texte lu [18, 155, 156] |
| Permis de construire | Maire | 45 jours après dépôt | Réputé acquis | 2 ans si les travaux ne commencent pas | texte lu (décret n° 2008/0739/PM) [17, 18, 19, 157] |
| Permis de démolir | Maire | 45 jours | Réputé acquis « si à l'issue du délai de quarante cinq (45) jours, aucune décision de rejet n'a été notifiée » (art. 41) | 1 an (art. 42) | texte lu (loi, art. 114-115 ; décret, art. 35-42) [17, 18] |
| Certificat de conformité | Maire | 45 jours après le dépôt de la déclaration d'achèvement (art. 49), déposée dans les 30 jours de la fin des travaux (art. 45) avec un plan de récolement (art. 46) ; avis des sapeurs-pompiers et du LABOGENIE pour les établissements recevant du public et les immeubles de grande hauteur (art. 48) | Refus motivé dans le même délai | — | texte lu (décret, art. 45-49 ; loi, art. 121) [17, 18] |

Critère qui distingue le permis d'implanter du permis de construire : le permis d'implanter « est
délivré pour des constructions : sommaires ; précaires ; temporaires », ainsi que pour les
constructions sur les dépendances du domaine national (sauf réserves foncières et zones non
aedificandi) ; il ne vaut pas présomption de propriété (loi n° 2004/003, art. 105). Le permis de
construire reste exigé « même si [la construction] ne comporte pas de fondation » (art. 107)
(texte lu) [17, 158].

### 5.2 Circuit — permis de construire

| Étape | Qui | Document | Délai ou coût |
|---|---|---|---|
| 0. Préalables | Demandeur, géomètre, conservation foncière, commune | Plan de masse et de situation, certificat de propriété, certificat d'urbanisme | Plusieurs semaines ; données de Douala de 2015 [159, 160] |
| 1. Dépôt | Demandeur | Dossier en cinq exemplaires : demande timbrée, certificat d'urbanisme, certificat de propriété de moins de six mois, devis descriptif, quantitatif et estimatif, plan de masse et de situation, plans d'exécution, système d'assainissement (décret, art. 25) ; avis de dépôt affiché en mairie dans les 15 jours (art. 27) | Timbre fiscal : 1 000 F sur la fiche de Douala, tarif périmé ; montant légal 1 500 F (CGI, art. 547) [18, 159, 281] |
| 2. Récépissé | Service de l'urbanisme | Récépissé de dépôt | — |
| 3. Instruction | Service technique ; commission d'examen du permis de construire présidée par le maire (rapporteur : responsable local de l'urbanisme ; habitat, environnement, LABOGENIE, sapeurs-pompiers, ordres professionnels), décisions à la majorité simple consignées dans un PV (décret, art. 30-31) | Rapport, avis | [18, 161] |
| 4. Paiement | Demandeur → administration fiscale | Quittance | 1 % de la valeur de la construction, sur devis estimatif approuvé par les services techniques communaux ; droits recouvrés par l'administration fiscale, dont le paiement « conditionne la délivrance du permis de construire » ; amende de 30 % pour travaux sans paiement préalable (loi n° 2024/020, art. C 104 à C 106, texte lu) [97, 159, 162] |
| 5. Décision | Maire | Arrêté de permis ou refus motivé | 45 jours, sinon réputé acquis [18, 19] |
| 6. Affichage | Bénéficiaire | Panneau de chantier : objet et nature de la construction, intervenants, numéro et date du permis (art. 33 réécrit par le décret n° 2014/1005/PM du 21/05/2014) | Pendant les travaux [157, 289] |

Le décret exige « un certificat de propriété datant de moins de six (6) mois ou un acte du Ministre
chargé des domaines en tenant lieu » (art. 25), pas un titre foncier au sens strict ; sur le
domaine national non titré, c'est le permis d'implanter qui s'applique (loi n° 2004/003, art. 105
al. 2) (texte lu) [17, 18, 159].

### 5.3 Démarches courantes à la mairie

| Démarche | Pièces | Coût observé | Qui signe | Niveau |
|---|---|---|---|---|
| Copie certifiée conforme | Original et photocopie | 200 à 500 F par document ; plus pour un acte de naissance ; montant légal : droit de timbre local de 500 F (loi n° 2024/020, art. C 89) | Maire ou adjoint (ou sous-préfet) | à confirmer (signataire) ; texte lu (droit) [163, 164, 281] |
| Légalisation de signature | Signature en présence de l'agent, pièce d'identité | 500 à 1 000 F ; en mairie, droit de timbre local de 500 F (art. C 89, qui vise « la légalisation ou certification matérielle de signature ou de document ») | Compétence contestée : maire ou sous-préfet ; l'art. C 89 suppose que les communes légalisent, le décret n° 2008/377 n'a pas été lu | **à confirmer** [163, 165, 281] |
| Certificat de domicile | CNI, justificatif de domicile, plan de localisation | Douala : 1 500 F + 500 F, ce qui correspond aux montants légaux actuels (CGI, art. 547 ; loi n° 2024/020, art. C 89) ; Yaoundé : 1 000 F + 200 F, tarif périmé | Officier d'état civil, maire | texte lu (montants légaux) [164, 166, 281] |
| Certificat de résidence | Distinct du certificat de domicile ; exigé pour le mariage | Non trouvé | Mairie, commissariat ou sous-préfecture | source secondaire [167] |
| Certificat de vie (pensionnés CNPS) | Formulaire CNPS légalisé en mairie ; campagne du 01/10 au 31/12 (circulaire de 2018) | Non trouvé | Maire | source secondaire [168, 169, 170] |
| Déclaration de manifestation publique | Déclaration signée, déposée « au moins sept jours » avant, contre récépissé, pour les cortèges et défilés (loi n° 90/055, art. 6-7, d'après la presse) | Gratuit | **Sous-préfet**, pas le maire (loi n° 90/055 du 19/12/1990) ; l'occupation temporaire des rues et places relève du maire (loi n° 2004/003, art. 119 al. 2 ; CGCTD, art. 158 et 220) | source secondaire [171, 172] |

Les tarifs reposent sur des timbres fiscaux et communaux ; ils varient d'une commune à l'autre et
font l'objet de surfacturations [173], alors que la loi fixe désormais le timbre de dimension
(1 500 F, CGI, art. 547) et le droit de timbre local (500 F, loi n° 2024/020, art. C 89) [281].

### 5.4 Hygiène, salubrité et police municipale

- Le maire exerce la police municipale (CGCTD, art. 216 à 224 ; substitution du représentant de
  l'État, art. 222 et 227) [1]. Le décret n° 2022/354 du 09/08/2022 (texte lu : art. 2 al. 2, 4
  al. 2, 5 al. 2, 24 al. 2) en fixe les modalités :
  agents non armés, sous l'autorité du maire, qui constatent les contraventions par procès-verbal
  [174, 175, 176].
- La taxe d'hygiène et de salubrité serait intégrée à l'IGS collecté par la DGI [74] : absorption
  non retrouvée dans la loi n° 2024/020, **à confirmer**.
- Barème des amendes d'hygiène : aucun texte national lu n'en fixe. Le décret n° 2022/354 dit
  seulement que les agents « infligent les amendes prévues à cet effet » (art. 4 al. 3) ; pour les
  empiètements sur le domaine communal, un arrêté du maire fixe les amendes (décret
  n° 2008/0740/PM, art. 19 al. 2) ; pour les constructions sans permis, la sanction pécuniaire est
  « proportionnelle à l'état d'avancement des travaux » (même décret, art. 10) [174, 290].
- Circuit type (reconstitué, à valider avec la mairie) : arrêté municipal → tournée de contrôle →
  procès-verbal → mise en demeure → amende ou fermeture → encaissement → contentieux.

---

## 6. Patrimoine, domaine et équipements marchands

- **Domaine** : les domaines public et privé d'une CTD « sont constitués de biens meubles et
  immeubles acquis à titre onéreux ou gratuit » (CGCTD, art. 57) [1]. Le domaine public communal
  comprend notamment rues, places, marchés, cimetières et voies d'intérêt local [177].
  L'inaliénabilité, posée par la loi de 1974, n'est pas reprise dans le CGCTD (art. 57 : composition
  des domaines ; art. 58 : le conseil statue sur la gestion des biens) : **à confirmer** dans le
  régime domanial général [1, 31].
- **Marchés et boutiques** : loyers des espaces aménagés maintenus par la loi n° 2024/020 ;
  identiques pour tous, seule la superficie les différencie, selon une grille légale de 5 000 à
  70 000 F par mois (art. C 100) ; collecte communale transitoire « selon les canaux habituels »
  [96, 97]. L'obligation d'un contrat et l'interdiction de la sous-location sont posées par la loi
  elle-même : « Un contrat est obligatoirement établi entre la commune et l'occupant permanent de la
  boutique ou du stand » ; « Toute sous-location est formellement interdite », sous peine d'une
  amende de 200 % des droits dus (art. C 99) ; scellés après une mise en demeure de 15 jours
  (art. C 100 al. 2) (texte lu). Le décret de 2002 qui le prévoyait déjà [178] n'est plus utile.
- **Droits de place** : 100 à 500 F par jour sous la loi n° 2009/019 (abrogée) ; ils ne figurent
  plus dans la liste limitative des redevances (loi n° 2024/020, art. C 91) ; les vendeurs
  occasionnels qui occupent un espace aménagé paient le loyer d'espace aménagé (art. C 97) ; la
  vente sur les trottoirs hors marchés « demeure interdite » (art. C 101) [97, 98].
- **Gares routières, abattoirs, fourrière, parkings, quais** : redevances maintenues, avec des
  plafonds légaux (abattage : 2 500 F par bovin, art. C 93 ; fourrière, art. C 96 ; gare routière :
  250 F par chargement, parking : 100 F par heure, art. C 108 ; paiement d'avance contre quittance
  électronique, art. C 109) ; compétence : CGCTD, art. 156 ; mode de gestion (régie ou délégation)
  non documenté [1, 97, 162].
- **Cimetières** : compétence transférée (« la création, l'entretien et la gestion des cimetières
  publics », CGCTD, art. 160) ; délibération du conseil sur leur création ou agrandissement
  (art. 168) ; police des inhumations (art. 218) [1]. Tarifs et concessions : aucune source trouvée,
  à collecter auprès de la mairie.
- **Circuit type « location d'une boutique »** (reconstitué, à valider) : demande du commerçant →
  vérification de disponibilité → attribution par le maire (tarif voté) → contrat signé
  (obligatoire) → avis de loyer mensuel → paiement à la régie contre quittance → relance des
  impayés → mise en demeure de 15 jours, puis scellés → résiliation.
- **Inventaire** : la circulaire de préparation des budgets 2027 exige un inventaire du patrimoine
  cosigné par l'ordonnateur et le comptable [72].

---

## 7. Commande publique

Base : décret n° 2018/366 du 20/06/2018 portant Code des marchés publics (texte lu) ; décret
n° 2018/0002/PM du 05/01/2018 sur la passation électronique des marchés (art. 1 et 34, texte lu).
Le maire est maître d'ouvrage [179, 180, 291]. Modifications depuis 2018 : **à confirmer**.

| Étape | Qui | Document | Niveau |
|---|---|---|---|
| 1. Programmation | Maire, services | Plan de passation des marchés, aligné sur le budget | source secondaire [181] |
| 2. Publication | Maître d'ouvrage | Avis d'appel d'offres sur **COLEPS**, obligatoire dès 2025 pour les régions, les communautés urbaines et les communes d'arrondissement des chefs-lieux de région, à partir de 2027 pour les autres communes (usage facultatif en 2025-2026) (arrêté n° 0333/A/MINMAP/CAB du 27/12/2024, art. 2-3, cité par le MINMAP ; arrêté non lu) | source secondaire [21, 182, 292] |
| 3. Ouverture et évaluation | Commission interne de passation ; à défaut, commission départementale auprès du préfet, où un représentant de la commune siège « avec voix délibérante » ; proposition d'attribution sous 21 jours ouvrables | PV d'ouverture, rapport d'analyse | texte lu (décret n° 2018/366, art. 10, 13, 18) [179, 183, 184] |
| 4. Seuil | — | Commissions saisies pour les marchés « au moins égaux à cinq (05) millions » (art. 9) ; en dessous, bons de commande administratifs, hors champ du Code (art. 3 al. 3 a) ; la lettre-commande est un marché de 5 M à moins de 50 M FCFA (art. 5 q) | texte lu [179, 181, 183] |
| 5. Attribution, signature | Maire | Décision d'attribution, marché | source secondaire [179] |
| 6. Exécution | Maître d'œuvre | Ordres de service, décomptes, réception | à confirmer |
| 7. Régulation | ARMP | Recours, audits, sanctions | source secondaire [185, 186] |

Une circulaire du MINMAP du 19/02/2026 annoncerait une « tolérance zéro » pour les procédures hors
COLEPS [187] : **à confirmer**. Le projet de digitalisation lui-même sera probablement un marché
public de la commune.

---

## 8. Courrier et archives

### 8.1 Circuit — courrier et parapheur

L'organigramme-type place un « Bureau d'ordre et du courrier » sous le secrétaire général :
rattachement confirmé sur les annexes 1 à 3 de l'arrêté (communes, communes d'arrondissement,
communautés urbaines) ; c'est l'« Unité documentation et archives » qui relève du service des
affaires générales (texte lu) [34]. Une mairie étudiée distingue trois bureaux : arrivée, transmission et suivi,
départ [188].

Circuit type (reconstitué, à valider avec la mairie) :

1. Réception et cachet d'arrivée.
2. Enregistrement au registre : numéro d'ordre, date, expéditeur, objet.
3. Transmission au SG, qui **impute** le courrier à un service.
4. Traitement par le service.
5. Projet de réponse au **parapheur** : visa du chef de service, puis du SG.
6. Signature du maire ou de l'adjoint délégataire.
7. Enregistrement au départ, expédition.
8. Classement et archivage.

### 8.2 Archives

- **Loi n° 2024/001 du 24/07/2024** régissant les archives : archives publiques « inaliénables,
  insaisissables, intangibles et imprescriptibles » ; délais de communication ; 18 mois pour se
  mettre en conformité, sans point de départ explicite (art. 55) [189, 190, 191, 293]. Elle abroge
  la loi n° 2000/010 (art. 57 : « notamment celles de la loi n° 2000/010 du 19 décembre 2000
  régissant les archives ») ; elle impose aux CTD un service de préarchivage (art. 14) ; les
  registres de l'état civil sont communicables après 100 ans (art. 22) (texte lu) [293].
- « Intangibles » interdit d'altérer un document ; l'élimination réglementée des archives à
  l'échéance de leur durée de conservation reste possible (art. 15). Les CTD doivent garantir
  l'intégrité des documents électroniques ; la gestion des archives électroniques et la valeur
  d'une copie numérique sont renvoyées à un texte réglementaire (art. 17 et 19) : règles de tri,
  durées de conservation et statut du décret n° 2001/958/PM **à confirmer** [293].
- État constaté : environ la moitié des souches d'actes d'état civil est inexploitable selon le
  BUNEC ; documents introuvables ; archives mal entretenues ; incendies [192, 193, 194, 195].
- Aucune politique de conservation des données des plateformes d'e-gouvernement n'a été trouvée par
  une enquête de 2024 [196].

---

## 9. Personnel et paie

### 9.1 Statut du personnel

- Le CGCTD prévoit un statut de la fonction publique locale : « L'Etat met en place une fonction
  publique locale dont le statut est fixé par un décret du Président de la République » (art. 22
  al. 3) ; d'ici là, « les modalités de gestion du personnel obéissent aux mécanismes actuellement
  en vigueur » (art. 498) [1]. Un projet a été examiné en juillet 2020 ; aucune signature n'a été
  retrouvée [197]. Statut **à confirmer** auprès du MINDDEVEL.
- En attendant, le personnel communal relève du Code du travail (loi n° 92/007 du 14/08/1992) :
  « Le Maire recrute, suspend et licencie le personnel régi par la législation du travail et les
  conventions collectives » (CGCTD, art. 209) [1, 198]. Le décret n° 82/100 du 03/03/1982 n'est pas
  un statut du personnel communal : il modifie le décret n° 78/484 du 09/11/1978 « fixant les
  dispositions communes applicables aux Agents de l'Etat relevant du Code du Travail », que
  l'arrêté n° 00136 vise pour les emplois communaux (portée exacte **à confirmer**) [34, 295].
- Trois populations aux règles différentes : agents recrutés par la commune ; fonctionnaires de
  l'État détachés ou mis à disposition ; receveur municipal, comptable public nommé par les
  ministres, qui peut être un agent de l'État ou un agent communal (CGCTD, art. 439) [1, 5, 50].
- Les emplois suivent les tableaux-types de l'arrêté n° 00136 du 24/08/2009, que chaque commune
  adapte [34].
- Aucune statistique nationale sur les effectifs communaux n'a été trouvée.

### 9.2 Circuit — recrutement (reconstitué, à valider)

| Étape | Qui | Document | Contrôle |
|---|---|---|---|
| 1. Besoin | Chef de service, SG | Note de besoin rattachée à un emploi du tableau-type | Emploi prévu à l'organigramme |
| 2. Crédit | Service financier | Vérification de la ligne « personnel » | Plafond légal de 35 % des dépenses de fonctionnement (CGCTD, art. 417) [1, 84] |
| 3. Autorisation | Conseil municipal | Délibération autorisant le recrutement (arrêté n° 00136, art. 5) | Approbation préalable du représentant de l'État pour « le recrutement du personnel » (CGCTD, art. 76 al. 1) ; à partir de la 7e catégorie, approbation du ministre (arrêté n° 00136, art. 5 al. 2) [1, 7, 34] |
| 4. Engagement | Maire | Arrêté ou contrat de travail | Visa du contrôleur financier [71] |
| 5. Prise de service | Agent, service du personnel | PV, dossier individuel | — |
| 6. Affiliation | Service du personnel | Immatriculation à la CNPS | — |
| 7. Transmission | Maire | Acte au préfet | Contrôle de légalité [7] |

### 9.3 Circuit — paie mensuelle

Collecte des variables (présences, primes, avances) → calcul des états de solde → engagement,
liquidation et mandat collectif par le maire → visa du contrôleur financier → prise en charge et
paiement par le receveur → reversement des retenues (CNPS, DGI) → déclarations annuelles
[9, 71]. L'IRPP retenu est reversé « au plus tard le 15 du mois suivant », avec la déclaration
(DIPE) (CGI, art. 82-83) ; le CFC et la redevance audiovisuelle, « dans les vingt premiers jours du
mois » selon leurs textes d'origine ; délais de la CNPS **à confirmer** [281].

**Retenues et charges** (lues dans le Code général des impôts, édition officielle 2026, qui reproduit
en annexe le décret CNPS n° 2016/072, la loi n° 77/10 modifiée et l'ordonnance n° 89/004) [281] :

- CNPS : pension 4,2 % salarial et 4,2 % patronal, plafond de 750 000 F par mois ; prestations
  familiales 7 % ; accidents du travail 1,75 %, les CTD étant en groupe A (décret n° 2016/072,
  art. 2-4, 8 et annexe) ;
- IRPP 10, 15, 25 et 35 %, après frais professionnels de 30 % (plafonnés à 4 800 000 F par an),
  cotisations de retraite et abattement de 500 000 F par an ; pas de retenue sous 62 000 F brut par
  mois (CGI, art. 29, 34, 69, 81) ; centimes additionnels communaux de 10 % (art. C 83) ;
- Crédit foncier : 1 % salarial ; la commune est exonérée de la part patronale du CFC et du Fonds
  national de l'emploi : « sont exonérés de la contribution patronale au Crédit Foncier et au Fonds
  National de l'Emploi : L'Etat ; les communes » (loi n° 77/10 modifiée par la loi n° 90/050,
  art. 3 al. 3) ;
- redevance audiovisuelle de 0 à 13 000 F par mois selon le montant brut des salaires (ordonnance
  n° 89/004, art. 3) ;
- taxe de développement local de 3 000 à 30 000 F par an selon le salaire de base mensuel, rien sous
  62 000 F (loi n° 2024/020, art. C 86).

Ces barèmes sont à recontrôler sur un bulletin réel de la mairie et sur la loi de finances de
l'année ; les taux CNPS sont « révisables tous les deux (2) ans » (révision après 2016 **à
confirmer**).

**Odoo** : la documentation d'Odoo 18 ne compte ni le Cameroun ni aucun pays de la CEMAC parmi ses
localisations de paie, et le module `l10n_cm` ne couvre que la comptabilité (texte lu)
[199, 200].

### 9.4 Élus

- L'indemnité de session des conseillers est fixée « par voie réglementaire » (CGCTD, art. 125), et
  non par délibération ; le conseil fixe par délibération approuvée par le ministre les indemnités
  de l'exécutif (art. 134 al. 2) et des membres de commissions (art. 140 al. 2). La collectivité
  « peut souscrire une police d'assurance » (art. 128) ; protection de l'élu (art. 129) ; devoirs
  d'« impartialité, objectivité, diligence, dignité, probité, loyalisme et intégrité » (art. 145
  al. 2) (texte lu) [1, 3].
- Texte en vigueur : décret n° 2020/528 du 02/12/2020 « fixant les modalités de rémunération, des
  indemnités et des autres avantages alloués aux membres des organes exécutifs et délibérants des
  régions, communautés urbaines et communes », connu par les visas du décret de répartition de la
  DGD de 2023 ; son contenu n'a pas été lu [299]. Le décret de septembre 2015 (n° 2015/405 selon
  la presse) fixait un traitement de base de 400 000 F pour le délégué du Gouvernement, devenu
  maire de la ville, 250 000 F pour le maire, 200 000 F pour l'adjoint au maire de la ville et
  150 000 F pour un adjoint [201, 202] : l'apparente incohérence venait de là. Aucun montant ne doit
  être paramétré avant la lecture du décret n° 2020/528.

---

## 10. Contrôle et gouvernance

| Contrôle | Porteur | Objet | Niveau |
|---|---|---|---|
| Tutelle | Préfet, MINDDEVEL | Légalité des actes, approbation du budget et des comptes | texte lu (CGCTD, art. 73 à 76, 425-426, 468) [1, 7, 54] |
| Contrôle financier | Contrôleur financier (MINFI), ou le comptable qui en fait office (CGCTD, art. 439 al. 7 ; RGCP, art. 5 al. 6) | Visa préalable des engagements | texte lu [1, 9, 71] |
| Contrôle du comptable | Receveur municipal | Régularité avant paiement | texte lu [9] |
| Jugement des comptes | Chambre des comptes de la Cour suprême (loi n° 2003/005, art. 2), qui exerce les attributions des tribunaux régionaux des comptes « en attendant » leur mise en place (loi n° 2006/017, art. 67) | Comptes de gestion, audits de gestion ; rapport annuel publié au Journal officiel | texte lu [81, 203, 294] |
| Vérification, discipline budgétaire | CONSUPE (décret n° 2013/287 du 04/09/2013 : vérification « des collectivités territoriales décentralisées », concours à la sanction des ordonnateurs ; son ministre délégué préside le Conseil de discipline budgétaire et financière) ; régime du contrôle administratif des finances publiques (décret n° 2013/159) ; CDBF (texte particulier non lu) | Fautes de gestion des ordonnateurs | texte lu (CONSUPE) ; **à confirmer** (CDBF) [297, 298] |
| Lutte contre la corruption | CONAC (décret n° 2006/088 du 11/03/2006 : « organisme public indépendant chargé de contribuer à la lutte contre la corruption », saisine par toute personne) | Enquêtes, dénonciations, rapports annuels | texte lu (décret) ; source secondaire (rapports) [204, 205, 296] |
| Marchés | ARMP, MINMAP | Régulation, recours | source secondaire [185] |
| Finances locales | CONAFIL, créé par le CGCTD (« Il est créé un Comité National des Finances Locales », art. 90), organisé par le décret n° 2020/6635/PM du 21/12/2020, placé auprès du MINDDEVEL | Statistiques, rapport annuel sur les finances locales | texte lu [1, 206] |

**Constats des contrôles** :

- Comptes de gestion : taux de production inférieur à 10 % pendant plus de dix ans, puis 70 à plus
  de 80 % avec l'appui du PNDP selon les sources [87, 88, 207] ; 77,2 % des comptes de
  gestion 2024 produits à la date de la publication de la Chambre des comptes [208]. Chiffres à
  citer avec leur source et leur date.
- Communauté urbaine de Nkongsamba (2020-2023) : taux de recouvrement de 31,66 % à 69,34 % ;
  « aucune information sur l'encours de la dette de la CUN n'est disponible dans ses comptes »
  [209].
- Fonction d'inspection « inopérante » (Garoua, entité exacte **à préciser**) ; irrégularités dans
  les marchés (Makenene) ; poursuites contre un maire et un receveur (Ngomedzap) [80, 203].
- CONAC : pots-de-vin pour obtenir la signature du maire, extorsion de commerçants, « monnayage de
  la signature des dossiers » ; indemnités d'élus auto-attribuées au-delà des seuils (Tombel)
  [204, 205].

**Transparence et participation** : droit d'accès des habitants aux procès-verbaux, budgets et
comptes ; budget « élaboré et contrôlé de manière participative » avec les représentants des
quartiers et villages [40, 53] : CGCTD, art. 40 al. 2 (accès, y compris aux « rapports annuels de
performance ») et al. 3 (publication « sur le site électronique de la Collectivité »), art. 386 al. 4
(budget participatif) (texte lu) [1].

---

## 11. Cadre du numérique

| Texte | Objet | Niveau |
|---|---|---|
| Loi n° 2010/012 du 21/12/2010 (cybersécurité et cybercriminalité), modifiée par la loi n° 2015/006 du 20/04/2015 | Preuve et certification électroniques (contenu de la loi non lu) ; l'ANTIC « est l'autorité de certification racine et l'autorité de certification de l'Administration publique » (décret n° 2019/150, art. 5 al. 2) | texte lu pour le rôle de l'ANTIC [301] ; articles de la loi **à confirmer** [210] |
| Loi n° 2010/021 du 21/12/2010 (commerce électronique) | Commerce électronique ; décret d'application n° 2011/1521/PM du 15/06/2011 ; contenu sur l'écrit et la signature électroniques non lu | intitulé et décret d'application : texte lu (visas du décret n° 2017/6525/PM) [302] ; contenu **à confirmer** [211] |
| **Loi n° 2024/017 du 23/12/2024** (données personnelles) | Autorité de protection des données à caractère personnel ; **tout** traitement soumis à autorisation préalable (art. 19 al. 1), aucun régime de déclaration ; autorisation préalable aussi pour tout transfert à l'étranger (art. 32) ; loi en vigueur dès sa promulgation (art. 75), avec un **délai de mise en conformité** de 18 mois à compter de la promulgation (art. 73), échu le 23/06/2026 | texte lu (copie certifiée, prc.cm) [212, 213, 214, 300] ; décret présidentiel de création de l'Autorité (art. 53 al. 2) et textes de procédure (art. 19 al. 3, 47) **à confirmer** : aucun trouvé sur prc.cm [287] |
| Loi n° 2024/016 du 23/12/2024 (état civil) | Actes électroniques dans le système national du BUNEC, établis « au moyen d'un certificat électronique qualifié mis à la disposition par l'organisme en charge de la gestion de l'état civil » (art. 34) ; centres entièrement informatisés dispensés des registres papier (art. 70 al. 2) ; procédés automatisés (art. 80) | texte lu [14] |
| Loi n° 2024/001 du 24/07/2024 (archives) | Conservation des originaux ; intégrité des documents électroniques et valeur des copies numériques renvoyées à un texte réglementaire (art. 17, 19) | texte lu [189, 293] |
| Loi n° 2018/012 du 11/07/2018 (régime financier de l'État et des autres entités publiques) | L'art. 2 range les CTD parmi les « autres personnes morales de droit public » | texte lu (art. 2-3) [68] |
| Arrêté n° 080/CAB/PM du 28/05/2025 | **Trésor Pay**, « plateforme unique dédiée à l'encaissement des recettes et au paiement des dépenses de l'Etat et des autres Entités Publiques par voie électronique » (art. 1er al. 2) ; interconnexion obligatoire des plateformes existantes (art. 3 al. 2) ; délai de trois mois, puis fermeture des plateformes non connectées (art. 5) | texte lu [20, 215] ; les CTD ne sont pas nommées, mais l'arrêté vise le CGCTD et la loi n° 2018/012, qui les inclut : application aux communes fondée sur les textes, modalités à faire préciser par le Trésor |
| Arrêté n° 0333/A/MINMAP/CAB du 27/12/2024 | Passation électronique sur COLEPS : obligatoire dès 2025 pour les régions, communautés urbaines et communes d'arrondissement des chefs-lieux de région ; en 2027 pour les autres communes | source secondaire (exposé du MINMAP) [21, 292] ; arrêté non lu |
| Décret n° 2018/0002/PM du 05/01/2018 | Conditions et modalités de passation électronique des marchés publics (art. 1, 34) | texte lu [291] |
| Décret n° 2019/150 du 22/03/2019 | Organisation de l'ANTIC (abroge le décret n° 2012/180, art. 63) ; gestion du cycle de vie des certificats numériques des administrations (art. 5 al. 1 f) | texte lu [301] |
| Stratégie nationale de développement 2020-2030 (SND30) | Volet e-gouvernement (§ 415) | texte lu [303] |

**Signature électronique des actes** : aucun texte lu ne donne valeur à une signature électronique
pour un arrêté, une délibération ou un permis. Seules exceptions lues : les actes d'état civil
électroniques, signés par certificat qualifié dans le système du BUNEC (loi n° 2024/016, art. 34) ;
le commerce extérieur (décret n° 2017/6525/PM, art. 17) [14, 302]. La documentation d'Odoo Sign décrit une
signature électronique « simple » et compte des pages de légalité pour 51 pays, aucune pour le
Cameroun ni la CEMAC (texte lu) [216]. Par défaut, l'acte se signe sur papier et le scan s'archive.

**Données personnelles** : état civil, fichier des contribuables, usagers, agents : chaque
traitement doit être inventorié, inscrit au registre des activités de traitement (art. 29), puis
**autorisé** par l'Autorité (art. 19 al. 1) ; un traitement sans autorisation est puni d'une
pénalité de 5 à 50 M FCFA (art. 55). Un hébergement hors du Cameroun est un transfert soumis à
autorisation préalable (art. 32), puni d'une amende de 10 à 50 M FCFA sans autorisation (art. 60).
La loi s'applique expressément aux CTD (art. 2) ; elle impose aussi un rapport annuel de sécurité
(art. 27 al. 2), la notification « sans délai » des violations (art. 22) et une évaluation
d'impact pour les traitements à risque élevé (art. 33). Elle ne prévoit pas de délégué à la
protection des données, contrairement à un article de vulgarisation [305]. Les données d'état civil
ne figurent pas parmi les données sensibles de l'art. 5 ; elles relèvent de textes spécifiques
(art. 72) (texte lu) [300]. L'Autorité doit être créée par décret présidentiel (art. 53 al. 2) :
aucun décret trouvé, **à confirmer**.

---

## 12. Initiatives existantes

| Initiative | Porteur | Constat | Niveau |
|---|---|---|---|
| **SIM_ba** (budget et comptabilité des communes) | AIMF, PNDP | Déployé dans 53 communes pilotes en 2012, puis 276 autres ; jugé « insuffisant » pour le budget-programme, parfois utilisé « en monoposte » | source secondaire [23, 90, 217] |
| Double saisie ordonnateur / receveur | — | Recette municipale sur « des applications développées localement, sans aucune interface entre les deux comptabilités » ; étude antérieure à 2018, constat peut-être périmé | source secondaire [218] |
| **SIGEC / SANEC** | BUNEC | 60 à 64 centres principaux informatisés sur 432 ; 52 milliards de FCFA recherchés | source secondaire [15, 16, 22] |
| Urbanisme en ligne à Douala | Communauté urbaine de Douala | Guichet unique, puis dépôt et suivi en ligne annoncés à partir de juillet 2025 ; objectifs : moins de 14 jours pour un certificat d'urbanisme, moins de 30 jours pour un permis | source secondaire [219, 220, 221] |
| **Trésor Pay** | Trésor public | Environ 16 milliards de FCFA de recettes de services en 2025 ; 17 administrations connectées | source secondaire [222] ; chiffre exact **à confirmer** |
| **COLEPS** | MINMAP | 104 marchés attribués sur 7 800 programmés en 2021 ; 365 en 2024 ; 1 173 en 2025 | source secondaire [223, 224] |
| **PROBMIS** | Direction générale du budget | Plateforme budgétaire de l'État | source secondaire [225, 226] |
| **DIGI-CoR** | MINDDEVEL (rattachement **à confirmer** : aucune page officielle du programme ; le MINDDEVEL a tenu en octobre 2026 un atelier sur le numérique des CTD [304]) | Programme de numérisation des collectivités : 92 milliards de FCFA (environ 163 M USD) en recherche de financement ; 68,5 % des CTD sans réseau informatique structuré | source secondaire [227, 228] |
| Code des CTD digitalisé | MINDDEVEL | Version en ligne du CGCTD | source secondaire [4] |
| Odoo dans le secteur public | — | Aucune référence de commune ou d'administration gérée sous Odoo n'a pu être vérifiée ; seules existent des interopérabilités côté fournisseur (facturation électronique vers l'administration) | texte lu [229, 230] ; références **à confirmer** |

---

## 13. Irritants constatés

| # | Irritant | Constat | Niveau |
|---|---|---|---|
| I1 | **Fuites de recettes en régie** | Tickets papier ; « incapacité à assurer le recouvrement efficace » des recettes propres ; collecte des loyers de marché « selon les canaux habituels » | source secondaire [96, 231] ; pas d'étude communale chiffrée |
| I2 | **Corruption de guichet et surfacturation** | Signature du maire monnayée ; extorsion de commerçants ; timbres surfacturés d'environ 1 000 F | source secondaire [173, 204] |
| I3 | **Tarifs opaques et hétérogènes** | Timbre communal de 200 F à Yaoundé, 500 F à Douala, alors que la loi fixe désormais un droit de timbre local unique de 500 F (loi n° 2024/020, art. C 89 ; le tarif de 200 F est périmé) ; certification de 200 à 2 000 F | source secondaire [163, 164, 166] ; montant légal : texte lu [281] |
| I4 | **Délais réels très supérieurs aux délais légaux** | Permis de construire : 45 jours dans le texte, 3 à 12 mois selon un cabinet ; environ 10 % des constructions de Douala ont un permis | source secondaire [232, 233, 234] ; délais réels **à confirmer** |
| I5 | **Allers-retours et multiplicité des guichets** | Quatre procédures préalables au permis ; guichet unique créé à Douala | source secondaire [159, 235] |
| I6 | **Comptes de gestion tardifs, contrôle interne faible** | Moins de 10 % de comptes produits pendant plus de dix ans ; inspection « inopérante » | source secondaire [203, 207] |
| I7 | **Budgets irréalistes, dette opaque** | Nkongsamba : recouvrement de 31,66 % à 69,34 % ; dette non renseignée | source secondaire [209] |
| I8 | **Outil budgétaire inadapté, double saisie** | SIM_ba insuffisant pour le budget-programme ; pas d'interface avec le receveur | source secondaire [90, 218] |
| I9 | **Arriérés de salaires, tensions de trésorerie** | Région de l'Est : 30 communes sur 34 en tension de trésorerie ; « graves tensions de trésorerie » reconnues par le Premier ministre le 19/12/2025 ; plus de 70 % des communes en arriérés selon une source unique | source secondaire [236, 237] ; chiffre national **à confirmer** |
| I10 | **Retards de transfert** | CAC reversés avec jusqu'à 12 mois de retard dans certaines communes ; comptes CAMPOST peu alimentés | source secondaire [237] ; **à confirmer** [238] |
| I11 | **Recentralisation fiscale mal outillée** | 80 collectivités sans USFL achevée ; CFLP pas encore déployés partout | source secondaire [75, 239] |
| I12 | **RH non formalisées** | « absence de procédures formalisées de gestion des ressources humaines » (communautés urbaines, étude antérieure à 2018) ; agent cumulant état civil et hygiène | source secondaire [198, 218] |
| I13 | **État civil : sous-enregistrement et fraude** | 62 % des enfants de moins de 5 ans enregistrés (2018) ; moins de 10 % des décès ; actes « sans souche » (article ancien, vers 2020-2021 : ne pas présenter comme actuel) ; audit de 580 856 actes en 2026 | source secondaire [138, 240, 241, 242] |
| I14 | **Registres et archives dégradés** | Non-transmission des registres ; la moitié des souches inexploitable ; incendies | source secondaire [121, 192, 195] |
| I15 | **Tensions de tutelle** | Brouilles maire / préfet ; contentieux sur les actes de tutelle | source secondaire [56, 243] |
| I16 | **Chevauchements communauté urbaine / communes d'arrondissement** | Conflits de compétences et de recouvrement dans le Wouri | source secondaire [42, 244] |
| I17 | **Fracture numérique** | 68,5 % des CTD sans réseau structuré ; pénétration d'Internet de 41,9 % ; coût de la donnée, méfiance envers le paiement en ligne | source secondaire [227, 245] ; 41,9 % **à confirmer** |
| I18 | **Faible adoption des plateformes de l'État** | Trésor Pay : 17 administrations connectées en 2025 ; COLEPS : 104 marchés sur 7 800 en 2021 | source secondaire [222, 223] |
| I19 | **Instabilité du cadre** | Fonction publique locale non adoptée ; réforme fiscale de 2026 ; révision constitutionnelle d'avril 2026 (sans effet sur le titre X consacré aux CTD) ; textes d'application des lois de 2024 non publiés ; redécoupage annoncé | source secondaire [11, 27, 47, 197] ; révision : texte lu [279] |
| I20 | **Changement d'exécutif** | Scrutin municipal du 07/02/2027 | source secondaire [25] |

Ces irritants fondent la proposition de digitalisation (`PROPOSITION_DIGITALISATION_ODOO.md`).
