# -*- coding: utf-8 -*-
"""Odoo 18 : tout article est « consu » ; seul ``is_storable`` dit qu'il est
suivi en stock. Un plat vendu en caisse (non suivi en stock, mouvement de
sortie fait, aucun stock) ne doit jamais apparaître dans le tableau de bord
Stock comme une « rupture » (constat de l'essai du Messager : 13 plats en
rupture, « 69 références » pour 56 boissons suivies)."""
from datetime import timedelta

from odoo import fields
from odoo.tests import TransactionCase, tagged


@tagged('post_install', '-at_install', 'aite_stock')
class TestArticlesNonSuivis(TransactionCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.dashboard = cls.env['aite.stock.dashboard']
        cls.categ_plats = cls.env['product.category'].create({'name': "Plats test"})
        cls.categ_bar = cls.env['product.category'].create({'name': "Boissons test"})
        warehouse = cls.env['stock.warehouse'].search(
            [('company_id', '=', cls.env.company.id)], limit=1)
        cls.stock_loc = warehouse.lot_stock_id
        cls.client = cls.env.ref('stock.stock_location_customers')
        cls.plat = cls.env['product.product'].create({
            'name': "Poulet DG test", 'type': 'consu', 'is_storable': False,
            'categ_id': cls.categ_plats.id, 'list_price': 6000.0})
        cls.biere = cls.env['product.product'].create({
            'name': "Bière test 65 cl", 'type': 'consu', 'is_storable': True,
            'categ_id': cls.categ_bar.id, 'list_price': 2000.0, 'standard_price': 600.0})

    def _vendre(self, produit, quantite):
        mouvement = self.env['stock.move'].create({
            'name': produit.name, 'product_id': produit.id, 'product_uom_qty': quantite,
            'product_uom': produit.uom_id.id, 'location_id': self.stock_loc.id,
            'location_dest_id': self.client.id})
        mouvement._action_confirm()
        mouvement._action_assign()
        mouvement.quantity = quantite
        mouvement.picked = True
        mouvement._action_done()
        self.env.flush_all()
        return mouvement

    def test_plat_vendu_non_suivi_absent_du_tableau_de_bord(self):
        self.env['stock.quant'].with_context(inventory_mode=True).create({
            'product_id': self.biere.id, 'location_id': self.stock_loc.id,
            'inventory_quantity': 24})._apply_inventory()
        self._vendre(self.biere, 4)
        self._vendre(self.plat, 3)
        self.assertEqual(self._vendre(self.plat, 1).state, 'done')
        ids = {r['id'] for r in self.dashboard.get_stock_list()}
        self.assertIn(self.biere.id, ids, "la boisson suivie en stock est listée")
        self.assertNotIn(self.plat.id, ids, "un plat non suivi en stock n'est pas listé")
        noms_alertes = {r['name'] for r in self.dashboard.get_alert_products()['rows']}
        self.assertNotIn(self.plat.name, noms_alertes)
        noms = {c['name'] for c in self.dashboard.get_categories()}
        self.assertIn("Boissons test", noms)
        self.assertNotIn("Plats test", noms, "le filtre ne propose pas les familles de plats")
        jour = fields.Date.context_today(self.env.user)
        kpis = self.dashboard.get_kpis(fields.Date.to_string(jour - timedelta(days=30)),
                                       fields.Date.to_string(jour))
        self.assertEqual(kpis['rupt_count'], 0, "aucune rupture : seule la bière est suivie")
