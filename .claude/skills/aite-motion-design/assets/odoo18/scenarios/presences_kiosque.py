# -*- coding: utf-8 -*-
"""08 — Pointer au kiosque des présences.

Sources (rien d'inventé ; libellé → source dans BRIEF.md, vidéo 08) :
- paie/presences.py : réglages du kiosque (CP-31) : sélection manuelle du salarié, code personnel (PIN) exigé,
  message affiché 10 secondes, ni départ automatique ni absences relevées d'office ; validation des heures
  supplémentaires par le responsable (CP-30) ; l'adresse du kiosque n'est jamais lue ni affichée ;
- paie/appliquer_presences.py ; guide de recette R26 (le salarié choisit son nom, puis tape son code ; refus sans
  code ou avec un code faux ; arrivée enregistrée, message d'environ 10 secondes ; présence saisie par le
  responsable de 07:30 à 18:30 : 10 heures, 2 heures supplémentaires « à approuver » ; refus : la présence reste) ;
- guide des valideurs et du recruteur §3 (Présences, deux modes de pointage, code remis individuellement, une heure
  non approuvée ne compte pas, personne ne valide ses propres heures, relevé du service RH ; adresse du kiosque
  gardée comme un mot de passe) ; guide du gestionnaire de paie §3.3.
Libellés standard d'Odoo non attestés (écrans du kiosque, champs et boutons des présences) : ECARTS.md.
Données fictives : demo.py. Aucune adresse ni clé de kiosque n'est montrée (pas de barre d'adresse).
"""

import demo
from ecrans import (bouton, cell_puce, champ, e, fenetre, kiosque, num, vue_fiche, vue_liste)
from moteur import anneau, cacher, clic, classe, etat, montrer, pause, survol, texte, vue

SAL = 909                                  # Kevin Owono (fictif)
NOM = demo.SALARIES[SAL][1]
CHOIX = [901, 902, 903, 904, 905, 906, 908, 909]


def initiales(nom):
    return ''.join(p[0] for p in nom.split()[:2])


ACCUEIL = ('<div class="ki-ecran masque" id="ki-accueil" data-layout-allow-overlap><div class="ki-heure">07:58</div>'
           '<div class="ki-texte">Choisissez votre nom, puis tapez votre code personnel.</div>'
           '<span class="ki-btn" id="ki-manuel">Identification manuelle</span></div>')
LISTE = ('<div class="ki-ecran masque" id="ki-liste" data-layout-allow-overlap><div class="ki-liste">%s</div></div>'
         % ''.join('<span class="ki-sal" id="ks-%d"><span class="avatar">%s</span>%s</span>'
                   % (i, e(initiales(demo.SALARIES[i][1])), e(demo.SALARIES[i][1])) for i in CHOIX))
PAVE = ''.join('<span id="kp-%s">%s</span>' % (c, c) for c in '123456789') + '<span></span><span id="kp-0">0</span><span></span>'
CODE = ('<div class="ki-ecran masque" id="ki-code" data-layout-allow-overlap><div class="ki-texte">%s</div>'
        '<div class="ki-code">%s</div><div class="ki-pave">%s</div>'
        '<div class="ki-message refus masque" id="ki-refus" data-layout-allow-overlap>Code incorrect</div></div>'
        % (e(NOM), ''.join('<i id="kd-%d"></i>' % n for n in range(4)), PAVE))
OK = ('<div class="ki-ecran masque" id="ki-ok" data-layout-allow-overlap><div class="ki-texte">%s</div>'
      '<div class="ki-message ok">Arrivée enregistrée à 07:58</div></div>' % e(NOM))
KIOSQUE = kiosque('kiosque', demo.SOCIETE, ACCUEIL + LISTE + CODE + OK)

# -- Présences : une présence saisie par le responsable, puis la liste des heures à approuver
FICHE = vue_fiche(
    'v-pres', ['Présences', 'Nouveau'], NOM,
    [champ('Salarié', NOM), champ('Arrivée', '24/11/2026 07:30'), champ('Départ', '24/11/2026 18:30'),
     champ('Heures travaillées', '10:00', identifiant='p-heures'),
     champ('Heures supplémentaires', '02:00', identifiant='p-sup')],
    boutons=bouton('p-enreg', 'Enregistrer', 'primaire'), initiale=True)
