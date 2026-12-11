# -*- coding: utf-8 -*-
"""Vidéo 5 — Le bulletin du mois (gestionnaire de paie, Cameroun et Congo).

Sources : guide 6 (docs/guides/06_bulletin_du_mois.html) ; analyse du profil
« Gestionnaire de paie (Cameroun) : le bulletin du mois »
(docs/production/analyse_profils_videos.md, corrections de la vérification
comprises) ; bulletins fictifs 44 (EXEMPLE Jean, avril 2026) et 47
(EXEMPLE Marie, mars 2026) de la base de test, relus le 09/12/2026.

Libellés de l'en-tête (instance, vues hr_payroll / hr_payroll_account et
l10n_cm_payroll/views/hr_payslip_views.xml) :
- Brouillon : Calculer la feuille, Annuler, IMPRIMER LE BULLETIN ;
- En attente : Créer une entrée brouillon, Calculer la feuille, Annuler,
  IMPRIMER LE BULLETIN (Congo : « Imprimer le bulletin ») ;
- Terminé, pour ce profil (sans le groupe Facturation, donc sans « Payer ») :
  Créer un rapport de paiement, Rembourser, Annuler, IMPRIMER LE BULLETIN.
"""

import demo
import ecrans as E
from moteur import (animer, anneau, cacher, choisir, clic, classe, curseur, defiler, deplier, entete, fermer, montrer, ouvrir,
                    saisir, texte, vue)

CM, CG = demo.CM, demo.CG
VIOLET, OLIVE = '#7A3FB0', '#8DA33C'      # avatars des deux fiches, relevés sur l'instance

# --------------------------------------------------------------- les vues --

liste = E.vue_liste(
    'v-liste', "Fiches de paie de l'employé",
    [('Référence', '170px'), ('Employé', '1fr'), ('Nom du lot', '190px'), ('De', '180px'),
     ('Société', '300px'), ('Salaire net', '220px', 'd'), ('Statut', '170px')],
    [{'id': 'v-liste-%d' % i, 'cellules': [ref, E.employe_cell(CM['employe'], couleur=VIOLET), '', du,
                                            demo.SOCIETE_CM, E.gras(net), E.cell_puce(st, 'valide')]}
     for i, (ref, du, net, st) in enumerate(CM['precedents'])],
    facettes=E.facette('Employé', CM['employe']), pager='1-3 / 3', initiale=True)


def bouton(i, l, s='second'):
    return E.bouton(i, l, s)


def jours_travailles():
    """L'onglet « Jours travaillés & entrées » d'un bulletin pas encore calculé."""
    cols = '<div class="jt-tete"><span>Type</span><span>Description</span><span class="d">Nombre de ...</span>' \
           '<span class="d">Nombre d\'heures</span><span class="d">Montant</span></div>'
    return ('<div class="jt"><div class="jt-sec">JOURS TRAVAILLÉS</div>%s<div class="jt-sec">AUTRES ENTRÉES</div>'
            '<div class="jt-tete jt3"><span>Type</span><span>Description</span><span class="d">Comptage</span></div></div>'
            % cols)


def feuille_cm():
    """Le nouveau bulletin d'EXEMPLE Jean (Cameroun), vide au départ."""
    champs = (
        E.ligne_champ('Contrat', E.entree('v-cm-contrat', '', '', 'entree saisie'))
        + E.ligne_champ('Ancienneté (années)', '<span class="masque" id="v-cm-anc">%s</span>' % E.badge(CM['anciennete']),
                        aide=True, gris=True)
        + E.ligne_champ('Lot', '')
        + E.ligne_champ('Structure', E.entree('v-cm-struct', '', '', 'entree saisie'), aide=True)
        + E.ligne_champ('Imprimer Cachet', E.case())
        + E.ligne_champ("Jours d'absence", E.entree('v-cm-abs', '', '0', 'entree saisie court'), aide=True)
        + E.ligne_champ('Jours payés', E.e(CM['payes']), identifiant='v-cm-payes', aide=True, gris=True, replie=True)
        + E.ligne_champ('Période', '<span>%s</span><span>- %s</span>' % (CM['du'], CM['au']), identifiant='v-cm-per'))
    onglets = E.onglets('v-cm-ong', ['Jours travaillés & entrées', 'Calcul de salaire', 'Autres informations',
                                     'Détail IRPP SAGE'])
    corps = ('<div class="onglets-corps">%s%s</div>'
             % (E.vue_libre('v-cm-p0', jours_travailles(), initiale=True),
                E.vue_libre('v-cm-p1', E.table_calcul('v-cm-tc', CM['lignes']))))
    haut = E.titre_fiche('', 'v-cm', numero=CM['numero'], numero_masque=True, couleur_avatar=VIOLET)
    return haut.replace('class="avatar-fiche"', 'class="avatar-fiche masque"') + champs + onglets + corps


