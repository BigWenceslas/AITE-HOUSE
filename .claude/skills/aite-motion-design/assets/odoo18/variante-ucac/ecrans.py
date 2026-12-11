# -*- coding: utf-8 -*-
"""Les écrans de la paie UCAC-ICAM (Odoo 18), rejoués en HTML pour les guides vidéo.

Aucune capture d'écran dans les vidéos : chaque écran est reconstruit avec
les couleurs d'Odoo 18 relevées sur l'instance (barre blanche, boutons
violets #714B67, liens #017E84) et les libellés qu'il affiche, relevés dans
les vues et sur l'instance. Les captures des guides (``docs/guides/captures``)
n'ont servi que de modèle visuel.

Chaque fonction rend une chaîne HTML. Les identifiants posés sur les
éléments servent de cibles au curseur et aux gestes de la timeline : ils
doivent être uniques dans une vidéo.
"""

from html import escape as _e


def e(texte):
    """Échappe un texte destiné à l'écran."""
    return _e(str(texte), quote=True)


def _id(identifiant):
    return ' id="%s"' % identifiant if identifiant else ''


# --------------------------------------------------------------- icônes --

ICONES = {
    # l'icône de l'application Paie (barre du haut), simplifiée
    'paie': '<svg viewBox="0 0 32 24"><rect x="1" y="1" width="30" height="22" rx="3" fill="#8E4B7E"/><rect x="1" y="1" width="30" height="9" rx="3" fill="#E2475A"/><rect x="1" y="7" width="30" height="3" fill="#E2475A"/><circle cx="23" cy="15.5" r="2.4" fill="#fff"/><path d="M19.5 21c.4-2 1.8-3 3.5-3s3.1 1 3.5 3z" fill="#fff"/></svg>',
    'bulle': '<svg viewBox="0 0 24 24" fill="#1F2937"><path d="M3 5.5C3 4.1 4.1 3 5.5 3h9C15.9 3 17 4.1 17 5.5v5c0 1.4-1.1 2.5-2.5 2.5H9l-4 3.5V13h.5C4.1 13 3 11.9 3 10.5z"/><path d="M18.5 8H19c1.1 0 2 .9 2 2v5c0 1.1-.9 2-2 2h-.5v3l-3.5-3H11c-1.1 0-2-.9-2-2v-.5h5.5c2.2 0 4-1.8 4-4z"/></svg>',
    'horloge': '<svg viewBox="0 0 24 24" fill="none" stroke="#1F2937" stroke-width="2.4" stroke-linecap="round"><circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/></svg>',
    'engrenage': '<svg viewBox="0 0 24 24" fill="#374151"><path d="M10.3 2h3.4l.5 2.6 1.9.8 2.2-1.5 2.4 2.4-1.5 2.2.8 1.9 2.6.5v3.4l-2.6.5-.8 1.9 1.5 2.2-2.4 2.4-2.2-1.5-1.9.8-.5 2.6h-3.4l-.5-2.6-1.9-.8-2.2 1.5-2.4-2.4 1.5-2.2-.8-1.9L2 13.7v-3.4l2.6-.5.8-1.9-1.5-2.2 2.4-2.4 2.2 1.5 1.9-.8z"/><circle cx="12" cy="12" r="3.4" fill="#fff"/></svg>',
    'calendrier': '<svg viewBox="0 0 24 24" fill="none" stroke="#714B67" stroke-width="1.9"><rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4M7 14h2M11 14h2M15 14h2M7 17.5h2M11 17.5h2M15 17.5h2"/></svg>',
    'dollar': '<svg viewBox="0 0 24 24" fill="none" stroke="#714B67" stroke-width="2.4" stroke-linecap="round"><path d="M12 2v20M17 6.5c-1-1.4-2.8-2-5-2-2.8 0-4.6 1.4-4.6 3.4 0 4.8 9.8 2.6 9.8 7.6 0 2.1-2 3.5-5 3.5-2.4 0-4.4-.8-5.4-2.4"/></svg>',
    'loupe': '<svg viewBox="0 0 24 24" fill="none" stroke="#374151" stroke-width="2.4"><circle cx="10.5" cy="10.5" r="6.5"/><path d="M15.5 15.5l5 5"/></svg>',
    'coche': '<svg viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>',
    # l'icône de l'application Paramètres (hexagone d'Odoo 18), simplifiée
    'parametres': '<svg viewBox="0 0 32 24"><path d="M16 1.5l9.5 5.5v10L16 22.5 6.5 17V7z" fill="#E8573F"/><path d="M16 1.5l9.5 5.5v10L16 12z" fill="#F2A33A"/><path d="M16 12l9.5 5L16 22.5 6.5 17z" fill="#8E4B9E"/><circle cx="16" cy="12" r="3.8" fill="#fff"/></svg>',
    # l'icône de l'application Employés, simplifiée
    'employes': '<svg viewBox="0 0 32 24"><circle cx="9" cy="9" r="3.6" fill="#E2475A"/><circle cx="16" cy="6" r="3.6" fill="#8E4B7E"/><circle cx="23" cy="9" r="3.6" fill="#21B799"/><path d="M3 21c0-3.6 2.7-6.2 6-6.2s6 2.6 6 6.2z" fill="#E2475A"/><path d="M10 18c0-3.6 2.7-6.2 6-6.2s6 2.6 6 6.2z" fill="#8E4B7E"/><path d="M17 21c0-3.6 2.7-6.2 6-6.2s6 2.6 6 6.2z" fill="#21B799"/></svg>',
    # l'icône de l'application Prêts et avances (hr_loan_advance), simplifiée
    'prets': '<svg viewBox="0 0 32 24"><rect x="4" y="0" width="24" height="24" rx="5" fill="#1F3A56"/><path d="M11.5 5h6.5l3.5 3.5V19h-10z" fill="none" stroke="#fff" stroke-width="1.5" stroke-linejoin="round"/><path d="M18.4 11.3a2.6 2.6 0 1 0 0 3.4M13.8 12.4h3.4M13.8 13.8h3.4" fill="none" stroke="#fff" stroke-width="1.2" stroke-linecap="round"/></svg>',
    # l'icône de l'application Congés (hr_holidays, Odoo 18), telle quelle
    'conges': '<svg viewBox="0 0 51 50"><path d="M9.096 43.956a25.151 25.151 0 0 1-1.58-1.483c-.726-.743-.67-1.924.065-2.66l25.95-25.95 1.415 1.415a2 2 0 0 1 0 2.828l-25.85 25.85Z" fill="#985184"/><path d="M15.849 15.808 7.363 7.322A25 25 0 0 1 30.948.708l-15.1 15.1Z" fill="#FBB945"/><path d="m15.848 15.807 15.1-15.1a25 25 0 0 1 11.77 6.614L25.04 25l-9.192-9.192Z" fill="#F78613"/><path d="M33.524 33.485 25.04 25 42.717 7.322a24.997 24.997 0 0 1 6.315 10.655L33.524 33.485Z" fill="#088BF5"/><path d="m33.525 33.485 15.508-15.508a25 25 0 0 1-4.96 23.231c-.715.84-1.988.836-2.77.055l-7.778-7.778Z" fill="#2EBCFA"/></svg>',
    'nuage': '<svg viewBox="0 0 24 24" fill="#374151"><path d="M6.5 19A4.5 4.5 0 0 1 6 10.03 6 6 0 0 1 17.65 8.5 5 5 0 0 1 18 19z"/><path d="M12 9.5l-3.5 3.6h2.3V17h2.4v-3.9h2.3z" fill="#fff"/></svg>',
    'croix': '<svg viewBox="0 0 24 24" fill="none" stroke="#374151" stroke-width="3" stroke-linecap="round"><path d="M6 6l12 12M18 6L6 18"/></svg>',
    'photo': '<svg viewBox="0 0 48 40" fill="#C9CDD2"><path d="M4 12c0-2.2 1.8-4 4-4h6l3-5h14l3 5h6c2.2 0 4 1.8 4 4v20c0 2.2-1.8 4-4 4H8c-2.2 0-4-1.8-4-4z"/><circle cx="24" cy="21" r="8" fill="#fff"/><circle cx="36" cy="30" r="9" fill="#fff"/><path d="M36 24.5v11M30.5 30h11" stroke="#C9CDD2" stroke-width="2.4"/></svg>',
    'livre': '<svg viewBox="0 0 24 24" fill="none" stroke="#374151" stroke-width="1.9" stroke-linejoin="round"><path d="M5 4.5h11.5a2 2 0 0 1 2 2V20H7a2 2 0 0 1-2-2z"/><path d="M5 18a2 2 0 0 1 2-2h11.5M9 8h6"/></svg>',
    'billet': '<svg viewBox="0 0 24 24" fill="none" stroke="#374151" stroke-width="1.9"><rect x="2.5" y="6" width="19" height="12" rx="1.5"/><circle cx="12" cy="12" r="2.6"/><path d="M5.5 9v6M18.5 9v6"/></svg>',
    'fichier': '<svg viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2" stroke-linejoin="round"><path d="M14 2H6v20h12V6z"/><path d="M14 2v4h4M9 12h6M9 16h6"/></svg>',
}


