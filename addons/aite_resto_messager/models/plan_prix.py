# -*- coding: utf-8 -*-
"""Le prix d'un produit de la carte déjà posé, à la mise à niveau (pur Python).

Règle (18.0.1.0.10, menu d'ouverture du client) : un produit de la carte que
la base a déjà reçu prend le prix du menu SEULEMENT si son prix est encore
l'un des prix que le module a posés avant (liste ``prix_precedents`` du
produit dans data/carte_finale.json). Un prix changé par le client est gardé
et le bilan le dit, avec les deux valeurs. Les ventes passées gardent leur
prix (il est écrit sur chaque ligne de vente).

Une seule fois, à la mise à niveau vers 18.0.1.0.10 (``aligner_menu``) : un
produit du menu d'ouverture (``menu_ouverture`` dans la carte) dont le prix
diffère du menu prend le prix du menu, même changé à la main (demande du
20/12/2026 : « ce qu'il y a déjà mais dont le prix est différent, tu
modifies »). Ensuite, la règle ci-dessus.
"""


def _entier(montant):
    return int(round(float(montant or 0)))


def prix_a_poser(prix_base, produit, aligner_menu=False):
    """Que faire du prix ``prix_base`` d'un produit déjà posé, au regard de
    la ligne ``produit`` de la carte : ``None`` (déjà au prix du menu),
    ``'change'`` (encore à un ancien prix posé par le module : le mettre au
    prix du menu) ou ``'garde'`` (prix du client : le garder). Avec
    ``aligner_menu``, un produit du menu d'ouverture est mis au prix du menu."""
    prix = _entier(produit['prix'])
    if _entier(prix_base) == prix:
        return None
    if aligner_menu and produit.get('menu_ouverture'):
        return 'change'
    anciens = {_entier(p) for p in produit.get('prix_precedents') or ()}
    return 'change' if _entier(prix_base) in anciens else 'garde'
