# -*- coding: utf-8 -*-
"""Ce que la caisse reçoit au démarrage (spécification, parties 3.3, 4.2, 6.2).

Le compte de la caisse n'a aucun droit sur les Employés : le niveau, réservé
aux RH, est lu par le serveur en ``sudo()`` et injecté (T5). Ajouté à la
liste des champs, il lèverait une erreur d'accès et la caisse recevrait une
liste d'employés vide.
"""
from odoo.tests import tagged

from odoo.addons.aite_pos_restaurant.models import regles
from odoo.addons.aite_pos_restaurant.models.restaurant_table import (
    CHAMPS_PORTRAIT_SALLE, CHAMPS_PORTRAIT_TABLE, TOLERANCE_PORTRAIT, reference_valable)

from .common import RestaurantCommon


@tagged('post_install', '-at_install', 'aite_pos_restaurant')
class TestChargement(RestaurantCommon):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.sans_niveau = cls.env['hr.employee'].create({
            'name': "Comptable", 'pin': '9090', 'company_id': cls.company.id})
        # Sans tiret : Odoo 18 d'avant le 28/09/2026 n'accepte qu'un badge
        # alphanumérique.
        cls.awa.barcode = 'AWA0001'

    def _employes(self, donnees):
        return {e['name']: e for e in donnees['hr.employee']['data']}

    def test_le_compte_de_la_caisse_n_a_pas_les_droits_rh(self):
        self.assertFalse(self.compte_caisse.has_group('hr.group_hr_user'))

    def test_les_employes_a_niveau_arrivent_en_caisse(self):
        donnees = self._charger_caisse()
        self.assertNotIn('error', donnees['hr.employee'])
        employes = self._employes(donnees)
        self.assertLessEqual({"Awa", "Moussa", "Carine", "Paul", "Fanta"}, set(employes))
        self.assertNotIn("Comptable", employes, "sans niveau, pas en caisse")
        self.assertEqual(set(employes), self._employes_a_niveau())

    def test_niveau_role_et_badge(self):
        employes = self._employes(self._charger_caisse())
        attendu = {
            "Awa": ('serveur', 'cashier'),
            "Moussa": ('serveur', 'cashier'),
            "Carine": ('caissiere', 'cashier'),
            "Paul": ('superviseur', 'cashier'),
            "Fanta": ('manager', 'manager'),
        }
        for nom, (niveau, role) in attendu.items():
            with self.subTest(employe=nom):
                self.assertEqual(employes[nom]['_aite_niveau'], niveau)
                self.assertEqual(employes[nom]['_role'], role)
                self.assertIs(employes[nom]['_barcode'], False)
                self.assertTrue(employes[nom]['_pin'])
                self.assertNotIn('aite_niveau_caisse', employes[nom])

    def test_le_superviseur_ne_recoit_pas_les_droits_avances(self):
        """Mis dans « Employés avec accès avancé », Paul reste « cashier » :
        c'est son niveau qui décide, pas la liste de pos_hr."""
        self.config.advanced_employee_ids = [(4, self.paul.id)]
        employes = self._employes(self._charger_caisse())
        self.assertEqual(employes["Paul"]['_role'], 'cashier')

    def test_employe_sans_code_absent(self):
        """Un employé à niveau sans code (donnée ancienne, importée sans
        passer par la fiche) n'arrive pas en caisse."""
        self.env.cr.execute("UPDATE hr_employee SET pin = NULL WHERE id = %s",
                            [self.moussa.id])
        self.moussa.invalidate_recordset(['pin'])
        employes = self._employes(self._charger_caisse())
        self.assertNotIn("Moussa", employes)
        self.assertIn("Awa", employes)

    def test_le_tableau_des_droits_est_envoye(self):
        session = self._charger_caisse()['pos.session']['data'][0]
        self.assertEqual(session['_aite_droits'], regles.DROITS)
        self.assertEqual(session['_aite_niveaux'],
                         ['serveur', 'caissiere', 'superviseur', 'manager'])
        self.assertEqual(session['_aite_delai_retour_plan'],
                         regles.DELAI_RETOUR_PLAN)

    def test_une_caisse_hors_mode_n_est_pas_touchee(self):
        autre = self.env['pos.config'].create({
            'name': "Boutique",
            'module_pos_hr': True,
            'payment_method_ids': [(6, 0, self.cash_pm1.copy({
                'name': "Espèces boutique",
                'journal_id': self.env['account.journal'].create({
                    'name': "Caisse boutique", 'type': 'cash',
                    'code': 'CBOUT'}).id,
            }).ids)],
        })
        self.assertFalse(autre.aite_mode_restaurant)
        donnees = self._charger_caisse(autre)
        employes = self._employes(donnees)
        self.assertIn("Comptable", employes)
        self.assertNotIn('_aite_niveau', employes["Awa"])
        self.assertTrue(employes["Awa"]['_barcode'], "le badge reste lu hors mode")
        self.assertNotIn('_aite_droits', donnees['pos.session']['data'][0])

    def test_garder_l_employe_identifie_arrive_en_caisse(self):
        """Demande du Messager du 19/12/2026 : le réglage de la caisse (0
        d'office) et le niveau d'un responsable (au-delà, une identification
        gardée redemande le code) arrivent en caisse ; hors mode, rien."""
        donnees = self._charger_caisse()
        self.assertEqual(donnees['pos.config']['data'][0]['aite_delai_identification'], 0)
        session = donnees['pos.session']['data'][0]
        self.assertEqual(session['_aite_niveau_responsable'], 'superviseur')
        self.assertEqual(session['_aite_delai_retour_plan'], 300)
        self.config.aite_delai_identification = 5
        config = self._charger_caisse()['pos.config']['data'][0]
        self.assertEqual(config['aite_delai_identification'], 5)

    def test_le_delai_et_le_refus_arrivent_en_caisse(self):
        """Incrément 5 : la caisse lit le délai de l'orange et le refus des
        épuisés dans pos.config, chargé avec tous ses champs."""
        self.config.write({'aite_delai_alerte': 75, 'aite_refus_epuise': False})
        config = self._charger_caisse()['pos.config']['data'][0]
        self.assertEqual(config['aite_delai_alerte'], 75)
        self.assertFalse(config['aite_refus_epuise'])