def icone(nom, classe='ico'):
    return '<span class="%s">%s</span>' % (classe, ICONES[nom]) if classe else ICONES[nom]


def curseur_svg():
    return ('<svg id="curseur-fleche" viewBox="0 0 32 32"><path d="M5 3l20 12-9 2.2L20.5 27l-4.2 2-4.4-9.6L5 25z" '
            'fill="#fff" stroke="#111827" stroke-width="2" stroke-linejoin="round"/></svg>')


# ---------------------------------------------------- éléments communs --

def puce(texte, genre='attente', identifiant=None):
    """Une pastille d'état de liste : attente (En attente), valide (Terminé), gris."""
    return '<span class="puce %s"%s>%s</span>' % (genre, _id(identifiant), e(texte))


def entree(identifiant, placeholder='', valeur='', classe='entree'):
    """Un champ de saisie : le texte indicatif s'efface quand la saisie commence."""
    # Le texte indicatif existe toujours, même vide : les gestes de saisie
    # l'effacent sans avoir à savoir s'il y en a un.
    ph = '<span class="ph" id="%s-ph">%s</span>' % (identifiant, e(placeholder))
    return ('<div class="%s" id="%s">%s<span class="val" id="%s-val">%s</span></div>'
            % (classe, identifiant, ph, identifiant, e(valeur)))


