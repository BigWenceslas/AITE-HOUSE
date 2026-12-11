# -*- coding: utf-8 -*-
"""Les écrans d'Odoo 18 rejoués en HTML pour les guides vidéo du SIRH CSI SARL.

Aucune capture d'écran dans les vidéos : chaque écran est reconstruit avec
l'apparence d'Odoo 18 Enterprise (barre supérieure, fil d'Ariane, liste, fiche,
menu Actions, notification) et les libellés relevés dans le dépôt (code des
actions, modèles d'e-mail, gabarits QWeb, guides de recette et de formation).
Un libellé standard d'Odoo qui n'est attesté par aucune source du dépôt est
signalé dans ``ECARTS.md``, à vérifier sur la base de test.

Les composants sont génériques : toute la série les réutilise. Chaque
fonction rend une chaîne HTML ; les identifiants posés sur les éléments
servent de cibles au curseur et aux gestes de la timeline, ils doivent être
uniques dans une vidéo. Les classes viennent de ``shared/sirh.css``.
"""

from html import escape as _e


def e(texte):
    """Échappe un texte destiné à l'écran."""
    return _e(str(texte), quote=True)


def _id(identifiant):
    return ' id="%s"' % identifiant if identifiant else ''


# --------------------------------------------------------------- icônes --
# Dessinées ici (aucune police d'icônes, aucun émoji) : trait 2 px, 24 × 24.

def _trait(chemins, couleur='currentColor', epaisseur=2):
    return ('<svg viewBox="0 0 24 24" fill="none" stroke="%s" stroke-width="%s" stroke-linecap="round" '
            'stroke-linejoin="round">%s</svg>' % (couleur, epaisseur, chemins))


ICONES = {
    'grille': '<svg viewBox="0 0 24 24" fill="#4B5563"><rect x="2" y="2" width="5" height="5" rx="1"/><rect x="9.5" y="2" width="5" height="5" rx="1"/><rect x="17" y="2" width="5" height="5" rx="1"/><rect x="2" y="9.5" width="5" height="5" rx="1"/><rect x="9.5" y="9.5" width="5" height="5" rx="1"/><rect x="17" y="9.5" width="5" height="5" rx="1"/><rect x="2" y="17" width="5" height="5" rx="1"/><rect x="9.5" y="17" width="5" height="5" rx="1"/><rect x="17" y="17" width="5" height="5" rx="1"/></svg>',
    'engrenage': _trait('<circle cx="12" cy="12" r="3.2"/><path d="M12 2.5v3M12 18.5v3M2.5 12h3M18.5 12h3M5.3 5.3l2.1 2.1M16.6 16.6l2.1 2.1M5.3 18.7l2.1-2.1M16.6 7.4l2.1-2.1"/>', '#4B5563'),
    'imprimer': _trait('<path d="M6 9V3h12v6"/><rect x="2.5" y="9" width="19" height="9" rx="2"/><path d="M6 14h12v7H6z"/>', '#374151'),
    'coche': '<svg viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="3.4" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>',
    'coche_scene': '<svg viewBox="0 0 24 24" fill="none" stroke="#2B1600" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>',
    'loupe': _trait('<circle cx="10.5" cy="10.5" r="7"/><path d="M16 16l5 5"/>', '#4B5563', 2.4),
    'enveloppe': _trait('<rect x="2.5" y="5" width="19" height="14" rx="2"/><path d="M3 6.5l9 6.5 9-6.5"/>'),
    'pdf': '<svg viewBox="0 0 24 24"><path d="M5 2h10l5 5v15H5z" fill="#D93025"/><path d="M15 2v5h5" fill="#F28B82"/><text x="12.5" y="17.5" text-anchor="middle" font-family="IBM Plex Sans, sans-serif" font-size="6.2" font-weight="700" fill="#fff">PDF</text></svg>',
    'telecharger': _trait('<path d="M12 3v12m0 0l-5-5m5 5l5-5M4 21h16"/>', '#F1F3F4', 2.4),
    'fichier': _trait('<path d="M14 2H6v20h12V6z"/><path d="M14 2v4h4M9 12h6M9 16h6"/>', '#374151'),
    'retour': _trait('<path d="M15 6l-6 6 6 6"/>', '#F1F3F4', 2.6),
    # modules du SIRH (carte des modules)
    'recrutement': _trait('<circle cx="9" cy="8" r="3.5"/><path d="M2.5 20c0-3.6 2.9-6 6.5-6s6.5 2.4 6.5 6"/><path d="M16.5 8.5h5M19 6v5"/>', '#fff'),
    'presences': _trait('<circle cx="12" cy="12" r="9.5"/><path d="M12 6.5V12l3.8 2.4"/>', '#fff'),
    'paie': _trait('<rect x="3" y="2.5" width="18" height="19" rx="2.5"/><path d="M7 7h10M7.5 12h1M11.5 12h1M15.5 12h1M7.5 16h1M11.5 16h1M15.5 16h1"/>', '#fff'),
    'bulletin': _trait('<path d="M14 2H6v20h12V6z"/><path d="M14 2v4h4M9 11h6M9 15h6M9 18h3"/>', '#fff'),
    'email': _trait('<rect x="2.5" y="5" width="19" height="14" rx="2"/><path d="M3 6.5l9 6.5 9-6.5"/>', '#fff'),
    'livre': _trait('<path d="M4 4.5A2.5 2.5 0 016.5 2H20v17H6.5A2.5 2.5 0 004 21.5z"/><path d="M4 19.5A2.5 2.5 0 016.5 17H20M8 7h8M8 11h6"/>', '#fff'),
    'dipe': _trait('<path d="M14 2H6v20h12V6z"/><path d="M14 2v4h4"/><circle cx="12" cy="14" r="3.2"/><path d="M10.3 16.8L9.5 21l2.5-1.4 2.5 1.4-.8-4.2"/>', '#fff'),
    'compta': _trait('<path d="M12 3v18M5 21h14M4 7h16M7 7l-3 7a3.2 3.2 0 006 0zM17 7l-3 7a3.2 3.2 0 006 0z"/>', '#fff'),
}


