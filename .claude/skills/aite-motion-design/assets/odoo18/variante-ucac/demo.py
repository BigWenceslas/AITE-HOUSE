# -*- coding: utf-8 -*-
"""Les données de démonstration, communes à toutes les vidéos.

Une seule source : les fiches fictives de la base de test, celles des guides
(docs/production/donnees_fictives.md). Aucun vrai salarié n'apparaît à
l'écran : ni nom, ni matricule, ni numéro de sécurité sociale, ni date
d'embauche. Les montants sont ceux que la base calcule pour ces fiches
(relevés en lecture le 09/12/2026) ; ils ne sont ni arrondis ni retouchés.

Chaque vidéo porte la mention « Salaires et profils fictifs ».
"""

MENTION = 'Salaires et profils fictifs'

SOCIETE_CM = 'UCAC&ICAM (Cameroun)'
SOCIETE_CG = 'UCAC&ICAM (Congo)'

# La barre de menus de l'application Paie, par profil (groupes des menus sur
# l'instance, 09/12/2026 : « Analyse » est réservé à Paie / Administrateur).
MENUS_GESTIONNAIRE = ['Tableau de bord', 'Contrats', 'Prestations', 'Fiches de paie', 'Déclarations', 'Configuration']
MENUS_ADMINISTRATEUR = ['Tableau de bord', 'Contrats', 'Prestations', 'Fiches de paie', 'Analyse', 'Déclarations',
                        'Configuration']

# Le compte de démonstration : un identifiant fictif, jamais un vrai compte.
IDENTIFIANT = 'exemple.paie'

# ------------------------------------------------------ Cameroun : EXEMPLE Jean
# Bulletin 44 de la base de test : avril 2026, 7 jours d'absence.
CM = {
    'employe': 'EXEMPLE Jean',
    'initiale': 'E',
    'contrat': 'Contrat EXEMPLE Jean (fictif)',
    'anciennete': '5 ans 1 mois',
    'structure': 'Structure Salariale Camerounaise',
    'numero': 'SLIP/045',
    'nom': 'Fiche de paie - EXEMPLE Jean - avril 2026',
    'du': '01/04/2026', 'au': '30/04/2026',
    'absence': '7', 'payes': '23',
    # (nom, catégorie, quantité, taux, montant, total) — onglet « Calcul de salaire » :
    # les lignes non nulles de la part salariale, dans l'ordre de la base ; lignes à 0,
    # bases de calcul et part patronale omises. Les lignes affichées donnent le net.
    'lignes': [
        ('Salaire de base', 'Basique', '1,00', '100,0000', '268 333 FCFA', '268 333 FCFA'),
        ('Prime d ancienneté', 'ANCIENNETE', '1,00', '10,0000', '161 645 FCFA', '16 165 FCFA'),
        ('Indemnite Logement', 'GAIN TAXABLE', '1,00', '50,0000', '269 500 FCFA', '134 750 FCFA'),
        ('Sursalaire', 'GAIN TAXABLE', '1,00', '100,0000', '30 800 FCFA', '30 800 FCFA'),
        ('Prime de transport', 'FRAIS PROFESSIONNELS', '1,00', '100,0000', '15 333 FCFA', '15 333 FCFA'),
        ('Salaire imposable', 'Salaire imposable', '1,00', '100,0000', '465 381 FCFA', '465 381 FCFA'),
        ('Crédit foncier salariale', 'RETENUE SALARIAL', '1,00', '1,0000', '380 225 FCFA', '3 802 FCFA'),
        ('Redevance Audio Visuelle (CRTV)', 'RETENUE SALARIAL', '1,00', '1,1967', '380 225 FCFA', '4 550 FCFA'),
        ('Taxe de développement locale (TDL)', 'RETENUE SALARIAL', '1,00', '0,6805', '330 631 FCFA', '2 250 FCFA'),
        ('Pension vieillesse salairiale', 'COTISATION SALARIALE', '1,00', '4,2000', '450 048 FCFA', '18 902 FCFA'),
        ('Avances — ADV/2026/00001: 30000.00', 'Déduction', '1,00', '100,0000', '-30 000 FCFA', '-30 000 FCFA'),
        ('Prêts — LOAN/2026/00001: 25000.00', 'Déduction', '1,00', '100,0000', '-25 000 FCFA', '-25 000 FCFA'),
        ('Retenue assurance santé', 'Déduction', '1,00', '100,0000', '-5 000 FCFA', '-5 000 FCFA'),
        ('Retenue soutien scolaire', 'Déduction', '1,00', '100,0000', '-3 000 FCFA', '-3 000 FCFA'),
        ('IRPP', 'RETENUE SALARIAL', '1,00', '4,7508', '380 225 FCFA', '18 064 FCFA'),
        ('CAC/IRPP', 'RETENUE SALARIAL', '1,00', '10,0000', '18 064 FCFA', '1 806 FCFA'),
        ('Salaire net', 'Net', '1,00', '100,0000', '353 006 FCFA', '353 006 FCFA'),
    ],
    # Les bulletins déjà validés de l'année (liste « Fiches de paie de l'employé »)
    'precedents': [
        ('SLIP/044', '01/03/2026', '461 250 FCFA', 'Terminé'),
        ('SLIP/043', '01/02/2026', '458 869 FCFA', 'Terminé'),
        ('SLIP/042', '01/01/2026', '488 868 FCFA', 'Terminé'),
    ],
}