# ------------------------------------------------------- fenêtre Odoo --

def fenetre(menus, societe, initiale, vues, calques='', couleur_avatar='#2E9E7A', ident_societe='societe', apps=None):
    """Le cadre d'Odoo 18 : barre du haut blanche (application Paie), contenu.

    ``apps`` : les applications que la vidéo traverse, [(nom, icône, menus)] ;
    la première est affichée, les autres sont superposées, masquées, et
    portent ``app-<n>`` (``app-0`` pour la première), leurs menus
    ``app-<n>-m<k>``. Un menu peut être (libellé, HTML de son menu
    déroulant). Sans ``apps`` : l'application Paie avec ``menus``."""
    apps = apps or [('Paie', 'paie', menus)]

    def entree_menu(n, k, m):
        # un menu est un libellé, ou (libellé, HTML de son menu déroulant)
        libelle, deroulant = m if isinstance(m, tuple) else (m, '')
        return '<span class="menu" id="app-%d-m%d">%s%s</span>' % (n, k, e(libelle), deroulant)
    blocs = ''.join(
        '<span class="app-bloc%s" id="app-%d"><span class="appico" id="app-%d-ico">%s</span><span class="app">%s</span>%s</span>'
        % ('' if n == 0 else ' masque', n, n, ICONES[ico], e(nom), ''.join(entree_menu(n, k, m) for k, m in enumerate(ms)))
        for n, (nom, ico, ms) in enumerate(apps))
    return (
        '<div id="app">'
        '<div class="odoo-haut"><span class="apps">%s</span>'
        '<span class="droite"><span class="point"></span>'
        '<span class="discu">%s<b>3</b></span><span class="hor">%s</span>'
        '<span class="societe" id="%s">%s</span><span class="avatar" style="background:%s">%s</span></span></div>'
        '<div class="odoo-contenu">%s</div>%s</div>'
        % (blocs, ICONES['bulle'], ICONES['horloge'], ident_societe, e(societe),
           couleur_avatar, e(initiale), ''.join(vues), calques))


