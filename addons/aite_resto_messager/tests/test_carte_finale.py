# -*- coding: utf-8 -*-
"""Recette du module de production : ce que l'installation pose (et ne pose pas).

Spécification : data/carte_finale.json (menu final PDF ; 6 produits repris de
l'ancien fichier Excel sur décision du client). Base de test installée à
froid : ``-i aite_resto_messager --without-demo=all``, langue fr_FR.
"""
from odoo.tests import TransactionCase, tagged
from odoo.tools import html2plaintext

from odoo.addons.aite_resto_messager.models import plan_salle
from odoo.addons.aite_resto_messager.models.carte import (
    MODULE_IDS, NOM_SOCIETE, charger_carte, cle_de, familles_a_plat)

MODULES_ATTENDUS = (
    'aite_pos_restaurant', 'aite_pos_credit', 'aite_pos_analytics', 'aite_pos_analytics_hr',
    'aite_house_restaurant', 'aite_stock_dashboard', 'aite_purchase_dashboard',
    'aite_direction_dashboard', 'aite_resto_messager')
# Ils tirent l'hôtel, ou posent d'autres données : jamais avec la carte de production.
MODULES_EXCLUS = ('aite_exec_dashboard', 'aite_demo_data', 'aite_hotel_management',
                  'aite_resto_carte_messager', 'aite_resto_messager_demo')
BIERES_65 = ("Kadji 65 cl", "33 Export 65 cl", "Castel 65 cl", "Booster Gin 65 cl",
             "Booster Mangue 65 cl", "Booster Zombie 65 cl", "Castle 65 cl", "Doppel 65 cl")
NOTE_REPRIS = "Repris de l'ancien fichier Excel, absent du menu final : à confirmer par le client"


