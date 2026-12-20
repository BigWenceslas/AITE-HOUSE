# -*- coding: utf-8 -*-
"""Réglages du Point de Vente : la case « Service à table contrôlé » et ce
qu'elle pose à l'écran, avant enregistrement (parties 4.3 et 4.4) ; le délai
de l'orange et le refus des produits épuisés (incrément 5) ; garder l'employé
identifié et une couleur par envoi (demandes du Messager du 19/12/2026)."""
from odoo import api, fields, models

from .pos_config import REGLAGES_DU_MODE, phrase_delai, phrase_identification


class ResConfigSettings(models.TransientModel):
    _inherit = 'res.config.settings'

    pos_aite_mode_restaurant = fields.Boolean(
        related='pos_config_id.aite_mode_restaurant', readonly=False)
    pos_aite_vente_sans_table = fields.Boolean(
        related='pos_config_id.aite_vente_sans_table', readonly=False)
    pos_aite_delai_alerte = fields.Integer(
        related='pos_config_id.aite_delai_alerte', readonly=False)
    # Garder l'employé identifié (minutes sans activité ; 0 = le code à
    # chaque table) et sa phrase, qui suit le nombre tapé.
    pos_aite_delai_identification = fields.Integer(
        related='pos_config_id.aite_delai_identification', readonly=False)
    pos_aite_phrase_identification = fields.Char(
        string="Ce qui va se passer (employé gardé)", compute='_compute_pos_aite_phrase_identification')
    # Une couleur par envoi sur le plan (décochée d'office).
    pos_aite_couleur_par_envoi = fields.Boolean(
        related='pos_config_id.aite_couleur_par_envoi', readonly=False)
    pos_aite_refus_epuise = fields.Boolean(
        related='pos_config_id.aite_refus_epuise', readonly=False)
    # 18.0.1.0.14 : l'addition groupée par famille ; les familles qu'aucune
    # imprimante de préparation ne prend.
    pos_aite_grouper_familles = fields.Boolean(
        related='pos_config_id.aite_grouper_familles', readonly=False)
    # Plusieurs groupes sur une même table (12, 12B) : se change caisse fermée.
    pos_aite_groupes_table = fields.Boolean(
        related='pos_config_id.aite_groupes_table', readonly=False)
    pos_aite_familles_orphelines = fields.Text(
        related='pos_config_id.aite_familles_orphelines')
    # La phrase « ce qui va se passer » du délai : le nombre suit le réglage,
    # à l'écran, pendant que le manager le tape (partie 4.3).
    pos_aite_phrase_delai = fields.Char(
        string="Ce qui va se passer", compute='_compute_pos_aite_phrase_delai')

    @api.depends('pos_aite_delai_alerte', 'pos_aite_couleur_par_envoi')
    def _compute_pos_aite_phrase_delai(self):
        for reglages in self:
            reglages.pos_aite_phrase_delai = phrase_delai(
                reglages.pos_aite_delai_alerte, reglages.pos_aite_couleur_par_envoi)

    @api.depends('pos_aite_delai_identification')
    def _compute_pos_aite_phrase_identification(self):
        for reglages in self:
            reglages.pos_aite_phrase_identification = phrase_identification(
                reglages.pos_aite_delai_identification)

    @api.onchange('pos_aite_mode_restaurant')
    def _onchange_pos_aite_mode_restaurant(self):
        if self.pos_aite_mode_restaurant:
            for champ, valeur in REGLAGES_DU_MODE.items():
                self['pos_' + champ] = valeur