LISTE_SUP = vue_liste(
    'v-sup', ['Présences'],
    [('Salarié', '1fr'), ('Arrivée', '280px'), ('Départ', '280px'), ('Heures supp.', '170px', 'num'),
     ('Heures validées', '190px', 'num'), ('Statut', '190px')],
    [{'id': 'h-1', 'cellules': [NOM, '24/11/2026 07:30', '24/11/2026 18:30', num('02:00'),
                                (('<span class="num" id="h-1-val">00:00</span>'),), cell_puce('À approuver', 'attente', 'h-1-st')]},
     {'id': 'h-2', 'cellules': [NOM, '25/11/2026 07:30', '25/11/2026 18:30', num('02:00'),
                                (('<span class="num" id="h-2-val">00:00</span>'),), cell_puce('À approuver', 'attente', 'h-2-st')]}],
    pager='1-2 / 2', menus='', boutons=bouton('h-approuver', 'Approuver', 'clair') + bouton('h-refuser', 'Refuser', 'clair'))

ECRAN = fenetre('Présences', ['Mode kiosque', 'Configuration'], [FICHE, LISTE_SUP], demo.SOCIETE, 'R',
                calques=KIOSQUE)


def taper(nb):
    gestes = []
    for n, c in enumerate('4729'[:nb]):
        gestes += [clic('#kp-%s' % c, d=0.35), classe('#kd-%d' % n, ajouter=['plein'])]
    return gestes


def vider():
    return [classe('#kd-%d' % n, retirer=['plein'], avec=n > 0) for n in range(4)]


