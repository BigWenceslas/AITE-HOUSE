# -*- coding: utf-8 -*-
"""Recette des écrans de cuisine, côté module livré.

L'application « Écran de cuisine » n'existe que sur Odoo Enterprise. Sans
elle (Odoo Community), la pose de la carte ne crée aucun écran et le dit ;
les imprimantes de préparation restent la solution. Avec elle, les quatre
écrans Chaud, Pizza, Froid, Bar sont créés une fois : ces tests-là, qui ont
besoin du modèle de l'écran, sont dans le module d'essai
tests/restaurant/factice_enterprise/aite_essai_ecran_cuisine (jamais livré).

Les tests d'ici passent dans les deux cas : chacun dit ce qu'il attend avec
et sans l'application.
"""
import json

from odoo.tests import TransactionCase, tagged

from odoo.addons.aite_resto_messager.models.carte import MODULE_IDS, REGISTRE
from odoo.addons.aite_resto_messager.models.plan_ecrans import MODELE_ECRAN, POSTES

MODULE_ECRAN = 'pos_preparation_display'


@tagged('post_install', '-at_install', 'aite_resto_messager')
class TestEcransCuisine(TransactionCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.Carte = cls.env['aite.resto.messager.carte']
        cls.caisse = cls.env['pos.config'].search(
            [('aite_mode_restaurant', '=', True), ('company_id', '=', cls.env.company.id)],
            order='id', limit=1)
        cls.avec_application = MODELE_ECRAN in cls.env

    def _ref(self, nom):
        return self.env.ref('%s.%s' % (MODULE_IDS, nom))

    def _cles_ecrans(self):
        registre = json.loads(self.env['ir.config_parameter'].sudo().get_param(REGISTRE))
        return {cle for cle in registre if cle.startswith('ecran_cuisine:')}

    def _bilan(self):
        # Ce que le menu vient de faire (sans le bilan gardé de l'installation).
        message = self.Carte.action_poser_carte()['params']['message'].replace('\u00a0', ' ')
        return message.split("Ce que ce menu vient de faire :\n")[1]

    def test_sans_l_application_aucun_ecran_et_le_bilan_le_dit(self):
        bilan = self._bilan()
        if self.avec_application:
            # Serveur qui a l'application : les quatre écrans de la caisse sont retenus.
            self.assertEqual(self._cles_ecrans(), {
                'ecran_cuisine:%d:%s' % (self.caisse.id, poste) for poste in POSTES})
            self.assertNotIn("n'a pas l'application", bilan)
            self.assertIn("Imprimantes de préparation : facultatives", bilan)
        else:
            self.assertFalse(self._cles_ecrans(), "rien n'est retenu : rien n'est créé")
            self.assertIn("Écrans de cuisine : ce serveur n'a pas l'application « Écran de "
                          "cuisine » (Odoo Enterprise) ; aucun écran n'est créé, les imprimantes "
                          "de préparation restent la solution.", bilan)
            self.assertIn("Imprimantes de préparation à créer", bilan)
        # Dans les deux cas, les familles de chaque poste sont dites.
        self.assertIn("Chaud — Petit déjeuner, Suppléments", bilan)
        self.assertIn("Bar — Bar", bilan)

    def test_application_sur_le_serveur_mais_pas_installee(self):
        """Serveur Enterprise où l'application n'est pas (encore) installée :
        le bilan dit de l'installer, ou qu'elle est en cours d'installation."""
        Modules = self.env['ir.module.module'].sudo()
        module = Modules.search([('name', '=', MODULE_ECRAN)])
        if self.avec_application:
            self.assertEqual(module.state, 'installed')
            return
        if not module:
            module = Modules.create({'name': MODULE_ECRAN, 'state': 'uninstalled'})
        module.state = 'uninstalled'
        bilan = self._bilan()
        self.assertIn("l'application « Écran de cuisine » est sur ce serveur mais n'est pas "
                      "installée ; aucun écran n'est créé. Installez-la (Applications)", bilan)
        self.assertIn("les imprimantes de préparation restent la solution", bilan)
        module.state = 'to install'
        bilan = self._bilan()
        self.assertIn("est en cours d'installation ; les quatre écrans Chaud, Pizza, Froid, Bar "
                      "sont créés à la fin de l'installation.", bilan)
        self.assertFalse(self._cles_ecrans())

    def test_familles_de_chaque_poste(self):
        """Chaque famille de la carte, et chaque sous-famille, va à UN poste :
        Chaud 15, Pizza 1, Froid 8, Bar 17 (41 familles)."""
        par_poste, _sans_poste = self.Carte._familles_par_poste()
        self.assertEqual(tuple(par_poste), POSTES)
        ids_carte = set(self.env['ir.model.data'].search(
            [('module', '=', MODULE_IDS), ('model', '=', 'pos.category')]).mapped('res_id'))
        compte = {poste: len(familles.filtered(lambda f: f.id in ids_carte))
                  for poste, familles in par_poste.items()}
        self.assertEqual(compte, {'Chaud': 15, 'Pizza': 1, 'Froid': 8, 'Bar': 17})
        toutes = self.env['pos.category']
        for familles in par_poste.values():
            self.assertFalse(toutes & familles, "jamais deux postes pour la même famille")
            toutes |= familles
        self.assertEqual(par_poste['Pizza'].filtered(lambda f: f.id in ids_carte),
                         self._ref('famille_pizzas'))
        bar = self._ref('famille_bar')
        self.assertEqual(par_poste['Bar'].filtered(lambda f: f.id in ids_carte),
                         self.env['pos.category'].search([('id', 'child_of', bar.id)]))
        for nom, poste in (('famille_poulet_dg', 'Chaud'), ('famille_omelettes_oeufs', 'Chaud'),
                           ('famille_glaces', 'Froid'), ('famille_salades', 'Froid'),
                           ('famille_bieres', 'Bar'), ('famille_cafe_the', 'Bar')):
            self.assertIn(self._ref(nom), par_poste[poste], nom)

    def test_familles_du_client(self):
        """Une famille renommée garde son poste ; une sous-famille ajoutée par
        le client sous une famille de la carte suit son parent ; une famille
        créée hors de la carte n'a pas de poste."""
        Familles = self.env['pos.category']
        pizzas = self._ref('famille_pizzas')
        pizzas.name = "Nos pizzas au feu de bois"
        calzones = Familles.create({'name': "Calzones", 'parent_id': pizzas.id})
        sous_calzones = Familles.create({'name': "Calzones sucrées", 'parent_id': calzones.id})
        traiteur = Familles.create({'name': "Traiteur"})
        par_poste, sans_poste = self.Carte._familles_par_poste()
        self.assertEqual(par_poste['Pizza'], pizzas | calzones | sous_calzones)
        self.assertIn(traiteur, sans_poste)
        for familles in par_poste.values():
            self.assertNotIn(traiteur, familles)

    def test_fin_de_chargement_sans_rien_a_faire(self):
        """La fin du chargement des modules (``_register_hook``) ne crée rien
        et ne casse rien quand l'application n'est pas là, ou quand elle
        n'est pas installée dans ce chargement."""
        registre = self.env.registry
        avant = self._cles_ecrans()
        vus = getattr(registre, '_aite_messager_ecrans_vus', None)
        try:
            registre._aite_messager_ecrans_vus = False
            self.Carte._register_hook()
        finally:
            if vus is None:
                if hasattr(registre, '_aite_messager_ecrans_vus'):
                    del registre._aite_messager_ecrans_vus
            else:
                registre._aite_messager_ecrans_vus = vus
        self.assertEqual(self._cles_ecrans(), avant)
