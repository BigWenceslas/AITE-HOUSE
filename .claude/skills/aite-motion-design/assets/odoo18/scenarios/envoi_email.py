# -*- coding: utf-8 -*-
"""02 — Envoyer les bulletins par e-mail (vidéo pilote de la série).

Sources (rien d'inventé ; le détail, fichier:ligne, est dans BRIEF.md) :
- paie/envoi/bulletin_email.py : noms des deux actions (ACTIONS), du modèle
  d'e-mail (NOM_MODELE), objet (SUJET), expéditeur, destinataire (adresse
  personnelle avec l'accord du salarié), corps de l'e-mail (CORPS), champ
  « Bulletin mis en file d'envoi le », case « Accepte le bulletin par e-mail »,
  règles (docstring) et textes exacts du bilan et des notes (code_action) ;
- paie/appliquer_bulletin.py : nom du rapport « Bulletin de paie CSI SARL » et
  nom du PDF joint (PRINT_REPORT_NAME : « Bulletin de paie SLIP/… - 11-2026 ») ;
- docs/GUIDE_RECETTE_CISEST2.md, R21 : « Paie > Fiches de paie », le menu
  d'actions, le bilan attendu, la pièce jointe d'environ 100 Ko ; R05, R24 :
  états « En attente », « Fait » (à constater) ;
- livrables/formation/Guide-gestionnaire-paie_2026-11-29_CSI-SARL.html, §7.2 :
  « menu Actions (roue dentée) », lot ouvert puis menu Actions, trace, droit de
  gérer les fiches des salariés ; §4 : « Paie > Fiches de paie > Lots », nom de lot.
Les libellés standard d'Odoo non attestés par ces sources sont listés dans ECARTS.md.

Les données (salariés, ids, montants, adresses) sont fictives : demo.py.
Le bilan suppose la règle de production (bulletins validés ou payés) ; sur la
copie de test, les bulletins « En attente » partent aussi (R21, --etats).
"""

import demo
from demo import montant as m
from ecrans import (apercu_pdf, bulletin_a4, cell_puce, champ, e, etats, fenetre, lien, menu_deroulant, message,
                    messagerie, num, toast, vue_fiche, vue_liste)
from moteur import (anneau, cacher, clic, cocher_ligne, curseur, defiler, montrer, pause, surligner, survol, texte,
                    vue)

BULLETINS = ['SLIP/0412', 'SLIP/0413', 'SLIP/0414', 'SLIP/0415', 'SLIP/0416', 'SLIP/0418', 'SLIP/0423']
COCHES = ['SLIP/0412', 'SLIP/0413', 'SLIP/0414', 'SLIP/0418', 'SLIP/0423']


def ident(ref):
    return 'b-' + ref.split('/')[1]


def ligne_bulletin(ref):
    b = demo.bulletin(ref)
    lib, genre = demo.ETATS[b['etat']]
    return {'id': ident(ref), 'cellules': [lien(ref), b['nom'], b['lot'] or '', num(m(b['brut'])), num(m(b['net'])),
                                           cell_puce(lib, genre, ident(ref) + '-etat')]}


# -- Paie > Fiches de paie : la liste, sa barre de sélection et le menu Actions
MENU_BULLETINS = menu_deroulant('v-liste-menu', [
    ('m-annuler', 'Annuler', None), ('m-supprimer', 'Supprimer', None), None,
    ('m-envoi', 'CSI SIRH : envoyer le bulletin par e-mail', 'enveloppe'),
    ('m-c04', 'CSI SIRH : produire le DIPE C04 (bulletins)', None),
    ('m-c06', 'CSI SIRH : produire le DIPE C06 (bulletins)', None)], gauche=713, haut=84, largeur=640)

LISTE = vue_liste(
    'v-liste', ['Fiches de paie'],
    [('Référence', '170px'), ('Salarié', '1fr'), ('Lot', '320px'), ('Salaire brut', '180px', 'num'),
     ('Salaire net', '180px', 'num'), ('État', '170px')],
    [ligne_bulletin(r) for r in BULLETINS], pager='1-7 / 7', initiale=True, menus=MENU_BULLETINS)

# -- La fiche du bulletin envoyé : la note dans l'historique (texte exact de code_action)
NOTE_ENVOI = ("Bulletin mis en file d'envoi à l'adresse e-mail personnelle du salarié, avec son accord "
              "(modèle « CSI SIRH : bulletin de paie par e-mail »).")