def icone(nom, classe='ico'):
    return '<span class="%s">%s</span>' % (classe, ICONES[nom]) if classe else ICONES[nom]


def curseur_svg():
    return ('<svg id="curseur-fleche" viewBox="0 0 32 32"><path d="M5 3l20 12-9 2.2L20.5 27l-4.2 2-4.4-9.6L5 25z" '
            'fill="#fff" stroke="#26102B" stroke-width="2" stroke-linejoin="round"/></svg>')


def logo_csi(identifiant=None):
    """Le nom de CSI SARL composé en texte : aucun fichier de logo du client."""
    return '<span class="logo-csi"%s><span class="c">CSI</span><span class="s">SARL</span></span>' % _id(identifiant)


# ---------------------------------------------------- éléments communs --

def puce(texte, genre='gris', identifiant=None):
    """Une pastille d'état (badge d'Odoo) : brouillon, attente, fait, annule, info, gris."""
    return '<span class="puce %s"%s>%s</span>' % (genre, _id(identifiant), e(texte))


def entree(identifiant, placeholder='', valeur='', classe='entree'):
    """Un champ de saisie : le texte indicatif s'efface quand la saisie commence."""
    ph = '<span class="ph" id="%s-ph">%s</span>' % (identifiant, e(placeholder))
    return ('<div class="%s" id="%s">%s<span class="val" id="%s-val">%s</span></div>'
            % (classe, identifiant, ph, identifiant, e(valeur)))


def case(identifiant=None, coche=False):
    """Une case à cocher d'Odoo (liste, champ booléen)."""
    return '<span class="case%s"%s>%s</span>' % (' coche' if coche else '', _id(identifiant), ICONES['coche'])


