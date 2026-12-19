# -*- coding: utf-8 -*-
"""Recette du module de données de test : installer ce seul module installe la
carte finale, la suite restaurant, les quatre tableaux de bord, et des
données FICTIVES assez riches pour que chaque tableau de bord affiche des
chiffres (Direction, Achats, Stock & Inventaire, analyse de la caisse)."""
from datetime import timedelta

from odoo import fields
from odoo.tests import TransactionCase, tagged

from odoo.addons.aite_resto_messager.models.carte import MODULE_IDS
from odoo.addons.aite_resto_messager_demo.models.demo import (
    EQUIPE, FOURNISSEURS, MODULE_DEMO, donnees_demo)


@tagged('post_install', '-at_install', 'aite_resto_messager_demo')
class TestDonneesDeTest(TransactionCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        aujourd_hui = fields.Date.today()
        cls.du = (aujourd_hui - timedelta(days=30)).isoformat()
        cls.au = aujourd_hui.isoformat()
        cls.manager = cls.env['res.users'].search([('login', '=', 'manager')])

    def _produit(self, cle):
        return self.env.ref('%s.produit_%s' % (MODULE_IDS, cle)).product_variant_id

    # ------------------------------------------------------------------
    # Tout est installé, en un module
    # ------------------------------------------------------------------

    def test_un_seul_module_installe_tout(self):
        Modules = self.env['ir.module.module']
        for nom in ('aite_resto_messager', 'aite_house_restaurant', 'aite_pos_restaurant',
                    'aite_pos_credit', 'aite_pos_analytics', 'aite_pos_analytics_hr',
                    'aite_stock_dashboard', 'aite_purchase_dashboard', 'aite_direction_dashboard'):
            self.assertEqual(Modules.search([('name', '=', nom)]).state, 'installed', nom)
        for nom in ('aite_exec_dashboard', 'aite_demo_data', 'aite_hotel_management',
                    'aite_resto_carte_messager'):
            self.assertNotEqual(Modules.search([('name', '=', nom)]).state, 'installed', nom)
        self.assertEqual(self.env['ir.model.data'].search_count(
            [('module', '=', MODULE_IDS), ('model', '=', 'product.template')]), 199)

    # ------------------------------------------------------------------
    # L'équipe et les comptes
    # ------------------------------------------------------------------

    def test_equipe_a_codes(self):
        for nom, niveau, code in EQUIPE:
            employe = self.env['hr.employee'].search([('name', '=', nom)])
            self.assertEqual(len(employe), 1, nom)
            self.assertEqual((employe.aite_niveau_caisse, employe.pin), (niveau, code), nom)
        niveaux = set(self.env['hr.employee'].search(
            [('aite_niveau_caisse', '!=', False)]).mapped('aite_niveau_caisse'))
        self.assertEqual(niveaux, {'serveur', 'caissiere', 'superviseur', 'manager'})

    def test_comptes_de_demonstration(self):
        for login in ('caisse', 'manager', 'chef'):
            user = self.env['res.users'].search([('login', '=', login)])
            self.assertEqual(len(user), 1, login)
            self.assertTrue(user.email, login)
            # mot de passe = identifiant
            user.with_user(user)._check_credentials(
                {'type': 'password', 'login': login, 'password': login}, {'interactive': False})
        self.assertTrue(self.manager.has_group('point_of_sale.group_pos_manager'))
        self.assertTrue(self.manager.has_group('stock.group_stock_user'))
        self.assertTrue(self.manager.has_group('purchase.group_purchase_user'))
        self.assertTrue(self.manager.has_group('aite_pos_credit.group_pos_credit_user'))

    # ------------------------------------------------------------------
    # Coûts et stock des boissons
    # ------------------------------------------------------------------

    def test_couts_et_stock_des_boissons(self):
        boissons = donnees_demo()['boissons']
        self.assertEqual(len(boissons), 56)
        for cle, d in boissons.items():
            produit = self._produit(cle)
            self.assertTrue(produit.is_storable, cle)
            self.assertGreater(produit.standard_price, 0, cle)
            self.assertLess(produit.standard_price, produit.lst_price, cle)
            self.assertGreaterEqual(produit.qty_available, 0, "%s : jamais de stock négatif" % cle)
        # une boisson ni achetée, ni vendue, ni comptée : coût et stock de test intacts
        chivas = self._produit('chivas_18')
        self.assertEqual((chivas.standard_price, chivas.qty_available),
                         (boissons['chivas_18']['cout_estime'], boissons['chivas_18']['stock_depart']))
        # les produits repris de l'Excel ont aussi leur coût et leur stock de test
        for cle in ('bordeaux_blanc', 'bleu_label', 'biere_importee_33cl'):
            self.assertGreater(self._produit(cle).qty_available, 0, cle)
        # les plats n'ont ni coût ni stock
        self.assertFalse(self._produit('poulet_dg_entier').standard_price)
        self.assertFalse(self._produit('poulet_dg_entier').is_storable)

    def test_noms_fictifs(self):
        for cle, nom, _ville in FOURNISSEURS:
            fournisseur = self.env.ref('%s.%s' % (MODULE_DEMO, cle))
            self.assertEqual(fournisseur.name, nom)
            self.assertIn("(fictif)", nom)
        client = self.env.ref(MODULE_DEMO + '.client_ardoise')
        self.assertIn("fictif", client.name)

    # ------------------------------------------------------------------
    # Les quatre tableaux de bord affichent des chiffres
    # ------------------------------------------------------------------

    def test_analyse_de_la_caisse(self):
        Pos = self.env['aite.pos.dashboard'].with_user(self.manager)
        kpis = Pos.get_kpis(self.du, self.au)
        self.assertEqual(kpis['order_count'], 60)
        self.assertGreater(kpis['ca'], 0)
        self.assertGreater(kpis['cost'], 0, "le coût des boissons vendues (CMV)")
        self.assertGreater(kpis['margin'], 0)
        self.assertTrue(Pos.get_top_products(self.du, self.au, limit=5))
        self.assertTrue(Pos.get_category_breakdown(self.du, self.au))
        self.assertEqual(self.env['pos.session'].search_count([('state', '=', 'closed')]), 6)
        self.assertFalse(self.env['pos.session'].search_count([('state', '!=', 'closed')]),
                         "aucune caisse laissée ouverte")

    def test_ventes_dans_les_quatre_modes_de_paiement(self):
        """Chaque journée de test a une addition en Orange Money et une en
        Banque (aite_resto_messager 18.0.1.0.6), et une vente à emporter
        payée en Emporté, à une table de la salle « À emporter », une
        personne (18.0.1.0.7) ; les autres en Espèces ou en Mobile Money, une
        à l'ardoise."""
        self.env['res.lang']._activate_lang('fr_FR')
        paiements = self.env['pos.payment'].with_context(lang='fr_FR').search([])
        par_mode = {}
        for paiement in paiements:
            par_mode[paiement.payment_method_id.name] = par_mode.get(
                paiement.payment_method_id.name, 0) + 1
        self.assertEqual(par_mode.get("Orange Money"), 6, par_mode)
        self.assertEqual(par_mode.get("Banque"), 6, par_mode)
        self.assertGreater(par_mode.get("Espèces", 0), 0, par_mode)
        self.assertGreater(par_mode.get("Mobile Money", 0), 0, par_mode)
        self.assertEqual(par_mode.get("Ardoise client"), 1, par_mode)
        self.assertEqual(par_mode.get("Emporté"), 6, par_mode)
        self.assertEqual(sum(par_mode.values()), 60)
        emportees = paiements.filtered(lambda p: p.payment_method_id.name == "Emporté").pos_order_id
        self.assertEqual(set(emportees.mapped('table_id.floor_id.name')), {"À emporter"})
        self.assertEqual(set(emportees.mapped('customer_count')), {1})
        self.assertEqual(emportees.payment_ids.payment_method_id.journal_id.type, 'bank')

    def test_stock_et_inventaire(self):
        kpis = self.env['aite.stock.dashboard'].with_user(self.manager).get_kpis(self.du, self.au)
        self.assertGreater(kpis['total_value'], 0)
        self.assertGreater(kpis['refs_count'], 0)
        self.assertGreater(kpis['opening_value'], 0, "le stock de départ")
        self.assertGreater(kpis['in_value'], 0, "les réceptions fournisseurs")
        self.assertGreater(kpis['out_value'], 0, "les sorties (ventes)")
        self.assertGreater(kpis['pertes'], 0, "l'inventaire de contrôle (coulage)")
        self.assertGreater(kpis['rot_moy'], 0)

    def test_achats(self):
        kpis = self.env['aite.purchase.dashboard'].with_user(self.manager).get_kpis(self.du, self.au)
        self.assertEqual(kpis['orders_count'], 4)
        self.assertEqual(kpis['recus_count'], 3)
        self.assertEqual(kpis['pending_count'], 1)
        self.assertGreater(kpis['achats'], 0)
        self.assertGreater(kpis['encours'], 0, "factures fournisseurs à payer")
        self.assertGreater(kpis['retard'], 0, "une facture en retard")
        self.assertGreater(kpis['soon'], 0, "une facture à échéance proche")
        self.assertTrue(kpis['top_products'])

    def test_direction(self):
        Direction = self.env['aite.direction.dashboard'].with_user(self.manager)
        vue = Direction.get_overview(self.du, self.au)
        self.assertGreater(vue['pos']['ca'], 0)
        self.assertGreater(vue['stock']['total_value'], 0)
        self.assertGreater(vue['purchase']['achats'], 0)
        self.assertGreater(vue['credit']['outstanding'], 0, "la vente à l'ardoise")
        self.assertTrue(Direction.get_pos_tab(self.du, self.au)['top_products'])
        self.assertTrue(Direction.get_stock_tab(self.du, self.au)['by_category'])
        self.assertTrue(Direction.get_purchase_tab(self.du, self.au)['suppliers'])
        self.assertTrue(Direction.get_credit_tab(self.du, self.au)['top_debtors'])

    # ------------------------------------------------------------------
    # Une mise à niveau ne crée rien en double
    # ------------------------------------------------------------------

    def test_rejouer_ne_cree_rien(self):
        modeles = ('hr.employee', 'res.users', 'pos.order', 'pos.session', 'purchase.order',
                   'stock.move', 'account.move', 'res.partner', 'product.template')
        avant = {m: self.env[m].with_context(active_test=False).search_count([]) for m in modeles}
        bilans = self.env['aite.resto.messager.demo']._generer_partout()
        self.assertIn("rien, tout est déjà en place", " ".join(bilans))
        apres = {m: self.env[m].with_context(active_test=False).search_count([]) for m in modeles}
        self.assertEqual(apres, avant)

    def test_seconde_societe_sans_donnees_de_test(self):
        """Une seconde société de la base de démonstration ne reçoit pas de
        données de test (elles seraient incohérentes : produits partagés,
        ventes sans stock de départ) ; le bilan le dit."""
        societe = self.env['res.company'].create({
            'name': "Le Messager Bonapriso (test)", 'country_id': self.env.ref('base.cm').id,
            'currency_id': self.env.ref('base.XAF').id})
        self.env.user.company_ids |= societe
        self.env['account.chart.template'].try_loading('cm', societe, install_demo=False)
        self.assertFalse(self.env['hr.employee'].search_count(
            [('company_id', '=', societe.id), ('aite_niveau_caisse', '!=', False)]))
        self.assertFalse(self.env['pos.order'].search_count([('company_id', '=', societe.id)]))
        self.assertFalse(self.env['purchase.order'].search_count([('company_id', '=', societe.id)]))
        bilan = self.env['aite.resto.messager.demo']._generer_partout()
        self.assertTrue(any("déjà générées dans la société" in b for b in bilan), bilan)
