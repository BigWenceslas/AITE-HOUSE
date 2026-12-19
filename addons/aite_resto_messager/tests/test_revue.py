# -*- coding: utf-8 -*-
"""Recette des constats de la revue de livraison (18.0.1.0.0) :

1. une mise à niveau (ou le menu « Poser la carte ») ne crée jamais une
   caisse sans geste de l'utilisateur, même si le manager a décoché « Service
   à table contrôlé » ;
2. le garde-fou tient aussi quand les deux cartes sont demandées ensemble ;
3. le menu « Poser la carte » n'agit que sur les sociétés de l'utilisateur ;
5. le nom de la société n'est changé qu'une fois, jamais en doublon ;
6. un produit du même nom trouvé dans la base est gardé tel quel, et le
   bilan dit si son prix diffère de la carte.
"""
import json

from odoo.exceptions import UserError
from odoo.tests import TransactionCase, tagged

from odoo.addons.aite_resto_messager.models.carte import MODULE_IDS, NOM_SOCIETE, REGISTRE


@tagged('post_install', '-at_install', 'aite_resto_messager')
class TestRevueLivraison(TransactionCase):

    def _caisse(self):
        return self.env['pos.config'].search(
            [('company_id', '=', self.env.company.id), ('aite_mode_restaurant', '=', True)])

    # 1 ---------------------------------------------------------------

    def test_mise_a_niveau_ne_cree_aucune_caisse(self):
        caisse = self._caisse()
        self.assertEqual(len(caisse), 1)
        caisse.aite_mode_restaurant = False
        Caisses = self.env['pos.config'].with_context(active_test=False)
        avant = (Caisses.search_count([]), self.env['restaurant.floor'].search_count([]),
                 self.env['pos.payment.method'].search_count([]),
                 self.env['account.journal'].search_count([]))
        bilans = self.env['aite.resto.messager.carte']._poser_partout()
        self.env['aite.resto.messager.carte'].action_poser_carte()
        apres = (Caisses.search_count([]), self.env['restaurant.floor'].search_count([]),
                 self.env['pos.payment.method'].search_count([]),
                 self.env['account.journal'].search_count([]))
        self.assertEqual(apres, avant, "aucune caisse, salle, mode de paiement ni journal créé")
        self.assertFalse(caisse.aite_mode_restaurant, "un réglage décoché le reste")
        self.assertTrue(any("Rien n'a été créé en double" in b for b in bilans), bilans)

    # 2 ---------------------------------------------------------------

    def test_exclusion_dans_le_manifeste(self):
        nouveau = self.env['ir.module.module'].search([('name', '=', 'aite_resto_messager')])
        self.assertEqual(nouveau.exclusion_ids.mapped('name'), ['aite_resto_carte_messager'])

    def test_installation_simultanee_refusee(self):
        Modules = self.env['ir.module.module']
        ancien = Modules.search([('name', '=', 'aite_resto_carte_messager')])
        if not ancien:
            self.skipTest("l'ancien module n'est pas sur ce serveur (livraison seule)")
        nouveau = Modules.search([('name', '=', 'aite_resto_messager')])
        nouveau.state = 'uninstalled'    # comme sur une base neuve
        with self.assertRaises(UserError) as refus:
            (ancien | nouveau).button_install()
        self.assertIn("ne s'installent jamais ensemble", str(refus.exception))
        self.assertEqual(ancien.state, 'uninstalled')
        nouveau.state = 'to install'     # demandé juste avant, dans la liste des Apps
        with self.assertRaises(UserError):
            ancien.button_install()
        self.assertEqual(ancien.state, 'uninstalled')

    # 3 ---------------------------------------------------------------

    def test_menu_seulement_mes_societes(self):
        autre = self.env['res.company'].create({
            'name': "Société hors de mes droits", 'country_id': self.env.ref('base.cm').id,
            'currency_id': self.env.ref('base.XAF').id})
        action = self.env['aite.resto.messager.carte'].with_context(
            allowed_company_ids=[self.env.company.id]).action_poser_carte()
        self.assertNotIn(autre.name, action['params']['message'])
        self.assertIn(self.env.company.name, action['params']['message'])
        # Installation et mise à niveau : toutes les sociétés.
        bilans = self.env['aite.resto.messager.carte']._poser_partout()
        self.assertTrue(any(autre.name in b for b in bilans))

    # 5 ---------------------------------------------------------------

    def test_nom_par_defaut_jamais_en_doublon(self):
        self.env.company.name = NOM_SOCIETE
        societe = self.env['res.company'].create({
            'name': "Ma société", 'country_id': self.env.ref('base.cm').id,
            'currency_id': self.env.ref('base.XAF').id})
        self.env.user.company_ids |= societe
        self.env['account.chart.template'].try_loading('cm', societe, install_demo=False)
        self.assertEqual(societe.name, "Ma société", "jamais deux sociétés du même nom")
        caisse = self.env['pos.config'].search(
            [('company_id', '=', societe.id), ('aite_mode_restaurant', '=', True)])
        self.assertEqual(len(caisse.floor_ids[:1].table_ids), 53, "la carte est posée quand même")
        self.assertEqual(len(caisse.floor_ids[1:].table_ids), 40, "et la salle « À emporter »")
        registre = json.loads(self.env['ir.config_parameter'].get_param(REGISTRE))
        self.assertIn('societe:%d' % societe.id, registre)

    def test_nom_change_une_seule_fois(self):
        company = self.env.company
        company.name = "My Company"     # remis à un nom par défaut après la première pose
        self.env['aite.resto.messager.carte']._poser_partout()
        self.assertEqual(company.name, "My Company", "le nom n'est changé qu'à la première pose")

    # 6 ---------------------------------------------------------------

    def test_produit_du_meme_nom_garde_et_signale(self):
        modele = self.env.ref(MODULE_IDS + '.produit_espresso')
        self.env['ir.model.data'].search(
            [('module', '=', MODULE_IDS), ('name', '=', 'produit_espresso')]).unlink()
        Parametres = self.env['ir.config_parameter'].sudo()
        registre = set(json.loads(Parametres.get_param(REGISTRE))) - {'produit:espresso'}
        Parametres.set_param(REGISTRE, json.dumps(sorted(registre)))
        modele.list_price = 1800     # le produit d'Odoo, à son prix
        bilan = "\n".join(self.env['aite.resto.messager.carte']._poser_partout())
        self.assertEqual(self.env.ref(MODULE_IDS + '.produit_espresso'), modele, "lié, pas recréé")
        self.assertEqual(modele.list_price, 1800, "gardé tel quel")
        self.assertIn("Espresso", bilan)
        self.assertIn("1 800 F", bilan)
        self.assertIn("à vérifier", bilan)