def bouton(identifiant, libelle, style='secondaire', ico=None):
    """Un bouton d'Odoo : primaire (violet), secondaire (gris), clair (contour)."""
    return '<span class="o-btn %s"%s>%s%s</span>' % (style, _id(identifiant), icone(ico) if ico else '', e(libelle))


# ------------------------------------------------------- fenêtre Odoo 18 --

def fenetre(app, menus, vues, societe, initiale, calques='', couleur_avatar='#7C5A8E'):
    """Le cadre d'Odoo 18 : barre supérieure (applications, nom de l'application,
    menus, société, avatar), puis le contenu où les vues s'empilent.

    ``calques`` : ce qui se pose par-dessus (notifications, assistants,
    messagerie du salarié), hors du contenu.
    """
    entrees = ''.join('<span class="menu">%s</span>' % e(m) for m in menus)
    return ('<div id="app"><div class="o-nav"><span class="grille">%s</span><span class="app">%s</span>%s'
            '<span class="droite"><span class="societe">%s</span><span class="avatar" style="background:%s">%s</span>'
            '</span></div><div class="o-contenu">%s</div>%s</div>'
            % (ICONES['grille'], e(app), entrees, e(societe), couleur_avatar, e(initiale), ''.join(vues), calques))


def _vue(identifiant, initiale, contenu, groupe='odoo'):
    return '<div class="vue%s" id="%s" data-groupe="%s">%s</div>' % (
        ' initiale' if initiale else '', identifiant, groupe, contenu)


def vue_libre(identifiant, contenu, initiale=False):
    """Une vue composée à la main avec les classes de ``shared/sirh.css``."""
    return _vue(identifiant, initiale, contenu)


def fil(elements, engrenage=False, identifiant=None):
    """Le fil d'Ariane : les parents en lien, le dernier en texte ; l'engrenage
    d'une fiche (menu des actions de l'enregistrement) en option."""
    morceaux = []
    for i, el in enumerate(elements):
        if i:
            morceaux.append('<span class="sep">/</span>')
        morceaux.append('<span class="%s">%s</span>' % ('ref' if i == len(elements) - 1 else 'parent', e(el)))
    if engrenage:
        morceaux.append('<span class="engrenage" id="%s-engrenage">%s</span>' % (identifiant, ICONES['engrenage']))
    return '<div class="o-fil">%s</div>' % ''.join(morceaux)


def menu_deroulant(identifiant, items, gauche=0, haut=0, largeur=None):
    """Un menu déroulant d'Odoo (Actions, Imprimer), masqué au départ.

    ``items`` : (identifiant, libellé, icône ou None), ou None pour un séparateur.
    Position relative au panneau de contrôle (``gauche``, ``haut`` en px).
    """
    lignes = []
    for it in items:
        if it is None:
            lignes.append('<div class="sep"></div>')
        else:
            ident, lib, ico = it
            lignes.append('<div class="it" id="%s">%s<span>%s</span></div>' % (ident, icone(ico) if ico else '', e(lib)))
    style = 'left:%dpx;top:%dpx;%s' % (gauche, haut, 'width:%dpx;' % largeur if largeur else '')
    return '<div class="o-menu masque" id="%s" style="%s">%s</div>' % (identifiant, style, ''.join(lignes))


