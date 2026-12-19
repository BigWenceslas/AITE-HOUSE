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
  place portrait a été posée, avec sa salle (``aite_portrait_ref`` :
  « gauche;haut;largeur;hauteur;salle ») ;
- sur la salle, le cadre du dessin portrait (``aite_portrait_largeur``,
  ``aite_portrait_hauteur``) et son image de fond (``aite_portrait_fond`` :
  les noms des blocs, écrits pour ce dessin).

Un module de plan (au Messager, aite_resto_messager) les pose. Ils sont
aussi visibles, en mode développeur, sur la fiche de la table et de la
salle (views/res_config_settings_views.xml) : c'est là qu'on donne sa place
portrait à une table ajoutée par le client. Rien ne change sans eux.

La caisse (static/src/utils/plan_portrait.js) n'affiche le dessin portrait
d'une salle que si TOUTES ses tables affichées ont une place portrait, sont
encore dans la même salle et à la place paysage de référence, à
``TOLERANCE_PORTRAIT`` pixels près (un glissement involontaire dans
« Modifier le plan » ne compte pas ; une table vraiment déplacée ou
agrandie, si), ne sont réunies à aucune autre, et ne se chevauchent pas en
portrait. Sinon — une table ajoutée, déplacée ou redimensionnée par le
client — toute la salle revient au dessin paysage mis à l'échelle : jamais
une table cachée ou posée sur une autre ; la caisse dit alors, sous le plan,
quelle table en est la cause.