def menu_societes(identifiant, societes, cochee=0):
    """Le sélecteur de sociétés (Odoo 18) : une case par société autorisée.
    Chaque ligne porte l'identifiant ``<id>-<n>``."""
    lignes = ''.join(
        '<div class="soc-ligne%s" id="%s-%d"><span class="case%s"%s>%s</span><span>%s</span></div>'
        % (' cochee' if i == cochee else '', identifiant, i, ' cochee' if i == cochee else '',
           _id('%s-%d-case' % (identifiant, i)), ICONES['coche'], e(nom))
        for i, nom in enumerate(societes))
    return ('<div class="soc-menu masque" id="%s" data-layout-allow-overlap data-layout-allow-occlusion>%s</div>'
            % (identifiant, lignes))


def _vue(identifiant, initiale, contenu, groupe='odoo'):
    return '<div class="vue%s" id="%s" data-groupe="%s">%s</div>' % (
        ' initiale' if initiale else '', identifiant, groupe, contenu)


def vue_libre(identifiant, contenu, initiale=False):
    """Une vue composée à la main avec les classes de ``shared/paie.css``."""
    return _vue(identifiant, initiale, contenu)


def facette(champ, valeur, identifiant=None):
    return '<span class="facette"%s><b>%s</b><span>%s</span><i>×</i></span>' % (_id(identifiant), e(champ), e(valeur))


def panneau_liste(titre, facettes='', pager='1-20 / 20', nouveau=True, ident=None):
    """Le panneau d'une liste : « Nouveau », titre et engrenage, recherche, pagination."""
    rech = '<div class="recherche">%s%s<span class="ph">Rechercher...</span><span class="fl">▾</span></div>' % (
        icone('loupe', 'ico-rech'), facettes)
    return '<div class="cp">%s<span class="titre">%s</span>%s%s<span class="pager">%s</span></div>' % (
        '<span class="btn-nouveau"%s>Nouveau</span>' % _id(ident and ident + '-nouveau') if nouveau else '',
        e(titre), icone('engrenage', 'ico-eng'), rech, e(pager))


def vue_liste(identifiant, titre, colonnes, lignes, facettes='', pager='1-20 / 20', initiale=False, nouveau=True):
    """Une vue liste.

    ``colonnes`` : (libellé, largeur CSS, alignement 'g' ou 'd') ; ``lignes`` :
    dict avec ``id`` et ``cellules`` (texte, ou tuple (html,) déjà composé).
    """
    gabarit = '40px ' + ' '.join(c[1] for c in colonnes)
    tete = '<div class="tete" style="grid-template-columns:%s"><span class="cc"></span>%s</div>' % (
        gabarit, ''.join('<span class="ell%s">%s</span>' % (' d' if len(c) > 2 and c[2] == 'd' else '', e(c[0]))
                         for c in colonnes))
    corps = []
    for ligne in lignes:
        cellules = []
        for i, c in enumerate(ligne['cellules']):
            droite = len(colonnes[i]) > 2 and colonnes[i][2] == 'd'
            cellules.append(c[0] if isinstance(c, tuple) else
                            '<span class="ell%s">%s</span>' % (' d' if droite else '', e(c)))
        corps.append('<div class="ligne%s" id="%s" style="grid-template-columns:%s"><span class="cc"></span>%s</div>' % (
            (' ' + ligne['classe']) if ligne.get('classe') else '', ligne['id'], gabarit, ''.join(cellules)))
    contenu = panneau_liste(titre, facettes, pager, nouveau, identifiant) + '<div class="liste">%s%s</div>' % (
        tete, ''.join(corps))
    return _vue(identifiant, initiale, contenu)


def employe_cell(nom, initiale='E', couleur='#7A3FB0'):
    return ('<span class="emp ell"><i style="background:%s">%s</i>%s</span>' % (couleur, e(initiale), e(nom)),)