def panneau(identifiant, elements_fil, nouveau=True, facettes=(), pager='', selection=False, menus='',
            engrenage=False):
    """Le panneau de contrôle d'Odoo 18 : « Nouveau », fil d'Ariane, barre de
    sélection (masquée tant que rien n'est coché), recherche, pagination.

    ``selection`` : la barre qui paraît quand des lignes sont cochées — le
    nombre (``#<id>-nb``), « Imprimer » (``#<id>-imprimer``) et « Actions »
    (``#<id>-actions``) ; groupe ``#<id>-sel``. ``menus`` : les menus
    déroulants (``menu_deroulant``), posés dans le panneau.
    """
    sel = ''
    if selection:
        sel = ('<div class="o-sel masque" id="%s-sel"><span class="nb" id="%s-nb">1 sélectionné</span>%s%s</div>'
               % (identifiant, identifiant, bouton(identifiant + '-imprimer', 'Imprimer', 'clair', 'imprimer'),
                  bouton(identifiant + '-actions', 'Actions', 'clair', 'engrenage')))
    rech = ''
    if facettes is not None:
        rech = '<div class="recherche"%s><span class="ico" style="width:24px;height:24px">%s</span>%s<span class="ph">Rechercher…</span></div>' % (
            _id(identifiant + '-recherche'), ICONES['loupe'],
            ''.join('<span class="facette"><span class="f"></span>%s ×</span>' % e(f) for f in facettes))
    return ('<div class="o-cp" id="%s-cp">%s%s%s%s<span class="pager">%s</span>%s</div>'
            % (identifiant, bouton(identifiant + '-nouveau', 'Nouveau', 'primaire') if nouveau else '',
               fil(elements_fil, engrenage, identifiant), sel, rech, e(pager), menus))


def vue_liste(identifiant, elements_fil, colonnes, lignes, cases=True, facettes=(), pager='', initiale=False,
              nouveau=True, menus='', pied=None, serre=False, boutons=''):
    """Une vue liste d'Odoo 18, avec cases à cocher et barre de sélection.

    ``colonnes`` : (libellé, largeur CSS, 'num' pour aligner à droite ou '') ;
    ``lignes`` : dict avec ``id`` et ``cellules`` (texte, ou tuple (html,) déjà
    composé) ; chaque ligne reçoit sa case ``#<id ligne>-case``. ``pied`` :
    cellules de la ligne des totaux. ``serre`` : lignes plus basses (une liste
    longue tient dans la fenêtre). ``boutons`` : boutons posés après la
    recherche (« Régénérer les entrées de travail »…).
    """
    gabarit = ('40px ' if cases else '') + ' '.join(c[1] for c in colonnes)
    tete = '<div class="tete" style="grid-template-columns:%s">%s%s</div>' % (
        gabarit, case(identifiant + '-tout') if cases else '',
        ''.join('<span class="ell%s">%s</span>' % (' num' if len(c) > 2 and c[2] == 'num' else '', e(c[0]))
                for c in colonnes))
    corps = []
    for ligne in lignes:
        cellules = [case(ligne['id'] + '-case')] if cases else []
        for c in ligne['cellules']:
            cellules.append(c[0] if isinstance(c, tuple) else '<span class="ell">%s</span>' % e(c))
        corps.append('<div class="ligne%s" id="%s" style="grid-template-columns:%s">%s</div>' % (
            (' ' + ligne['classe']) if ligne.get('classe') else '', ligne['id'], gabarit, ''.join(cellules)))
    total = ''
    if pied:
        total = '<div class="pied" style="grid-template-columns:%s">%s%s</div>' % (
            gabarit, '<span></span>' if cases else '',
            ''.join(c[0] if isinstance(c, tuple) else '<span>%s</span>' % e(c) for c in pied))
    contenu = (panneau(identifiant, elements_fil, nouveau, facettes, pager, selection=cases, menus=menus + boutons)
               + '<div class="liste%s">%s%s%s</div>' % (' serre' if serre else '', tete, ''.join(corps), total))
    return _vue(identifiant, initiale, contenu)


def lien(texte):
    return ('<span class="lien ell">%s</span>' % e(texte),)


def num(texte):
    return ('<span class="num">%s</span>' % e(texte),)


def cell_puce(texte, genre, identifiant=None):
    return ('<span>%s</span>' % puce(texte, genre, identifiant),)


# ----------------------------------------------------------------- fiche --

def champ(libelle, valeur, identifiant=None, lien_=False):
    return '<div class="champ"><span class="l">%s</span><span class="v%s"%s>%s</span></div>' % (
        e(libelle), ' lien' if lien_ else '', _id(identifiant), e(valeur))


