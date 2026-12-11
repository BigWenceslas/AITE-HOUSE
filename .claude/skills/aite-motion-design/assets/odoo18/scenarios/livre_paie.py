# -*- coding: utf-8 -*-
"""04 — Imprimer le livre de paie.

Sources (rien d'inventé ; libellé → source dans BRIEF.md, vidéo 04) :
- paie/livre/report_livre_paie.xml : « LIVRE DE PAIE », « Montants en francs CFA », « NIU : », « Période … »,
  « Lot : … », « Bulletins sélectionnés : … », « N bulletin(s) », bandeau « Document provisoire : N bulletin(s)
  non validé(s). », colonnes (« Matricule », « Salarié », « Jours payés », « Salaire de base », « Salaire brut »,
  « Cotisations salariales CNPS », « IRPP », « CAC », « RAV », « TDL », « CFC salarial », « Autres retenues »,
  « Net à payer », « Charges patronales », « Coût employeur »), ligne « Total <société> (N bulletin(s)) », note
  « * », pied de page (« Livre de paie — <société> — période … », « Document provisoire — Document de travail —
  format à valider par votre comptable », « Page X / Y ») ;
- paie/appliquer_livre_paie.py:49-57 : nom du rapport « Livre de paie CSI SARL », noms des fichiers PDF
  (« Livre de paie MM-AAAA », « Livre de paie MM-AAAA - lot <id> ») ;
- guide de recette R22 ; guide du gestionnaire de paie §5.2 (livre provisoire depuis la liste, « * », comparaison au
  mois précédent, second contrôle) et §7.3 (livre définitif depuis le lot, transmis au comptable).
Libellés standard d'Odoo non attestés : ECARTS.md. Données fictives : demo.py (montants : demo.detail).
"""

import demo
from demo import montant as m
from ecrans import (apercu_pdf, cell_puce, champ, e, fenetre, lien, menu_deroulant, num, page_paysage, vue_fiche,
                    vue_liste)
from moteur import anneau, cacher, clic, cocher, curseur, defiler, montrer, pause, survol, texte, vue

DU_LOT = [r for r, _, lot, _, _, _ in demo.BULLETINS if lot == demo.LOT]       # onze bulletins
COLS = [('jours', 'Jours payés'), ('base', 'Salaire de base'), ('brut', 'Salaire brut'),
        ('cnps', 'Cotisations salariales CNPS'), ('irpp', 'IRPP'), ('cac', 'CAC'), ('rav', 'RAV'), ('tdl', 'TDL'),
        ('cfc', 'CFC salarial'), ('autres', 'Autres retenues'), ('net', 'Net à payer'),
        ('charges', 'Charges patronales'), ('cout', 'Coût employeur')]


def ident(ref):
    return 'b-' + ref.split('/')[1]


# -- Avant la validation : les bulletins du lot sont « En attente »
def ligne_bulletin(ref):
    b = demo.bulletin(ref)
    return {'id': ident(ref), 'cellules': [lien(ref), b['nom'], b['lot'], num(m(b['brut'])), num(m(b['net'])),
                                           cell_puce('En attente', 'attente')]}


MENU_IMPRIMER = menu_deroulant('v-liste-menu', [
    ('i-bulletin', 'Bulletin de paie CSI SARL', 'imprimer'),
    ('i-livre', 'Livre de paie CSI SARL', 'imprimer'),
    ('i-etat', 'CSI SIRH État DIPE (contrôle)', 'imprimer')], gauche=560, haut=84, largeur=600)

LISTE = vue_liste(
    'v-liste', ['Fiches de paie'],
    [('Référence', '170px'), ('Salarié', '1fr'), ('Lot', '320px'), ('Salaire brut', '180px', 'num'),
     ('Salaire net', '180px', 'num'), ('État', '150px')],
    [ligne_bulletin(r) for r in DU_LOT], pager='1-11 / 11', initiale=True, menus=MENU_IMPRIMER, serre=True)


