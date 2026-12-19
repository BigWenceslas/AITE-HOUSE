# -*- coding: utf-8 -*-
"""La salle « À emporter » ne demande pas le nombre de personnes chez Le
Messager.

Le client, le 19/12/2026 : « Les tables à emporter doivent-elles demander le
nombre de personnes ? Non c'est pas nécessaire. » La case « Demander le
nombre de personnes » de chaque salle (aite_pos_restaurant 18.0.1.0.22) est
cochée d'office ; la pose de la carte la décoche UNE fois sur la salle « À
emporter » du module : à l'installation, et à la mise à niveau d'une base
installée qui ne l'a jamais reçue (18.0.1.0.6, 18.0.1.0.5 : clé
``reglage:personnes_emporter:<caisse>`` du registre absente). Recochée
ensuite par le client, elle le reste, et le bilan le dit une fois (seconde
clé ``reglage:personnes_emporter_client:<caisse>``). La salle « Salle »
garde la question.
"""
import json

from odoo.tests import TransactionCase, tagged

from odoo.addons.aite_resto_messager.models.carte import REGISTRE


@tagged('post_install', '-at_install', 'aite_resto_messager')
class TestPersonnesEmporter(TransactionCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.Carte = cls.env['aite.resto.messager.carte']
        cls.caisse = cls.env['pos.config'].search(
            [('aite_mode_restaurant', '=', True), ('company_id', '=', cls.env.company.id)],
            order='id', limit=1)
        cls.cle = 'reglage:personnes_emporter:%d' % cls.caisse.id
        cls.cle_choix = 'reglage:personnes_emporter_client:%d' % cls.caisse.id

    @property
    def emporter(self):
        return self.Carte._salle_emporter(self.caisse)

    @property
    def salle(self):
        return self.Carte._salle_de_la_caisse(self.caisse)

    def _registre(self):
        return set(json.loads(
            self.env['ir.config_parameter'].sudo().get_param(REGISTRE) or '[]'))

    def _revenir_a_0106(self):
        """La base telle que la laissait une version d'avant ce réglage
        (18.0.1.0.6, livrée le 19/12/2026, ou 18.0.1.0.5) : la case cochée
        (valeur posée par la mise à niveau d'aite_pos_restaurant sur les
        salles existantes), pas de clé dans le registre."""
        self.emporter.aite_demander_personnes = True
        registre = self._registre()
        registre.discard(self.cle)
        registre.discard(self.cle_choix)
        self.env['ir.config_parameter'].sudo().set_param(
            REGISTRE, json.dumps(sorted(registre), ensure_ascii=False))

    def _mettre_a_niveau(self):
        """Ce que fait la mise à niveau du module (data/carte_data.xml)."""
        return "\n".join(self.Carte._poser_partout())

    # ------------------------------------------------------------------

    def test_base_neuve(self):
        """À l'installation : « À emporter » ne demande pas, « Salle » si ; la
        clé est au registre."""
        self.assertTrue(self.emporter)
        self.assertFalse(self.emporter.aite_demander_personnes)
        self.assertTrue(self.salle.aite_demander_personnes)
        self.assertIn(self.cle, self._registre())

    def test_mise_a_niveau_depuis_0106(self):
        """Une base 18.0.1.0.6 (case cochée, pas de clé) : la mise à niveau
        décoche la case de la salle « À emporter », une fois, et le dit ; la
        salle « Salle » n'est pas touchée."""
        self._revenir_a_0106()
        self.assertTrue(self.emporter.aite_demander_personnes)
        bilan = self._mettre_a_niveau()
        self.assertFalse(self.emporter.aite_demander_personnes)
        self.assertTrue(self.salle.aite_demander_personnes)
        self.assertIn(self.cle, self._registre())
        self.assertIn("Salle « À emporter » : la caisse ne demande plus le nombre de personnes "
                      "quand on ouvre une de ses tables", bilan)
        self.assertIn("La salle « Salle » le demande toujours.", bilan)
        self.assertIn("Pour que la caisse le demande de nouveau : Point de Vente → "
                      "Configuration → Plans de salle → « À emporter », cochez la case "
                      "« Demander le nombre de personnes » ; une mise à niveau ne la "
                      "décochera plus.", bilan)
        self.assertIn("garde son nombre, et le bouton reste alors là pour le corriger", bilan)
        self.assertNotIn("4 personnes", bilan)
        self.assertNotIn(self.cle_choix, self._registre())

    def test_idempotente(self):
        """Rejouée, la pose ne change rien et n'en parle plus."""
        self._revenir_a_0106()
        self._mettre_a_niveau()
        registre = self._registre()
        ecrit = self.emporter.write_date
        bilan = self._mettre_a_niveau()
        self.assertFalse(self.emporter.aite_demander_personnes)
        self.assertEqual(self._registre(), registre)
        self.assertEqual(self.emporter.write_date, ecrit)
        self.assertNotIn("nombre de personnes", bilan)

    def test_choix_du_client_respecte(self):
        """Le client recoche la case après la pose : une mise à niveau ne la
        décoche plus, et le bilan dit que son choix est gardé — une fois : les
        mises à niveau suivantes n'en reparlent plus."""
        self._revenir_a_0106()
        self._mettre_a_niveau()
        self.emporter.aite_demander_personnes = True
        bilan = self._mettre_a_niveau()
        self.assertTrue(self.emporter.aite_demander_personnes)
        self.assertIn("Salle « À emporter » : vous avez coché « Demander le nombre de "
                      "personnes » sur cette salle ; votre choix est gardé", bilan)
        self.assertIn(self.cle_choix, self._registre())
        registre = self._registre()
        bilan = self._mettre_a_niveau()
        self.assertTrue(self.emporter.aite_demander_personnes)
        self.assertNotIn("nombre de personnes", bilan)
        self.assertEqual(self._registre(), registre)
        # Puis il la décoche à nouveau : rien à dire.
        self.emporter.aite_demander_personnes = False
        bilan = self._mettre_a_niveau()
        self.assertFalse(self.emporter.aite_demander_personnes)
        self.assertNotIn("nombre de personnes", bilan)

    def test_deja_decochee_par_le_client(self):
        """Avant la mise à niveau, le client avait déjà décoché la case (ou la
        base n'a jamais eu la clé) : rien n'est réécrit, rien n'est dit, la
        clé est écrite."""
        self._revenir_a_0106()
        self.emporter.aite_demander_personnes = False
        bilan = self._mettre_a_niveau()
        self.assertFalse(self.emporter.aite_demander_personnes)
        self.assertIn(self.cle, self._registre())
        self.assertNotIn("nombre de personnes", bilan)

    def test_caisse_ouverte(self):
        """Mise à niveau pendant le service : la case est décochée quand
        même (elle ne change que la question posée à l'ouverture d'une
        table) ; une addition déjà ouverte garde son nombre de personnes."""
        self._revenir_a_0106()
        session = self.env['pos.session'].sudo().search(
            [('config_id', '=', self.caisse.id), ('state', '!=', 'closed')], limit=1)
        if not session:
            session = self.env['pos.session'].sudo().create(
                {'config_id': self.caisse.id, 'user_id': self.env.uid})
        table = self.emporter.table_ids.filtered(lambda t: t.table_number == 300)
        addition = self.env['pos.order'].sudo().create({
            'session_id': session.id, 'company_id': self.caisse.company_id.id,
            'pricelist_id': self.caisse.pricelist_id.id, 'table_id': table.id,
            'customer_count': 3, 'amount_tax': 0, 'amount_total': 0, 'amount_paid': 0,
            'amount_return': 0,
        })
        self._mettre_a_niveau()
        self.assertFalse(self.emporter.aite_demander_personnes)
        self.assertEqual(addition.customer_count, 3)

    def test_salle_du_module_supprimee(self):
        """Le client a supprimé la salle « À emporter » du module (« Supprimer »
        dans la caisse l'archive) : elle n'est pas touchée, la clé n'est pas
        écrite."""
        self._revenir_a_0106()
        emporter = self.emporter
        emporter.active = False
        bilan = self._mettre_a_niveau()
        self.assertNotIn(self.cle, self._registre())
        self.assertTrue(emporter.aite_demander_personnes)
        self.assertNotIn("nombre de personnes", bilan)

    def test_salle_d_une_autre_caisse_jamais_touchee(self):
        """Une salle « Terrasse » ajoutée par le client garde la question."""
        terrasse = self.env['restaurant.floor'].create(
            {'name': "Terrasse", 'pos_config_ids': [(4, self.caisse.id)]})
        self._revenir_a_0106()
        self._mettre_a_niveau()
        self.assertTrue(terrasse.aite_demander_personnes)
