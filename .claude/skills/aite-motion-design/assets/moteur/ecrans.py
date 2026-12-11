# -*- coding: utf-8 -*-
"""Les écrans de PGest, rejoués en HTML pour les guides vidéo.

Aucune capture d'écran dans les vidéos : chaque écran est reconstruit avec
les couleurs de l'application (``bgfi_tokens.scss``, ``bgfi_portal.scss``)
et les libellés qu'elle affiche, relevés dans ses vues et ses modèles. Les
captures de recette (``docs/captures``) n'ont servi que de modèle visuel.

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
    'grille': '<svg viewBox="0 0 24 24" fill="#E7ECF3"><rect x="2" y="2" width="5" height="5" rx="1"/><rect x="9.5" y="2" width="5" height="5" rx="1"/><rect x="17" y="2" width="5" height="5" rx="1"/><rect x="2" y="9.5" width="5" height="5" rx="1"/><rect x="9.5" y="9.5" width="5" height="5" rx="1"/><rect x="17" y="9.5" width="5" height="5" rx="1"/><rect x="2" y="17" width="5" height="5" rx="1"/><rect x="9.5" y="17" width="5" height="5" rx="1"/><rect x="17" y="17" width="5" height="5" rx="1"/></svg>',
    'ok': '<svg viewBox="0 0 24 24"><rect x="1" y="1" width="22" height="22" rx="5" fill="#2E9E5B"/><path d="M6.5 12.5l3.5 3.5 7.5-8" fill="none" stroke="#fff" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    'ko': '<svg viewBox="0 0 24 24"><path d="M5 5l14 14M19 5L5 19" stroke="#D52B2B" stroke-width="3.6" stroke-linecap="round"/></svg>',
    'retour': '<svg viewBox="0 0 24 24"><rect x="1" y="1" width="22" height="22" rx="5" fill="#4A7FC1"/><path d="M15.5 17H11a4.5 4.5 0 010-9h6.5M14.5 5l3 3-3 3" fill="none" stroke="#fff" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    'imprimer': '<svg viewBox="0 0 24 24" fill="none" stroke="#14345C" stroke-width="2" stroke-linejoin="round"><path d="M6 9V3h12v6"/><rect x="2.5" y="9" width="19" height="9" rx="2"/><path d="M6 14h12v7H6z" fill="#fff"/></svg>',
    'envoi': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linejoin="round" stroke-linecap="round"><path d="M22 2L11 13"/><path d="M22 2l-7 20-4-9-9-4z"/></svg>',
    'telecharger': '<svg viewBox="0 0 24 24" fill="none" stroke="#00558C" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3v12m0 0l-5-5m5 5l5-5M4 21h16"/></svg>',
    'oeil': '<svg viewBox="0 0 24 24" fill="none" stroke="#3E4F60" stroke-width="2"><path d="M1.5 12S5.5 5 12 5s10.5 7 10.5 7-4 7-10.5 7S1.5 12 1.5 12z"/><circle cx="12" cy="12" r="3"/></svg>',
    'corbeille': '<svg viewBox="0 0 24 24" fill="none" stroke="#C81E1E" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 6h18M8 6V4h8v2M19 6l-1 14H6L5 6M10 11v6M14 11v6"/></svg>',
    'plus': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round"><path d="M12 5v14M5 12h14"/></svg>',
    'echange': '<svg viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M4 8h15l-4-4M20 16H5l4 4"/></svg>',
    'document': '<svg viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2" stroke-linejoin="round"><path d="M14 2H6v20h12V6z"/><path d="M14 2v4h4M9 12h6M9 16h6"/></svg>',
    'personnes': '<svg viewBox="0 0 24 24" fill="#fff"><circle cx="9" cy="8" r="4"/><circle cx="17.5" cy="9" r="3"/><path d="M1.5 21c0-4.5 3.4-7 7.5-7s7.5 2.5 7.5 7zM16 14.2c3.6 0 6.5 2 6.5 6.8H18c0-2.6-.7-4.9-2-6.8z"/></svg>',
    'boite': '<svg viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2.2" stroke-linejoin="round"><path d="M3 13l3-8h12l3 8v7H3z"/><path d="M3 13h5l1.5 2.5h5L16 13h5"/></svg>',
    'melange': '<svg viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 6h4l10 12h4M17 6h4M3 18h4l3-3.6M14 9.6L17 6"/><path d="M19 4l2 2-2 2M19 16l2 2-2 2"/></svg>',
    'valide': '<svg viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="9.5"/><path d="M7.5 12.5l3 3 6-6.5"/></svg>',
    'alerte': '<svg viewBox="0 0 24 24" fill="#fff"><path d="M12 2.5L1.5 21h21z"/><path d="M12 9v6M12 17.5v.5" stroke="#B53030" stroke-width="2.4" stroke-linecap="round"/></svg>',
    'billet': '<svg viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2"><rect x="2" y="6" width="20" height="12" rx="2"/><circle cx="12" cy="12" r="3"/></svg>',
    'horloge': '<svg viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2.2" stroke-linecap="round"><circle cx="12" cy="12" r="9.5"/><path d="M12 7v5l3.5 2.5"/></svg>',
    'coche': '<svg viewBox="0 0 24 24" fill="none" stroke="#0E2A4A" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>',
    'bulle': '<svg viewBox="0 0 24 24" fill="#E7ECF3"><path d="M3 5h18v11H9l-5 4v-4H3z"/></svg>',
    'cloche': '<svg viewBox="0 0 24 24" fill="#E7ECF3"><path d="M12 2a6 6 0 016 6v5l2 3H4l2-3V8a6 6 0 016-6zM9.5 18.5a2.5 2.5 0 005 0z"/></svg>',
    'telephone': '<svg viewBox="0 0 24 24" fill="#fff"><rect x="6" y="2" width="12" height="20" rx="2.5"/><rect x="8" y="5" width="8" height="12" fill="#0A4E80"/></svg>',
    'cle': '<svg viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2.2" stroke-linecap="round"><circle cx="8" cy="15" r="4.5"/><path d="M11.5 12L21 2.5M17 6.5l3 3M14.5 9l2 2"/></svg>',
}


def icone(nom, classe='ico'):
    return '<span class="%s">%s</span>' % (classe, ICONES[nom]) if classe else ICONES[nom]


def curseur_svg():
    return ('<svg id="curseur-fleche" viewBox="0 0 32 32"><path d="M5 3l20 12-9 2.2L20.5 27l-4.2 2-4.4-9.6L5 25z" '
            'fill="#fff" stroke="#0E2A4A" stroke-width="2" stroke-linejoin="round"/></svg>')


# ---------------------------------------------------- éléments communs --

def puce(texte, genre='attente', identifiant=None):
    """Une pastille d'état : attente, valide, rejete, info, marine, gris, clair."""
    return '<span class="puce %s"%s>%s</span>' % (genre, _id(identifiant), e(texte))