fiche_cm = E.vue_fiche(
    'v-cm', "Fiches de paie de l'employé", 'Nouveau',
    [(bouton('v-cm-calc', 'Calculer la feuille', 'prim') + bouton('v-cm-ann1', 'Annuler')
      + bouton('v-cm-imp1', 'IMPRIMER LE BULLETIN', 'prim'),
      E.statusbar(['Brouillon', 'Terminé', 'Payé'], 'Brouillon')),
     (bouton('v-cm-valider', 'Créer une entrée brouillon', 'prim') + bouton('v-cm-calc2', 'Calculer la feuille')
      + bouton('v-cm-ann2', 'Annuler') + bouton('v-cm-imp2', 'IMPRIMER LE BULLETIN', 'prim'),
      E.statusbar(['Brouillon', 'En attente', 'Terminé', 'Payé'], 'En attente')),
     (bouton('v-cm-rap', 'Créer un rapport de paiement') + bouton('v-cm-remb', 'Rembourser')
      + bouton('v-cm-ann3', 'Annuler') + bouton('v-cm-imp3', 'IMPRIMER LE BULLETIN', 'prim'),
      E.statusbar(['Brouillon', 'Terminé', 'Payé'], 'Terminé'))],
    feuille_cm(),
    # « Pièce comptable » est réservé à Comptabilité (lecture seule) : le gestionnaire de paie ne le voit pas.
    intelligents=E.bouton_intelligent('v-cm-prest', 'calendrier', 'Prestations'),
    pager='')


def feuille_cg():
    """Le bulletin de mars 2026 d'EXEMPLE Marie (Congo), calculé, en attente."""
    champs = (
        E.ligne_champ('Contrat', E.e(CG['contrat']))
        + E.ligne_champ('Ancienneté (années)', E.badge(CG['anciennete']), aide=True, gris=True)
        + E.ligne_champ('Lot', '')
        + E.ligne_champ('Structure', '<span id="v-cg-struct">%s</span>' % E.e(CG['structure']), aide=True)
        + E.ligne_champ('Imprimer Cachet', E.case())
        + E.ligne_champ("Jours d'absence", E.e(CG['absence']), aide=True)
        + E.ligne_champ('Période', '<span>%s</span><span>- %s</span>' % (CG['du'], CG['au'])))
    onglets = E.onglets('v-cg-ong', ['Jours travaillés & entrées', 'Calcul de salaire', 'Autres informations'], actif=1)
    corps = '<div class="onglets-corps">%s</div>' % E.vue_libre('v-cg-p1', E.table_calcul('v-cg-tc', CG['lignes']),
                                                                 initiale=True)
    haut = E.titre_fiche(CG['employe'], 'v-cg', numero=CG['numero'], couleur_avatar=OLIVE)
    return haut + champs + onglets + corps


fiche_cg = E.vue_fiche(
    'v-cg', "Fiches de paie de l'employé", CG['nom'],
    [(bouton('v-cg-valider', 'Créer une entrée brouillon', 'prim') + bouton('v-cg-calc', 'Calculer la feuille')
      + bouton('v-cg-ann', 'Annuler') + bouton('v-cg-imp', 'Imprimer le bulletin', 'prim'),
      E.statusbar(['Brouillon', 'En attente', 'Terminé', 'Payé'], 'En attente'))],
    feuille_cg(), intelligents=E.bouton_intelligent('v-cg-prest', 'calendrier', 'Prestations'))

calques = (E.menu_societes('socmenu', [demo.SOCIETE_CM, demo.SOCIETE_CG])
           + E.confirmation('conf', 'Êtes-vous sûr de vouloir continuer ?')
           + E.pdf_bulletin('pdf', demo.PDF_CM, demo.SOCIETE_CM, CM['employe']))

ECRAN = E.fenetre(demo.MENUS_GESTIONNAIRE, demo.SOCIETE_CM, 'E', [liste, fiche_cm, fiche_cg], calques,
                  couleur_avatar='#C2185B')

