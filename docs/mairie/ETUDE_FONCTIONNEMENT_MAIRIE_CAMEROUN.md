# Étude — Comment fonctionne une mairie au Cameroun

*AITE Consulting — étude préalable à la digitalisation d'une commune camerounaise avec Odoo 18.
Commune cliente non encore nommée. Sources consultées le 14/12/2026.*

> **À lire avant tout : niveau de preuve.**
>
> - Les hôtes des sources officielles (minddevel.gov.cm, minfi.gov.cm, spm.gov.cm, prc.cm,
>   impots.cm, bunec.cm, armp.cm, juriafrica.com, etc.) étaient **inaccessibles** depuis
>   l'environnement de recherche, et le quota de recherches web a été épuisé en cours de campagne.
>   **Aucun texte juridique camerounais n'a été lu en entier.** Les faits viennent d'extraits
>   indexés par un moteur de recherche (souvent des citations mot pour mot des textes), de la presse
>   camerounaise, de rapports d'organisations et de travaux universitaires.
> - Chaque fait porte un renvoi numéroté **[n]** vers la bibliographie commune (`SOURCES.md`), où
>   figure le niveau de chaque source.
> - Niveaux employés dans le texte :
>   - **texte lu** : source primaire lue (ici : uniquement le code et la documentation d'Odoo) ;
>   - **source secondaire** : fait rapporté par un extrait de texte officiel ou une source sérieuse ;
>     « citation du texte » signale un extrait qui reproduit mot pour mot un article ;
>   - **à confirmer** : sources contradictoires, extrait tronqué, source unique fragile, ou chiffre
>     non retrouvé. Ces points sont signalés en gras dans le texte et repris dans `SOURCES.md`.
> - Avant tout usage contractuel (cahier des charges, paramétrage de règles), il faut relire les
>   textes primaires listés à la fin de `SOURCES.md`.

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
   régime financier des CTD [1, 2, 3]. Numéro de l'article d'abrogation : **à confirmer**.
2. **Deux organes.** Le conseil municipal délibère. Le maire et ses adjoints forment l'exécutif ; le
   maire est ordonnateur du budget, le maire et ses adjoints sont officiers d'état civil. Un
   secrétaire général anime l'administration (décret n° 2023/422 du 19/09/2023) [4, 5, 6].
3. **Tutelle.** Le préfet représente l'État dans la commune. Les actes lui sont transmis contre
   accusé de réception. L'approbation est réputée acquise au bout de 30 jours ; le budget est
   approuvé sous 15 jours [7, 8].
4. **Ordonnateur et comptable séparés.** Le maire engage, liquide et ordonnance ; le receveur
   municipal, comptable public relevant du ministère des Finances, encaisse, paie et rend un compte
   de gestion à la Chambre des comptes [9].
5. **Rupture fiscale de 2025-2026.** La loi n° 2024/020 portant fiscalité locale et l'arrêté
   conjoint du 15/05/2026 (numéro et date **à confirmer**) confient l'émission et le recouvrement des impôts locaux à la Direction
   générale des impôts. La commune garde une **Unité de suivi de la fiscalité locale** (USFL) et,
   à titre transitoire, la collecte de certaines redevances [10, 11, 12, 13].
6. **État civil.** Depuis la loi n° 2024/016 du 23/12/2024, l'acte n'existe que dans le registre ou
   le fichier national tenu par le BUNEC. Environ 60 à 64 centres principaux sur 432 étaient
   informatisés en 2025-2026 [14, 15, 16].
7. **Urbanisme.** Le maire délivre cinq actes (certificat d'urbanisme, permis d'implanter, de
   construire, de démolir, certificat de conformité) dans des délais réglementaires, souvent avec
   accord tacite [17, 18, 19].
8. **Plateformes de l'État déjà en place** : Trésor Pay (paiement des recettes publiques), COLEPS
   (passation des marchés), SIGEC et SANEC (état civil), SIM_ba (budget et comptabilité des
   communes) [20, 21, 22, 23].
9. **Calendrier politique.** Scrutin municipal le 07/02/2027 ; mandat des conseillers prorogé
   jusqu'au 28/02/2027 [24, 25]. L'exécutif qui lance le projet peut changer.
10. **Irritants majeurs** : fuites de recettes en régie, corruption de guichet, délais réels très
    supérieurs aux délais légaux, comptes de gestion longtemps non produits, arriérés de salaires,
    archives dégradées, fracture numérique (section 13).

---

## 2. Institutions communales

### 2.1 Cadre juridique

| Texte | Objet | Statut | Niveau |
|---|---|---|---|
| Constitution du 18/01/1996, titre X | Régions et communes sont des CTD | En vigueur ; révisée en avril 2026, effet sur les CTD **à confirmer** [26, 27] | source secondaire |
| **Loi n° 2019/024 du 24/12/2019** (CGCTD) | Code unique de la décentralisation | En vigueur [1, 6, 28] | source secondaire (citation du texte) |
| Lois n° 2004/017, 2004/018, 2004/019 du 22/07/2004 | Ancien cadre (orientation, communes, régions) | **Abrogées** par la loi n° 2019/024 [2, 3] | source secondaire |
| Loi n° 2009/011 du 10/07/2009 | Ancien régime financier des CTD | **Abrogée** par la loi n° 2019/024 [29, 30] | source secondaire |
| Loi n° 74/23 du 05/12/1974 ; décret n° 77/91 du 25/03/1977 | Ancienne organisation communale | Obsolètes : ne plus citer comme base [31] | source secondaire |
| Décret n° 2023/422 du 19/09/2023 | Attributions des secrétaires généraux des CTD | En vigueur [5, 32, 33] | source secondaire (citation du texte) |
| Arrêté n° 00136/A/MINATD/DCTD du 24/08/2009 | Tableaux-types des emplois et organigrammes-types des communes | Toujours cité ; aucun remplaçant trouvé [34, 35] | source secondaire |
| Décret n° 2008/0752/PM du 24/04/2008 | Organisation des organes délibérants et exécutifs | Applicabilité après 2019 **à confirmer** [36] | à confirmer |
| Décret n° 2020/676 du 03/11/2020 | Conseil national de la décentralisation | En vigueur [37] | source secondaire |

Le CGCTD compterait 501 articles en 7 livres [38] : chiffre de source unique, **à confirmer**.
Le livre III porte sur les communes (à partir de l'art. 147) [6].

### 2.2 Les types de collectivités

| Type | Organe délibérant | Exécutif | Particularités |
|---|---|---|---|
| Commune | Conseil municipal | Maire et adjoints | Collectivité de base (art. 147) [6] |
| Commune d'arrondissement | Conseil municipal | Maire et adjoints | Affaires de proximité dans le ressort d'une communauté urbaine [39] |
| Communauté urbaine | Conseil de communauté | Maire de la ville (élu depuis 2020, il remplace le délégué du Gouvernement) et 2 à 5 adjoints [40, 41] | Compétences qui priment sur celles des communes d'arrondissement [39, 42] |
| Région | Conseil régional | Président et bureau | Premières élections le 06/12/2020 [43] |

- **Effectifs** : 10 régions, 360 communes (communes d'arrondissement comprises) et 14 communautés
  urbaines [44, 45]. Le total officiel retenu (374 au niveau communal, 384 avec les régions)
  est **à confirmer**.
- Les 14 communautés urbaines : Douala, Yaoundé, Bafoussam, Bamenda, Bertoua, Ebolowa, Edéa,
  Garoua, Kribi, Kumba, Limbé, Maroua, Ngaoundéré, Nkongsamba [40, 46].
- Un redécoupage vers environ 400 communes a été annoncé par la presse sans décret retrouvé
  [47] : **à confirmer**.
- **Conséquence pour le projet** : il faut savoir dès le premier rendez-vous si le client est une
  commune, une commune d'arrondissement ou une communauté urbaine. Les compétences exercées
  (urbanisme, marchés) en dépendent.

### 2.3 Les organes et l'administration

- **Conseil municipal** : session ordinaire une fois par trimestre (art. 171) ; séances publiques
  [6]. Le nombre de conseillers et d'adjoints varie avec la population (de 25 conseillers et
  2 adjoints à 61 conseillers et 6 adjoints selon un guide antérieur à 2019) [48] : barème et
  texte de rattachement (CGCTD ou Code électoral) **à confirmer**.
- **Maire et adjoints** : « le Maire et ses Adjoints sont officiers d'état civil » ; le maire est
  ordonnateur, représente la commune et exerce la police municipale [4, 6].
- **Secrétaire général** : « nommé par arrêté du Ministre chargé des collectivités territoriales,
  sur proposition du Maire » ; « anime les services d'administration [...] sous l'autorité du chef
  de l'exécutif » ; coordonne la préparation du budget et du compte administratif ; reçoit « les
  délégations de signature nécessaires » (décret n° 2023/422) [5, 32]. Mode de nomination
  pour une communauté urbaine : **à confirmer**.
- **Organigramme-type** (arrêté n° 00136 de 2009) : maire et adjoints, secrétaire général, puis
  services (affaires générales, services techniques, finances, état civil, hygiène et salubrité,
  action sociale, etc.). Chaque commune l'adapte à sa taille [34, 49]. Détail des unités
  **à confirmer** sur l'annexe de l'arrêté.
- **Receveur municipal** : comptable public, agent de l'État. Nomination par arrêté du ministre des
  Finances pour les communautés urbaines et communes d'arrondissement (arrêté n° 000409 du
  03/09/2020) ; règle applicable aux autres communes **à confirmer**. Ce point a opposé le
  ministère des Finances (MINFI) et le ministère de la Décentralisation (MINDDEVEL) en 2020
  [50, 51, 52].

### 2.4 Circuit — session du conseil municipal

| Étape | Qui | Document | Délai | Niveau |
|---|---|---|---|---|
| 1. Planification | Maire, SG | Calendrier des sessions | Une session ordinaire par trimestre (art. 171) [6] | source secondaire (citation du texte) |
| 2. Convocation | Maire | Convocation inscrite au registre des délibérations, affichée, envoyée « par tout moyen laissant trace écrite » | 15 jours francs ; 3 jours en urgence ; 2 jours « en cas de nécessité » (art. 173) [28] | source secondaire (citation du texte) |
| 3. Préparation | Commissions | Rapports de commission | — | à confirmer |
| 4. Quorum | Président de séance | Feuille de présence ; 2e convocation si quorum non atteint | Art. 174, extrait tronqué | **à confirmer** |
| 5. Séance | Conseil | Débats publics, votes | Durée maximale d'une session : 7 ou 15 jours selon les sources | **à confirmer** |
| 6. Procès-verbal | SG, maire | PV, compte rendu affiché, mention au registre | Délai d'affichage non retrouvé | à confirmer |
| 7. Transmission | Maire | Délibérations au préfet (voir 2.5) | — | source secondaire |
| 8. Accès du public | Habitants | « Tout habitant ou contribuable [...] peut, à ses frais, demander communication ou prendre copie totale ou partielle des procès-verbaux des organes délibérants, des budgets [...] » [53] | — | source secondaire (citation du texte) ; article **à confirmer** |

### 2.5 Circuit — transmission des actes et contrôle de légalité (tutelle)

1. **Autorité de tutelle** : le ministre chargé des CTD et le représentant de l'État ; « Le Préfet
   est le représentant de l'Etat dans la Commune » (art. 73) [7, 54].
2. **Envoi** : « Les actes pris par les Collectivités Territoriales sont transmis au représentant de
   l'Etat [...] par courrier recommandé ou par dépôt auprès du service compétent, contre accusé de
   réception » (art. 74) [7].
3. **Délai de transmission** : 15 jours selon une transcription du texte [28] : **à confirmer**.
4. **Approbation tacite** : « réputée acquise lorsqu'elle n'a pas été notifiée [...] dans un délai
   maximal de trente (30) jours à compter de la réception » [7]. Rattachement à l'art. 74 ou à
   l'article suivant : **à confirmer**.
5. **Budget** : approuvé par arrêté du représentant de l'État dans les 15 jours de sa réception,
   sinon réputé approuvé [8].
6. **Actes soumis à approbation préalable** : budgets, comptes, autorisations spéciales de dépenses,
   emprunts, dons et legs [8, 55]. Liste complète **à confirmer**.
7. **Sanction et recours** : nullité constatée par arrêté du représentant de l'État ; le maire peut
   saisir le juge administratif [28, 56].
8. **Tutelle sur les organes** : suspension du conseil (2 mois au plus), dissolution par décret,
   suspension ou révocation du maire [4, 57]. Articles **à confirmer**.

Documents produits à chaque étape : bordereau d'envoi, accusé de réception, arrêté d'approbation
ou observations. Rien n'indique qu'une transmission électronique soit admise : le dépôt physique
reste la règle (**à confirmer**).

### 2.6 Compétences transférées

| Article | Domaine | Niveau |
|---|---|---|
| 156 | Action économique (activités agricoles, artisanales, sites touristiques communaux) [58] | source secondaire (citation du texte) |
| 157 | Environnement et ressources naturelles | à confirmer |
| 158 | Planification, aménagement, urbanisme, habitat [58] | source secondaire |
| 160 | Santé, population, action sociale [57] | source secondaire |
| 161 | Éducation, alphabétisation, formation professionnelle | source secondaire |
| 162-163 | Jeunesse, sports, culture, langues nationales | à confirmer |

Fin 2024, deux compétences communales n'avaient pas encore de texte d'application (annexe au projet
de loi de finances 2025) [59]. À actualiser avec la loi de finances 2026 [60].

### 2.7 Plan communal de développement (PCD)

Un guide « nouvelle génération » MINDDEVEL/PNUD, présenté le 16/10/2024, fixe 8 étapes : préparation,
diagnostic participatif, prospective, choix stratégiques, coût et cadrage budgétaire, mise en œuvre
et suivi-évaluation, validation par le conseil, diffusion. Il comporte un volet cartographique (SIG)
[61, 62, 63, 64]. Le lien obligatoire entre PCD, cadre de dépenses à moyen terme et
budget est **à confirmer**.

### 2.8 Calendrier politique

- Conseils élus le 09/02/2020 ; mandat prorogé jusqu'au 28/02/2027 (décret n° 2026/166 du
  04/05/2026) [24, 65].
