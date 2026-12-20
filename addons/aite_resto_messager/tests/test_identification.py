# -*- coding: utf-8 -*-
"""« Garder l'employé identifié » chez Le Messager.

Le client a demandé, le 19/12/2026 au soir : « pour le code des serveurs et
caissières, on doit pouvoir configurer le délai d'inactivité, car en
pratique entrer le code à chaque fois est un peu lourd ». Le réglage vaut 0
d'office dans aite_pos_restaurant (le code à chaque table) ; la pose de la
carte le met à 5 minutes UNE fois sur la caisse du restaurant : à
l'installation, et à la mise à niveau d'une base déjà installée qui ne l'a
jamais reçu (clé ``reglage:delai_identification:<caisse>`` du registre).
Changé ensuite par le client (0 compris), il le reste ; une valeur réglée
par le client avant cette version est gardée. Posé même caisse ouverte (les
tablettes le lisent à leur prochain chargement).
"""
import json

from odoo.tests import TransactionCase, tagged

from odoo.addons.aite_pos_restaurant.tests.test_tours import AiteToursModeCommon
from odoo.addons.aite_resto_messager.models.carte import (
    DELAI_IDENTIFICATION_MESSAGER, REGISTRE)


@tagged('post_install', '-at_install', 'aite_resto_messager')
class TestGarderLEmployeIdentifie(TransactionCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.Carte = cls.env['aite.resto.messager.carte']
        cls.caisse = cls.env['pos.config'].search([('aite_mode_restaurant', '=', True)], limit=1)
        cls.cle = 'reglage:delai_identification:%d' % cls.caisse.id

    def _registre(self):
        return set(json.loads(
            self.env['ir.config_parameter'].sudo().get_param(REGISTRE) or '[]'))

    def _base_d_avant(self, valeur=0):
        """La base telle que la laissait une version d'avant ce réglage :
        ``valeur`` (0 : la colonne venait d'être créée), pas de clé au
        registre."""
        self.caisse.aite_delai_identification = valeur
        registre = self._registre()
        registre.discard(self.cle)
        self.env['ir.config_parameter'].sudo().set_param(
            REGISTRE, json.dumps(sorted(registre), ensure_ascii=False))

    def _mettre_a_niveau(self):
        """Ce que fait la mise à niveau du module (data/carte_data.xml)."""
        return "\n".join(self.Carte._poser_partout())

    def test_cinq_minutes_a_l_installation(self):
        self.assertEqual(DELAI_IDENTIFICATION_MESSAGER, 5)
        self.assertTrue(self.caisse, "la caisse du restaurant est posée")
        self.assertEqual(self.caisse.aite_delai_identification, 5)
        self.assertIn(self.cle, self._registre())

    def test_le_choix_du_client_est_garde(self):
        """Le client passe à 3, puis à 0 : une mise à niveau ne le change
        plus, et le bilan n'en parle plus."""
        self.caisse.aite_delai_identification = 3
        bilan = self._mettre_a_niveau()
        self.assertEqual(self.caisse.aite_delai_identification, 3)
        self.assertNotIn("Garder l'employé identifié", bilan)
        self.caisse.aite_delai_identification = 0
        self._mettre_a_niveau()
        self.assertEqual(self.caisse.aite_delai_identification, 0)

    def test_base_deja_installee(self):
        """Une base installée en 0.6, 0.7 ou 0.8 : 5 minutes posées, une
        fois, et le bilan le dit avec le risque et le cadenas."""
        self._base_d_avant()
        bilan = self._mettre_a_niveau()
        self.assertEqual(self.caisse.aite_delai_identification, 5)
        self.assertIn(self.cle, self._registre())
        self.assertIn("l'employé reste identifié sur sa tablette 5 minutes sans activité", bilan)
        self.assertIn("commande sous le nom affiché", bilan)
        self.assertIn("cadenas « Verrouiller »", bilan)
        self.assertIn("redemandent toujours le code", bilan)
        # Une seconde mise à niveau : rien de plus, rien dans le bilan.
        bilan = self._mettre_a_niveau()
        self.assertEqual(self.caisse.aite_delai_identification, 5)
        self.assertNotIn("Garder l'employé identifié", bilan)

    def test_valeur_deja_reglee_par_le_client(self):
        """Une valeur réglée par le client avant que la pose n'ait eu lieu
        est gardée, et le bilan le dit une fois."""
        self._base_d_avant(10)
        bilan = self._mettre_a_niveau()
        self.assertEqual(self.caisse.aite_delai_identification, 10)
        self.assertIn("vous aviez déjà réglé « Garder l'employé identifié » à 10 minutes", bilan)
        self.assertIn(self.cle, self._registre())

    def test_pose_caisse_ouverte(self):
        """Pendant le service (une session ouverte) : posé quand même ; le
        reste de la pose n'est pas arrêté."""
        self._base_d_avant()
        session = self.env['pos.session'].sudo().search(
            [('config_id', '=', self.caisse.id), ('state', '!=', 'closed')], limit=1)
        if not session:
            session = self.env['pos.session'].sudo().create(
                {'config_id': self.caisse.id, 'user_id': self.env.uid})
        bilan = self._mettre_a_niveau()
        self.assertEqual(self.caisse.aite_delai_identification, 5)
        self.assertNotIn("n'a pas pu être posée", bilan)


@tagged('post_install', '-at_install', 'aite_resto_messager')
class TestToursArdoiseGardee(AiteToursModeCommon):
    """« Mettre sur ardoise » (aite_pos_credit, installé avec Le Messager) et
    « Garder l'employé identifié » : le manager gardé sans son code voit
    toujours le bouton, et le toucher redemande son code (contrôle du lot
    18.0.1.0.24 : le bouton disparaissait, alors que l'aide dit que
    l'ardoise redemande le code)."""

    def test_bouton_ardoise_manager_garde(self):
        ardoise = self.env['pos.payment.method'].create({
            'name': "Ardoise client", 'is_aite_credit': True,
            'company_id': self.env.company.id})
        self.assertEqual(ardoise.type, 'pay_later')
        self.pos_config.write({'payment_method_ids': [(4, ardoise.id)],
                               'aite_delai_identification': 2})
        self._ouvrir_la_caisse()
        self.start_pos_tour('AiteIdentificationBoutonArdoiseTour', login='pos_user')
        # Le code retapé ne met rien sur l'ardoise sans client : rien d'encaissé.
        self.assertFalse(self.env['pos.order'].search_count([
            ('config_id', '=', self.pos_config.id),
            ('state', 'in', ('paid', 'done', 'invoiced'))]))
