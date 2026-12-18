# -*- coding: utf-8 -*-
"""Recette de la salle : UNE salle, les 63 tables du plan réel en 7 blocs
(dessin du client du 16/12/2026 : models/plan_salle.py), numérotées 1 à 35
sans 13 (demande du client du 18/12/2026).

- base neuve : les 63 tables sont posées d'emblée, à leur place du dessin,
  et les noms des blocs sont sur l'image de fond de la salle ;
- base qui avait reçu la salle de 12 tables (18.0.1.0.1 ou avant — le cas du
  client) : la mise à niveau donne le plan réel ; les 12 tables d'origine ne
  sont replacées que si elles sont restées telles que le module les avait
  posées (même avec une addition ouverte) ; une table que le client a
  déplacée, redimensionnée, renumérotée, archivée ou supprimée n'est ni
  modifiée ni recréée ; jamais deux tables du même numéro ;
- base qui avait reçu le plan numéroté 1 à 34 (18.0.1.0.2 ou 18.0.1.0.3 —
  le cas du client depuis le 17/12/2026) : chaque table 13 à 34 restée à sa
  place prend le numéro suivant ; même enregistrement, même place, ses
  additions avec ; une table du client n'est jamais touchée ; un numéro
  cible déjà pris n'est jamais donné une seconde fois.
"""
import base64
import json

from odoo.tests import TransactionCase, tagged

from odoo.addons.aite_resto_messager.models import plan_salle
from odoo.addons.aite_resto_messager.models.carte import CHEMIN_FOND, REGISTRE