B1 = demo.bulletin('SLIP/0412')
FICHE = vue_fiche(
    'v-fiche', ['Fiches de paie', 'SLIP/0412'], B1['nom'],
    [champ('Référence', 'SLIP/0412'), champ('Période', '%s → %s' % demo.PERIODE),
     champ('Lot', demo.LOT, lien_=True), champ('Structure', 'CSI SARL'),
     champ('Société', demo.SOCIETE), champ('Salaire net', m(B1['net']) + ' FCFA')],
    barre_etats=etats(['Brouillon', 'En attente', 'Fait', 'Payé'], 'Fait'),
    onglets=['Jours travaillés', 'Calcul du salaire'],
    chatter='<div class="jour">30/11/2026</div>' + message('msg-envoi', demo.GESTIONNAIRE, 'M', '10:42', NOTE_ENVOI))

# -- Paie > Fiches de paie > Lots : la liste, d'où l'on ouvre le lot du mois
LOTS = vue_liste(
    'v-lots', ['Lots'], [('Nom', '1fr'), ('Période', '420px'), ('Société', '260px'), ('État', '170px')],
    [{'id': 'lot-1', 'cellules': [lien(demo.LOT), '01/11/2026 → 30/11/2026', demo.SOCIETE, cell_puce('Fait', 'fait')]},
     {'id': 'lot-2', 'cellules': [lien(demo.LOTS_PRECEDENTS[0]), '01/10/2026 → 31/10/2026', demo.SOCIETE,
                                  cell_puce('Fait', 'fait')]},
     {'id': 'lot-3', 'cellules': [lien(demo.LOTS_PRECEDENTS[1]), '01/09/2026 → 30/09/2026', demo.SOCIETE,
                                  cell_puce('Fait', 'fait')]}],
    pager='1-3 / 3')

# -- La fiche du lot, ouverte depuis la liste (guide §7.2, étape 2 : « ouvrez le lot, puis menu Actions » ;
# recette R21, étape 5) : le menu Actions est la roue dentée du fil d'Ariane
MENU_LOT = menu_deroulant('v-lot-menu', [
    ('f-supprimer', 'Supprimer', None), None,
    ('f-c04', 'CSI SIRH : produire le DIPE C04 (lots)', None),
    ('f-envoi', 'CSI SIRH : envoyer les bulletins du lot par e-mail', 'enveloppe')], gauche=535, haut=84, largeur=700)
FICHE_LOT = vue_fiche(
    'v-lot', ['Lots', demo.LOT], demo.LOT,
    [champ('Période', '%s → %s' % demo.PERIODE), champ('Société', demo.SOCIETE)], menus=MENU_LOT)

# -- Les deux bilans : texte exact du code (bulletin_email.code_action), morceaux désignés par un id
TITRE = 'Envoi des bulletins par e-mail'
# le salarié sans adresse personnelle est cité par son id (demo.py), comme le fait le code
SANS_ADRESSE = [i for i, sal in sorted(demo.SALARIES.items()) if not sal[4]]
PAPIER = '1 à remettre sur papier (sans adresse e-mail personnelle : salarié(s) %s).' % ', '.join(map(str, SANS_ADRESSE))
# « E-mails. » ne se coupe pas au trait d'union (le texte reste celui du code)
DEPART = e('Départ réel : Paramètres > Technique > ') + '<span class="insecable">E-mails.</span>'
BILAN_1 = ("3 bulletin(s) mis en file d'envoi. <span class=\"seg\" id=\"t1-papier\">%s</span> "
           "<span class=\"seg\" id=\"t1-etat\">%s</span> %s"
           % (e(PAPIER), e('1 non envoyé(s) car ni validé ni payé.'), DEPART))
BILAN_2 = ("7 bulletin(s) mis en file d'envoi. <span class=\"seg\" id=\"t2-deja\">%s</span> "
           "<span class=\"seg\" id=\"t2-papier\">%s</span> %s"
           % (e("3 déjà envoyé(s), non renvoyé(s) : utiliser l'envoi depuis le bulletin pour renvoyer."),
              e(PAPIER), DEPART))

# -- L'e-mail reçu par le salarié : objet, expéditeur, destinataire et corps du modèle
CORPS = ('<p>Bonjour %s,</p><p>Veuillez trouver ci-joint votre bulletin de paie de la période du %s au %s.</p>'
         '<p>Ce document est personnel et confidentiel. Conservez-le sans limitation de durée : il vous permet de '
         'faire valoir vos droits.</p><p>Pour toute question sur votre bulletin, adressez-vous au service des '
         'ressources humaines.</p><p>Cordialement,<br>Le service des ressources humaines<br>%s</p>'
         % (e(B1['nom']), demo.PERIODE[0], demo.PERIODE[1], e(demo.SOCIETE)))