def livre(prefixe, en_tete_lot, provisoire):
    """Le livre de paie de CSI SARL (gabarit report_livre_paie.xml), A4 paysage."""
    lignes = []
    for ref in sorted(DU_LOT, key=lambda r: demo.bulletin(r)['matricule']):
        b, d = demo.bulletin(ref), demo.detail(ref)
        cellules = ''.join('<td class="m">%s</td>' % (str(d[k]) if k == 'jours' else m(d[k])) for k, _ in COLS)
        lignes.append('<tr id="%s-%s"><td>%s</td><td>%s</td>%s</tr>' % (prefixe, ident(ref), e(b['matricule']),
                                                                       e(b['nom']), cellules))
    tot = {k: sum(demo.detail(r)[k] for r in DU_LOT) for k, _ in COLS}
    total = ('<tr class="tot" id="%s-total"><td colspan="2">Total %s (%d bulletin(s))</td>%s</tr>'
             % (prefixe, e(demo.SOCIETE), len(DU_LOT),
                ''.join('<td class="m">%s</td>' % (str(tot[k]) if k == 'jours' else m(tot[k])) for k, _ in COLS)))
    alerte = ('<div class="lp-alerte" id="%s-alerte">Document provisoire : %d bulletin(s) non validé(s).</div>'
              % (prefixe, len(DU_LOT))) if provisoire else ''
    contenu = (
        '<div class="ent"><div><div class="lp-titre">LIVRE DE PAIE</div><div>Montants en francs CFA</div></div>'
        '<div><b>%s</b><div>NIU : X999999999999X</div></div>'
        '<div id="%s-ent"><div>Période du %s au %s</div><div>%s</div><div>%d bulletin(s)</div></div></div>%s'
        '<table><tr><th>Matricule</th><th>Salarié</th>%s</tr>%s%s</table>'
        '<div class="lp-note">Jours payés : jours prévus au contrat, diminués au prorata des heures non payées '
        '(absences, jours hors contrat). Coût employeur : salaire brut et charges patronales.</div>'
        '<div class="lp-pied" id="%s-pied"><span>Livre de paie — %s — période du %s au %s<br><i>%sDocument de '
        'travail — format à valider par votre comptable</i></span><span>Page 1 / 1</span></div>'
        % (e(demo.SOCIETE), prefixe, demo.PERIODE[0], demo.PERIODE[1], e(en_tete_lot), len(DU_LOT), alerte,
           ''.join('<th>%s</th>' % e(lib) for _, lib in COLS), ''.join(lignes), total, prefixe, e(demo.SOCIETE),
           demo.PERIODE[0], demo.PERIODE[1], 'Document provisoire — ' if provisoire else ''))
    return page_paysage(prefixe, contenu)


PDF_1 = apercu_pdf('pdf', 'Livre de paie 11-2026.pdf',
                   livre('lv1', 'Bulletins sélectionnés : ' + demo.LOT, provisoire=True))
PDF_2 = apercu_pdf('pdf2', 'Livre de paie 11-2026 - lot 120.pdf', livre('lv2', 'Lot : ' + demo.LOT, provisoire=False))

# -- Après la validation : le lot, son menu (roue dentée) et l'impression du livre définitif
LOTS = vue_liste(
    'v-lots', ['Lots'], [('Nom', '1fr'), ('Période', '420px'), ('Société', '260px'), ('État', '170px')],
    [{'id': 'lot-1', 'cellules': [lien(demo.LOT), '01/11/2026 → 30/11/2026', demo.SOCIETE, cell_puce('Fait', 'fait')]},
     {'id': 'lot-2', 'cellules': [lien(demo.LOTS_PRECEDENTS[0]), '01/10/2026 → 31/10/2026', demo.SOCIETE,
                                  cell_puce('Fait', 'fait')]}], pager='1-2 / 2')
MENU_LOT = menu_deroulant('v-lot-menu', [
    ('f-livre', 'Livre de paie CSI SARL', 'imprimer'), None,
    ('f-c04', 'CSI SIRH : produire le DIPE C04 (lots)', None),
    ('f-envoi', 'CSI SIRH : envoyer les bulletins du lot par e-mail', 'enveloppe')], gauche=535, haut=84, largeur=700)
FICHE_LOT = vue_fiche('v-lot', ['Lots', demo.LOT], demo.LOT,
                      [champ('Période', '%s → %s' % demo.PERIODE), champ('Société', demo.SOCIETE)], menus=MENU_LOT)

ECRAN = fenetre('Paie', ['Tableau de bord', 'Fiches de paie', 'Entrées de travail', 'Rapports', 'Configuration'],
                [LISTE, LOTS, FICHE_LOT], demo.SOCIETE, 'M', calques=PDF_1 + PDF_2)


def tout_cocher():
    gestes = [clic('#v-liste-tout', d=0.6), cocher('#v-liste-tout', avec=True, decale=0.65)]
    for r in DU_LOT:
        gestes.append(cocher('#' + ident(r), avec=True))
    gestes += [montrer('#v-liste-sel', y=0, d=0.3, avec=True, decale=0.7),
               texte('#v-liste-nb', '11 sélectionnés', avec=True, decale=0.7)]
    return gestes


