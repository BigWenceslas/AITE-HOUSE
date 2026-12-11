# -*- coding: utf-8 -*-
"""07 — Suivre une candidature.

Sources (rien d'inventé ; libellé → source dans BRIEF.md, vidéo 07) :
- paie/recrutement.py:64-148 : les six étapes (« Nouvelle candidature », « Présélection », « Entretien RH »,
  « Entretien technique ou test », « Proposition », « Embauché », repliée), les sept motifs de refus, les deux
  modèles d'e-mail (« CSI SIRH : accusé de réception de candidature », « CSI SIRH : réponse négative à une
  candidature »), leur objet (« Votre candidature chez <société> ») et leur corps ;
- paie/appliquer_recrutement.py ; guide de recette R23 et R27 ;
- guide des valideurs et du recruteur §4 (six étapes communes, glisser d'une colonne à l'autre, accusé de réception
  automatique si le candidat a donné une adresse e-mail, refus avec un motif, e-mail proposé pour trois motifs,
  candidature archivée ; embauche : fiche de l'employé créée depuis la candidature).
Libellés standard d'Odoo non attestés (menus, champs de la candidature, assistant de refus) : ECARTS.md.
Données fictives : candidats et adresses inventés (exemple.invalid), poste repris des emplois de demo.py.
"""

import demo
from ecrans import (assistant, bouton, carte_kanban, champ, e, entree, etats, fenetre, menu_deroulant, messagerie,
                    vue_fiche, vue_kanban)
from moteur import (anneau, animer, cacher, choisir, classe, clic, curseur, etat, fermer, montrer, ouvrir, pause,
                    survol, vue)

POSTE = 'Chef de chantier'
ETAPES = ['Nouvelle candidature', 'Présélection', 'Entretien RH', 'Entretien technique ou test', 'Proposition',
          'Embauché']
MOTIFS = [('mo-1', 'Profil ne correspondant pas au poste'), ('mo-2', 'Poste déjà pourvu'),
          ('mo-3', 'Candidature incomplète ou reçue hors délai'), ('mo-4', 'Proposition refusée par le candidat'),
          ('mo-5', 'Désistement du candidat'), ('mo-6', 'Candidature en double'),
          ('mo-7', 'Candidature non sérieuse ou indésirable')]
# Candidats fictifs (noms inventés, cherchés dans exports/ : aucune occurrence)
NOUVEAU = 'Yannick Ondoa'
NOUVEAU_COURRIEL = 'y.ondoa@exemple.invalid'
REFUSE = 'Paul Nanga'

KANBAN = vue_kanban('v-kanban', [POSTE], [
    ('k-1', ETAPES[0], carte_kanban('c-nouveau', NOUVEAU, POSTE).replace('class="k-carte"', 'class="k-carte masque"'),
     False),
    ('k-2', ETAPES[1], carte_kanban('c-ekwalla', 'Martine Ekwalla', POSTE) + carte_kanban('c-nanga', REFUSE, POSTE),
     False),
    ('k-3', ETAPES[2], carte_kanban('c-mvogo', 'Sandrine Mvogo', POSTE), False),
    ('k-4', ETAPES[3], carte_kanban('c-kamga', 'Arnaud Kamga', POSTE), False),
    ('k-5', ETAPES[4], '', False),
    ('k-6', ETAPES[5], '', True)], initiale=True)

# -- La candidature refusée : sa fiche et l'assistant de refus
FICHE = vue_fiche(
    'v-cand', [POSTE, REFUSE], REFUSE,
    [champ('Poste', POSTE), champ('Société', demo.SOCIETE), champ('E-mail', 'p.nanga@exemple.invalid')],
    boutons=bouton('cand-refuser', 'Refuser', 'secondaire'),
    barre_etats=etats(ETAPES[:5], 'Présélection'))
MENU_MOTIFS = menu_deroulant('mo-liste', [(i, l, None) for i, l in MOTIFS], gauche=550, haut=300, largeur=640).replace(
    'class="o-menu masque"', 'class="o-menu compact masque"').replace('style="', 'data-layout-allow-overlap data-layout-allow-occlusion style="z-index:40;')