PDF_NOM = 'Bulletin de paie SLIP/0412 - 11-2026.pdf'
MAIL = messagerie('mail', 'Boîte de réception', 'Votre bulletin de paie %s — %s' % (demo.MOIS, demo.SOCIETE),
                  demo.SOCIETE, demo.SOCIETE_COURRIEL, B1['adresse'], CORPS, [('pj-1', PDF_NOM, '102 Ko')])
PDF = apercu_pdf('pdf', PDF_NOM, bulletin_a4(demo.SOCIETE, B1, demo.BULLETIN_A4, demo.PERIODE))

ECRAN = fenetre('Paie', ['Tableau de bord', 'Fiches de paie', 'Entrées de travail', 'Rapports', 'Configuration'],
                [LISTE, FICHE, LOTS, FICHE_LOT], demo.SOCIETE, 'M',
                calques=toast('t1', TITRE, BILAN_1) + toast('t2', TITRE, BILAN_2) + MAIL + PDF)


def cocher_bulletins():
    gestes = []
    for n, ref in enumerate(COCHES, 1):
        gestes += cocher_ligne(ident(ref), d=0.5 if n == 1 else 0.32)
        if n == 1:
            gestes.append(montrer('#v-liste-sel', y=0, d=0.3, avec=True, decale=0.45))
        else:
            gestes.append(texte('#v-liste-nb', '%d sélectionnés' % n, avec=True, decale=0.42))
    return gestes


