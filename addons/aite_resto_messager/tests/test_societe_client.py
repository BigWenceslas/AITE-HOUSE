# -*- coding: utf-8 -*-
"""La société du client depuis le fichier de la livraison de production
(data/societe_client.json, hors du dépôt git) — aite_resto_messager
18.0.1.0.7. Valeurs FICTIVES : le vrai fichier n'est jamais dans le dépôt.

- avec le fichier : nom, NIU (``vat``), RC (``company_registry``) posés une
  fois sur la société de la caisse, e-mail vidé ; le bilan le dit ;
- rejouée : rien ; le client change le nom ou le NIU ensuite : jamais
  réécrit ;
- sans le fichier : rien ne change, le bilan n'en dit rien ;
- fichier illisible : rien n'est posé ni retenu, le bilan le dit ;
- nom déjà porté par une autre société : le nom n'est pas posé.
"""
import json
import os
import tempfile
from unittest.mock import patch

from odoo.tests import TransactionCase, tagged

from odoo.addons.aite_resto_messager.models import carte
from odoo.addons.aite_resto_messager.models.carte import REGISTRE

FICTIF = {"nom": "Restaurant Fictif Essai", "niu": "M000000000000X",
          "rc": "RC/TEST/2026/B/0001", "email": ""}


@tagged('post_install', '-at_install', 'aite_resto_messager')
class TestSocieteClient(TransactionCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.caisse = cls.env['pos.config'].search(
            [('aite_mode_restaurant', '=', True), ('company_id', '=', cls.env.company.id)],
            order='id', limit=1)
        cls.company = cls.caisse.company_id
        cls.Carte = cls.env['aite.resto.messager.carte']

    def setUp(self):
        super().setUp()
        # La base telle que l'a laissée une version sans le fichier.
        self._ecrire_registre({c for c in self._registre() if not c.startswith('societe_client:')})
        self.company.write({'email': "contact@exemple.test", 'vat': False,
                            'company_registry': False})
        self.dossier = tempfile.TemporaryDirectory()
        self.addCleanup(self.dossier.cleanup)
        self.chemin = os.path.join(self.dossier.name, 'societe_client.json')

    def _registre(self):
        return set(json.loads(self.env['ir.config_parameter'].sudo().get_param(REGISTRE)))

    def _ecrire_registre(self, registre):
        self.env['ir.config_parameter'].sudo().set_param(REGISTRE, json.dumps(sorted(registre)))

    def _fichier(self, contenu):
        with open(self.chemin, 'w', encoding='utf-8') as fichier:
            fichier.write(contenu if isinstance(contenu, str) else json.dumps(contenu))

    def _mettre_a_niveau(self):
        with patch.object(carte, 'CHEMIN_SOCIETE', self.chemin):
            return "\n".join(self.Carte._poser_partout())

    def test_avec_le_fichier_pose_une_fois(self):
        self._fichier(FICTIF)
        bilan = self._mettre_a_niveau()
        self.assertEqual((self.company.name, self.company.vat, self.company.company_registry),
                         (FICTIF['nom'], FICTIF['niu'], FICTIF['rc']))
        self.assertFalse(self.company.email, "e-mail vidé")
        self.assertIn('societe_client:%d' % self.company.id, self._registre())
        self.assertIn("Société (fichier de la livraison, posé une fois) : nom « Restaurant Fictif "
                      "Essai », NIU M000000000000X, RC RC/TEST/2026/B/0001, e-mail vidé.", bilan)
        self.assertIn("Le ticket de caisse imprime sous le nom « NIU : … » et « RC : … ».", bilan)
        # Rejouée : rien.
        bilan = self._mettre_a_niveau()
        self.assertNotIn("Société (fichier", bilan)
        # Le client change le nom, le NIU, l'e-mail : jamais réécrits.
        self.company.write({'name': "Le Messager", 'vat': "M999999999999Z",
                            'email': "messager@exemple.test"})
        for _fois in range(2):
            bilan = self._mettre_a_niveau()
            self.assertEqual((self.company.name, self.company.vat, self.company.email),
                             ("Le Messager", "M999999999999Z", "messager@exemple.test"))
            self.assertNotIn("Société (fichier", bilan)

    def test_sans_le_fichier_rien_ne_change(self):
        avant = (self.company.name, self.company.vat, self.company.company_registry,
                 self.company.email)
        bilan = self._mettre_a_niveau()     # self.chemin n'existe pas
        self.assertEqual((self.company.name, self.company.vat, self.company.company_registry,
                          self.company.email), avant)
        self.assertFalse({c for c in self._registre() if c.startswith('societe_client:')})
        self.assertNotIn("Société", bilan)
        self.assertNotIn("NIU", bilan)
        # Le fichier arrive avec une livraison suivante : posé alors.
        self._fichier(FICTIF)
        self._mettre_a_niveau()
        self.assertEqual(self.company.vat, FICTIF['niu'])

    def test_fichier_illisible(self):
        self._fichier("{ pas du json")
        avant = (self.company.name, self.company.vat)
        bilan = self._mettre_a_niveau()
        self.assertEqual((self.company.name, self.company.vat), avant)
        self.assertFalse({c for c in self._registre() if c.startswith('societe_client:')})
        self.assertIn("Société : le fichier data/societe_client.json de la livraison est "
                      "illisible", bilan)
        # Réparé : posé à la mise à niveau suivante.
        self._fichier(FICTIF)
        self._mettre_a_niveau()
        self.assertEqual(self.company.vat, FICTIF['niu'])

    def test_nom_deja_pris_par_une_autre_societe(self):
        self.env['res.company'].create({'name': FICTIF['nom']})
        nom = self.company.name
        self._fichier(FICTIF)
        bilan = self._mettre_a_niveau()
        self.assertEqual(self.company.name, nom, "jamais deux sociétés du même nom")
        self.assertEqual(self.company.vat, FICTIF['niu'], "le reste est posé")
        self.assertIn("Le nom « Restaurant Fictif Essai » est déjà celui d'une autre société de "
                      "la base", bilan)

    def test_fichier_partiel(self):
        """Seulement le RC : le reste ne change pas (e-mail compris)."""
        self._fichier({"rc": "RC/TEST/2026/B/0002"})
        nom = self.company.name
        bilan = self._mettre_a_niveau()
        self.assertEqual(self.company.company_registry, "RC/TEST/2026/B/0002")
        self.assertEqual((self.company.name, self.company.email), (nom, "contact@exemple.test"))
        self.assertIn("Société (fichier de la livraison, posé une fois) : RC RC/TEST/2026/B/0002.",
                      bilan)

    def test_le_fichier_n_est_pas_dans_le_depot(self):
        """Le vrai fichier n'est jamais suivi par git : .gitignore l'exclut."""
        racine = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(
            os.path.abspath(carte.__file__)))))
        gitignore = os.path.join(racine, '.gitignore')
        if not os.path.isfile(gitignore):
            self.skipTest("pas de .gitignore (module livré seul)")
        with open(gitignore, encoding='utf-8') as fichier:
            self.assertIn("addons/aite_resto_messager/data/societe_client.json", fichier.read())