SCENARIO = {
    'slug': '04-livre-paie',
    'profil': 'livre_paie',
    'titre': 'Imprimer le livre de paie',
    'kicker': 'Guide vidéo · Paie',
    'mission': 'Une ligne par bulletin et une ligne de total : contrôler le mois, puis le transmettre au comptable.',
    'guide': 'Guide du gestionnaire de paie, § 5.2 et § 7.3',
    'cartes': [
        ('Provisoire', 'Avant la validation : imprimé depuis la liste, il porte « Document provisoire ».'),
        ('Un contrôle', 'Un net marqué « * » diffère du brut diminué des retenues : bulletin à recalculer.'),
        ('Définitif', 'Après la validation : imprimé depuis le lot, il reprend les bulletins validés ou payés.'),
    ],
    'poste': [
        ('À quoi elle sert', 'Imprimer le rapport « Livre de paie CSI SARL », en A4 paysage'),
        ("Qui s'en sert", 'Le gestionnaire de paie ; le responsable paie pour le second contrôle'),
        ("Ce qu'il faut avant", 'Les bulletins du lot calculés'),
        ('Ce qui en sort', 'Un livre par société : une ligne par bulletin, une ligne de total par colonne'),
    ],
    'circuit': {
        'actifs': ['livre'], 'lies': ['paie', 'compta'],
        'note': 'Le <b>livre de paie</b> réunit les bulletins du <b>lot</b> : provisoire pour le contrôle, '
                'définitif pour le <b>comptable</b>.',
    },
    'connexion': {'courriel': demo.GESTIONNAIRE_COURRIEL},
    'ecran': ECRAN,
    'vues_initiales': {'odoo': 'v-liste'},
    'etapes': [
        {'titre': 'Cocher les bulletins du lot',
         'texte': 'Paie > Fiches de paie, filtrées sur le lot : cochez ses bulletins, encore en attente.',
         'voix': "Avant la validation, dans Fiches de paie, cochez les bulletins du lot. Ici, onze bulletins, "
                 "encore en attente.",
         'gestes': [anneau('#v-liste-cp .o-fil', d=0.9), *tout_cocher(), pause(0.4), anneau('#b-0422 .puce', d=1.4)]},
        {'titre': 'Le livre provisoire',
         'texte': 'Imprimer > « Livre de paie CSI SARL » : A4 paysage, « Document provisoire ».',
         'voix': "Ouvrez Imprimer, puis le livre de paie. Il sort en A quatre paysage, avec la mention document "
                 "provisoire, tant qu'un bulletin n'est pas validé.",
         'gestes': [clic('#v-liste-imprimer', fx=0.5), montrer('#v-liste-menu', y=-8, d=0.25, decale=0.05),
                    survol('#i-livre', decale=0.35), clic('#i-livre', fx=0.35), cacher('#v-liste-menu', d=0.2),
                    montrer('#pdf', y=0, d=0.45, decale=0.2), pause(0.4), anneau('#lv1-ent', d=1.4),
                    anneau('#lv1-alerte', d=1.8)]},
        {'titre': 'Contrôler le livre',
         'texte': 'Une ligne par bulletin, une ligne de total par colonne ; aucun net marqué « * ».',
         'voix': "Une ligne par bulletin, une ligne de total par colonne. Aucun net ne doit être marqué d'une "
                 "étoile. Comparez au mois précédent, puis faites relire par votre responsable paie.",
         'gestes': [anneau('#lv1-b-0415', d=1.6), defiler('#pdf-defil', -160, d=0.8), anneau('#lv1-total', d=2.0),
                    anneau('#lv1-pied', d=1.8), pause(0.4)]},
        {'titre': 'Le livre définitif, depuis le lot',
         'texte': 'Après la validation : ouvrez le lot, puis Imprimer > « Livre de paie CSI SARL ».',
         'voix': "Après la validation, ouvrez le lot, puis imprimez le livre de paie. Il reprend les bulletins "
                 "validés ou payés, sans la mention provisoire, avec une ligne de total par société. Transmettez-le à "
                 "votre comptable, avec la liste de clôture du mois.",
         'gestes': [cacher('#pdf', d=0.3), vue('v-lots', decale=0.1), pause(0.1), clic('#lot-1', fx=0.12),
                    vue('v-lot'), pause(0.1), clic('#v-lot-engrenage', decale=0.1),
                    montrer('#v-lot-menu', y=-8, d=0.25, decale=0.05), survol('#f-livre', decale=0.35),
                    clic('#f-livre', fx=0.35), cacher('#v-lot-menu', d=0.2), montrer('#pdf2', y=0, d=0.45, decale=0.2),
                    pause(0.3), anneau('#lv2-ent', d=1.8), defiler('#pdf2-defil', -160, d=0.8),
                    anneau('#lv2-pied', d=1.6)]},
    ],
    'retenir': {
        'regle': 'Contrôlez le livre provisoire avant de valider ; transmettez le livre définitif au comptable.',
        'sous': 'Format du livre à valider par votre comptable.',
        'puces': [
            'Avant la validation, imprimez-le depuis la liste des bulletins : depuis le lot, il serait vide.',
            'Un net marqué « * » : bulletin à recalculer ou à vérifier.',
            'Conservez bulletins, livre de paie et DIPE au moins 10 ans (CP-48, durée à confirmer).',
        ],
    },
    'voix': {
        'ouverture': "Imprimer le livre de paie : une ligne par bulletin, une ligne de total, pour contrôler le mois, "
                     "puis le transmettre au comptable.",
        'poste': "Le gestionnaire de paie l'imprime avant la validation pour contrôler, puis après pour le comptable.",
        'circuit': "Le livre de paie réunit les bulletins du lot. Provisoire, il sert au contrôle ; définitif, il "
                   "part à la comptabilité.",
        'connexion': 'Connectez-vous à Odoo avec votre adresse imèl et votre mot de passe.',
        'retenir': "Retenez-le : le livre provisoire se contrôle avant de valider. Le livre définitif, imprimé "
                   "depuis le lot, va au comptable.",
        'fin': 'Le détail : guide du gestionnaire de paie, sections cinq point deux et sept point trois.',
    },
    'vignette': {'etape': 2, 'apres': 6.5},
}
