# -*- coding: utf-8 -*-
"""Recette des salles : « Salle », les 57 tables du plan réel en 6 blocs
(dessin du client du 16/12/2026, halls espacés le 18/12/2026, VIP de ses
dessins du 19/12/2026 : models/plan_salle.py), numérotées 1 à 35 sans 13
(demande du client du 18/12/2026), puis « À emporter », 40 tables 300 à 339
(demande du client du 18/12/2026).

- base neuve : les deux salles sont posées d'emblée, chaque table à sa place
  du dessin, et les noms des blocs sont sur l'image de fond de la salle
  « Salle » ;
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
  cible déjà pris n'est jamais donné une seconde fois ;
- base qui avait les tables 300 à 304 dans la salle « Salle » (18.0.1.0.2 à
  18.0.1.0.4) : la salle « À emporter » est créée, les tables 300 à 304
  restées à leur place y passent (même enregistrement, additions et groupes
  avec), 305 à 339 sont créées ; une table du client n'est jamais touchée,
  un numéro déjà porté n'est jamais créé une seconde fois, une salle « À
  emporter » du client n'est jamais doublée ; rejouée, la pose ne fait rien ;
- base qui avait la salle de 58 tables et la salle « À emporter » de 30
  (18.0.1.0.5) : chaque table restée à sa place prend sa place du nouveau
  dessin (même enregistrement), la table 211 est archivée (jusqu'en
  18.0.1.0.8 : 107 à 111 et 206 à 211), 330 à 339 créées ; rien ne
  bouge caisse ouverte, ni tant qu'une table à retirer est servie ; une table
  du client n'est jamais touchée ;
- base qui avait la salle de 47 tables (18.0.1.0.6 à 18.0.1.0.8, le cas du
  client, restaurant ouvert depuis le 19/12/2026) : chaque table des VIP
  restée à sa place prend sa place des dessins du 19/12/2026 (même
  enregistrement, ses additions avec), les tables 107 à 111 et 206 à 210
  reviennent (la table archivée de ce numéro est réactivée, sinon créée) ;
  rien ne bouge caisse ouverte ; aucune table n'est archivée (la 211 le
  reste) ; l'image des noms livrée est remplacée (« VIP 1 » monté) ; une
  table ou une image du client n'est jamais touchée.
"""
import base64
import hashlib
import io
import json
from unittest.mock import patch

from PIL import Image

from odoo.tests import TransactionCase, tagged

from odoo.addons.aite_resto_messager.models import plan_salle
from odoo.addons.aite_pos_restaurant.models.restaurant_table import TOLERANCE_PORTRAIT
from odoo.addons.aite_resto_messager.models.carte import CHEMIN_FOND, CHEMIN_FOND_PORTRAIT, REGISTRE

NUMEROS = list(plan_salle.NUMEROS)
NUMEROS_0103 = list(plan_salle.NUMEROS_0103)
NUMEROS_0105 = list(plan_salle.NUMEROS_0105)
NUMEROS_0106 = list(plan_salle.NUMEROS_0106)
RETIRES = list(plan_salle.NUMEROS_RETIRES)
REPRIS = list(plan_salle.NUMEROS_REPRIS)
EMPORTER = list(plan_salle.NUMEROS_EMPORTER)
EMPORTER_0105 = list(plan_salle.NUMEROS_EMPORTER_0105)
# Tous les numéros de la caisse : les deux salles.
TOUS = sorted(NUMEROS + EMPORTER)
BLOCS = "Comptoir, Hall 1, Bridge, Hall 2, VIP 2, VIP 1"
SALLES = "salle « Salle » : 57 tables ; salle « À emporter » : 40 tables."
# Les deux salles quand le nouveau dessin de la salle « Salle » attend (caisse
# ouverte) : les 58 tables de 18.0.1.0.5 y sont encore.
SALLES_EN_ATTENTE = "salle « Salle » : 58 tables ; salle « À emporter » : 40 tables."
# Une image d'un pixel, qui joue l'image portrait de la première version de
# 18.0.1.0.6 (non livrée).
FOND_PORTRAIT_0105 = (b"iVBORw0KGgoAAAANSUhEUgAAAAIAAAABCAYAAAD0In+KAAAAEUlEQVR4nGPkEpH7z8DAwAAABp0B"
                      b"PTRxJesAAAAASUVORK5CYII=")
EMPREINTE_PORTRAIT_0105 = hashlib.sha256(base64.b64decode(FOND_PORTRAIT_0105)).hexdigest()
# Une image d'un pixel, qui joue l'image livrée jusqu'en 18.0.1.0.4 (son
# empreinte est mise à la place de la vraie le temps du test).
FOND_0104 = (b"iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNkYAAAAAYAAjCB0C8"
             b"AAAAASUVORK5CYII=")