REFUS = assistant('refus', 'Refuser', (
    '<div class="champ"><span class="l">Motif</span>%s</div>'
    '<div class="champ masque" id="refus-modele"><span class="l">Modèle</span><span class="v">'
    'CSI SIRH : réponse négative à une candidature</span></div><div style="height:300px"></div>%s'
    % (entree('refus-motif', '', classe='entree champ-v'), '')),
    [('refus-ok', 'Refuser', 'primaire'), ('refus-annuler', 'Annuler', 'secondaire')], haut=150)

# -- L'accusé de réception reçu par le candidat (texte du modèle, paie/recrutement.py)
CORPS = ('<p>Bonjour %s,</p><p>Nous avons bien reçu votre candidature au poste de %s et nous vous remercions de '
         "l'intérêt que vous portez à %s.</p><p>Votre dossier va être étudié avec attention. Si votre profil "
         'correspond à nos besoins, nous vous contacterons pour la suite de la sélection.</p>'
         '<p>Cordialement,<br>Le service des ressources humaines<br>%s</p>'
         % (e(NOUVEAU), e(POSTE), e(demo.SOCIETE), e(demo.SOCIETE)))
MAIL = messagerie('mail', 'Boîte de réception', 'Votre candidature chez %s' % demo.SOCIETE, demo.SOCIETE,
                  demo.SOCIETE_COURRIEL, NOUVEAU_COURRIEL, CORPS, [], initiale='C')

ECRAN = fenetre('Recrutement', ['Configuration'], [KANBAN, FICHE], demo.SOCIETE, 'R', calques=REFUS + MENU_MOTIFS + MAIL)

PAS = 308        # largeur d'une colonne et de son écart (kanban)

