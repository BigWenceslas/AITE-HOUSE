# -*- coding: utf-8 -*-
"""Garde-fou, dans l'autre sens que le pre_init_hook : tant que la carte
finale est installée, l'ancien module de démonstration
aite_resto_carte_messager (une autre carte) ne s'installe pas."""
from odoo import models
from odoo.exceptions import UserError

from odoo.addons.aite_resto_messager import ANCIEN_MODULE, message_garde_fou_inverse

NOUVEAU_MODULE = 'aite_resto_messager'


class IrModuleModule(models.Model):
    _inherit = 'ir.module.module'

    def button_install(self):
        """Refus clair, avant tout chargement : l'ancienne carte demandée alors
        que la carte finale est installée, à installer ou à mettre à niveau,
        ou les deux demandées ensemble. (Le manifeste porte aussi
        ``excludes`` : Odoo refuse de même tant que ce module n'est pas encore
        installé, avec son message standard.)"""
        noms = set(self.mapped('name'))
        if ANCIEN_MODULE in noms and (NOUVEAU_MODULE in noms or self.sudo().search_count(
                [('name', '=', NOUVEAU_MODULE),
                 ('state', 'in', ('installed', 'to install', 'to upgrade'))])):
            raise UserError(message_garde_fou_inverse())
        return super().button_install()