def etats(libelles, actif):
    """La barre d'états d'une fiche (en flèches, à droite de la bande)."""
    return '<div class="o-etats">%s</div>' % ''.join(
        '<span class="et%s">%s</span>' % (' actif' if l == actif else '', e(l)) for l in libelles)


def message(identifiant, auteur, initiale, quand, texte, note=True, couleur='#7C5A8E'):
    """Un message de l'historique (chatter) d'un enregistrement."""
    return ('<div class="o-msg%s"%s><span class="av" style="background:%s">%s</span><div>'
            '<div class="tete"><b>%s</b>%s</div><div class="texte">%s</div></div></div>'
            % (' note' if note else '', _id(identifiant), couleur, e(initiale), e(auteur), e(quand), e(texte)))


def vue_fiche(identifiant, elements_fil, titre, champs, boutons='', barre_etats='', sous_titre='', colonnes=2,
              onglets=(), chatter='', initiale=False, nouveau=True, menus='', suite='', onglet_actif=0):
    """Une fiche d'Odoo 18 : panneau (fil d'Ariane et engrenage), bande de
    boutons et barre d'états, feuille (titre, champs, onglets), historique à
    droite. ``chatter`` : les messages (``message``), du plus récent au plus
    ancien, avec leur séparateur de jour. ``suite`` : ce qui suit les onglets
    (le contenu de l'onglet, ``tableau``) ; ``onglet_actif`` : son rang.
    """
    cp = panneau(identifiant, elements_fil, nouveau, facettes=None, menus=menus, engrenage=True)
    bande = '<div class="o-bande" id="%s-bande">%s%s</div>' % (identifiant, boutons, barre_etats)
    ongl = ''
    if onglets:
        ongl = '<div class="o-onglets">%s</div>' % ''.join(
            '<span class="o-onglet%s" id="%s-onglet-%d">%s</span>' % (' actif' if i == onglet_actif else '', identifiant, i, e(o))
            for i, o in enumerate(onglets))
    feuille = ('<div class="o-feuille-zone" id="%s-zone"><div class="o-feuille" id="%s-feuille"><div class="titre">%s</div>%s'
               '<div class="o-champs" style="grid-template-columns:repeat(%d,1fr)">%s</div>%s</div></div>'
               % (identifiant, identifiant, e(titre),
                  '<div class="sous-titre">%s</div>' % e(sous_titre) if sous_titre else '', colonnes,
                  ''.join(champs), ongl + suite))
    historique = '<div class="o-chatter" id="%s-chatter">%s</div>' % (identifiant, chatter)
    return _vue(identifiant, initiale, cp + bande + '<div class="o-fiche-corps">%s%s</div>' % (feuille, historique))


# ------------------------------------------------------ calques d'Odoo --

def toast(identifiant, titre, message_html, genre='alerte'):
    """Une notification d'Odoo (``display_notification``), en haut à droite.

    ``genre`` : 'alerte' (type warning : bordure orange) ou '' (success).
    ``message_html`` : déjà composé ; des ``<span class="seg" id=…>`` permettent
    de désigner un morceau du message sans en changer le texte. La croix
    (``#<id>-x``) ferme une notification qui reste affichée (sticky).
    """
    return ('<div class="toast masque %s" id="%s" data-layout-allow-overlap data-layout-allow-occlusion>'
            '<span class="x" id="%s-x">×</span><span class="titre">%s</span>%s</div>'
            % (genre, identifiant, identifiant, e(titre), message_html))


def assistant(identifiant, titre, corps, boutons, haut=60):
    """Une fenêtre d'assistant d'Odoo 18, posée sur un voile.

    ``boutons`` : (identifiant, libellé, style) — primaire ou secondaire.
    """
    pied = ''.join(bouton(i, l, s) for i, l, s in boutons)
    return ('<div class="voile masque" id="%s-voile" data-layout-allow-overlap data-layout-allow-occlusion></div>'
            '<div class="modale masque" id="%s" style="top:%dpx" data-layout-allow-overlap data-layout-allow-occlusion>'
            '<div class="tete"><span>%s</span><span class="x">×</span></div>'
            '<div class="corps">%s</div><div class="pied">%s</div></div>'
            % (identifiant, identifiant, haut, e(titre), corps, pied))


