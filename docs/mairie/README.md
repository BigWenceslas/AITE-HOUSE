# Digitalisation d'une mairie camerounaise avec Odoo 18

Dossier d'avant-vente d'AITE Consulting, daté du 14/12/2026 et mis à jour le 15/12/2026 après lecture des textes officiels. La commune cliente n'est pas encore nommée.

| Fichier | Contenu | Lecteur |
|---|---|---|
| `PROPOSITION_DIGITALISATION_ODOO.md` | Proposition d'AITE : synthèse d'une page, principes, architecture, processus → Odoo, modules `aite_mairie_*`, lots, charges en jours-homme (à affiner), hébergement, paiement mobile, portail, conduite du changement, risques, questions au client. Aucun prix | Décideur, chef de projet |
| `ETUDE_FONCTIONNEMENT_MAIRIE_CAMEROUN.md` | Fonctionnement d'une commune : institutions, finances, état civil, urbanisme, domaine, marchés, courrier, personnel, contrôle, numérique, initiatives, irritants | Consultant, analyste |
| `SOURCES.md` | Bibliographie commune numérotée [n], avec le niveau de preuve de chaque source ; liste des points à confirmer et des textes primaires à lire | Tous |

**Ordre de lecture conseillé** : la section 1 de la proposition, puis la section 13 de l'étude
(irritants), puis le reste selon le besoin.

**Relecture critique (14/12/2026)** : renvois [n] contrôlés, capacités d'Odoo et des modules OCA
revérifiées dans le code et les dépôts 18.0 ; ajout des risques de fin de support d'Odoo 18, de
sécurité et de coûts récurrents.

**Vérification sur textes officiels (15/12/2026)** : les faits juridiques de l'étude et de la
proposition ont été contrôlés sur les textes officiels camerounais ; les valeurs corrigées ont été
reportées dans les trois documents, et 31 sources ont été ajoutées à `SOURCES.md` ([275] à [305]).
Plusieurs recommandations de la proposition en ont été ajustées (signalées « ajusté le
15/12/2026 »).

**Niveau de preuve** : le code, la documentation d'Odoo et les modules OCA sont au niveau « texte
lu ». Depuis le 15/12/2026, les principaux textes juridiques camerounais le sont aussi, avec
l'article cité : CGCTD, RGCP, lois n° 2024/016 (état civil), 2024/017 (données personnelles),
2024/020 (fiscalité locale) et 2024/001 (archives), Code général des impôts 2026, textes
d'urbanisme et des marchés publics, arrêté Trésor Pay. Restent non lus, entre autres : l'arrêté
conjoint du 15/05/2026 sur la fiscalité locale, le plan comptable des CTD, l'arrêté COLEPS, le
décret sur les indemnités des élus, les lois de 2010 sur la signature électronique et tous les
textes d'application des lois de 2024 (aucun trouvé). Tout point encore marqué « à confirmer »
(liste dans `SOURCES.md`) doit être vérifié avant un cahier des charges ou un paramétrage.

**Dossiers de recherche** (`dossiers_recherche/`) : les six dossiers bruts (A institutions, B finances,
C état civil, D services, E personnel et gouvernance, F numérique), chacun terminé par sa section
« Contre-vérification » (verdicts par affirmation), puis par sa section « Vérification sur textes
officiels (15/12/2026) » (section 9, ou 10 pour le dossier C). Ils servent de preuve détaillée à
l'étude.

**Versions PDF** (`pdf/`, charte AITE, 15/12/2026) : `AITE_Proposition_digitalisation_mairie_Odoo.pdf`,
`AITE_Etude_fonctionnement_mairie_Cameroun.pdf`, `AITE_Sources_et_points_a_confirmer.pdf` et
`AITE_Dossier_mairie_complet.pdf` (les trois réunis, page de garde commune). Pour les régénérer après
une modification des `.md` : `python3 docs/mairie/pdf/build/build_pdf.py` (ou avec `proposition`,
`etude`, `sources` ou `complet` pour un seul ; prérequis et fonctionnement en tête du script).