def entree(identifiant, placeholder='', valeur='', classe='entree'):
    """Un champ de saisie : le texte indicatif s'efface quand la saisie commence."""
    # Le texte indicatif existe toujours, même vide : les gestes de saisie
    # l'effacent sans avoir à savoir s'il y en a un.
    ph = '<span class="ph" id="%s-ph">%s</span>' % (identifiant, e(placeholder))
    return ('<div class="%s" id="%s">%s<span class="val" id="%s-val">%s</span></div>'
            % (classe, identifiant, ph, identifiant, e(valeur)))


def zone(identifiant, placeholder='', valeur=''):
    ph = '<span class="ph" id="%s-ph">%s</span>' % (identifiant, e(placeholder))
    return ('<div class="zone" id="%s">%s<span class="val" id="%s-val">%s</span></div>'
            % (identifiant, ph, identifiant, e(valeur)))


def radios(options, ligne=False, identifiant=None):
    """Liste de boutons radio. ``options`` : (identifiant, libellé, coché)."""
    items = ''.join(
        '<div class="radio%s" id="%s"><span class="rond"><i></i></span><span>%s</span></div>'
        % (' coche' if coche else '', ident, e(lib))
        for ident, lib, coche in options)
    return '<div class="radios%s"%s>%s</div>' % (' ligne2' if ligne else '', _id(identifiant), items)


# ------------------------------------------------------- fenêtre Odoo --

