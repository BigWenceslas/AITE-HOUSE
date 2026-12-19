# -*- coding: utf-8 -*-
"""La société sur le ticket de caisse (18.0.1.0.23).

La caisse charge déjà le nom, le N° TVA (``vat``), le registre du commerce
(``company_registry``) et le pays de la société ; elle charge en plus
``uses_default_logo`` (champ d'Odoo, vrai quand la société n'a pas de logo ou
garde le logo « Your logo » posé par Odoo à la création de la base) : le
ticket n'imprime alors plus ce logo d'exemple (gabarit
static/src/overrides/receipt_header.xml). Un vrai logo s'imprime comme
avant.
"""
from odoo import api, models


class ResCompany(models.Model):
    _inherit = 'res.company'

    @api.model
    def _load_pos_data_fields(self, config_id):
        champs = super()._load_pos_data_fields(config_id)
        if champs and 'uses_default_logo' not in champs:
            champs = champs + ['uses_default_logo']
        return champs
