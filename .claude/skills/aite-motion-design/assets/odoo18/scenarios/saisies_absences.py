# -*- coding: utf-8 -*-
"""05 — Saisies du mois et absences.

Sources (rien d'inventé ; libellé → source dans BRIEF.md, vidéo 05) :
- paie/corrections.py:353-367 (TYPES_SAISIE) : « Acompte sur salaire » (AV01), « Rappel de prime d'ancienneté »
  (RAPANC), les huit éléments de départ (IE01 « Indemnité de licenciement » à IE08 « Indemnités de préavis ») ;
  paie/corrections.py:71 (BASIC « Salaire de base au prorata des jours présents »), :387 (AV01 « Acompte sur
  salaire », retenu en totalité sur le net) ;
- guide du gestionnaire de paie §3.1 (toute absence passe par Congés ; retenue au prorata réel, 1/21 sur un mois de
  21 jours ouvrés, CP-19), §3.5 (saisies sur le bulletin, onglet des autres entrées, une ligne par saisie,
  « Calculer la feuille » ; seuls ces types sont lus ; CP-33, CP-08, CP-10), §5.1 (onglet « Jours travaillés » :
  « Attendance », « Absence Injustifiée ») ;
- guide de recette R07 (congé sans solde : ligne « Absence Injustifiée » de 1 jour, 8 h ; « Attendance » 20 jours,
  160 h ; BASIC × 160 / 168) et R20.
Libellés standard d'Odoo non attestés (nom de l'onglet des autres entrées, colonnes, « Ajouter une ligne ») :
ECARTS.md. Données fictives : demo.py.
"""

import demo
from demo import montant as m
from ecrans import (bouton, champ, entree, etats, fenetre, menu_deroulant, tableau, vue_fiche)
from moteur import anneau, cacher, choisir, classe, clic, curseur, montrer, pause, saisir, survol, texte, vue

ONGLETS = ['Jours travaillés', 'Autres entrées', 'Calcul du salaire']
TYPES = [('t-av01', 'Acompte sur salaire'), ('t-rapanc', "Rappel de prime d'ancienneté"),
         ('t-ie01', 'Indemnité de licenciement'), ('t-ie02', 'Indemnité de fin de carrière'),
         ('t-ie03', 'Indemnité de rupture du contrat de travail'), ('t-ie04', 'Indemnité de décès'),
         ('t-ie05', 'Indemnité départ en retraite'), ('t-ie06', 'Prime de bonne séparation'),
         ('t-ie07', 'Prime de reconversion'), ('t-ie08', 'Indemnités de préavis')]
JT = [('Type', '1fr'), ('Jours', '160px', 'num'), ('Heures', '160px', 'num')]
CALC = [('Code', '160px'), ('Nom', '1fr'), ('Total', '200px', 'num')]


def pans(prefixe, jours, autres, calcul, actif):
    """Les trois onglets du bulletin, superposés : seul ``actif`` est visible."""
    html = ''
    for i, contenu in enumerate((jours, autres, calcul)):
        html += '<div class="pan masque" id="%s-pan-%d">%s</div>' % (prefixe, i, contenu)
    return '<div class="pans">%s</div>' % html


def onglet(prefixe, de, a):
    return [clic('#%s-onglet-%d' % (prefixe, a), d=0.6), classe('#%s-onglet-%d' % (prefixe, de), retirer=['actif']),
            classe('#%s-onglet-%d' % (prefixe, a), ajouter=['actif'], avec=True),
            cacher('#%s-pan-%d' % (prefixe, de), d=0.15, avec=True), montrer('#%s-pan-%d' % (prefixe, a), y=6, d=0.3)]


# -- Bulletin de Joëlle Abessolo (SLIP/0419) : l'acompte de 50 000
B = demo.bulletin('SLIP/0419')
NET_AVANT = B['net'] + demo.ACOMPTE_0419
MENU_TYPES = menu_deroulant('f1-types', [(i, l, None) for i, l in TYPES], gauche=90, haut=345,
                            largeur=560).replace('class="o-menu masque"', 'class="o-menu compact masque"')
AUTRES = tableau('f1-autres', [('Type', '1fr'), ('Montant', '220px', 'num')], [
    {'id': 'f1-ligne', 'classe': 'masque', 'cellules': [(entree('f1-type', 'Type', classe='entree ecell'),),
                                                         (entree('f1-montant', '', classe='entree ecell'),)]},
    {'id': 'f1-ajout', 'cellules': [('<span class="ajout">Ajouter une ligne</span>',), '']}])
