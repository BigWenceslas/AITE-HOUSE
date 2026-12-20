# -*- coding: utf-8 -*-
"""Le prix d'un produit de la carte déjà posé, à la mise à niveau (pur Python).

Règle (18.0.1.0.10, menu d'ouverture du client) : un produit de la carte que
la base a déjà reçu prend le prix du menu SEULEMENT si son prix est encore
l'un des prix que le module a posés avant (liste ``prix_precedents`` du
produit dans data/carte_finale.json). Un prix changé par le client est gardé
et le bilan le dit, avec les deux valeurs. Les ventes passées gardent leur
prix (il est écrit sur chaque ligne de vente).
"""


def _entier(montant):
    return int(round(float(montant or 0)))


def prix_a_poser(prix_base, produit):
    """Que faire du prix ``prix_base`` d'un produit déjà posé, au regard de
    la ligne ``produit`` de la carte : ``None`` (déjà au prix du menu),
    ``'change'`` (encore à un ancien prix posé par le module : le mettre au
    prix du menu) ou ``'garde'`` (prix du client : le garder)."""
    prix = _entier(produit['prix'])
    if _entier(prix_base) == prix:
        return None
    anciens = {_entier(p) for p in produit.get('prix_precedents') or ()}
    return 'change' if _entier(prix_base) in anciens else 'garde'