def gras(texte):
    return ('<span class="ell d fort">%s</span>' % e(texte),)


def cell_puce(texte, genre, identifiant=None):
    return ('<span>%s</span>' % puce(texte, genre, identifiant),)


# ----------------------------------------------------------- formulaire --

def bouton(identifiant, libelle, style='second', masque=False):
    """Un bouton d'en-tête : ``prim`` (violet) ou ``second`` (gris)."""
    return '<span class="bt %s%s" id="%s">%s</span>' % (style, ' masque' if masque else '', identifiant, e(libelle))


def statusbar(etats, courant, identifiant=None):
    """La barre d'état en flèches d'Odoo 18 : ``etats`` dans l'ordre, ``courant`` en surbrillance."""
    items = ''.join('<span class="sb%s">%s</span>' % (' courant' if x == courant else '', e(x)) for x in etats)
    return '<div class="statusbar"%s>%s</div>' % (_id(identifiant), items)


def bouton_intelligent(identifiant, icone_nom, libelle, sous=None, masque=False):
    sous_html = '<small>%s</small>' % e(sous) if sous else ''
    return ('<span class="bi%s" id="%s">%s<span class="bi-t">%s%s</span></span>'
            % (' masque' if masque else '', identifiant, icone(icone_nom, 'bi-ico'), e(libelle), sous_html))


def vue_fiche(identifiant, parent, reference, entetes, contenu, intelligents='', pager='1 / 1', initiale=False,
              nouveau=True, apres_ref=''):
    """Une fiche Odoo 18 : panneau (Nouveau, fil d'Ariane, boutons intelligents,
    pagination), en-tête (boutons et barre d'état), feuille défilante.
    ``apres_ref`` : du HTML après l'engrenage du fil d'Ariane (les icônes
    « Enregistrer » et « Ignorer » d'une fiche modifiée).

    ``entetes`` : liste d'en-têtes successifs, chacun (boutons HTML, barre
    d'état HTML). Le premier est affiché ; les suivants (``<id>-h2``,
    ``<id>-h3``…) sont révélés par la timeline à sa place. La référence du
    fil d'Ariane porte ``<id>-ref`` ; la feuille défile dans ``<id>-defil``.
    """
    cp = ('<div class="cp">%s<div class="fil"><span class="parent">%s</span>'
          '<span class="ref"><span id="%s-ref">%s</span>%s%s</span></div><div class="bis">%s</div>'
          '<span class="pager">%s</span></div>'
          % ('<span class="btn-nouveau contour">Nouveau</span>' if nouveau else '', e(parent), identifiant,
             e(reference), icone('engrenage', 'ico-eng'), apres_ref, intelligents, e(pager)))
    blocs = ''.join('<div class="entete-g%s" id="%s-h%d">%s<div class="fin">%s</div></div>'
                    % ('' if n == 1 else ' masque', identifiant, n, boutons, barre)
                    for n, (boutons, barre) in enumerate(entetes, 1))
    entete = '<div class="entete">%s</div>' % blocs
    # Le contenu défile sous l'en-tête : le débordement est voulu.
    feuille = ('<div class="feuille" id="%s-feuille" data-layout-allow-overflow data-layout-allow-occlusion>'
               '<div class="defil" id="%s-defil" data-layout-allow-overflow data-layout-allow-occlusion>'
               '<div class="sheet">%s</div></div></div>' % (identifiant, identifiant, contenu))
    return _vue(identifiant, initiale, cp + entete + feuille)


def titre_fiche(nom, identifiant, numero='', numero_masque=False, couleur_avatar='#7A3FB0', initiale='E',
                placeholder=''):
    """Le haut de la feuille : le nom (h1), le numéro, l'avatar carré."""
    h1 = entree(identifiant + '-nom', placeholder, nom, classe='entree h1')
    num = '<div class="num-fiche%s" id="%s-num">%s</div>' % (' replie' if numero_masque else '', identifiant, e(numero))
    return ('<div class="haut-fiche">%s%s<div class="avatar-fiche" id="%s-av" style="background:%s">%s</div></div>'
            % (h1, num, identifiant, couleur_avatar, e(initiale)))


