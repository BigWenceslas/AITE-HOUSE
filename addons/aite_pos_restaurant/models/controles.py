# -*- coding: utf-8 -*-
"""Le rapport avant fermeture : formules et « points à contrôler » —
Python pur, sans import d'Odoo (demande du Messager du 20/12/2026 : « Je
veux le rapport complet avant fermeture : paiement, facture ouverte mais pas
fermée, bref le flow complet, car il y a eu beaucoup de manquants »).

Le modèle ``report.aite_pos_restaurant.rapport_fermeture`` lit la session et
lui passe des nombres ; ce fichier dit ce qu'ils valent et ce qu'il faut
contrôler. Il est chargé tel quel par
``tests/restaurant/test_controles_logic.py``, sans Odoo : il ne doit importer
que la bibliothèque standard.
"""

# L'état de la session, écrit en tête du rapport.
ETATS = {
    'opening_control': ('pas_ouverte', "CAISSE PAS ENCORE OUVERTE"),
    'opened': ('avant', "AVANT FERMETURE (provisoire)"),
    'closing_control': ('en_cours', "EN COURS DE FERMETURE"),
    'closed': ('fermee', "SESSION FERMÉE"),
}

# Une vente datée de plus de ce délai avant l'ouverture de la session a été
# faite pendant une autre session (tablette restée hors ligne) : elle est
# encaissée ici. Le délai absorbe une horloge de tablette un peu en retard.
MINUTES_AVANT_OUVERTURE = 15


def etat_du_rapport(etat):
    """(code, libellé) de l'état d'une session ; un état inconnu se lit
    « avant fermeture »."""
    return ETATS.get(etat, ETATS['opened'])


def motif_du_mouvement(reference, nom_session):
    """Le motif d'une entrée ou sortie d'espèces, tiré de la référence
    qu'Odoo écrit (« <session>-<entrée|sortie>-<motif> »). Une référence
    d'une autre forme est rendue telle quelle ; sans motif : ''."""
    reference = (reference or '').strip()
    prefixe = '%s-' % (nom_session or '')
    if nom_session and reference.startswith(prefixe):
        reste = reference[len(prefixe):]
        return reste.split('-', 1)[1].strip() if '-' in reste else ''
    return reference


def attendu_especes(fond, encaissements, monnaie, remboursements, mouvements):
    """Ce qui doit être dans le tiroir : le fond de caisse, plus les
    encaissements en espèces, moins la monnaie rendue (``monnaie`` est
    négative), moins les remboursements en espèces (négatifs), plus les
    entrées et moins les sorties (``mouvements`` : leur somme signée).
    C'est l'attendu de la fenêtre de fermeture d'Odoo."""
    return fond + encaissements + monnaie + remboursements + mouvements


def monnaie_hors_especes(paiements):
    """La monnaie rendue au-delà de ce que le client a donné en espèces,
    pour une addition : ``paiements`` est une liste de (montant, est la
    monnaie, est en espèces). Exemple : 10 000 tapés sur Orange Money pour
    une addition de 4 000, 6 000 rendus en espèces → 6 000 (Orange Money
    compte 6 000 de trop, le tiroir 6 000 de moins)."""
    rendue = -sum(montant for montant, monnaie, _especes in paiements if monnaie)
    donnee = sum(montant for montant, monnaie, especes in paiements
                 if especes and not monnaie and montant > 0)
    return max(0.0, rendue - donnee)


def ecart(compte, attendu):
    """Compté moins attendu : négatif = il manque de l'argent."""
    return compte - attendu


def _point(cle, titre, detail, montant=0.0, nombre=0, gravite='controle'):
    return {'cle': cle, 'titre': titre, 'detail': detail, 'montant': montant,
            'nombre': nombre, 'gravite': gravite}


def _pluriel(nombre, singulier, pluriel=None):
    return '%d %s' % (nombre, singulier if nombre == 1 else (pluriel or singulier + 's'))