SCENARIO = {
    'slug': '02-envoi-email',
    'profil': 'envoi_email',
    'titre': 'Envoyer les bulletins par e-mail',
    'kicker': 'Guide vidéo · Paie',
    'mission': 'Remettre à chaque salarié son bulletin PDF, à son adresse personnelle, avec son accord.',
    'guide': 'Guide du gestionnaire de paie, § 7.2',
    'cartes': [
        ('Validés ou payés', 'Un bulletin validé ou payé part ; un bulletin non validé reste provisoire.'),
        ("Avec l'accord", 'Case « Accepte le bulletin par e-mail » cochée et adresse e-mail personnelle renseignée.'),
        ('Une trace', "Une note dans l'historique du bulletin et la date de mise en file d'envoi."),
    ],
    'poste': [
        ('À quoi elle sert', 'Envoyer le PDF « Bulletin de paie CSI SARL » à chaque salarié'),
        ("Qui s'en sert", 'Le gestionnaire de paie, avec le droit de gérer les fiches des salariés'),
        ("Ce qu'il faut avant", "Des bulletins validés ; l'accord et l'adresse personnelle sur la fiche"),
        ('Ce qui en sort', 'Un e-mail par salarié, PDF joint ; la liste des bulletins à remettre sur papier'),
    ],
    'circuit': {
        'actifs': ['email'], 'lies': ['bulletin'],
        'note': 'Validé, le PDF du <b>bulletin</b> peut partir par e-mail, <b>sur action du gestionnaire</b> : '
                'à l\'adresse personnelle, avec l\'accord du salarié. Les autres le reçoivent <b>sur papier</b>.',
    },
    'connexion': {'courriel': demo.GESTIONNAIRE_COURRIEL,
                  'droits': ('Le droit sur les fiches des salariés',
                             "Sans lui, ni la case d'accord ni l'adresse personnelle ne sont lisibles.")},
    'ecran': ECRAN,
    'vues_initiales': {'odoo': 'v-liste'},
    'etapes': [
        {'titre': 'Cocher les bulletins',
         'texte': 'Paie > Fiches de paie : cochez les bulletins à envoyer.',
         'voix': 'Dans Paie, Fiches de paie, cochez les bulletins à envoyer. Ici, quatre bulletins validés, '
                 'et un bulletin encore en attente.',
         'gestes': [anneau('#v-liste-cp .o-fil', d=1.0), *cocher_bulletins(), pause(0.2),
                    anneau('#b-0423-etat', d=1.3)]},
        {'titre': "Lancer l'envoi, lire le bilan",
         'texte': 'Actions > « CSI SIRH : envoyer le bulletin par e-mail ». La notification fait le bilan.',
         'voix': "Ouvrez Actions, puis l'envoi du bulletin par imèl. Le bilan : trois bulletins mis en file "
                 "d'envoi. Le salarié neuf cent sept n'a pas d'adresse personnelle : son bulletin se remet sur papier. "
                 "Le bulletin en attente n'est pas envoyé.",
         'gestes': [clic('#v-liste-actions', fx=0.55), montrer('#v-liste-menu', y=-8, d=0.25, decale=0.05),
                    survol('#m-envoi', decale=0.35), clic('#m-envoi', fx=0.35), cacher('#v-liste-menu', d=0.2),
                    montrer('#t1', y=0, d=0.4, decale=0.3), pause(1.6), *surligner('#t1-papier', d=3.4),
                    *surligner('#t1-etat', d=2.8), pause(0.4), clic('#t1-x'), cacher('#t1', d=0.25)]},
        {'titre': "L'e-mail du salarié",
         'texte': 'À son adresse personnelle, le bulletin PDF en pièce jointe.',
         'voix': "Chaque salarié reçoit l'imèl à son adresse personnelle, avec son bulletin en P D F joint : "
                 "du salaire de base jusqu'au net à payer.",
         'gestes': [montrer('#mail', y=0, d=0.45), pause(0.2), anneau('#mail-objet', d=1.0), anneau('#mail-a', d=1.1),
                    anneau('#pj-1', d=0.9),
                    clic('#pj-1', fx=0.3), montrer('#pdf', y=0, d=0.4), pause(0.4),
                    defiler('#pdf-defil', -330, d=1.0), anneau('#a4-net', d=1.4)]},
        {'titre': 'La trace sur le bulletin',
         'texte': "Une note dans l'historique, sans l'adresse ; l'e-mail n'est pas gardé dans Odoo après son envoi.",
         'voix': "Sur le bulletin, une note de l'historique garde la trace de l'envoi, sans l'adresse. "
                 "L'imèl, lui, n'est pas gardé dans Odoo après son envoi.",
         'gestes': [cacher('#pdf', d=0.3), cacher('#mail', d=0.3, avec=True), vue('v-fiche', decale=0.1),
                    curseur('#msg-envoi', fx=0.12, fy=1.6, d=0.8), anneau('#msg-envoi', d=2.6), pause(0.8)]},
        {'titre': 'Envoyer tout un lot',
         'texte': 'Lots : ouvrez le lot, puis Actions > « CSI SIRH : envoyer les bulletins du lot par e-mail ».',
         'voix': "Pour tout un lot, ouvrez le lot du mois, puis lancez l'envoi des bulletins du lot. "
                 "Les déjà envoyés sont sautés : sept sont mis en file d'envoi, trois sont signalés, "
                 "et le salarié neuf cent sept reste sur papier.",
         'gestes': [vue('v-lots'), pause(0.1), clic('#lot-1', fx=0.12), vue('v-lot'), pause(0.1),
                    clic('#v-lot-engrenage', decale=0.1), montrer('#v-lot-menu', y=-8, d=0.25, decale=0.05),
                    survol('#f-envoi', decale=0.35), clic('#f-envoi', fx=0.35), cacher('#v-lot-menu', d=0.2),
                    montrer('#t2', y=0, d=0.4, decale=0.3), pause(0.6), *surligner('#t2-deja', d=2.3),
                    *surligner('#t2-papier', d=1.8), pause(0.3)]},
    ],
    'retenir': {
        'regle': "Seuls les bulletins validés ou payés partent, et seulement avec l'accord du salarié.",
        'sous': 'Règle provisoire, à valider par CSI SARL (choix CP-46).',
        'puces': [
            "À l'adresse e-mail personnelle, jamais à l'adresse professionnelle.",
            'Sans accord ou sans adresse personnelle : bulletin à remettre sur papier, salarié cité par son numéro.',
            "Une note dans l'historique et la date d'envoi gardent la trace ; un lot saute les bulletins déjà envoyés.",
        ],
    },
    'voix': {
        'ouverture': "Envoyer les bulletins par imèl : chaque salarié reçoit son bulletin en P D F, "
                     "à son adresse personnelle, avec son accord.",
        'poste': "Le gestionnaire de paie envoie les bulletins validés ou payés, si la fiche du salarié porte "
                 "son accord et son adresse personnelle.",
        'circuit': "L'envoi vient après le bulletin : validé, il peut partir par imèl, sur action du gestionnaire. "
                   "Sinon, il se remet sur papier.",
        'connexion': 'Connectez-vous à Odoo avec votre adresse imèl et votre mot de passe.',
        'retenir': "Retenez-le : seuls les bulletins validés ou payés partent, à l'adresse personnelle, avec "
                   "l'accord du salarié. Sinon, c'est le papier.",
        'fin': "Le détail : guide du gestionnaire de paie, section sept point deux.",
    },
    'vignette': {'etape': 2, 'apres': 7.4},
}
