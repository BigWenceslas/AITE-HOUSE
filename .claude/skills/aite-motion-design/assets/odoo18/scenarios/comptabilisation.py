# -*- coding: utf-8 -*-
"""09 — L'écriture de paie d'un bulletin validé.

Sources (rien d'inventé ; libellé → source dans BRIEF.md, vidéo 09) :
- paie/essai_comptabilisation.py (contrôles : journal de paie de la société, équilibre, net égal au solde du
  422000) ; paie/corrections.py (comptes C02b, C07a à C07j) ; docs/collecte/tableau_c07_comptable.md (comptes et
  libellés proposés : 661100 « Salaires et appointements », 422000 « Personnel, rémunérations dues », 431300,
  431100, 431200, 447100, 447200, 664100, 641300 ; tous à confirmer par le comptable) ;
- guide de recette R24 (bulletin « Fait », écriture en brouillon dans le journal « Paie », date du 30/11/2026, pas
  encore de numéro, équilibrée, aucune ligne ne désigne le salarié, une écriture par bulletin, ne pas comptabiliser
  sur la copie de test, piste d'audit) ;
- guide du gestionnaire de paie §6 (journal « Paie » pour CSI SARL, « Salaries » pour Pièces Auto & Accessoires) et
  §9 (comptes à confirmer, CP-36 ; net = solde du 422000, CP-37 ; une écriture comptabilisée se contre-passe).
Libellés standard d'Odoo non attestés (lien vers l'écriture, champs et bouton de l'écriture) : ECARTS.md.
Montants fictifs : demo.py (bulletin SLIP/0412 ; charges patronales réparties sans taux lisible).
"""

import demo
from demo import montant as m
from ecrans import bouton, champ, etats, fenetre, lien, tableau, vue_fiche
from moteur import anneau, clic, defiler, pause, vue

B = demo.bulletin('SLIP/0412')
A4 = demo.BULLETIN_A4
D = demo.detail('SLIP/0412')
# Charges patronales de SLIP/0412 (total demo.detail : 87 975), réparties sans taux lisible : CPS01, CPS02, CPS03,
# CPF01, CPF02.
CPS01, CPS02, CPS03, CPF01, CPF02 = 30140, 41260, 1715, 10620, 4240
assert CPS01 + CPS02 + CPS03 + CPF01 + CPF02 == D['charges']
RETENUES = D['cnps'] + D['irpp'] + D['cac'] + D['cfc']

LIGNES = [
    ('l-661100', '661100 Salaires et appointements', D['brut'], ''),
    ('l-664100', '664100 Charges sociales (personnel national)', CPS01 + CPS02 + CPS03, ''),
    ('l-641300', '641300 Taxes sur appointements et salaires', CPF01 + CPF02, ''),
    ('l-422d', '422000 Personnel, rémunérations dues', RETENUES, ''),
    ('l-422c', '422000 Personnel, rémunérations dues', '', D['brut']),
    ('l-431300', '431300 Caisse de retraite obligatoire', '', D['cnps'] + CPS01),
    ('l-431100', '431100 Prestations familiales', '', CPS02),
    ('l-431200', '431200 Accidents du travail', '', CPS03),
    ('l-447100', '447100 Impôt général sur le revenu', '', D['irpp'] + D['cac']),
    ('l-447200', '447200 Impôts et taxes sur salaires', '', D['cfc'] + CPF01 + CPF02),
]
TOTAL_D = sum(l[2] for l in LIGNES if l[2] != '')
TOTAL_C = sum(l[3] for l in LIGNES if l[3] != '')
assert TOTAL_D == TOTAL_C
assert D['brut'] - RETENUES == B['net']

ECRITURE_LIGNES = tableau('ec-lignes', [('Compte', '1fr'), ('Débit', '200px', 'num'), ('Crédit', '200px', 'num')], [
    {'id': i, 'cellules': [c, m(d) if d != '' else '', m(k) if k != '' else '']} for i, c, d, k in LIGNES],
    pied=['Total', m(TOTAL_D), m(TOTAL_C)], classe='serre')

FICHE_B = vue_fiche(
    'v-bulletin', ['Fiches de paie', 'SLIP/0412'], B['nom'],
    [champ('Référence', 'SLIP/0412'), champ('Période', '%s → %s' % demo.PERIODE), champ('Structure', 'CSI SARL'),
     champ('Société', demo.SOCIETE), champ('Salaire net', m(B['net']) + ' FCFA'),
     champ('Écriture comptable', 'Brouillon', identifiant='b-ecriture', lien_=True)],
    barre_etats=etats(['Brouillon', 'En attente', 'Fait', 'Payé'], 'Fait'),
    onglets=['Jours travaillés', 'Calcul du salaire'], initiale=True)

ECRITURE = vue_fiche(
    'v-ecriture', ['Fiches de paie', 'SLIP/0412', 'Brouillon'], 'Brouillon',
    [champ('Journal', 'Paie', identifiant='ec-journal'), champ('Date', '30/11/2026', identifiant='ec-date')],
    boutons=bouton('ec-comptabiliser', 'Comptabiliser', 'secondaire'),
    barre_etats=etats(['Brouillon', 'Comptabilisé'], 'Brouillon'), suite=ECRITURE_LIGNES)

ECRAN = fenetre('Paie', ['Tableau de bord', 'Fiches de paie', 'Entrées de travail', 'Rapports', 'Configuration'],
                [FICHE_B, ECRITURE], demo.SOCIETE, 'M')