SCENARIO = {
    'slug': '08-presences-kiosque',
    'profil': 'presences_kiosque',
    'titre': 'Pointer au kiosque des présences',
    'kicker': 'Guide vidéo · Présences',
    'mission': 'Enregistrer arrivées et départs, puis faire valider les heures supplémentaires par le responsable.',
    'guide': 'Guide des valideurs et du recruteur, § 3',
    'cartes': [
        ('Un code personnel', 'Au kiosque, le salarié choisit son nom, puis tape son code, remis individuellement.'),
        ('Deux modes', 'Kiosque sur un appareil partagé, ou saisie par le chef de chantier.'),
        ('Des heures approuvées', 'Une heure supplémentaire non approuvée par le responsable ne compte pas.'),
    ],
    'poste': [
        ('À quoi elle sert', 'Enregistrer les présences et valider les heures supplémentaires'),
        ("Qui s'en sert", 'Les salariés au kiosque ; les responsables ; le service RH'),
        ("Ce qu'il faut avant", 'Un code personnel saisi par le service RH sur la fiche du salarié'),
        ('Ce qui en sort', 'Des présences et le relevé mensuel des heures approuvées'),
    ],
    'circuit': {
        'actifs': ['presences'], 'lies': ['paie'],
        'note': 'Les <b>présences</b> servent aux <b>heures supplémentaires</b> : le salaire de base reste payé '
                'selon l\'horaire de travail (CP-32). Les heures approuvées vont au <b>relevé</b> du mois.',
    },
    'connexion': {'courriel': 'responsable@exemple.invalid',
                  'droits': ('Le droit sur les Présences', 'Le kiosque s\'ouvre depuis Odoo, sur l\'appareil du site.')},
    'ecran': ECRAN,
    'vues_initiales': {'odoo': 'v-pres'},
    'etapes': [
        {'titre': 'Au kiosque : son nom',
         'texte': 'Le kiosque, en sélection manuelle : le salarié choisit son nom.',
         'voix': "Le kiosque reste ouvert sur un appareil partagé, sans session Odoo. Le salarié choisit "
                 "l'identification manuelle, puis son nom. Son adresse se garde comme un mot de passe.",
         'gestes': [montrer('#ki-accueil', y=0, d=0.01), montrer('#kiosque', y=0, d=0.5), pause(0.8), anneau('#ki-accueil .ki-texte', d=1.4),
                    clic('#ki-manuel'), cacher('#ki-accueil', d=0.2), montrer('#ki-liste', y=10, d=0.3),
                    pause(0.4), survol('#ks-%d' % SAL, decale=0.3), clic('#ks-%d' % SAL, fx=0.4)]},
        {'titre': 'Son code personnel',
         'texte': 'Un code faux est refusé ; le bon code enregistre l\'arrivée.',
         'voix': "Il tape son code personnel. Un code faux est refusé. Avec le bon code, l'arrivée est enregistrée, "
                 "et le kiosque revient à l'accueil après une dizaine de secondes. Au départ, même geste : même "
                 "nom, même code. Le code se change s'il a circulé.",
         'gestes': [cacher('#ki-liste', d=0.2), montrer('#ki-code', y=10, d=0.3), *taper(4), pause(0.3),
                    montrer('#ki-refus', y=0, d=0.25), pause(0.6), *vider(), cacher('#ki-refus', d=0.2),
                    *[g for n, c in enumerate('3816') for g in (clic('#kp-%s' % c, d=0.3),
                                                                 classe('#kd-%d' % n, ajouter=['plein']))],
                    cacher('#ki-code', d=0.2), montrer('#ki-ok', y=10, d=0.35), anneau('#ki-ok .ki-message', d=1.6)]},
        {'titre': 'La présence saisie par le responsable',
         'texte': 'Arrivée 07:30, départ 18:30 : 10 heures travaillées, 2 heures supplémentaires à approuver.',
         'voix': "Sur un chantier sans kiosque, le responsable saisit la présence de son équipe. Arrivée à sept "
                 "heures trente, départ à dix-huit heures trente : dix heures travaillées, dont deux heures "
                 "supplémentaires, à approuver.",
         'gestes': [cacher('#kiosque', d=0.35), pause(0.3), anneau('#v-pres-feuille .o-champs', d=1.6),
                    anneau('#p-heures', d=1.3), anneau('#p-sup', d=1.5), clic('#p-enreg'), pause(0.3)]},
        {'titre': 'Approuver les heures supplémentaires',
         'texte': 'Le responsable approuve ou refuse ; un refus n\'écarte que les heures supplémentaires.',
         'voix': "Le responsable approuve les heures qu'il a constatées, ou les refuse : la journée reste due. "
                 "Personne ne valide ses propres heures. Chaque mois, le service R H transmet le relevé des heures "
                 "approuvées.",
         'gestes': [vue('v-sup', decale=0.1), pause(0.2), clic('#h-1-case', d=0.5), classe('#h-1', ajouter=['coche']),
                    clic('#h-approuver'), etat('#h-1-st', 'Approuvé', 'fait'),
                    texte('#h-1-val', '02:00', avec=True), classe('#h-1', retirer=['coche']),
                    anneau('#h-1-val', d=1.0), anneau('#h-1-st', d=1.0),
                    clic('#h-2-case', d=0.5), classe('#h-2', ajouter=['coche']), clic('#h-refuser'),
                    etat('#h-2-st', 'Refusé', 'rejete'), classe('#h-2', retirer=['coche']), anneau('#h-2', d=1.6)]},
    ],
    'retenir': {
        'regle': 'Une heure supplémentaire compte seulement si le responsable l\'a approuvée.',
        'sous': 'Kiosque et validation : choix provisoires CP-30 et CP-31, à valider ; kiosque pas encore en service.',
        'puces': [
            'Le code personnel : chiffres seulement, ni date de naissance ni matricule, remis individuellement.',
            'L\'adresse du kiosque se garde comme un mot de passe : ni copiée, ni photographiée, ni envoyée.',
            'Une absence ne se traite jamais par un refus de pointage, mais par une demande de congé.',
        ],
    },
    'voix': {
        'ouverture': "Pointer au kiosque des présences : arrivées, départs, et heures supplémentaires validées par "
                     "le responsable.",
        'poste': "Les salariés pointent au kiosque ; les responsables approuvent les heures supplémentaires ; le "
                 "service R H tient le relevé.",
        'circuit': "Les présences servent aux heures supplémentaires. Le salaire de base reste payé selon "
                   "l'horaire de travail.",
        'connexion': 'Connectez-vous à Odoo avec votre adresse imèl et votre mot de passe.',
        'retenir': "Retenez-le : une heure supplémentaire non approuvée ne compte pas. Et l'adresse du kiosque "
                   "se garde comme un mot de passe.",
        'fin': 'Le détail : guide des valideurs et du recruteur, section trois.',
    },
    'vignette': {'etape': 2, 'apres': 6.0},
}
