# -*- coding: utf-8 -*-
"""Base neuve installée d'un seul geste : Odoo charge le plan comptable APRÈS
les données des modules ; aite_pos_restaurant crée la caisse « Restaurant »
juste après ce premier chargement, et la carte est posée aussitôt, dans la
société concernée.
Une erreur n'empêche jamais le chargement du plan comptable : elle est écrite
dans le journal du serveur, et le menu « Poser la carte Le Messager » rejoue
la pose. Le bilan de la pose remplace, dans le bilan gardé de l'installation
(montré par ce menu), la ligne « pas encore de plan comptable » de la société.
"""
import logging

from odoo import models

_logger = logging.getLogger(__name__)


class AccountChartTemplate(models.AbstractModel):
    _inherit = 'account.chart.template'

    def _load(self, template_code, company, install_demo, *args, **kwargs):
        # *args/**kwargs : « force_create » n'existe que depuis la version
        # d'Odoo 18 du 19/03/2025 ; les versions plus anciennes ne l'acceptent pas.
        company = company or self.env.company
        premier = not company.chart_template
        res = super()._load(template_code, company, install_demo, *args, **kwargs)
        if premier:
            env = self.env(context=dict(self.env.context, allowed_company_ids=[company.id]),
                           su=True)
            Carte = env['aite.resto.messager.carte']
            try:
                with env.cr.savepoint():
                    # Premier plan comptable : la caisse peut être créée (première pose).
                    caisse = Carte._caisse_restaurant(company, creer=True)
                    if caisse:
                        bilan = Carte._poser(company, caisse)
                        _logger.info("Carte Le Messager — %s : %s", company.name, bilan)
                        # Le bilan gardé de l'installation (montré par le
                        # menu) disait « pas encore de plan comptable » :
                        # il dit maintenant ce qui a été posé.
                        Carte._completer_bilan_memorise(company, "%s : %s" % (company.name, bilan))
            except Exception:  # noqa: BLE001 — le plan comptable doit se charger
                _logger.exception("Carte Le Messager — %s : la carte n'a pas pu être posée ; "
                                  "rejouer Point de Vente → Configuration → « Poser la carte "
                                  "Le Messager ».", company.name)
        return res
