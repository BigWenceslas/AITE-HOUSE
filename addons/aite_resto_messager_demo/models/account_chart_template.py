# -*- coding: utf-8 -*-
"""Base neuve installée d'un seul geste : le plan comptable est chargé APRÈS
les données des modules. La carte de production est posée juste après ce
premier chargement (aite_resto_messager), puis les données de test sont
générées, dans la société concernée."""
import logging

from odoo import models

_logger = logging.getLogger(__name__)


class AccountChartTemplate(models.AbstractModel):
    _inherit = 'account.chart.template'

    def _load(self, template_code, company, install_demo, force_create=True):
        company = company or self.env.company
        premier = not company.chart_template
        res = super()._load(template_code, company, install_demo, force_create)
        if premier:
            env = self.env(context=dict(self.env.context, allowed_company_ids=[company.id]),
                           su=True)
            bilan = env['aite.resto.messager.demo']._generer_societe(company)
            _logger.info("Données de test Le Messager — %s : %s", company.name, bilan)
        return res
