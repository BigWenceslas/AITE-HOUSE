# -*- coding: utf-8 -*-
"""Une caisse prête au premier lancement ; une caisse existante jamais
modifiée ; la case qui ne se décoche pas en douce (spécification, parties
2.2, 4.3, 4.4 et 6.2 ; message R31)."""
import inspect
from unittest.mock import patch

from lxml import etree

from odoo.exceptions import UserError, ValidationError
from odoo.tests import Form, tagged
from odoo.tools import mute_logger

from odoo.addons.account.models.chart_template import AccountChartTemplate as PlansOdoo
from odoo.addons.aite_pos_restaurant.hooks import post_init_hook

from .common import RestaurantCommon

R31 = ("Décochez d'abord « Service à table contrôlé » : sans les codes "
       "personnels, la caisse ne saurait plus qui fait quoi.")


@tagged('post_install', '-at_install', 'aite_pos_restaurant')
class TestInstallation(RestaurantCommon):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        # Les noms sont lus en français (with_context(lang='fr_FR')) : sur une
        # base installée en anglais seul, le français est activé ici (sinon
        # « Invalid language code: fr_FR », vérification finale).
        cls.env['res.lang']._activate_lang('fr_FR')

    def _restaurant(self, company=None):
        return self.env['pos.config'].search([
            ('company_id', '=', (company or self.company).id),
            ('name', '=', "Restaurant"),
        ])

    def _photo(self):
        """Ce qu'un nouvel appel ne doit pas multiplier."""
        domaine = [('company_id', '=', self.company.id)]
        return {
            'caisses': self.env['pos.config'].search_count(domaine),
            'modes': self.env['pos.payment.method'].search_count(domaine),
            'journaux': self.env['account.journal'].search_count(domaine),
            'salles': self.env['restaurant.floor'].search_count(
                [('pos_config_ids.company_id', '=', self.company.id)]),
        }

    # ------------------------------------------------------------------
    # La caisse « Restaurant » posée d'office
    # ------------------------------------------------------------------

    def test_caisse_restaurant_creee_avec_le_plan_comptable(self):
        """La société de test reçoit son plan comptable en début de test :
        la caisse est créée juste après, comme sur une base neuve."""
        restaurant = self._restaurant()
        self.assertEqual(len(restaurant), 1)
        self.assertTrue(restaurant.aite_mode_restaurant)
        self.assertTrue(restaurant._aite_actif())
        self.assertTrue(restaurant.module_pos_restaurant)
        self.assertTrue(restaurant.module_pos_hr)

    def test_reglages_poses_d_office(self):
        restaurant = self._restaurant()
        self.assertTrue(restaurant.restrict_price_control)
        self.assertFalse(restaurant.manual_discount)
        self.assertFalse(restaurant.module_pos_discount)
        self.assertTrue(restaurant.iface_splitbill)
        self.assertTrue(restaurant.iface_printbill)
        self.assertFalse(restaurant.order_edit_tracking)
        self.assertFalse(restaurant.iface_print_skip_screen)
        # Incrément 5 (Q11, Q12) : orange après 60 minutes, épuisés refusés.
        self.assertEqual(restaurant.aite_delai_alerte, 60)
        self.assertTrue(restaurant.aite_refus_epuise)

    def test_especes_et_mobile_money_seuls(self):
        """Sur une société neuve : la préparation des tests du Point de Vente
        d'Odoo (``TestPoSCommon._create_basic_config``) supprime les modes
        du journal d'espèces par défaut de la société de test, donc les
        « Espèces » de la caisse posée d'office sur ce journal."""
        modes = self._restaurant(self._create_company(name="Restaurant neuf")) \
            .payment_method_ids.with_context(lang='fr_FR')
        if 'aite.resto.messager.carte' in self.env:
            # La carte du Restaurant Le Messager (aite_resto_messager
            # 18.0.1.0.6), installée dans la même base, pose aussi sur la
            # caisse de la société neuve les deux modes de plus que son
            # client a demandés (réponse à Q56 du 18/12/2026), et « Emporté »
            # (18.0.1.0.8, sa demande du 19/12/2026) : le reste du test vaut
            # pour Espèces et Mobile Money.
            ajoutes = modes.filtered(lambda m: m.name in ("Orange Money", "Banque", "Emporté"))
            self.assertEqual(sorted(ajoutes.mapped('name')), ["Banque", "Emporté", "Orange Money"])
            modes -= ajoutes
        self.assertEqual(sorted(modes.mapped('name')), ["Espèces", "Mobile Money"])
        especes = modes.filtered(lambda m: m.name == "Espèces")
        self.assertTrue(especes.is_cash_count)
        mobile = modes.filtered(lambda m: m.name == "Mobile Money")
        self.assertEqual(mobile.journal_id.type, 'bank')
        self.assertEqual(mobile.journal_id.name, "Mobile Money")
        self.assertFalse(modes.filtered('split_transactions'),
                         "pas de « Compte client » (Q56)")

    def test_un_seul_journal_d_especes(self):
        """Deux journaux « Espèces » (notes de version, §2 : caisse
        « Restaurant », un seul journal « Espèces ») : la caisse posée d'office
        reprend le journal d'espèces libre du plan
        comptable au lieu d'en créer un second ; la société n'a qu'un journal
        d'espèces, celui des « Espèces » de la caisse « Restaurant »."""
        societe = self._create_company(name="Restaurant neuf")
        journaux = self.env['account.journal'].search([
            ('company_id', '=', societe.id), ('type', '=', 'cash')])
        self.assertEqual(len(journaux), 1, journaux.mapped('name'))
        especes = self._restaurant(societe).payment_method_ids.filtered('is_cash_count')
        self.assertEqual(especes.with_context(lang='fr_FR').name, "Espèces")
        self.assertEqual(especes.journal_id, journaux)

    def test_especes_s_appelle_cash_en_anglais(self):
        """Chasse aux régressions (tours d'Odoo ``CashClosingDetails`` et
        ``OrderPaidInCash``) : « Espèces » porte le nom traduisible d'un mode
        d'espèces d'Odoo, « Espèces » en français, « Cash » en anglais. Forcé
        à « Espèces » dans toutes les langues, le mode resté libre après la
        suppression des caisses passait avant le « Cash » d'une caisse créée
        ensuite : Odoo comptait « Espèces » à la fermeture, l'écran « Cash »."""
        especes = self._restaurant(self._create_company(name="Restaurant neuf")) \
            .payment_method_ids.filtered('is_cash_count')
        self.assertEqual(especes.with_context(lang='fr_FR').name, "Espèces")
        self.assertEqual(especes.with_context(lang='en_US').name, "Cash")

    def test_le_francais_active_ensuite_traduit_les_especes(self):
        """Vérification finale (constat de la revue) : une base créée en
        anglais puis passée au français (cas d'un hébergeur) affichait
        « Cash » sur le bouton de paiement, car le nom français n'est posé
        qu'avec le français actif. Au chargement des traductions françaises
        (Paramètres → Langues), un mode d'espèces nommé « Cash » sans nom
        français reçoit « Espèces » ; un nom déjà traduit n'est pas touché."""
        especes = self._restaurant(self._create_company(name="Restaurant neuf")) \
            .payment_method_ids.filtered('is_cash_count')
        # Comme sur une base créée en anglais : aucun nom français.
        especes.update_field_translations('name', {'fr_FR': False})
        self.assertEqual(especes.with_context(lang='fr_FR').name, "Cash")
        journal = self.env['account.journal'].create({
            'name': "Caisse du bar", 'type': 'cash', 'code': 'CBART',
            'company_id': self.company.id})
        renomme = self.env['pos.payment.method'].create({
            'name': "Cash", 'journal_id': journal.id, 'company_id': self.company.id})
        renomme.update_field_translations('name', {'fr_FR': "Caisse du bar"})

        self.env['ir.module.module']._load_module_terms(['aite_pos_restaurant'], ['fr_FR'])

        (especes | renomme).invalidate_recordset(['name'])
        self.assertEqual(especes.with_context(lang='fr_FR').name, "Espèces")
        self.assertEqual(especes.with_context(lang='en_US').name, "Cash")
        self.assertEqual(renomme.with_context(lang='fr_FR').name, "Caisse du bar")

    def test_un_journal_d_especes_deja_pris_n_est_pas_repris(self):
        """Le journal d'espèces de la société sert déjà un mode de paiement
        (une caisse existante) : la caisse « Restaurant » reçoit son propre
        journal, car Odoo n'accepte qu'un mode d'espèces par journal."""
        societe = self._create_company(name="Restaurant équipé")
        restaurant = self._restaurant(societe)
        journal_pris = restaurant.payment_method_ids.filtered('is_cash_count').journal_id
        restaurant.unlink()  # le mode « Espèces » reste : son journal est pris
        caisse = self.env['pos.config']._aite_preparer_caisse(societe)
        especes = caisse.payment_method_ids.filtered('is_cash_count')
        self.assertEqual(len(especes), 1)
        self.assertEqual(especes.journal_id.type, 'cash')
        self.assertNotEqual(especes.journal_id, journal_pris)

    def test_une_caisse_creee_ensuite_a_ses_especes(self):
        """Chasse aux régressions (test d'Odoo ``test_report_listing``) :
        une caisse créée ensuite n'avait pas d'espèces. Odoo lui propose les
        modes de la société encore libres ; celles de la caisse « Restaurant »
        ne se partagent pas (un mode d'espèces ne sert qu'une caisse), et Odoo
        n'en crée que si la société n'a aucun mode de paiement (ici, elle a
        « Mobile Money »). Une caisse créée ensuite (« Bar ») reçoit donc ses
        propres « Espèces », sur un journal d'espèces à son nom (« Espèces
        Bar », vérification finale : pas deux journaux homonymes), et garde
        « Mobile Money »."""
        societe = self._create_company(name="Restaurant et bar")
        especes_restaurant = self._restaurant(societe).payment_method_ids.filtered(
            'is_cash_count')
        bar = self.env['pos.config'].with_company(societe).create({
            'name': "Bar", 'company_id': societe.id})
        especes = bar.payment_method_ids.filtered('is_cash_count').with_context(lang='fr_FR')
        self.assertEqual(especes.mapped('name'), ["Espèces"])
        self.assertEqual(especes.journal_id.type, 'cash')
        self.assertNotEqual(especes.journal_id, especes_restaurant.journal_id)
        self.assertEqual(especes.journal_id.name, "Espèces Bar")
        self.assertIn("Mobile Money", bar.payment_method_ids.mapped('name'))
        self.assertFalse(bar.payment_method_ids.filtered('split_transactions'))

    def test_la_salle_s_appelle_salle(self):
        # La salle créée d'office par pos_restaurant est la première de la
        # caisse. Une autre salle peut venir d'un module installé sur la même
        # base (aite_resto_messager 18.0.1.0.5 : « À emporter », après).
        salles = self._restaurant().floor_ids
        self.assertEqual(salles[:1].mapped('name'), ["Salle"])
        self.assertNotIn(self.company.name, salles.mapped('name'))

    def test_rejouer_le_crochet_ne_cree_rien_de_plus(self):
        avant = self._photo()
        post_init_hook(self.env)
        self.env['pos.config']._aite_preparer_caisse(self.company)
        self.assertEqual(self._photo(), avant)
        self.assertEqual(len(self._restaurant()), 1)

    def test_une_nouvelle_societe_recoit_sa_caisse(self):
        """Une société créée ensuite (seconde adresse) : au premier
        chargement de son plan comptable, elle reçoit aussi sa caisse
        « Restaurant »."""
        autre = self._create_company(name="Second restaurant")
        self.assertTrue(autre.chart_template)
        restaurant = self._restaurant(autre)
        self.assertEqual(len(restaurant), 1)
        self.assertTrue(restaurant.aite_mode_restaurant)

    def test_une_succursale_recoit_sa_caisse(self):
        """Une succursale : Odoo lui charge le plan de sa société mère à la
        validation de sa création ; quand elle a un entrepôt, elle reçoit sa
        caisse « Restaurant », et un seul journal d'espèces, celui de ses
        « Espèces ». Odoo 18 ne crée d'office l'entrepôt d'une société créée
        ensuite qu'en test (stock, res_company.py) : hors test, la succursale
        n'a ni entrepôt ni caisse (notes de version, §7, et point à valider)."""
        succursale = self.env['res.company'].create({
            'name': "Succursale", 'parent_id': self.company.id})
        self.env.user.company_ids |= succursale
        self.env.flush_all()
        self.env.cr.precommit.run()
        self.assertTrue(succursale.chart_template)
        restaurant = self._restaurant(succursale)
        self.assertEqual(len(restaurant), 1)
        journaux = self.env['account.journal'].search([
            ('company_id', '=', succursale.id), ('type', '=', 'cash')])
        self.assertEqual(restaurant.payment_method_ids.filtered('is_cash_count').journal_id,
                         journaux)

    def test_recharger_le_plan_comptable_ne_cree_rien(self):
        """La caisse n'est posée qu'au premier chargement du plan comptable.
        Le manager a décoché la case partout (il arrête le mode) ; AITE
        recharge ensuite le plan comptable : aucune caisse, aucun journal,
        aucun mode de paiement n'apparaît (constat de revue n° 1)."""
        self._restaurant().aite_mode_restaurant = False
        self.config.aite_mode_restaurant = False
        avant = self._photo()
        Plans = self.env['account.chart.template']
        # ``force_create`` n'existe que dans Odoo 18 publié depuis le 19/03/2025.
        options = {'force_create': False} if 'force_create' in inspect.signature(
            Plans.try_loading).parameters else {}
        Plans.try_loading(self.company.chart_template, company=self.company,
                          install_demo=False, **options)
        self.assertEqual(self._photo(), avant)
        self.assertEqual(len(self._restaurant()), 1)

    def test_load_a_trois_arguments_comme_odoo_ancien(self):
        """Odoo 18 publié avant le 19/03/2025 (paquets Debian, commit
        a3c57b4f0) appelle ``_load(code, société, démo)`` et son ``_load`` ne
        prend pas de 4e argument (``force_create``). Constat du client en
        enregistrant les Réglages : « AccountChartTemplate._load() takes 4
        positional arguments but 5 were given » (nos surcharges ajoutaient
        ``force_create``). Ici, le ``_load`` d'Odoo est remplacé par celui de
        cette version : toutes les surcharges installées doivent l'appeler
        avec les trois arguments reçus, sans rien ajouter."""
        recus = []

        def load_ancien(plans, template_code, company, install_demo):
            recus.append((template_code, company, install_demo))

        code = self.company.chart_template
        self.assertTrue(code)  # pas un premier chargement : rien d'autre n'est fait
        with patch.object(PlansOdoo, '_load', load_ancien):
            self.env['account.chart.template']._load(code, self.company, False)
        self.assertEqual(recus, [(code, self.company, False)])

    def test_load_transmet_force_create(self):
        """Odoo 18 récent : ``force_create`` (4e argument, ou nommé) arrive
        intact au ``_load`` d'Odoo, à travers toutes nos surcharges."""
        recus = []

        def load_recent(plans, template_code, company, install_demo, force_create=True):
            recus.append(force_create)

        code = self.company.chart_template
        self.assertTrue(code)
        Plans = self.env['account.chart.template']
        with patch.object(PlansOdoo, '_load', load_recent):
            Plans._load(code, self.company, False)
            Plans._load(code, self.company, False, False)
            Plans._load(code, self.company, False, force_create=False)
        self.assertEqual(recus, [True, False, False])

    def test_une_caisse_existante_n_est_jamais_modifiee(self):
        """Société sans caisse au service à table contrôlé : le crochet
        crée « Restaurant » et laisse les autres caisses telles quelles."""
        self.config.aite_mode_restaurant = False
        self._restaurant().unlink()
        champs = ['module_pos_restaurant', 'module_pos_hr', 'aite_mode_restaurant',
                  'manual_discount', 'restrict_price_control', 'iface_print_skip_screen',
                  'payment_method_ids', 'name']
        existantes = self.config | self.other_currency_config
        avant = existantes.read(champs)
        post_init_hook(self.env)
        self.assertEqual(existantes.read(champs), avant)
        self.assertEqual(len(self._restaurant()), 1)
        self.assertTrue(self._restaurant().aite_mode_restaurant)

    def test_aucune_dependance_hoteliere(self):
        """AH-12 : le module s'installe sans le socle hôtelier."""
        module = self.env['ir.module.module'].search(
            [('name', '=', 'aite_pos_restaurant')])
        a_voir, vus = module, self.env['ir.module.module']
        while a_voir:
            vus |= a_voir
            a_voir = a_voir.dependencies_id.depend_id - vus
        self.assertFalse(vus.filtered(lambda m: m.name.startswith('aite_hotel')))

    # ------------------------------------------------------------------
    # La case « Service à table contrôlé »
    # ------------------------------------------------------------------

    def test_r31_employes_ne_se_decoche_pas(self):
        with self.assertRaises(ValidationError) as erreur:
            self.config.module_pos_hr = False
        self.assertEqual(erreur.exception.args[0], R31)

    def test_r31_restaurant_ne_se_decoche_pas(self):
        with self.assertRaises(ValidationError) as erreur:
            self.config.module_pos_restaurant = False
        self.assertEqual(erreur.exception.args[0], R31)

    def test_decocher_la_case_puis_les_employes(self):
        self.config.aite_mode_restaurant = False
        self.config.module_pos_hr = False
        self.assertFalse(self.config._aite_actif())

    def test_la_case_ne_change_pas_pendant_une_session(self):
        self._ouvrir_session()
        with self.assertRaises(UserError):
            self.config.aite_mode_restaurant = False
        self.assertTrue(self.config.aite_mode_restaurant)

    def test_la_vente_sans_table_ne_change_pas_pendant_une_session(self):
        """Revue de l'incrément 3, constat n° 11 : les postes gardent la
        valeur chargée à l'ouverture, le serveur juge les ventes sans table
        sur la valeur enregistrée ; la case se change donc caisse fermée,
        comme celle du mode."""
        self._ouvrir_session()
        with self.assertRaises(UserError):
            self.config.aite_vente_sans_table = True
        self.assertFalse(self.config.aite_vente_sans_table)
        arch = self.env['res.config.settings'].get_view(view_type='form')['arch']
        reglage = etree.fromstring(arch).xpath("//setting[@id='aite_vente_sans_table']")[0]
        self.assertEqual(reglage.xpath(".//field[@name='pos_aite_vente_sans_table']/@readonly"),
                         ['pos_has_active_session'])
        self.assertIn("Se change seulement caisse fermée.", reglage.get('help'))

    def test_listes_de_pos_hr_ignorees_mais_pas_videes(self):
        self.config.basic_employee_ids = [(6, 0, self.awa.ids)]
        donnees = self._charger_caisse()
        noms = {e['name'] for e in donnees['hr.employee']['data']}
        self.assertLessEqual({"Awa", "Moussa", "Carine", "Paul", "Fanta"}, noms)
        self.assertEqual(noms, self._employes_a_niveau())
        self.assertEqual(self.config.basic_employee_ids, self.awa)

    # ------------------------------------------------------------------
    # Les réglages : la case, son effet immédiat et sa phrase
    # ------------------------------------------------------------------

    def test_cocher_la_case_pose_les_reglages(self):
        """À l'écran, avant enregistrement : cocher la case règle d'office
        les cases de la partie 4.4 (onchange des réglages)."""
        caisse = self.env['pos.config'].create({
            'name': "Terrasse",
            'module_pos_restaurant': True,
            'payment_method_ids': [(6, 0, self.cash_pm1.copy({
                'name': "Espèces terrasse",
                'journal_id': self.env['account.journal'].create({
                    'name': "Caisse terrasse", 'type': 'cash',
                    'code': 'CTERR'}).id,
            }).ids)],
            'iface_splitbill': False,
            'iface_printbill': False,
            'manual_discount': True,
            'restrict_price_control': False,
            'order_edit_tracking': True,
            'iface_print_skip_screen': True,
            'aite_delai_alerte': 15,
            'aite_refus_epuise': False,
        })
        Reglages = self.env['res.config.settings']
        self.assertIn('pos_aite_mode_restaurant', Reglages._onchange_methods)
        reglages = Reglages.new({'pos_config_id': caisse.id})
        self.assertFalse(reglages.pos_aite_mode_restaurant)
        self.assertFalse(reglages.pos_module_pos_hr)
        reglages.pos_aite_mode_restaurant = True
        reglages._onchange_pos_aite_mode_restaurant()
        self.assertTrue(reglages.pos_module_pos_hr)
        self.assertTrue(reglages.pos_restrict_price_control)
        self.assertFalse(reglages.pos_manual_discount)
        self.assertFalse(reglages.pos_module_pos_discount)
        self.assertTrue(reglages.pos_iface_splitbill)
        self.assertTrue(reglages.pos_iface_printbill)
        self.assertFalse(reglages.pos_order_edit_tracking)
        self.assertFalse(reglages.pos_iface_print_skip_screen)
        # Incrément 5 : le délai de l'orange et le refus des épuisés.
        self.assertEqual(reglages.pos_aite_delai_alerte, 60)
        self.assertTrue(reglages.pos_aite_refus_epuise)
        # Rien n'est écrit tant que le manager n'enregistre pas.
        self.assertFalse(caisse.aite_mode_restaurant)
        self.assertTrue(caisse.manual_discount)

    def test_decocher_la_case_ne_change_rien_d_autre(self):
        reglages = self.env['res.config.settings'].new({'pos_config_id': self.config.id})
        reglages.pos_aite_mode_restaurant = False
        reglages._onchange_pos_aite_mode_restaurant()
        self.assertTrue(reglages.pos_module_pos_hr)

    def test_la_phrase_dit_ce_qui_va_se_passer(self):
        arch = self.env['res.config.settings'].get_view(view_type='form')['arch']
        vue = etree.fromstring(arch)
        reglage = vue.xpath("//setting[@id='aite_mode_restaurant']")
        self.assertEqual(len(reglage), 1)
        self.assertIn("Coché : chaque employé tape son code à 4 chiffres",
                      reglage[0].get('help'))
        self.assertIn("Se change seulement caisse fermée.", reglage[0].get('help'))
        self.assertEqual(reglage[0].xpath(".//field/@name"),
                         ['pos_aite_mode_restaurant'])

    def test_la_case_suit_est_un_bar_restaurant(self):
        """La phrase dit « ci-dessous » : la case vient juste après « Est un
        bar/restaurant », et tout ce qu'elle cite (connexion par code,
        contrôle des prix, remises, partage et impression de l'addition)
        est plus bas sur la page (constat de revue n° 6)."""
        arch = self.env['res.config.settings'].get_view(view_type='form')['arch']
        vue = etree.fromstring(arch)
        bloc = vue.xpath("//block[@id='restaurant_section']")[0]
        reglages = bloc.xpath("./setting")
        restaurant = [i for i, r in enumerate(reglages)
                      if r.xpath("./field[@name='pos_module_pos_restaurant']")]
        self.assertEqual(len(restaurant), 1)
        self.assertEqual(reglages[restaurant[0] + 1].get('id'), 'aite_mode_restaurant')
        ordre = {element: rang for rang, element in enumerate(vue.iter())}
        case = vue.xpath("//setting[@id='aite_mode_restaurant']")[0]
        for champ in ('pos_module_pos_hr', 'pos_restrict_price_control',
                      'pos_manual_discount', 'pos_module_pos_discount',
                      'pos_iface_splitbill', 'pos_iface_printbill'):
            with self.subTest(champ=champ):
                element = vue.xpath("//field[@name='%s']" % champ)[0]
                self.assertGreater(ordre[element], ordre[case])

    def test_la_case_reste_visible_tant_qu_elle_est_cochee(self):
        """Décocher « Est un bar/restaurant » ne masque pas la case encore
        cochée : R31 demande de la décocher d'abord, elle doit rester à
        l'écran (constat de revue n° 3). Une fois décochée, elle disparaît
        avec le restaurant."""
        # La société de test des tests du Point de Vente a des taxes « sur
        # les encaissements » sans le réglage comptable correspondant :
        # l'onchange comptable d'Odoo l'écrit en avertissement à l'ouverture
        # de la page. Sans rapport avec ce test ; on ne l'écrit pas au journal.
        with mute_logger('odoo.tests.form.onchange'):
            reglages = Form(self.env['res.config.settings'])
        reglages.pos_config_id = self.config
        self.assertTrue(reglages.pos_aite_mode_restaurant)
        reglages.pos_module_pos_restaurant = False
        reglages.pos_aite_mode_restaurant = False  # visible : modifiable
        with self.assertRaises(AssertionError):
            reglages.pos_aite_mode_restaurant = True  # masquée de nouveau

    def test_listes_et_previsualisation_masquees_en_mode(self):
        """La caisse en mode ignore les listes « droits de base / avancés » et
        l'option « Ignorer l'écran de prévisualisation » : elles sont
        masquées dans les réglages (partie 4.3)."""
        arch = self.env['res.config.settings'].get_view(view_type='form')['arch']
        vue = etree.fromstring(arch)
        for champ in ('pos_basic_employee_ids', 'pos_advanced_employee_ids',
                      'pos_iface_print_skip_screen'):
            with self.subTest(champ=champ):
                parent = vue.xpath("//field[@name='%s']/.." % champ)[0]
                self.assertEqual(parent.get('invisible'), 'pos_aite_mode_restaurant')

    # ------------------------------------------------------------------
    # Incrément 5 : le délai de l'orange et le refus des épuisés
    # ------------------------------------------------------------------

    def _reglages(self):
        with mute_logger('odoo.tests.form.onchange'):
            reglages = Form(self.env['res.config.settings'])
        reglages.pos_config_id = self.config
        return reglages

    def test_la_phrase_du_delai_suit_le_reglage(self):
        """Partie 4.3 : « le nombre suit le réglage » ; le manager voit la
        phrase changer pendant qu'il tape (scénario : 90 → « 90 minutes »)."""
        reglages = self._reglages()
        self.assertEqual(reglages.pos_aite_delai_alerte, 60)
        self.assertEqual(
            reglages.pos_aite_phrase_delai,
            "Une table ouverte depuis plus de 60 minutes passe à l'orange sur le plan, "
            "sans que personne ne touche l'écran : c'est le moment de demander au "
            "client s'il veut l'addition. La durée s'affiche sous le numéro de chaque "
            "table.")
        reglages.pos_aite_delai_alerte = 90
        self.assertIn("ouverte depuis plus de 90 minutes passe à l'orange",
                      reglages.pos_aite_phrase_delai)
        reglages.pos_aite_delai_alerte = 1
        self.assertIn("ouverte depuis plus de 1 minute passe à l'orange",
                      reglages.pos_aite_phrase_delai)

    def test_le_delai_s_enregistre_pendant_le_service(self):
        """REST-17 critère 4 : le délai porté à 90 s'applique quand la caisse
        est rouverte ; il n'est pas réservé à la caisse fermée."""
        self._ouvrir_session()
        self.config.aite_delai_alerte = 90
        self.assertEqual(self.config.aite_delai_alerte, 90)
        donnees = self.config.current_session_id.with_user(self.compte_caisse).load_data(
            ['pos.config'])
        self.assertEqual(donnees['pos.config']['data'][0]['aite_delai_alerte'], 90)

    def test_la_phrase_du_delai_a_un_libelle_francais(self):
        """Revue de l'incrément 5, constat 6 : sans libellé, le champ de la
        phrase s'appelait « Pos Aite Phrase Delai » (mode débogage, export)."""
        champ = self.env['res.config.settings']._fields['pos_aite_phrase_delai']
        self.assertEqual(champ.string, "Ce qui va se passer")

    def test_garder_l_employe_identifie(self):
        """Demande du Messager du 19/12/2026 : « Garder l'employé identifié
        (minutes sans activité) », 0 d'office (rien ne change pour les autres
        restaurants), de 0 à 30 ; se change pendant le service ; sa phrase
        suit le nombre tapé et dit le risque."""
        Caisse = self.env['pos.config']
        champ = Caisse._fields['aite_delai_identification']
        self.assertEqual(champ.string, "Garder l'employé identifié (minutes sans activité)")
        self.assertEqual(self.config.aite_delai_identification, 0)
        self.assertNotIn('aite_delai_identification', self.config._get_forbidden_change_fields())
        self.assertIn("commande sous le nom affiché", champ.help)
        for valeur in (0, 1, 5, 30):
            with self.subTest(valeur=valeur):
                self.config.aite_delai_identification = valeur
                self.assertEqual(self.config.aite_delai_identification, valeur)
        for valeur in (-1, 31, 120):
            with self.subTest(valeur=valeur), self.assertRaises(ValidationError) as erreur:
                self.config.aite_delai_identification = valeur
            self.assertEqual(
                erreur.exception.args[0],
                "« Garder l'employé identifié » : de 0 (le code à chaque table) à 30 minutes.")
        reglages = self.env['res.config.settings'].new({'pos_config_id': self.config.id})
        reglages.pos_aite_delai_identification = 0
        self.assertEqual(reglages.pos_aite_phrase_identification,
                         "Le code est demandé à chaque table. Après 5 minutes sans toucher "
                         "l'écran, la tablette revient au plan.")
        reglages.pos_aite_delai_identification = 1
        self.assertIn("Après 1 minute sans toucher l'écran", reglages.pos_aite_phrase_identification)
        reglages.pos_aite_delai_identification = 5
        self.assertIn("Après 5 minutes sans toucher l'écran, la tablette revient au plan "
                      "verrouillé", reglages.pos_aite_phrase_identification)
        self.assertIn("sinon le suivant commande sous votre nom",
                      reglages.pos_aite_phrase_identification)
        champ = self.env['res.config.settings']._fields['pos_aite_phrase_identification']
        # Un libellé à lui : deux champs du même modèle au même libellé
        # écrivent un avertissement à chaque mise à niveau.
        self.assertEqual(champ.string, "Ce qui va se passer (employé gardé)")
        arch = self.env['res.config.settings'].get_view(view_type='form')['arch']
        reglage = etree.fromstring(arch).xpath("//setting[@id='aite_delai_identification']")
        self.assertEqual(len(reglage), 1)
        self.assertEqual(reglage[0].xpath(".//field/@name"),
                         ['pos_aite_delai_identification', 'pos_aite_phrase_identification'])
        self.assertIn("redemandent toujours le code", reglage[0].get('help'))

    def test_un_delai_de_moins_d_une_minute_est_refuse(self):
        for delai in (0, -10):
            with self.subTest(delai=delai), self.assertRaises(ValidationError) as erreur:
                self.config.aite_delai_alerte = delai
            self.assertEqual(erreur.exception.args[0],
                             "Le délai avant l'orange doit être d'au moins 1 minute.")

    def test_la_phrase_du_refus_des_epuises(self):
        arch = self.env['res.config.settings'].get_view(view_type='form')['arch']
        reglage = etree.fromstring(arch).xpath("//setting[@id='aite_refus_epuise']")
        self.assertEqual(len(reglage), 1)
        self.assertEqual(
            reglage[0].get('help'),
            "Coché : un produit dont vous suivez le stock (case « Suivre l'inventaire » de "
            "sa fiche, par exemple une bière) ne peut plus être ajouté à une table quand il "
            "n'en reste plus, en comptant ce qui est déjà parti sur les tables ouvertes ; il "
            "redevient vendable moins d'une minute après l'enregistrement d'une entrée de "
            "stock. Les produits sans suivi (plats, pizzas, café) se vendent toujours. "
            "Saisissez le stock de départ avant le premier service, sinon ces produits "
            "seront refusés.")
        self.assertEqual(reglage[0].xpath(".//field/@name"), ['pos_aite_refus_epuise'])

    def test_l_ordre_des_reglages_du_restaurant(self):
        """Partie 4.3 : la case, le délai, la vente sans table, le refus des
        épuisés ; les trois derniers seulement au service à table contrôlé.
        18.0.1.0.14 : puis l'addition groupée par famille, au même régime.
        18.0.1.0.17 : « Plusieurs groupes sur une même table », juste après
        la vente sans table, au même régime."""
        arch = self.env['res.config.settings'].get_view(view_type='form')['arch']
        vue = etree.fromstring(arch)
        ids = [r.get('id') for r in vue.xpath("//block[@id='restaurant_section']/setting")]
        aite = [i for i in ids if i and i.startswith('aite_')]
        self.assertEqual(aite, ['aite_mode_restaurant', 'aite_delai_alerte',
                                'aite_couleur_par_envoi', 'aite_delai_identification',
                                'aite_vente_sans_table', 'aite_groupes_table',
                                'aite_refus_epuise', 'aite_grouper_familles'])
        self.assertEqual(ids.index('aite_delai_alerte'), ids.index('aite_mode_restaurant') + 1)
        for reglage in ('aite_delai_alerte', 'aite_couleur_par_envoi',
                        'aite_delai_identification', 'aite_groupes_table',
                        'aite_refus_epuise', 'aite_grouper_familles'):
            with self.subTest(reglage=reglage):
                element = vue.xpath("//setting[@id='%s']" % reglage)[0]
                self.assertEqual(element.get('invisible'), 'not pos_aite_mode_restaurant')