def fenetre(menus, societe, initiale, vues, actif=None, calques='', couleur_avatar='#3D57A8',
            apps=('Transferts Inte…', 'Discuss', 'Contacts')):
    """Le cadre d'Odoo : barre du haut, barre des applications, contenu."""
    entrees = ''.join('<span class="menu%s">%s</span>' % (' actif' if m == actif else '', e(m)) for m in menus)
    couleurs = ['#C9A227', '#F08A24', '#1F9E8F', '#7A5CC4']
    barre = []
    for i, nom in enumerate(apps):
        barre.append('<div class="it%s"><span class="ic" style="background:%s"></span>%s</div>'
                     % (' actif' if i == 0 else '', '#fff' if i == 0 else couleurs[i % 4], e(nom)))
    return (
        '<div id="app">'
        '<div class="odoo-haut"><span class="grille">%s</span><span class="app">Transferts Internationaux</span>%s'
        '<span class="droite"><span style="width:26px;height:26px;display:inline-block">%s</span>'
        '<span class="societe">%s</span><span class="avatar" style="background:%s">%s</span></span></div>'
        '<div class="odoo-apps">%s</div>'
        '<div class="odoo-contenu">%s</div>%s</div>'
        % (ICONES['grille'], entrees, ICONES['bulle'], e(societe), couleur_avatar, e(initiale),
           ''.join(barre), ''.join(vues), calques))


def _vue(identifiant, initiale, contenu, groupe='odoo'):
    return '<div class="vue%s" id="%s" data-groupe="%s">%s</div>' % (
        ' initiale' if initiale else '', identifiant, groupe, contenu)


def vue_libre(identifiant, contenu, initiale=False):
    """Une vue composée à la main (fiche utilisateur, paramètres…) avec les
    classes de ``shared/pgest.css`` : ``cp``, ``sec``, ``champ``, ``liste``…"""
    return _vue(identifiant, initiale, contenu)


def panneau_fiche(parent, reference, pager='1 / 1', nouveau=True):
    """Le panneau d'une fiche : « Nouveau », fil d'Ariane, pagination."""
    return ('<div class="cp">%s<div class="fil"><span class="parent">%s</span><span class="ref">%s</span></div>'
            '<span class="pager">%s</span></div>'
            % ('<span class="btn-nouveau contour">Nouveau</span>' if nouveau else '', e(parent), e(reference), e(pager)))


def panneau_liste(titre, facette=None, pager='1-20 / 20', nouveau=True, ident=None):
    rech = '<div class="recherche">%s%s<span class="ph">Rechercher…</span></div>' % (
        '<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="#3E4F60" stroke-width="2.4"><circle cx="10.5" cy="10.5" r="7"/><path d="M16 16l5 5"/></svg>',
        '<span class="facette"%s><span class="f"></span>%s ×</span>' % (_id(ident and ident + '-facette'), e(facette))
        if facette else '')
    return '<div class="cp">%s<span class="titre">%s</span>%s<span class="pager">%s</span></div>' % (
        '<span class="btn-nouveau">Nouveau</span>' if nouveau else '', e(titre), rech, e(pager))


def vue_liste(identifiant, titre, colonnes, lignes, facette=None, pager='1-20 / 20', initiale=False,
              groupes=None, nouveau=True):
    """Une vue liste.

    ``colonnes`` : (libellé, largeur CSS) ; ``lignes`` : dict avec ``id`` et
    ``cellules`` (texte, ou tuple (html,) déjà composé). ``groupes`` insère
    des en-têtes de regroupement : {index de ligne: libellé}.
    """
    gabarit = ' '.join(l for _, l in colonnes)
    tete = '<div class="tete" style="grid-template-columns:%s">%s</div>' % (
        gabarit, ''.join('<span class="ell">%s</span>' % e(c) for c, _ in colonnes))
    corps = []
    for i, ligne in enumerate(lignes):
        if groupes and i in groupes:
            corps.append('<div class="groupe">▾ %s</div>' % e(groupes[i]))
        cellules = []
        for c in ligne['cellules']:
            cellules.append(c[0] if isinstance(c, tuple) else '<span class="ell">%s</span>' % e(c))
        corps.append('<div class="ligne%s" id="%s" style="grid-template-columns:%s">%s</div>' % (
            (' ' + ligne['classe']) if ligne.get('classe') else '', ligne['id'], gabarit, ''.join(cellules)))
    contenu = panneau_liste(titre, facette, pager, nouveau, identifiant) + '<div class="liste">%s%s</div>' % (
        tete, ''.join(corps))
    return _vue(identifiant, initiale, contenu)


