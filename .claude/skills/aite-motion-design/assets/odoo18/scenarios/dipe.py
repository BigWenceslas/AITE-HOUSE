# -*- coding: utf-8 -*-
"""03 — Produire la DIPE de contrôle.

Sources (rien d'inventé ; libellé → source dans BRIEF.md, vidéo 03) :
- paie/appliquer_dipe.py:128-144 : noms des actions (« CSI SIRH : produire le DIPE C04 (bulletins) », « … C06
  (bulletins) », « … C04 (lots) ») et des rapports (« CSI SIRH État DIPE (contrôle) », « CSI SIRH DIPE mensuel C04
  (texte, secours) ») ;
- paie/dipe/generer.py : nom du fichier (« DIPE_<société>_<AAAA-MM>_C04_CONTROLE.txt »), refus « DIPE C04 :
  bulletins de plusieurs périodes (…). », gabarit de l'état (titre « État DIPE (contrôle) », « Format du modèle
  UCAC, non officiel, à confirmer. États retenus : … », « Société N », colonnes « Bulletin », « Salarié (id) »,
  « Matricule », « Période », « État », anomalies « ssnid manquant », « clé CNPS manquante », « format NIU à
  confirmer », ligne « Total des bulletins retenus ») ; paie/dipe/format.py (RUBRIQUES_ETAT : « Brut (SBR01) »,
  « IRPP », « Net ») ;
- guide de recette R14 ; guide du gestionnaire de paie §8 (une société active, bulletins validés du mois, fichier
  CONTROLE, état, anomalies, version de contrôle non déposable, CP-43, CP-44 ; refus d'une sélection de deux mois).
Libellés standard d'Odoo non attestés et colonnes réduites : ECARTS.md. Données fictives : demo.py.
"""

import demo
from demo import montant as m
from ecrans import (assistant, cell_puce, e, fenetre, lien, menu_deroulant, num, page_html, telechargement,
                    vue_liste)
from moteur import anneau, cacher, clic, cocher, cocher_ligne, curseur, defiler, fermer, montrer, ouvrir, pause, \
    survol, texte, vue

DU_MOIS = [r for r, _, _, _, _, etat in demo.BULLETINS if etat == 'done']        # les onze bulletins validés


def ident(ref):
    return 'b-' + ref.split('/')[1]


def ligne_bulletin(ref, prefixe=''):
    b = demo.bulletin(ref)
    lib, genre = demo.ETATS[b['etat']]
    return {'id': prefixe + ident(ref), 'cellules': [lien(ref), b['nom'], b['lot'] or '', num(m(b['brut'])),
                                                     num(m(b['net'])), cell_puce(lib, genre)]}


COLONNES = [('Référence', '170px'), ('Salarié', '1fr'), ('Lot', '320px'), ('Salaire brut', '180px', 'num'),
            ('Salaire net', '180px', 'num'), ('État', '150px')]


def menus(p):
    return (menu_deroulant(p + '-menu', [
        ('%s-annuler' % p, 'Annuler', None), ('%s-supprimer' % p, 'Supprimer', None), None,
        ('%s-envoi' % p, 'CSI SIRH : envoyer le bulletin par e-mail', 'enveloppe'),
        ('%s-c04' % p, 'CSI SIRH : produire le DIPE C04 (bulletins)', None),
        ('%s-c06' % p, 'CSI SIRH : produire le DIPE C06 (bulletins)', None)], gauche=735, haut=84, largeur=640)
        + menu_deroulant(p + '-imp', [
            ('%s-i-bulletin' % p, 'Bulletin de paie CSI SARL', 'imprimer'),
            ('%s-i-livre' % p, 'Livre de paie CSI SARL', 'imprimer'),
            ('%s-i-etat' % p, 'CSI SIRH État DIPE (contrôle)', 'imprimer'),
            ('%s-i-texte' % p, 'CSI SIRH DIPE mensuel C04 (texte, secours)', 'imprimer')], gauche=560, haut=84,
            largeur=640))


LISTE = vue_liste('v-liste', ['Fiches de paie'], COLONNES, [ligne_bulletin(r) for r in DU_MOIS],
                  pager='1-11 / 11', initiale=True, menus=menus('l'), serre=True)

# Deux bulletins de deux mois : celui d'octobre (fictif, SLIP/0398) et celui de novembre.
MIX = vue_liste('v-mix', ['Fiches de paie'], COLONNES, [
    {'id': 'x-0398', 'cellules': [lien('SLIP/0398'), demo.SALARIES[901][1], demo.LOTS_PRECEDENTS[0], num(m(685000)),
                                  num(m(548320)), cell_puce('Fait', 'fait')]},
    ligne_bulletin('SLIP/0412', 'x')], pager='1-2 / 2', menus=menus('x'))

FICHIER = 'DIPE_1_2026-11_C04_CONTROLE.txt'
REFUS = 'DIPE C04 : bulletins de plusieurs périodes (2026-10, 2026-11).'

