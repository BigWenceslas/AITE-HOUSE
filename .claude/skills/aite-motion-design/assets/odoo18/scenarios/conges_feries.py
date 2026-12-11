# -*- coding: utf-8 -*-
"""06 — Congés et jours fériés.

Sources (rien d'inventé ; libellé → source dans BRIEF.md, vidéo 06) :
- paie/donnees/jours_feries_cm.json : noms et dates des jours fériés 2026 (statut « à confirmer » ; les dates des
  Aïd 2026 sont provisoires) ;
- guide de recette R07 (« Congé sans solde », « Approuver », « Valider », « Absence Injustifiée »), R08 (jours
  fériés de chaque société, « Jours fériés » FERIE, « Attendance »), R09 (saisie d'un jour fériés avec la seule
  société active, « Régénérer les entrées de travail », « Régénérer », date fictive du 08/12/2026) ;
- guide du gestionnaire de paie §3.1 (Congés > Gestion > Congés > Nouveau, « Approuver », « Valider » ; un congé
  validé ou refusé fait recalculer les bulletins non validés ; régénérer les entrées) et §3.2 (Congés >
  Configuration > Jours fériés, société active, régénérer, CP-24, CP-25) ;
- guide des valideurs et du recruteur §2 (sept types de congés, circuit, CP-23).
Libellés standard d'Odoo non attestés (menus de l'application Congés, colonnes, champs des formulaires) :
ECARTS.md. Données fictives : demo.py ; le jour férié saisi est fictif (comme en R09).
"""

import demo
from ecrans import (assistant, bouton, cell_puce, champ, e, entree, fenetre, lien, puce, vue_fiche, vue_liste)
from moteur import (anneau, cacher, classe, choisir, clic, curseur, etat, fermer, montrer, ouvrir, pause, saisir, texte, vue)

FERIES = [('Jour de l\'An', '01/01/2026'), ('Fête de la Jeunesse', '11/02/2026'),
          ('Aïd el-Fitr (Ramadan)', '20/03/2026'), ('Vendredi saint', '03/04/2026'),
          ('Fête du Travail', '01/05/2026'), ('Ascension', '14/05/2026'), ('Fête nationale', '20/05/2026'),
          ('Aïd el-Kébir (Tabaski)', '27/05/2026'), ('Assomption', '15/08/2026'), ('Noël', '25/12/2026'),
          ('Jour de l\'An', '01/01/2027')]

LISTE_FERIES = vue_liste(
    'v-feries', ['Jours fériés'], [('Nom', '1fr'), ('Du', '260px'), ('Au', '260px'), ('Société', '260px')],
    [{'id': 'f-%d' % i, 'cellules': [n, d, d, demo.SOCIETE]} for i, (n, d) in enumerate(FERIES)],
    pager='1-18 / 18', initiale=True, serre=True)

NOUVEAU = vue_fiche(
    'v-nouveau', ['Jours fériés', 'Nouveau'], 'Nouveau',
    ['<div class="champ"><span class="l">Nom</span>%s</div>' % entree('n-nom', '', classe='entree champ-v'),
     '<div class="champ"><span class="l">Société</span>%s</div>' % entree('n-soc', '', classe='entree champ-v'),
     '<div class="champ"><span class="l">Du</span>%s</div>' % entree('n-du', '', classe='entree champ-v'),
     '<div class="champ"><span class="l">Au</span>%s</div>' % entree('n-au', '', classe='entree champ-v'),
     '<div class="champ"><span class="l">Horaire</span>%s</div>' % entree('n-horaire', 'Tous les horaires',
                                                                          classe='entree champ-v')],
    boutons=bouton('n-enreg', 'Enregistrer', 'primaire'))

# -- Paie > Entrées de travail : le 08/12/2026, avant et après la régénération
SALARIES = [901, 902, 903, 904]
ENTREES = vue_liste(
    'v-entrees', ['Entrées de travail'], [('Salarié', '1fr'), ('Date', '260px'), ('Type', '300px')],
    [{'id': 'w-%d' % i, 'cellules': [demo.SALARIES[i][1], '08/12/2026', cell_puce('Attendance', 'info', 'w-%d-t' % i)]}
     for i in SALARIES], pager='1-4 / 4',
    boutons=bouton('v-entrees-regen', 'Régénérer les entrées de travail', 'clair'), nouveau=False)
