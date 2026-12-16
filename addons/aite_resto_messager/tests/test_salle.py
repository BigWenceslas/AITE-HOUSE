# -*- coding: utf-8 -*-
"""Recette de la salle : UNE salle, les 63 tables du plan réel en 7 blocs
(dessin du client du 16/12/2026 : models/plan_salle.py).

- base neuve : les 63 tables sont posées d'emblée, à leur place du dessin,
  et les noms des blocs sont sur l'image de fond de la salle ;
- base qui avait reçu la salle de 12 tables (18.0.1.0.1 ou avant — le cas du
  client) : la mise à niveau donne le plan réel ; les 12 tables d'origine ne
  sont replacées que si elles sont restées telles que le module les avait
  posées (même avec une addition ouverte) ; une table que le client a
  déplacée, redimensionnée, renumérotée, archivée ou supprimée n'est ni
  modifiée ni recréée ; jamais deux tables du même numéro.
"""
import base64
import json

from odoo.tests import TransactionCase, tagged

from odoo.addons.aite_resto_messager.models import plan_salle
from odoo.addons.aite_resto_messager.models.carte import CHEMIN_FOND, REGISTRE

NUMEROS = list(plan_salle.NUMEROS)
BLOCS = "Comptoir, Hall 1, Bridge, Hall 2, VIP 2, VIP 1, À emporter"