CALCUL_1 = tableau('f1-calcul', CALC, [
    {'cellules': ['BASIC', 'Salaire de base au prorata des jours présents', m(B['brut'])]},
    {'id': 'f1-av01', 'cellules': ['AV01', 'Acompte sur salaire', (('<span class="num neg">−%s</span>'
                                                                     % m(demo.ACOMPTE_0419)),)]}])
JOURS_1 = tableau('f1-jours', JT, [{'cellules': ['Attendance', '21', '168']}])
FICHE_1 = vue_fiche(
    'v-f1', ['Fiches de paie', 'SLIP/0419'], B['nom'],
    [champ('Référence', 'SLIP/0419'), champ('Période', '%s → %s' % demo.PERIODE),
     champ('Structure', 'CSI SARL'), champ('Salaire net', m(NET_AVANT) + ' FCFA', identifiant='f1-net')],
    boutons=bouton('f1-calculer', 'Calculer la feuille', 'primaire'),
    barre_etats=etats(['Brouillon', 'En attente', 'Fait', 'Payé'], 'En attente'), onglets=ONGLETS,
    suite=pans('v-f1', JOURS_1, AUTRES, CALCUL_1, 0), initiale=True)

# -- Bulletin de Kevin Owono (SLIP/0420) : un jour de congé sans solde (R07)
B2 = demo.bulletin('SLIP/0420')
JOURS_2 = tableau('f2-jours', JT, [{'cellules': ['Attendance', '20', '160']},
                                   {'id': 'f2-abs', 'cellules': ['Absence Injustifiée', '1', '8']}])
CALCUL_2 = tableau('f2-calcul', CALC, [
    {'id': 'f2-basic', 'cellules': ['BASIC', 'Salaire de base au prorata des jours présents', m(B2['brut'])]}])
FICHE_2 = vue_fiche(
    'v-f2', ['Fiches de paie', 'SLIP/0420'], B2['nom'],
    [champ('Référence', 'SLIP/0420'), champ('Période', '%s → %s' % demo.PERIODE),
     champ('Structure', 'CSI SARL'), champ('Salaire net', m(B2['net']) + ' FCFA')],
    boutons=bouton('f2-calculer', 'Calculer la feuille', 'primaire'),
    barre_etats=etats(['Brouillon', 'En attente', 'Fait', 'Payé'], 'En attente'), onglets=ONGLETS,
    suite=pans('v-f2', JOURS_2, '', CALCUL_2, 0))

ECRAN = fenetre('Paie', ['Tableau de bord', 'Fiches de paie', 'Entrées de travail', 'Rapports', 'Configuration'],
                [FICHE_1, FICHE_2], demo.SOCIETE, 'M', calques=MENU_TYPES)