# Les colonnes visibles de la liste des demandes, dans l'ordre de la vue
# ``transfer.request.tree`` (views/transfer_request_views.xml) et avec les
# libellés des champs (models/transfer_request.py).
COLONNES_TRANSFERTS = [('', '140px'), ('TFR N°', '150px'), ('Nom', '1fr'), ('Gestionnaire (CRC)', '200px'),
                       ('Montant en devises', '185px'), ('Statut', '330px'), ('Durée Traitement', '178px')]


def liste_transferts(identifiant, titre, lignes, **options):
    """La liste des demandes de transfert, telle que l'application l'affiche.

    ``lignes`` : (identifiant, référence, client, gestionnaire, montant, statut,
    durée) — voir ``demo.file``. Les autres options passent à ``vue_liste``.
    """
    corps = [{'id': i, 'cellules': [lien('Vue synthèse'), lien(ref), client, gestionnaire, num(montant),
                                   cell_puce(statut, 'teal', i + '-statut'), cell_puce(duree, 'gris', i + '-duree')]}
             for i, ref, client, gestionnaire, montant, statut, duree in lignes]
    return vue_liste(identifiant, titre, COLONNES_TRANSFERTS, corps, **options)


def lien(texte):
    return ('<span class="lien ell">%s</span>' % e(texte),)


def num(texte):
    return ('<span class="num">%s</span>' % e(texte),)


def cell_puce(texte, genre, identifiant=None):
    return ('<span>%s</span>' % puce(texte, genre, identifiant),)


def bouton_bande(identifiant, libelle, style='texte', ico=None):
    return '<span class="bb %s" id="%s">%s%s</span>' % (style, identifiant, icone(ico) if ico else '', e(libelle))


def champ(libelle, valeur, identifiant=None, colonnes=1):
    style = ' style="grid-column: span %d"' % colonnes if colonnes > 1 else ''
    return '<div class="champ"%s><div class="l">%s</div><div class="v"%s>%s</div></div>' % (
        style, e(libelle), _id(identifiant), e(valeur))


def section(titre, champs, colonnes=2, identifiant=None):
    return ('<div class="sec"%s><div class="sec-titre"><span>▼ %s</span></div>'
            '<div class="sec-corps" style="grid-template-columns:repeat(%d,1fr)">%s</div></div>'
            % (_id(identifiant), e(titre), colonnes, ''.join(champs)))


def entete_formulaire():
    return ('<div class="formulaire-tete"><div class="logo-carte"><img src="assets/logos/bgfi.png" alt=""></div>'
            '<div><div class="t">FORMULAIRE DE VIREMENT ÉTRANGER</div><div class="st">FOREIGN TRANSFER SLIP</div></div></div>')


def documents(lignes, colonne_validation='VALIDATION CRC', titre='Documents fournis', identifiant=None,
              onglets=None):
    """Bloc des pièces : une ligne par document, avec Valider / Rejeter.

    ``lignes`` : (identifiant, document, fichier, libellé d'état, genre de puce).
    """
    tete = ('<div class="tete"><span>Document</span><span>Fichier</span><span class="ell">%s</span><span></span></div>'
            % e(colonne_validation))
    corps = []
    for ident, nom, fichier, etat, genre in lignes:
        corps.append(
            '<div class="doc" id="%s"><span>%s</span><span class="fic">%s<span class="ell">%s</span></span><span>%s</span>'
            '<span class="act"><span class="mini" id="%s-ok">%sValider</span><span class="mini" id="%s-ko">%sRejeter</span></span></div>'
            % (ident, e(nom), icone('telecharger'), e(fichier), puce(etat, genre, ident + '-etat'),
               ident, icone('ok'), ident, icone('ko')))
    barre = ''
    if onglets:
        barre = '<div class="onglets">%s</div>' % ''.join(
            '<span class="onglet%s">%s</span>' % (' actif' if i == 0 else '', e(o)) for i, o in enumerate(onglets))
    return '%s<div class="sec"%s><div class="sec-titre"><span>%s</span></div><div class="docs">%s%s</div></div>' % (
        barre, _id(identifiant), e(titre.upper()), tete, ''.join(corps))