REGEN = assistant('regen', 'Régénérer les entrées de travail', (
    '<div class="o-champs" style="grid-template-columns:1fr 1fr">%s%s</div>%s'
    % (champ('Du', '01/12/2026'), champ('Au', '31/12/2026'), champ('Salariés', 'Salariés de CSI SARL'))),
    [('regen-ok', 'Régénérer', 'primaire'), ('regen-annuler', 'Annuler', 'secondaire')], haut=180)

# -- Congés > Gestion > Congés : un congé sans solde (double validation)
B = demo.bulletin('SLIP/0420')
CONGE = vue_fiche(
    'v-conge', ['Congés', B['nom']], B['nom'],
    [champ('Salarié', B['nom']), champ('Type', 'Congé sans solde'), champ('Du', '10/11/2026'),
     champ('Au', '10/11/2026'), champ('Durée', '1 jour')],
    boutons=bouton('c-approuver', 'Approuver', 'primaire') + bouton('c-valider', 'Valider', 'primaire').replace(
        'class="o-btn primaire"', 'class="o-btn primaire masque"') + bouton('c-refuser', 'Refuser', 'secondaire'),
    colonnes=2)

MENUS_CONGES = ['Gestion', 'Configuration']
MENUS_PAIE = ['Tableau de bord', 'Fiches de paie', 'Entrées de travail', 'Rapports', 'Configuration']
ECRAN = fenetre('Congés', MENUS_CONGES, [LISTE_FERIES, NOUVEAU, ENTREES, CONGE], demo.SOCIETE, 'M', calques=REGEN)
# deux applications dans la même fenêtre : le nom et les menus se remplacent (Congés → Paie → Congés)
ECRAN = ECRAN.replace(
    '<span class="app">Congés</span>%s' % ''.join('<span class="menu">%s</span>' % e(x) for x in MENUS_CONGES),
    '<span class="app" id="nav-app" style="min-width:96px">Congés</span><span style="position:relative;display:flex;'
    'gap:32px"><span id="nav-m1" style="display:flex;gap:32px">%s</span><span id="nav-m2" class="masque" '
    'style="position:absolute;left:0;top:0;display:flex;gap:32px;white-space:nowrap">%s</span></span>'
    % (''.join('<span class="menu">%s</span>' % e(x) for x in MENUS_CONGES),
       ''.join('<span class="menu">%s</span>' % e(x) for x in MENUS_PAIE)))


def vers_paie():
    return [classe('#nav-m1', ajouter=['masque']), texte('#nav-app', 'Paie', avec=True),
            classe('#nav-m2', retirer=['masque'], avec=True)]


def vers_conges():
    return [classe('#nav-m2', ajouter=['masque']), texte('#nav-app', 'Congés', avec=True),
            classe('#nav-m1', retirer=['masque'], avec=True)]