def ligne_champ(libelle, valeur_html, identifiant=None, aide=False, gris=False, replie=False):
    """Une ligne « libellé | valeur » du groupe de champs."""
    return ('<div class="lc%s%s"%s><span class="l">%s%s</span><span class="v">%s</span></div>'
            % (' gris' if gris else '', ' replie' if replie else '', _id(identifiant), e(libelle),
               '<sup>?</sup>' if aide else '', valeur_html))


def badge(texte):
    return '<span class="badge">%s</span>' % e(texte)


def case(identifiant=None, cochee=False):
    return '<span class="case-f%s"%s>%s</span>' % (' cochee' if cochee else '', _id(identifiant), ICONES['coche'])


def onglets(identifiant, noms, actif=0):
    """La barre d'onglets ; chaque onglet porte ``<id>-<n>``."""
    return '<div class="onglets">%s</div>' % ''.join(
        '<span class="onglet%s" id="%s-%d">%s</span>' % (' actif' if i == actif else '', identifiant, i, e(n))
        for i, n in enumerate(noms))


COLONNES_CALCUL = [('Nom', '1fr', 'g'), ('Catégorie', '360px', 'g'), ('Quantité', '110px', 'd'),
                   ('Taux (%)', '130px', 'd'), ('Montant', '190px', 'd'), ('Total', '190px', 'd')]


def table_calcul(identifiant, lignes, colonnes=COLONNES_CALCUL):
    """L'onglet « Calcul de salaire » : une ligne par règle. ``lignes`` :
    (nom, catégorie, quantité, taux, montant, total) ; chaque ligne porte
    ``<id>-<n>``."""
    gabarit = ' '.join(c[1] for c in colonnes)
    tete = '<div class="tc-tete" style="grid-template-columns:%s">%s</div>' % (
        gabarit, ''.join('<span class="%s">%s</span>' % ('d' if c[2] == 'd' else '', e(c[0])) for c in colonnes))
    corps = ''.join(
        '<div class="tc-ligne" id="%s-%d" style="grid-template-columns:%s">%s</div>'
        % (identifiant, i, gabarit, ''.join('<span class="ell%s">%s</span>' % (' d' if colonnes[j][2] == 'd' else '', e(v))
                                            for j, v in enumerate(l)))
        for i, l in enumerate(lignes))
    return '<div class="tcalc" id="%s">%s%s</div>' % (identifiant, tete, corps)


# ------------------------------------------------------------- dialogues --

def confirmation(identifiant, texte, titre='Confirmation'):
    """La fenêtre de confirmation d'Odoo 18 : « Ok » et « Annuler »."""
    return ('<div class="voile masque" id="%s-voile" data-layout-allow-overlap data-layout-allow-occlusion></div>'
            '<div class="modale masque" id="%s" data-layout-allow-overlap data-layout-allow-occlusion>'
            '<div class="tete"><span>%s</span><span class="x">×</span></div>'
            '<div class="corps">%s</div><div class="pied"><span class="bt prim" id="%s-ok">Ok</span>'
            '<span class="bt second" id="%s-annuler">Annuler</span></div></div>'
            % (identifiant, identifiant, e(titre), e(texte), identifiant, identifiant))


def toast(identifiant, titre, texte, genre=''):
    return ('<div class="toast masque %s" id="%s" data-layout-allow-overlap data-layout-allow-occlusion><b>%s</b>%s</div>'
            % (genre, identifiant, e(titre), e(texte)))


# ------------------------------------------------------- bulletin imprimé --