def vue_tableau_de_bord(identifiant, elements_fil, tuiles, initiale=False, suite=''):
    """Un tableau de bord : tuiles d'indicateurs (identifiant, libellé, valeur)."""
    t = ''.join('<div class="o-tuile" id="%s"><div class="l">%s</div><div class="n" id="%s-n">%s</div></div>'
                % (i, e(l), i, e(v)) for i, l, v in tuiles)
    return _vue(identifiant, initiale, panneau(identifiant, elements_fil, False, facettes=None)
                + '<div class="o-tuiles">%s</div>' % t + suite)


# ------------------------------------ hors d'Odoo : messagerie, aperçu PDF --

def messagerie(identifiant, titre_boite, objet, expediteur, adresse_expediteur, destinataire, corps_html,
               pieces, initiale='C'):
    """La messagerie personnelle d'un salarié (générique, aucune marque) :
    l'e-mail reçu et ses pièces jointes, posé sur toute la fenêtre.

    ``pieces`` : (identifiant, nom du fichier, taille affichée).
    """
    pj = ''.join('<span class="pj" id="%s">%s<span><b>%s</b><br><span class="taille">%s</span></span></span>'
                 % (i, icone('pdf'), e(n), e(t)) for i, n, t in pieces)
    return ('<div class="mail masque" id="%s" data-layout-allow-overlap data-layout-allow-occlusion>'
            '<div class="mail-haut">%s<span>%s</span></div>'
            '<div class="mail-corps"><div class="mail-objet" id="%s-objet">%s</div>'
            '<div class="mail-ent"><span class="av">%s</span><div><div class="de"><b>%s</b> &lt;%s&gt;</div>'
            '<div class="a" id="%s-a">À : %s</div></div></div>'
            '<div class="mail-texte">%s</div><div class="mail-pj">%s</div></div></div>'
            % (identifiant, icone('enveloppe'), e(titre_boite), identifiant, e(objet), e(initiale), e(expediteur),
               e(adresse_expediteur), identifiant, e(destinataire), corps_html, pj))


def apercu_pdf(identifiant, nom_fichier, page_html):
    """Un aperçu PDF (visionneuse) : barre du fichier, page A4 qui défile
    (``#<id>-defil``). Posé sur la messagerie."""
    return ('<div class="pdf masque" id="%s" data-layout-allow-overlap data-layout-allow-occlusion>'
            '<div class="pdf-barre">%s<span>%s</span><span style="margin-left:auto">%s</span></div>'
            '<div class="pdf-zone" data-layout-allow-overflow data-layout-allow-occlusion>'
            '<div class="pdf-defil" id="%s-defil" data-layout-allow-overflow data-layout-allow-occlusion>%s</div></div></div>'
            % (identifiant, icone('retour'), e(nom_fichier), icone('telecharger'), identifiant, page_html))