# -- L'état de contrôle (gabarit de generer.arch_etat), colonnes réduites (ECARTS.md)
ANOMALIES = {907: 'ssnid manquant, clé CNPS manquante', 905: 'format NIU à confirmer'}


def ligne_etat(ref):
    b = demo.bulletin(ref)
    num_b = int(ref.split('/')[1])
    an = ANOMALIES.get(b['id_salarie'], '')
    return ('<tr id="e-%d"><td>%d</td><td>%d</td><td>%s</td><td>2026-11</td><td>done</td><td class="m">%s</td>'
            '<td class="m">%s</td><td class="m">%s</td><td id="e-%d-an">%s</td></tr>'
            % (num_b, num_b, b['id_salarie'], e(b['matricule']), m(b['brut']), m(demo.detail(ref)['irpp']), m(b['net']), num_b, e(an)))


ETAT = page_html('etat', 'CSI SIRH État DIPE (contrôle)', (
    '<h2>État DIPE (contrôle)</h2>'
    '<p id="etat-intro">Format du modèle UCAC, non officiel, à confirmer. États retenus : done, paid. '
    'Jointure par code de ligne.</p><h3>Société 1</h3>'
    '<table><tr><th>Bulletin</th><th>Salarié (id)</th><th>Matricule</th><th>Période</th><th>État</th>'
    '<th>Brut (SBR01)</th><th>IRPP</th><th>Net</th><th>Anomalies</th></tr>%s'
    '<tr class="tot" id="etat-total"><td>Total des bulletins retenus</td><td></td><td></td><td></td><td></td>'
    '<td class="m">%s</td><td class="m">%s</td><td class="m">%s</td><td></td></tr></table>'
    % (''.join(ligne_etat(r) for r in DU_MOIS), m(sum(demo.bulletin(r)['brut'] for r in DU_MOIS)),
       m(sum(demo.detail(r)['irpp'] for r in DU_MOIS)), m(sum(demo.bulletin(r)['net'] for r in DU_MOIS)))))

ERREUR = assistant('err', 'Opération non valide', '<p id="err-texte">%s</p>' % e(REFUS), [('err-ok', 'Fermer', 'primaire')],
                   haut=220)

ECRAN = fenetre('Paie', ['Tableau de bord', 'Fiches de paie', 'Entrées de travail', 'Rapports', 'Configuration'],
                [LISTE, MIX], demo.SOCIETE, 'M',
                calques=telechargement('dl', FICHIER, '2 Ko') + ETAT + ERREUR)


def menu(p, ouvre, item, cle):
    """Ouvre le menu ``cle`` (Actions ou Imprimer) de la liste ``p`` et choisit ``item``."""
    return [clic(ouvre, fx=0.5), montrer('#%s-%s' % (p, cle), y=-8, d=0.25, decale=0.05),
            survol(item, decale=0.35), clic(item, fx=0.35), cacher('#%s-%s' % (p, cle), d=0.2)]


def tout_cocher():
    gestes = [clic('#v-liste-tout', d=0.6), cocher('#v-liste-tout', avec=True, decale=0.65)]
    for r in DU_MOIS:
        gestes.append(cocher('#' + ident(r), avec=True))
    gestes += [montrer('#v-liste-sel', y=0, d=0.3, avec=True, decale=0.7),
               texte('#v-liste-nb', '11 sélectionnés', avec=True, decale=0.7)]
    return gestes


