# -*- coding: utf-8 -*-
"""Les données de démonstration, communes à toutes les vidéos.

Une seule source, pour que la même demande traverse la série d'un poste à
l'autre : le client la dépose, le CRC la contrôle, la trésorerie la cote…

Les personnes sont fictives. Le jeu d'essai de recette (``pgest_test_data``)
porte des noms et des adresses de collaborateurs réels : il ne doit jamais
apparaître à l'écran. Les agences, elles, sont celles du jeu d'essai — des
noms de pierres, sans équivoque possible.
"""

AGENCE = 'BGFI Bank — Agence AMÉTHYSTE'
CENTRALE = 'BGFI Bank — Direction Centrale'

CLIENT = 'Kalari Négoce SARL'
CLIENT_MATRICULE = 'CL00428'
CLIENT_COURRIEL = 'k•••@kalari-negoce.cm'

REFERENCE = 'TRF0000128'
BENEFICIAIRE = 'EURO SUPPLIES GMBH'
VILLE_BENEF = 'Frankfurt'
PAYS_BENEF = 'Germany'
RUE_BENEF = 'Mainzer Landstrasse 11'
BANQUE_BENEF = 'RHEIN MAIN BANK AG'                      # fictive
IBAN_BENEF = 'DE89 3704 0044 0532 0130 00'               # l'IBAN d'exemple de la norme
BIC_BENEF = 'RMBKDEFFXXX'                                # fictif
MONTANT = '$ 6 300,00'
MONTANT_NB = 6300
DEVISE = 'USD'
TAUX = '568,50'
MONTANT_FCFA = 3581550          # 6 300 × 568,50
MOTIF = 'Achat de biens'
TYPE_IMPORT = 'BIEN'
DATE_DEPOT = '07/10/2026 09:12'
DOMICILIATION = 'DOM-B-2026-0042'
SWIFT = 'SWIFT2610070128'
COMPTE = '10005 AME01 000428 37'

# La cotation (assistant de l'agent trésorerie, puis section « INFORMATIONS
# TRESORERIE » de la fiche) : tous ces champs y sont obligatoires.
REF_MT298 = 'MT298-2610-0128'
BANQUE_CORRESPONDANTE = 'CORRESPONDENT BANK AG'             # fictive
TAUX_APPLIQUER = '0,50'                                     # « Taux à appliquer (%) »
COMMENTAIRE_COTATION = 'Coté au taux du jour.'

# Les collaborateurs — un par poste, matricule à sept caractères.
PERSONNES = {
    'crc': ('Carine Ebode', 'AME0102', 'c•••@bgfi.cm'),
    'chef_agence': ('Martin Ngono', 'AME0120', 'm•••@bgfi.cm'),
    'frontdesk_agent': ('Sandrine Fouda', 'BGF0103', 's•••@bgfi.cm'),
    'frontdesk_admin': ('Luc Tchoumi', 'BGF0112', 'l•••@bgfi.cm'),
    'tresorerie_agent': ('Hervé Abena', 'BGF0203', 'h•••@bgfi.cm'),
    'tresorerie_responsable': ('Claire Mvogo', 'BGF0223', 'c•••@bgfi.cm'),
    'operations_responsable': ('Joël Atangana', 'BGF0334', 'j•••@bgfi.cm'),
    'operateur': ('Inès Bella', 'BGF0303', 'i•••@bgfi.cm'),
    'directeur_operations': ('Roger Owona', 'BGF0001', 'r•••@bgfi.cm'),
    'apurement_agent': ('Nadia Ekotto', 'BGF0403', 'n•••@bgfi.cm'),
    'apurement_responsable': ('Serge Etoa', 'BGF0445', 's•••@bgfi.cm'),
    'controleur': ('Aline Zang', 'BGF0502', 'a•••@bgfi.cm'),
    'administration': ('Paul Messi', 'ADM0001', 'p•••@bgfi.cm'),
}

# La file d'une agence : la demande de la série en tête, puis d'autres
# dossiers de clients fictifs.
FILE_AGENCE = [
    (REFERENCE, CLIENT, MONTANT, 'USD', '07/10/2026'),
    ('TRF0000127', 'Ets Nkolo & Fils', '$ 9 600,00', 'USD', '06/10/2026'),
    ('TRF0000125', 'Sanaga Trading SA', '€ 4 800,00', 'EUR', '06/10/2026'),
    ('TRF0000121', CLIENT, '$ 5 750,00', 'USD', '03/10/2026'),
    ('TRF0000118', 'Wouri Agro SARL', '$ 12 500,00', 'USD', '02/10/2026'),
]

# Le dossier que le CRC adresse au chef d'agence pour arbitrage : le deuxième
# de la file, au montant plus élevé. La demande de la série, elle, part
# directement au Front Desk (vidéos du CRC et du contrôleur).
ARBITRAGE = {
    'reference': FILE_AGENCE[1][0], 'client': FILE_AGENCE[1][1], 'montant': FILE_AGENCE[1][2],
    'devise': FILE_AGENCE[1][3], 'date': '06/10/2026 15:40', 'compte': '10005 AME01 000391 12',
    'type_import': 'BIEN', 'motif': 'Achat de biens', 'beneficiaire': 'ATLAS EQUIPEMENTS SAS', 'pays': 'France',
    'date_avis': '07/10/2026 08:55',
}

# La « Durée Traitement » de chaque dossier de la file (format du calcul
# _compute_temps_affiche : « 1 jr 4 h », « 4 jrs 2 h »).
DUREES = ['1 h', '1 jr 4 h', '1 jr 6 h', '4 jrs 2 h', '5 jrs 3 h']


def file(statut, rangs=(0, 1, 2, 3, 4)):
    """Les lignes d'une liste de travail : les dossiers de FILE_AGENCE retenus,
    tous au statut donné, gérés par le CRC de la série."""
    return [('l-%d' % (k + 1), FILE_AGENCE[r][0], FILE_AGENCE[r][1], PERSONNES['crc'][0], FILE_AGENCE[r][2],
             statut, DUREES[r]) for k, r in enumerate(rangs)]


# Les pièces d'un transfert « Achat de biens » (type BIEN), libellés de
# data/type_transfer_data.xml.
PIECES_BIEN = [
    ('doc-1', 'Facture Proforma', 'proforma_euro_supplies.pdf'),
    ('doc-2', 'Contrat commercial', 'contrat_2026_014.pdf'),
    ('doc-3', "Déclaration d'importation (DI)", 'di_2026_7781.pdf'),
]
