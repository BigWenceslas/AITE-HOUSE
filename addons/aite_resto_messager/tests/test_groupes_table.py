# -*- coding: utf-8 -*-
"""Le réglage « Plusieurs groupes sur une même table » chez Le Messager.

Le client a demandé « sur une table, deux groupes qui consomment et peuvent
avoir deux factures séparées ». La case est décochée d'office dans
aite_pos_restaurant ; la pose de la carte la coche UNE fois sur la caisse du
restaurant : à l'installation, et à la mise à niveau d'une base déjà
installée qui ne l'a jamais reçue (clé ``reglage:groupes_table:<caisse>`` du
registre). Décochée ensuite par le client, elle le reste.
"""
import json

from odoo.tests import TransactionCase, tagged

from odoo.addons.aite_resto_messager.models.carte import REGISTRE


@tagged('post_install', '-at_install', 'aite_resto_messager')
class TestReglageGroupesTable(TransactionCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.Carte = cls.env['aite.resto.messager.carte']
        cls.caisse = cls.env['pos.config'].search([('aite_mode_restaurant', '=', True)], limit=1)
        cls.cle = 'reglage:groupes_table:%d' % cls.caisse.id

    def _registre(self):
        return set(json.loads(
            self.env['ir.config_parameter'].sudo().get_param(REGISTRE) or '[]'))

    def _oublier_la_cle(self):
        """La base telle que la laissait une version d'avant les groupes : la
        case décochée, pas de clé dans le registre."""
        self.caisse.with_context(aite_pose_technique=True).aite_groupes_table = False
        registre = self._registre()
        registre.discard(self.cle)
        self.env['ir.config_parameter'].sudo().set_param(
            REGISTRE, json.dumps(sorted(registre), ensure_ascii=False))

    def _mettre_a_niveau(self):
        """Ce que fait la mise à niveau du module (data/carte_data.xml)."""
        return "\n".join(self.Carte._poser_partout())

    def test_reglage_groupes_coche_une_fois(self):
        """À l'installation, la case est cochée et sa clé est au registre."""
        self.assertTrue(self.caisse, "la caisse du restaurant est posée")
        self.assertTrue(self.caisse.aite_groupes_table)
        self.assertIn(self.cle, self._registre())

    def test_reglage_groupes_pas_recoche(self):
        """Le client décoche la case : une mise à niveau ne la recoche pas."""
        self.caisse.aite_groupes_table = False
        self._mettre_a_niveau()
        self._mettre_a_niveau()
        self.assertFalse(self.caisse.aite_groupes_table)
        self.assertIn(self.cle, self._registre())

    def test_reglage_groupes_coche_sur_une_base_deja_installee(self):
        """Une base installée avant les groupes (pas de clé au registre) : la
        mise à niveau coche la case, une fois."""
        self._oublier_la_cle()
        self.assertFalse(self.caisse.aite_groupes_table)
        self._mettre_a_niveau()
        self.assertTrue(self.caisse.aite_groupes_table)
        self.assertIn(self.cle, self._registre())
        # Le client la décoche ensuite : elle reste décochée.
        self.caisse.aite_groupes_table = False
        self._mettre_a_niveau()
        self.assertFalse(self.caisse.aite_groupes_table)

    def test_reglage_groupes_coche_caisse_ouverte(self):
        """La mise à niveau est faite pendant le service (une session de
        caisse ouverte) : la case est cochée quand même, et le reste de la
        pose n'est pas arrêté. Dans les réglages, elle ne se change que
        caisse fermée."""
        self._oublier_la_cle()
        session = self.env['pos.session'].sudo().search(
            [('config_id', '=', self.caisse.id), ('state', '!=', 'closed')], limit=1)
        if not session:
            session = self.env['pos.session'].sudo().create(
                {'config_id': self.caisse.id, 'user_id': self.env.uid})
        self.assertNotEqual(session.state, 'closed')
        bilan = self._mettre_a_niveau()
        self.assertTrue(self.caisse.aite_groupes_table)
        self.assertIn(self.cle, self._registre())
        self.assertNotIn("n'a pas pu être posée", bilan)