SCENARIO = {
    'slug': '03-dipe',
    'profil': 'dipe',
    'titre': 'Produire la DIPE de contrôle',
    'kicker': 'Guide vidéo · Paie',
    'mission': 'Vérifier les chiffres de la déclaration du mois avec un fichier et un état produits par Odoo.',
    'guide': 'Guide du gestionnaire de paie, § 8',
    'cartes': [
        ('Une version de contrôle', 'Fichier marqué CONTROLE, non déposable : déclarez comme aujourd\'hui.'),
        ('Une société, un mois', 'Une DIPE par société et par mois ; deux mois mêlés sont refusés.'),
        ('Des anomalies', 'L\'état liste, salarié par salarié, les données manquantes de la fiche.'),
    ],
    'poste': [
        ('À quoi elle sert', 'Produire le fichier DIPE C04 de contrôle et l\'état de contrôle du mois'),
        ("Qui s'en sert", 'Le gestionnaire de paie, après la validation du lot'),
        ("Ce qu'il faut avant", 'Les bulletins validés du mois, une seule société active'),
        ('Ce qui en sort', 'DIPE_1_2026-11_C04_CONTROLE.txt et l\'état DIPE, avec ses anomalies'),
    ],
    'circuit': {
        'actifs': ['dipe'], 'lies': ['bulletin'],
        'note': 'La <b>DIPE de contrôle</b> lit les <b>bulletins validés</b> du mois. Elle sert à vérifier la '
                'déclaration : elle reste <b>non déposable</b> (CP-43).',
    },
    'connexion': {'courriel': demo.GESTIONNAIRE_COURRIEL},
    'ecran': ECRAN,
    'vues_initiales': {'odoo': 'v-liste'},
    'etapes': [
        {'titre': 'Une société, les bulletins du mois',
         'texte': 'Seule la société à déclarer est active ; Fiches de paie : cochez les bulletins validés du mois.',
         'voix': "Dans le sélecteur de sociétés, activez la seule société à déclarer. Puis, dans Fiches de paie, "
                 "filtrez sur le mois et cochez les bulletins validés : ici, les onze bulletins de novembre.",
         'gestes': [curseur('#app .o-nav .societe', d=0.8), anneau('#app .o-nav .societe', d=1.6),
                    *tout_cocher(), pause(0.6)]},
        {'titre': 'Produire le fichier',
         'texte': 'Actions > « CSI SIRH : produire le DIPE C04 (bulletins) » : le fichier CONTROLE se télécharge.',
         'voix': "Ouvrez Actions, puis produire le D I P E C zéro quatre. Le fichier texte se télécharge. Son nom "
                 "porte la mention contrôle : il ne se dépose pas.",
         'gestes': [*menu('l', '#v-liste-actions', '#l-c04', 'menu'), montrer('#dl', y=0, d=0.4, decale=0.4),
                    pause(0.4), anneau('#dl', d=2.6), pause(0.6)]},
        {'titre': "L'état de contrôle",
         'texte': 'Imprimer > « CSI SIRH État DIPE (contrôle) » : une ligne par bulletin, ses anomalies, les totaux.',
         'voix': "Mêmes bulletins cochés : Imprimer, puis l'état D I P E de contrôle. Une ligne par bulletin, avec "
                 "ses anomalies : ici, un numéro C N P S manquant, et un N I U à vérifier. Complétez ces fiches, "
                 "puis reproduisez le fichier et l'état.",
         'gestes': [cacher('#dl', d=0.25), *menu('l', '#v-liste-imprimer', '#l-i-etat', 'imp'),
                    montrer('#etat', y=0, d=0.45, decale=0.2), pause(0.4), anneau('#etat-intro', d=1.4),
                    anneau('#e-418-an', d=2.0), anneau('#e-416-an', d=1.8), anneau('#etat-total', d=1.6)]},
        {'titre': 'Deux mois mêlés : refus',
         'texte': 'Une sélection qui mêle deux mois est refusée, sans fichier.',
         'voix': "Une sélection qui mêle octobre et novembre est refusée, avec ce message, et aucun fichier n'est "
                 "produit. Une D I P E, c'est une société et un mois : cochez seulement les bulletins du mois à "
                 "déclarer.",
         'gestes': [cacher('#etat', d=0.3), vue('v-mix', decale=0.1), *cocher_ligne('x-0398', d=0.5),
                    montrer('#v-mix-sel', y=0, d=0.3, avec=True, decale=0.45), *cocher_ligne('xb-0412', d=0.4),
                    texte('#v-mix-nb', '2 sélectionnés', avec=True, decale=0.42),
                    *menu('x', '#v-mix-actions', '#x-c04', 'menu'), ouvrir('err', decale=0.3), pause(0.3),
                    anneau('#err-texte', d=2.4), clic('#err-ok'), fermer('err')]},
    ],
    'retenir': {
        'regle': 'La DIPE produite par Odoo est une version de contrôle : elle ne se dépose pas.',
        'sous': 'Jusqu\'à la réponse de la CNPS et de la DGI, puis un dépôt d\'essai accepté (choix CP-43, à valider).',
        'puces': [
            'Une seule société active ; une DIPE par société et par mois.',
            'Complétez les fiches signalées par l\'état, puis produisez de nouveau le fichier et l\'état.',
            'Depuis un lot : Actions > « CSI SIRH : produire le DIPE C04 (lots) ».',
        ],
    },
    'voix': {
        'ouverture': "Produire la D I P E de contrôle : un fichier et un état, pour vérifier les chiffres de la "
                     "déclaration du mois.",
        'poste': "Le gestionnaire de paie la produit après la validation du lot, à partir des bulletins validés du mois.",
        'circuit': "La D I P E de contrôle lit les bulletins validés. Elle sert à vérifier : elle ne se dépose pas.",
        'connexion': 'Connectez-vous à Odoo avec votre adresse imèl et votre mot de passe.',
        'retenir': "Retenez-le : c'est une version de contrôle. Déclarez comme aujourd'hui, et servez-vous de "
                   "ce fichier pour vérifier vos chiffres.",
        'fin': 'Le détail : guide du gestionnaire de paie, section huit.',
    },
    'vignette': {'etape': 3, 'apres': 6.0},
}
