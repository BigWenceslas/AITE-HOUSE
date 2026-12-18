# -*- coding: utf-8 -*-
"""Le dessin portrait du plan de salle (demande du Messager : « Il y'a trop
d'espace vide et les table sont trop petit. Il faut augmenter la taille et
les employés vont travailler avec cette orientation de l'écran » — tablette
tenue en portrait).

Odoo n'a qu'un dessin par salle, en paysage : sur une tablette tenue en
portrait, la caisse le met à l'échelle de la largeur (18.0.1.0.19), et il
n'occupe plus que le haut de l'écran. Ce module ajoute un SECOND dessin,
facultatif, pour l'écran plus haut que large :

- sur chaque table, sa place en portrait (``aite_portrait_x``,
  ``aite_portrait_y``, ``aite_portrait_largeur``, ``aite_portrait_hauteur``,
  en pixels du dessin portrait), et la place paysage qu'elle avait quand la
  place portrait a été posée (``aite_portrait_ref`` : « gauche;haut;largeur;
  hauteur ») ;
- sur la salle, le cadre du dessin portrait (``aite_portrait_largeur``,
  ``aite_portrait_hauteur``) et son image de fond (``aite_portrait_fond`` :
  les noms des blocs, écrits pour ce dessin).

Ces champs ne s'éditent pas à la main : un module de plan (au Messager,
aite_resto_messager) les pose. Rien ne change sans eux.

La caisse (static/src/utils/plan_portrait.js) n'affiche le dessin portrait
d'une salle que si TOUTES ses tables affichées ont une place portrait, sont
encore à la place paysage de référence (une table déplacée ou agrandie dans
« Modifier le plan » d'Odoo n'y est plus), ne sont réunies à aucune autre, et
ne se chevauchent pas en portrait. Sinon — une table ajoutée, déplacée ou
redimensionnée par le client — toute la salle revient au dessin paysage mis
à l'échelle : jamais une table cachée ou posée sur une autre.
"""
from odoo import api, fields, models

CHAMPS_PORTRAIT_TABLE = ('aite_portrait_x', 'aite_portrait_y', 'aite_portrait_largeur',
                         'aite_portrait_hauteur', 'aite_portrait_ref')
CHAMPS_PORTRAIT_SALLE = ('aite_portrait_largeur', 'aite_portrait_hauteur', 'aite_portrait_fond')


def reference_paysage(position_h, position_v, largeur, hauteur):
    """La place paysage d'une table, telle que ``aite_portrait_ref`` la garde :
    « gauche;haut;largeur;hauteur », nombres sans zéros inutiles (« 8;16;150;41 »).
    La caisse la compare, à un demi-pixel près, à la place paysage du moment."""
    return ";".join("%g" % round(float(v or 0), 2) for v in (position_h, position_v, largeur, hauteur))


class RestaurantTable(models.Model):
    _inherit = 'restaurant.table'

    aite_portrait_x = fields.Float("Gauche en portrait", copy=False)
    aite_portrait_y = fields.Float("Haut en portrait", copy=False)
    aite_portrait_largeur = fields.Float(
        "Largeur en portrait", copy=False,
        help="Vide : la table n'a pas de place sur le dessin portrait ; sa salle s'affiche "
             "alors en paysage sur une tablette tenue en portrait.")
    aite_portrait_hauteur = fields.Float("Hauteur en portrait", copy=False)
    aite_portrait_ref = fields.Char(
        "Place paysage de référence", copy=False,
        help="La place paysage (gauche;haut;largeur;hauteur) qu'avait la table quand sa place "
             "portrait a été posée. Déplacée ou redimensionnée depuis, la table n'est plus à "
             "cette place : sa salle s'affiche en paysage sur une tablette tenue en portrait.")

    def aite_poser_portrait(self, x, y, largeur, hauteur):
        """Pose la place portrait de la table (une seule), avec sa place paysage
        du moment pour référence. Rend vrai si quelque chose a changé."""
        self.ensure_one()
        valeurs = {
            'aite_portrait_x': x, 'aite_portrait_y': y,
            'aite_portrait_largeur': largeur, 'aite_portrait_hauteur': hauteur,
            'aite_portrait_ref': reference_paysage(
                self.position_h, self.position_v, self.width, self.height),
        }
        if all(self[champ] == valeur for champ, valeur in valeurs.items()):
            return False
        self.write(valeurs)
        return True

    @property
    def aite_portrait_valide(self):
        """La table a une place portrait et est encore à sa place paysage de
        référence (la même règle que la caisse)."""
        self.ensure_one()
        return bool(self.aite_portrait_largeur > 0 and self.aite_portrait_hauteur > 0
                    and self.aite_portrait_ref == reference_paysage(
                        self.position_h, self.position_v, self.width, self.height))

    @api.model
    def _load_pos_data_fields(self, config_id):
        champs = super()._load_pos_data_fields(config_id)
        return champs + list(CHAMPS_PORTRAIT_TABLE) if champs else champs


class RestaurantFloor(models.Model):
    _inherit = 'restaurant.floor'

    aite_portrait_largeur = fields.Integer(
        "Largeur du dessin portrait", copy=False,
        help="Le cadre du dessin portrait de la salle, en pixels : la caisse le met à "
             "l'échelle d'un écran plus haut que large.")
    aite_portrait_hauteur = fields.Integer("Hauteur du dessin portrait", copy=False)
    aite_portrait_fond = fields.Image(
        "Image de fond en portrait", copy=False,
        help="Les noms des blocs, écrits pour le dessin portrait (sous les tables).")

    @api.model
    def _load_pos_data_fields(self, config_id):
        champs = super()._load_pos_data_fields(config_id)
        return champs + list(CHAMPS_PORTRAIT_SALLE) if champs else champs