SCENARIO = {
    'slug': '09-comptabilisation',
    'profil': 'comptabilisation',
    'titre': "L'écriture de paie d'un bulletin validé",
    'kicker': 'Guide vidéo · Comptabilité',
    'mission': 'Chaque bulletin validé produit son écriture de paie, en brouillon, pour le comptable.',
    'guide': 'Guide du gestionnaire de paie, § 9',
    'cartes': [
        ('En brouillon', 'Dans le journal « Paie » de CSI SARL ; elle reçoit son numéro à la comptabilisation.'),
        ('Équilibrée', 'Débits égaux aux crédits ; le net à payer est le solde du compte 422000.'),
        ('Jamais supprimée', 'Une écriture comptabilisée ne se supprime pas : elle se contre-passe.'),
    ],
    'poste': [
        ('À quoi elle sert', 'Transmettre la paie validée à la comptabilité, bulletin par bulletin'),
        ("Qui s'en sert", 'Le comptable, qui comptabilise et paie les nets'),
        ("Ce qu'il faut avant", 'Un lot validé ; les comptes de paie visés par le comptable'),
        ('Ce qui en sort', 'Une écriture par bulletin, dans le journal de paie de la société'),
    ],
    'circuit': {
        'actifs': ['compta'], 'lies': ['bulletin', 'livre'],
        'note': 'À la validation, chaque <b>bulletin</b> crée son <b>écriture de paie</b> en brouillon. Les '
                'comptes sont <b>à confirmer</b> par votre comptable (CP-36).',
    },
    'connexion': {'courriel': demo.GESTIONNAIRE_COURRIEL},
    'ecran': ECRAN,
    'vues_initiales': {'odoo': 'v-bulletin'},
    'etapes': [
        {'titre': 'Un bulletin validé',
         'texte': 'Le bulletin « Fait » porte son écriture comptable, en brouillon.',
         'voix': "À la validation du lot, Odoo valide chaque bulletin et crée son écriture de paie, en brouillon. "
                 "Ouvrez le bulletin, puis son écriture.",
         'gestes': [anneau('#v-bulletin-bande .o-etats', d=1.4), anneau('#b-ecriture', d=1.4),
                    clic('#b-ecriture', fx=0.3), vue('v-ecriture'), pause(0.4)]},
        {'titre': "L'écriture en brouillon",
         'texte': 'Journal « Paie », date du 30/11/2026 ; pas encore de numéro : il vient à la comptabilisation.',
         'voix': "L'écriture est dans le journal Paie de C S I, à la date de fin de période. En brouillon, elle "
                 "n'a pas encore de numéro : elle le reçoit à la comptabilisation.",
         'gestes': [anneau('#ec-journal', d=1.4), anneau('#ec-date', d=1.2), anneau('#v-ecriture-bande .o-etats', d=1.4),
                    anneau('#v-ecriture-feuille .titre', d=1.2), pause(0.4)]},
        {'titre': 'Les lignes, à confirmer',
         'texte': 'Charges au débit, organismes au crédit ; le net à payer est le solde du 422000.',
         'voix': "Le salaire et les charges patronales au débit, les organismes sociaux et l'État au crédit. "
                 "Le net à payer est le solde du compte quatre cent vingt-deux mille. Ces comptes sont à confirmer "
                 "par votre comptable.",
         'gestes': [anneau('#l-661100', d=1.2), anneau('#l-664100', d=1.2), anneau('#l-431300', d=1.2),
                    defiler('#v-ecriture-feuille', -150, d=0.8), anneau('#l-447100', d=1.2), anneau('#l-422c', d=1.2), anneau('#l-422d', d=1.2),
                    anneau('#ec-lignes .tp', d=1.4)]},
        {'titre': 'Comptabiliser, sans jamais supprimer',
         'texte': 'Le comptable comptabilise ; une écriture comptabilisée se contre-passe, jamais supprimée.',
         'voix': "C'est votre comptable qui comptabilise l'écriture et paie les nets. Une écriture comptabilisée "
                 "ne se supprime jamais : une erreur se contre-passe.",
         'gestes': [anneau('#ec-comptabiliser', d=2.2), pause(0.6), anneau('#v-ecriture-bande .o-etats', d=1.6),
                    pause(0.6)]},
    ],
    'retenir': {
        'regle': 'Une écriture par bulletin validé ; une écriture comptabilisée ne se supprime jamais.',
        'sous': 'Comptes de paie et paiement du net : choix provisoires CP-36 et CP-37, à confirmer par le comptable.',
        'puces': [
            'Journal « Paie » pour CSI SARL, « Salaries » pour Pièces Auto & Accessoires.',
            'Aucune ligne ne désigne le salarié : le paiement et le lettrage du net sont à décider avec le comptable.',
            'Remettez au comptable le livre de paie définitif et l\'état DIPE de contrôle.',
        ],
    },
    'voix': {
        'ouverture': "L'écriture de paie d'un bulletin validé : chaque bulletin validé produit son écriture, pour "
                     "le comptable.",
        'poste': "Le comptable la comptabilise et paie les nets, une fois les comptes de paie visés.",
        'circuit': "À la validation, chaque bulletin crée son écriture de paie en brouillon. Les comptes sont à "
                   "confirmer par votre comptable.",
        'connexion': 'Connectez-vous à Odoo avec votre adresse imèl et votre mot de passe.',
        'retenir': "Retenez-le : une écriture par bulletin validé, et une écriture comptabilisée ne se supprime "
                   "jamais. Elle se contre-passe.",
        'fin': 'Le détail : guide du gestionnaire de paie, section neuf.',
    },
    'vignette': {'etape': 3, 'apres': 6.0},
}
