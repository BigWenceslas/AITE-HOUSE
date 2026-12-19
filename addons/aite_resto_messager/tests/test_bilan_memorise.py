# -*- coding: utf-8 -*-
"""Le bilan de la dernière installation ou mise à niveau, gardé dans la base
et montré par le menu « Poser la carte Le Messager » (18.0.1.0.7).

Avant, ce bilan n'allait qu'au journal du serveur : après « Mettre à
niveau », le menu ne disait que ce qu'il venait de faire lui-même (le plus
souvent « rien de nouveau »), et le LISEZMOI ne pouvait pas dire vrai à
l'étape « LIRE LE BILAN ». Le bilan est gardé dans le paramètre système
aite_resto_messager.dernier_bilan (date, installation ou mise à niveau,
version, une ligne par société) ; le menu montre d'abord ce bilan
(seulement les sociétés de l'utilisateur), puis ce qu'il vient de faire.
"""
import json
from unittest.mock import patch

from odoo.tests import TransactionCase, tagged

from odoo.addons.aite_resto_messager.models import carte as module_carte
from odoo.addons.aite_resto_messager.models.carte import BILAN_MEMORISE

SEPARATION = "\n\nCe que ce menu vient de faire :\n"


@tagged('post_install', '-at_install', 'aite_resto_messager')
class TestBilanMemorise(TransactionCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.Carte = cls.env['aite.resto.messager.carte']
        cls.Parametres = cls.env['ir.config_parameter'].sudo()
        cls.version = cls.env['ir.module.module'].search(
            [('name', '=', 'aite_resto_messager')]).latest_version

    def _garde(self):
        return json.loads(self.Parametres.get_param(BILAN_MEMORISE))

    def _message(self, **contexte):
        action = self.Carte.with_context(**contexte).action_poser_carte()
        self.assertEqual(action['tag'], 'display_notification')
        self.assertEqual(action['params']['className'], 'o_aite_bilan_carte')
        # Les espaces insécables de la fenêtre (18.0.1.0.8) lues comme des espaces.
        return action['params']['message'].replace('\u00a0', ' ')

    def test_l_installation_a_garde_son_bilan(self):
        """La base de test vient d'être installée : son bilan est gardé, et
        la ligne « pas encore de plan comptable » d'une base neuve a été
        remplacée par ce qui a été posé au chargement du plan comptable."""
        garde = self._garde()
        self.assertIn(garde['operation'], ('installation', 'mise_a_niveau'))
        self.assertEqual(garde['version'], self.version)
        self.assertTrue(garde['date'])
        lignes = {ligne['societe']: ligne for ligne in garde['lignes']}
        self.assertIn(self.env.company.id, lignes)
        ligne = lignes[self.env.company.id]
        self.assertFalse(ligne['attente_plan'])
        self.assertTrue(ligne['texte'].startswith("%s : " % self.env.company.name))
        self.assertIn("Carte posée : 199 produits", ligne['texte'])

    def test_la_mise_a_niveau_garde_son_bilan(self):
        self.Parametres.set_param(BILAN_MEMORISE, "")
        bilans = self.Carte._poser_partout()
        garde = self._garde()
        self.assertEqual(garde['operation'], 'mise_a_niveau')
        self.assertEqual(garde['version'], self.version)
        self.assertEqual([ligne['texte'] for ligne in garde['lignes']], bilans)
        self.assertEqual({ligne['societe'] for ligne in garde['lignes']},
                         set(self.env['res.company'].search([]).ids))

    def test_le_menu_montre_le_dernier_bilan_puis_ce_qu_il_fait(self):
        self.Carte._poser_partout()
        garde = self._garde()
        # Mise à niveau faite le 19/12/2026 à 07:52 UTC : 08:52 à Douala.
        garde['date'] = "2026-12-19 07:52:00"
        garde['lignes'][0:0] = [{'societe': self.env.company.id, 'attente_plan': False,
                                 'texte': "Ligne gardée de la mise à niveau."}]
        self.Parametres.set_param(BILAN_MEMORISE, json.dumps(garde))
        message = self._message(tz='Africa/Douala')
        dernier, menu = message.split(SEPARATION)
        self.assertTrue(dernier.startswith(
            "Dernière mise à niveau (version %s), le 19/12/2026 à 08:52 :\n"
            "Ligne gardée de la mise à niveau.\n" % self.version), dernier)
        self.assertIn("%s : Carte posée : 199 produits" % self.env.company.name, menu)
        # Le menu ne remplace pas le bilan gardé.
        self.assertEqual(self._garde()['date'], "2026-12-19 07:52:00")
        # Sans fuseau connu : l'heure UTC, et le texte le dit.
        self.env.user.tz = False
        message = self._message(tz=False)
        self.assertIn("le 19/12/2026 à 07:52 (heure UTC) :", message)

    def test_installation(self):
        self.Parametres.set_param(BILAN_MEMORISE, json.dumps({
            'date': "2026-12-19 07:52:00", 'operation': 'installation', 'version': "18.0.1.0.7",
            'lignes': [{'societe': self.env.company.id, 'texte': "Posé.", 'attente_plan': False}]}))
        message = self._message(tz='Africa/Douala')
        self.assertTrue(message.startswith(
            "Installation du module (version 18.0.1.0.7), le 19/12/2026 à 08:52 :\nPosé."
            + SEPARATION), message)

    def test_base_installee_avant_18_0_1_0_7(self):
        """Aucun bilan gardé : le menu le dit, puis fait son travail, sans
        rien garder lui-même."""
        self.Parametres.search([('key', '=', BILAN_MEMORISE)]).unlink()
        message = self._message()
        self.assertTrue(message.startswith(
            "Dernière installation ou mise à niveau : son bilan n'a pas été gardé dans la base "
            "(il ne l'est que depuis la version 18.0.1.0.7 du module) ; il est dans le journal "
            "du serveur." + SEPARATION), message)
        self.assertFalse(self.Parametres.get_param(BILAN_MEMORISE))
        # Illisible : de même.
        self.Parametres.set_param(BILAN_MEMORISE, "{pas du json")
        self.assertIn("son bilan n'a pas été gardé", self._message())

    def test_seulement_les_societes_de_l_utilisateur(self):
        autre = self.env['res.company'].create({
            'name': "Société hors de mes droits", 'country_id': self.env.ref('base.cm').id,
            'currency_id': self.env.ref('base.XAF').id})
        self.Parametres.set_param(BILAN_MEMORISE, json.dumps({
            'date': "2026-12-19 07:52:00", 'operation': 'mise_a_niveau', 'version': "18.0.1.0.7",
            'lignes': [{'societe': autre.id, 'texte': "Société hors de mes droits : posé."},
                       {'societe': self.env.company.id, 'texte': "Ma société : posé."},
                       {'societe': None, 'texte': "Pour toute la base."}]}))
        message = self.Carte.with_context(
            allowed_company_ids=[self.env.company.id]).action_poser_carte()['params']['message']
        message = message.replace('\u00a0', ' ')
        dernier = message.split(SEPARATION)[0]
        self.assertNotIn(autre.name, message)
        self.assertIn("Ma société : posé.\nPour toute la base.", dernier)
        # Aucune ligne pour l'utilisateur.
        self.Parametres.set_param(BILAN_MEMORISE, json.dumps({
            'date': "2026-12-19 07:52:00", 'operation': 'mise_a_niveau', 'version': "",
            'lignes': [{'societe': autre.id, 'texte': "Société hors de mes droits : posé."}]}))
        message = self.Carte.with_context(
            allowed_company_ids=[self.env.company.id], tz='Africa/Douala',
        ).action_poser_carte()['params']['message'].replace('\u00a0', ' ')
        self.assertTrue(message.startswith(
            "Dernière mise à niveau, le 19/12/2026 à 08:52 : rien pour vos sociétés."
            + SEPARATION), message)

    def test_plan_comptable_charge_apres_les_donnees(self):
        """Base neuve : la carte est posée au chargement du plan comptable,
        après les données du module ; la ligne « pas encore de plan
        comptable » de la société est remplacée, rien d'autre."""
        societe = self.env.company
        self.Parametres.set_param(BILAN_MEMORISE, json.dumps({
            'date': "2026-12-19 07:52:00", 'operation': 'installation', 'version': "18.0.1.0.7",
            'lignes': [{'societe': societe.id, 'attente_plan': True,
                        'texte': "%s : pas encore de plan comptable." % societe.name},
                       {'societe': None, 'attente_plan': False, 'texte': "Autre ligne."}]}))
        self.assertTrue(self.Carte._completer_bilan_memorise(societe, "%s : posée." % societe.name))
        garde = self._garde()
        self.assertEqual(garde['date'], "2026-12-19 07:52:00")
        self.assertEqual([ligne['texte'] for ligne in garde['lignes']],
                         ["%s : posée." % societe.name, "Autre ligne."])
        self.assertFalse(garde['lignes'][0]['attente_plan'])
        # Plan comptable d'une société chargé plus tard (ni installation ni
        # mise à niveau) : le bilan gardé ne change pas.
        self.assertFalse(self.Carte._completer_bilan_memorise(societe, "Encore."))
        self.assertEqual(self._garde(), garde)
        self.Parametres.search([('key', '=', BILAN_MEMORISE)]).unlink()
        self.assertFalse(self.Carte._completer_bilan_memorise(societe, "Encore."))
        self.assertFalse(self.Parametres.get_param(BILAN_MEMORISE))

    def test_ecrans_de_cuisine_ajoutes_au_bilan(self):
        self.Parametres.set_param(BILAN_MEMORISE, json.dumps({
            'date': "2026-12-19 07:52:00", 'operation': 'mise_a_niveau', 'version': "18.0.1.0.7",
            'lignes': [{'societe': None, 'attente_plan': False, 'texte': "Posé."}]}))
        self.Carte._ajouter_au_bilan_memorise([{'societe': None, 'texte': "Écrans créés."}])
        self.assertEqual([ligne['texte'] for ligne in self._garde()['lignes']],
                         ["Posé.", "Écrans créés."])

    def test_aite_pos_restaurant_pas_a_jour(self):
        """« -u aite_resto_messager » seul, aite_pos_restaurant pas à jour :
        rien n'est posé, et le bilan gardé le dit (le manager le lit dans le
        menu)."""
        with patch.object(module_carte.sql, 'column_exists', return_value=False):
            bilans = self.Carte._poser_partout()
        self.assertIn("-u aite_pos_restaurant", bilans[0])
        garde = self._garde()
        self.assertEqual([ligne['texte'] for ligne in garde['lignes']], bilans)
        self.assertIsNone(garde['lignes'][0]['societe'])
        self.assertIn(bilans[0], self._message().split(SEPARATION)[0])

    def test_style_du_bilan_compile(self):
        """static/backend/bilan.scss se compile avec le style de l'interface :
        une erreur de compilation (vue le 19/12/2026 : ``min()`` de Sass avec
        ``calc()``) casse TOUT le style de l'interface d'Odoo, pas seulement
        la fenêtre du bilan."""
        bundle = self.env['ir.qweb']._get_asset_bundle('web.assets_backend', js=False)
        css = bundle.preprocess_css()
        self.assertFalse(bundle.css_errors, bundle.css_errors)
        self.assertIn(".o_notification.o_aite_bilan_carte .o_notification_content", css)
        self.assertIn("white-space: pre-line", css)