# Le bulletin imprimé (rapport « Bulletin de Paie », bulletin 44) : la part
# salariale de la grille Sage (colonnes Base, Taux et part patronale omises).
PDF_CM = {
    'periode': 'Période du : 01/04/26     au : 30/04/26',
    'matricule': 'FICTIF-CM-01', 'categorie': 'Catégorie VIII', 'anciennete': '5 ans 1 mois',
    'presence': 'Présence : 23 jour(s) payé(s) / 30 (absence : 7)',
    'bulletin': 'Bulletin N° : SLIP/045',
    'lignes': [
        ('1000', 'Salaire de base', '23,00', '268333', ''),
        ('1060', 'Sursalaire', '1,00', '30800', ''),
        ('1140', 'Prime d ancienneté', '1,00', '16165', ''),
        ('1245', 'Indemnite Logement', '1,00', '134750', ''),
        ('1260', 'Prime de transport', '1,00', '15333', ''),
        ('', 'Total Brut', '', '465381', ''),
        ('1380', 'Crédit foncier', '', '', '3802'),
        ('1400', 'Redevance Audio Visuelle (CRTV)', '', '', '4550'),
        ('1420', 'Taxe de développement locale (TDL)', '', '', '2250'),
        ('1460', 'Pension vieillesse CNPS', '', '', '18902'),
        ('1480', 'IRPP', '', '', '18064'),
        ('1500', 'CAC/IRPP', '', '', '1806'),
        ('', 'Total Cotisations', '', '', '49374'),
        ('1700', 'Prêts — LOAN/2026/00001: 25000.00', '', '', '25000'),
        ('1710', 'Retenue assurance santé', '', '', '5000'),
        ('ADVANCE_SALARY', 'Avances — ADV/2026/00001: 30000.00', '', '', '30000'),
        ('RET_SOUTIEN', 'Retenue soutien scolaire', '', '', '3000'),
    ],
    'net': '353006',
}

# ---------------------------------------------------------- Congo : EXEMPLE Marie
# Bulletin 47 de la base de test : mars 2026.
CG = {
    'employe': 'EXEMPLE Marie',
    'initiale': 'E',
    'contrat': 'Contrat EXEMPLE Marie (fictif)',
    'anciennete': '6 ans 9 mois',
    'structure': 'Bulletin mensuel - Congo',
    'numero': 'SLIP/048',
    'nom': 'Fiche de paie - EXEMPLE Marie - mars 2026',
    'du': '01/03/2026', 'au': '31/03/2026',
    'absence': '0',
    # Les lignes non nulles de la part salariale, dans l'ordre de la base. Omises :
    # les règles standard BASIC et GROSS, le détail des primes non imposables
    # (repris par « Total non imposable ») et les totaux intermédiaires.
    'lignes': [
        ('Salaire de base conventionnel', 'Gains imposables (Congo)', '1,00', '100,0000', '400 000 FCFA', '400 000 FCFA'),
        ('Sursalaire', 'Gains imposables (Congo)', '1,00', '100,0000', '30 000 FCFA', '30 000 FCFA'),
        ("Prime d'anciennete", 'Gains imposables (Congo)', '1,00', '100,0000', '24 000 FCFA', '24 000 FCFA'),
        ('Prime de diplome', 'Gains imposables (Congo)', '1,00', '100,0000', '15 000 FCFA', '15 000 FCFA'),
        ("Prime de fin d'année", 'Gains imposables (Congo)', '1,00', '100,0000', '150 000 FCFA', '150 000 FCFA'),
        ('Brut imposable', 'Salaire imposable', '1,00', '100,0000', '619 000 FCFA', '619 000 FCFA'),
        ('CNSS salariale (pension)', 'Cotisations salariales (Congo)', '1,00', '100,0000', '-24 760 FCFA', '-24 760 FCFA'),
        ('TOL (taxe locale)', 'Cotisations salariales (Congo)', '1,00', '100,0000', '-1 000 FCFA', '-1 000 FCFA'),
        ('CAMU (assurance maladie universelle)', 'Cotisations salariales (Congo)', '1,00', '100,0000', '-471 FCFA',
         '-471 FCFA'),
        ('IRPP', 'Cotisations salariales (Congo)', '1,00', '100,0000', '-70 908 FCFA', '-70 908 FCFA'),
        ('Total non imposable', 'Allocation', '1,00', '100,0000', '75 000 FCFA', '75 000 FCFA'),
        ('Retenue soutien scolaire', 'Retenues (Congo)', '1,00', '100,0000', '-4 000 FCFA', '-4 000 FCFA'),
        ('Retenue assurance santé', 'Retenues (Congo)', '1,00', '100,0000', '-6 000 FCFA', '-6 000 FCFA'),
        ('Prêt décès', 'Retenues (Congo)', '1,00', '100,0000', '-20 000 FCFA', '-20 000 FCFA'),
        ('Salaire net', 'Net', '1,00', '100,0000', '566 861 FCFA', '566 861 FCFA'),
    ],
}
