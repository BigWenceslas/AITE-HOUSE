# -*- coding: utf-8 -*-
"""Restaurant Le Messager — module de production.

La carte finale (data/carte_finale.json, 199 produits) est posée UNE FOIS par
``aite.resto.messager.carte`` (models/carte.py) :
- à l'installation et à chaque mise à niveau (data/carte_data.xml), dans
  chaque société qui a un plan comptable et une caisse au service à table
  contrôlé ; une fois posée, la carte appartient au client (rien d'existant
  n'est modifié, rien de ce qu'il a retiré ne revient) ; les salles (« Salle »,
  53 tables en 6 blocs, et « À emporter », 40 tables : models/plan_salle.py) et,
  sur Odoo Enterprise, les quatre
  écrans de cuisine (models/plan_ecrans.py) suivent la même règle ;
- juste après le premier chargement d'un plan comptable (base neuve installée
  d'un seul geste : Odoo charge le plan APRÈS les données des modules,
  models/account_chart_template.py) ;
- à la demande : Point de Vente → Configuration → « Poser la carte Le Messager ».

Garde-fou : ce module et l'ancien module de démonstration
aite_resto_carte_messager posent deux cartes différentes ; ils ne s'installent
jamais ensemble (pre_init_hook ci-dessous, et models/ir_module.py pour l'autre
sens).
"""
from odoo.exceptions import UserError

ANCIEN_MODULE = 'aite_resto_carte_messager'
ETATS_PRESENTS = ('installed', 'to install', 'to upgrade')


def message_garde_fou():
    # Texte français sans _() : appelé hors d'une méthode d'instance (crochet).
    return (
        "Le module « Restaurant Le Messager (carte finale) » ne peut pas être installé : cette "
        "base porte déjà l'ancien module de démonstration « Carte du restaurant Le Messager » "
        "(aite_resto_carte_messager). Les deux posent deux cartes différentes et ne "
        "s'installent jamais ensemble. Installez la carte finale sur une base neuve.")


def message_garde_fou_inverse():
    return (
        "L'ancien module de démonstration « Carte du restaurant Le Messager » "
        "(aite_resto_carte_messager) ne peut pas être installé : cette base porte la carte "
        "finale du Messager (aite_resto_messager). Les deux posent deux cartes différentes et "
        "ne s'installent jamais ensemble.")


def garde_fou_avant_installation(env):
    """Refuse l'installation si l'ancienne carte de démonstration est (ou va
    être) installée dans la base : rien n'est posé, le message dit pourquoi."""
    ancien = env['ir.module.module'].sudo().search(
        [('name', '=', ANCIEN_MODULE), ('state', 'in', ETATS_PRESENTS)], limit=1)
    if ancien:
        raise UserError(message_garde_fou())


from . import models  # noqa: E402 — models/ir_module.py importe les textes ci-dessus
