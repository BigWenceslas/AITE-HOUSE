# -*- coding: utf-8 -*-
"""Recette : une fois posée, la carte appartient au client.

Le client corrige ses produits (à la main ou par un import Excel, colonne
« id » = __aite_resto_messager__.produit_<clé>), puis met le module à niveau
à chaque livraison. La mise à niveau (data/carte_data.xml →
``_poser_partout``) ne doit jamais remettre un nom, un prix, une famille, ni
faire revenir ce qu'il a archivé, sorti de la caisse ou supprimé ; elle pose
seulement ce qu'une version suivante du module ajoute à la carte.
"""
import copy
from unittest.mock import patch

from odoo.tests import TransactionCase, tagged

from odoo.addons.aite_resto_messager.models import carte as module_carte, plan_salle
from odoo.addons.aite_resto_messager.models.carte import MODULE_IDS, REGISTRE, charger_carte


@tagged('post_install', '-at_install', 'aite_resto_messager')
class TestCarteDuClient(TransactionCase):

    def _ref(self, nom):
        return self.env.ref('%s.%s' % (MODULE_IDS, nom))

    def _mettre_a_niveau(self, carte=None):
        """Ce que fait la mise à niveau du module ; ``carte`` : la carte d'une
        version suivante du module."""
        Carte = self.env['aite.resto.messager.carte']
        if carte is None:
            return "\n".join(Carte._poser_partout())
        with patch.object(module_carte, 'charger_carte', lambda: carte):
            return "\n".join(Carte._poser_partout())

    def _compter(self):
        return {modele: self.env[modele].with_context(active_test=False).search_count([])
                for modele in ('product.template', 'pos.category', 'product.category',
                               'product.attribute.value', 'restaurant.table')}

    def test_rejouer_ne_cree_rien(self):
        avant = self._compter()
        self._mettre_a_niveau()
        self._mettre_a_niveau()
        self.assertEqual(self._compter(), avant)

    def test_mise_a_niveau_ne_modifie_pas_les_produits_du_client(self):
        gambas = self._ref('produit_gambas')
        gambas.write({'name': "Gambas grillées du chef", 'list_price': 9500})
        kadji = self._ref('produit_kadji_65cl')
        kadji.write({'list_price': 2200, 'pos_categ_ids': [(6, 0, self._ref('famille_sans_alcool').ids)]})
        moet = self._ref('produit_moet')
        moet.active = False
        latte = self._ref('produit_latte')
        latte.available_in_pos = False
        thon = self._ref('produit_salade_thon')
        thon.write({'list_price': 4500, 'available_in_pos': True})   # le client a saisi le prix
        conso = self._ref('produit_conso')
        conso.attribute_line_ids.filtered(lambda l: l.attribute_id.name == "Diluant").unlink()
        supprime = self._ref('produit_sardine')
        supprime.unlink()
        avant = self._compter()

        self._mettre_a_niveau()

        self.assertEqual((gambas.name, gambas.list_price), ("Gambas grillées du chef", 9500))
        self.assertEqual(kadji.list_price, 2200)
        self.assertEqual(kadji.pos_categ_ids, self._ref('famille_sans_alcool'))
        self.assertFalse(moet.active, "un produit archivé le reste")
        self.assertFalse(latte.available_in_pos, "un produit sorti de la caisse le reste")
        self.assertEqual((thon.list_price, thon.available_in_pos), (4500, True))
        self.assertEqual(conso.attribute_line_ids.mapped('attribute_id.name'), ["Alcool"])
        self.assertFalse(self.env['product.template'].search_count([('name', '=', "Sardine")]),
                         "un produit supprimé par le client ne revient pas")
        self.assertEqual(self._compter(), avant)

    def test_familles_reglages_et_salle_du_client(self):
        pizzas = self._ref('famille_pizzas')
        pizzas.name = "Nos pizzas"
        categorie = self._ref('categorie_vins_blancs')
        categorie.property_cost_method = 'standard'
        caisse = self.env['pos.config'].search([('aite_mode_restaurant', '=', True)], limit=1)
        caisse.aite_grouper_familles = False
        salle = caisse.floor_ids[:1]
        salle.table_ids.filtered(lambda t: t.table_number in (11, 12)).unlink()
        self._ref('famille_kid_s_menu').unlink()

        self._mettre_a_niveau()

        self.assertEqual(pizzas.name, "Nos pizzas")
        self.assertEqual(categorie.property_cost_method, 'standard')
        self.assertFalse(caisse.aite_grouper_familles, "un réglage décoché le reste")
        self.assertEqual(sorted(salle.table_ids.mapped('table_number')),
                         [n for n in plan_salle.NUMEROS if n not in (11, 12)],
                         "la salle est celle du client : une table supprimée ne revient pas")
        self.assertFalse(self.env['pos.category'].search_count([('name', '=', "Kid's menu")]))

    def test_version_suivante_pose_seulement_le_nouveau(self):
        """Une version suivante ajoute un produit à une famille existante, un
        produit à une famille que le client a supprimée, une famille nouvelle
        et une valeur de choix : seul ce que la base n'a jamais reçu est posé,
        et jamais dans une famille supprimée."""
        self._ref('famille_kid_s_menu').unlink()
        suivante = copy.deepcopy(charger_carte())
        modele = dict(next(p for p in suivante['produits'] if p['cle'] == 'mojito'))
        suivante['produits'].append(dict(modele, cle='caipirinha', nom="Caïpirinha", prix=5000,
                                         note_interne=None, description=None))
        kid = dict(next(p for p in suivante['produits'] if p['cle'] == 'nuggets_frites'))
        suivante['produits'].append(dict(kid, cle='mini_pizza', nom="Mini pizza"))
        suivante['arbre'].append({'nom': "Boulangerie", 'niveau': 1, 'couleur_caisse': 5,
                                  'imprimante': "Froid", 'enfants': []})
        suivante['produits'].append(dict(kid, cle='pain_complet', nom="Pain complet",
                                         famille="Boulangerie", categorie="Boulangerie", prix=500))
        suivante['attributs']['diluant']['valeurs'].append("Tonic")

        message = self._mettre_a_niveau(suivante)

        caipi = self._ref('produit_caipirinha')
        self.assertEqual((caipi.list_price, caipi.pos_categ_ids.name), (5000, "Cocktails"))
        self.assertFalse(self.env['product.template'].search_count([('name', '=', "Mini pizza")]),
                         "jamais dans une famille supprimée par le client")
        self.assertEqual(self._ref('produit_pain_complet').pos_categ_ids.name, "Boulangerie")
        self.assertIn("Tonic", self._ref('attribut_diluant').value_ids.mapped('name'))
        self.assertNotIn("Tonic", self._ref('produit_conso').attribute_line_ids.value_ids.mapped('name'),
                         "un produit existant n'est jamais modifié")
        self.assertIn("Créés cette fois : 1 famille, 2 produits", message)
        self.assertFalse(self.env['pos.category'].search_count([('name', '=', "Kid's menu")]))

    def test_nouveau_prix_du_menu_seulement_sur_un_ancien_prix_du_module(self):
        """Menu d'ouverture (18.0.1.0.10) : un produit encore à un ancien prix
        posé par le module prend le prix du menu ; un prix changé par le
        client est gardé ; le bilan dit les deux ; ventes et autres produits
        intacts ; rejouer ne change plus rien."""
        latte, kadji = self._ref('produit_latte'), self._ref('produit_kadji_65cl')
        kadji.list_price = 2200     # le client a changé ce prix
        suivante = copy.deepcopy(charger_carte())
        for produit in suivante['produits']:
            if produit['cle'] == 'latte':
                produit.update(prix=3500, prix_precedents=[3000])
            if produit['cle'] == 'kadji_65cl':
                produit.update(prix=2500, prix_precedents=[2000])

        message = self._mettre_a_niveau(suivante)

        self.assertEqual(latte.list_price, 3500)
        self.assertEqual(kadji.list_price, 2200, "le prix du client est gardé")
        self.assertIn("Prix mis au prix du menu, 1 produit : Latte (3 000 F → 3 500 F).", message)
        self.assertIn("Prix gardés, changés par le restaurant, 1 produit : "
                      "Kadji 65 cl (2 200 F ; menu : 2 500 F).", message)
        self.assertEqual(self._ref('produit_espresso').list_price, 1500)
        avant = self._compter()
        message = self._mettre_a_niveau(suivante)
        self.assertNotIn("Prix mis au prix du menu", message)
        self.assertEqual((latte.list_price, kadji.list_price), (3500, 2200))
        self.assertEqual(self._compter(), avant)

    def test_menu_ouverture_une_fois_meme_un_prix_change_a_la_main(self):
        """Mise à niveau vers 18.0.1.0.10 d'une base posée avant : un produit
        du menu d'ouverture changé à la main reprend le prix du menu, une
        fois ; un produit absent du menu garde son prix ; ensuite, un prix
        changé à la main est gardé."""
        Carte = self.env['aite.resto.messager.carte']
        cle = 'reglage:prix_menu_ouverture:%d' % self.env.company.id
        self.assertIn(cle, Carte._registre())
        Carte._ecrire_registre(Carte._registre() - {cle})     # base d'avant 18.0.1.0.10
        kadji, omelette = self._ref('produit_kadji_65cl'), self._ref('produit_omelette_nature')
        kadji.list_price, omelette.list_price = 2200, 2700

        message = self._mettre_a_niveau()

        self.assertEqual(kadji.list_price, 2000)
        self.assertEqual(omelette.list_price, 2700, "absent du menu d'ouverture : gardé")
        self.assertIn("Prix mis au prix du menu, 1 produit : Kadji 65 cl (2 200 F → 2 000 F).", message)
        self.assertIn(cle, Carte._registre())
        kadji.list_price = 2300
        message = self._mettre_a_niveau()
        self.assertEqual(kadji.list_price, 2300, "après la première fois, le prix du client est gardé")
        self.assertNotIn("Prix mis au prix du menu", message)

    def test_registre_retient_ce_qui_a_ete_pose(self):
        registre = self.env['ir.config_parameter'].sudo().get_param(REGISTRE)
        for element in ('produit:kadji_65cl', 'famille:Bar', 'categorie:Bières',
                        'attribut:parfum', 'valeur:parfum:Stracciatella'):
            self.assertIn(element, registre)
        self.assertEqual(self.env['ir.config_parameter'].sudo().get_param('aite.carte_client'),
                         'messager')