SCENARIO = {
    'slug': '07-recrutement',
    'profil': 'recrutement',
    'titre': 'Suivre une candidature',
    'kicker': 'Guide vidéo · Recrutement',
    'mission': 'De la réception de la candidature à la fiche de l\'employé, en six étapes communes à tous les postes.',
    'guide': 'Guide des valideurs et du recruteur, § 4',
    'cartes': [
        ('Six étapes', 'De « Nouvelle candidature » à « Embauché », les mêmes pour tous les postes.'),
        ('Un accusé de réception', 'Il part automatiquement si le candidat a donné une adresse e-mail.'),
        ('Un refus motivé', 'Sept motifs ; pour trois d\'entre eux, Odoo propose la réponse négative.'),
    ],
    'poste': [
        ('À quoi elle sert', 'Suivre chaque candidature d\'un poste, étape par étape'),
        ("Qui s'en sert", 'Le recruteur ; l\'évaluateur du poste ; la direction pour la proposition'),
        ("Ce qu'il faut avant", 'Un poste ouvert ; le recruteur et les évaluateurs désignés'),
        ('Ce qui en sort', 'Une candidature archivée avec son motif, ou la fiche de l\'employé'),
    ],
    'circuit': {
        'actifs': ['recrutement'], 'lies': ['paie'],
        'note': 'Le <b>recrutement</b> se termine par la <b>fiche de l\'employé</b>, créée depuis la candidature ; '
                'le service RH la complète, puis saisit le contrat.',
    },
    'connexion': {'courriel': 'recruteur@exemple.invalid',
                  'droits': ('Le droit sur le Recrutement', 'Les candidatures ne sont lisibles que par les personnes '
                                                            'qui en ont besoin.')},
    'ecran': ECRAN,
    'vues_initiales': {'odoo': 'v-kanban'},
    'etapes': [
        {'titre': 'Six étapes',
         'texte': 'Les candidatures du poste, par étape ; « Embauché » est repliée.',
         'voix': "Les candidatures d'un poste se rangent en six étapes : nouvelle candidature, présélection, "
                 "entretien R H, entretien technique ou test, proposition, et embauché.",
         'gestes': [anneau('#k-1 .k-titre', d=0.9), anneau('#k-2 .k-titre', d=0.9), anneau('#k-3 .k-titre', d=0.9),
                    anneau('#k-4 .k-titre', d=1.0), anneau('#k-5 .k-titre', d=0.9), anneau('#k-6', d=1.0)]},
        {'titre': "L'accusé de réception",
         'texte': 'Une nouvelle candidature reçoit « CSI SIRH : accusé de réception de candidature ».',
         'voix': "Une nouvelle candidature arrive dans la première colonne. Si le candidat a donné une adresse "
                 "imèl, l'accusé de réception part automatiquement.",
         'gestes': [clic('#v-kanban-nouveau'), montrer('#c-nouveau', y=-10, d=0.4, decale=0.2), pause(0.4),
                    anneau('#c-nouveau', d=1.2), montrer('#mail', y=0, d=0.45, decale=0.3), pause(0.3),
                    anneau('#mail-objet', d=1.4), anneau('#mail .mail-texte', d=2.4), cacher('#mail', d=0.3)]},
        {'titre': 'Faire avancer la candidature',
         'texte': 'Glissez la carte vers la colonne suivante.',
         'voix': "La candidature avance en glissant sa carte d'une colonne à l'autre. La consigne de chaque étape "
                 "est affichée dans Odoo.",
         'gestes': [curseur('#c-ekwalla', fx=0.4, d=0.7), classe('#k-3', ajouter=['vise']),
                    animer('#c-ekwalla', {'x': 0, 'y': 0, 'rotation': 0}, {'x': PAS, 'y': 134, 'rotation': 2}, d=1.1),
                    curseur('#k-3', fx=0.45, fy=0.3, d=1.1, avec=True),
                    animer('#c-ekwalla', {'rotation': 2}, {'rotation': 0}, d=0.2),
                    classe('#k-3', retirer=['vise']), pause(0.8)]},
        {'titre': 'Refuser avec un motif',
         'texte': '« Poste déjà pourvu » : Odoo propose « CSI SIRH : réponse négative à une candidature ».',
         'voix': "Pour refuser, choisissez l'un des sept motifs. Pour trois d'entre eux, Odoo propose l'imèl de "
                 "réponse négative ; pour les autres, aucun imèl n'est proposé. Confirmez : la candidature est "
                 "archivée avec son motif, et reste consultable.",
         'gestes': [clic('#c-nanga', fx=0.3), vue('v-cand'), pause(0.2), clic('#cand-refuser'), ouvrir('refus'),
                    clic('#refus-motif', fx=0.3), montrer('#mo-liste', y=-8, d=0.25), anneau('#mo-liste', d=1.6),
                    survol('#mo-2', decale=0.1), clic('#mo-2', fx=0.3), cacher('#mo-liste', d=0.2),
                    choisir('refus-motif', 'Poste déjà pourvu'), montrer('#refus-modele', y=6, d=0.3),
                    anneau('#refus-modele', d=1.8), clic('#refus-ok'), fermer('refus'), pause(0.4)]},
    ],
    'retenir': {
        'regle': 'Une candidature avance étape par étape ; un refus se fait toujours avec un motif.',
        'sous': 'Paramétrage proposé le 29/11/2026, à valider par la direction de CSI SARL.',
        'puces': [
            'Choisissez l\'un des sept motifs : les motifs standard d\'Odoo restent proposés à côté.',
            'Embauché : le recruteur crée la fiche de l\'employé depuis la candidature ; le service RH la complète.',
            'Notez dans la candidature les seuls faits utiles au recrutement.',
        ],
    },
    'voix': {
        'ouverture': "Suivre une candidature : de sa réception à la fiche de l'employé, en six étapes.",
        'poste': "Le recruteur suit les candidatures de chaque poste, avec l'évaluateur du poste et la direction.",
        'circuit': "Le recrutement se termine par la fiche de l'employé, que le service R H complète avant le contrat.",
        'connexion': 'Connectez-vous à Odoo avec votre adresse imèl et votre mot de passe.',
        'retenir': "Retenez-le : une candidature avance étape par étape, et tout refus porte un motif.",
        'fin': 'Le détail : guide des valideurs et du recruteur, section quatre.',
    },
    'vignette': {'etape': 1, 'apres': 5.0},
}