def pdf_bulletin(identifiant, d, societe, employe, nom_fichier='Bulletin de Paie.pdf'):
    """Le PDF « Bulletin de Paie » téléchargé par « IMPRIMER LE BULLETIN » :
    en-tête de la grille Sage, quelques lignes, cumuls et net à payer.
    ``d`` : voir ``demo.PDF_CM``. Le net porte ``<id>-net``."""
    lignes = ''.join(
        '<div class="pdf-l%s"><span class="n">%s</span><span class="des">%s</span><span class="d">%s</span>'
        '<span class="d">%s</span><span class="d">%s</span></div>'
        % (' total' if not n else '', e(n), e(des), e(nb), e(gain), e(ret)) for n, des, nb, gain, ret in d['lignes'])
    return (
        '<div class="voile sombre masque" id="%s-voile" data-layout-allow-overlap data-layout-allow-occlusion></div>'
        '<div class="pdf masque" id="%s" data-layout-allow-overlap data-layout-allow-occlusion>'
        '<div class="pdf-barre">%s<span>%s</span></div><div class="pdf-page">'
        '<div class="pdf-tete"><div class="pdf-titre">BULLETIN DE PAIE</div><div class="pdf-per">%s</div></div>'
        '<div class="pdf-id"><div class="pdf-soc"><img src="assets/logos/ucac.png" alt=""><b>%s</b></div>'
        '<div class="pdf-grille"><span>Matricule</span><span>Catégorie</span><span>Ancienneté</span>'
        '<b>%s</b><b>%s</b><b>%s</b></div></div>'
        '<div class="pdf-emp"><div class="pdf-pres">%s<br>%s</div><div class="pdf-nom">%s</div></div>'
        '<div class="pdf-l pdf-th"><span class="n">N°</span><span class="des">Désignation</span><span class="d">Nombre</span>'
        '<span class="d">Gain</span><span class="d">Retenue</span></div>%s'
        '<div class="pdf-net"><span>NET A PAYER</span><b id="%s-net">%s <small>FCFA</small></b></div>'
        '</div></div>'
        % (identifiant, identifiant, icone('fichier', 'pdf-ico'), e(nom_fichier), e(d['periode']), e(societe),
           e(d['matricule']), e(d['categorie']), e(d['anciennete']), e(d['presence']), e(d['bulletin']), e(employe),
           lignes, identifiant, e(d['net'])))


# ------------------------------------------- champs et fiches modifiées --

def liste_deroulante(identifiant, options, haut=False):
    """Une liste déroulante sous un champ (au-dessus avec ``haut``), à placer
    dans un ``ancre(...)`` ; chaque option porte ``<id>-<n>``, une option
    vide s'écrit ''."""
    lignes = ''.join('<div class="dd-o%s" id="%s-%d">%s</div>' % (' vide' if not o else '', identifiant, i, e(o))
                     for i, o in enumerate(options))
    return ('<div class="dd%s masque" id="%s" data-layout-allow-overlap data-layout-allow-occlusion>%s</div>'
            % (' haut' if haut else '', identifiant, lignes))


def ancre(html, identifiant=None, classe=''):
    """Un conteneur de champ auquel s'accroche sa liste déroulante."""
    return '<span class="ancre%s"%s>%s</span>' % ((' ' + classe) if classe else '', _id(identifiant), html)


def separateur(titre, identifiant=None):
    """L'intitulé d'un groupe de champs (« MULTI-SOCIÉTÉS », « STATUT »…)."""
    return '<div class="sep"%s>%s</div>' % (_id(identifiant), e(titre))


def icones_modif(identifiant, masque=True):
    """« Enregistrer » (le nuage) et « Ignorer » (la croix), après
    l'engrenage d'une fiche modifiée (``vue_fiche(apres_ref=...)``).
    Portent ``<id>-modif`` et ``<id>-save``."""
    return ('<span class="modif%s" id="%s-modif"><span class="ico-m" id="%s-save">%s</span>'
            '<span class="ico-m">%s</span></span>' % (' masque' if masque else '', identifiant, identifiant,
                                                     ICONES['nuage'], ICONES['croix']))


def fleches(html, identifiant, pager):
    """Ajoute la pagination ‹ › (``<id>-prec``, ``<id>-suiv``) à une fiche
    rendue par ``vue_fiche``."""
    return html.replace('<span class="pager">%s</span>' % e(pager),
                        '<span class="pager">%s</span><span class="fleches"><span id="%s-prec">‹</span>'
                        '<span id="%s-suiv">›</span></span>' % (e(pager), identifiant, identifiant), 1)