def vue_fiche(identifiant, parent, reference, boutons, etat, contenu, pager='1 / 20', initiale=False,
              etat_genre='orange', boutons_apres=None, nouveau=True):
    """Une fiche de demande : panneau, bande d'actions, feuille défilante.

    ``boutons`` : HTML des boutons (voir ``bouton_bande``) ; ``etat`` : libellé
    de l'étape, affiché dans la diagonale ; ``contenu`` : HTML de la feuille.
    ``boutons_apres`` : la bande telle qu'elle devient après un geste (des
    boutons apparaissent, d'autres s'effacent) — groupe ``<id>-gb``, révélé
    par la timeline à la place de ``<id>-ga``. Une liste de bandes donne les
    états successifs : ``<id>-gb``, ``<id>-gc``… ``nouveau=False`` retire le
    bouton « Nouveau » : action ouverte avec ``create: False``, ou profil sans
    droit de création. La feuille porte l'identifiant ``<id>-feuille``.
    """
    cp = ('<div class="cp">%s'
          '<div class="fil"><span class="parent">%s</span><span class="ref">%s</span></div>'
          '<span class="pager">%s</span></div>'
          % ('<span class="btn-nouveau contour">Nouveau</span>' if nouveau else '', e(parent), e(reference), e(pager)))
    groupes = '<div class="bb-groupe" id="%s-ga">%s</div>' % (identifiant, ''.join(boutons))
    if boutons_apres:
        etats = boutons_apres if isinstance(boutons_apres[0], (list, tuple)) else [boutons_apres]
        for lettre, lot in zip('bcdef', etats):
            groupes += '<div class="bb-groupe masque" id="%s-g%s">%s</div>' % (identifiant, lettre, ''.join(lot))
    bande = '<div class="bande" id="%s-bande">%s<div class="fin">%s</div></div>' % (
        identifiant, groupes, puce(etat, etat_genre, identifiant + '-etat'))
    # Le contenu défile sous la bande : le débordement est voulu.
    feuille = ('<div class="feuille" id="%s-feuille" data-layout-allow-overflow data-layout-allow-occlusion>'
               '<div class="defil" id="%s-defil" data-layout-allow-overflow data-layout-allow-occlusion>%s</div></div>'
               % (identifiant, identifiant, contenu))
    return _vue(identifiant, initiale, cp + bande + feuille)


# ------------------------------------------------------------- assistant --

def assistant(identifiant, titre, corps, boutons, haut=30):
    """Une fenêtre d'assistant (wizard) d'Odoo, posée sur un voile.

    ``boutons`` : (identifiant, libellé, style, icône) — style primaire ou gris.
    """
    pied = ''.join('<span class="bt %s" id="%s">%s%s</span>' % (s, i, icone(ic) if ic else '', e(l))
                   for i, l, s, ic in boutons)
    # La fenêtre se pose sur l'écran : le recouvrement est voulu.
    return ('<div class="voile masque" id="%s-voile" data-layout-allow-overlap data-layout-allow-occlusion></div>'
            '<div class="modale masque" id="%s" style="top:%dpx" data-layout-allow-overlap data-layout-allow-occlusion>'
            '<div class="tete"><span>%s</span><span class="x">×</span></div>'
            '<div class="corps">%s</div><div class="pied">%s</div></div>'
            % (identifiant, identifiant, haut, e(titre), corps, pied))


def as_sec(titre):
    return '<div class="as-sec"><span>%s</span></div>' % e(titre)


def as_ligne(libelle, valeur_html, identifiant=None):
    return '<div class="as-ligne"%s><span class="l">%s</span><span class="v">%s</span></div>' % (
        _id(identifiant), e(libelle), valeur_html)


def info(html_interne, identifiant=None):
    return '<div class="info"%s>%s</div>' % (_id(identifiant), html_interne)