La salle porte aussi « Demander le nombre de personnes »
(``aite_demander_personnes``, coché d'office ; demande du Messager du
19/12/2026 pour sa salle « À emporter ») : décoché, la caisse n'ouvre jamais
l'étape « personnes » pour une table de cette salle : l'addition s'y ouvre à
1 personne (la place de la table : voir ``PERSONNES_SANS_QUESTION`` dans
static/src/utils/personnes.js) ; le bouton du nombre de personnes n'y est
montré que pour corriger une addition venue d'une autre salle avec plus
d'une personne, et le ticket n'imprime pas « Invités ».
"""
from odoo import api, fields, models

CHAMPS_PORTRAIT_TABLE = ('aite_portrait_x', 'aite_portrait_y', 'aite_portrait_largeur',
                         'aite_portrait_hauteur', 'aite_portrait_ref')
CHAMPS_PORTRAIT_SALLE = ('aite_portrait_largeur', 'aite_portrait_hauteur', 'aite_portrait_fond')
# L'écart toléré, en pixels du dessin paysage, entre la place paysage du
# moment et la référence (chacune des quatre valeurs) : la même règle que la
# caisse (plan_portrait.js, TOLERANCE_REFERENCE). Une table glissée de
# quelques pixels dans « Modifier le plan » (salle à image de fond : Odoo
# n'aimante pas à la grille) garde son dessin portrait ; déplacée d'une
# place, non (les tables du Messager sont à 6 pixels l'une de l'autre, et
# font au moins 41 pixels).
TOLERANCE_PORTRAIT = 10


def reference_paysage(position_h, position_v, largeur, hauteur, salle_id):
    """La place paysage d'une table et sa salle, telles que
    ``aite_portrait_ref`` les garde : « gauche;haut;largeur;hauteur;salle »,
    nombres sans zéros inutiles (« 8;16;150;41;1 »)."""
    return ";".join(["%g" % round(float(v or 0), 2) for v in (position_h, position_v, largeur, hauteur)]
                    + ["%d" % (salle_id or 0)])


def reference_valable(reference, position_h, position_v, largeur, hauteur, salle_id):
    """Vrai si la place paysage du moment (et la salle) est celle de la
    ``reference``, à ``TOLERANCE_PORTRAIT`` pixels près sur chaque valeur."""
    try:
        valeurs = [float(v) for v in (reference or "").split(";")]
        if len(valeurs) != 5 or int(valeurs[4]) != (salle_id or 0):
            return False
    except (ValueError, OverflowError):
        return False
    return all(abs(float(actuelle or 0) - attendue) <= TOLERANCE_PORTRAIT
               for actuelle, attendue in zip((position_h, position_v, largeur, hauteur), valeurs))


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
        help="La place paysage et la salle (gauche;haut;largeur;hauteur;salle) qu'avait la "
             "table quand sa place portrait a été posée. Déplacée (de plus de 10 pixels), "
             "redimensionnée ou changée de salle depuis, la table n'est plus à cette place : sa "
             "salle s'affiche en paysage sur une tablette tenue en portrait.")

    def aite_poser_portrait(self, x, y, largeur, hauteur):
        """Pose la place portrait de la table (une seule), avec sa place paysage
        du moment pour référence. Rend vrai si quelque chose a changé."""
        self.ensure_one()
        valeurs = {
            'aite_portrait_x': x, 'aite_portrait_y': y,
            'aite_portrait_largeur': largeur, 'aite_portrait_hauteur': hauteur,
            'aite_portrait_ref': reference_paysage(
                self.position_h, self.position_v, self.width, self.height, self.floor_id.id),
        }
        if all(self[champ] == valeur for champ, valeur in valeurs.items()):
            return False
        self.write(valeurs)
        return True

    def write(self, vals):
        """Une place portrait écrite à la main (fiche de la table, mode
        développeur) prend la place paysage du moment pour référence, comme
        celle que pose un module de plan : il suffit de taper les quatre
        valeurs."""
        resultat = super().write(vals)
        if 'aite_portrait_ref' not in vals and any(
                champ in vals for champ in CHAMPS_PORTRAIT_TABLE[:4]):
            for table in self:
                reference = reference_paysage(
                    table.position_h, table.position_v, table.width, table.height,
                    table.floor_id.id) if table.aite_portrait_largeur > 0 else False
                if table.aite_portrait_ref != reference:
                    super(RestaurantTable, table).write({'aite_portrait_ref': reference})
        return resultat

    @property
    def aite_portrait_valide(self):
        """La table a une place portrait et est encore dans sa salle et à sa
        place paysage de référence, à ``TOLERANCE_PORTRAIT`` près (la même
        règle que la caisse)."""
        self.ensure_one()
        return bool(self.aite_portrait_largeur > 0 and self.aite_portrait_hauteur > 0
                    and self.aite_portrait_x >= 0 and self.aite_portrait_y >= 0
                    and reference_valable(self.aite_portrait_ref, self.position_h,
                                          self.position_v, self.width, self.height,
                                          self.floor_id.id))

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
        help="Les noms des blocs, écrits pour le dessin portrait (sous les tables). Une image "
             "remplacée ici n'est plus jamais touchée par le module de plan.")
    # Demande du Messager (19/12/2026) : « Les tables à emporter doivent-elles
    # demander le nombre de personnes ? Non c'est pas nécessaire. » Un réglage
    # par salle, coché d'office : rien ne change pour une salle existante ni
    # pour une salle créée ensuite. Décoché, la caisse ne pose la question
    # nulle part pour les tables de cette salle, et l'addition compte
    # PERSONNES_SANS_QUESTION personne (static/src/utils/personnes.js).
    aite_demander_personnes = fields.Boolean(
        "Demander le nombre de personnes", default=True,
        help="Coché : quand on ouvre une table libre de cette salle, la caisse demande combien "
             "de personnes s'y assoient, et l'écran de commande montre le bouton du nombre de "
             "personnes (« 2 personnes ») pour corriger. Décoché (par exemple pour une salle de "
             "tables à emporter) : la caisse ne pose jamais la question pour les tables de cette "
             "salle ; une addition ouverte sur une de ces tables compte 1 personne, sans bouton. "
             "Une addition venue d'une autre salle (« Déplacer ou réunir ») garde son nombre de "
             "personnes, et le bouton reste alors là pour le corriger. Le code de l'employé est "
             "toujours demandé. Les caisses le voient à leur prochain chargement.")

    @api.model
    def _load_pos_data_fields(self, config_id):
        champs = super()._load_pos_data_fields(config_id)
        return champs + list(CHAMPS_PORTRAIT_SALLE) + ['aite_demander_personnes'] \
            if champs else champs