- Double scrutin législatif et municipal le 07/02/2027 (décret n° 2026/345 du 09/11/2026)
  [25, 66].
- Élection des maires et adjoints entre février et mars 2027. Décrets non lus.

---

## 3. Finances et fiscalité

### 3.1 Cadre et acteurs

Textes : CGCTD (livre consacré au régime financier, numéro du livre **à confirmer**) ; loi
n° 2018/012 du 11/07/2018 (régime financier de l'État et des autres entités publiques) ; décret
n° 2020/375 du 07/07/2020 (règlement général de la comptabilité publique, RGCP) ; décrets
n° 2021/3352/PM et 2021/3353/PM du 17/06/2021 (plan comptable et nomenclature budgétaire des CTD,
attribution exacte des deux numéros **à confirmer**) ; instruction conjointe n° 0000929 du
14/09/2023 (comptabilité en droits constatés) [9, 55, 60, 67, 68].

| Acteur | Rôle financier |
|---|---|
| Maire | Ordonnateur : prépare le budget, engage, liquide, ordonnance ; émet les titres de recette ; présente le compte administratif [9, 69] |
| Conseil municipal | Vote le budget, ses modifications et le compte administratif [8] |
| Receveur municipal | Comptable : prise en charge, recouvrement, contrôle de régularité, paiement, compte de gestion ; responsabilité personnelle et pécuniaire [9, 70] |
| Contrôleur financier (MINFI) | Visa préalable des engagements ; cumul possible avec le comptable dans certaines CTD (source : un mémoire, **à confirmer**) [69, 71] |
| Préfet | Approuve le budget et le compte administratif [72, 73] |
| DGI — centres de fiscalité locale et des particuliers (CFLP) | Assiette, émission et recouvrement des impôts locaux depuis la loi n° 2024/020 [11, 74] |
| USFL (interne à la commune) | Recense les contribuables, transmet les fichiers à la DGI avant le 31/01, suit le recouvrement, rapport mensuel [13, 75] |
| FEICOM | Centralise et redistribue les impôts soumis à péréquation ; finance des projets [76, 77, 78] |
| Trésor public | Trésor Pay ; fonds des CTD dans un sous-compte du Compte unique du Trésor [20, 79] |
| Chambre des comptes | Juge les comptes de gestion, audite les communes [80, 81] |

### 3.2 Calendrier budgétaire

| Période | Étape | Qui | Document | Niveau |
|---|---|---|---|---|
| Cadre | Calendrier fixé par l'arrêté conjoint n° 00031/AC/MINDDEVEL/MINFI du 03/03/2021 | MINFI, MINDDEVEL | Arrêté | source secondaire [82] |
| ≤ 30/06 et 15/07 N-1 | Cadre de dépenses à moyen terme, transmis à l'organe délibérant | Exécutif | CDMT | source secondaire (dates de 2021) [83] |
| ≤ 30/09 N-1 | Débat d'orientation budgétaire | Conseil | — | source secondaire [83] |
| Août à octobre N-1 | Lettre-circulaire conjointe de préparation (ex. 03/10/2023 pour 2024 ; 11/08/2025 pour 2026) | MINFI, MINDDEVEL | Lettre-circulaire | source secondaire [73, 84] |
| Sept. à nov. N-1 | Projet de budget en mode programme, annexes, inventaire du patrimoine cosigné ordonnateur et comptable (exigé pour 2027) | Maire, SG, services, receveur | Projet de budget | source secondaire [72, 73] |
| **≤ 15/12 N-1** | Vote du budget primitif | Conseil | Délibération et budget | source secondaire [72, 84] ; article du CGCTD **à confirmer** |
| ≤ 7 jours après le vote | Transmission au préfet | Maire | Bordereau et budget | source secondaire [85] |
| ≤ 15 jours | Approbation par arrêté, sinon réputé approuvé | Préfet | Arrêté | source secondaire [8, 60] |
| Exercice N | Modifications : autorisations spéciales, décisions modificatives, virements | Conseil, préfet | Délibérations | délais **à confirmer** |
| ≤ 31/03 N+1 | Vote du compte administratif ; examen du compte de gestion | Maire, conseil, receveur | Compte administratif, compte de gestion | **à confirmer** sous le CGCTD [55, 86] |
| 31/05 ou fin août N+1 | Dépôt du compte de gestion à la Chambre des comptes | Receveur | Compte de gestion et pièces | **à confirmer** (échéance divergente) [87, 88] |

### 3.3 Règles du budget

- Budget unique en deux sections (fonctionnement, investissement), présenté selon la nomenclature
  budgétaire des CTD [60].
- Ratios : investissement au moins 40 % des dépenses totales, fonctionnement au plus 60 % ; dépenses
  de personnel au plus 35 % des dépenses de fonctionnement [84, 89]. Le plafond de 35 % vient
  d'une **circulaire annuelle** et peut changer ; le rattachement des ratios à l'art. 417 du CGCTD
  pour les communes est **à confirmer**.
- Budget-programme exigé pour les budgets 2026 ; 30 communes pilotes avaient été retenues en 2019
  [73, 90]. La bascule reste « approximative » selon la presse [91].

### 3.4 Circuit — chaîne de la dépense

| Étape | Qui | Document | Contrôle |
|---|---|---|---|
| 1. Besoin | Service demandeur | Demande, bon de commande ou procédure de marché | Crédit disponible |
| 2. Engagement | Maire | Bon d'engagement, contrat | Visa du contrôleur financier [71] |
| 3. Service fait | Service, commission de réception | PV de réception, bordereau de livraison | — |
| 4. Liquidation | Maire | Facture certifiée, décompte | Pièces justificatives (nomenclature **à confirmer**) |
| 5. Ordonnancement | Maire | Mandat de paiement, bordereau d'émission | — |
| 6. Prise en charge | Receveur | Mandat visé ou note de rejet | Contrôle de régularité ; réquisition possible [9] |
| 7. Paiement | Receveur | Virement, quittance | Comptabilité des paiements |

L'ordonnateur tient la comptabilité des liquidations et ordonnancements ; le comptable celle des
encaissements et paiements [9, 55].

### 3.5 Circuit — chaîne de la recette

**a) Impôts locaux (depuis la loi n° 2024/020 et l'arrêté du 15/05/2026)**

1. L'USFL recense les contribuables (marchés, commerces, immeubles) et transmet les fichiers à la
   DGI avant le 31 janvier [13, 75].
2. Le CFLP fait l'assiette, émet les avis et recouvre. Paiement possible par mobile money ou Trésor
   Pay [92]. Les codes USSD publiés par la presse viennent d'une source unique : **à confirmer**.
3. Reversements : impôt général synthétique (IGS) versé sur des comptes des communes à CAMPOST
   (10,3 milliards de FCFA pour 2025, source unique : **à confirmer**) ; centimes additionnels communaux (CAC) répartis selon le
   décret n° 2018/3633/PM (28 % pour la commune de recouvrement, 42 % au FEICOM) [76, 93].
   Destination des 30 % restants et répartition depuis 2025 : **à confirmer**.
4. L'USFL produit un rapport mensuel à l'exécutif ; le receveur comptabilise les reversements
   [10, 94].

La commune n'émet plus de titres pour ces impôts : art. 13 de l'arrêté conjoint, cité par une
reproduction du texte sur un site tiers [13]. Numéro de l'arrêté (« 0043 » ou « 00000043 ») et
date (une source le date de 2025) : **à confirmer**.

**b) Redevances communales (collecte transitoire)**

