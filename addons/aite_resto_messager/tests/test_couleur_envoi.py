# -*- coding: utf-8 -*-
"""« Une couleur par envoi » chez Le Messager.

Le client a demandé, le 19/12/2026 après l'ouverture : « Il faut aussi
séparer les couleurs. Quand je clique sur J'envoie, la couleur change à
chaque fois, pour qu'on sache qu'il y a une nouvelle commande » (sur le plan
des tables, une couleur par envoi). Le réglage est décoché d'office dans
aite_pos_restaurant ; la pose de la carte le coche UNE fois sur la caisse du
restaurant : à l'installation, et à la mise à niveau d'une base déjà
installée qui ne l'a jamais reçu (clé ``reglage:couleur_par_envoi:<caisse>``
du registre). Décoché ensuite par le client, il le reste.
"""
import json

from odoo.tests import TransactionCase, tagged

from odoo.addons.aite_resto_messager.models.carte import REGISTRE


@tagged('post_install', '-at_install', 'aite_resto_messager')
class TestUneCouleurParEnvoi(TransactionCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.Carte = cls.env['aite.resto.messager.carte']
        cls.caisse = cls.env['pos.config'].search([('aite_mode_restaurant', '=', True)], limit=1)
        cls.cle = 'reglage:couleur_par_envoi:%d' % cls.caisse.id

    def _registre(self):
        return set(json.loads(
            self.env['ir.config_parameter'].sudo().get_param(REGISTRE) or '[]'))

    def _base_d_avant(self):
        """La base telle que la laissait une version d'avant ce réglage : la
        colonne vient d'être créée (décochée), pas de clé au registre."""
        self.caisse.aite_couleur_par_envoi = False
        registre = self._registre()
        registre.discard(self.cle)
        self.env['ir.config_parameter'].sudo().set_param(
            REGISTRE, json.dumps(sorted(registre), ensure_ascii=False))

    def _mettre_a_niveau(self):
        """Ce que fait la mise à niveau du module (data/carte_data.xml)."""
        return "\n".join(self.Carte._poser_partout())

    def test_cochee_a_l_installation(self):
        self.assertTrue(self.caisse, "la caisse du restaurant est posée")
        self.assertTrue(self.caisse.aite_couleur_par_envoi)
        self.assertIn(self.cle, self._registre())

    def test_base_deja_installee_puis_decochee_par_le_client(self):
        """Une base installée en 0.6, 0.7 ou 0.8 : cochée une fois, le bilan
        le dit ; décochée ensuite par le client, une mise à niveau ne la
        recoche pas, et le bilan n'en parle plus."""
        self._base_d_avant()
        bilan = self._mettre_a_niveau()
        self.assertTrue(self.caisse.aite_couleur_par_envoi)
        self.assertIn(self.cle, self._registre())
        self.assertIn("« Une couleur par envoi » est cochée", bilan)
        self.assertIn("1er envoi bleu, 2e rose", bilan)
        self.assertIn("cadre noir", bilan)
        self.caisse.aite_couleur_par_envoi = False
        bilan = self._mettre_a_niveau()
        self.assertFalse(self.caisse.aite_couleur_par_envoi)
        self.assertNotIn("Une couleur par envoi", bilan)

    def test_pose_caisse_ouverte(self):
        """Pendant le service (une session ouverte) : cochée quand même (les
        tablettes la lisent au prochain chargement)."""
        self._base_d_avant()
        session = self.env['pos.session'].sudo().search(
            [('config_id', '=', self.caisse.id), ('state', '!=', 'closed')], limit=1)
        if not session:
            self.env['pos.session'].sudo().create(
                {'config_id': self.caisse.id, 'user_id': self.env.uid})
        bilan = self._mettre_a_niveau()
        self.assertTrue(self.caisse.aite_couleur_par_envoi)
        self.assertNotIn("n'a pas pu être posée", bilan)

    def test_deja_cochee_par_le_client(self):
        """Cochée par le client avant que la pose n'ait eu lieu : gardée,
        rien au bilan, la clé est notée."""
        self._base_d_avant()
        self.caisse.aite_couleur_par_envoi = True
        bilan = self._mettre_a_niveau()
        self.assertTrue(self.caisse.aite_couleur_par_envoi)
        self.assertIn(self.cle, self._registre())
        self.assertNotIn("Une couleur par envoi", bilan)