EMPREINTE_0104 = hashlib.sha256(base64.b64decode(FOND_0104)).hexdigest()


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

    @property
    def emporter(self):
        """La salle « À emporter » du module (relue : un test peut la retirer
        puis la faire reposer)."""
        return self.Carte._salle_emporter(self.caisse)

    def _table_emporter(self, numero):
        return self.Tables.search(
            [('floor_id', '=', self.emporter.id), ('table_number', '=', numero)])

    def _registre(self):
        return set(json.loads(self.env['ir.config_parameter'].sudo().get_param(REGISTRE)))

    def _ecrire_registre(self, registre):
        self.env['ir.config_parameter'].sudo().set_param(REGISTRE, json.dumps(sorted(registre)))

    def _retirer_la_salle_emporter(self):
        """Comme avant 18.0.1.0.5 : pas de salle « À emporter », ni ses clés
        dans le registre. Les tables 300 à 304 sont rendues à la salle
        « Salle », à leur place de 18.0.1.0.4 (mêmes enregistrements) ; les
        autres sont supprimées, avec la salle."""
        for numero in plan_salle.NUMEROS_EMPORTER_0104:
            self._table_emporter(numero).write(
                dict(plan_salle.table_emporter_0104(numero), floor_id=self.salle.id))
        self.emporter.table_ids.unlink()
        self.emporter.unlink()
        self.caisse.invalidate_recordset(['floor_ids'])
        self._ecrire_registre({cle for cle in self._registre()
                               if not cle.startswith(('salle_emporter', 'table_emporter:'))})

    def _revenir_au_plan_0105(self, emporter=True, portrait=None):
        """La base telle que la laissait le module 18.0.1.0.5 (le cas du
        client) : la salle « Salle » de 58 tables (VIP de 12 tables en 3
        rangées de 4, halls sans espace) et, avec ``emporter``, la salle « À
        emporter » de 30 tables (300 à 329, 5 rangées de 6) ; mêmes
        enregistrements pour les tables qui restent ; le registre sans
        « salle_plan_0106: » ni « salle_plan_0109: » (ni « salle_emporter_40: »).
        ``portrait`` :
        None, les places portrait de la base neuve restent (elles ne valent
        plus rien pour les tables déplacées) ; 'aucun', aucun dessin portrait
        (18.0.1.0.5) ; 'fusion', le dessin portrait de la première version de
        18.0.1.0.6 (non livrée), son image jouée par FOND_PORTRAIT_0105."""
        for numero in NUMEROS:
            self._table(numero).write(plan_salle.table_du_plan_0105(numero))
        for numero in RETIRES:
            self.Tables.create(dict(plan_salle.table_du_plan_0105(numero), table_number=numero,
                                    floor_id=self.salle.id))
        cles = {'salle_plan_0106:%d' % self.caisse.id, 'salle_plan_0109:%d' % self.caisse.id}
        if emporter:
            for numero in EMPORTER:
                if numero in EMPORTER_0105:
                    self._table_emporter(numero).write(plan_salle.table_emporter_0105(numero))
                else:
                    self._table_emporter(numero).unlink()
            cles |= {'salle_emporter_40:%d' % self.caisse.id} | {
                'table_emporter:%d:%d' % (self.caisse.id, numero)
                for numero in EMPORTER if numero not in EMPORTER_0105}
        self._ecrire_registre(self._registre() - cles)
        if portrait:
            self._effacer_portrait()
        if portrait == 'fusion':
            for table in self.salle.table_ids:
                table.aite_poser_portrait(*plan_salle.PORTRAIT_0105[table.table_number])
            for table in self.emporter.table_ids:
                table.aite_poser_portrait(*plan_salle.PORTRAIT_EMPORTER_0105[table.table_number])
            (self.salle | self.emporter).write({'aite_portrait_largeur': 600,
                                                'aite_portrait_hauteur': 800})
            self.salle.aite_portrait_fond = FOND_PORTRAIT_0105
            self._ecrire_registre(self._registre() | {
                'salle_portrait:%d' % salle.id for salle in self.salle | self.emporter})
        self.assertEqual(sorted(self.salle.table_ids.mapped('table_number')), NUMEROS_0105)
        self.assertEqual(sorted(self.emporter.table_ids.mapped('table_number')),
                         EMPORTER_0105 if emporter else EMPORTER)
        for table in self.salle.table_ids:
            # Le Comptoir, le Bridge, les tables 100 à 104 et 200 à 203 ont la
            # même place dans les deux dessins : déjà « au plan ».
            numero = table.table_number
            meme_place = plan_salle.table_du_plan(numero) == plan_salle.table_du_plan_0105(numero)
            attendu = 'plan' if meme_place else 'plan_0105'
            self.assertEqual(plan_salle.etat_table(numero, self._dessin(table)), attendu, numero)

    def _mettre_a_niveau_0105(self):
        """La mise à niveau, l'image portrait de la première version de
        18.0.1.0.6 jouée par FOND_PORTRAIT_0105."""
        with patch.object(plan_salle, 'EMPREINTES_FOND_PORTRAIT_ANCIENNES',
                          (EMPREINTE_PORTRAIT_0105,)):
            return self._mettre_a_niveau()

    def _revenir_au_plan_0104(self):
        """La base telle que la laissait le module 18.0.1.0.4 : une salle de
        63 tables, 300 à 304 en haut au centre, l'image des noms qui porte
        « À EMPORTER » (jouée par FOND_0104)."""
        self._revenir_au_plan_0105()
        self._retirer_la_salle_emporter()
        self.salle.floor_background_image = FOND_0104
        self.assertEqual(self.caisse.floor_ids, self.salle)
        self.assertEqual(sorted(self.salle.table_ids.mapped('table_number')),
                         sorted(NUMEROS_0105 + list(range(300, 305))))
        self.assertEqual(self.Carte._salle_de_la_caisse(self.caisse), self.salle)
        for numero in range(300, 305):
            self.assertEqual(plan_salle.etat_table(numero, self._dessin(self._table(numero))),
                             'emporter_0104')

    def _dessin(self, table):
        return {champ: table[champ] for champ in plan_salle.CHAMPS_DESSIN}

    def _revenir_a_12_tables(self):
        """La base telle que la laissait le module 18.0.1.0.1 : 12 tables au
        dessin d'origine, pas d'image de fond, pas de salle « À emporter », et
        la seule clé « salle: » dans le registre."""
        self._retirer_la_salle_emporter()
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
        registre.discard('salle_plan_0106:%d' % self.caisse.id)
        registre.discard('salle_plan_0109:%d' % self.caisse.id)
        self.assertIn('salle:%d' % self.caisse.id, registre)
        Parametres.set_param(REGISTRE, json.dumps(sorted(registre)))
        self.assertEqual(len(self.salle.table_ids), 12)

    def _revenir_au_plan_0103(self, emporter=False):
        """La base telle que la laissait le module 18.0.1.0.3 (le cas du
        client) : les tables aux mêmes places, numérotées 1 à 34 — chaque
        table 14 à 35 un numéro plus bas, du plus petit au plus grand (jamais
        deux tables du même numéro) — et le registre sans « salle_sans_13: ».
        ``emporter`` : avec les tables 300 à 304 dans la salle, sans salle
        « À emporter » (le vrai cas du client) ; sinon, la salle « À
        emporter » est gardée, pour éprouver la seule renumérotation."""
        if emporter:
            self._revenir_au_plan_0104()
        else:
            self._revenir_au_plan_0105(emporter=False)
        for numero in range(14, 36):
            table = self._table(numero)
            self.assertEqual(self._dessin(table), plan_salle.table_du_plan_0103(numero - 1))
            table.table_number = numero - 1
        Parametres = self.env['ir.config_parameter'].sudo()
        registre = set(json.loads(Parametres.get_param(REGISTRE)))
        registre.discard('salle_sans_13:%d' % self.caisse.id)
        self.assertIn('salle_plan:%d' % self.caisse.id, registre)
        Parametres.set_param(REGISTRE, json.dumps(sorted(registre)))
        if emporter:
            self.assertEqual(self._numeros(), NUMEROS_0103)
        else:
            self.assertEqual(self._numeros(), sorted(set(NUMEROS_0103) | set(EMPORTER)))
        for numero in NUMEROS_0103:
            if numero < 300 or emporter:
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

    def test_base_neuve_deux_salles_57_et_40_tables(self):
        """Deux salles sur la caisse, « Salle » d'abord (onglets de la
        caisse) : 57 tables en 6 blocs, puis « À emporter », 300 à 339 ;
        97 numéros, tous différents, aucune table 13, ni la 211 retirée des
        VIP."""
        self.assertEqual(self.caisse.floor_ids.mapped('name'), ["Salle", "À emporter"])
        self.assertEqual(self.caisse.floor_ids[1], self.emporter)
        self.assertLess(self.salle.sequence, self.emporter.sequence)
        tables = self.salle.table_ids
        self.assertEqual(sorted(tables.mapped('table_number')), NUMEROS)
        self.assertEqual(len(tables), 57)
        self.assertEqual(NUMEROS, list(range(1, 13)) + list(range(14, 36)) + list(range(100, 112))
                         + list(range(200, 211)))
        self.assertEqual(RETIRES, [211])
        self.assertFalse(self.Tables.search([('table_number', 'in', RETIRES)]),
                         "aucune table retirée des VIP n'est créée")
        self.assertEqual(sorted(self.emporter.table_ids.mapped('table_number')), EMPORTER)
        self.assertEqual(EMPORTER, list(range(300, 340)))
        for table in self.emporter.table_ids:
            self.assertEqual(self._dessin(table), plan_salle.table_emporter(table.table_number),
                             "table %d" % table.table_number)
            self.assertEqual(table.seats, 1)
            self.assertTrue(table.active)
        self.assertFalse(self.emporter.floor_background_image, "pas d'image : le nom est sur l'onglet")
        tous = self.Tables.search([('floor_id', 'in', self.caisse.floor_ids.ids)])
        self.assertEqual(sorted(tous.mapped('table_number')), TOUS)
        self.assertEqual(len(tous), 97, "97 tables, 97 numéros")
        registre = self._registre()
        self.assertIn('salle_emporter:%d' % self.caisse.id, registre)
        self.assertIn('salle_emporter_40:%d' % self.caisse.id, registre)
        self.assertIn('salle_plan_0106:%d' % self.caisse.id, registre)
        self.assertIn('salle_plan_0109:%d' % self.caisse.id, registre)
        for numero in EMPORTER:
            self.assertIn('table_emporter:%d:%d' % (self.caisse.id, numero), registre)
        self.assertNotIn(13, tables.mapped('table_number'), "aucune table 13")
        self.assertFalse(self.Tables.search([('table_number', '=', 13)]), "aucune table 13")
        for table in tables:
            self.assertEqual(self._dessin(table), plan_salle.table_du_plan(table.table_number),
                             "table %d" % table.table_number)
            self.assertTrue(table.active)
            self.assertEqual(table.shape, 'square')
        # Les places de chaque bloc (hypothèse dite au client).
        for numero, places in ((1, 1), (5, 4), (12, 4), (14, 4), (18, 4), (19, 2), (22, 2),
                               (23, 4), (35, 4), (100, 2), (111, 2), (210, 2)):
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
        self.assertEqual(self.emporter.table_ids.sorted('id').mapped('table_number'), EMPORTER)

    def test_rejouer_ne_touche_plus_a_la_salle(self):
        """Une fois le plan reçu, les deux salles sont au client."""
        self._table_emporter(304).unlink()
        self._table_emporter(325).write({'position_h': 500})
        self._table(105).write({'position_h': 555, 'width': 200})
        self._table(7).active = False
        self._table(3).write(plan_salle.table_d_origine(3))   # remise à l'ancien dessin
        self.salle.floor_background_image = False             # image retirée par le client
        avant = self._photo()
        bilan = self._mettre_a_niveau()
        self.assertEqual(self._photo(), avant)
        self.assertFalse(self._table_emporter(304), "une table supprimée ne revient pas")
        self.assertFalse(self.Tables.search([('table_number', '=', 304)]))
        self.assertFalse(self._table(7).active)
        self.assertFalse(self.salle.floor_background_image, "une image retirée ne revient pas")
        self.assertNotIn("La salle passe au plan", bilan)
        self.assertNotIn("Créés cette fois", bilan)
        self.assertIn("salle « Salle » : 56 tables ; salle « À emporter » : 39 tables.", bilan)
        self.assertNotIn("emporter » n'a", bilan)

    # ------------------------------------------------------------------
    # Le dessin portrait (tablette tenue en portrait)
    # ------------------------------------------------------------------

    def _portrait(self, table):
        return (table.aite_portrait_x, table.aite_portrait_y, table.aite_portrait_largeur,
                table.aite_portrait_hauteur)

    def _photo_portrait(self):
        tables = self.Tables.search([('floor_id', 'in', self.caisse.with_context(
            active_test=False).floor_ids.ids)])
        salles = self.caisse.with_context(active_test=False).floor_ids
        return ({t.id: self._portrait(t) + (t.aite_portrait_ref,) for t in tables},
                {s.id: (s.aite_portrait_largeur, s.aite_portrait_hauteur,
                        s.with_context(bin_size=False).aite_portrait_fond) for s in salles})

    def _effacer_portrait(self):
        """Comme avant le dessin portrait : aucune table, aucune salle n'en a,
        et le registre n'a pas les clés « salle_portrait: »."""
        salles = self.caisse.with_context(active_test=False).floor_ids
        self.Tables.search([('floor_id', 'in', salles.ids)]).write({
            'aite_portrait_x': 0, 'aite_portrait_y': 0, 'aite_portrait_largeur': 0,
            'aite_portrait_hauteur': 0, 'aite_portrait_ref': False})
        salles.write({'aite_portrait_largeur': 0, 'aite_portrait_hauteur': 0,
                      'aite_portrait_fond': False})
        self._ecrire_registre({cle for cle in self._registre()
                               if not cle.startswith('salle_portrait:')})

    def _verifier_portrait_complet(self):
        for table in self.salle.table_ids:
            self.assertEqual(self._portrait(table), plan_salle.place_portrait(table.table_number),
                             "table %d" % table.table_number)
            self.assertTrue(table.aite_portrait_valide, table.table_number)
        for table in self.emporter.table_ids:
            self.assertEqual(self._portrait(table),
                             plan_salle.place_portrait(table.table_number, 'emporter'),
                             "table %d" % table.table_number)
            self.assertTrue(table.aite_portrait_valide, table.table_number)
        for salle in self.salle | self.emporter:
            self.assertEqual((salle.aite_portrait_largeur, salle.aite_portrait_hauteur),
                             plan_salle.CADRE_PORTRAIT, salle.name)

    def test_portrait_base_neuve(self):
        """Base neuve : chaque table des deux salles a sa place portrait, avec
        sa place paysage pour référence ; les deux salles ont le cadre
        portrait ; la salle « Salle » a l'image des noms en portrait, la salle
        « À emporter » aucune ; registre « salle_portrait: » pour les deux."""
        self._verifier_portrait_complet()
        self.assertEqual(self._table(18).aite_portrait_ref, "8;17;150;40;%d" % self.salle.id)
        with open(CHEMIN_FOND_PORTRAIT, 'rb') as fichier:
            self.assertEqual(self.salle.with_context(bin_size=False).aite_portrait_fond,
                             base64.b64encode(fichier.read()))
        self.assertFalse(self.emporter.aite_portrait_fond)
        registre = self._registre()
        for salle in self.salle | self.emporter:
            self.assertIn('salle_portrait:%d' % salle.id, registre)

    def test_portrait_rejoue_ne_reecrit_rien_et_nomme_les_tables_du_client(self):
        """Rejouée, la pose n'écrit rien de plus. Une table déplacée ou
        redimensionnée par le client, une table qu'il a ajoutée, ne sont
        jamais touchées ; le bilan les nomme : tant qu'elles n'ont pas de
        place portrait, leur salle reste en paysage sur la tablette tenue en
        portrait."""
        self._table(105).write({'position_h': 555})
        self._table_emporter(325).write({'width': 90})
        ajoutee = self.Tables.create({'table_number': 40, 'floor_id': self.salle.id,
                                      'position_h': 300, 'position_v': 5, 'width': 60, 'height': 60})
        avant = self._photo_portrait()
        bilan = self._mettre_a_niveau()
        self.assertEqual(self._photo_portrait(), avant)
        self.assertFalse(ajoutee.aite_portrait_largeur)
        self.assertFalse(self._table(105).aite_portrait_valide)
        self.assertFalse(self._table_emporter(325).aite_portrait_valide)
        self.assertNotIn("Dessin portrait", bilan)
        self.assertIn("Salle « Salle » : les tables 40, 105 n'ont pas de place sur le dessin portrait",
                      bilan)
        self.assertIn("Salle « À emporter » : la table 325 n'a pas de place sur le dessin portrait",
                      bilan)
        self.assertIn("en paysage", bilan)
        self.assertNotIn("Rechargez", bilan)

    def test_portrait_table_remise_a_sa_place(self):
        """Une table du plan sans place portrait (déplacée par le client avant
        la pose) n'en reçoit pas ; remise à sa place paysage, elle reçoit la
        sienne à la pose suivante. Une table déplacée puis remise à sa place
        retrouve son dessin portrait sans rien écrire (sa référence est de
        nouveau sa place)."""
        self._effacer_portrait()
        table_7 = self._table(7)
        table_7.write({'position_v': 2})
        bilan = self._mettre_a_niveau()
        self.assertFalse(table_7.aite_portrait_largeur)
        self.assertIn("table 7 n'a pas de place sur le dessin portrait", bilan)
        self.assertIn("Dessin portrait (tablette tenue en portrait) posé : salle « Salle », "
                      "56 tables ; salle « À emporter », 40 tables.", bilan)
        self.assertIn("Rechargez la caisse sur chaque tablette", bilan)
        table_7.write(plan_salle.table_du_plan(7))
        bilan = self._mettre_a_niveau()
        self.assertIn("Dessin portrait (tablette tenue en portrait) posé : salle « Salle », "
                      "1 table.", bilan)
        self.assertNotIn("pas de place sur le dessin portrait", bilan)
        self._verifier_portrait_complet()
        # Déplacée puis remise : rien à écrire, elle est de nouveau valable.
        table_7.write({'position_h': 40})
        self.assertFalse(table_7.aite_portrait_valide)
        table_7.write(plan_salle.table_du_plan(7))
        self.assertTrue(table_7.aite_portrait_valide)

    def test_portrait_autre_place_jamais_touchee(self):
        """Une table du plan qui a une AUTRE place portrait (posée par
        quelqu'un d'autre) n'est jamais réécrite."""
        self._table(9).aite_poser_portrait(1, 2, 30, 40)
        self._mettre_a_niveau()
        self.assertEqual(self._portrait(self._table(9)), (1, 2, 30, 40))

    def test_portrait_cadre_et_image_retires_ne_reviennent_pas(self):
        self.salle.write({'aite_portrait_largeur': 0, 'aite_portrait_hauteur': 0,
                          'aite_portrait_fond': False})
        self._mettre_a_niveau()
        self.assertFalse(self.salle.aite_portrait_largeur)
        self.assertFalse(self.salle.aite_portrait_fond)
        # Les tables, elles, gardent leur place portrait.
        self.assertTrue(all(t.aite_portrait_valide for t in self.salle.table_ids))

    def test_portrait_image_de_fond_du_client(self):
        """La salle a une image de fond du client : l'image portrait des noms
        du module n'est pas posée (ses noms seraient faux) ; le bilan le dit.
        Les places portrait des tables sont posées."""
        self._effacer_portrait()
        self.salle.floor_background_image = FOND_0104
        bilan = self._mettre_a_niveau()
        self.assertFalse(self.salle.aite_portrait_fond)
        self.assertIn("La salle « Salle » a votre propre image de fond : l'image des noms des "
                      "blocs en portrait du module n'y est pas posée.", bilan)
        self._verifier_portrait_complet()

    def test_portrait_depuis_le_plan_0103(self):
        """Base qui avait le plan 1 à 34 et les tables 300 à 304 dans la salle
        « Salle » (18.0.1.0.3, avant le dessin portrait) : la mise à niveau
        renumérote, crée la salle « À emporter », puis pose le dessin portrait
        des deux salles, chaque table sous son nouveau numéro."""
        self._effacer_portrait()
        self._revenir_au_plan_0103(emporter=True)
        self.salle.floor_background_image = self.fond
        bilan = self._mettre_a_niveau()
        self._verifier_portrait_complet()
        with open(CHEMIN_FOND_PORTRAIT, 'rb') as fichier:
            self.assertEqual(self.salle.with_context(bin_size=False).aite_portrait_fond,
                             base64.b64encode(fichier.read()))
        self.assertIn("Dessin portrait (tablette tenue en portrait) posé : salle « Salle », "
                      "57 tables ; salle « À emporter », 40 tables.", bilan)
        self.assertNotIn("pas de place sur le dessin portrait", bilan)
        avant = self._photo_portrait()
        self._mettre_a_niveau()
        self.assertEqual(self._photo_portrait(), avant)

    def test_portrait_glissement_de_quelques_pixels(self):
        """Une table glissée de quelques pixels dans « Modifier le plan »
        (moins d'un pixel, ou 3) est toujours à sa place : elle reçoit sa
        place portrait, et la garde si elle glisse encore un peu ; déplacée
        de plus de 10 pixels, elle la perd (contrôle du 18/12/2026)."""
        self._effacer_portrait()
        t8, t9 = self._table(8), self._table(9)
        t8.position_v += 3
        t9.position_h += 0.3
        bilan = self._mettre_a_niveau()
        self.assertNotIn("pas de place sur le dessin portrait", bilan)
        for table in t8 | t9:
            self.assertEqual(self._portrait(table), plan_salle.place_portrait(table.table_number))
            self.assertTrue(table.aite_portrait_valide, table.table_number)
        t8.position_v += 5
        self.assertTrue(t8.aite_portrait_valide)
        t8.position_v += 20
        self.assertFalse(t8.aite_portrait_valide)
        self.assertEqual(plan_salle.TOLERANCE_PORTRAIT, TOLERANCE_PORTRAIT,
                         "même tolérance pour la pose, le serveur et la caisse")

    def test_portrait_reference_perimee_reposee(self):
        """Une table du plan, à sa place paysage du module, dont la place
        portrait ne vaut plus rien (sa référence n'est pas sa place paysage)
        reçoit la place portrait du dessin du moment, quelle que soit sa
        place portrait d'avant (contrôle du 18/12/2026, table 200)."""
        t200 = self._table(200)
        t200.write({'aite_portrait_y': t200.aite_portrait_y - 5,
                    'aite_portrait_ref': "0;0;0;0;%d" % self.salle.id})
        self.assertFalse(t200.aite_portrait_valide)
        bilan = self._mettre_a_niveau()
        self.assertEqual(self._portrait(t200), plan_salle.place_portrait(200))
        self.assertTrue(t200.aite_portrait_valide)
        self.assertIn("Dessin portrait (tablette tenue en portrait) posé : salle « Salle », "
                      "1 table.", bilan)
        self.assertNotIn("pas de place sur le dessin portrait", bilan)

    def test_portrait_dessin_livre_avant_remplace(self):
        """Une base qui a reçu un dessin portrait d'une version précédente du
        module (places des tables, cadre, image des noms) reçoit le dessin du
        moment à la mise à niveau ; tant que l'ancien dessin n'est pas déclaré
        (plan_salle.PORTRAITS_ANCIENS, etc.), rien n'est touché."""
        ancien = {n: (x, y + 1, l, h - 2) for n, (x, y, l, h) in plan_salle.PORTRAIT.items()}
        ancien_emporter = {n: (x, y, l - 2, h) for n, (x, y, l, h)
                           in plan_salle.PORTRAIT_EMPORTER.items()}
        for table in self.salle.table_ids:
            table.aite_poser_portrait(*ancien[table.table_number])
        for table in self.emporter.table_ids:
            table.aite_poser_portrait(*ancien_emporter[table.table_number])
        image = io.BytesIO()
        Image.new('RGBA', (600, 760), (0, 0, 0, 0)).save(image, 'PNG')
        self.salle.write({'aite_portrait_largeur': 600, 'aite_portrait_hauteur': 760,
                          'aite_portrait_fond': base64.b64encode(image.getvalue())})
        self.emporter.write({'aite_portrait_largeur': 600, 'aite_portrait_hauteur': 760})
        avant = self._photo_portrait()
        bilan = self._mettre_a_niveau()
        self.assertEqual(self._photo_portrait(), avant, "dessin inconnu : jamais touché")
        self.assertNotIn("Dessin portrait", bilan)
        with patch.object(plan_salle, 'PORTRAITS_ANCIENS', (ancien,)), \
                patch.object(plan_salle, 'PORTRAITS_EMPORTER_ANCIENS', (ancien_emporter,)), \
                patch.object(plan_salle, 'CADRES_PORTRAIT_ANCIENS', ((600, 760),)), \
                patch.object(plan_salle, 'EMPREINTES_FOND_PORTRAIT_ANCIENNES',
                             (hashlib.sha256(image.getvalue()).hexdigest(),)):
            bilan = self._mettre_a_niveau()
            self._verifier_portrait_complet()
            with open(CHEMIN_FOND_PORTRAIT, 'rb') as fichier:
                self.assertEqual(self.salle.with_context(bin_size=False).aite_portrait_fond,
                                 base64.b64encode(fichier.read()))
            self.assertIn("Dessin portrait (tablette tenue en portrait) posé : salle « Salle », "
                          "57 tables ; salle « À emporter », 40 tables.", bilan)
            self.assertIn("Salle « Salle » : l'image des noms des blocs en portrait est mise à "
                          "jour.", bilan)
            self.assertIn("Rechargez la caisse sur chaque tablette", bilan)
            avant = self._photo_portrait()
            self._mettre_a_niveau()
            self.assertEqual(self._photo_portrait(), avant, "une seule fois")

    def test_portrait_table_changee_de_salle(self):
        """Une table passée dans une autre salle, aux mêmes coordonnées, n'a
        plus de place portrait valable (sa référence nomme sa salle)."""
        t7 = self._table(7)
        self.assertTrue(t7.aite_portrait_valide)
        t7.floor_id = self.emporter
        self.assertFalse(t7.aite_portrait_valide)
        t7.floor_id = self.salle
        self.assertTrue(t7.aite_portrait_valide)

    def test_portrait_renumerotation_bloquee(self):
        """Base du plan 1 à 34 sans dessin portrait, renumérotation bloquée
        (une table 35 du client) : le nouveau dessin de la salle attend la
        renumérotation, son dessin portrait aussi ; le bilan le dit, sans
        nommer les tables comme « ajoutées ou déplacées »."""
        self._effacer_portrait()
        self._revenir_au_plan_0103()
        self.Tables.create({'table_number': 35, 'floor_id': self.salle.id, 'position_h': 300,
                            'position_v': 5, 'width': 60, 'height': 60})
        bilan = self._mettre_a_niveau()
        self.assertIn("Salle « Salle » : son dessin portrait sera posé avec le nouveau plan", bilan)
        self.assertIn("la salle n'est pas encore entièrement numérotée sans 13 (voir ci-dessus) : "
                      "les deux dessins ne sont pas mêlés", bilan)
        self.assertNotIn("Salle « Salle » : la table", bilan)
        self.assertNotIn("Salle « Salle » : les tables", bilan)
        self.assertFalse(any(t.aite_portrait_largeur for t in self.salle.table_ids))

    def test_portrait_aite_pos_restaurant_pas_a_jour(self):
        """« -u aite_resto_messager » seul, avec un aite_pos_restaurant dont
        les colonnes du dessin portrait n'existent pas encore : rien n'est
        posé, et le bilan dit de mettre à niveau aite_pos_restaurant."""
        avant = self._photo()
        with patch('odoo.addons.aite_resto_messager.models.carte.sql.column_exists',
                   return_value=False):
            bilan = self._mettre_a_niveau()
        self.assertEqual(self._photo(), avant)
        self.assertIn("La carte n'est pas posée : le module aite_pos_restaurant n'est pas à jour",
                      bilan)
        self.assertIn("-u aite_pos_restaurant", bilan)

    def test_portrait_bilan_sans_avertissement_de_traduction(self):
        """La pose du dessin portrait n'écrit aucun avertissement « no
        translation language detected » dans le journal."""
        self._effacer_portrait()
        with self.assertNoLogs('odoo.tools.translate', level='WARNING'):
            bilan = self._mettre_a_niveau()
        self.assertIn("Dessin portrait (tablette tenue en portrait) posé", bilan)

    # ------------------------------------------------------------------
    # Mise à niveau depuis la salle de 12 tables (le cas du client)
    # ------------------------------------------------------------------

    def test_mise_a_niveau_depuis_12_tables_intactes(self):
        self._revenir_a_12_tables()
        anciennes = {numero: self._table(numero).id for numero in range(1, 13)}

        bilan = self._mettre_a_niveau()

        self.assertEqual(self._numeros(), TOUS, "97 tables, aucun numéro en double")
        for numero in NUMEROS:
            self.assertEqual(self._dessin(self._table(numero)), plan_salle.table_du_plan(numero),
                             "table %d" % numero)
        for numero, ancienne in anciennes.items():
            self.assertEqual(self._table(numero).id, ancienne,
                             "la table %d est replacée, pas recréée" % numero)
        self.assertEqual(self.salle.floor_background_image, self.fond)
        self.assertIn("La salle passe au plan du restaurant (57 tables en 6 blocs : %s ; les "
                      "tables à emporter ont leur salle) : 12 tables d'origine replacées dans le "
                      "plan." % BLOCS, bilan)
        # 57 − 12 dans la salle, 40 à emporter.
        self.assertIn("Créés cette fois : 85 tables.", bilan)
        self.assertIn(SALLES, bilan)
        self.assertIn("Nouvelle salle « À emporter » sur la caisse : les tables à emporter, 300 "
                      "à 339 (40 tables d'une place, en 5 rangées de 8)", bilan)
        self.assertIn("40 tables créées dans la salle « À emporter » : 300 à 339.", bilan)
        self.assertNotIn("Nouveau plan de la salle", bilan, "posé d'emblée au nouveau dessin")
        self.assertFalse(self.Tables.search([('table_number', 'in', RETIRES)]))
        for numero in EMPORTER:
            self.assertEqual(self._dessin(self._table_emporter(numero)),
                             plan_salle.table_emporter(numero))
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
        self.assertEqual(numeros, sorted([n for n in TOUS if n not in (5, 11, 12)] + [50]))
        self.assertEqual(self._table(105), renumerotee)
        self.assertFalse(self._table(20), "la table 20 est celle de la terrasse")
        # Les tables restées intactes sont replacées.
        for numero in (2, 4, 6, 8, 10):
            self.assertEqual(self._dessin(self._table(numero)), plan_salle.table_du_plan(numero),
                             "table %d" % numero)
        # Les nouvelles sont à leur place.
        for numero in (14, 35, 100, 104, 205):
            self.assertEqual(self._dessin(self._table(numero)), plan_salle.table_du_plan(numero),
                             "table %d" % numero)
        for numero in (300, 304, 329, 339):
            self.assertEqual(self._dessin(self._table_emporter(numero)),
                             plan_salle.table_emporter(numero), "table %d" % numero)
        self.assertFalse(self._table(13), "aucune table 13")
        self.assertIn("5 tables d'origine replacées dans le plan.", bilan)
        self.assertIn("Tables 1, 3, 7, 9, 20, 105 : créées ou modifiées par vous, elles sont "
                      "restées telles quelles", bilan)
        self.assertIn("Tables 5, 11, 12 : vous les aviez supprimées ou renumérotées, elles ne "
                      "sont pas recréées.", bilan)
        # 57 − (12 d'origine) − (20 et 105, déjà portées) = 43, et 40 à emporter.
        self.assertIn("Créés cette fois : 83 tables.", bilan)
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
        self.assertEqual(self._numeros(), TOUS)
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
        self.assertEqual(self._numeros(), TOUS)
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
        for numero in (1, 12, 14, 205):
            self.assertEqual(self._dessin(self._table(numero)), plan_salle.table_du_plan(numero),
                             "table %d" % numero)
        self.assertEqual(sorted(self.emporter.table_ids.mapped('table_number')), EMPORTER)
        self.assertNotEqual(self.emporter, bar)
        self.assertIn(SALLES, bilan)
        self.assertIn("12 tables d'origine replacées dans le plan.", bilan)
        self.assertNotIn("créées ou modifiées par vous", bilan)
        # Rejouée : la salle du module est toujours reconnue, rien ne change.
        avant = self._photo()
        bilan = self._mettre_a_niveau()
        self.assertEqual(self._photo(), avant)
        self.assertIn(SALLES, bilan)

    def test_caisse_sans_salle(self):
        """La salle a été retirée de la caisse avant le passage : une salle
        « Salle » est posée avec le plan réel (sans les tables 1 à 12, déjà
        reçues et retirées par le client)."""
        self._revenir_a_12_tables()
        self.caisse.floor_ids = [(5, 0, 0)]
        self._mettre_a_niveau()
        salle, emporter = self.caisse.floor_ids
        self.assertEqual((salle.name, emporter.name), ("Salle", "À emporter"))
        self.assertEqual(sorted(salle.table_ids.mapped('table_number')),
                         [n for n in NUMEROS if n > 12])
        self.assertEqual(salle.floor_background_image, self.fond)
        self.assertEqual(sorted(emporter.table_ids.mapped('table_number')), EMPORTER)

    # ------------------------------------------------------------------
    # Mise à niveau depuis le plan 18.0.1.0.3, numéroté 1 à 34 (le client
    # depuis le 17/12/2026) : plus de table 13
    # ------------------------------------------------------------------

    def test_sans_13_depuis_le_plan_0103_avec_des_additions(self):
        """Demande du client du 18/12/2026 : « après 12 c'est 14 jusqu'à
        35 ». Chaque table 13 à 34 prend le numéro suivant : même
        enregistrement, même place, ses additions — ouverte, de groupe ou
        payée — restent dessus. La base du client (18.0.1.0.3) a aussi les
        tables 300 à 304 dans la salle : dans la même mise à niveau, elles
        passent dans la salle « À emporter » (18.0.1.0.5), qui reçoit aussi
        305 à 339 ; une addition ouverte sur la 302 la suit."""
        self._revenir_au_plan_0103(emporter=True)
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
        emportee = self._ouvrir_une_addition(anciennes[302])

        with patch.object(plan_salle, 'EMPREINTES_FONDS_0104', (EMPREINTE_0104,)):
            bilan = self._mettre_a_niveau()

        # La caisse est ouverte (les additions) : le nouveau dessin de la
        # salle « Salle » attend ; ses 58 tables restent à leur place.
        self.assertEqual(self._numeros(), sorted(NUMEROS_0105 + EMPORTER),
                         "1 à 12, 14 à 35… : aucun numéro en double")
        self.assertFalse(self._table(13), "plus de table 13")
        for ancien, table in anciennes.items():
            nouveau = ancien + 1 if 13 <= ancien <= 34 else ancien
            self.assertEqual(table.table_number, nouveau, "même enregistrement : %d" % ancien)
            self.assertTrue(table.active)
            if ancien >= 300:
                self.assertEqual(table.floor_id, self.emporter, "table %d à emporter" % ancien)
                self.assertEqual(self._dessin(table), plan_salle.table_emporter(ancien))
                continue
            self.assertEqual(self._dessin(table), dessins[ancien], "même place : %d" % ancien)
            if ancien != 13:
                self.assertEqual(self._dessin(table), plan_salle.table_du_plan_0105(nouveau))
            self.assertEqual(table.floor_id, self.salle)
        self.assertEqual(emportee.table_id, anciennes[302], "l'addition suit sa table")
        self.assertEqual(emportee.state, 'draft')
        self.assertEqual(self._table(21), vingt)
        self.assertEqual(self._table(35), trente_quatre)
        self.assertEqual(ouverte.table_id, vingt, "l'addition ouverte reste sur sa table")
        self.assertEqual(ouverte.state, 'draft')
        self.assertEqual(ouverte.table_id.table_number, 21)
        self.assertEqual(payee.table_id, trente_quatre)
        self.assertEqual(payee.state, 'paid')
        self.assertEqual(payee.table_id.table_number, 35)
        self.assertEqual(self.salle.floor_background_image, self.fond,
                         "l'image livrée en 18.0.1.0.3 est remplacée par celle sans « À EMPORTER »")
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
        self.assertEqual(bilan.count("Rechargez"), 1)
        self.assertIn(SALLES_EN_ATTENTE, bilan)
        self.assertIn("Le nouveau plan de la salle « Salle » (VIP 1 de 11 tables (210 209 208 207 "
                      "/ 206 205 204 / 203 202 201 200, un espace plus grand avant la rangée du "
                      "bas) ; VIP 2 de 12 tables (111 110 109 108 / 107 106 105 104 / 103 102 101 "
                      "100) ; un espace après chaque groupe de 6 tables dans les halls ; table "
                      "211 retirée) attend : la caisse est ouverte", bilan)
        self.assertNotIn("Nouveau plan des VIP", bilan, "il attend le nouveau plan, sans le dire")
        self.assertIn("Créés cette fois : 35 tables.", bilan)
        self.assertIn("Les tables 300 à 304 quittent la salle « Salle » pour la salle « À "
                      "emporter », à une nouvelle place, plus grandes : ce sont les mêmes tables, "
                      "leurs additions, ouvertes ou payées, restent dessus.", bilan)
        self.assertIn("Table 302 : une addition y est ouverte, elle continue dans la salle « À "
                      "emporter ».", bilan)
        self.assertIn("L'image des noms des blocs de la salle « Salle » n'a plus « À EMPORTER ».",
                      bilan)
        self.assertNotIn("modifiée par vous", bilan)
        self.assertNotIn("garde son numéro", bilan)
        self.assertIn('salle_sans_13:%d' % self.caisse.id, self._registre())
        self.assertIn('salle_emporter:%d' % self.caisse.id, self._registre())
        self.assertIn('salle_emporter_40:%d' % self.caisse.id, self._registre())
        self.assertNotIn('salle_plan_0106:%d' % self.caisse.id, self._registre())
        self.assertNotIn('salle_plan_0109:%d' % self.caisse.id, self._registre())
        # Rejouée deux fois : plus rien ne change, aucune table 13 recréée.
        avant = self._photo()
        for _fois in range(2):
            bilan = self._mettre_a_niveau()
            self.assertEqual(self._photo(), avant)
            self.assertNotIn("La salle passe", bilan)
            self.assertNotIn("Rechargez", bilan)
            self.assertNotIn("quittent la salle", bilan)
            self.assertFalse(self._table(13))
            self.assertEqual(emportee.table_id, anciennes[302])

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
                                         | set(EMPORTER)))
        self.assertFalse(self._table(35), "la 34 supprimée ne revient pas")
        # Le nouveau dessin attend la fin de la renumérotation.
        for nouveau in range(29, 35):
            self.assertEqual(self._dessin(self._table(nouveau)),
                             plan_salle.table_du_plan_0105(nouveau))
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
                                         | set(range(200, 212)) | set(EMPORTER)))
        # La renumérotation finie, le nouveau dessin est posé dans la même
        # pose : tables à leur nouvelle place, tables retirées archivées.
        for nouveau in list(range(15, 28)) + list(range(29, 35)):
            self.assertEqual(self._dessin(self._table(nouveau)), plan_salle.table_du_plan(nouveau))
        self.assertFalse(any(self._table(n).active for n in RETIRES))
        self.assertIn("Nouveau plan de la salle « Salle »", bilan)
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

    # ------------------------------------------------------------------
    # La salle « À emporter » (18.0.1.0.5) : mise à niveau d'une base qui
    # avait les tables 300 à 304 dans la salle « Salle » (18.0.1.0.4)
    # ------------------------------------------------------------------

    def _mettre_a_niveau_0104(self):
        """La mise à niveau, l'image de 18.0.1.0.4 jouée par FOND_0104."""
        with patch.object(plan_salle, 'EMPREINTES_FONDS_0104', (EMPREINTE_0104,)):
            return self._mettre_a_niveau()

    def test_emporter_depuis_0104_avec_une_addition_ouverte_sur_302(self):
        """Les tables 300 à 304 restées à leur place passent dans la nouvelle
        salle « À emporter » : mêmes enregistrements, nouvelle place, les
        additions (ouverte, de groupe, payée) restent dessus ; 305 à 339 sont
        créées ; la salle est sur la caisse, après « Salle » ; l'image des
        noms perd « À EMPORTER ». Rejouée deux fois : plus rien."""
        self._revenir_au_plan_0104()
        anciennes = {numero: self._table(numero) for numero in range(300, 305)}
        anciennes[301].write({'seats': 2})        # places changées par le client : gardées
        ouverte = self._ouvrir_une_addition(anciennes[302])
        payee = self._ouvrir_une_addition(anciennes[300])
        payee.write({'state': 'paid'})
        groupe = self.env['pos.order']
        if 'aite_table_groupe_id' in groupe._fields:
            groupe = self._ouvrir_une_addition(self.Tables.browse())
            groupe.write({'aite_table_groupe_id': anciennes[302].id, 'floating_order_name': "302B"})
        salle_avant = self._photo(self.salle.table_ids.filtered(lambda t: t.table_number < 300))

        bilan = self._mettre_a_niveau_0104()

        emporter = self.emporter
        self.assertTrue(emporter)
        self.assertEqual(self.caisse.floor_ids, self.salle | emporter)
        self.assertEqual(self.caisse.floor_ids.mapped('name'), ["Salle", "À emporter"])
        self.assertEqual(self.env['restaurant.floor'].search_count(
            [('name', '=', "À emporter")]), 1, "une seule salle « À emporter »")
        for numero, table in anciennes.items():
            self.assertEqual(self._table_emporter(numero), table, "même enregistrement : %d" % numero)
            self.assertEqual(table.floor_id, emporter)
            self.assertEqual({c: table[c] for c in plan_salle.CHAMPS_PLACE},
                             {c: plan_salle.table_emporter(numero)[c]
                              for c in plan_salle.CHAMPS_PLACE})
        self.assertEqual(anciennes[301].seats, 2, "les places du client ne sont pas touchées")
        self.assertEqual(sorted(emporter.table_ids.mapped('table_number')), EMPORTER)
        self.assertEqual(sorted(self.salle.table_ids.mapped('table_number')), NUMEROS_0105)
        self.assertEqual(self._photo(self.salle.table_ids), salle_avant,
                         "caisse ouverte : les 58 tables de la salle ne bougent pas")
        self.assertEqual(self._numeros(), sorted(NUMEROS_0105 + EMPORTER), "aucun numéro en double")
        self.assertEqual(ouverte.table_id, anciennes[302])
        self.assertEqual(ouverte.state, 'draft')
        self.assertEqual(payee.table_id, anciennes[300])
        self.assertEqual(payee.state, 'paid')
        self.assertEqual(self.salle.floor_background_image, self.fond, "l'image sans « À EMPORTER »")
        self.assertFalse(emporter.floor_background_image)
        self.assertIn("Nouvelle salle « À emporter » sur la caisse : les tables à emporter, 300 "
                      "à 339 (40 tables d'une place, en 5 rangées de 8), dans leur salle, après "
                      "la salle « Salle » (un onglet par salle sur la caisse).", bilan)
        self.assertIn("Les tables 300 à 304 quittent la salle « Salle » pour la salle « À "
                      "emporter »", bilan)
        self.assertIn("35 tables créées dans la salle « À emporter » : 305 à 339.", bilan)
        self.assertIn("Table 302 : une addition y est ouverte, elle continue dans la salle « À "
                      "emporter ».", bilan)
        self.assertIn("Créés cette fois : 35 tables.", bilan)
        self.assertIn(SALLES_EN_ATTENTE, bilan)
        self.assertIn("Rechargez la caisse sur chaque tablette", bilan)
        self.assertNotIn("La salle passe", bilan)
        self.assertNotIn("n'a donc pas encore", bilan)
        if groupe:
            self.assertEqual(groupe.aite_table_groupe_id, anciennes[302])
            self.assertIn("Le groupe ouvert 302B suit sa table dans la salle « À emporter ».",
                          bilan)
        self.assertIn('salle_emporter:%d' % self.caisse.id, self._registre())

        avant = self._photo()
        for _fois in range(2):
            bilan = self._mettre_a_niveau_0104()
            self.assertEqual(self._photo(), avant)
            self.assertEqual(self.caisse.floor_ids, self.salle | emporter)
            self.assertNotIn("Nouvelle salle", bilan)
            self.assertNotIn("Créés cette fois", bilan)
            self.assertNotIn("Rechargez", bilan)
            self.assertIn(SALLES_EN_ATTENTE, bilan)
            self.assertEqual(ouverte.table_id, anciennes[302])

    def test_emporter_table_303_modifiee_par_le_client_et_304_supprimee(self):
        """La 303 déplacée par le client reste où elle est (le bilan le dit,
        et dit quoi faire) ; la 304 qu'il avait supprimée est créée dans la
        salle « À emporter ». La salle attend le numéro 303 : rejouée, rien ne
        change ; le client y met sa table : la pose suivante la tient pour
        reçue, et la salle est finie."""
        self._revenir_au_plan_0104()
        trois = self._table(303)
        trois.write({'position_h': 210, 'position_v': 75})
        self._table(304).unlink()
        avant = self._photo(trois)

        bilan = self._mettre_a_niveau_0104()

        self.assertEqual(self._photo(trois), avant, "la table du client ne bouge pas")
        self.assertEqual(trois.floor_id, self.salle)
        self.assertEqual(self.Tables.search([('table_number', '=', 303)]), trois,
                         "aucune seconde table 303")
        self.assertEqual(sorted(self.emporter.table_ids.mapped('table_number')),
                         [n for n in EMPORTER if n != 303])
        self.assertEqual(self._dessin(self._table_emporter(304)), plan_salle.table_emporter(304))
        self.assertIn("Les tables 300 à 302 quittent la salle « Salle »", bilan)
        self.assertIn("36 tables créées dans la salle « À emporter » : 304 à 339.", bilan)
        self.assertIn("Table 303 : déplacée ou redimensionnée par vous, elle reste dans la salle "
                      "« Salle » — le module ne touche jamais une table que vous avez modifiée.",
                      bilan)
        self.assertIn("La salle « À emporter » n'a donc pas encore la table 303 : pour qu'elle y "
                      "soit, mettez-y vous-même votre table (Point de Vente → Configuration → Plans de "
                      "salle) ou donnez-lui un autre numéro, puis relancez", bilan)
        self.assertNotIn('salle_emporter:%d' % self.caisse.id, self._registre())

        avant = self._photo()
        bilan = self._mettre_a_niveau_0104()
        self.assertEqual(self._photo(), avant, "rejouée : rien ne change")
        self.assertIn("Table 303 : déplacée ou redimensionnée par vous", bilan)
        self.assertNotIn("Créés cette fois", bilan)
        self.assertNotIn("Nouvelle salle", bilan)

        # Le client met lui-même sa table 303 dans la salle « À emporter ».
        trois.floor_id = self.emporter
        avant = self._photo()
        bilan = self._mettre_a_niveau_0104()
        self.assertEqual(self._photo(), avant)
        # La salle est finie : plus rien sur la 303 dans la pose de la salle ;
        # seul le dessin portrait la nomme (elle est à la place choisie par le
        # client, pas à celle du dessin : la salle reste en paysage sur une
        # tablette tenue en portrait).
        avant_portrait = bilan.split("Imprimantes")[0].split(" Salle « À emporter » : la table 303 n'a pas")
        self.assertEqual(len(avant_portrait), 2, bilan)
        self.assertNotIn("303", avant_portrait[0])
        self.assertIn("table 303 n'a pas de place sur le dessin portrait", bilan)
        self.assertIn('salle_emporter:%d' % self.caisse.id, self._registre())

    def test_emporter_numero_310_deja_porte_par_une_table_du_client(self):
        """Une table 310 du client, sur sa terrasse : aucune seconde table 310
        n'est créée ; le bilan le dit. Le client la renumérote : la pose
        suivante crée la 310 de la salle « À emporter »."""
        self._revenir_au_plan_0104()
        terrasse = self.env['restaurant.floor'].create(
            {'name': "Terrasse", 'pos_config_ids': [(4, self.caisse.id)]})
        dehors = self.Tables.create({'table_number': 310, 'floor_id': terrasse.id,
                                     'position_h': 40, 'position_v': 40})

        bilan = self._mettre_a_niveau_0104()

        self.assertEqual(self.Tables.search([('table_number', '=', 310)]), dehors)
        self.assertEqual(sorted(self.emporter.table_ids.mapped('table_number')),
                         [n for n in EMPORTER if n != 310])
        self.assertEqual(dehors.floor_id, terrasse)
        self.assertNotEqual(self.emporter, terrasse)
        self.assertIn("Le numéro 310 (salle « Terrasse ») : déjà porté par une table à vous ; aucune "
                      "table n'est créée sous ce numéro (jamais deux tables du même numéro).",
                      bilan)
        self.assertIn("n'a donc pas encore la table 310", bilan)
        numeros = self._numeros()
        self.assertEqual(len(numeros), len(set(numeros)))
        self.assertNotIn('salle_emporter:%d' % self.caisse.id, self._registre())

        dehors.table_number = 410
        bilan = self._mettre_a_niveau_0104()
        self.assertEqual(self._dessin(self._table_emporter(310)), plan_salle.table_emporter(310))
        self.assertIn("1 table créée dans la salle « À emporter » : 310.", bilan)
        self.assertIn('salle_emporter:%d' % self.caisse.id, self._registre())
        numeros = self._numeros()
        self.assertEqual(len(numeros), len(set(numeros)))

    def test_emporter_salle_du_client_deja_la(self):
        """Le client a déjà une salle « À emporter » à lui, avec une table :
        elle n'est pas touchée, aucune seconde salle de ce nom n'est créée,
        les tables 300 à 304 restent où elles sont ; le bilan le dit."""
        self._revenir_au_plan_0104()
        sienne = self.env['restaurant.floor'].create(
            {'name': "À emporter", 'pos_config_ids': [(4, self.caisse.id)]})
        sa_table = self.Tables.create({'table_number': 500, 'floor_id': sienne.id})
        a_emporter = self.Tables.search([('table_number', '>=', 300)])
        avant = self._photo(a_emporter)

        bilan = self._mettre_a_niveau_0104()

        self.assertEqual(self._photo(a_emporter), avant, "rien n'est touché ni créé")
        self.assertEqual(self.Tables.search([('table_number', '>=', 300)]), a_emporter)
        self.assertEqual(sienne.table_ids, sa_table)
        self.assertEqual(self.env['restaurant.floor'].search_count(
            [('name', '=', "À emporter")]), 1)
        self.assertFalse(self.emporter)
        self.assertIn("Votre caisse a déjà une salle « À emporter » à vous, avec des tables : elle "
                      "est gardée telle quelle, et les tables à emporter 300 à 339 ne sont pas "
                      "posées (les tables 300 à 304 restent dans la salle « Salle »).", bilan)
        self.assertNotIn('salle_emporter:%d' % self.caisse.id, self._registre())

    def test_emporter_salle_vide_du_client_reprise(self):
        """Une salle « A emporter » vide, créée par le client sur la caisse :
        elle est reprise (jamais deux salles), son nom gardé, et reçoit les
        40 tables."""
        self._revenir_au_plan_0104()
        sienne = self.env['restaurant.floor'].create(
            {'name': "A emporter", 'pos_config_ids': [(4, self.caisse.id)]})

        bilan = self._mettre_a_niveau_0104()

        self.assertEqual(self.emporter, sienne)
        self.assertEqual(sienne.name, "A emporter")
        self.assertEqual(len(self.caisse.floor_ids), 2)
        self.assertEqual(sorted(sienne.table_ids.mapped('table_number')), EMPORTER)
        self.assertIn("Votre salle « A emporter », qui n'avait aucune table, reçoit les tables "
                      "à emporter, 300 à 339", bilan)
        self.assertIn("salle « A emporter » : 40 tables.", bilan)

    def test_emporter_salle_du_client_archivee_jamais_reprise(self):
        """Le client avait créé puis « supprimé » dans la caisse une salle
        « À emporter » (la caisse l'archive, ses tables avec) : elle n'est
        jamais reprise — les tables à emporter y seraient invisibles. Une
        nouvelle salle est créée, active, sur la caisse ; l'archivée reste
        telle quelle, et le bilan la nomme."""
        self._revenir_au_plan_0104()
        archivee = self.env['restaurant.floor'].create(
            {'name': "À emporter", 'pos_config_ids': [(4, self.caisse.id)]})
        sa_table = self.Tables.create({'table_number': 500, 'floor_id': archivee.id})
        sa_table.active = False
        archivee.active = False
        vide = self.env['restaurant.floor'].create(
            {'name': "A emporter", 'pos_config_ids': [(4, self.caisse.id)], 'active': False})
        ouverte = self._ouvrir_une_addition(self._table(302))

        bilan = self._mettre_a_niveau_0104()

        emporter = self.emporter
        self.assertTrue(emporter.active)
        self.assertNotIn(emporter, archivee | vide)
        self.assertFalse(archivee.active)
        self.assertFalse(vide.active)
        self.assertEqual(archivee.with_context(active_test=False).table_ids, sa_table)
        self.assertFalse(vide.with_context(active_test=False).table_ids)
        self.assertEqual(self.caisse.floor_ids, self.salle | emporter)
        self.assertEqual(sorted(emporter.table_ids.mapped('table_number')), EMPORTER)
        self.assertEqual(ouverte.table_id.floor_id, emporter)
        self.assertIn("Nouvelle salle « À emporter » sur la caisse", bilan)
        self.assertRegex(bilan, "Vos salles «[^»]+», «[^»]+» que vous aviez "
                                "supprimées \\(archivées\\) ne sont pas reprises : elles restent "
                                "archivées.")
        self.assertIn("« A emporter »", bilan)
        self.assertIn(SALLES_EN_ATTENTE, bilan)

    def test_emporter_salle_du_client_aux_tables_archivees_reprise(self):
        """Une salle « À emporter » active du client dont toutes les tables
        ont été retirées dans la caisse (archivées) : elle n'a plus de table
        active, elle est reprise ; ses tables archivées ne sont pas touchées."""
        self._revenir_au_plan_0104()
        sienne = self.env['restaurant.floor'].create(
            {'name': "À emporter", 'pos_config_ids': [(4, self.caisse.id)]})
        sa_table = self.Tables.create({'table_number': 500, 'floor_id': sienne.id})
        sa_table.active = False

        bilan = self._mettre_a_niveau_0104()

        self.assertEqual(self.emporter, sienne)
        self.assertEqual(sorted(sienne.table_ids.mapped('table_number')), EMPORTER)
        self.assertFalse(sa_table.active)
        self.assertEqual(sa_table.floor_id, sienne)
        self.assertIn("Votre salle « À emporter », qui n'avait aucune table, reçoit", bilan)

    def test_emporter_tables_reunies_attendent(self):
        """Odoo 18 réunit des tables (``parent_id``) : une table réunie est
        dessinée d'après sa table mère, et la toucher ouvre la mère. Une table
        300 à 304 réunie à une table de la salle « Salle » (fille ou mère)
        n'est donc pas déplacée seule : elle attend, le bilan dit pourquoi et
        quoi faire. Une fois les tables séparées, la pose suivante la
        déplace."""
        if 'parent_id' not in self.Tables._fields:
            self.skipTest("pas de tables réunies dans cette version d'Odoo")
        self._revenir_au_plan_0104()
        quatre, un = self._table(304), self._table(301)
        # (Pas une table retirée du plan, comme la 211 : la pose du nouveau
        # plan, caisse fermée, la séparerait d'abord, sans commande ouverte.)
        quatre.parent_id = self._table(1)         # 304 réunie à 1 (Comptoir)
        self._table(200).parent_id = un           # 200 réunie à 301
        avant = self._photo(quatre | un | self._table(200) | self._table(1))

        bilan = self._mettre_a_niveau_0104()

        self.assertEqual(self._photo(quatre | un | self._table(200) | self._table(1)), avant,
                         "les tables réunies ne bougent pas")
        self.assertEqual((quatre | un).floor_id, self.salle)
        self.assertEqual(sorted(self.emporter.table_ids.mapped('table_number')),
                         [n for n in EMPORTER if n not in (301, 304)])
        self.assertIn("Tables 301, 304 : réunies à une autre table sur la caisse (tables "
                      "réunies) ; elles restent dans la salle « Salle » pour l'instant", bilan)
        self.assertIn("Encaissez l'addition de ces tables", bilan)
        self.assertNotIn('salle_emporter:%d' % self.caisse.id, self._registre())
        numeros = self._numeros()
        self.assertEqual(len(numeros), len(set(numeros)))

        # Les tables sont séparées (addition encaissée) : la pose suivante
        # les déplace, et la salle est finie.
        quatre.parent_id = False
        self._table(200).parent_id = False
        bilan = self._mettre_a_niveau_0104()
        self.assertEqual(self._table_emporter(304), quatre)
        self.assertEqual(self._table_emporter(301), un)
        self.assertIn("Les tables 301, 304 quittent la salle « Salle »", bilan)
        self.assertNotIn("(tables réunies)", bilan)
        self.assertIn('salle_emporter:%d' % self.caisse.id, self._registre())

    def _salle_emporter_retiree_par_le_client(self, retirer):
        """La salle « À emporter » attend un numéro (310, pris par le
        client) ; le client retire la salle posée par le module (``retirer``
        : la supprimer, ou l'archiver comme « Supprimer » dans la caisse) :
        elle n'est jamais recréée, rien n'est posé, le bilan le dit."""
        self._revenir_au_plan_0104()
        terrasse = self.env['restaurant.floor'].create(
            {'name': "Terrasse", 'pos_config_ids': [(4, self.caisse.id)]})
        self.Tables.create({'table_number': 310, 'floor_id': terrasse.id})
        self._mettre_a_niveau_0104()
        emporter = self.emporter
        self.assertTrue(emporter)
        self.assertIn('salle_emporter_posee:%d' % self.caisse.id, self._registre())
        self.assertNotIn('salle_emporter:%d' % self.caisse.id, self._registre())
        if retirer == 'supprimer':
            emporter.table_ids.unlink()
            emporter.unlink()
        else:
            emporter.table_ids.write({'active': False})
            emporter.active = False
        Salles = self.env['restaurant.floor'].with_context(active_test=False)
        salles_avant = Salles.search([])
        avant = self._photo()

        bilan = self._mettre_a_niveau_0104()

        self.assertEqual(Salles.search([]), salles_avant, "aucune salle recréée")
        self.assertEqual(self._photo(), avant, "rien n'est posé")
        self.assertIn("La salle « À emporter » posée par le module a été supprimée sur votre "
                      "base : elle n'est pas recréée", bilan)
        self.assertNotIn("Créés cette fois", bilan)
        self.assertIn('salle_emporter:%d' % self.caisse.id, self._registre())
        bilan = self._mettre_a_niveau_0104()
        self.assertEqual(Salles.search([]), salles_avant)
        self.assertEqual(self._photo(), avant)
        self.assertNotIn("supprimée sur votre base", bilan)

    def test_emporter_salle_supprimee_par_le_client_pas_recreee(self):
        self._salle_emporter_retiree_par_le_client('supprimer')

    def test_emporter_salle_archivee_par_le_client_pas_recreee(self):
        self._salle_emporter_retiree_par_le_client('archiver')

    def test_emporter_aussi_sur_la_caisse_qui_partage_la_salle(self):
        """Une deuxième caisse partage la salle « Salle » (elle voyait les
        tables 300 à 304) : la nouvelle salle « À emporter » est aussi sur
        elle ; le bilan le dit."""
        self._revenir_au_plan_0104()
        bar = self.env['pos.config'].create({
            'name': "Bar du test", 'module_pos_restaurant': True,
            'floor_ids': [(4, self.salle.id)]})
        self.assertIn(bar, self.salle.pos_config_ids)

        bilan = self._mettre_a_niveau_0104()

        self.assertEqual(self.emporter.pos_config_ids, self.caisse | bar)
        self.assertEqual(bar.floor_ids, self.salle | self.emporter)
        self.assertIn("Elle est aussi sur la caisse « Bar du test », qui partage la salle "
                      "« Salle ».", bilan)

    def test_emporter_table_300_archivee(self):
        """La table 300 retirée dans la caisse (archivée) : elle garde son
        numéro, aucune seconde 300 n'est créée ; le bilan dit qu'elle est
        archivée et à qui le demander, sans conseiller de la mettre soi-même
        dans la salle (elle n'y est plus visible)."""
        self._revenir_au_plan_0104()
        zero = self._table(300)
        zero.active = False

        bilan = self._mettre_a_niveau_0104()

        self.assertEqual(self.Tables.search([('table_number', '=', 300)]), zero)
        self.assertFalse(zero.active)
        self.assertEqual(zero.floor_id, self.salle)
        self.assertIn("Le numéro 300 (table archivée) : déjà porté par une table à vous", bilan)
        self.assertIn("La table 300 est archivée (retirée sur la caisse) : invisible sur la "
                      "caisse comme dans les Plans de salle, elle garde son numéro. Pour l'avoir "
                      "dans la salle « À emporter », demandez à AITE de la réactiver ou de lui "
                      "donner un autre numéro", bilan)
        self.assertNotIn("n'a donc pas encore", bilan)
        self.assertNotIn('salle_emporter:%d' % self.caisse.id, self._registre())

    def test_emporter_image_du_client_jamais_remplacee(self):
        """Une image de fond mise par le client sur la salle « Salle » n'est
        pas touchée par le passage des tables à emporter."""
        self._revenir_au_plan_0104()
        self.salle.floor_background_image = (
            b"iVBORw0KGgoAAAANSUhEUgAAAAIAAAABCAYAAAD0In+KAAAAEUlEQVR4nGPkEpH7z8DAwAAABp0BPTRxJesAAAAASUVORK5CYII=")
        du_client = self.salle.floor_background_image
        bilan = self._mettre_a_niveau_0104()
        self.assertEqual(self.salle.floor_background_image, du_client)
        self.assertNotIn("n'a plus « À EMPORTER »", bilan)
        self.assertEqual(sorted(self.emporter.table_ids.mapped('table_number')), EMPORTER)

    # ------------------------------------------------------------------
    # Mise à niveau depuis 18.0.1.0.5 : VIP réduits, espaces des halls,
    # 40 tables à emporter (le cas du client)
    # ------------------------------------------------------------------

    def _verifier_nouveau_plan(self, anciennes):
        """Les tables du plan restées à leur place de 18.0.1.0.5 sont à leur
        nouvelle place (mêmes enregistrements), les tables retirées sont
        archivées (jamais supprimées)."""
        for numero in NUMEROS:
            table = self._table(numero)
            self.assertEqual(table, anciennes[numero], "même table : %d" % numero)
            self.assertEqual(self._dessin(table), plan_salle.table_du_plan(numero),
                             "table %d" % numero)
            self.assertTrue(table.active, numero)
        for numero in RETIRES:
            table = self._table(numero)
            self.assertEqual(table, anciennes[numero], "jamais supprimée : %d" % numero)
            self.assertFalse(table.active, "archivée : %d" % numero)
        self.assertEqual(sorted(self.salle.table_ids.mapped('table_number')), NUMEROS)

    def test_nouveau_plan_depuis_0105_intact(self):
        """La base de 18.0.1.0.5, caisse fermée : chaque table prend sa
        nouvelle place (même enregistrement, ses ventes avec) — directement
        celle du plan du moment (VIP du 19/12/2026) —, la table 211 est
        archivée, la salle « À emporter » passe à 40
        tables (330 à 339 créées, 300 à 329 remises en 5 rangées de 8) ; le
        dessin portrait est posé dans la même mise à niveau. Rejouée : plus
        rien ne change."""
        self._revenir_au_plan_0105(portrait='aucun')
        anciennes = {numero: self._table(numero) for numero in NUMEROS + RETIRES}
        emporter = {numero: self._table_emporter(numero) for numero in EMPORTER_0105}

        bilan = self._mettre_a_niveau()

        self._verifier_nouveau_plan(anciennes)
        self.assertEqual(sorted(self.emporter.table_ids.mapped('table_number')), EMPORTER)
        for numero in EMPORTER:
            table = self._table_emporter(numero)
            if numero in emporter:
                self.assertEqual(table, emporter[numero])
            self.assertEqual(self._dessin(table), plan_salle.table_emporter(numero),
                             "table %d" % numero)
        self.assertEqual(self._numeros(), sorted(NUMEROS + RETIRES + EMPORTER))
        self._verifier_portrait_complet()
        self.assertIn(SALLES, bilan)
        self.assertIn("Nouveau plan de la salle « Salle » (vos demandes du 18 et du 19/12/2026) : "
                      "VIP 1 de 11 tables (210 209 208 207 / 206 205 204 / 203 202 201 200, un "
                      "espace plus grand avant la rangée du bas) ; VIP 2 de 12 tables (111 110 "
                      "109 108 / 107 106 105 104 / 103 102 101 100) ; un espace après chaque "
                      "groupe de 6 tables dans les halls ; table 211 retirée ; 57 tables.", bilan)
        self.assertIn("mises à leur nouvelle place : mêmes tables, leurs additions et leurs ventes "
                      "restent dessus.", bilan)
        self.assertIn("Table 211 retirée du plan : archivée, pas supprimée (ses ventes passées "
                      "restent dans les rapports).", bilan)
        self.assertNotIn("Nouveau plan des VIP", bilan, "posé d'un coup par le même passage")
        self.assertIn("10 tables créées dans la salle « À emporter » : 330 à 339.", bilan)
        self.assertIn("du nouveau dessin (40 tables en 5 rangées de 8)", bilan)
        self.assertIn("Rechargez", bilan)
        for cle in ('salle_plan_0106:%d', 'salle_plan_0109:%d', 'salle_emporter_40:%d'):
            self.assertIn(cle % self.caisse.id, self._registre())

        photo, portrait = self._photo(), self._photo_portrait()
        for _fois in range(2):
            bilan = self._mettre_a_niveau()
            self.assertEqual(self._photo(), photo)
            self.assertEqual(self._photo_portrait(), portrait)
            self.assertNotIn("Nouveau plan", bilan)
            self.assertNotIn("Rechargez", bilan)

    def test_nouveau_plan_caisse_ouverte_et_211_servie_attend(self):
        """Caisse ouverte, une addition ouverte sur la table 211 (à retirer) :
        rien ne bouge dans la salle « Salle », rien n'est archivé ; le bilan
        dit quoi faire (« fermez la commande de la table 211 ») ; la salle
        « À emporter » reçoit quand même ses 40 tables (rien n'y est retiré).
        Addition encaissée, caisse fermée : la pose suivante fait tout d'un
        coup, la vente de la 211 reste sur la table archivée."""
        self._revenir_au_plan_0105()
        anciennes = {numero: self._table(numero) for numero in NUMEROS + RETIRES}
        salle_avant = self._photo(self.Tables.search([('floor_id', '=', self.salle.id)]))
        commande = self._ouvrir_une_addition(self._table(211))

        bilan = self._mettre_a_niveau()

        self.assertEqual(self._photo(self.Tables.search([('floor_id', '=', self.salle.id)])),
                         salle_avant, "rien ne bouge, rien n'est archivé")
        self.assertEqual(sorted(self.emporter.table_ids.mapped('table_number')), EMPORTER)
        self.assertIn(SALLES_EN_ATTENTE, bilan)
        self.assertIn("attend : la table 211, qui doit être retirée, est encore servie (commande "
                      "ouverte ou groupe ouvert, sur elle ou sur une table réunie à elle) ; la "
                      "caisse est ouverte (session ", bilan)
        self.assertIn("Rien n'est forcé : aucune table n'a bougé ni n'est retirée. Fermez la "
                      "commande de la table 211 (encaissez-la ; la caisse sépare alors les tables "
                      "réunies) et fermez la caisse, puis relancez « Poser la carte Le Messager » "
                      "(Point de Vente → Configuration) ou la mise à jour du module : le nouveau "
                      "plan sera posé d'un coup.", bilan)
        self.assertIn("son dessin portrait sera posé avec le nouveau plan", bilan)
        # Seule la salle « À emporter » a changé : la consigne ne promet pas
        # le nouveau plan.
        self.assertIn("Rechargez la caisse sur chaque tablette pour voir la salle « À emporter » "
                      "de 40 tables", bilan)
        self.assertNotIn("voir le nouveau plan", bilan)
        self.assertNotIn('salle_plan_0106:%d' % self.caisse.id, self._registre())
        self.assertNotIn('salle_plan_0109:%d' % self.caisse.id, self._registre())
        self.assertIn('salle_emporter_40:%d' % self.caisse.id, self._registre())

        # Rejouée caisse encore ouverte : toujours rien.
        bilan = self._mettre_a_niveau()
        self.assertEqual(self._photo(self.Tables.search([('floor_id', '=', self.salle.id)])),
                         salle_avant)
        self.assertIn("Fermez la commande de la table 211", bilan)

        # Addition encaissée, caisse fermée.
        commande.state = 'paid'
        commande.session_id.state = 'closed'
        bilan = self._mettre_a_niveau()

        self._verifier_nouveau_plan(anciennes)
        self.assertEqual(commande.table_id, anciennes[211], "la vente reste sur sa table")
        self.assertIn("Table 211 retirée du plan", bilan)
        self.assertIn('salle_plan_0106:%d' % self.caisse.id, self._registre())
        self._verifier_portrait_complet()

    def test_nouveau_plan_caisse_ouverte_sans_table_servie_attend(self):
        """Caisse ouverte, aucune table à retirer servie : le nouveau plan
        attend quand même (une tablette qui n'a pas rechargé montrerait les
        tables archivées) ; le bilan dit de fermer la caisse."""
        self._revenir_au_plan_0105()
        salle_avant = self._photo(self.Tables.search([('floor_id', '=', self.salle.id)]))
        self._ouvrir_une_addition(self._table(5))

        bilan = self._mettre_a_niveau()

        self.assertEqual(self._photo(self.Tables.search([('floor_id', '=', self.salle.id)])),
                         salle_avant)
        self.assertIn("attend : la caisse est ouverte (session ", bilan)
        self.assertIn("Fermez la caisse, puis relancez", bilan)
        self.assertNotIn("Fermez la commande", bilan)

    def test_nouveau_plan_tables_reunies_sans_commande_separees(self):
        """Caisse fermée, la table 211 (à retirer) réunie à la 210, la 209 à
        la 205, et la 6 à la 5, sans aucune commande (réunions restées d'un
        service : la caisse ne sépare des tables qu'à l'encaissement) : la
        pose les sépare elle-même, comme la caisse à l'encaissement, puis pose
        tout le plan ; le bilan le dit."""
        self._revenir_au_plan_0105()
        if 'parent_id' not in self.Tables._fields:
            self.skipTest("Odoo sans tables réunies")
        anciennes = {numero: self._table(numero) for numero in NUMEROS + RETIRES}
        self._table(211).parent_id = self._table(210)
        self._table(209).parent_id = self._table(205)
        self._table(6).parent_id = self._table(5)

        bilan = self._mettre_a_niveau()

        self._verifier_nouveau_plan(anciennes)
        for numero in (211, 209, 6):
            self.assertFalse(self._table(numero).parent_id, numero)
        self.assertIn("La table 210 était réunie à la table 211 sans commande ouverte : elles "
                      "sont séparées, comme la caisse le fait à l'encaissement.", bilan)
        self.assertIn("La table 205 était réunie à la table 209 sans commande ouverte", bilan)
        self.assertIn("La table 5 était réunie à la table 6 sans commande ouverte", bilan)
        self.assertNotIn("Le nouveau plan de la salle", bilan)

    def test_nouveau_plan_table_retiree_reunie_a_une_table_servie_attend(self):
        """Caisse fermée, la table 211 (à retirer) réunie à la 205, qui porte
        une addition restée ouverte : rien n'est fait (rien n'est forcé) ; le
        bilan dit d'encaisser. Addition encaissée : la pose sépare les tables
        et pose tout le plan."""
        self._revenir_au_plan_0105()
        if 'parent_id' not in self.Tables._fields:
            self.skipTest("Odoo sans tables réunies")
        anciennes = {numero: self._table(numero) for numero in NUMEROS + RETIRES}
        self._table(211).parent_id = self._table(205)
        commande = self._ouvrir_une_addition(self._table(205))
        commande.session_id.state = 'closed'
        salle_avant = self._photo(self.Tables.search([('floor_id', '=', self.salle.id)]))

        bilan = self._mettre_a_niveau()

        self.assertEqual(self._photo(self.Tables.search([('floor_id', '=', self.salle.id)])),
                         salle_avant)
        self.assertIn("attend : la table 211, qui doit être retirée, est encore servie (commande "
                      "ouverte ou groupe ouvert, sur elle ou sur une table réunie à elle).", bilan)
        self.assertIn("Fermez la commande de la table 211 (encaissez-la ; la caisse sépare alors "
                      "les tables réunies), puis relancez", bilan)
        self.assertNotIn("la caisse est ouverte", bilan)

        commande.state = 'paid'
        bilan = self._mettre_a_niveau()
        self._verifier_nouveau_plan(anciennes)
        self.assertFalse(self._table(211).parent_id)
        self.assertIn("La table 205 était réunie à la table 211 sans commande ouverte", bilan)

    def test_nouveau_plan_table_archivee_ne_compte_pas(self):
        """Les tables archivées ne comptent pas (« Supprimer » dans la caisse
        archive) : la 211 archivée, encore réunie à la 210, n'empêche rien
        (elle n'est plus à retirer) ; un double archivé de la 211 n'empêche
        pas de retirer la 211 ; la 206 d'origine archivée et une copie active
        à sa place : la copie prend la nouvelle place."""
        self._revenir_au_plan_0105()
        anciennes = {numero: self._table(numero) for numero in NUMEROS + RETIRES}
        if 'parent_id' in self.Tables._fields:
            self._table(211).parent_id = self._table(210)
        self._table(211).active = False
        copie = self.Tables.create(dict(plan_salle.table_du_plan_0105(206), table_number=206,
                                        floor_id=self.salle.id))
        anciennes[206].active = False
        anciennes[206] = copie

        bilan = self._mettre_a_niveau()

        for numero in RETIRES:
            self.assertFalse(anciennes[numero].active, numero)
        self.assertTrue(copie.active)
        self.assertEqual(self._dessin(copie), plan_salle.table_du_plan(206))
        if 'parent_id' in self.Tables._fields:
            self.assertFalse(anciennes[211].parent_id)
            self.assertEqual(self._dessin(anciennes[210]), plan_salle.table_du_plan(210))
        self.assertEqual(sorted(self.salle.table_ids.mapped('table_number')), NUMEROS)
        self.assertNotIn("retirée du plan", bilan, "rien à retirer : la 211 l'était déjà")
        self.assertIn("Nouveau plan de la salle « Salle »", bilan)

        # Un double archivé de la 211 n'empêche pas de retirer la 211.
        self._revenir_au_plan_0105()
        double = self.Tables.create(dict(plan_salle.table_du_plan_0105(211), table_number=211,
                                         floor_id=self.salle.id, active=False))
        onze = self.Tables.search([('floor_id', '=', self.salle.id), ('table_number', '=', 211),
                                   ('active', '=', True)])
        self.assertEqual(len(onze), 1)

        bilan = self._mettre_a_niveau()

        self.assertFalse(onze.active)
        self.assertFalse(double.active)
        self.assertEqual(self._dessin(double), plan_salle.table_du_plan_0105(211))
        self.assertIn("Table 211 retirée du plan", bilan)
        self.assertNotIn("vous l'aviez déplacée", bilan)
        self.assertNotIn("déplacée ou modifiée par vous", bilan)

    def test_nouveau_plan_numero_porte_par_deux_tables(self):
        """Deux tables actives 211, deux tables actives 205 : aucune n'est
        touchée, le bilan le dit (pas « vous l'aviez déplacée ») ; le reste du
        plan est posé."""
        self._revenir_au_plan_0105()
        autre_211 = self.Tables.create(dict(plan_salle.table_du_plan_0105(211), table_number=211,
                                            floor_id=self.salle.id))
        autre_205 = self.Tables.create(dict(plan_salle.table_du_plan_0105(205), table_number=205,
                                            floor_id=self.salle.id))

        bilan = self._mettre_a_niveau()

        for table in self._table(211) | self._table(205):
            self.assertTrue(table.active)
            self.assertEqual(self._dessin(table), plan_salle.table_du_plan_0105(
                table.table_number))
        self.assertIn(autre_211, self._table(211))
        self.assertIn(autre_205, self._table(205))
        self.assertEqual(self._dessin(self._table(206)), plan_salle.table_du_plan(206))
        self.assertIn("Plusieurs tables actives portent les numéros 205 et 211 : aucune n'est "
                      "touchée. Pour le numéro 205, gardez-en une seule, à sa place du nouveau "
                      "plan (Point de Vente → Configuration → Plans de salle). Le numéro 211 "
                      "n'est plus sur le plan : retirez ces tables vous-même (« Modifier le "
                      "plan » sur la caisse).", bilan)
        self.assertNotIn("vous l'aviez déplacée", bilan)
        self.assertNotIn("retirée du plan", bilan)

    def test_nouveau_plan_tables_du_client_jamais_touchees(self):
        """La table 211 (à retirer) déplacée par le client : gardée, active,
        et le bilan lui dit de la retirer lui-même si elle ne sert plus ; la
        table 15 déplacée par le client : elle reste où il l'a mise ; la 16
        qui a glissé de quelques pixels est reconnue et mise à sa nouvelle
        place ; la 300 déplacée par le client reste aussi à sa place."""
        self._revenir_au_plan_0105()
        self._table(211).write({'position_h': 500, 'position_v': 600})
        self._table(15).write({'position_h': 400, 'position_v': 590})
        seize = plan_salle.table_du_plan_0105(16)
        self._table(16).write({'position_h': seize['position_h'] + 4,
                               'position_v': seize['position_v'] - 3})
        self._table_emporter(300).write({'position_h': 900, 'position_v': 500})
        quinze = self._dessin(self._table(15))
        trois_cents = self._dessin(self._table_emporter(300))

        bilan = self._mettre_a_niveau()

        self.assertTrue(self._table(211).active)
        self.assertEqual(self._table(211).position_h, 500)
        self.assertEqual(self._dessin(self._table(15)), quinze)
        self.assertEqual(self._dessin(self._table(16)), plan_salle.table_du_plan(16))
        self.assertEqual(self._dessin(self._table_emporter(300)), trois_cents)
        self.assertEqual(set(RETIRES), {211})
        self.assertNotIn("retirée du plan", bilan)
        self.assertIn("Table 211 : vous l'aviez déplacée ou modifiée, elle n'est pas retirée — si "
                      "elle ne sert plus, retirez-la vous-même (« Modifier le plan » sur la "
                      "caisse).", bilan)
        self.assertIn("Table 15 : déplacée ou modifiée par vous, elle reste à sa place — vérifiez "
                      "qu'elle n'est pas sous une table du nouveau plan", bilan)
        self.assertIn("Salle « À emporter » : la table 300, déplacée par vous, reste à sa place",
                      bilan)
        self.assertIn('salle_plan_0106:%d' % self.caisse.id, self._registre())

    def test_nouveau_plan_remplace_le_portrait_de_la_premiere_version(self):
        """Base qui avait la première version de 18.0.1.0.6 (dessin portrait
        sans les VIP réduits, son image) : le nouveau plan est posé et le
        dessin portrait remplacé, avec la nouvelle image ; rejouée, rien."""
        self._revenir_au_plan_0105(portrait='fusion')
        self.assertEqual(self.salle.with_context(bin_size=False).aite_portrait_fond,
                         FOND_PORTRAIT_0105)

        bilan = self._mettre_a_niveau_0105()

        self._verifier_portrait_complet()
        with open(CHEMIN_FOND_PORTRAIT, 'rb') as fichier:
            self.assertEqual(base64.b64decode(
                self.salle.with_context(bin_size=False).aite_portrait_fond), fichier.read())
        self.assertIn("Nouveau plan de la salle", bilan)
        portrait = self._photo_portrait()
        self._mettre_a_niveau_0105()
        self.assertEqual(self._photo_portrait(), portrait)

    def test_nouveau_plan_portrait_du_client_garde(self):
        """Une table dont le client a changé la place portrait (dessin de la
        première version) : sa place portrait n'est pas touchée."""
        self._revenir_au_plan_0105(portrait='fusion')
        self._table(20).aite_poser_portrait(10, 10, 80, 80)
        a_lui = self._portrait(self._table(20))

        self._mettre_a_niveau_0105()

        self.assertEqual(self._portrait(self._table(20)), a_lui)

    # ------------------------------------------------------------------
    # Les VIP du 19/12/2026, depuis la salle de 47 tables (18.0.1.0.6 à 0.8)
    # ------------------------------------------------------------------

    def _revenir_au_plan_0106(self, reprises=True, portrait=True):
        """La base telle que la laissaient les modules 18.0.1.0.6 à 18.0.1.0.8
        (le cas du client, restaurant ouvert depuis le 19/12/2026) : la salle
        « Salle » de 47 tables (VIP 1 de 6 tables, VIP 2 de 7), la salle « À
        emporter » de 40 ; le registre avec « salle_plan_0106: », sans
        « salle_plan_0109: ».
        ``reprises`` : les tables 107 à 111 et 206 à 211 archivées à leur
        place de 18.0.1.0.5 (base passée par 18.0.1.0.5 — le cas du client :
        mêmes enregistrements) ; sinon, elles n'existent pas (base installée
        en 18.0.1.0.6 ou après).
        ``portrait`` : le dessin portrait de 18.0.1.0.6 à 18.0.1.0.8
        (plan_salle.PORTRAIT_0106), son image jouée par FOND_PORTRAIT_0105
        (voir ``_mettre_a_niveau_0105``)."""
        for numero in NUMEROS_0106:
            self._table(numero).write(plan_salle.table_du_plan_0106(numero))
        for numero in REPRIS:
            table = self._table(numero)
            if reprises:
                table.write(dict(plan_salle.table_du_plan_0105(numero), active=False))
            else:
                table.unlink()
        if reprises:
            for numero in RETIRES:
                self.Tables.create(dict(plan_salle.table_du_plan_0105(numero), table_number=numero,
                                        floor_id=self.salle.id, active=False))
        if portrait:
            for table in self.salle.table_ids:
                table.aite_poser_portrait(*plan_salle.PORTRAIT_0106[table.table_number])
            self.salle.aite_portrait_fond = FOND_PORTRAIT_0105
        self._ecrire_registre(self._registre() - {'salle_plan_0109:%d' % self.caisse.id})
        self.assertIn('salle_plan_0106:%d' % self.caisse.id, self._registre())
        self.assertEqual(sorted(self.salle.table_ids.mapped('table_number')), NUMEROS_0106)
        self.assertEqual(sorted(self.emporter.table_ids.mapped('table_number')), EMPORTER)
        for table in self.salle.table_ids:
            numero = table.table_number
            meme_place = plan_salle.table_du_plan(numero) == plan_salle.table_du_plan_0106(numero)
            attendu = 'plan' if meme_place else 'plan_0106'
            self.assertEqual(plan_salle.etat_table(numero, self._dessin(table)), attendu, numero)

    def _verifier_plan_vip(self, anciennes):
        """Chaque table du plan est la même qu'avant (même enregistrement),
        active, à sa place des dessins du 19/12/2026 ; la 211 n'est pas sur
        le plan."""
        for numero in NUMEROS:
            table = self._table(numero).filtered('active')
            self.assertEqual(len(table), 1, numero)
            if numero in anciennes:
                self.assertEqual(table, anciennes[numero], "même table : %d" % numero)
            self.assertEqual(self._dessin(table), plan_salle.table_du_plan(numero),
                             "table %d" % numero)
        self.assertEqual(sorted(self.salle.table_ids.mapped('table_number')), NUMEROS)

    def test_plan_vip_depuis_0108_intact(self):
        """La base de 18.0.1.0.8, caisse fermée : chaque table des VIP prend
        sa place des dessins du 19/12/2026 (même enregistrement) ; les tables
        archivées 107 à 111 et 206 à 210 sont réactivées à leur place (mêmes
        enregistrements, la vente payée sur la 107 avec) ; la 211 reste
        archivée ; aucune table n'est créée ; le dessin portrait est reposé,
        avec la nouvelle image. Rejouée : plus rien ne change."""
        self._revenir_au_plan_0106()
        anciennes = {numero: self._table(numero) for numero in NUMEROS}
        retirees = {numero: self._table(numero) for numero in RETIRES}
        self.assertTrue(all(len(t) == 1 and not t.active for t in retirees.values()))
        self.assertTrue(all(len(anciennes[n]) == 1 and not anciennes[n].active for n in REPRIS))
        payee = self._ouvrir_une_addition(anciennes[107])
        payee.write({'state': 'paid'})
        payee.session_id.state = 'closed'
        emporter = self._photo(self.Tables.search([('floor_id', '=', self.emporter.id)]))
        nombre_tables = self.Tables.search_count([])
        deplacees = [n for n in NUMEROS_0106
                     if plan_salle.table_du_plan_0106(n) != plan_salle.table_du_plan(n)]

        bilan = self._mettre_a_niveau_0105()

        self._verifier_plan_vip(anciennes)
        for numero, table in retirees.items():
            self.assertFalse(table.active, numero)
        self.assertEqual(self.Tables.search_count([]), nombre_tables, "aucune table créée")
        self.assertEqual(payee.table_id, anciennes[107], "la vente reste sur sa table")
        self.assertEqual(payee.state, 'paid')
        self.assertEqual(self._photo(self.Tables.search([('floor_id', '=', self.emporter.id)])),
                         emporter)
        self._verifier_portrait_complet()
        with open(CHEMIN_FOND_PORTRAIT, 'rb') as fichier:
            self.assertEqual(base64.b64decode(
                self.salle.with_context(bin_size=False).aite_portrait_fond), fichier.read())
        self.assertIn(SALLES, bilan)
        self.assertIn("Nouveau plan des VIP de la salle « Salle » (vos dessins du 19/12/2026) : "
                      "VIP 1 de 11 tables (210 209 208 207 / 206 205 204 / 203 202 201 200, un "
                      "espace plus grand avant la rangée du bas) ; VIP 2 de 12 tables (111 110 "
                      "109 108 / 107 106 105 104 / 103 102 101 100) ; 57 tables.", bilan)
        self.assertIn("%d tables mises à leur nouvelle place : mêmes tables, leurs additions et "
                      "leurs ventes restent dessus." % len(deplacees), bilan)
        self.assertIn("Tables 107 à 111 et 206 à 210 remises sur le plan : les tables archivées "
                      "de ces numéros sont réactivées, à leur place (mêmes tables, leurs ventes "
                      "passées avec) ; aucune table n'est créée en double.", bilan)
        self.assertNotIn("créées à leur place", bilan)
        self.assertNotIn("Nouveau plan de la salle", bilan)
        self.assertNotIn("par vous", bilan)
        self.assertIn("Rechargez la caisse sur chaque tablette", bilan)
        self.assertIn('salle_plan_0109:%d' % self.caisse.id, self._registre())

        photo, portrait = self._photo(), self._photo_portrait()
        for _fois in range(2):
            bilan = self._mettre_a_niveau_0105()
            self.assertEqual(self._photo(), photo)
            self.assertEqual(self._photo_portrait(), portrait)
            self.assertNotIn("Nouveau plan", bilan)
            self.assertNotIn("Rechargez", bilan)

    def test_plan_vip_base_installee_en_0106(self):
        """Base installée en 18.0.1.0.6 ou après : aucune table 107 à 111 ni
        206 à 210, même archivée ; elles sont créées à leur place, une seule
        fois ; les tables des VIP restées à leur place y vont."""
        self._revenir_au_plan_0106(reprises=False, portrait=False)
        anciennes = {numero: self._table(numero) for numero in NUMEROS_0106}

        bilan = self._mettre_a_niveau()

        self._verifier_plan_vip(anciennes)
        for numero in RETIRES:
            self.assertFalse(self._table(numero), numero)
        self.assertIn("Tables 107 à 111 et 206 à 210 créées à leur place.", bilan)
        self.assertNotIn("remises sur le plan", bilan)
        self._verifier_portrait_complet()
        photo = self._photo()
        self._mettre_a_niveau()
        self.assertEqual(self._photo(), photo, "une seule fois")

    def test_plan_vip_caisse_ouverte_avec_additions_sur_105_et_205_attend(self):
        """Caisse ouverte, une addition sur la 105 et une sur la 205 : rien ne
        bouge, aucune table n'est réactivée ni créée, le dessin portrait de
        la salle attend aussi ; le bilan dit de fermer la caisse. Caisse
        fermée (l'addition de la 205 encaissée, celle de la 105 restée
        ouverte) : tout est posé d'un coup, chaque addition reste sur sa
        table, qui change seulement de place."""
        self._revenir_au_plan_0106()
        anciennes = {numero: self._table(numero) for numero in NUMEROS}
        sur_105 = self._ouvrir_une_addition(anciennes[105])
        sur_205 = self._ouvrir_une_addition(anciennes[205])
        session = sur_105.session_id
        self.assertEqual(sur_205.session_id, session)
        avant, portrait = self._photo(), self._photo_portrait()

        bilan = self._mettre_a_niveau_0105()

        self.assertEqual(self._photo(), avant, "rien ne bouge, rien n'est réactivé")
        self.assertEqual(self._photo_portrait(), portrait)
        self.assertIn("Le nouveau plan des VIP de la salle « Salle » (vos dessins du 19/12/2026 : "
                      "VIP 1 de 11 tables (210 209 208 207 / 206 205 204 / 203 202 201 200, un "
                      "espace plus grand avant la rangée du bas) ; VIP 2 de 12 tables (111 110 "
                      "109 108 / 107 106 105 104 / 103 102 101 100) ; 57 tables) attend : la caisse est ouverte "
                      "(session %s)" % session.name, bilan)
        self.assertIn("Rien n'est forcé : aucune table n'a bougé ni n'est ajoutée", bilan)
        self.assertIn("Fermez la caisse, puis relancez « Poser la carte Le Messager » (Point de "
                      "Vente → Configuration) ou la mise à jour du module : le nouveau plan sera "
                      "posé d'un coup ; les additions restent sur leurs tables.", bilan)
        self.assertIn("son dessin portrait sera posé avec le nouveau plan", bilan)
        self.assertIn("salle « Salle » : 47 tables ; salle « À emporter » : 40 tables.", bilan)
        self.assertNotIn("Rechargez", bilan)
        self.assertNotIn('salle_plan_0109:%d' % self.caisse.id, self._registre())

        # Rejouée caisse encore ouverte : toujours rien.
        self._mettre_a_niveau_0105()
        self.assertEqual(self._photo(), avant)

        sur_205.state = 'paid'
        session.state = 'closed'
        bilan = self._mettre_a_niveau_0105()

        self._verifier_plan_vip(anciennes)
        self.assertEqual(sur_105.table_id, anciennes[105])
        self.assertEqual(sur_205.table_id, anciennes[205])
        self.assertEqual((sur_105.state, sur_205.state), ('draft', 'paid'))
        self._verifier_portrait_complet()
        self.assertIn("Nouveau plan des VIP de la salle « Salle »", bilan)
        self.assertIn('salle_plan_0109:%d' % self.caisse.id, self._registre())

    def test_plan_vip_image_paysage_de_0108_remplacee(self):
        """La salle a encore l'image des noms livrée de 18.0.1.0.5 à
        18.0.1.0.8 (« VIP 1 » à son ancienne place ; jouée par une image d'un
        pixel) : caisse ouverte, elle reste ; caisse fermée, elle est
        remplacée par la nouvelle en même temps que les tables bougent, et le
        bilan le dit ; rejouée, rien. Une image du client n'est jamais
        touchée."""
        ancienne = FOND_0104
        empreinte = hashlib.sha256(base64.b64decode(ancienne)).hexdigest()
        du_module = (plan_salle.EMPREINTE_FOND, empreinte)

        def mise_a_niveau():
            with patch.object(plan_salle, 'EMPREINTES_FONDS_PAYSAGE_ANCIENS', (empreinte,)), \
                    patch.object(plan_salle, 'EMPREINTES_FONDS_PAYSAGE_DU_MODULE', du_module):
                return self._mettre_a_niveau_0105()

        self._revenir_au_plan_0106()
        self.salle.floor_background_image = ancienne
        sur_205 = self._ouvrir_une_addition(self._table(205))

        bilan = mise_a_niveau()

        self.assertEqual(self.salle.with_context(bin_size=False).floor_background_image, ancienne)
        self.assertNotIn("L'image des noms des blocs", bilan)

        sur_205.state = 'paid'
        sur_205.session_id.state = 'closed'
        bilan = mise_a_niveau()

        self.assertEqual(self.salle.with_context(bin_size=False).floor_background_image, self.fond)
        self.assertIn("L'image des noms des blocs de la salle « Salle » est mise à jour : « VIP 1 » "
                      "au-dessus de sa nouvelle rangée du haut.", bilan)
        self._verifier_portrait_complet()
        bilan = mise_a_niveau()
        self.assertNotIn("L'image des noms des blocs", bilan)
        self.assertEqual(self.salle.with_context(bin_size=False).floor_background_image, self.fond)

        # Une image du client : jamais touchée.
        self._revenir_au_plan_0106()
        image = io.BytesIO()
        Image.new('RGBA', (20, 10), (200, 0, 0, 255)).save(image, format='PNG')
        du_client = base64.b64encode(image.getvalue())
        self.salle.floor_background_image = du_client
        bilan = mise_a_niveau()
        self.assertEqual(self.salle.with_context(bin_size=False).floor_background_image, du_client)
        self.assertNotIn("L'image des noms des blocs", bilan)
        self.assertIn("Nouveau plan des VIP", bilan)

    def test_plan_vip_tables_du_client_jamais_touchees(self):
        """La 105 déplacée par le client reste où il l'a mise ; une table 107
        qu'il a créée lui-même n'est pas touchée et l'archivée n'est pas
        réactivée (jamais deux tables 107) ; deux tables actives 204 : aucune
        n'est touchée ; la 202 qu'il a archivée ne revient pas ; le reste est
        posé et le bilan les nomme."""
        self._revenir_au_plan_0106()
        self._table(105).write({'position_h': 640, 'position_v': 560})
        cent_cinq = self._dessin(self._table(105))
        a_lui = self.Tables.create({'table_number': 107, 'floor_id': self.salle.id,
                                    'position_h': 860, 'position_v': 560, 'width': 60,
                                    'height': 60})
        archivee_107 = self._table(107).filtered(lambda t: not t.active)
        autre_204 = self.Tables.create(dict(plan_salle.table_du_plan_0106(204), table_number=204,
                                            floor_id=self.salle.id))
        self._table(202).active = False

        bilan = self._mettre_a_niveau_0105()

        self.assertEqual(self._dessin(self._table(105)), cent_cinq)
        self.assertTrue(a_lui.active)
        self.assertEqual((a_lui.position_h, a_lui.position_v), (860, 560))
        self.assertFalse(archivee_107.active)
        for table in self._table(204):
            self.assertTrue(table.active)
            self.assertEqual(self._dessin(table), plan_salle.table_du_plan_0106(204))
        self.assertIn(autre_204, self._table(204))
        self.assertFalse(self._table(202).active)
        self.assertEqual(self._dessin(self._table(108)), plan_salle.table_du_plan(108))
        self.assertTrue(self._table(108).active)
        self.assertEqual(self._dessin(self._table(100)), plan_salle.table_du_plan(100))
        self.assertIn("Tables 108 à 111 et 206 à 210 remises sur le plan", bilan)
        self.assertIn("Plusieurs tables actives portent le numéro 204 : aucune n'est touchée.",
                      bilan)
        self.assertIn("Tables 105 et 107 : mises par vous (déplacée, modifiée ou ajoutée), elles "
                      "restent à leur place — vérifiez qu'aucune n'est sous une table du nouveau "
                      "plan", bilan)
        self.assertIn('salle_plan_0109:%d' % self.caisse.id, self._registre())
