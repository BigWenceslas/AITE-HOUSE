# -*- coding: utf-8 -*-
"""Garde-fou, dans l'autre sens que le pre_init_hook : tant que la carte
finale est installée, l'ancien module de démonstration
aite_resto_carte_messager (une autre carte) ne s'installe pas."""
from odoo import models
from odoo.exceptions import UserError

from odoo.addons.aite_resto_messager import ANCIEN_MODULE, message_garde_fou_inverse


class IrModuleModule(models.Model):
    _inherit = 'ir.module.module'

    def button_install(self):
        if ANCIEN_MODULE in self.mapped('name') and self.sudo().search_count(
                [('name', '=', 'aite_resto_messager'), ('state', 'in', ('installed', 'to upgrade'))]):
            raise UserError(message_garde_fou_inverse())
        return super().button_install()