SCENARIO = {
    'slug': '06-conges-feries',
    'profil': 'conges_feries',
    'titre': 'Congés et jours fériés',
    'kicker': 'Guide vidéo · Congés',
    'mission': 'Saisir les jours fériés de chaque société et valider les congés avant le calcul de la paie.',
    'guide': 'Guide du gestionnaire de paie, § 3.1 et § 3.2',
    'cartes': [
        ('Société par société', 'Un jour férié se saisit avec la seule société concernée active.'),
        ('Régénérer', 'Saisi après coup, il ne change les entrées de travail qu\'après leur régénération.'),
        ('Le congé validé', 'Seul un congé validé est repris par la paie ; Odoo recalcule les bulletins non validés.'),
    ],
    'poste': [
        ('À quoi elle sert', 'Tenir la liste des jours fériés et faire entrer les congés validés dans la paie'),
        ("Qui s'en sert", 'Le gestionnaire de paie ; les valideurs des congés'),
        ("Ce qu'il faut avant", 'Les communiqués des jours fériés ; les demandes de congé du mois'),
        ('Ce qui en sort', 'Des entrées de travail à jour : jours fériés, absences, jours travaillés'),
    ],
    'circuit': {
        'actifs': ['paie'], 'lies': ['presences'],
        'note': 'Jours fériés et <b>congés validés</b> produisent les <b>entrées de travail</b> du mois, que le '
                'bulletin lit. <b>Avant le calcul du lot.</b>',
    },
    'connexion': {'courriel': demo.GESTIONNAIRE_COURRIEL},
    'ecran': ECRAN,
    'vues_initiales': {'odoo': 'v-feries'},
    'etapes': [
        {'titre': 'Les jours fériés de la société',
         'texte': 'Congés > Configuration > Jours fériés : la liste de la société active.',
         'voix': "Dans Congés, Configuration, Jours fériés : la liste de la société active. Un jour férié chômé est "
                 "payé aux salariés mensualisés. Liste et règle sont à valider par C S I.",
         'gestes': [anneau('#app .o-nav .societe', d=1.4), anneau('#v-feries-cp .o-fil', d=1.0),
                    anneau('#f-4', d=1.6), anneau('#f-7', d=1.6), pause(0.4)]},
        {'titre': 'Saisir un jour férié',
         'texte': 'Nouveau : nom, dates, société ; avec la seule société concernée active.',
         'voix': "Pour un nouveau jour férié, gardez active la seule société concernée : Odoo l'attribue à la société "
                 "active. Cliquez sur Nouveau, puis saisissez son nom et sa date. Ici, une date fictive.",
         'gestes': [clic('#v-feries-nouveau'), vue('v-nouveau'), pause(0.2), clic('#n-nom', fx=0.3),
                    saisir('n-nom', 'Jour férié fictif (exemple)'), clic('#n-soc', fx=0.3),
                    choisir('n-soc', demo.SOCIETE), clic('#n-du', fx=0.3), choisir('n-du', '08/12/2026 00:00'),
                    clic('#n-au', fx=0.3), choisir('n-au', '08/12/2026 23:59'), clic('#n-enreg'), pause(0.3)]},
        {'titre': 'Régénérer les entrées de travail',
         'texte': 'Paie > Entrées de travail : « Régénérer les entrées de travail », période, salariés, « Régénérer ».',
         'voix': "Saisi après coup, le jour férié ne change pas les entrées déjà produites. Dans Paie, Entrées de "
                 "travail, régénérez-les pour le mois et les salariés de la société : le huit décembre devient un "
                 "jour férié.",
         'gestes': [*vers_paie(), vue('v-entrees'), pause(0.3), anneau('#w-901-t', d=1.2),
                    clic('#v-entrees-regen'), ouvrir('regen'), pause(0.6), clic('#regen-ok'), fermer('regen'),
                    *[etat('#w-%d-t' % i, 'Jours fériés', 'fait', avec=(n > 0), decale=0.08 * n)
                      for n, i in enumerate(SALARIES)], pause(0.3), anneau('#w-901-t', d=1.4)]},
        {'titre': 'Approuver et valider un congé',
         'texte': 'Congés > Gestion > Congés : « Approuver », puis « Valider » si une seconde validation est demandée.',
         'voix': "Un congé saisi dans Congés s'approuve, puis se valide si une seconde validation est demandée, "
                 "comme pour le congé sans solde. Validé, il fait recalculer les bulletins non validés du salarié : "
                 "relisez son bulletin.",
         'gestes': [*vers_conges(), vue('v-conge'), pause(0.3), anneau('#v-conge-feuille .o-champs', d=1.6),
                    clic('#c-approuver'), classe('#c-approuver', ajouter=['masque']), montrer('#c-valider', y=0, d=0.25),
                    pause(0.4), clic('#c-valider'), cacher('#c-valider', d=0.2), pause(0.6)]},
    ],
    'retenir': {
        'regle': 'Jours fériés saisis et congés décidés avant le calcul du lot du mois.',
        'sous': 'Liste des jours fériés et circuit des congés : choix provisoires CP-23, CP-24 et CP-25, à valider.',
        'puces': [
            'Un jour férié se saisit avec la seule société concernée active.',
            'Saisi après coup : régénérez les entrées de travail du mois, puis recalculez les bulletins.',
            'Un congé validé ou refusé fait recalculer les bulletins non validés du salarié : relisez-les.',
        ],
    },
    'voix': {
        'ouverture': "Congés et jours fériés : tout ce qui change les jours du mois, saisi avant le calcul de la paie.",
        'poste': "Le gestionnaire de paie tient les jours fériés ; les valideurs décident des congés avant la "
                 "clôture du mois.",
        'circuit': "Jours fériés et congés validés produisent les entrées de travail du mois, que le bulletin lit.",
        'connexion': 'Connectez-vous à Odoo avec votre adresse imèl et votre mot de passe.',
        'retenir': "Retenez-le : jours fériés et congés se règlent avant le calcul du lot. Après coup, on régénère "
                   "les entrées, puis on recalcule.",
        'fin': 'Le détail : guide du gestionnaire de paie, sections trois point un et trois point deux.',
    },
    'vignette': {'etape': 3, 'apres': 9.0},
}