def toast(identifiant, titre, texte, genre=''):
    return ('<div class="toast masque %s" id="%s" data-layout-allow-overlap data-layout-allow-occlusion><b>%s</b>%s</div>'
            % (genre, identifiant, e(titre), e(texte)))


# -------------------------------------------------------- pilotage central --

def vue_pilotage(identifiant, role, nom, tuiles, initiale=False, sous_titre=None, cartes=''):
    """Le tableau de bord « Pilotage central ».

    ``tuiles`` : (identifiant, valeur affichée, libellé, couleur, icône).
    """
    sous = sous_titre or 'Vue consolidée des transferts, domiciliations, performances et alertes opérationnelles.'
    hero = ('<div class="pil-hero"><div class="k">Pilotage central · %s</div><div class="h">Bonjour, %s</div>'
            '<div class="s">%s</div><div class="marque"><div class="b">BGFI</div><div class="a">ANALYTICS</div></div></div>'
            % (e(role), e(nom), e(sous)))
    filtres = ('<div class="pil-filtres"><b>Filtres d\'analyse</b><span class="sel">Du jj/mm/aaaa</span>'
               '<span class="sel">Au jj/mm/aaaa</span><span class="sel">Toutes mes agences</span>'
               '<span class="go">Analyser</span></div>')
    t = ''.join('<div class="tuile %s" id="%s"><span class="ic">%s</span><div><div class="n" id="%s-n">%s</div>'
                '<div class="l">%s</div></div></div>' % (c, i, ICONES[ic], i, e(v), e(l)) for i, v, l, c, ic in tuiles)
    return _vue(identifiant, initiale, hero + filtres + '<div class="tuiles">%s</div>' % t + cartes)


def carte_evolution(identifiant):
    """Le graphique « Activité sur les 6 derniers mois », révélé de gauche à droite."""
    chemin_t = 'M0,170 C120,168 200,150 300,140 S480,60 560,40 S700,80 760,110'
    chemin_d = 'M0,180 C120,178 240,170 320,160 S520,120 600,128 S720,150 760,150'
    return ('<div class="pil-carte"><div class="k">Évolution</div><div class="t">Activité sur les 6 derniers mois</div>'
            '<svg class="graphe" viewBox="0 0 760 190" preserveAspectRatio="none">'
            '<path d="%s L760,190 L0,190 Z" fill="#D8E6F1"/><path d="%s" fill="none" stroke="#00558C" stroke-width="4"/>'
            '<path d="%s" fill="none" stroke="#9C9472" stroke-width="3"/></svg>'
            '<div class="cache-graphe" id="%s"></div></div>' % (chemin_t, chemin_t, chemin_d, identifiant))


def carte_anciens(lignes, identifiant=None):
    """Le bloc « Dossiers les plus anciens »."""
    corps = ''.join('<div class="l"%s><span class="lien">%s</span>%s</div>' % (_id(i), e(ref), puce(age, g))
                    for i, ref, age, g in lignes)
    return ('<div class="pil-carte anciens"%s><div class="k">Surveillance</div><div class="t">Dossiers les plus anciens</div>'
            '<div style="margin-top:10px">%s</div></div>' % (_id(identifiant), corps))


def vue_barres(identifiant, titre, barres, initiale=False, panneau=None):
    """Une analyse en barres horizontales (délais par étape, volumes…).

    ``barres`` : (identifiant, libellé, valeur affichée, proportion 0–1, alerte).
    """
    corps = ''.join(
        '<div class="barre"><span>%s</span><span class="piste"><i class="rempli%s" id="%s" style="width:%.1f%%"></i></span>'
        '<span class="v">%s</span></div>' % (e(l), ' alerte' if a else '', i, p * 100, e(v))
        for i, l, v, p, a in barres)
    cp = panneau or panneau_liste(titre, nouveau=False, pager='')
    return _vue(identifiant, initiale, cp + '<div class="barres"><div class="t">%s</div>%s</div>' % (e(titre), corps))


# ---------------------------------------------------------- Espace Client --

def portail(vues, utilisateur, calques=''):
    """Le cadre de l'Espace Client : bandeau, page, vues empilées."""
    return ('<div id="app"><div class="portail"><div class="p-nav"><img src="assets/logos/bgfi.png" alt="">'
            '<span class="m">Espace Client</span><span class="u">%s ▾</span></div>'
            '<div class="p-page">%s</div></div>%s</div>' % (e(utilisateur), ''.join(vues), calques))


