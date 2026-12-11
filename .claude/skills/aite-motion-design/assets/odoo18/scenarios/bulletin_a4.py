# -*- coding: utf-8 -*-
"""01 — Imprimer le bulletin de paie CSI SARL.

Sources (rien d'inventé ; libellé → source dans BRIEF.md, vidéo 01) :
- paie/bulletin/report_bulletin_csi.xml : textes imprimés (« BULLETIN DE PAIE », « TOTAL BRUT », « NET À PAYER »,
  « Arrêté le présent bulletin… », « EMPLOYEUR », « EMPLOYÉ(E) », « Bulletin non validé : document provisoire. »,
  « Jours payés : N sur M prévus (absences et jours hors contrat : X) — prorata au réel des heures (à valider). »,
  « à compléter » sur un bulletin non validé de la base de test) ;
- paie/appliquer_bulletin.py : nom du rapport « Bulletin de paie CSI SARL », nom du PDF
  « Bulletin de paie <numéro> - MM-AAAA » ;
- guide de recette R10 (contrôles 10.2, 10.3, 10.13, 10.14, 10.17 ; impression à 100 %) ;
- guide du gestionnaire de paie §5.1 et §7.1 (Imprimer > « Bulletin de paie CSI SARL », A4 à 100 %, cachet :
  Paramètres > Sociétés, champ Cachet ; sinon cachet à la main).
Libellés standard d'Odoo non attestés : ECARTS.md. Données fictives : demo.py.
"""

import demo
from demo import montant as m
from ecrans import apercu_pdf, bulletin_a4, cell_puce, fenetre, lien, menu_deroulant, num, vue_liste
from moteur import anneau, cacher, classe, clic, cocher_ligne, curseur, defiler, montrer, pause, survol, texte

BULLETINS = ['SLIP/0412', 'SLIP/0413', 'SLIP/0414', 'SLIP/0415', 'SLIP/0416', 'SLIP/0418', 'SLIP/0423']


def ident(ref):
    return 'b-' + ref.split('/')[1]


def ligne_bulletin(ref):
    b = demo.bulletin(ref)
    lib, genre = demo.ETATS[b['etat']]
    return {'id': ident(ref), 'cellules': [lien(ref), b['nom'], b['lot'] or '', num(m(b['brut'])), num(m(b['net'])),
                                           cell_puce(lib, genre)]}


# Le menu Imprimer de la liste : les rapports d'AITE relevés dans le dépôt (les rapports d'origine d'Odoo,
# toujours proposés selon R10 étape 4, ne sont pas reproduits : ECARTS.md)
MENU_IMPRIMER = menu_deroulant('v-liste-menu', [
    ('i-bulletin', 'Bulletin de paie CSI SARL', 'imprimer'),
    ('i-livre', 'Livre de paie CSI SARL', 'imprimer'),
    ('i-etat', 'CSI SIRH État DIPE (contrôle)', 'imprimer')], gauche=540, haut=84, largeur=600)

LISTE = vue_liste(
    'v-liste', ['Fiches de paie'],
    [('Référence', '170px'), ('Salarié', '1fr'), ('Lot', '320px'), ('Salaire brut', '180px', 'num'),
     ('Salaire net', '180px', 'num'), ('État', '170px')],
    [ligne_bulletin(r) for r in BULLETINS], pager='1-7 / 7', initiale=True, menus=MENU_IMPRIMER)

B1 = demo.bulletin('SLIP/0412')
B2 = demo.bulletin('SLIP/0423')
PDF_1 = 'Bulletin de paie SLIP/0412 - 11-2026.pdf'
PDF_2 = 'Bulletin de paie SLIP/0423 - 11-2026.pdf'
PDF1 = apercu_pdf('pdf', PDF_1, bulletin_a4(demo.SOCIETE, B1, demo.BULLETIN_A4, demo.PERIODE))
PDF2 = apercu_pdf('pdf2', PDF_2, bulletin_a4(
    demo.SOCIETE, B2, demo.BULLETIN_A4_ATTENTE, demo.PERIODE, prefixe='p2', matricule='à compléter',
    alerte='Bulletin non validé : document provisoire.',
    jours='Jours payés : 15 sur 21 prévus (absences et jours hors contrat : 6) — prorata au réel des heures '
          '(à valider).'))

ECRAN = fenetre('Paie', ['Tableau de bord', 'Fiches de paie', 'Entrées de travail', 'Rapports', 'Configuration'],
                [LISTE], demo.SOCIETE, 'M', calques=PDF1 + PDF2)


def imprimer():
    return [clic('#v-liste-imprimer', fx=0.5), montrer('#v-liste-menu', y=-8, d=0.25, decale=0.05),
            survol('#i-bulletin', decale=0.35), clic('#i-bulletin', fx=0.35), cacher('#v-liste-menu', d=0.2),
            classe('#i-bulletin', retirer=['survol'])]