SCENARIO = {
    'slug': '05-saisies-absences',
    'profil': 'saisies_absences',
    'titre': 'Saisies du mois et absences',
    'kicker': 'Guide vidéo · Paie',
    'mission': "Ajouter au bulletin l'acompte, le rappel ou les éléments de départ du mois ; retenir une absence.",
    'guide': 'Guide du gestionnaire de paie, § 3.1 et § 3.5',
    'cartes': [
        ('Une ligne par saisie', 'Sur le bulletin, après la création du lot ; deux acomptes font deux lignes.'),
        ('Des types prévus', 'Seuls les types de la paie CSI SARL sont lus : un autre type est sans effet.'),
        ('Les absences', 'Par l\'application Congés, jamais par une correction du salaire.'),
    ],
    'poste': [
        ('À quoi elle sert', 'Reporter sur le bulletin les montants du mois et les absences validées'),
        ("Qui s'en sert", 'Le gestionnaire de paie'),
        ("Ce qu'il faut avant", 'Le lot créé ; les justificatifs ; les congés du mois validés'),
        ('Ce qui en sort', 'Un bulletin recalculé : acompte retenu, salaire de base au prorata'),
    ],
    'circuit': {
        'actifs': ['paie'], 'lies': ['presences', 'bulletin'],
        'note': 'Les <b>saisies du mois</b> et les <b>absences validées</b> entrent dans le bulletin. '
                'Toute modification se termine par <b>« Calculer la feuille »</b>.',
    },
    'connexion': {'courriel': demo.GESTIONNAIRE_COURRIEL},
    'ecran': ECRAN,
    'vues_initiales': {'odoo': 'v-f1'},
    'etapes': [
        {'titre': "Saisir l'acompte du mois",
         'texte': 'Onglet des autres entrées : une ligne, type « Acompte sur salaire », le montant versé.',
         'voix': "Ouvrez le bulletin, puis l'onglet des autres entrées. Ajoutez une ligne, choisissez le type "
                 "acompte sur salaire, et indiquez le montant versé dans le mois.",
         'gestes': [montrer('#v-f1-pan-0', y=0, d=0.01), *onglet('v-f1', 0, 1), pause(0.2), clic('#f1-ajout .ajout', fx=0.3),
                    montrer('#f1-ligne', y=6, d=0.3), clic('#f1-type', fx=0.3),
                    montrer('#f1-types', y=-8, d=0.25), survol('#t-av01', decale=0.3), clic('#t-av01', fx=0.3),
                    cacher('#f1-types', d=0.2), choisir('f1-type', 'Acompte sur salaire'),
                    clic('#f1-montant', fx=0.5), saisir('f1-montant', m(demo.ACOMPTE_0419)), pause(0.3)]},
        {'titre': 'Calculer la feuille',
         'texte': "« Calculer la feuille » : l'acompte est retenu en totalité sur le net (CP-33).",
         'voix': "Cliquez sur Calculer la feuille. L'acompte apparaît dans le calcul du salaire : il est retenu en "
                 "totalité sur le net. Le brut et les cotisations ne changent pas.",
         'gestes': [clic('#f1-calculer'), texte('#f1-net', m(B['net']) + ' FCFA', decale=0.3),
                    anneau('#f1-net', d=1.4), *onglet('v-f1', 1, 2), anneau('#f1-av01', d=2.0), pause(0.4)]},
        {'titre': 'Rappel et éléments de départ',
         'texte': "« Rappel de prime d'ancienneté » ; huit éléments de départ, sur le bulletin de départ seulement.",
         'voix': "Les autres types prévus : le rappel de prime d'ancienneté, calculé hors Odoo. Et huit éléments de "
                 "départ, saisis seulement sur le bulletin de départ, pour des montants calculés hors Odoo. "
                 "Un autre type n'a aucun effet.",
         'gestes': [*onglet('v-f1', 2, 1), clic('#f1-ajout .ajout', fx=0.3, decale=0.1),
                    montrer('#f1-types', y=-8, d=0.25, decale=0.2), anneau('#t-rapanc', d=1.8),
                    anneau('#t-ie04', d=2.6), pause(0.6), cacher('#f1-types', d=0.2)]},
        {'titre': 'Une absence du mois',
         'texte': '« Jours travaillés » : « Absence Injustifiée » ; salaire de base au prorata réel des heures (CP-19).',
         'voix': "Une absence passe par l'application Congés. Un jour de congé sans solde donne une ligne absence "
                 "injustifiée, de huit heures. Le salaire de base est réduit au prorata réel des heures : un jour "
                 "sur vingt et un. C'est une règle provisoire, à valider.",
         'gestes': [montrer('#v-f2-pan-0', y=0, d=0.01), vue('v-f2', decale=0.2), pause(0.3), anneau('#v-f2-onglet-0', d=1.0), anneau('#f2-abs', d=2.4),
                    *onglet('v-f2', 0, 2), anneau('#f2-basic', d=2.4)]},
    ],
    'retenir': {
        'regle': 'Ne corrigez jamais un montant sur le bulletin : corrigez la source, puis « Calculer la feuille ».',
        'sous': 'Règles provisoires, à valider par CSI SARL (choix CP-19, CP-33, CP-55).',
        'puces': [
            'Une saisie par ligne, avec son justificatif : reçu d\'acompte, calcul du rappel ou de l\'indemnité.',
            'Seuls les types de la paie CSI SARL sont lus ; un autre type n\'a aucun effet.',
            'Une absence se saisit dans Congés ; le bulletin la reprend après « Calculer la feuille ».',
        ],
    },
    'voix': {
        'ouverture': "Saisies du mois et absences : l'acompte, le rappel ou les éléments de départ, et les absences, "
                     "dans le bulletin du mois.",
        'poste': "Le gestionnaire de paie les reporte sur le bulletin, après la création du lot, justificatifs à "
                 "l'appui.",
        'circuit': "Les saisies du mois et les absences validées entrent dans le bulletin. Toute modification se "
                   "termine par Calculer la feuille.",
        'connexion': 'Connectez-vous à Odoo avec votre adresse imèl et votre mot de passe.',
        'retenir': "Retenez-le : on ne corrige jamais un montant à la main. On corrige la source, puis on recalcule "
                   "le bulletin.",
        'fin': 'Le détail : guide du gestionnaire de paie, sections trois point un et trois point cinq.',
    },
    'vignette': {'etape': 2, 'apres': 4.0},
}