@tagged('post_install', '-at_install', 'aite_pos_restaurant')
class TestModesReserves(RestaurantCommon):
    """AH-02 (incrément 2) : les modes « payer plus tard » sont réservés au
    manager en caisse. ``is_room_charge`` (note de chambre d'
    ``aite_hotel_pos_link``) n'étant pas chargé en caisse, c'est le serveur
    qui marque chaque mode (``_aite_reserve_manager``)."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        Methode = cls.env['pos.payment.method']
        cls.ardoise = Methode.create({'name': "Ardoise client", 'company_id': cls.company.id})
        cls.methodes = cls.ardoise
        cls.note_de_chambre = Methode
        if 'is_room_charge' in Methode._fields:
            cls.note_de_chambre = Methode.create({
                'name': "Note de chambre", 'is_room_charge': True,
                'company_id': cls.company.id})
            cls.methodes |= cls.note_de_chambre
        cls.config.payment_method_ids = [(4, m.id) for m in cls.methodes]

    def _modes(self, config=None):
        config = config or self.config
        config.open_ui()
        donnees = config.current_session_id.with_user(self.compte_caisse).load_data(
            ['pos.config', 'pos.payment.method'])
        return {m['id']: m for m in donnees['pos.payment.method']['data']}

    def test_l_ardoise_est_reservee_au_manager(self):
        self.assertEqual(self.ardoise.type, 'pay_later')
        modes = self._modes()
        self.assertIs(modes[self.ardoise.id]['_aite_reserve_manager'], True)

    def test_seuls_les_modes_payer_plus_tard_sont_reserves(self):
        """Espèces, banque : proposés à toute personne qui encaisse ; tout
        mode « payer plus tard » (ici aussi « Pay Later » de la caisse de
        test d'Odoo) : réservé, sauf la note de chambre."""
        modes = self._modes()
        reserves = self.config.payment_method_ids.filtered(
            lambda m: m.type == 'pay_later') - self.note_de_chambre
        self.assertIn(self.ardoise, reserves)
        self.assertTrue(self.config.payment_method_ids - reserves - self.note_de_chambre)
        for methode in self.config.payment_method_ids:
            with self.subTest(mode=methode.name):
                self.assertIs(modes[methode.id]['_aite_reserve_manager'],
                              methode in reserves)

    def test_la_note_de_chambre_reste_proposee(self):
        if not self.note_de_chambre:
            self.skipTest("aite_hotel_pos_link n'est pas installé")
        modes = self._modes()
        self.assertIs(modes[self.note_de_chambre.id]['_aite_reserve_manager'], False)

    def test_hors_mode_aucune_marque(self):
        self.config.aite_mode_restaurant = False
        modes = self._modes()
        self.assertNotIn('_aite_reserve_manager', modes[self.ardoise.id])


@tagged('post_install', '-at_install', 'aite_pos_restaurant')
class TestDessinPortrait(RestaurantCommon):
    """Le dessin portrait du plan de salle (tablette tenue en portrait ;
    models/restaurant_table.py) : ses champs arrivent en caisse, la place
    portrait tapée à la main prend sa référence, et la règle de validité
    (tolérance, salle) est celle de la caisse (plan_portrait.js)."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.salle = cls.config.floor_ids[:1]
        cls.table = cls.env['restaurant.table'].create({
            'floor_id': cls.salle.id, 'table_number': 77, 'seats': 4, 'position_h': 20,
            'position_v': 30, 'width': 150, 'height': 41})

    def test_les_champs_portrait_arrivent_en_caisse(self):
        self.table.write({'aite_portrait_x': 6, 'aite_portrait_y': 24,
                          'aite_portrait_largeur': 120, 'aite_portrait_hauteur': 54})
        self.salle.write({'aite_portrait_largeur': 600, 'aite_portrait_hauteur': 800})
        config = self.config
        config.open_ui()
        donnees = config.current_session_id.with_user(self.compte_caisse).load_data(
            ['pos.config', 'restaurant.floor', 'restaurant.table'])
        for modele, champs in (('restaurant.table', CHAMPS_PORTRAIT_TABLE),
                               ('restaurant.floor', CHAMPS_PORTRAIT_SALLE)):
            self.assertNotIn('error', donnees[modele])
            self.assertLessEqual(set(champs), set(donnees[modele]['fields']), modele)
        table = next(t for t in donnees['restaurant.table']['data'] if t['id'] == self.table.id)
        self.assertEqual((table['aite_portrait_x'], table['aite_portrait_largeur'],
                          table['aite_portrait_ref']), (6, 120, "20;30;150;41;%d" % self.salle.id))
        salle = next(s for s in donnees['restaurant.floor']['data'] if s['id'] == self.salle.id)
        self.assertEqual((salle['aite_portrait_largeur'], salle['aite_portrait_hauteur']), (600, 800))

    def test_place_tapee_a_la_main(self):
        """Fiche de la table (mode développeur) : les quatre valeurs suffisent,
        la référence est la place paysage du moment ; effacée, plus de
        référence."""
        self.assertFalse(self.table.aite_portrait_valide)
        self.table.write({'aite_portrait_x': 6, 'aite_portrait_y': 24,
                          'aite_portrait_largeur': 120, 'aite_portrait_hauteur': 54})
        self.assertEqual(self.table.aite_portrait_ref, "20;30;150;41;%d" % self.salle.id)
        self.assertTrue(self.table.aite_portrait_valide)
        self.assertFalse(self.table.aite_poser_portrait(6, 24, 120, 54), "rien ne change")
        self.table.aite_portrait_largeur = 0
        self.assertFalse(self.table.aite_portrait_ref)
        self.assertFalse(self.table.aite_portrait_valide)

    def test_tolerance_et_salle(self):
        """Glissée de quelques pixels (au plus 10), la table garde sa place
        portrait ; déplacée ou agrandie de plus, ou passée dans une autre
        salle, non. La même tolérance que la caisse."""
        self.assertEqual(TOLERANCE_PORTRAIT, 10)
        self.table.aite_poser_portrait(6, 24, 120, 54)
        for champ, valeur, valide in (('position_h', 20.3, True), ('position_h', 30, True),
                                      ('position_v', 21, True), ('width', 160, True),
                                      ('position_h', 31, False), ('height', 60, False),
                                      ('position_v', -5, False)):
            self.table.write({champ: valeur})
            self.assertEqual(self.table.aite_portrait_valide, valide, (champ, valeur))
            self.table.write({'position_h': 20, 'position_v': 30, 'width': 150, 'height': 41})
            self.assertTrue(self.table.aite_portrait_valide)
        autre = self.env['restaurant.floor'].create({'name': "Terrasse",
                                                     'pos_config_ids': [(4, self.config.id)]})
        self.table.floor_id = autre
        self.assertFalse(self.table.aite_portrait_valide, "changée de salle")
        self.table.floor_id = self.salle
        self.assertTrue(self.table.aite_portrait_valide)
        self.assertFalse(reference_valable("20;30;150;41", 20, 30, 150, 41, self.salle.id),
                         "référence sans salle")
        self.assertFalse(reference_valable("nan;30;150;41;x", 20, 30, 150, 41, self.salle.id))


@tagged('post_install', '-at_install', 'aite_pos_restaurant')
class TestDemanderPersonnes(RestaurantCommon):
    """« Demander le nombre de personnes », un réglage par salle (demande du
    Messager du 19/12/2026 : pas de nombre de personnes pour les tables à
    emporter) : coché d'office (rien ne change pour une salle existante ni
    pour une salle créée), envoyé à la caisse, visible et modifiable dans le
    formulaire du plan de salle avec sa phrase « ce qui va se passer »."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.salle = cls.config.floor_ids[:1]

    def test_coche_d_office(self):
        self.assertTrue(self.salle.aite_demander_personnes)
        nouvelle = self.env['restaurant.floor'].create({'name': "Terrasse"})
        self.assertTrue(nouvelle.aite_demander_personnes)

    def test_le_reglage_arrive_en_caisse(self):
        autre = self.env['restaurant.floor'].create({
            'name': "À emporter", 'pos_config_ids': [(4, self.config.id)],
            'aite_demander_personnes': False})
        self.config.open_ui()
        donnees = self.config.current_session_id.with_user(self.compte_caisse).load_data(
            ['pos.config', 'restaurant.floor', 'restaurant.table'])
        self.assertNotIn('error', donnees['restaurant.floor'])
        self.assertIn('aite_demander_personnes', donnees['restaurant.floor']['fields'])
        salles = {s['id']: s['aite_demander_personnes']
                  for s in donnees['restaurant.floor']['data']}
        self.assertEqual(salles[self.salle.id], True)
        self.assertEqual(salles[autre.id], False)

    def test_dans_le_formulaire_du_plan_de_salle(self):
        """La case est dans le formulaire de la salle, hors mode développeur,
        avec sa phrase ; le manager du Point de Vente la change."""
        vue = self.env['restaurant.floor'].get_view(
            self.env.ref('pos_restaurant.view_restaurant_floor_form').id, 'form')
        self.assertIn('name="aite_demander_personnes"', vue['arch'])
        self.assertIn("La caisse ne demande pas le", vue['arch'])
        manager = self.env['res.users'].create({
            'name': "Responsable salle", 'login': 'resp_salle_personnes',
            'groups_id': [(6, 0, [self.env.ref('point_of_sale.group_pos_manager').id])]})
        self.salle.with_user(manager).aite_demander_personnes = False
        self.assertFalse(self.salle.aite_demander_personnes)