@tagged('post_install', '-at_install', 'aite_resto_messager')
class TestCarteFinale(TransactionCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.carte = charger_carte()
        # Base de démonstration (aite_resto_messager_demo) : coûts, stock, équipe et
        # ventes de test y sont posés exprès ; les contrôles « aucune donnée
        # fictive » ne valent que pour la base de production.
        cls.base_de_demo = bool(cls.env['ir.module.module'].search_count(
            [('name', '=', 'aite_resto_messager_demo'), ('state', '=', 'installed')]))

    def _ref(self, nom):
        return self.env.ref('%s.%s' % (MODULE_IDS, nom))

    # ------------------------------------------------------------------
    # Un seul module installe toute la suite
    # ------------------------------------------------------------------

    def test_un_seul_module_installe_tout(self):
        Modules = self.env['ir.module.module']
        for nom in MODULES_ATTENDUS:
            self.assertEqual(Modules.search([('name', '=', nom)]).state, 'installed', nom)
        for nom in MODULES_EXCLUS:
            if nom == 'aite_resto_messager_demo' and self.base_de_demo:
                continue
            module = Modules.search([('name', '=', nom)])
            self.assertNotEqual(module.state, 'installed', nom)

    def test_dependances_du_manifeste(self):
        module = self.env['ir.module.module'].search([('name', '=', 'aite_resto_messager')])
        self.assertEqual(set(module.dependencies_id.mapped('name')),
                         {'aite_house_restaurant', 'aite_direction_dashboard'})

    # ------------------------------------------------------------------
    # La carte : chaque produit du fichier, au bon prix, dans la bonne famille
    # ------------------------------------------------------------------

    def test_chaque_produit_de_la_carte(self):
        produits = self.carte['produits']
        self.assertEqual(len(produits), 199)
        for p in produits:
            with self.subTest(produit=p['cle']):
                tmpl = self._ref('produit_' + p['cle'])
                self.assertEqual(tmpl.name, p['nom'])
                self.assertEqual(tmpl.list_price, p['prix'])
                self.assertEqual(tmpl.pos_categ_ids, self._ref('famille_' + cle_de(p['famille'])))
                self.assertEqual(tmpl.pos_categ_ids.name, p['famille'])
                self.assertEqual(tmpl.categ_id, self._ref('categorie_' + cle_de(p['categorie'])))
                self.assertEqual(tmpl.available_in_pos, p['disponible_pdv'])
                self.assertEqual(tmpl.is_storable, p['suivi_stock'])
                self.assertEqual(tmpl.type, 'consu')
                self.assertFalse(tmpl.taxes_id, "aucune taxe à la vente")
                self.assertFalse(tmpl.supplier_taxes_id, "aucune taxe à l'achat")
                self.assertFalse(tmpl.company_id, "produit partagé entre les sociétés")
                if not self.base_de_demo:
                    self.assertEqual(tmpl.standard_price, 0, "aucun coût posé")
                self.assertTrue(tmpl.active)
                if p['note_interne']:
                    self.assertIn(p['note_interne'][:40], html2plaintext(tmpl.description or ''))
                if p['description']:
                    self.assertIn(p['description'][:30], html2plaintext(tmpl.public_description or ''))
                choix = {l.attribute_id.name: l.value_ids.mapped('name')
                         for l in tmpl.attribute_line_ids}
                attendu = {self.carte['attributs'][a]['nom']: v for a, v in p['attributs'].items()}
                self.assertEqual({k: sorted(v) for k, v in choix.items()},
                                 {k: sorted(v) for k, v in attendu.items()})
        poses = self.env['ir.model.data'].search_count(
            [('module', '=', MODULE_IDS), ('model', '=', 'product.template')])
        self.assertEqual(poses, 199, "aucun produit en double ni en trop")

    def test_choix_sans_supplement_et_sans_variante(self):
        for cle, attr in self.carte['attributs'].items():
            attribut = self._ref('attribut_' + cle)
            self.assertEqual(attribut.name, attr['nom'])
            self.assertEqual(attribut.create_variant, 'no_variant')
            self.assertEqual(attribut.display_type, attr['affichage'])
            self.assertEqual(attribut.value_ids.mapped('name'), attr['valeurs'])
        valeurs = self.env['product.template.attribute.value'].search(
            [('product_tmpl_id', 'in', [self._ref('produit_' + p['cle']).id
                                        for p in self.carte['produits']])])
        self.assertTrue(valeurs)
        self.assertFalse(valeurs.filtered('price_extra'), "aucun supplément de prix")
        # une seule variante par produit (une seule touche en caisse)
        gambas = self._ref('produit_gambas')
        self.assertEqual(len(gambas.product_variant_ids), 1)

    def test_les_huit_bieres_65_cl(self):
        famille = self._ref('famille_bieres')
        for nom in BIERES_65:
            biere = self.env['product.template'].search([('name', '=', nom)])
            self.assertEqual(len(biere), 1, nom)
            self.assertEqual(biere.list_price, 2000, nom)
            self.assertTrue(biere.is_storable, nom)
            self.assertEqual(biere.pos_categ_ids, famille, nom)
            self.assertEqual(biere.cost_method, 'average', nom)
        for nom in ("Booster Zombie 65 cl", "Doppel 65 cl"):
            note = html2plaintext(self.env['product.template'].search([('name', '=', nom)]).description)
            self.assertIn("Orthographe à confirmer", note)
        for ancienne in ("Bière blonde 65 cl", "Bière brune 65 cl", "Bière 2000"):
            self.assertFalse(self.env['product.template'].search_count([('name', '=', ancienne)]))

    def test_produits_repris_de_l_excel(self):
        attendus = {
            'sardine': ("Sardine", 1000, "Suppléments", False, True),
            'pizza_trois_fromages': ("Pizza Trois fromages", 8000, "Pizzas", False, True),
            'salade_thon': ("Salade au thon", 0, "Salades", False, False),
            'bordeaux_blanc': ("Bordeaux blanc", 20000, "Vins blancs", True, True),
            'bleu_label': ("Bleu label", 60000, "Whisky & spiritueux", True, True),
            'biere_importee_33cl': ("Bière importée 33 cl", 2000, "Bières", True, True),
        }
        for cle, (nom, prix, famille, stock, en_caisse) in attendus.items():
            tmpl = self._ref('produit_' + cle)
            self.assertEqual((tmpl.name, tmpl.list_price, tmpl.pos_categ_ids.name,
                              tmpl.is_storable, tmpl.available_in_pos),
                             (nom, prix, famille, stock, en_caisse), cle)
            self.assertIn(NOTE_REPRIS, html2plaintext(tmpl.description), cle)
        thon = self._ref('produit_salade_thon')
        self.assertIn("Prix à saisir par le client, puis cocher Disponible dans le PdV",
                      html2plaintext(thon.description))
        self.assertIn("Blue Label ?", html2plaintext(self._ref('produit_bleu_label').description))
        # Restent non repris : remplacés par le menu final, ou en doublon.
        for nom in ("Jus naturel pressé", "Afternoon tea 2", "Bière blonde 65 cl"):
            self.assertFalse(self.env['product.template'].search_count([('name', '=', nom)]), nom)

    def test_boissons_suivies_sans_cout(self):
        suivies = [p for p in self.carte['produits'] if p['suivi_stock']]
        self.assertEqual(len(suivies), 56)
        for p in suivies:
            tmpl = self._ref('produit_' + p['cle'])
            self.assertIn("Prix d'achat à saisir (aucun coût posé par le module).",
                          html2plaintext(tmpl.description))
            if not self.base_de_demo:
                self.assertEqual(tmpl.standard_price, 0, p['cle'])
            self.assertEqual(tmpl.cost_method, 'average', p['cle'])
            self.assertEqual(tmpl.categ_id.complete_name.split(' / ')[0], "Bar", p['cle'])

    # ------------------------------------------------------------------
    # Familles, catégories, coût moyen
    # ------------------------------------------------------------------

    def test_familles_et_categories_meme_arbre(self):
        familles = familles_a_plat(self.carte)
        self.assertEqual(len(familles), 41)
        for nom, parent, _rang, couleur, _impr in familles:
            famille = self._ref('famille_' + cle_de(nom))
            categorie = self._ref('categorie_' + cle_de(nom))
            self.assertEqual(famille.name, nom)
            self.assertEqual(categorie.name, nom)
            self.assertEqual(famille.parent_id.name or None, parent, nom)
            self.assertEqual(categorie.parent_id.name or None, parent, nom)
            if couleur is not None:
                self.assertEqual(famille.color, couleur, nom)
        # trois niveaux au plus
        for famille in self.env['pos.category'].search([]):
            niveau, parent = 1, famille.parent_id
            while parent:
                niveau, parent = niveau + 1, parent.parent_id
            self.assertLessEqual(niveau, 3, famille.name)

    def test_bar_en_cout_moyen_plats_en_standard(self):
        bar = self._ref('categorie_bar')
        sous = self.env['product.category'].search([('id', 'child_of', bar.id)])
        self.assertEqual(len(sous), 17)
        for categorie in sous:
            self.assertEqual(categorie.property_cost_method, 'average', categorie.complete_name)
        self.assertEqual(self._ref('categorie_plats_chauds').property_cost_method, 'standard')
        self.assertEqual(self._ref('categorie_pizzas').property_cost_method, 'standard')

    # ------------------------------------------------------------------
    # La caisse, la salle, la société
    # ------------------------------------------------------------------

    def test_caisse_restaurant_et_salle(self):
        caisse = self.env['pos.config'].search(
            [('aite_mode_restaurant', '=', True), ('company_id', '=', self.env.company.id)])
        self.assertEqual(len(caisse), 1)
        self.assertEqual(caisse.name, "Restaurant")
        self.assertTrue(caisse.module_pos_restaurant)
        salle, emporter = caisse.floor_ids
        self.assertEqual(salle.name, "Salle")
        self.assertEqual(sorted(salle.table_ids.mapped('table_number')),
                         list(plan_salle.NUMEROS), "la salle, les 53 tables du plan réel")
        self.assertEqual(len(salle.table_ids), 53)
        self.assertEqual(emporter.name, "À emporter")
        self.assertEqual(sorted(emporter.table_ids.mapped('table_number')),
                         list(plan_salle.NUMEROS_EMPORTER), "la salle « À emporter », 300 à 339")
        self.assertTrue(caisse.aite_grouper_familles)
        self.assertTrue(caisse.payment_method_ids.filtered('is_aite_credit'),
                        "l'ardoise du restaurant est sur la caisse")

    def test_societe_renommee_seulement_si_nom_par_defaut(self):
        company = self.env.company
        self.assertEqual(company.name, NOM_SOCIETE, "base neuve : nom par défaut remplacé")
        self.assertEqual(company.city, "Douala")
        company.name = "Brasserie Akwa"
        self.env['aite.resto.messager.carte']._poser_partout()
        self.assertEqual(company.name, "Brasserie Akwa", "un vrai nom n'est jamais écrasé")

    # ------------------------------------------------------------------
    # Aucune donnée fictive en production
    # ------------------------------------------------------------------

    def test_aucune_donnee_fictive(self):
        if self.base_de_demo:
            self.skipTest("base de démonstration : les données de test y sont posées exprès")
        self.assertFalse(self.env['hr.employee'].with_context(active_test=False).search_count(
            [('aite_niveau_caisse', '!=', False)]), "aucune équipe fictive")
        for nom in ("Brice", "Nadège", "Loïc", "Clarisse", "Prisca", "Hervé", "Sandrine"):
            self.assertFalse(self.env['hr.employee'].with_context(active_test=False).search_count(
                [('name', '=', nom)]), nom)
        self.assertFalse(self.env['res.users'].with_context(active_test=False).search_count(
            [('login', 'in', ('caisse', 'manager', 'chef'))]), "aucun compte de démonstration")
        produits = self.env['product.product'].search(
            [('product_tmpl_id', 'in', self.env['ir.model.data'].search(
                [('module', '=', MODULE_IDS), ('model', '=', 'product.template')]).mapped('res_id'))])
        self.assertFalse(self.env['stock.quant'].search_count(
            [('product_id', 'in', produits.ids), ('quantity', '!=', 0)]), "aucun stock de départ")
        self.assertFalse(self.env['stock.move'].search_count([('product_id', 'in', produits.ids)]),
                         "aucun mouvement de stock")
        self.assertFalse(produits.filtered('standard_price'), "aucun coût")
        self.assertFalse(self.env['pos.order'].search_count([]), "aucune vente")
        self.assertFalse(self.env['pos.session'].search_count([]), "aucune session de caisse")
        self.assertFalse(self.env['purchase.order'].search_count([]), "aucun achat")
        self.assertFalse(self.env['account.move'].search_count(
            [('move_type', 'in', ('in_invoice', 'out_invoice'))]), "aucune facture")
        self.assertFalse(self.env['res.partner'].search_count([('supplier_rank', '>', 0)]),
                         "aucun fournisseur fictif")

    # ------------------------------------------------------------------
    # Le bilan, en français de manager
    # ------------------------------------------------------------------

    def test_bilan_lisible(self):
        action = self.env['aite.resto.messager.carte'].action_poser_carte()
        # Ce que le menu vient de faire (avant, le bilan gardé de
        # l'installation, voir test_bilan_memorise.py).
        message = action['params']['message'].replace('\u00a0', ' ').split(
            "Ce que ce menu vient de faire :\n")[1]
        self.assertIn("%s : Carte posée : 199 produits en 41 familles (dont 1 hors caisse en "
                      "attendant son prix : Salade au thon) ; salle « Salle » : 53 tables ; salle "
                      "« À emporter » : 40 tables."
                      % self.env.company.name, message)
        self.assertIn("Rien n'a été créé en double.", message)
        self.assertIn("La carte est à vous", message)
        self.assertIn("La carte ne pose aucune donnée de test", message)
        self.assertIn("Chaud — Petit déjeuner, Suppléments", message)
        self.assertIn("Pizza — Pizzas", message)
        self.assertIn("Bar — Bar", message)
        self.assertIn("Autre — aucune famille", message)
        self.assertNotIn("Créés cette fois", message, "rejouer ne crée rien")
        for technique in ("seed", "OK", "|", "Traceback", "None", "False"):
            self.assertNotIn(technique, message)

    def test_menu_poser_la_carte(self):
        menu = self.env.ref('aite_resto_messager.menu_poser_carte_messager')
        self.assertEqual(menu.name, "Poser la carte Le Messager")
        self.assertIn(self.env.ref('point_of_sale.group_pos_manager'), menu.groups_id)

    def test_menu_poser_la_carte_visible_et_jouable_par_le_manager(self):
        """Vérification du 16/12/2026 : le menu n'apparaissait chez PERSONNE,
        pas même l'administrateur. Odoo masque un menu dont l'action vise un
        modèle que l'utilisateur ne peut pas lire, et le modèle de la carte
        (abstrait) n'a aucun droit d'accès. L'action vise désormais la
        caisse : le manager du point de vente voit le menu et le joue ; une
        caissière ne le voit pas."""
        menu = self.env.ref('aite_resto_messager.menu_poser_carte_messager')
        Utilisateurs = self.env['res.users'].with_context(no_reset_password=True)
        manager = Utilisateurs.create({
            'name': "Manager du restaurant", 'login': 'essai_manager_carte',
            'groups_id': [(6, 0, [self.env.ref('base.group_user').id,
                                  self.env.ref('point_of_sale.group_pos_manager').id])]})
        caissiere = Utilisateurs.create({
            'name': "Caissière", 'login': 'essai_caissiere_carte',
            'groups_id': [(6, 0, [self.env.ref('base.group_user').id,
                                  self.env.ref('point_of_sale.group_pos_user').id])]})
        Menus = self.env['ir.ui.menu']
        self.assertIn(menu.id, Menus.with_user(manager)._visible_menu_ids(),
                      "le manager du point de vente doit voir le menu")
        self.assertNotIn(menu.id, Menus.with_user(caissiere)._visible_menu_ids())
        # Le manager le joue : la notification dit ce qui s'est passé.
        action = self.env.ref('aite_resto_messager.action_poser_carte_messager')
        resultat = action.with_user(manager).with_context(
            allowed_company_ids=self.env.company.ids).run()
        self.assertEqual(resultat['tag'], 'display_notification')
        self.assertIn("Carte posée : 199 produits",
                      resultat['params']['message'].replace('\u00a0', ' '))