SCENARIO = {
    'slug': '01-bulletin-a4',
    'profil': 'bulletin_a4',
    'titre': 'Imprimer le bulletin de paie CSI SARL',
    'kicker': 'Guide vidéo · Paie',
    'mission': 'Un bulletin en français, sur une page A4, à remettre au salarié ou à garder au dossier.',
    'guide': 'Guide du gestionnaire de paie, § 7.1',
    'cartes': [
        ('Une page A4', 'Imprimée à 100 %, sans « ajuster à la page » : le bulletin tient sur une page pleine.'),
        ('Des mentions de contrôle', '« à compléter » signale une donnée manquante sur la fiche du salarié.'),
        ('Provisoire ou non', 'Un bulletin non validé porte « Bulletin non validé : document provisoire. »'),
    ],
    'poste': [
        ('À quoi elle sert', 'Imprimer le rapport « Bulletin de paie CSI SARL » d\'un ou de plusieurs bulletins'),
        ("Qui s'en sert", 'Le gestionnaire de paie'),
        ("Ce qu'il faut avant", 'Des bulletins calculés ; la fiche du salarié complète'),
        ('Ce qui en sort', 'Un PDF « Bulletin de paie SLIP/… - 11-2026 », une page A4 par bulletin'),
    ],
    'circuit': {
        'actifs': ['bulletin'], 'lies': ['paie', 'email'],
        'note': 'Le <b>bulletin</b> imprime le calcul de la <b>paie</b> : gains, cotisations, retenues, net. '
                'Validé, il se remet <b>sur papier</b> ou part par e-mail.',
    },
    'connexion': {'courriel': demo.GESTIONNAIRE_COURRIEL},
    'ecran': ECRAN,
    'vues_initiales': {'odoo': 'v-liste'},
    'etapes': [
        {'titre': 'Imprimer le bulletin',
         'texte': 'Paie > Fiches de paie : cochez le bulletin, puis Imprimer > « Bulletin de paie CSI SARL ».',
         'voix': 'Dans Paie, Fiches de paie, cochez le bulletin, ou plusieurs. Ouvrez Imprimer, puis le bulletin de '
                 'paie de C S I. Le P D F porte le numéro du bulletin et le mois.',
         'gestes': [anneau('#v-liste-cp .o-fil', d=0.9), *cocher_ligne('b-0412', d=0.5),
                    montrer('#v-liste-sel', y=0, d=0.3, avec=True, decale=0.45), pause(0.3), *imprimer(),
                    montrer('#pdf', y=0, d=0.45, decale=0.2), pause(0.3), curseur('#pdf .pdf-barre', fx=0.2, d=0.6),
                    anneau('#pdf .pdf-barre', d=1.4)]},
        {'titre': 'Lire le bulletin',
         'texte': 'Gains, total brut, cotisations, retenues, puis le net à payer, en chiffres et en lettres.',
         'voix': "En haut, la société et le salarié. Puis les gains et le total brut, les cotisations, les retenues, "
                 "et le net à payer, en chiffres et en lettres.",
         'gestes': [anneau('#a4 .periode', d=1.0), anneau('#a4 table:nth-of-type(1)', d=1.4),
                    defiler('#pdf-defil', -250, d=0.9), anneau('#a4 table:nth-of-type(2)', d=1.8),
                    anneau('#a4-net', d=1.4), anneau('#a4 .lettres', d=1.2)]},
        {'titre': 'Les cases de signature',
         'texte': 'EMPLOYEUR reçoit le cachet de la société (Paramètres > Sociétés, champ Cachet) ; sinon, à la main.',
         'voix': "En bas, les cases employeur et employé. La case employeur reçoit le cachet de la société dès que "
                 "son image est enregistrée, dans Paramètres, Sociétés, champ Cachet. Sinon, apposez-le à la main.",
         'gestes': [defiler('#pdf-defil', -400, d=0.9), anneau('#a4-employeur', d=2.4), pause(0.4),
                    anneau('#a4 .note', d=1.6)]},
        {'titre': 'Un bulletin non validé',
         'texte': '« Bulletin non validé : document provisoire. », « à compléter » et les jours payés du mois.',
         'voix': "Un bulletin encore en attente s'imprime comme document provisoire. À compléter signale une donnée "
                 "manquante sur la fiche du salarié. Et les jours payés disent le prorata : ici, une entrée en cours "
                 "de mois. La donnée manquante se reprend de la fiche de collecte du salarié.",
         'gestes': [cacher('#pdf', d=0.3), pause(0.2), clic('#b-0412-case', d=0.5), classe('#b-0412', retirer=['coche']),
                    *cocher_ligne('b-0423', d=0.5), *imprimer(),
                    montrer('#pdf2', y=0, d=0.45, decale=0.2), pause(0.2), anneau('#p2-alerte', d=1.6),
                    anneau('#p2-matricule', d=1.4), defiler('#pdf2-defil', -330, d=0.9), anneau('#p2-jours', d=2.2)]},
    ],
    'retenir': {
        'regle': 'Imprimez en A4 à 100 % : le bulletin tient sur une seule page.',
        'sous': 'Un bulletin sur deux pages ou réduit : à signaler à AITE Consulting.',
        'puces': [
            '« à compléter » : une donnée manque sur la fiche du salarié ; complétez-la d\'après sa fiche de collecte.',
            '« Bulletin non validé : document provisoire. » : le bulletin peut encore changer.',
            'Le cachet de la société s\'imprime dans la case EMPLOYEUR dès que son image est enregistrée.',
        ],
    },
    'voix': {
        'ouverture': 'Imprimer le bulletin de paie de C S I : un bulletin en français, sur une page A quatre.',
        'poste': "Le gestionnaire de paie imprime le bulletin d'un salarié, ou de plusieurs, une fois calculés.",
        'circuit': "Le bulletin imprime le calcul de la paie. Validé, il se remet sur papier, ou part par imèl.",
        'connexion': 'Connectez-vous à Odoo avec votre adresse imèl et votre mot de passe.',
        'retenir': "Retenez-le : imprimez à cent pour cent, sans ajuster à la page. À compléter signale une donnée "
                   "manquante, et un bulletin non validé reste provisoire.",
        'fin': 'Le détail : guide du gestionnaire de paie, section sept point un.',
    },
    'vignette': {'etape': 2, 'apres': 5.0},
}
