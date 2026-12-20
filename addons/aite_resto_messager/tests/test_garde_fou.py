# -*- coding: utf-8 -*-
"""Recette : la carte finale et l'ancienne carte de démonstration
(aite_resto_carte_messager) ne s'installent jamais ensemble ; une seconde
société reçoit sa caisse et sa salle, sans produit en double."""
from odoo.exceptions import UserError
from odoo.tests import TransactionCase, tagged

from odoo.addons.aite_resto_messager import garde_fou_avant_installation
from odoo.addons.aite_resto_messager.models import plan_salle
from odoo.addons.aite_resto_messager.models.carte import MODULE_IDS


@tagged('post_install', '-at_install', 'aite_resto_messager')
class TestGardeFou(TransactionCase):

    def _ancien(self):
        ancien = self.env['ir.module.module'].search([('name', '=', 'aite_resto_carte_messager')])
        if not ancien:
            # Livraison seule (zip) : l'ancien module n'est pas sur le serveur.
            self.skipTest("l'ancien module aite_resto_carte_messager n'est pas dans la liste "
                          "des applications de ce serveur : rien à refuser")
        return ancien

    def test_installation_refusee_si_l_ancienne_carte_est_la(self):
        ancien = self._ancien()
        garde_fou_avant_installation(self.env)   # base propre : rien n'est refusé
        for etat in ('installed', 'to install', 'to upgrade'):
            ancien.state = etat
            with self.assertRaises(UserError) as refus:
                garde_fou_avant_installation(self.env)
            self.assertIn("ne s'installent jamais ensemble", str(refus.exception))
            self.assertIn("aite_resto_carte_messager", str(refus.exception))

    def test_ancienne_carte_refusee_tant_que_la_carte_finale_est_installee(self):
        ancien = self._ancien()
        with self.assertRaises(UserError) as refus:
            ancien.button_install()
        self.assertIn("ne peut pas être installé", str(refus.exception))
        self.assertEqual(ancien.state, 'uninstalled')

    def test_seconde_societe(self):
        """Une seconde société (plan comptable camerounais) reçoit sa caisse
        « Restaurant », ses salles de 57 et 40 tables et le coût moyen de ses
        boissons ; les produits, partagés, ne sont pas créés en double."""
        produits = self.env['product.template'].search_count([])
        societe = self.env['res.company'].create({
            'name': "Le Messager Bonapriso", 'country_id': self.env.ref('base.cm').id,
            'currency_id': self.env.ref('base.XAF').id})
        self.env.user.company_ids |= societe
        self.env['account.chart.template'].try_loading('cm', societe, install_demo=False)
        caisse = self.env['pos.config'].search(
            [('company_id', '=', societe.id), ('aite_mode_restaurant', '=', True)])
        self.assertEqual(len(caisse), 1)
        self.assertEqual(sorted(caisse.floor_ids[:1].table_ids.mapped('table_number')),
                         list(plan_salle.NUMEROS))
        self.assertEqual(sorted(caisse.floor_ids[1:].table_ids.mapped('table_number')),
                         list(plan_salle.NUMEROS_EMPORTER))
        self.assertEqual(self.env['product.template'].search_count([]), produits)
        biere = self.env.ref(MODULE_IDS + '.produit_castel_65cl')
        self.assertEqual(biere.with_company(societe).cost_method, 'average')
        self.assertEqual(societe.name, "Le Messager Bonapriso", "un vrai nom n'est jamais écrasé")