def _accord(nombre, singulier, pluriel):
    """Le mot qui suit un nombre, accordé : « 1 addition annulée »."""
    return singulier if nombre == 1 else pluriel


def points_a_controler(f, est_zero=lambda montant: abs(montant) < 0.005):
    """Les points qui expliquent souvent un manquant, à partir des faits
    ``f`` (un dictionnaire : les clés absentes valent zéro). Chaque point :
    {'cle', 'titre', 'detail', 'montant', 'nombre', 'gravite'}, gravité
    'manque' (de l'argent peut manquer) ou 'controle' (à vérifier). Triés :
    les additions pas encore enregistrées, puis ce qui peut manquer, puis le
    reste, chaque fois par montant décroissant. ``est_zero`` : le zéro de la
    devise (arrondi)."""
    g = lambda cle: f.get(cle) or 0  # noqa: E731
    points = []
    if g('en_attente'):
        points.append(_point(
            'en_attente', "Additions pas encore enregistrées",
            "%s de cette tablette pas encore %s au serveur : le rapport ne "
            "les compte pas. Rétablir le réseau, puis ressortir le rapport."
            % (_pluriel(g('en_attente'), "addition"),
               _accord(g('en_attente'), "arrivée", "arrivées")),
            0.0, g('en_attente'), 'manque'))
    if g('ouvertes_nombre'):
        detail = "%s, à encaisser ou à annuler avec le code d'un responsable avant " \
                 "de fermer" % _pluriel(g('ouvertes_nombre'), "addition encore ouverte",
                                       "additions encore ouvertes")
        if g('ouvertes_envoyees_nombre'):
            detail += " ; dont %d déjà envoyée%s en cuisine ou au bar (%s servis)" % (
                g('ouvertes_envoyees_nombre'), 's' if g('ouvertes_envoyees_nombre') > 1 else '',
                f.get('ouvertes_envoyees_montant_texte') or '')
        if not est_zero(g('ouvertes_payees_montant')):
            detail += " ; %s déjà saisis en paiement sur ces additions" % (
                f.get('ouvertes_payees_montant_texte') or '')
        points.append(_point('ouvertes', "Additions ouvertes", detail + ".",
                             g('ouvertes_montant'), g('ouvertes_nombre'), 'manque'))
    if g('precedentes_nombre'):
        points.append(_point(
            'precedentes', "Additions restées d'une session précédente",
            "%s encore %s sur une autre session de cette caisse."
            % (_pluriel(g('precedentes_nombre'), "addition"),
               _accord(g('precedentes_nombre'), "ouverte", "ouvertes")),
            g('precedentes_montant'), g('precedentes_nombre'), 'manque'))
    if not est_zero(g('ecart_comptage')):
        manque = g('ecart_comptage') < 0
        points.append(_point(
            'ecart_comptage', "Écart de comptage des espèces",
            ("Il manque de l'argent dans le tiroir" if manque
             else "Il y a plus d'argent que prévu dans le tiroir")
            + " : compté moins attendu.", g('ecart_comptage'), 1,
            'manque' if manque else 'controle'))
    # Le fond d'ouverture et l'écart maximum ne sont pas des points à
    # contrôler : le Messager a écarté ces contrôles du lot 18.0.1.0.26
    # (décision du 20/12/2026). L'écart d'ouverture reste écrit dans la
    # rubrique « Session précédente », sans jugement.
    if g('paiements_annules_nombre'):
        detail = ("%s sur %s ensuite %s (table annulée, « Client parti »…) : "
                  "cet argent n'est dans aucune vente" % (
                      _pluriel(g('paiements_annules_nombre'), "paiement saisi",
                               "paiements saisis"),
                      _pluriel(g('paiements_annules_additions'), "addition"),
                      _accord(g('paiements_annules_additions'), "annulée", "annulées")))
        if not est_zero(g('paiements_annules_especes')):
            detail += " ; %s en espèces, hors de l'attendu du tiroir" % (
                f.get('paiements_annules_especes_texte') or '')
        detail += " ; demander au serveur de l'addition si le client a payé."
        points.append(_point('paiements_annules', "Paiements saisis sur des additions annulées",
                             detail, g('paiements_annules_montant'),
                             g('paiements_annules_nombre'), 'manque'))
    if g('monnaie_hors_especes_nombre'):
        points.append(_point(
            'monnaie_hors_especes', "Monnaie rendue sur un paiement non-espèces",
            "%s %s avec un montant au-delà du dû sur %s : la monnaie est sortie "
            "du tiroir, ce mode compte trop. Vérifier sur le relevé du mode." % (
                _pluriel(g('monnaie_hors_especes_nombre'), "addition"),
                _accord(g('monnaie_hors_especes_nombre'), "payée", "payées"),
                f.get('monnaie_hors_especes_modes') or "un mode autre que les espèces"),
            g('monnaie_hors_especes_montant'), g('monnaie_hors_especes_nombre'), 'manque'))
    if g('sans_trace_nombre'):
        points.append(_point(
            'sans_trace', "Additions annulées sans trace",
            "%s avec des produits, sans aucune ligne au journal des "
            "annulations (annulation d'avant la version 18.0.1.0.26, qui trace "
            "« Annulée sans envoi »)." % _pluriel(
                g('sans_trace_nombre'), "addition annulée", "additions annulées"),
            g('sans_trace_montant'), g('sans_trace_nombre'), 'manque'))
    if g('sans_envoi_nombre'):
        detail = ("%s avec des produits jamais envoyés en cuisine ou au "
                  "bar (%s) : une boisson servie sans « J'envoie » disparaît "
                  "ainsi ; vérifier avec le serveur de l'addition" % (
                      _pluriel(g('sans_envoi_nombre'), "addition annulée",
                               "additions annulées"),
                      _pluriel(g('sans_envoi_produits'), "produit")))
        if g('sans_envoi_sans_code'):
            detail += " ; %d produit%s sans code ni motif" % (
                g('sans_envoi_sans_code'), 's' if g('sans_envoi_sans_code') > 1 else '')
        points.append(_point('sans_envoi', "Additions annulées sans envoi", detail + ".",
                             g('sans_envoi_montant'), g('sans_envoi_nombre'), 'manque'))
    if g('sans_code_nombre'):
        points.append(_point(
            'sans_code', "Retraits et annulations sans code ni motif",
            "%s après l'envoi sans le code d'un responsable (« Retrait "
            "sans code », « Annulation sans code »)." % _pluriel(
                g('sans_code_nombre'), "produit retiré", "produits retirés"),
            g('sans_code_montant'), g('sans_code_nombre'), 'manque'))
    if g('fermeture_nombre'):
        points.append(_point(
            'fermeture', "Tables annulées à la fermeture",
            "%s par « Annuler ces tables », avec un seul motif." % _pluriel(
                g('fermeture_nombre'), "produit envoyé annulé", "produits envoyés annulés"),
            g('fermeture_montant'), g('fermeture_nombre'), 'controle'))
    if g('sorties_nombre'):
        detail = "%s du tiroir (motif et personne dans la rubrique Espèces)" % _pluriel(
            g('sorties_nombre'), "sortie d'espèces", "sorties d'espèces")
        if g('sorties_sans_motif'):
            detail += " ; %d sans motif" % g('sorties_sans_motif')
        points.append(_point('sorties', "Sorties d'espèces", detail + ".",
                             -abs(g('sorties_montant')), g('sorties_nombre'),
                             'manque' if g('sorties_sans_motif') else 'controle'))
    for mode in f.get('a_compter') or []:
        if est_zero(mode['montant']):
            continue
        points.append(_point(
            'a_compter', "%s : à compter à part" % mode['nom'],
            "%s : cet argent n'est pas dans le comptage des espèces ; le "
            "compter à part et le comparer." % _pluriel(mode['nombre'], "paiement"),
            mode['montant'], mode['nombre'], 'controle'))
    for mode in f.get('a_rapprocher') or []:
        if est_zero(mode['montant']):
            continue
        points.append(_point(
            'a_rapprocher', "%s : à rapprocher" % mode['nom'],
            "%s : comparer au relevé de ce mode. À la fermeture, Odoo "
            "pré-remplit le compté de ce mode." % _pluriel(
                mode['nombre'], "paiement"),
            mode['montant'], mode['nombre'], 'controle'))
    if g('remises_nombre') or g('prix_baisses_nombre') or g('offerts_nombre'):
        morceaux = []
        if g('remises_nombre'):
            morceaux.append(_pluriel(g('remises_nombre'), "remise"))
        if g('prix_baisses_nombre'):
            morceaux.append(_pluriel(g('prix_baisses_nombre'), "prix baissé", "prix baissés"))
        if g('offerts_nombre'):
            morceaux.append(_pluriel(g('offerts_nombre'), "produit offert", "produits offerts")
                            + " (prix 0)")
        points.append(_point(
            'prix', "Remises, prix baissés, offerts",
            "%s ; qui a changé le prix n'est pas enregistré (voir « encaissée "
            "par »)." % ", ".join(morceaux),
            g('remises_montant') + g('prix_baisses_montant') + g('offerts_montant'),
            g('remises_nombre') + g('prix_baisses_nombre') + g('offerts_nombre'), 'controle'))
    if g('tickets_zero'):
        points.append(_point(
            'tickets_zero', "Tickets à 0",
            "%s pour 0 avec des produits." % _pluriel(
                g('tickets_zero'), "addition encaissée", "additions encaissées"),
            0.0, g('tickets_zero'), 'controle'))
    if g('remboursements_nombre'):
        points.append(_point(
            'remboursements', "Remboursements",
            "%s (détail dans la rubrique Remboursements)." % _pluriel(
                g('remboursements_nombre'), "remboursement"),
            g('remboursements_montant'), g('remboursements_nombre'), 'controle'))
    if g('avant_ouverture_nombre'):
        points.append(_point(
            'avant_ouverture', "Ventes datées d'avant l'ouverture",
            "%s avant l'ouverture de cette session (tablette restée hors "
            "ligne, ou horloge en retard) et %s ici : la session "
            "précédente a un manquant, celle-ci un excédent." % (
                _pluriel(g('avant_ouverture_nombre'), "vente faite", "ventes faites"),
                _accord(g('avant_ouverture_nombre'), "encaissée", "encaissées")),
            g('avant_ouverture_montant'), g('avant_ouverture_nombre'), 'controle'))
    if g('ardoises_especes_nombre'):
        points.append(_point(
            'ardoises_especes', "Règlements d'ardoise en espèces",
            "%s dans la gestion pendant la session : cet argent n'est pas "
            "dans l'attendu du tiroir de la caisse." % _pluriel(
                g('ardoises_especes_nombre'), "règlement saisi", "règlements saisis"),
            g('ardoises_especes_montant'), g('ardoises_especes_nombre'), 'controle'))
    if g('hors_droits_nombre'):
        points.append(_point(
            'hors_droits', "Encaissements hors droits",
            "%s par une personne qui n'en a pas le droit (note sur "
            "l'addition)." % _pluriel(g('hors_droits_nombre'), "addition encaissée ou remboursée",
                                     "additions encaissées ou remboursées"),
            g('hors_droits_montant'), g('hors_droits_nombre'), 'manque'))
    rang = {'manque': 0, 'controle': 1}
    # Les additions pas encore arrivées d'abord : sans elles, le rapport est
    # incomplet.
    points.sort(key=lambda p: (p['cle'] != 'en_attente', rang[p['gravite']],
                               -abs(p['montant'])))
    return points