@tagged('post_install', '-at_install', 'aite_resto_messager')
class TestSalle(TransactionCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.caisse = cls.env['pos.config'].search(
            [('aite_mode_restaurant', '=', True), ('company_id', '=', cls.env.company.id)],
            order='id', limit=1)
        cls.salle = cls.caisse.floor_ids[:1]
        cls.Tables = cls.env['restaurant.table'].with_context(active_test=False)
        cls.Carte = cls.env['aite.resto.messager.carte']
        with open(CHEMIN_FOND, 'rb') as fichier:
            cls.fond = base64.b64encode(fichier.read())

    # ------------------------------------------------------------------
    # Outils
    # ------------------------------------------------------------------

    def _table(self, numero):
        return self.Tables.search(
            [('floor_id', '=', self.salle.id), ('table_number', '=', numero)])

    def _dessin(self, table):
        return {champ: table[champ] for champ in plan_salle.CHAMPS_DESSIN}

    def _revenir_a_12_tables(self):
        """La base telle que la laissait le module 18.0.1.0.1 : 12 tables au
        dessin d'origine, pas d'image de fond, et la seule clé « salle: »
        dans le registre."""
        self.Tables.search([('floor_id', '=', self.salle.id),
                            ('table_number', 'not in', list(range(1, 13)))]).unlink()
        for numero in range(1, plan_salle.NB_TABLES_ORIGINE + 1):
            table = self._table(numero)
            if table:
                table.write(plan_salle.table_d_origine(numero))
            else:
                self.Tables.create(dict(plan_salle.table_d_origine(numero),
                                        table_number=numero, floor_id=self.salle.id))
        self.salle.floor_background_image = False
        Parametres = self.env['ir.config_parameter'].sudo()
        registre = set(json.loads(Parametres.get_param(REGISTRE)))
        registre.discard('salle_plan:%d' % self.caisse.id)
        self.assertIn('salle:%d' % self.caisse.id, registre)
        Parametres.set_param(REGISTRE, json.dumps(sorted(registre)))
        self.assertEqual(len(self.salle.table_ids), 12)

    def _mettre_a_niveau(self):
        """Ce que fait la mise à niveau du module (data/carte_data.xml)."""
        return "\n".join(self.Carte._poser_partout())

    def _ouvrir_une_addition(self, table):
        """Une addition ouverte (brouillon) sur ``table``, comme en plein
        service."""
        session = self.env['pos.session'].sudo().search(
            [('config_id', '=', self.caisse.id), ('state', '!=', 'closed')], limit=1)
        if not session:
            session = self.env['pos.session'].sudo().create(
                {'config_id': self.caisse.id, 'user_id': self.env.uid})
        return self.env['pos.order'].sudo().create({
            'session_id': session.id, 'company_id': self.caisse.company_id.id,
            'pricelist_id': self.caisse.pricelist_id.id, 'table_id': table.id,
            'amount_tax': 0, 'amount_total': 0, 'amount_paid': 0, 'amount_return': 0,
        })

    def _numeros(self):
        return sorted(self.Tables.search(
            [('floor_id', 'in', self.caisse.with_context(active_test=False).floor_ids.ids)]
        ).mapped('table_number'))

    def _photo(self, tables=None):
        tables = self.Tables.search([('floor_id', 'in', self.caisse.with_context(
            active_test=False).floor_ids.ids)]) if tables is None else tables
        return {t.id: (self._dessin(t), t.table_number, t.active, t.floor_id.id) for t in tables}

    # ------------------------------------------------------------------
    # Base neuve
    # ------------------------------------------------------------------

    def test_base_neuve_une_salle_de_63_tables_en_7_blocs(self):
        self.assertEqual(len(self.caisse.floor_ids), 1, "une seule salle")
        self.assertEqual(self.salle.name, "Salle")
        tables = self.salle.table_ids
        self.assertEqual(sorted(tables.mapped('table_number')), NUMEROS)
        self.assertEqual(len(tables), 63)
        self.assertEqual(NUMEROS, list(range(1, 35)) + list(range(100, 112))
                         + list(range(200, 212)) + list(range(300, 305)))
        for table in tables:
            self.assertEqual(self._dessin(table), plan_salle.table_du_plan(table.table_number),
                             "table %d" % table.table_number)
            self.assertTrue(table.active)
            self.assertEqual(table.shape, 'square')
        # Les places de chaque bloc (hypothèse dite au client).
        for numero, places in ((1, 1), (5, 4), (17, 4), (18, 2), (34, 4), (100, 2), (211, 2),
                               (300, 1)):
            self.assertEqual(self._table(numero).seats, places, "table %d" % numero)
        registre = self.env['ir.config_parameter'].sudo().get_param(REGISTRE)
        self.assertIn('salle:%d' % self.caisse.id, registre)
        self.assertIn('salle_plan:%d' % self.caisse.id, registre)

    def test_base_neuve_noms_des_blocs_sur_l_image_de_fond(self):
        self.assertEqual(self.salle.floor_background_image, self.fond,
                         "l'image de fond livrée, telle quelle (jamais retaillée)")

    def test_base_neuve_tables_creees_dans_l_ordre_des_numeros(self):
        """Sur un petit écran, Odoo liste les tables par ordre de création :
        l'ordre de création est l'ordre des numéros (la table 1 est celle
        qu'Odoo pose d'office avec la salle)."""
        tables = self.salle.table_ids.sorted('id')
        self.assertEqual(tables.mapped('table_number'), NUMEROS)

    def test_rejouer_ne_touche_plus_a_la_salle(self):
        """Une fois le plan reçu, la salle est au client."""
        self._table(304).unlink()
        self._table(105).write({'position_h': 555, 'width': 200})
        self._table(7).active = False
        self._table(3).write(plan_salle.table_d_origine(3))   # remise à l'ancien dessin
        self.salle.floor_background_image = False             # image retirée par le client
        avant = self._photo()
        bilan = self._mettre_a_niveau()
        self.assertEqual(self._photo(), avant)
        self.assertFalse(self._table(304), "une table supprimée ne revient pas")
        self.assertFalse(self._table(7).active)
        self.assertFalse(self.salle.floor_background_image, "une image retirée ne revient pas")
        self.assertNotIn("La salle passe au plan", bilan)
        self.assertNotIn("Créés cette fois", bilan)
        self.assertIn("salle : 61 tables.", bilan)

    # ------------------------------------------------------------------
    # Mise à niveau depuis la salle de 12 tables (le cas du client)
    # ------------------------------------------------------------------

    def test_mise_a_niveau_depuis_12_tables_intactes(self):
        self._revenir_a_12_tables()
        anciennes = {numero: self._table(numero).id for numero in range(1, 13)}

        bilan = self._mettre_a_niveau()

        self.assertEqual(self._numeros(), NUMEROS, "63 tables, aucun numéro en double")
        for numero in NUMEROS:
            self.assertEqual(self._dessin(self._table(numero)), plan_salle.table_du_plan(numero),
                             "table %d" % numero)
        for numero, ancienne in anciennes.items():
            self.assertEqual(self._table(numero).id, ancienne,
                             "la table %d est replacée, pas recréée" % numero)
        self.assertEqual(self.salle.floor_background_image, self.fond)
        self.assertIn("La salle passe au plan du restaurant (63 tables en 7 blocs : %s) : "
                      "12 tables d'origine replacées dans le plan." % BLOCS, bilan)
        self.assertIn("Créés cette fois : 51 tables.", bilan)
        self.assertIn("salle : 63 tables.", bilan)
        self.assertIn("Rechargez la caisse sur chaque tablette", bilan)
        self.assertNotIn("créées ou modifiées par vous", bilan)
        self.assertIn('salle_plan:%d' % self.caisse.id,
                      self.env['ir.config_parameter'].sudo().get_param(REGISTRE))
        # Rejouée, la mise à niveau ne fait plus rien.
        avant = self._photo()
        bilan = self._mettre_a_niveau()
        self.assertEqual(self._photo(), avant)
        self.assertNotIn("La salle passe", bilan)
        self.assertNotIn("Créés cette fois", bilan)

    def test_mise_a_niveau_depuis_12_tables_modifiees_par_le_client(self):
        self._revenir_a_12_tables()
        deplacee = self._table(3)
        deplacee.write({'position_h': 432, 'position_v': 321})
        agrandie = self._table(9)
        agrandie.write({'width': 240, 'seats': 10})
        ronde = self._table(1)
        ronde.shape = 'round'
        archivee = self._table(7)
        archivee.active = False
        renumerotee = self._table(5)
        renumerotee.table_number = 105
        self._table(11).unlink()
        self._table(12).unlink()
        terrasse = self.env['restaurant.floor'].create(
            {'name': "Terrasse", 'pos_config_ids': [(4, self.caisse.id)]})
        dehors = self.Tables.create({'table_number': 20, 'floor_id': terrasse.id, 'seats': 6,
                                     'position_h': 40, 'position_v': 40})
        hors_plan = self.Tables.create({'table_number': 50, 'floor_id': self.salle.id,
                                        'position_h': 900, 'position_v': 700})
        temoins = deplacee | agrandie | ronde | archivee | renumerotee | dehors | hors_plan
        avant = self._photo(temoins)

        bilan = self._mettre_a_niveau()

        self.assertEqual(self._photo(temoins), avant,
                         "aucune table modifiée par le client n'est touchée")
        numeros = self._numeros()
        self.assertEqual(len(numeros), len(set(numeros)), "jamais deux tables du même numéro")
        # 5, 11 et 12 ne reviennent pas ; 105 et 20 ne sont pas créées en double ;
        # la table 50 du client, hors du plan, reste.
        self.assertEqual(numeros, sorted([n for n in NUMEROS if n not in (5, 11, 12)] + [50]))
        self.assertEqual(self._table(105), renumerotee)
        self.assertFalse(self._table(20), "la table 20 est celle de la terrasse")
        # Les tables restées intactes sont replacées.
        for numero in (2, 4, 6, 8, 10):
            self.assertEqual(self._dessin(self._table(numero)), plan_salle.table_du_plan(numero),
                             "table %d" % numero)
        # Les nouvelles sont à leur place.
        for numero in (13, 34, 100, 104, 211, 300, 304):
            self.assertEqual(self._dessin(self._table(numero)), plan_salle.table_du_plan(numero),
                             "table %d" % numero)
        self.assertIn("5 tables d'origine replacées dans le plan.", bilan)
        self.assertIn("Tables 1, 3, 7, 9, 20, 105 : créées ou modifiées par vous, elles sont "
                      "restées telles quelles", bilan)
        self.assertIn("Tables 5, 11, 12 : vous les aviez supprimées ou renumérotées, elles ne "
                      "sont pas recréées.", bilan)
        # 63 − (12 d'origine) − (20 et 105, déjà portées) = 49.
        self.assertIn("Créés cette fois : 49 tables.", bilan)
        # Rejouée : rien ne change.
        avant = self._photo()
        self._mettre_a_niveau()
        self.assertEqual(self._photo(), avant)

    def test_table_avec_une_addition_ouverte_replacee_quand_meme(self):
        """Décision du 16/12/2026 : place, taille, forme et places ne sont
        que des champs de dessin ; une table d'origine intacte est replacée
        tout de suite, l'addition reste dessus."""
        self._revenir_a_12_tables()
        en_service = self._table(6)             # ronde, 2 places, 110 × 110 à l'origine
        addition = self._ouvrir_une_addition(en_service)
        modifiee = self._table(4)
        modifiee.write({'position_h': 700})
        addition_du_client = self._ouvrir_une_addition(modifiee)

        bilan = self._mettre_a_niveau()

        self.assertEqual(self._dessin(en_service), plan_salle.table_du_plan(6),
                         "place ET taille du plan, tout de suite")
        self.assertEqual(self._dessin(modifiee), dict(plan_salle.table_d_origine(4), position_h=700),
                         "une table du client en service : rien du tout")
        self.assertEqual(addition.table_id, en_service, "l'addition reste sur sa table")
        self.assertEqual(addition.state, 'draft')
        self.assertEqual(addition_du_client.table_id, modifiee)
        self.assertEqual(self._numeros(), NUMEROS)
        self.assertIn("Table 6 : une addition y est ouverte ; elle est replacée quand même, "
                      "l'addition reste dessus.", bilan)
        self.assertIn("11 tables d'origine replacées dans le plan.", bilan)
        self.assertIn("Table 4 : créée ou modifiée par vous, elle est restée telle quelle", bilan)
        # Rejouée, addition toujours ouverte : plus rien.
        avant = self._photo()
        bilan = self._mettre_a_niveau()
        self.assertEqual(self._photo(), avant)
        self.assertNotIn("Table 6", bilan)

    def test_image_de_fond_du_client_jamais_remplacee(self):
        self._revenir_a_12_tables()
        # Un PNG d'un pixel, mis par le client.
        du_client = (b"iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNkYAAAAAYAAjCB0C8"
                     b"AAAAASUVORK5CYII=")
        self.salle.floor_background_image = du_client
        du_client = self.salle.floor_background_image
        self.assertTrue(du_client)
        self.assertNotEqual(du_client, self.fond)
        bilan = self._mettre_a_niveau()
        self.assertEqual(self.salle.floor_background_image, du_client)
        self.assertEqual(self._numeros(), NUMEROS)
        self.assertIn("La salle a déjà une image de fond : elle est gardée ; les noms des blocs "
                      "(Hall 1, VIP 1…) n'y sont pas écrits.", bilan)

    def test_salle_ajoutee_par_le_client_qui_passe_devant(self):
        """Le client a ajouté une salle « Bar » : Odoo range les salles par
        nom, elle passe devant « Salle ». Les tables du plan vont quand même
        dans la salle qui porte les 12 tables du module, et celles-ci sont
        replacées ; la salle du client ne reçoit rien, pas même l'image."""
        self._revenir_a_12_tables()
        bar = self.env['restaurant.floor'].create(
            {'name': "Bar", 'pos_config_ids': [(4, self.caisse.id)]})
        tabouret = self.Tables.create({'table_number': 90, 'floor_id': bar.id})
        self.caisse.invalidate_recordset(['floor_ids'])
        self.assertEqual(self.caisse.floor_ids[:1], bar, "la salle du client passe devant")

        bilan = self._mettre_a_niveau()

        self.assertEqual(bar.table_ids, tabouret, "rien n'est posé dans la salle du client")
        self.assertFalse(bar.floor_background_image)
        self.assertEqual(self.salle.floor_background_image, self.fond)
        self.assertEqual(sorted(self.salle.table_ids.mapped('table_number')), NUMEROS)
        for numero in (1, 12, 13, 304):
            self.assertEqual(self._dessin(self._table(numero)), plan_salle.table_du_plan(numero),
                             "table %d" % numero)
        self.assertIn("salle : 63 tables.", bilan)
        self.assertIn("12 tables d'origine replacées dans le plan.", bilan)
        self.assertNotIn("créées ou modifiées par vous", bilan)
        # Rejouée : la salle du module est toujours reconnue, rien ne change.
        avant = self._photo()
        bilan = self._mettre_a_niveau()
        self.assertEqual(self._photo(), avant)
        self.assertIn("salle : 63 tables.", bilan)

    def test_caisse_sans_salle(self):
        """La salle a été retirée de la caisse avant le passage : une salle
        « Salle » est posée avec le plan réel (sans les tables 1 à 12, déjà
        reçues et retirées par le client)."""
        self._revenir_a_12_tables()
        self.caisse.floor_ids = [(5, 0, 0)]
        self._mettre_a_niveau()
        salle = self.caisse.floor_ids
        self.assertEqual(len(salle), 1)
        self.assertEqual(salle.name, "Salle")
        self.assertEqual(sorted(salle.table_ids.mapped('table_number')),
                         [n for n in NUMEROS if n > 12])
        self.assertEqual(salle.floor_background_image, self.fond)