def bulletin_a4(societe, b, a4, periode, niu='X999999999999X', alerte=None, jours=None, matricule=None, prefixe='a4'):
    """La page A4 du rapport « Bulletin de paie CSI SARL », simplifiée : les
    libellés sont ceux du gabarit (paie/bulletin/report_bulletin_csi.xml), les
    valeurs celles de ``demo`` (fictives). ``b`` : ``demo.bulletin(ref)`` ;
    ``a4`` : ``demo.BULLETIN_A4``. Les taux ne sont pas affichés (à confirmer).
    ``alerte`` : bandeau du gabarit (« Bulletin non validé : document
    provisoire. ») ; ``jours`` : la mention « Jours payés : … » ; ``matricule`` :
    remplace celui du salarié (« à compléter »).
    """
    from demo import montant as m

    def ligne(code, lib, gain='', retenue=''):
        return ('<tr><td>%s</td><td>%s</td><td></td><td></td><td></td><td class="m">%s</td><td class="m">%s</td>'
                '<td></td><td></td></tr>' % (e(code), e(lib), e(m(gain)) if gain != '' else '',
                                              e(m(retenue)) if retenue != '' else ''))

    def total(lib, gain='', retenue='', ident=None):
        return ('<tr class="tot"%s><td colspan="5">%s</td><td class="m">%s</td><td class="m">%s</td><td></td><td></td></tr>'
                % (_id(ident), e(lib), e(m(gain)) if gain != '' else '', e(m(retenue)) if retenue != '' else ''))

    lignes = ''.join(ligne(c, l, gain=v) for c, l, v in a4['gains'])
    lignes += total('TOTAL BRUT', gain=a4['brut'])
    lignes += ''.join(ligne(c, l, retenue=v) for c, l, v in a4['cotisations'])
    lignes += total('Total cotisations', retenue=a4['total_cotisations'])
    lignes += ''.join(ligne(c, l, retenue=v) for c, l, v in a4['retenues'])
    lignes += total('Total retenues', retenue=a4['total_retenues'])
    return (
        '<div class="a4" id="%s">%s'
        '<div class="titre">BULLETIN DE PAIE</div><div class="periode">Période du %s au %s</div>'
        '<table><tr><td style="width:50%%"><b>%s</b><br>NIU : %s</td>'
        '<td>Salarié : <b>%s</b><br>Matricule : <span id="%s-matricule">%s</span><br>Emploi : %s</td></tr></table>'
        '<table><tr><th rowspan="2">Code</th><th rowspan="2">Désignation</th><th rowspan="2">Nombre</th>'
        '<th rowspan="2">Base</th><th colspan="3">Part salariale</th><th colspan="2">Part patronale</th></tr>'
        '<tr><th>Taux</th><th>Gain</th><th>Retenue</th><th>Taux</th><th>Montant</th></tr>%s'
        '<tr class="net" id="%s-net"><td colspan="5">NET À PAYER</td><td class="m" colspan="2">%s FCFA</td><td colspan="2"></td></tr>'
        '</table>%s<div class="lettres">Arrêté le présent bulletin à la somme nette de : %s francs CFA</div>'
        '<div class="sign"><div id="%s-employeur">EMPLOYEUR</div><div>EMPLOYÉ(E)</div></div>'
        '<div class="note">Pour vous aider à faire valoir vos droits, conservez ce bulletin de paie sans limitation de durée.</div>'
        '</div>' % (prefixe, '<div class="alerte-a4" id="%s-alerte">%s</div>' % (prefixe, e(alerte)) if alerte else '',
                    e(periode[0]), e(periode[1]), e(societe), e(niu), e(b['nom']), prefixe,
                    e(matricule or b['matricule']), e(b['emploi']), lignes, prefixe, e(m(a4['net'])),
                    '<div class="jours-a4" id="%s-jours">%s</div>' % (prefixe, e(jours)) if jours else '',
                    e(a4['net_lettres']), prefixe))


# ------------------------------------------- composants de la série (01, 03 à 09) --

