# -*- coding: utf-8 -*-
"""FACTICE — jamais livré. Un modèle d'écran de cuisine réduit à ce que les
tests d'Odoo Community montrent du vrai (nom du modèle, ``name``,
``pos_config_ids``, ``category_ids``), plus une société et des étapes par
défaut (supposées). Il n'affiche rien et ne reçoit aucune commande."""
from odoo import fields, models


class EcranFactice(models.Model):
    _name = 'pos_preparation_display.display'
    _description = "FACTICE — écran de cuisine"

    name = fields.Char("Nom", required=True)
    active = fields.Boolean(default=True)
    company_id = fields.Many2one('res.company', string="Société", required=True,
                                 default=lambda self: self.env.company)
    pos_config_ids = fields.Many2many('pos.config', string="Caisses")
    category_ids = fields.Many2many('pos.category', string="Familles")
    stage_ids = fields.One2many('pos_preparation_display.stage', 'preparation_display_id',
                                string="Étapes",
                                default=lambda self: [(0, 0, {'name': nom}) for nom in
                                                      ("À préparer", "Prêt", "Servi")])


class EtapeFactice(models.Model):
    _name = 'pos_preparation_display.stage'
    _description = "FACTICE — étape d'un écran de cuisine"
    _order = 'sequence, id'

    name = fields.Char("Nom", required=True)
    sequence = fields.Integer(default=10)
    preparation_display_id = fields.Many2one('pos_preparation_display.display', string="Écran",
                                             ondelete='cascade')
