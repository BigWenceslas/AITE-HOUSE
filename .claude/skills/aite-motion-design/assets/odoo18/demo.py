# -*- coding: utf-8 -*-
"""Les données de démonstration, communes à toutes les vidéos du SIRH CSI SARL.

Une seule source, pour que les mêmes salariés et les mêmes bulletins traversent
la série : le bulletin A4 de la vidéo 01 est celui qui part par e-mail dans la
vidéo 02, qui figure au livre de paie de la vidéo 04, etc.

TOUT EST FICTIF : salariés, numéros (ids), matricules, adresses e-mail,
emplois et montants. Rien n'est tiré de ``exports/`` ni de la base de CSI SARL
(les noms ont été choisis puis cherchés dans ``exports/`` : aucune
occurrence). Les adresses e-mail sont en ``exemple.invalid`` (domaine réservé,
qui ne peut appartenir à personne) ; aucune vraie adresse de base Odoo n'est
montrée. Les montants sont plausibles mais inventés, en FCFA ; les taux de
cotisation n'apparaissent pas (« à confirmer » tant que le référent paie ne
les a pas validés, CLAUDE.md).

Seuls sont réels les noms des deux sociétés (CSI SARL, Pièces Auto &
Accessoires) et les libellés de l'application, relevés dans le dépôt.
"""

SOCIETE = 'CSI SARL'
SOCIETE_2 = 'Pièces Auto & Accessoires'
SOCIETE_COURRIEL = 'paie@exemple.invalid'          # adresse de la société, fictive

# L'utilisatrice de la série : la gestionnaire de paie (fictive).
GESTIONNAIRE = 'Mireille Ngo Bassong'
GESTIONNAIRE_COURRIEL = 'gestionnaire.paie@exemple.invalid'

MOIS = '11/2026'
PERIODE = ('01/11/2026', '30/11/2026')
LOT = 'Paie 2026-11 CSI SARL'                         # nom de lot sur le modèle du guide (« Paie 2026-12 CSI SARL »)
LOTS_PRECEDENTS = ['Paie 2026-10 CSI SARL', 'Paie 2026-09 CSI SARL']

# Les salariés : id (le numéro par lequel Odoo et les bilans d'AITE les
# désignent), matricule, nom, emploi, accord pour l'e-mail, adresse personnelle.
# Les ids sont pris HORS de la plage de la base (901 à 912 ; la base de test
# n'a que des ids de 1 à 34) : un bilan « salarié(s) 907 » ne peut désigner
# aucun vrai salarié de CSI SARL.
SALARIES = {
    901: ('CS901', 'Aïcha Manga', 'Comptable', True, 'a.manga@exemple.invalid'),
    902: ('CS902', 'Bruno Essomba', 'Conducteur de travaux', True, 'b.essomba@exemple.invalid'),
    903: ('CS903', 'Clarisse Nkoulou', 'Assistante RH', True, 'c.nkoulou@exemple.invalid'),
    904: ('CS904', 'Daniel Fotso', 'Chef de chantier', True, 'd.fotso@exemple.invalid'),
    905: ('CS905', 'Estelle Ndzana', 'Secrétaire', True, 'e.ndzana@exemple.invalid'),
    906: ('CS906', 'Rodrigue Ebogo', 'Électricien', True, 'r.ebogo@exemple.invalid'),
    907: ('CS907', 'Gérard Mbida', 'Magasinier', True, ''),             # accord, mais aucune adresse personnelle
    908: ('CS908', 'Joëlle Abessolo', 'Comptable', True, 'j.abessolo@exemple.invalid'),
    909: ('CS909', 'Kevin Owono', 'Maçon', True, 'k.owono@exemple.invalid'),
    910: ('CS910', 'Laure Ateba', 'Assistante de direction', True, 'l.ateba@exemple.invalid'),
    911: ('CS911', 'Hervé Tchinda', 'Technicien', True, 'h.tchinda@exemple.invalid'),
    912: ('CS912', 'Gaston Bilong', 'Chauffeur', True, 'g.bilong@exemple.invalid'),
}

# Les bulletins de novembre : référence, id du salarié, lot, brut, net, état.
# État : 'done' (validé, libellé d'Odoo « Fait »), 'verify' (« En attente »).
# Le bulletin de Hervé Tchinda est un bulletin isolé (entrée dans le mois), pas
# encore validé : il sert à montrer qu'un bulletin non validé ne part pas.
BULLETINS = [
    ('SLIP/0412', 901, LOT, 685000, 548320, 'done'),
    ('SLIP/0413', 902, LOT, 920000, 712450, 'done'),
    ('SLIP/0414', 903, LOT, 410000, 352180, 'done'),
    ('SLIP/0415', 904, LOT, 780000, 615900, 'done'),
    ('SLIP/0416', 905, LOT, 365000, 317240, 'done'),
    ('SLIP/0417', 906, LOT, 455000, 389310, 'done'),
    ('SLIP/0418', 907, LOT, 265000, 236940, 'done'),
    ('SLIP/0419', 908, LOT, 640000, 465630, 'done'),     # net après un acompte de 50 000 (vidéo 05)
    ('SLIP/0420', 909, LOT, 276190, 246470, 'done'),     # un jour de congé sans solde (vidéo 05)
    ('SLIP/0421', 910, LOT, 520000, 433470, 'done'),
    ('SLIP/0422', 912, LOT, 310000, 274150, 'done'),
    ('SLIP/0423', 911, '', 380000, 329760, 'verify'),
]

# Libellés des états de bulletin affichés par Odoo : « En attente » est relevé
# (guide de recette, R05) ; « Fait » est « libellé à constater » (R24) : écart
# signalé dans ECARTS.md.
ETATS = {'draft': ('Brouillon', 'brouillon'), 'verify': ('En attente', 'attente'),
         'done': ('Fait', 'fait'), 'paid': ('Payé', 'fait'), 'cancel': ('Annulé', 'annule')}