def tableau(identifiant, colonnes, lignes, pied=None, classe=''):
    """Un tableau dans une fiche (lignes d'un onglet, lignes d'une écriture).

    ``colonnes`` : (libellé, largeur CSS, 'num' ou '') ; ``lignes`` : dict avec
    ``id`` (facultatif), ``cellules`` (texte, ou tuple (html,)) et ``classe``.
    """
    gabarit = ' '.join(c[1] for c in colonnes)

    def cellule(c, col):
        if isinstance(c, tuple):
            return c[0]
        return '<span class="ell%s">%s</span>' % (' num' if len(col) > 2 and col[2] == 'num' else '', e(c))
    tete = '<div class="tt" style="grid-template-columns:%s">%s</div>' % (gabarit, ''.join(
        '<span class="ell%s">%s</span>' % (' num' if len(c) > 2 and c[2] == 'num' else '', e(c[0])) for c in colonnes))
    corps = ''.join('<div class="tl%s"%s style="grid-template-columns:%s">%s</div>' % (
        (' ' + l['classe']) if l.get('classe') else '', _id(l.get('id')), gabarit,
        ''.join(cellule(c, col) for c, col in zip(l['cellules'], colonnes))) for l in lignes)
    total = ''
    if pied:
        total = '<div class="tp" style="grid-template-columns:%s">%s</div>' % (gabarit, ''.join(
            cellule(c, col) for c, col in zip(pied, colonnes)))
    return '<div class="o-table %s"%s>%s%s%s</div>' % (classe, _id(identifiant), tete, corps, total)


def telechargement(identifiant, nom_fichier, taille):
    """Le fichier téléchargé par le navigateur (hors d'Odoo), en bas à droite."""
    return ('<div class="dl masque" id="%s" data-layout-allow-overlap data-layout-allow-occlusion>'
            '<span class="dl-ico">%s</span><span><b>%s</b><br><span class="taille">%s</span></span></div>'
            % (identifiant, ICONES['fichier'], e(nom_fichier), e(taille)))


def page_paysage(identifiant, contenu):
    """Une page A4 paysage (livre de paie, état de contrôle), dans ``apercu_pdf``."""
    return '<div class="a4p" id="%s">%s</div>' % (identifiant, contenu)


def page_html(identifiant, titre_onglet, contenu):
    """Un rapport HTML d'Odoo (qweb-html) ouvert dans le navigateur : page blanche
    pleine largeur, posée sur toute la fenêtre, contenu qui défile (``#<id>-defil``)."""
    return ('<div class="phtml masque" id="%s" data-layout-allow-overlap data-layout-allow-occlusion>'
            '<div class="pdf-barre">%s<span>%s</span></div>'
            '<div class="pdf-zone" data-layout-allow-overflow data-layout-allow-occlusion>'
            '<div class="phtml-defil" id="%s-defil" data-layout-allow-overflow data-layout-allow-occlusion>%s</div></div></div>'
            % (identifiant, icone('retour'), e(titre_onglet), identifiant, contenu))


def carte_kanban(identifiant, titre, sous_titre, etoiles=0):
    return ('<div class="k-carte" id="%s"><div class="k-t">%s</div><div class="k-s">%s</div>'
            '<div class="k-pied"><span class="k-etat"></span><span class="avatar petit">R</span></div></div>'
            % (identifiant, e(titre), e(sous_titre)))


def vue_kanban(identifiant, elements_fil, colonnes, initiale=False):
    """Une vue kanban d'Odoo 18 (Recrutement) : ``colonnes`` = (identifiant,
    titre, cartes html, repliée)."""
    cols = []
    for ident, titre, cartes, repliee in colonnes:
        if repliee:
            cols.append('<div class="k-col repliee" id="%s"><span class="k-titre-v">%s</span></div>' % (ident, e(titre)))
        else:
            cols.append('<div class="k-col" id="%s"><div class="k-titre">%s</div><div class="k-cartes" id="%s-cartes">%s</div></div>'
                        % (ident, e(titre), ident, cartes))
    return _vue(identifiant, initiale, panneau(identifiant, elements_fil, True, facettes=(), selection=False)
                + '<div class="kanban">%s</div>' % ''.join(cols))


def kiosque(identifiant, societe, contenu):
    """Le kiosque des Présences, plein écran, hors de la session d'Odoo : le nom
    de la société, puis le contenu (accueil, choix du salarié, code, message)."""
    return ('<div class="kiosque masque" id="%s" data-layout-allow-overlap data-layout-allow-occlusion>'
            '<div class="ki-haut">%s</div>%s</div>' % (identifiant, e(societe), contenu))