def p_vue(identifiant, contenu, initiale=False):
    return '<div class="p-vue%s" id="%s" data-groupe="portail">%s</div>' % (
        ' initiale' if initiale else '', identifiant, contenu)


def p_accueil(identifiant, nom, tuiles, initiale=False):
    """« Mon compte » : bannière d'accueil et tuiles."""
    hero = ('<div class="p-hero"><div class="k">ESPACE CLIENT SÉCURISÉ</div><div class="h">Bienvenue, %s</div>'
            '<div class="s">Gérez vos transferts internationaux, vos domiciliations et vos bénéficiaires en toute sécurité.</div>'
            '<div class="bts"><span class="pill blanc" id="%s-nouvelle">%s Nouvelle demande</span>'
            '<span class="pill contour" id="%s-mes">Mes transferts</span></div>'
            '<div class="logo-carte"><img src="assets/logos/bgfi.png" alt=""></div></div>'
            % (e(nom), identifiant, '<span style="width:20px;height:20px;display:inline-block">%s</span>' % ICONES['plus'], identifiant))
    t = ''.join('<div class="p-tuile" id="%s"><span class="ic">%s</span><div><div class="n">%s</div>'
                '<div class="l">%s</div><div class="s">%s</div></div></div>' % (i, ICONES[ic], e(n), e(l), e(s))
                for i, n, l, s, ic in tuiles)
    return p_vue(identifiant, '<div class="p-titre">Mon compte</div>' + hero + '<div class="p-tuiles">%s</div>' % t,
                 initiale)


ETAPES_DEMANDE = ("Donneur d'ordre", 'Bénéficiaire', 'Banques', 'Informations du transfert', 'Récapitulatif')


def p_etapes(identifiant, actif=0, etapes=ETAPES_DEMANDE):
    items = ''.join('<div class="p-et%s" id="%s-%d"><div class="r">%d</div><div class="n">%s</div></div>'
                    % (' actif' if i == actif else '', identifiant, i, i + 1, e(n)) for i, n in enumerate(etapes))
    return '<div class="p-etapes"><div class="rail"><i id="%s-rail"></i></div>%s</div>' % (identifiant, items)


def p_champ(libelle, identifiant, placeholder='', valeur=''):
    return '<div class="p-champ"><div class="l">%s</div>%s</div>' % (e(libelle), entree(identifiant, placeholder, valeur))


def p_ecran(identifiant, titre, contenu, initiale=False):
    return '<div class="p-ecran%s" id="%s"><div class="h">%s</div>%s</div>' % (
        ' initiale' if initiale else '', identifiant, e(titre), contenu)


def p_liste(lignes, identifiant=None,
            colonnes=('Référence', 'Date de soumission', 'Bénéficiaire', 'Montant', 'Statut', '')):
    """La liste « Mes transferts ».

    ``lignes`` : (identifiant, référence, date, bénéficiaire, montant, statut,
    genre de pastille, corbeille affichée).
    """
    tete = '<div class="tete">%s</div>' % ''.join('<span>%s</span>' % e(c) for c in colonnes)
    corps = ''.join(
        '<div class="ligne" id="%s"><span class="ref">%s</span><span>%s</span><span class="ell">%s</span>'
        '<span class="num">%s</span><span>%s</span><span>%s</span></div>'
        % (i, e(ref), e(date), e(ben), e(mt), puce(st, g, i + '-etat'),
           '<span class="corbeille" id="%s-suppr">%s</span>' % (i, ICONES['corbeille']) if suppr else '')
        for i, ref, date, ben, mt, st, g, suppr in lignes)
    return '<div class="p-liste"%s>%s%s</div>' % (_id(identifiant), tete, corps)


def valeur_inline(identifiant, placeholder='—'):
    """Une valeur affichée dans le texte (nom de fichier déposé…), remplie par
    le geste ``choisir`` comme un champ."""
    return ('<span id="%s"><span class="ph" id="%s-ph">%s</span><span class="val" id="%s-val"></span></span>'
            % (identifiant, identifiant, e(placeholder), identifiant))