NUMEROS = list(plan_salle.NUMEROS)
NUMEROS_0103 = list(plan_salle.NUMEROS_0103)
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
        registre.discard('salle_sans_13:%d' % self.caisse.id)
        self.assertIn('salle:%d' % self.caisse.id, registre)
        Parametres.set_param(REGISTRE, json.dumps(sorted(registre)))
        self.assertEqual(len(self.salle.table_ids), 12)

    def _revenir_au_plan_0103(self):
        """La base telle que la laissait le module 18.0.1.0.3 (le cas du
        client) : les 63 tables aux mêmes places, numérotées 1 à 34 — chaque
        table 14 à 35 un numéro plus bas, du plus petit au plus grand (jamais
        deux tables du même numéro) — et le registre sans « salle_sans_13: »."""
        for numero in range(14, 36):
            table = self._table(numero)
            self.assertEqual(self._dessin(table), plan_salle.table_du_plan_0103(numero - 1))
            table.table_number = numero - 1
        Parametres = self.env['ir.config_parameter'].sudo()
        registre = set(json.loads(Parametres.get_param(REGISTRE)))
        registre.discard('salle_sans_13:%d' % self.caisse.id)
        self.assertIn('salle_plan:%d' % self.caisse.id, registre)
        Parametres.set_param(REGISTRE, json.dumps(sorted(registre)))
        self.assertEqual(self._numeros(), NUMEROS_0103)
        for numero in NUMEROS_0103:
            self.assertEqual(self._dessin(self._table(numero)),
                             plan_salle.table_du_plan_0103(numero), "table %d" % numero)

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
        self.assertEqual(NUMEROS, list(range(1, 13)) + list(range(14, 36)) + list(range(100, 112))
                         + list(range(200, 212)) + list(range(300, 305)))
        self.assertNotIn(13, tables.mapped('table_number'), "aucune table 13")
        self.assertFalse(self.Tables.search([('table_number', '=', 13)]), "aucune table 13")
        for table in tables:
            self.assertEqual(self._dessin(table), plan_salle.table_du_plan(table.table_number),
                             "table %d" % table.table_number)
            self.assertTrue(table.active)
            self.assertEqual(table.shape, 'square')
        # Les places de chaque bloc (hypothèse dite au client).
        for numero, places in ((1, 1), (5, 4), (12, 4), (14, 4), (18, 4), (19, 2), (22, 2),
                               (23, 4), (35, 4), (100, 2), (211, 2), (300, 1)):
            self.assertEqual(self._table(numero).seats, places, "table %d" % numero)
        registre = self.env['ir.config_parameter'].sudo().get_param(REGISTRE)
        self.assertIn('salle:%d' % self.caisse.id, registre)
        self.assertIn('salle_plan:%d' % self.caisse.id, registre)
        self.assertIn('salle_sans_13:%d' % self.caisse.id, registre)
        # Hall 1 de haut en bas : 18 17 16 15 14 12 … 5 ; Bridge 19 20 / 22 21 ;
        # Hall 2 de haut en bas : 35 à 23.
        for colonne in ((18, 17, 16, 15, 14, 12, 11, 10, 9, 8, 7, 6, 5), range(35, 22, -1)):
            hauts = [self._table(n).position_v for n in colonne]
            self.assertEqual(hauts, sorted(hauts))
            self.assertEqual(len({self._table(n).position_h for n in colonne}), 1)
        self.assertEqual(self._table(19).position_v, self._table(20).position_v)
        self.assertLess(self._table(19).position_h, self._table(20).position_h)
        self.assertEqual(self._table(22).position_v, self._table(21).position_v)
        self.assertLess(self._table(22).position_h, self._table(21).position_h)
        self.assertLess(self._table(19).position_v, self._table(22).position_v)

    def test_base_neuve_noms_des_blocs_sur_l_image_de_fond(self):
        self.assertEqual(self.salle.floor_background_image, self.fond,
                         "l'image de fond livrée, telle quelle (jamais retaillée)")

    def test_base_neuve_tables_creees_dans_l_ordre_des_numeros(self):
        """Sur un téléphone, Odoo liste les tables par ordre de création :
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
        registre = self.env['ir.config_parameter'].sudo().get_param(REGISTRE)
        self.assertIn('salle_plan:%d' % self.caisse.id, registre)
        self.assertIn('salle_sans_13:%d' % self.caisse.id, registre,
                      "posé directement sans 13 : jamais renuméroté ensuite")
        self.assertFalse(self._table(13), "aucune table 13")
        self.assertNotIn("La salle passe aux numéros", bilan)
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
        for numero in (14, 35, 100, 104, 211, 300, 304):
            self.assertEqual(self._dessin(self._table(numero)), plan_salle.table_du_plan(numero),
                             "table %d" % numero)
        self.assertFalse(self._table(13), "aucune table 13")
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
        for numero in (1, 12, 14, 304):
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

    # ------------------------------------------------------------------
    # Mise à niveau depuis le plan 18.0.1.0.3, numéroté 1 à 34 (le client
    # depuis le 17/12/2026) : plus de table 13
    # ------------------------------------------------------------------

    def test_sans_13_depuis_le_plan_0103_avec_des_additions(self):
        """Demande du client du 18/12/2026 : « après 12 c'est 14 jusqu'à
        35 ». Chaque table 13 à 34 prend le numéro suivant : même
        enregistrement, même place, ses additions — ouverte, de groupe ou
        payée — restent dessus."""
        self._revenir_au_plan_0103()
        anciennes = {numero: self._table(numero) for numero in NUMEROS_0103}
        dessins = {numero: self._dessin(table) for numero, table in anciennes.items()}
        vingt, trente_quatre = anciennes[20], anciennes[34]
        ouverte = self._ouvrir_une_addition(vingt)
        payee = self._ouvrir_une_addition(trente_quatre)
        payee.write({'state': 'paid'})
        groupe = self.env['pos.order']
        if 'aite_table_groupe_id' in groupe._fields:
            groupe = self._ouvrir_une_addition(self.Tables.browse())
            groupe.write({'aite_table_groupe_id': vingt.id, 'floating_order_name': "20B"})
        # Une part née de « Diviser l'addition » : sans table, sans lien.
        part = self._ouvrir_une_addition(self.Tables.browse())
        part.write({'floating_order_name': "20C"})
        # Les places et la forme changées par le client ne protègent pas une
        # table : seuls son numéro change, rien d'autre n'est touché.
        anciennes[13].write({'seats': 6, 'shape': 'round'})
        dessins[13] = self._dessin(anciennes[13])

        bilan = self._mettre_a_niveau()

        self.assertEqual(self._numeros(), NUMEROS, "1 à 12, 14 à 35… : aucun numéro en double")
        self.assertFalse(self._table(13), "plus de table 13")
        for ancien, table in anciennes.items():
            nouveau = ancien + 1 if 13 <= ancien <= 34 else ancien
            self.assertEqual(table.table_number, nouveau, "même enregistrement : %d" % ancien)
            self.assertEqual(self._dessin(table), dessins[ancien], "même place : %d" % ancien)
            if ancien != 13:
                self.assertEqual(self._dessin(table), plan_salle.table_du_plan(nouveau))
            self.assertEqual(table.floor_id, self.salle)
            self.assertTrue(table.active)
        self.assertEqual(self._table(21), vingt)
        self.assertEqual(self._table(35), trente_quatre)
        self.assertEqual(ouverte.table_id, vingt, "l'addition ouverte reste sur sa table")
        self.assertEqual(ouverte.state, 'draft')
        self.assertEqual(ouverte.table_id.table_number, 21)
        self.assertEqual(payee.table_id, trente_quatre)
        self.assertEqual(payee.state, 'paid')
        self.assertEqual(payee.table_id.table_number, 35)
        self.assertEqual(self.salle.floor_background_image, self.fond, "l'image ne change pas")
        self.assertIn("La salle passe aux numéros 1 à 35 sans 13 (après 12, c'est 14). "
                      "22 tables renumérotées, à la même place (13 → 14, 14 → 15", bilan)
        self.assertIn("34 → 35) ; les additions, ouvertes ou payées, restent sur leur table.",
                      bilan)
        self.assertIn("Table 21 : une addition y est ouverte, elle continue sous le nouveau "
                      "numéro.", bilan)
        self.assertEqual((anciennes[13].table_number, anciennes[13].seats), (14, 6))
        if groupe:
            self.assertEqual(groupe.aite_table_groupe_id, vingt)
            self.assertEqual(groupe.floating_order_name, "20B")
            self.assertIn("Le groupe ouvert 20B (désormais à la table 21) : il garde son nom "
                          "jusqu'à l'encaissement, et ses bons portent encore ce nom.", bilan)
        self.assertEqual(part.floating_order_name, "20C")
        self.assertIn("L'addition ouverte sans table 20C : son nom commence par un numéro qui a "
                      "changé, il ne change pas — vérifiez avec la salle à quelle table elle "
                      "est.", bilan)
        self.assertEqual(bilan.count("en double"), 1, "une seule fois")
        self.assertNotIn("pas encore entièrement", bilan)
        self.assertNotIn("Aucune table ne porte", bilan)
        self.assertIn("Rechargez la caisse sur chaque tablette", bilan)
        self.assertIn("salle : 63 tables.", bilan)
        self.assertNotIn("Créés cette fois", bilan)
        self.assertNotIn("modifiée par vous", bilan)
        self.assertNotIn("garde son numéro", bilan)
        self.assertIn('salle_sans_13:%d' % self.caisse.id,
                      self.env['ir.config_parameter'].sudo().get_param(REGISTRE))
        # Rejouée : plus rien ne change, aucune table 13 recréée.
        avant = self._photo()
        bilan = self._mettre_a_niveau()
        self.assertEqual(self._photo(), avant)
        self.assertNotIn("La salle passe", bilan)
        self.assertNotIn("Rechargez", bilan)
        self.assertFalse(self._table(13))

    def test_sans_13_table_du_client_jamais_touchee(self):
        """La table 13 déplacée par le client et la table 27 archivée gardent
        leur numéro ; la 34 supprimée ne revient pas. Les tables 28 à 33
        passent à 29 à 34 ; la 26 ne peut pas prendre 27 (porté par la table
        archivée), ni donc la 25 prendre 26… jusqu'à la 14 : elles attendent,
        le bilan dit quel numéro libérer. Jamais deux tables du même numéro.
        Le client libère le 27 : la pose suivante finit le travail."""
        self._revenir_au_plan_0103()
        treize = self._table(13)
        treize.write({'position_h': 432, 'position_v': 321})
        archivee = self._table(27)
        archivee.active = False
        self._table(34).unlink()
        temoins = treize | archivee
        avant = self._photo(temoins)
        cle = 'salle_sans_13:%d' % self.caisse.id
        Parametres = self.env['ir.config_parameter'].sudo()

        bilan = self._mettre_a_niveau()

        self.assertEqual(self._photo(temoins), avant, "les tables du client ne bougent pas")
        numeros = self._numeros()
        self.assertEqual(len(numeros), len(set(numeros)), "jamais deux tables du même numéro")
        self.assertEqual(numeros, sorted(set(range(1, 28)) | set(range(29, 35))
                                         | set(range(100, 112)) | set(range(200, 212))
                                         | set(range(300, 305))))
        self.assertFalse(self._table(35), "la 34 supprimée ne revient pas")
        for nouveau in range(29, 35):
            self.assertEqual(self._dessin(self._table(nouveau)), plan_salle.table_du_plan(nouveau))
        for numero in range(14, 27):
            self.assertEqual(self._dessin(self._table(numero)),
                             plan_salle.table_du_plan_0103(numero), "table %d laissée" % numero)
        self.assertNotIn("La salle passe aux numéros", bilan)
        self.assertIn("La salle n'est pas encore entièrement numérotée sans 13 : il reste une "
                      "table 13.", bilan)
        self.assertIn("6 tables renumérotées, à la même place (28 → 29, 29 → 30, 30 → 31, "
                      "31 → 32, 32 → 33, 33 → 34)", bilan)
        self.assertIn("Tables 13, 27 : modifiées par vous (déplacée, redimensionnée, archivée, "
                      "rangée dans une autre salle ou numéro porté par deux tables), elles "
                      "gardent leur numéro", bilan)
        self.assertIn("Tables 14 à 26 : elles gardent leur numéro pour l'instant, car le numéro "
                      "suivant est encore porté par une autre table (la 26 ne peut pas devenir "
                      "27, ni donc la 25 devenir 26, et ainsi de suite). Pour finir, donnez un "
                      "autre numéro à la table 27 (archivée)", bilan)
        self.assertIn("Aucune table ne porte les numéros 27, 28, 35 pour l'instant.", bilan)
        self.assertEqual(bilan.count("en double"), 1, "une seule fois")
        self.assertNotIn(cle, Parametres.get_param(REGISTRE), "pas finie : la pose reprendra")

        # Rejouée sans rien changer : rien ne bouge, le bilan redit quoi faire.
        avant = self._photo()
        bilan = self._mettre_a_niveau()
        self.assertEqual(self._photo(), avant)
        self.assertIn("Tables 14 à 26 : elles gardent leur numéro pour l'instant", bilan)
        self.assertNotIn("renumérotées, à la même place", bilan)
        self.assertNotIn("Rechargez", bilan)

        # Le client libère le 27 (sa table archivée devient 99) : la pose
        # suivante renumérote les 14 à 26, sans doublon ; la 13 du client reste.
        archivee.table_number = 99
        bilan = self._mettre_a_niveau()
        numeros = self._numeros()
        self.assertEqual(len(numeros), len(set(numeros)))
        self.assertEqual(numeros, sorted(set(range(1, 14)) | set(range(15, 28))
                                         | set(range(29, 35)) | {99} | set(range(100, 112))
                                         | set(range(200, 212)) | set(range(300, 305))))
        for nouveau in range(15, 28):
            self.assertEqual(self._dessin(self._table(nouveau)), plan_salle.table_du_plan(nouveau))
        self.assertEqual(treize.table_number, 13)
        self.assertIn("13 tables renumérotées, à la même place (14 → 15, ", bilan)
        self.assertIn("La salle n'est pas encore entièrement numérotée sans 13 : il reste une "
                      "table 13.", bilan)
        self.assertIn("Table 13 : modifiée par vous", bilan)
        self.assertIn("Aucune table ne porte les numéros 14, 28, 35 pour l'instant.", bilan)
        self.assertNotIn("pour l'instant, car", bilan)
        self.assertIn(cle, Parametres.get_param(REGISTRE), "plus rien en attente")
        avant = self._photo()
        bilan = self._mettre_a_niveau()
        self.assertEqual(self._photo(), avant)
        self.assertNotIn("numérotée sans 13", bilan)

    def test_sans_13_numero_cible_deja_pris(self):
        """Le client a créé une table 35 sur sa terrasse : la 34 garde son
        numéro (pas de seconde table 35), et donc les 13 à 33 aussi ; le
        bilan ne dit pas « sans 13 ». Le client renumérote sa table : la pose
        suivante passe la salle sans 13."""
        self._revenir_au_plan_0103()
        terrasse = self.env['restaurant.floor'].create(
            {'name': "Terrasse", 'pos_config_ids': [(4, self.caisse.id)]})
        dehors = self.Tables.create({'table_number': 35, 'floor_id': terrasse.id, 'seats': 6,
                                     'position_h': 40, 'position_v': 40})
        avant = self._photo()

        bilan = self._mettre_a_niveau()

        self.assertEqual(self._photo(), avant, "aucune table renumérotée, aucune créée")
        self.assertEqual(self.Tables.search([('table_number', '=', 35)]), dehors)
        self.assertNotIn("La salle passe aux numéros", bilan)
        self.assertIn("La salle n'est pas encore entièrement numérotée sans 13 : il reste une "
                      "table 13.", bilan)
        self.assertIn("Tables 13 à 34 : elles gardent leur numéro pour l'instant, car le "
                      "numéro suivant est encore porté par une autre table (la 34 ne peut pas "
                      "devenir 35, ni donc la 33 devenir 34, et ainsi de suite). Pour finir, "
                      "donnez un autre numéro à la table 35 (salle Terrasse)", bilan)
        self.assertNotIn("renumérotées, à la même place", bilan)
        self.assertNotIn("modifiée par vous", bilan)
        self.assertNotIn("Rechargez", bilan)
        self.assertEqual(bilan.count("en double"), 1, "une seule fois")
        self.assertNotIn('salle_sans_13:%d' % self.caisse.id,
                         self.env['ir.config_parameter'].sudo().get_param(REGISTRE))

        dehors.table_number = 40
        bilan = self._mettre_a_niveau()
        self.assertIn("La salle passe aux numéros 1 à 35 sans 13 (après 12, c'est 14). "
                      "22 tables renumérotées", bilan)
        self.assertEqual(sorted(self.salle.table_ids.mapped('table_number')), NUMEROS)
        self.assertEqual(dehors.table_number, 40)
        self.assertIn('salle_sans_13:%d' % self.caisse.id,
                      self.env['ir.config_parameter'].sudo().get_param(REGISTRE))

    def test_sans_13_salle_ajoutee_par_le_client(self):
        """Une salle « Bar » ajoutée par le client passe devant « Salle » :
        la renumérotation se fait quand même dans la salle du module (ses
        tables au plan 18.0.1.0.3 la désignent) ; la salle du client n'est
        pas touchée."""
        self._revenir_au_plan_0103()
        bar = self.env['restaurant.floor'].create(
            {'name': "Bar", 'pos_config_ids': [(4, self.caisse.id)]})
        tabouret = self.Tables.create({'table_number': 90, 'floor_id': bar.id})
        self.caisse.invalidate_recordset(['floor_ids'])
        self.assertEqual(self.caisse.floor_ids[:1], bar)

        bilan = self._mettre_a_niveau()

        self.assertEqual(sorted(self.salle.table_ids.mapped('table_number')), NUMEROS)
        self.assertEqual(bar.table_ids, tabouret)
        self.assertEqual(tabouret.table_number, 90)
        self.assertIn("22 tables renumérotées", bilan)
