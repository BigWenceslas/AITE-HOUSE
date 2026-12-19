# -*- coding: utf-8 -*-
"""La société du client depuis le fichier de la livraison de production
(data/societe_client.json, hors du dépôt git) — aite_resto_messager
18.0.1.0.8. Valeurs FICTIVES : le vrai fichier n'est jamais dans le dépôt.

- avec le fichier : nom, NIU (``vat``), RC (``company_registry``) posés une
  fois sur la société de la caisse, e-mail vidé ; le bilan le dit ;
- rejouée : rien ; le client change le nom ou le NIU ensuite : jamais
  réécrit ;
- sans le fichier : rien ne change, le bilan n'en dit rien ;
- fichier illisible : rien n'est posé ni retenu, le bilan le dit ; un
  fichier avec une marque d'ordre (BOM) se lit ;
- plusieurs sociétés dans la base : rien n'est posé, le bilan le dit ;
- la fiche de réglages du 19/12/2026 suivie (NIU et RC dans l'en-tête du
  ticket de la caisse, N° TVA vide, RC dans « ID de la société ») : ni le
  NIU ni le RC ne sont écrits en double ;
- un NIU ou un RC déjà écrit par le client est gardé ;
- NIU refusé par le contrôle d'Odoo (base_vat) : le nom et le RC sont posés
  quand même, le NIU sans ce contrôle.
"""
import json
import os
import tempfile
from unittest.mock import patch

from odoo.exceptions import ValidationError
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
                      "Essai », NIU M000000000000X (champ « N° TVA »), RC RC/TEST/2026/B/0001 "
                      "(champ « ID de la société »), e-mail vidé.", bilan)
        self.assertIn("Après rechargement de la caisse sur chaque tablette, le ticket imprime "
                      "sous le nom « NIU : … » et « RC : … ».", bilan)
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

    def test_plusieurs_societes_rien_n_est_pose(self):
        """Une base à plusieurs sociétés : on ne sait pas laquelle est le
        restaurant ; rien n'est posé ni retenu, le bilan le dit."""
        self.env['res.company'].create({'name': "Hôtel Fictif Essai"})
        nom = self.company.name
        self._fichier(FICTIF)
        bilan = self._mettre_a_niveau()
        self.assertEqual((self.company.name, self.company.vat, self.company.company_registry),
                         (nom, False, False))
        self.assertFalse({c for c in self._registre() if c.startswith('societe_client:')})
        self.assertIn("Société : la base a 2 sociétés ; le nom, le NIU et le RC du fichier de la "
                      "livraison ne sont posés sur aucune", bilan)

    def test_fichier_avec_bom(self):
        with open(self.chemin, 'w', encoding='utf-8-sig') as fichier:
            fichier.write(json.dumps(FICTIF))
        self._mettre_a_niveau()
        self.assertEqual((self.company.vat, self.company.company_registry),
                         (FICTIF['niu'], FICTIF['rc']))

    def test_fiche_de_reglages_suivie(self):
        """Le client a suivi la fiche de réglages du 19/12/2026 : « NIU : … »
        et « RC : … » dans l'en-tête du ticket de la caisse, N° TVA vide, RC
        dans « ID de la société ». Ni le NIU ni le RC ne sont écrits en
        double ; l'en-tête n'est pas touché."""
        entete = "NIU : %s\nRC : %s" % (FICTIF['niu'], FICTIF['rc'])
        self.caisse.write({'is_header_or_footer': True, 'receipt_header': entete})
        self.company.write({'name': FICTIF['nom'], 'email': False,
                            'company_registry': FICTIF['rc']})
        self._fichier(FICTIF)
        bilan = self._mettre_a_niveau()
        self.assertFalse(self.company.vat, "le NIU est déjà dans l'en-tête : N° TVA laissé vide")
        self.assertEqual(self.company.company_registry, FICTIF['rc'])
        self.assertEqual(self.caisse.receipt_header, entete)
        self.assertIn('societe_client:%d' % self.company.id, self._registre())
        self.assertIn("Le NIU est déjà dans l'en-tête du ticket de la caisse « %s »"
                      % self.caisse.name, bilan)
        # Le RC est déjà dans la société, tel quel : rien à en dire.
        self.assertNotIn("Le RC est déjà dans l'en-tête du ticket", bilan)
        self.assertNotIn("le ticket imprime sous le nom", bilan)
        # Seulement le mot « NIU » dans l'en-tête, avec un autre numéro :
        # rien n'est écrit non plus.
        self._ecrire_registre({c for c in self._registre()
                               if not c.startswith('societe_client:')})
        self.caisse.receipt_header = "N.I.U. absent\nNiu : M111111111111A"
        self.company.company_registry = False
        self._mettre_a_niveau()
        self.assertFalse(self.company.vat)
        self.assertEqual(self.company.company_registry, FICTIF['rc'], "le RC n'y est plus")

    def test_numeros_du_client_gardes(self):
        """Un NIU ou un RC déjà écrit par le client (autre que celui du
        fichier) est gardé ; le bilan le dit."""
        self.company.write({'vat': "M999999999999Z", 'company_registry': "RC/TEST/AUTRE"})
        self._fichier(FICTIF)
        bilan = self._mettre_a_niveau()
        self.assertEqual((self.company.vat, self.company.company_registry),
                         ("M999999999999Z", "RC/TEST/AUTRE"))
        self.assertEqual(self.company.name, FICTIF['nom'])
        self.assertIn("Votre NIU « M999999999999Z », déjà écrit dans la société, est gardé", bilan)
        self.assertIn("Votre RC « RC/TEST/AUTRE », déjà écrit dans la société, est gardé", bilan)

    def test_niu_refuse_par_le_controle(self):
        """Le contrôle des numéros de TVA (base_vat) refuse le NIU : le nom,
        le RC et l'e-mail sont posés quand même ; le NIU est posé sans ce
        contrôle (``no_vat_validation``, prévu par base_vat)."""
        Societe = type(self.company)
        ecrire = Societe.write

        def write(enregistrements, vals):
            if 'vat' in vals and not enregistrements.env.context.get('no_vat_validation'):
                raise ValidationError("Numéro de TVA refusé (essai)")
            return ecrire(enregistrements, vals)

        self._fichier(FICTIF)
        with patch.object(Societe, 'write', write):
            bilan = self._mettre_a_niveau()
        self.assertEqual((self.company.name, self.company.vat, self.company.company_registry),
                         (FICTIF['nom'], FICTIF['niu'], FICTIF['rc']))
        self.assertFalse(self.company.email)
        self.assertIn("Odoo refusait ce NIU (Numéro de TVA refusé (essai)) : il est posé sans ce "
                      "contrôle", bilan)

    def test_fichier_partiel(self):
        """Seulement le RC : le reste ne change pas (e-mail compris)."""
        self._fichier({"rc": "RC/TEST/2026/B/0002"})
        nom = self.company.name
        bilan = self._mettre_a_niveau()
        self.assertEqual(self.company.company_registry, "RC/TEST/2026/B/0002")
        self.assertEqual((self.company.name, self.company.email), (nom, "contact@exemple.test"))
        self.assertIn("Société (fichier de la livraison, posé une fois) : RC "
                      "RC/TEST/2026/B/0002 (champ « ID de la société »). Après rechargement",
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