CSS = """
.jt-sec { margin-top: 26px; padding-bottom: 10px; border-bottom: 1px solid var(--filet); font-size: 18px; font-weight: 700; color: var(--texte); letter-spacing: .02em; }
.jt-tete { display: grid; grid-template-columns: 1fr 1fr 200px 220px 200px; height: 58px; align-items: center; padding: 0 16px; font-size: 20px; font-weight: 500; color: var(--texte); border-bottom: 1px solid var(--filet); }
.jt-tete.jt3 { grid-template-columns: 1fr 1fr 200px; }
.jt-tete .d { text-align: right; }
.lc .v > span + span { margin-left: 0; }
"""

# --------------------------------------------------------------- scénario --

SCENARIO = {
    'slug': '05-bulletin',
    'profil': 'bulletin',
    'titre': 'Le bulletin du mois',
    'kicker': 'Gestionnaire de paie · Cameroun et Congo',
    'mission': "Créer le bulletin de chaque salarié, saisir les absences, calculer, contrôler, valider dans l'ordre "
               "des mois, imprimer.",
    'cartes': [
        ('Créer', 'Un bulletin par salarié et par mois, avec la bonne structure.'),
        ('Calculer', "Absences saisies, puis « Calculer la feuille » : prêts et avances s'ajoutent seuls."),
        ('Valider', "Dans l'ordre des mois, puis imprimer au format Sage."),
    ],
    'poste': [
        ('Mission', 'Le bulletin de chaque salarié, juste et à temps'),
        ('Périmètre', 'Les fiches de paie de la société affichée : Cameroun ou Congo'),
        ('Ce qui vous arrive', 'Les contrats « En cours », les prêts et avances démarrés'),
        ('Ce qui repart de vous', 'Des bulletins « Terminé », prêts pour le paiement'),
    ],
    'circuit': {
        'actifs': ['bulletin', 'validation'],
        'note': 'Vous intervenez <b>après le paramétrage et le démarrage des retenues</b>, '
                '<b>avant le paiement et les déclarations</b>.',
    },
    'connexion': {'societe': 0},
    'ecran': ECRAN,
    'css': CSS,
    'vues_initiales': {'odoo': 'v-liste', 'ong-cm': 'v-cm-p0'},
    'etapes': [
        {
            'titre': 'Créer le bulletin',
            'texte': "Fiches de paie → Nouveau : l'employé (son contrat est repris), puis la structure, à la main.",
            'voix': "Dans Fiches de paie, cliquez sur Nouveau. Choisissez l'employé : son contrat est repris. "
                    "Puis la structure, à la main, et vérifiez la période du mois.",
            'gestes': [
                clic('#v-liste-nouveau'),
                vue('v-cm'),
                clic('#v-cm-nom', fx=0.2),
                saisir('v-cm-nom', CM['employe']),
                choisir('v-cm-contrat', CM['contrat']),
                montrer('#v-cm-anc', d=0.3, y=0, avec=True),
                montrer('#v-cm-av', d=0.3, y=0, avec=True),
                texte('#v-cm-ref', CM['nom'], avec=True),
                clic('#v-cm-struct', fx=0.15),
                choisir('v-cm-struct', CM['structure']),
                anneau('#v-cm-per', d=1.2),
            ],
        },
        {
            'titre': "Saisir les jours d'absence",
            'texte': "7 jours d'absence sur un contrat à 30 jours : « Jours payés » affiche 23.",
            'voix': "Saisissez les jours d'absence : les jours payés apparaissent, et le salaire de base sera "
                    "réduit en proportion.",
            'gestes': [
                clic('#v-cm-abs', fx=0.2),
                saisir('v-cm-abs', CM['absence']),
                deplier('#v-cm-payes', 52),
                anneau('#v-cm-payes', d=1.3),
            ],
        },
        {
            'titre': 'Calculer et contrôler',
            'texte': "« Calculer la feuille » : le bulletin passe « En attente » ; avance et prêt s'ajoutent seuls.",
            'voix': "Calculer la feuille : le bulletin passe en attente. Contrôlez chaque ligne ; l'avance et le "
                    "prêt du mois s'ajoutent seuls, jusqu'au net.",
            'gestes': [
                clic('#v-cm-calc'),
                *entete('v-cm', 1, 2),
                # le numéro apparaît à côté de l'avatar, sans pousser les champs
                animer('#v-cm-num', de={'height': 0, 'autoAlpha': 0}, a={'height': 50, 'autoAlpha': 1}, d=0.4,
                       avec=True),
                clic('#v-cm-ong-1'),
                classe('#v-cm-ong-0', retirer=['actif'], avec=True),
                classe('#v-cm-ong-1', ajouter=['actif'], avec=True),
                vue('v-cm-p1', groupe='ong-cm', avec=True),
                defiler('#v-cm-defil', -940, d=1.0),
                curseur('#v-cm-tc-10', fx=0.93, fy=0.5, d=0.6, avec=True),
                anneau('#v-cm-tc-10', d=1.0),
                anneau('#v-cm-tc-11', d=1.0),
                anneau('#v-cm-tc-16', d=1.1),
            ],
        },
        {
            'titre': 'Valider, puis imprimer',
            'texte': "« Créer une entrée brouillon » → « Terminé » ; « IMPRIMER LE BULLETIN » : le PDF au format Sage.",
            'voix': "Créer une entrée brouillon, puis confirmer : le bulletin est terminé, ses montants sont figés. "
                    "Imprimer le bulletin donne le PDF au format Sage.",
            'gestes': [
                defiler('#v-cm-defil', 0, d=0.7),
                clic('#v-cm-valider'),
                ouvrir('conf'),
                clic('#conf-ok'),
                fermer('conf'),
                *entete('v-cm', 2, 3),
                clic('#v-cm-imp3'),
                ouvrir('pdf'),
                curseur('#pdf-net', fx=0.2, fy=1.3, d=0.6),
                anneau('#pdf-net', d=1.4, avec=True, decale=0.3),
                fermer('pdf'),
            ],
        },
        {
            'titre': 'Au Congo, le même écran',
            'texte': "Structure « Bulletin mensuel - Congo », à choisir avant la période ; CNSS, CAMU, TOL et IRPP.",
            'voix': "Au Congo, changez de société en haut à droite. Même écran : la structure est Bulletin mensuel "
                    "Congo, et l'on contrôle C N S S, Camu et I R P P.",
            'gestes': [
                clic('#societe'),
                montrer('#socmenu', d=0.25, y=-8),
                clic('#socmenu-1', fx=0.4),
                cacher('#socmenu', d=0.2),
                texte('#societe', demo.SOCIETE_CG, avec=True),
                vue('v-cg'),
                curseur('#v-cg-struct', fx=1.15, fy=0.6, d=0.5),
                anneau('#v-cg-struct', d=1.1, avec=True),
                defiler('#v-cg-defil', -800, d=1.0),
                curseur('#v-cg-tc-6', fx=0.93, fy=0.5, d=0.6, avec=True),
                anneau('#v-cg-tc-6', d=0.9),
                anneau('#v-cg-tc-8', d=0.9),
                anneau('#v-cg-tc-14', d=1.0),
            ],
        },
    ],
    'retenir': {
        'kicker': 'À retenir',
        'regle': "Valider les mois dans l'ordre.",
        'sous': "Calculer un mois une fois le précédent « Terminé » : l'IRPP cumule les bulletins Terminé ou Payé "
                "de l'année.",
        'puces': [
            'Au Cameroun, la structure n\'est pas proposée : la choisir à la main.',
            "Après une modification (absences, contrat), recliquer sur « Calculer la feuille ».",
            "Ne jamais saisir l'échéance de prêt ou d'avance : le calcul l'ajoute, la validation enregistre le "
            "remboursement.",
        ],
    },
    'voix': {
        'ouverture': "Le bulletin du mois : le créer, le calculer, le valider, au Cameroun comme au Congo.",
        'poste': "Vous partez des contrats en cours et des prêts démarrés ; vous rendez des bulletins terminés, "
                 "prêts pour le paiement.",
        'circuit': "Vous intervenez après le paramétrage, avant le paiement et les déclarations.",
        'connexion': "Connectez-vous, puis vérifiez la société en haut à droite : le bulletin s'y crée.",
        'retenir': "Validez les mois dans l'ordre : l'I R P P cumule les bulletins validés de l'année. "
                   "Et recalculez après chaque modification.",
        'fin': "Le guide six, Le bulletin du mois, détaille chaque écran.",
    },
    'guide': '6. Le bulletin du mois',
    'vignette': {'etape': 3, 'apres': 6.0},
}