def montant(n):
    """3 581 550 : espaces fines insécables, sans décimale (le bulletin arrondit au franc)."""
    return '{:,}'.format(int(n)).replace(',', ' ')


def bulletin(ref):
    """Le bulletin ``ref`` : dict avec ses données et celles de son salarié."""
    for r, ident, lot, brut, net, etat in BULLETINS:
        if r == ref:
            matricule, nom, emploi, accord, adresse = SALARIES[ident]
            return {'ref': r, 'id_salarie': ident, 'lot': lot, 'brut': brut, 'net': net, 'etat': etat,
                    'matricule': matricule, 'nom': nom, 'emploi': emploi, 'accord': accord, 'adresse': adresse}
    raise KeyError(ref)


# Le bulletin A4 de la série (vidéos 01 et 02) : Aïcha Manga, novembre 2026.
# Codes et libellés des lignes : paie/corrections.py (BASIC, RFS01 « IRPP », RFS02 « CAC ») et le gabarit
# paie/bulletin/report_bulletin_csi.xml (RSS01, RFS05) ; montants inventés, sans taux (à confirmer), et
# choisis pour qu'aucun taux ne se lise par division (cotisation / brut, CAC / IRPP, CFC / brut).
BULLETIN_A4 = {
    'ref': 'SLIP/0412',
    'gains': [('BASIC', 'Salaire de base au prorata des jours présents', 685000)],
    'brut': 685000,
    'cotisations': [('RSS01', 'Pension vieillesse, invalidité, décès (CNPS)', 26915)],
    'total_cotisations': 26915,
    'retenues': [('RFS01', 'IRPP', 92480), ('RFS02', 'CAC', 9415), ('RFS05', 'Crédit foncier (CFC)', 7870)],
    'total_retenues': 109765,
    'net': 548320,
    'net_lettres': 'cinq cent quarante-huit mille trois cent vingt',
}
assert BULLETIN_A4['brut'] - BULLETIN_A4['total_cotisations'] - BULLETIN_A4['total_retenues'] == BULLETIN_A4['net']


# Le bulletin isolé de Hervé Tchinda (SLIP/0423, « En attente ») imprimé dans la vidéo 01 : entré dans le
# mois, fiche incomplète (matricule « à compléter ») ; mêmes précautions que BULLETIN_A4 (aucun taux lisible).
BULLETIN_A4_ATTENTE = {
    'ref': 'SLIP/0423',
    'gains': [('BASIC', 'Salaire de base au prorata des jours présents', 380000)],
    'brut': 380000,
    'cotisations': [('RSS01', 'Pension vieillesse, invalidité, décès (CNPS)', 14930)],
    'total_cotisations': 14930,
    'retenues': [('RFS01', 'IRPP', 30120), ('RFS02', 'CAC', 3045), ('RFS05', 'Crédit foncier (CFC)', 2145)],
    'total_retenues': 35310,
    'net': 329760,
    'net_lettres': 'trois cent vingt-neuf mille sept cent soixante',
}
assert (BULLETIN_A4_ATTENTE['brut'] - BULLETIN_A4_ATTENTE['total_cotisations'] - BULLETIN_A4_ATTENTE['total_retenues']
        == BULLETIN_A4_ATTENTE['net'])

# Salaire de base du contrat de Kevin Owono (vidéo 05) : 290 000 ; un jour de congé sans solde en novembre
# (21 jours ouvrés, 168 h prévues) : salaire de base payé 290 000 × 160 / 168 = 276 190 (CP-19, à valider).
CONTRAT_0420 = 290000
ACOMPTE_0419 = 50000


def _bruit(ref, k):
    """Un écart déterministe (−48 à +48) : aucun taux ne se lit en divisant deux montants."""
    n = int(ref.split('/')[1])
    return (n * k) % 97 - 48


def detail(ref):
    """Les colonnes du livre de paie (vidéo 04), de l'état DIPE (03) et de l'écriture (09) d'un bulletin.

    Montants INVENTÉS, cohérents avec ``BULLETINS`` (brut − retenues = net) et, pour SLIP/0412, avec
    ``BULLETIN_A4``. RAV et TDL à 0 : leurs barèmes sont à confirmer, aucun seuil n'est montré (ECARTS.md).
    """
    b = bulletin(ref)
    brut, net = b['brut'], b['net']
    autres = ACOMPTE_0419 if ref == 'SLIP/0419' else 0
    jours = {'SLIP/0420': 20, 'SLIP/0423': 15}.get(ref, 21)
    a4 = {'SLIP/0412': BULLETIN_A4, 'SLIP/0423': BULLETIN_A4_ATTENTE}.get(ref)
    if a4:
        cnps = a4['cotisations'][0][2]
        irpp, cac, cfc = [v for _, _, v in a4['retenues']]
    else:
        cnps = round(brut * 0.0391) + _bruit(ref, 31) * 3
        cfc = round(brut * 0.0113) + _bruit(ref, 17)
        reste = brut - net - cnps - cfc - autres
        irpp = round((reste - _bruit(ref, 23)) / 1.1)
        cac = reste - irpp
    charges = round(brut * 0.1287) + _bruit(ref, 53) * 5
    d = {'jours': jours, 'base': brut, 'brut': brut, 'cnps': cnps, 'irpp': irpp, 'cac': cac, 'rav': 0, 'tdl': 0,
         'cfc': cfc, 'autres': autres, 'net': net, 'charges': charges, 'cout': brut + charges}
    assert brut - cnps - irpp - cac - cfc - autres == net, ref
    assert min(d.values()) >= 0, ref
    return d