- Liste rapportée par la presse : droits d'abattage, droits de fourrière, loyers des espaces
  aménagés des marchés, droits sur les permis de bâtir ou d'implanter, droits d'occupation des
  parkings et des quais. Selon les articles, six ou neuf redevances restent communales « dans
  l'attente de la finalisation du dispositif de digitalisation » [12, 95, 96]. Liste
  exacte et durée : **à confirmer**.
- L'art. C 102 de la loi n° 2024/020 prévoirait que les loyers des marchés sont « liquidés et
  collectés par les services fiscaux de l'État » [97] : la collecte communale n'est donc qu'une
  dérogation provisoire.
- Circuit : délibération fixant le tarif → liquidation par l'ordonnateur et ordre de recette
  « à partir du système d'information budgétaire et comptable » [55] → prise en charge par le
  receveur → encaissement au comptant par un régisseur ou un agent intermédiaire contre reçu
  [98], ou paiement direct → versement de la régie au receveur → rapprochement.

**c) Transferts** : dotation générale de la décentralisation (DGD), dotations, crédits transférés
par les ministères, FEICOM, coopération décentralisée [60, 99]. La DGD devrait atteindre
15 % des recettes de l'État (art. 25 du CGCTD) ; elle était sous 5 % en 2025 selon la presse
[100, 101]. Assiette du seuil (« recettes » ou « budget » de l'État) : **à confirmer**.

### 3.6 Panorama des ressources

| Ressource | Qui émet et recouvre | Niveau |
|---|---|---|
| Impôt général synthétique (IGS), qui absorbe la taxe d'hygiène et salubrité | DGI, reversé aux communes | source secondaire ; périmètre et seuil **à confirmer** [74, 102] |
| Centimes additionnels communaux (CAC), étendus par la loi n° 2024/020 | DGI, Trésor, FEICOM | source secondaire [74] |
| Taxe foncière | DGI | source secondaire [74] |
| Taxe de développement local | Retenue par l'employeur, DGI | **à confirmer** |
| Redevances (abattage, fourrière, marchés, permis, parkings, quais) | Commune, à titre transitoire | source secondaire ; liste **à confirmer** [12] |
| Produits du domaine et des services (salles, cimetières, etc.) | Commune | à recenser chez le client |
| DGD, FEICOM, transferts sectoriels | État, FEICOM | source secondaire [60, 77] |

### 3.7 Ordres de grandeur

- FEICOM : 145,1 milliards de FCFA de CAC redistribués aux CTD en 2023 ; budget 2026 de
  367,2 milliards de FCFA [77, 78].
- Transferts aux CTD de 2019 à 2024 : 2 312 milliards de FCFA, en deçà du seuil de 15 % [103].
- Transferts 2026 : chiffres de presse contradictoires selon le périmètre retenu [60] : **à
  confirmer**.
- Recettes propres : 42,7 % des recettes totales des communes en moyenne, sur une période antérieure
  à la loi n° 2024/020 [104]. Ce chiffre ne doit plus servir à dimensionner les recettes.

---

## 4. État civil

### 4.1 Cadre juridique

| Texte | Objet | Statut | Niveau |
|---|---|---|---|
| **Loi n° 2024/016 du 23/12/2024** | Système d'enregistrement des faits d'état civil : registre et fichier national, numéro personnel d'identification unique, actes électroniques, centres spécialisés dans les formations sanitaires, transcription du mariage coutumier | En vigueur ; textes d'application non retrouvés [14, 105, 106] | source secondaire ; une base indique le 12/12/2024 [107] : date **à confirmer** au Journal officiel |
| Ordonnance n° 81/02 du 29/06/1981 | Ancien régime | **Remplacée** par la loi n° 2024/016 selon des sources concordantes [108, 109] ; formule et portée de l'abrogation **à confirmer** | source secondaire |
| Loi n° 2011/011 du 06/05/2011 | Centres principaux et secondaires, création du BUNEC, délais | **Remplacée** avec l'ordonnance (à confirmer) [110, 111] | source secondaire (citation du texte) |
| Décret n° 2013/031 du 13/02/2013 | Organisation du BUNEC | En vigueur, sauf révision après 2024 (à confirmer) [112] | source secondaire |
| CGCTD, art. 212 | « Le Maire et ses Adjoints sont officiers d'état-civil » | En vigueur [6] | source secondaire (citation du texte) |

Le numéro personnel d'identification attribué à la naissance est appelé « UPIN » dans les sources
anglophones [113, 114]. Son sigle français officiel est **à confirmer**. Il ne faut pas le
confondre avec le NIU, identifiant fiscal de la DGI.

### 4.2 Acteurs et centres

| Acteur | Rôle |
|---|---|
| Maire et adjoints | Officiers d'état civil du centre principal ; reçoivent les déclarations, signent les actes, célèbrent les mariages [6] |
| Secrétaire d'état civil | Assiste l'officier ; signe avec lui les actes de naissance et de décès [111, 115] |
| Officier de centre secondaire | Nommé par arrêté ministériel, indemnisé ; autorité de nomination sous la loi de 2024 **à confirmer** [111, 116] |
| Formation sanitaire | Déclare les naissances (30 jours sous le régime de 2011) ; centres spécialisés créés par la loi de 2024 [117, 118] |
| Procureur, tribunal de première instance | Cote et paraphe des registres, visa de clôture, jugements supplétifs, de rectification et de reconstitution [108, 119] |
| BUNEC | Fournit les registres, contrôle les centres, tient le fichier national, conçoit les logiciels SIGEC et SANEC [22, 112] |

Nombre de centres : le directeur général du BUNEC cite 432 centres principaux (dont 49 à
l'étranger), 2 439 secondaires et 149 spécialisés [120] ; le plan stratégique 2025-2029 parle de
2 886 centres [121]. Les décomptes ne concordent pas : **à confirmer** auprès du BUNEC. Beaucoup de
centres secondaires ne fonctionnent pas [118, 122].

### 4.3 Circuit — les registres (pratique des centres non informatisés)

1. Trois catégories de registres : naissances, mariages, décès [108].
2. Depuis 2011, chaque catégorie compte trois registres à souche, cotés et paraphés par le président
   du tribunal, fournis par le BUNEC [110, 112].
3. Un acte occupe une page à souche : l'original reste au registre, un volet est remis au déclarant.
4. Clôture au 31/12 ; transmission sous 15 jours au procureur pour visa [108].
5. Répartition : un exemplaire au centre, un au BUNEC, un au greffe du tribunal [110, 123].
6. Faiblesse constatée : « non-transmission systématique des registres » au BUNEC [121].

### 4.4 Circuit — déclaration de naissance

| Étape | Qui | Document | Délai | Niveau |
|---|---|---|---|---|
| 1 | Formation sanitaire | Déclaration ou certificat d'accouchement | 30 jours (régime de 2011) ; maintien en 2024 **à confirmer** | source secondaire [117] |
| 2 | Parents (naissance hors établissement ou non déclarée) | Déclaration au centre du lieu de naissance, pièces d'identité | **90 jours** (loi de 2024 ; avant : 60 + 60 jours) | source secondaire [113, 114] ; article français **à confirmer** |
| 3 | Secrétaire d'état civil | Rédaction dans le registre, ou saisie dans le SIGEC | — | source secondaire [22] |
| 4 | Officier et secrétaire | Signature | — | source secondaire (citation du texte) [111] |
| 5 | Usager | Remise de l'acte ; gratuit dans les délais | — | source secondaire [114, 124] |
| 6 | BUNEC | Intégration au fichier national, attribution du numéro personnel | — | source secondaire [113] |

**Hors délai** : un jugement est nécessaire. Circuit du jugement supplétif : requête au tribunal
(souvent avec un certificat de non-inscription), audience, jugement transcrit par l'officier dans le
registre [125, 126, 127]. En avril 2024, des audiences foraines visaient 80 000 élèves ;
48 232 jugements favorables ont été rendus [118, 128]. Environ 1,6 million d'écoliers sans
acte ont été recensés en 2022-2023 [118].

### 4.5 Circuit — mariage civil

| Étape | Qui | Document | Délai |
|---|---|---|---|
| 1 | Futurs époux | Dossier (pièces d'identité, actes de naissance, certificats, témoins) ; liste propre à chaque commune | — |
| 2 | Officier | Publication des bans | Célébration seulement après un mois [108] |
| 3 | Toute personne ayant intérêt | Opposition écrite ou orale | Pendant la publication [129, 130] |
| 4 | Procureur | Dispense de publication pour motifs graves | — [129] |
| 5 | Officier | Célébration, acte contresigné par les parties | — [131] |
| 6 | Officier | Avis de mention marginale aux centres de naissance des époux | 15 jours (régime de 1981) [132] |

Ces règles viennent de l'ordonnance de 1981 ; leur maintien sous la loi de 2024 est **à
confirmer**. Des mariages collectifs célébrés sans publication des bans sont menacés d'annulation
[133]. La loi de 2024 organise la transcription du mariage coutumier (art. 49), après un délai
d'opposition de 30 jours selon une source unique [134, 135] : **à confirmer**.

### 4.6 Circuit — décès

Déclaration par un proche ou le chef de l'établissement, avec deux témoins (régime de 1981), dans
les 90 jours (pratique actuelle ; régime de 2024 **à confirmer**). L'officier dresse l'acte et
avise le BUNEC pour la mention marginale [108, 136, 137]. Moins de 10 % des décès seraient
enregistrés [138, 139].

### 4.7 Copies et extraits

- Demande au guichet, recherche manuelle dans le registre, copie, signature de l'officier, timbres
  [140].
- Montants rapportés : timbre fiscal 1 000 F et timbre communal 500 F, soit 1 500 F (la source
  [173] donne un timbre fiscal homologué de 1 500 F : valeur **à confirmer**) ; 1 500 à
  2 000 F selon les communes ; intermédiaires à partir de 2 000 F [140, 141, 142]. Aucun tarif
  officiel retrouvé. Le timbre communal relevait de la loi n° 2009/019, abrogée : le droit perçu
  aujourd'hui et son bénéficiaire sont **à confirmer**.
- Dans un centre informatisé, l'acte s'imprime « en quelques secondes » [143] ; dans l'Est, le
  PNUD rapporte un passage d'environ 45 à 15 minutes par acte [144].

### 4.8 Rectification, reconstitution, mentions marginales

La rectification et la reconstitution d'un acte relèvent du juge (art. 22-23 de l'ordonnance de
1981). Les mentions marginales sont portées et signées par l'officier ; avis au centre de
conservation sous 15 jours [115, 119, 132]. Équivalents dans la loi de 2024 : **à confirmer**.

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
  l'automatisation avec signature numérique dans le système national [149, 150, 151].
  Articles **à confirmer**.

**Conséquence** : un acte tiré d'un logiciel communal n'a aucune valeur juridique ; le numéro
personnel, le fichier national et le logiciel relèvent du BUNEC ; la rectification relève du juge
[22, 105, 110]. La possibilité, pour une commune, de connecter un logiciel de gestion au
SIGEC n'est évoquée par aucune source : **à confirmer** avec le BUNEC.

---

## 5. Services aux usagers et urbanisme

### 5.1 Les cinq actes d'urbanisme

Base : loi n° 2004/003 du 21/04/2004 régissant l'urbanisme ; décret n° 2008/0739/PM du 23/04/2008
fixant les règles d'utilisation du sol et de la construction (une copie porte le n° 2008/0736/PM :
numéro **à confirmer**) [17, 18, 152]. La délivrance de ces actes est une compétence transférée
aux communes, probablement à l'art. 158 du CGCTD (**à confirmer**) [153].

| Acte | Délivré par | Délai | Issue faute de réponse | Validité | Niveau |
|---|---|---|---|---|---|
| Certificat d'urbanisme | Maire, après avis technique des services de l'urbanisme de l'État | 15 jours après dépôt (art. 7 du décret) | — | 6 mois à 1 an, prorogeable (formulation ambiguë) | source secondaire (citation du texte) [17, 18, 154] |
| Permis d'implanter | Maire | 15 jours ; affichage en mairie sous 5 jours | Réputé acquis | 1 an | source secondaire (guides communaux) [155, 156] |
| Permis de construire | Maire | 45 jours après dépôt | Réputé acquis | 2 ans si les travaux ne commencent pas | source secondaire (citation du texte) [17, 19, 157] |
| Permis de démolir | Maire | 45 jours | Réputé acquis | 1 an | source secondaire [17, 152] |
| Certificat de conformité | Maire | 45 jours après la déclaration d'achèvement (déposée dans les 30 jours de la fin des travaux) | — | — | source secondaire [17, 152] |

Critère qui distingue le permis d'implanter du permis de construire : **à confirmer** dans le
décret (le permis de construire est exigé « même si [la construction] ne comporte pas de
fondation ») [17, 158].

### 5.2 Circuit — permis de construire

| Étape | Qui | Document | Délai ou coût |
|---|---|---|---|
| 0. Préalables | Demandeur, géomètre, conservation foncière, commune | Plan de masse et de situation, certificat de propriété, certificat d'urbanisme | Plusieurs semaines ; données de Douala de 2015 [159, 160] |
| 1. Dépôt | Demandeur | Demande timbrée, pièces, devis, plans | Timbre de 1 000 F (Douala) [159] |
| 2. Récépissé | Service de l'urbanisme | Récépissé de dépôt | — |
| 3. Instruction | Service technique, commission technique | Rapport, avis | [152, 161] |
| 4. Paiement | Demandeur → receveur | Quittance | 1 % de la valeur de la construction (taux de l'ancien Code général des impôts, maintien **à confirmer**) [159, 162] |
| 5. Décision | Maire | Arrêté de permis ou refus motivé | 45 jours, sinon réputé acquis [18, 19] |
| 6. Affichage | Bénéficiaire | Panneau de chantier | Pendant les travaux [157] |

Le permis ne serait délivré que sur un terrain titré (fiche de Douala) [159] : **à confirmer**
dans le décret.

### 5.3 Démarches courantes à la mairie

| Démarche | Pièces | Coût observé | Qui signe | Niveau |
|---|---|---|---|---|
| Copie certifiée conforme | Original et photocopie | 200 à 500 F par document ; plus pour un acte de naissance | Maire ou adjoint (ou sous-préfet) | à confirmer [163, 164] |
| Légalisation de signature | Signature en présence de l'agent, pièce d'identité | 500 à 1 000 F | Compétence contestée : maire ou sous-préfet | **à confirmer** [163, 165] |
| Certificat de domicile | CNI, justificatif de domicile, plan de localisation | Douala : 1 500 F + 500 F ; Yaoundé : 1 000 F + 200 F (sources de dates différentes) | Officier d'état civil, maire | **à confirmer** [164, 166] |
| Certificat de résidence | Distinct du certificat de domicile ; exigé pour le mariage | Non trouvé | Mairie, commissariat ou sous-préfecture | source secondaire [167] |
| Certificat de vie (pensionnés CNPS) | Formulaire CNPS légalisé en mairie ; campagne du 01/10 au 31/12 (circulaire de 2018) | Non trouvé | Maire | source secondaire [168, 169, 170] |
| Déclaration de manifestation publique | Déclaration signée | Gratuit | **Sous-préfet**, pas le maire (loi n° 90/055 du 19/12/1990) | source secondaire [171, 172] |

Les tarifs reposent sur des timbres fiscaux et communaux ; ils varient d'une commune à l'autre et
font l'objet de surfacturations [173].

### 5.4 Hygiène, salubrité et police municipale

- Le maire exerce la police municipale. Le décret n° 2022/354 du 09/08/2022 en fixe les modalités :
  agents non armés, sous l'autorité du maire, qui constatent les contraventions par procès-verbal
  [174, 175, 176].
- La taxe d'hygiène et de salubrité serait intégrée à l'IGS collecté par la DGI [74] : **à
  confirmer**.
- Barème des amendes d'hygiène : non trouvé.
- Circuit type (reconstitué, à valider avec la mairie) : arrêté municipal → tournée de contrôle →
  procès-verbal → mise en demeure → amende ou fermeture → encaissement → contentieux.

---

## 6. Patrimoine, domaine et équipements marchands

- **Domaine** : les domaines public et privé d'une CTD « sont constitués de biens meubles et
  immeubles acquis à titre onéreux ou gratuit » (CGCTD, art. 57) [1]. Le domaine public communal
  comprend notamment rues, places, marchés, cimetières et voies d'intérêt local [177].
  L'inaliénabilité, posée par la loi de 1974, est **à vérifier** dans le CGCTD [31].
- **Marchés et boutiques** : loyers des espaces aménagés maintenus par la loi n° 2024/020 ;
  identiques pour tous, seule la superficie les différencie ; collecte communale transitoire « selon
  les canaux habituels » [96, 97]. L'obligation d'un contrat de location et l'interdiction de
  la sous-location viennent d'un décret de 2002 probablement caduc [178] : bonne pratique, pas
  obligation démontrée.
- **Droits de place** : 100 à 500 F par jour sous la loi n° 2009/019 (abrogée) ; régime actuel
  **à confirmer** [98].
- **Gares routières, abattoirs, fourrière, parkings, quais** : redevances maintenues ; mode de
  gestion (régie ou délégation) non documenté [162].
- **Cimetières** : aucune source camerounaise trouvée ; à collecter auprès de la mairie.
- **Circuit type « location d'une boutique »** (reconstitué, à valider) : demande du commerçant →
  vérification de disponibilité → attribution par le maire (tarif voté) → contrat signé → avis de
  loyer mensuel → paiement à la régie contre quittance → relance des impayés → résiliation.
- **Inventaire** : la circulaire de préparation des budgets 2027 exige un inventaire du patrimoine
  cosigné par l'ordonnateur et le comptable [72].

---

## 7. Commande publique

Base : décret n° 2018/366 du 20/06/2018 portant Code des marchés publics. Le maire est maître
d'ouvrage [179, 180]. Modifications depuis 2018 : **à confirmer**.

| Étape | Qui | Document | Niveau |
|---|---|---|---|
| 1. Programmation | Maire, services | Plan de passation des marchés, aligné sur le budget | source secondaire [181] |
| 2. Publication | Maître d'ouvrage | Avis d'appel d'offres sur **COLEPS**, obligatoire pour les CTD dès 2025 (arrêté n° 333/A/MINMAP/CAB du 27/12/2024) | source secondaire [21, 182] ; phases du calendrier divergentes |
| 3. Ouverture et évaluation | Commission interne de passation ; à défaut, commission départementale auprès du préfet | PV d'ouverture, rapport d'analyse | source secondaire [183, 184] |
| 4. Seuil | — | Commissions saisies à partir de 5 M FCFA ; en dessous, bons de commande ou lettres-commandes | **à confirmer** [181, 183] |
| 5. Attribution, signature | Maire | Décision d'attribution, marché | source secondaire [179] |
| 6. Exécution | Maître d'œuvre | Ordres de service, décomptes, réception | à confirmer |
| 7. Régulation | ARMP | Recours, audits, sanctions | source secondaire [185, 186] |

Une circulaire du MINMAP du 19/02/2026 annoncerait une « tolérance zéro » pour les procédures hors
COLEPS [187] : **à confirmer**. Le projet de digitalisation lui-même sera probablement un marché
public de la commune.

---

## 8. Courrier et archives

### 8.1 Circuit — courrier et parapheur

L'organigramme-type place un « Bureau d'ordre et du courrier » sous le secrétaire général [34] ;
une autre lecture le range dans le service des affaires générales [34] : **à confirmer** sur
l'annexe de l'arrêté. Une mairie étudiée distingue trois bureaux : arrivée, transmission et suivi,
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
  mettre en conformité [189, 190, 191]. Elle abroge la loi n° 2000/010 selon la DGB [190]
  (article d'abrogation non lu).
- « Intangibles » interdit d'altérer un document ; l'élimination réglementée des archives courantes
  à l'échéance de leur durée de conservation reste possible. Règles de tri, d'élimination et valeur
  d'une copie numérique : **à confirmer** dans les textes d'application.
- État constaté : environ la moitié des souches d'actes d'état civil est inexploitable selon le
  BUNEC ; documents introuvables ; archives mal entretenues ; incendies [192, 193, 194, 195].
- Aucune politique de conservation des données des plateformes d'e-gouvernement n'a été trouvée par
  une enquête de 2024 [196].

---

## 9. Personnel et paie

### 9.1 Statut du personnel

- Le CGCTD prévoit un statut de la fonction publique locale. Un projet a été examiné en juillet
  2020 ; aucune signature n'a été retrouvée [197]. Statut **à confirmer** auprès du MINDDEVEL.
- En attendant, le personnel communal relèverait du décret n° 82/100 du 03/03/1982 et, pour
  l'essentiel, du Code du travail (loi n° 92/007 du 14/08/1992) [198]. **À confirmer**.
- Trois populations aux règles différentes : agents recrutés par la commune ; fonctionnaires de
  l'État détachés ou mis à disposition ; agents de l'État en poste non payés par la commune, comme
  le receveur municipal [5, 50].
- Les emplois suivent les tableaux-types de l'arrêté n° 00136 du 24/08/2009, que chaque commune
  adapte [34].
- Aucune statistique nationale sur les effectifs communaux n'a été trouvée.

### 9.2 Circuit — recrutement (reconstitué, à valider)

| Étape | Qui | Document | Contrôle |
|---|---|---|---|
| 1. Besoin | Chef de service, SG | Note de besoin rattachée à un emploi du tableau-type | Emploi prévu à l'organigramme |
| 2. Crédit | Service financier | Vérification de la ligne « personnel » | Plafond de 35 % (circulaire) [84] |
| 3. Autorisation | Conseil municipal | Délibération ou inscription au budget | Approbation de tutelle [7] |
| 4. Engagement | Maire | Arrêté ou contrat de travail | Visa du contrôleur financier [71] |
| 5. Prise de service | Agent, service du personnel | PV, dossier individuel | — |
| 6. Affiliation | Service du personnel | Immatriculation à la CNPS | — |
| 7. Transmission | Maire | Acte au préfet | Contrôle de légalité [7] |

### 9.3 Circuit — paie mensuelle

Collecte des variables (présences, primes, avances) → calcul des états de solde → engagement,
liquidation et mandat collectif par le maire → visa du contrôleur financier → prise en charge et
paiement par le receveur → reversement des retenues (CNPS, DGI) → déclarations annuelles
[9, 71]. Les délais de déclaration sont **à confirmer**.

**Retenues et charges** : cotisations CNPS (pension, prestations familiales, accidents du travail),
impôt sur le revenu (IRPP) avec ses centimes additionnels, contribution au Crédit foncier, Fonds
national de l'emploi, redevance audiovisuelle, taxe de développement local. **Tous les taux et
barèmes sont à confirmer** sur le Code général des impôts et les textes de la CNPS en vigueur : ils
n'ont pu être vérifiés dans aucune source pendant la campagne.

**Odoo** : la documentation d'Odoo 18 ne compte ni le Cameroun ni aucun pays de la CEMAC parmi ses
localisations de paie, et le module `l10n_cm` ne couvre que la comptabilité (texte lu)
[199, 200].

### 9.4 Élus

- Le conseil fixe par délibération l'indemnité de session des conseillers ; le CGCTD prévoit une
  assurance (art. 128) et une protection pénale (art. 129) des élus [3] (source unique ; numéros
  d'articles **à confirmer**).
- La presse attribue au décret n° 2015/405 un traitement de 250 000 F pour le maire, 150 000 F pour
  un adjoint et 400 000 F pour le « maire de ville » [201, 202]. Or le maire de ville élu
  n'existe que depuis le CGCTD de 2019 : la référence est incohérente. **Texte en vigueur à
  retrouver** ; aucun montant ne doit être paramétré avant.

---

## 10. Contrôle et gouvernance

| Contrôle | Porteur | Objet | Niveau |
|---|---|---|---|
| Tutelle | Préfet, MINDDEVEL | Légalité des actes, approbation du budget et des comptes | source secondaire [7, 54] |
| Contrôle financier | Contrôleur financier (MINFI) | Visa préalable des engagements | source secondaire [71] |
| Contrôle du comptable | Receveur municipal | Régularité avant paiement | source secondaire [9] |
| Jugement des comptes | Chambre des comptes de la Cour suprême (loi n° 2003/005 du 21/04/2003) | Comptes de gestion, audits de gestion | source secondaire [81, 203] |
| Vérification, discipline budgétaire | CONSUPE, Conseil de discipline budgétaire et financière | Fautes de gestion des ordonnateurs | **à confirmer** (textes non relus) |
| Lutte contre la corruption | CONAC | Rapports annuels | source secondaire [204, 205] |
| Marchés | ARMP, MINMAP | Régulation, recours | source secondaire [185] |
| Finances locales | CONAFIL (décret n° 2020/6635/PM) | Statistiques, rapport annuel | source secondaire [206] |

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
quartiers et villages [40, 53]. Numéros d'articles **à confirmer**.

---

## 11. Cadre du numérique

| Texte | Objet | Niveau |
|---|---|---|
| Loi n° 2010/012 du 21/12/2010 (cybersécurité et cybercriminalité) | Preuve et certification électroniques ; l'ANTIC est autorité de certification racine | source secondaire [210] ; articles **à confirmer** |
| Loi n° 2010/021 du 21/12/2010 (commerce électronique) | Écrit et signature électroniques | **à confirmer** [211] |
| **Loi n° 2024/017 du 23/12/2024** (données personnelles) | Autorité de protection ; autorisation préalable de certains traitements, déclaration pour les autres ; applicable depuis le 23/06/2026 (entrée en vigueur différée ou simple délai de mise en conformité : **à confirmer**) | source secondaire [212, 213, 214] ; nom de l'Autorité, règles de transfert hors du Cameroun et procédure **à confirmer** |
| Loi n° 2024/016 du 23/12/2024 (état civil) | Actes électroniques dans le système national du BUNEC | source secondaire [14] |
| Loi n° 2024/001 du 24/07/2024 (archives) | Conservation des originaux, valeur des copies numériques | source secondaire [189] |
| Arrêté n° 080/CAB/PM du 28/05/2025 | Plateforme **Trésor Pay** pour les recettes et dépenses de l'État « et des autres entités publiques » ; fermeture progressive des plateformes non connectées | source secondaire [20, 215] ; application aux communes **déduite**, **à confirmer** |
| Arrêté n° 333/A/MINMAP/CAB du 27/12/2024 | Passation exclusivement électronique sur COLEPS | source secondaire [21] |

**Signature électronique des actes** : aucune source ne confirme la valeur d'une signature
électronique pour un arrêté, une délibération ou un permis. La documentation d'Odoo Sign décrit une
signature électronique « simple » et compte des pages de légalité pour 51 pays, aucune pour le
Cameroun ni la CEMAC (texte lu) [216]. Par défaut, l'acte se signe sur papier et le scan s'archive.

**Données personnelles** : état civil, fichier des contribuables, usagers, agents : chaque
traitement doit être inventorié, puis déclaré ou autorisé. L'hébergement hors du Cameroun reste à
arbitrer avec l'Autorité de protection.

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
| **DIGI-CoR** | MINDDEVEL (rattachement **à confirmer**) | Programme de numérisation des collectivités : 92 milliards de FCFA (environ 163 M USD) en recherche de financement ; 68,5 % des CTD sans réseau informatique structuré | source secondaire [227, 228] |
| Code des CTD digitalisé | MINDDEVEL | Version en ligne du CGCTD | source secondaire [4] |
| Odoo dans le secteur public | — | Aucune référence de commune ou d'administration gérée sous Odoo n'a pu être vérifiée ; seules existent des interopérabilités côté fournisseur (facturation électronique vers l'administration) | texte lu [229, 230] ; références **à confirmer** |

---

## 13. Irritants constatés

| # | Irritant | Constat | Niveau |
|---|---|---|---|
| I1 | **Fuites de recettes en régie** | Tickets papier ; « incapacité à assurer le recouvrement efficace » des recettes propres ; collecte des loyers de marché « selon les canaux habituels » | source secondaire [96, 231] ; pas d'étude communale chiffrée |
| I2 | **Corruption de guichet et surfacturation** | Signature du maire monnayée ; extorsion de commerçants ; timbres surfacturés d'environ 1 000 F | source secondaire [173, 204] |
| I3 | **Tarifs opaques et hétérogènes** | Timbre communal de 200 F à Yaoundé, 500 F à Douala ; certification de 200 à 2 000 F | source secondaire [163, 164, 166] |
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
| I19 | **Instabilité du cadre** | Fonction publique locale non adoptée ; réforme fiscale de 2026 ; révision constitutionnelle d'avril 2026 ; redécoupage annoncé | source secondaire [11, 27, 47, 197] |
| I20 | **Changement d'exécutif** | Scrutin municipal du 07/02/2027 | source secondaire [25] |

Ces irritants fondent la proposition de digitalisation (`PROPOSITION_DIGITALISATION_ODOO.md`).
