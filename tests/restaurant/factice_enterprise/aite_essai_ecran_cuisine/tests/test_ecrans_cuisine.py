# -*- coding: utf-8 -*-
"""ESSAI (jamais livré) : les écrans de cuisine du Messager, avec le module
FACTICE pos_preparation_display de ce dossier.

Ce que ces tests prouvent : NOTRE code (quand il crée, ce qu'il coche, ce
qu'il ne touche pas, ce qu'il dit). Ce qu'ils ne prouvent pas : le vrai
module d'Odoo Enterprise (ses champs, ses étapes, son affichage, la réception
des commandes).
"""
import json
from unittest.mock import patch

from odoo.tests import TransactionCase, tagged

from odoo.addons.aite_resto_messager.models.carte import MODULE_IDS, REGISTRE
from odoo.addons.aite_resto_messager.models.plan_ecrans import MODELE_ECRAN, POSTES

ATTENDU = {'Chaud': 15, 'Pizza': 1, 'Froid': 8, 'Bar': 17}


@tagged('post_install', '-at_install', 'aite_essai_ecran_cuisine')
class TestEcransCuisineFactice(TransactionCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.Carte = cls.env['aite.resto.messager.carte']
        cls.Ecrans = cls.env[MODELE_ECRAN].with_context(active_test=False)
        cls.caisse = cls.env['pos.config'].search(
            [('aite_mode_restaurant', '=', True), ('company_id', '=', cls.env.company.id)],
            order='id', limit=1)

    # ------------------------------------------------------------------
    # Outils
    # ------------------------------------------------------------------

    def _ref(self, nom):
        return self.env.ref('%s.%s' % (MODULE_IDS, nom))

    def _ecran(self, poste):
        return self.Ecrans.search([('name', '=', poste), ('pos_config_ids', 'in', self.caisse.ids)])

    def _registre(self):
        return set(json.loads(self.env['ir.config_parameter'].sudo().get_param(REGISTRE)))

    def _oublier_les_ecrans(self):
        """Comme une base où l'application vient d'arriver : aucun écran,
        aucune clé retenue."""
        self.Ecrans.search([]).unlink()
        registre = {cle for cle in self._registre() if not cle.startswith('ecran_cuisine:')}
        self.env['ir.config_parameter'].sudo().set_param(REGISTRE, json.dumps(sorted(registre)))

    def _mettre_a_niveau(self):
        return "\n".join(self.Carte._poser_partout())

    def _photo(self):
        return {e.id: (e.name, e.active, tuple(sorted(e.pos_config_ids.ids)),
                       tuple(sorted(e.category_ids.ids)), tuple(e.stage_ids.mapped('name')))
                for e in self.Ecrans.search([])}

    # ------------------------------------------------------------------
    # À l'installation
    # ------------------------------------------------------------------

    def test_le_restaurant_installe_l_ecran_de_cuisine(self):
        module = self.env['ir.module.module'].search([('name', '=', 'pos_preparation_display')])
        self.assertEqual(module.state, 'installed')

    def test_quatre_ecrans_avec_leurs_familles(self):
        ecrans = self.Ecrans.search([])
        self.assertEqual(sorted(ecrans.mapped('name')), sorted(POSTES), "quatre écrans, pas un de plus")
        ids_carte = set(self.env['ir.model.data'].search(
            [('module', '=', MODULE_IDS), ('model', '=', 'pos.category')]).mapped('res_id'))
        self.assertEqual(len(ids_carte), 41)
        vues = self.env['pos.category']
        for poste, nombre in ATTENDU.items():
            ecran = self._ecran(poste)
            self.assertEqual(len(ecran), 1, poste)
            self.assertEqual(ecran.pos_config_ids, self.caisse, poste)
            self.assertEqual(ecran.company_id, self.caisse.company_id, poste)
            self.assertEqual(len(ecran.category_ids), nombre, poste)
            self.assertTrue(set(ecran.category_ids.ids) <= ids_carte, poste)
            self.assertFalse(vues & ecran.category_ids, "jamais deux écrans pour la même famille")
            vues |= ecran.category_ids
            self.assertEqual(ecran.stage_ids.mapped('name'), ["À préparer", "Prêt", "Servi"],
                             "les étapes par défaut du modèle, jamais écrites par nous")
            self.assertTrue(ecran.active)
        self.assertEqual(set(vues.ids), ids_carte, "les 41 familles sont sur un écran")
        self.assertEqual(self._ecran('Pizza').category_ids, self._ref('famille_pizzas'))
        bar = self._ref('famille_bar')
        self.assertEqual(self._ecran('Bar').category_ids,
                         self.env['pos.category'].search([('id', 'child_of', bar.id)]),
                         "Bar = toutes les boissons, sous-familles comprises")
        self.assertIn(self._ref('famille_poulet_dg'), self._ecran('Chaud').category_ids)
        self.assertIn(self._ref('famille_glaces'), self._ecran('Froid').category_ids)
        for poste in POSTES:
            self.assertIn('ecran_cuisine:%d:%s' % (self.caisse.id, poste), self._registre())

    def test_chaque_produit_en_caisse_arrive_sur_un_seul_ecran(self):
        ids = self.env['ir.model.data'].search(
            [('module', '=', MODULE_IDS), ('model', '=', 'product.template')]).mapped('res_id')
        ecrans = self.Ecrans.search([])
        for produit in self.env['product.template'].browse(ids):
            recoivent = ecrans.filtered(lambda e: e.category_ids & produit.pos_categ_ids)
            self.assertEqual(len(recoivent), 1, produit.name)

    # ------------------------------------------------------------------
    # Une fois : rien n'est modifié, rien ne revient
    # ------------------------------------------------------------------

    def test_rejouer_ne_change_rien(self):
        avant = self._photo()
        self._mettre_a_niveau()
        self._mettre_a_niveau()
        bilan = self.Carte.action_poser_carte()['params']['message']
        self.assertEqual(self._photo(), avant)
        self.assertNotIn("Écrans de cuisine créés", bilan)
        self.assertIn("Imprimantes de préparation : facultatives, les écrans de cuisine "
                      "reçoivent les commandes", bilan)
        self.assertIn("Chaud — Petit déjeuner, Suppléments", bilan)

    def test_les_ecrans_sont_au_client(self):
        """Renommé, famille décochée, archivé, supprimé : rien n'est remis."""
        chaud, pizza, froid, bar = (self._ecran(p) for p in POSTES)
        chaud.name = "Cuisine chaude"
        froid.category_ids = [(3, self._ref('famille_salades').id)]
        bar.active = False
        pizza.unlink()
        avant = self._photo()
        self._mettre_a_niveau()
        self.Carte.action_poser_carte()
        self.assertEqual(self._photo(), avant)
        self.assertEqual(len(self.Ecrans.search([])), 3, "un écran supprimé ne revient pas")

    # ------------------------------------------------------------------
    # L'application arrive après la carte
    # ------------------------------------------------------------------

    def test_ecran_du_client_garde_tel_quel(self):
        self._oublier_les_ecrans()
        du_client = self.Ecrans.create({
            'name': "bar", 'pos_config_ids': [(6, 0, self.caisse.ids)],
            'category_ids': [(6, 0, self._ref('famille_bieres').ids)]})
        bilan = self._mettre_a_niveau()
        self.assertEqual(du_client.category_ids, self._ref('famille_bieres'), "jamais modifié")
        self.assertEqual(sorted(self.Ecrans.search([]).mapped('name')),
                         ['Chaud', 'Froid', 'Pizza', 'bar'])
        self.assertIn("Écrans de cuisine créés pour la caisse « Restaurant » : Chaud "
                      "(15 familles), Pizza (1 famille), Froid (8 familles) — à vérifier", bilan)
        self.assertIn("Écran de cuisine déjà là, gardé tel quel : Bar.", bilan)
        self.assertIn('ecran_cuisine:%d:Bar' % self.caisse.id, self._registre())
        # L'écran du client n'a que les bières : les 16 autres familles du
        # poste Bar ne sont sur aucun écran, le bilan les nomme.
        bar = self._ref('famille_bar')
        manquent = self.env['pos.category'].search(
            [('id', 'child_of', bar.id)], order='id') - self._ref('famille_bieres')
        self.assertEqual(len(manquent), 16)
        self.assertNotIn("Bières", manquent.mapped('name'))
        self.assertIn("Poste Bar : 16 familles ne sont cochées sur aucun écran de cette caisse "
                      "(%s) : à cocher à la main sur l'écran « Bar »."
                      % ", ".join(manquent.mapped('name')), bilan)
        self.assertNotIn("Poste Chaud", bilan, "un écran créé par nous a toutes ses familles")
        self.assertNotIn("sans aucune famille cochée", bilan)

    def test_ecran_garde_tel_quel_familles_cochees_ailleurs(self):
        """Les familles du poste sont comptées sur TOUS les écrans en service
        de la caisse : cochées sur un autre écran, elles ne manquent pas ; un
        écran du même nom archivé ne les montre à personne."""
        self._oublier_les_ecrans()
        bar = self._ref('famille_bar')
        boissons = self.env['pos.category'].search([('id', 'child_of', bar.id)])
        vins = self._ref('famille_vins')
        self.Ecrans.create({
            'name': "Bar", 'pos_config_ids': [(6, 0, self.caisse.ids)],
            'category_ids': [(6, 0, (boissons - vins).ids)]})
        cave = self.Ecrans.create({
            'name': "Cave", 'pos_config_ids': [(6, 0, self.caisse.ids)],
            'category_ids': [(6, 0, vins.ids)]})
        self.Ecrans.create({
            'name': "Pizza", 'active': False, 'pos_config_ids': [(6, 0, self.caisse.ids)],
            'category_ids': [(6, 0, self._ref('famille_pizzas').ids)]})
        bilan = self._mettre_a_niveau()
        self.assertIn("Écrans de cuisine déjà là, gardés tels quels : Pizza, Bar.", bilan)
        self.assertNotIn("Poste Bar", bilan, "tout le poste Bar est coché, sur deux écrans")
        self.assertIn("Poste Pizza : 1 famille n'est cochée sur aucun écran de cette caisse "
                      "(Pizzas) : à cocher à la main sur l'écran « Pizza ».", bilan)
        self.assertEqual(cave.category_ids, vins, "jamais modifié")
        self.assertFalse(self._ecran('Pizza').active, "jamais remis en service")
        # Rejouée : les clés sont retenues, plus rien n'est dit ni fait.
        avant = self._photo()
        bilan = self._mettre_a_niveau()
        self.assertEqual(self._photo(), avant)
        self.assertNotIn("Poste Pizza", bilan)

    def test_ecran_garde_tel_quel_et_ecran_sans_famille(self):
        """Un écran sans aucune famille cochée : nous ne savons pas ce qu'il
        reçoit sur le vrai module ; le bilan le dit sans rien affirmer."""
        self._oublier_les_ecrans()
        self.Ecrans.create({'name': "Froid", 'pos_config_ids': [(6, 0, self.caisse.ids)]})
        bilan = self._mettre_a_niveau()
        self.assertIn("Écran de cuisine déjà là, gardé tel quel : Froid.", bilan)
        self.assertIn("Poste Froid : 8 familles ne sont cochées sur aucun écran de cette caisse (",
                      bilan)
        self.assertIn("(Écran sans aucune famille cochée : Froid — selon la version d'Odoo, un "
                      "tel écran peut recevoir toutes les familles : à vérifier devant l'écran.)",
                      bilan)
        self.assertFalse(self._ecran('Froid').category_ids, "jamais modifié")

    def test_autre_ecran_sur_la_meme_caisse_signale(self):
        self._oublier_les_ecrans()
        cuisine = self.Ecrans.create({
            'name': "Cuisine", 'pos_config_ids': [(6, 0, self.caisse.ids)],
            'category_ids': [(6, 0, self._ref('famille_pizzas').ids)]})
        partout = self.Ecrans.create({'name': "Passe"})    # aucune caisse nommée : toutes
        ailleurs = self.env['pos.config'].create({'name': "Boutique"})
        self.Ecrans.create({'name': "Vitrine", 'pos_config_ids': [(6, 0, ailleurs.ids)]})
        archive = self.Ecrans.create({'name': "Ancien", 'active': False,
                                      'pos_config_ids': [(6, 0, self.caisse.ids)]})
        avant = {e.id: (e.name, tuple(e.category_ids.ids)) for e in cuisine | partout | archive}
        bilan = self._mettre_a_niveau()
        self.assertEqual({e.id: (e.name, tuple(e.category_ids.ids))
                          for e in cuisine | partout | archive}, avant)
        for poste in POSTES:
            self.assertEqual(len(self._ecran(poste)), 1, poste)
        self.assertIn("Attention : 2 autres écrans reçoivent déjà cette caisse (Cuisine, Passe) ; "
                      "un plat peut s'y afficher en double : archivez-les s'ils ne servent plus.",
                      bilan)
        self.assertNotIn("Vitrine", bilan)
        self.assertNotIn("Ancien", bilan)

    def test_familles_du_client_sur_les_ecrans(self):
        self._oublier_les_ecrans()
        Familles = self.env['pos.category']
        calzones = Familles.create({'name': "Calzones",
                                    'parent_id': self._ref('famille_pizzas').id})
        Familles.create({'name': "Traiteur"})
        self._ref('famille_kid_s_menu').unlink()
        bilan = self._mettre_a_niveau()
        self.assertEqual(self._ecran('Pizza').category_ids,
                         self._ref('famille_pizzas') | calzones)
        self.assertEqual(len(self._ecran('Chaud').category_ids), 14)
        self.assertIn("Pizza (2 familles)", bilan)
        self.assertIn("hors de la carte", bilan)
        self.assertIn("Traiteur", bilan)

    def test_fin_de_chargement_pose_les_ecrans(self):
        """Base qui avait déjà son plan comptable : la carte est posée avant
        que l'application ne soit chargée ; la fin du chargement
        (``_register_hook``) crée alors les écrans, une fois."""
        self._oublier_les_ecrans()
        registre = self.env.registry
        modules, vus = list(registre.updated_modules), getattr(
            registre, '_aite_messager_ecrans_vus', None)
        try:
            # L'application n'a pas été installée dans ce chargement : rien.
            registre.updated_modules = [m for m in modules if m != 'pos_preparation_display']
            registre._aite_messager_ecrans_vus = False
            self.Carte._register_hook()
            self.assertFalse(self.Ecrans.search([]))
            # Elle vient d'être installée : les quatre écrans.
            registre.updated_modules = modules + ['pos_preparation_display']
            registre._aite_messager_ecrans_vus = False
            self.Carte._register_hook()
            self.assertEqual(sorted(self.Ecrans.search([]).mapped('name')), sorted(POSTES))
            # Une seule fois par chargement.
            self._oublier_les_ecrans()
            self.Carte._register_hook()
            self.assertFalse(self.Ecrans.search([]))
        finally:
            registre.updated_modules = modules
            if vus is None:
                del registre._aite_messager_ecrans_vus
            else:
                registre._aite_messager_ecrans_vus = vus

    # ------------------------------------------------------------------
    # Le modèle n'est pas celui qu'on attend : rien n'est créé, la carte tient
    # ------------------------------------------------------------------

    def _champs_sans(self, retire=(), ajoute=None):
        champs = dict(self.Carte._champs_ecran())
        for nom in retire:
            champs.pop(nom)
        champs.update(ajoute or {})
        return champs

    def test_champ_des_familles_absent(self):
        self._oublier_les_ecrans()
        produits = self.env['product.template'].search_count([])
        champs = self._champs_sans(retire=('category_ids',))
        with patch.object(type(self.Carte), '_champs_ecran', lambda self: champs):
            bilan = self._mettre_a_niveau()
        self.assertFalse(self.Ecrans.search([]), "un écran sans famille pourrait tout prendre")
        self.assertFalse({c for c in self._registre() if c.startswith('ecran_cuisine:')},
                         "rien n'est retenu : nouvel essai à la pose suivante")
        self.assertIn("Écrans de cuisine : non créés — sur cette version d'Odoo, le module de "
                      "l'écran de cuisine n'a pas les familles de l'écran.", bilan)
        self.assertIn("Carte posée : 199 produits", bilan)
        self.assertEqual(self.env['product.template'].search_count([]), produits)
        # Le modèle attendu revient (autre version) : les écrans sont posés.
        self._mettre_a_niveau()
        self.assertEqual(len(self.Ecrans.search([])), 4)

    def test_champ_obligatoire_inconnu(self):
        self._oublier_les_ecrans()
        champs = self._champs_sans(ajoute={'mode_affichage': {
            'type': 'selection', 'comodele': None, 'requis': True, 'defaut': False,
            'calcule': False}})
        with patch.object(type(self.Carte), '_champs_ecran', lambda self: champs):
            bilan = self._mettre_a_niveau()
        self.assertFalse(self.Ecrans.search([]))
        self.assertIn("le champ obligatoire « mode_affichage », que nous ne connaissons pas", bilan)

    def test_un_echec_n_annule_pas_la_carte(self):
        self._oublier_les_ecrans()
        registre = self._registre()
        Modele = type(self.env[MODELE_ECRAN])

        def refus(self, vals_list):
            raise RuntimeError("écran refusé par le serveur")

        with patch.object(Modele, 'create', refus), self.assertLogs(
                'odoo.addons.aite_resto_messager.models.carte', level='ERROR'):
            bilan = self._mettre_a_niveau()
        self.assertFalse(self.Ecrans.search([]))
        self.assertIn("Écrans de cuisine : non créés (écran refusé par le serveur). La carte, "
                      "elle, est posée", bilan)
        self.assertIn("Carte posée : 199 produits", bilan)
        self.assertEqual({c for c in self._registre() if c.startswith('ecran_cuisine:')}, set())
        self.assertTrue(registre <= self._registre())

    def test_un_ecran_qui_perd_ses_familles_est_annule(self):
        """Si l'écran créé ne garde pas ses familles (modèle inattendu), il
        est annulé avec les autres plutôt que laissé sans famille."""
        self._oublier_les_ecrans()
        Modele = type(self.env[MODELE_ECRAN])
        creer = Modele.create

        def sans_familles(self, vals_list):
            ecrans = creer(self, vals_list)
            ecrans.category_ids = [(5, 0, 0)]
            return ecrans

        with patch.object(Modele, 'create', sans_familles), self.assertLogs(
                'odoo.addons.aite_resto_messager.models.carte', level='ERROR'):
            bilan = self._mettre_a_niveau()
        self.assertFalse(self.Ecrans.search([]))
        self.assertIn("n'a pas gardé sa caisse ou ses familles", bilan)
