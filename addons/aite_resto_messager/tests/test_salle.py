# -*- coding: utf-8 -*-
"""Recette de la salle : UNE salle, tables 1 à 81 (demande du client du
16/12/2026).

- base neuve : les 81 tables sont posées d'emblée, dans le plan de
  models/plan_salle.py ;
- base qui avait reçu la salle de 12 tables (18.0.1.0.1 ou avant) : la mise à
  niveau donne les 81 tables ; les 12 tables d'origine ne sont replacées que
  si elles sont restées telles que le module les avait posées ; une table que
  le client a déplacée, redimensionnée, renumérotée, archivée ou supprimée
  n'est ni modifiée ni recréée ; jamais deux tables du même numéro ; une table
  qui a une addition ouverte est seulement déplacée.
"""
import json

from odoo.tests import TransactionCase, tagged

from odoo.addons.aite_resto_messager.models import plan_salle
from odoo.addons.aite_resto_messager.models.carte import REGISTRE


@tagged('post_install', '-at_install', 'aite_resto_messager')
class TestSalle81(TransactionCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.caisse = cls.env['pos.config'].search(
            [('aite_mode_restaurant', '=', True), ('company_id', '=', cls.env.company.id)],
            order='id', limit=1)
        cls.salle = cls.caisse.floor_ids[:1]
        cls.Tables = cls.env['restaurant.table'].with_context(active_test=False)
        cls.Carte = cls.env['aite.resto.messager.carte']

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
        dessin d'origine, et la seule clé « salle: » dans le registre."""
        self.Tables.search([('floor_id', '=', self.salle.id),
                            ('table_number', '>', plan_salle.NB_TABLES_ORIGINE)]).unlink()
        for numero in range(1, plan_salle.NB_TABLES_ORIGINE + 1):
            self._table(numero).write(plan_salle.table_d_origine(numero))
        Parametres = self.env['ir.config_parameter'].sudo()
        registre = set(json.loads(Parametres.get_param(REGISTRE)))
        registre.discard('salle81:%d' % self.caisse.id)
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

    # ------------------------------------------------------------------
    # Base neuve
    # ------------------------------------------------------------------

    def test_base_neuve_une_salle_de_81_tables(self):
        self.assertEqual(len(self.caisse.floor_ids), 1, "une seule salle")
        self.assertEqual(self.salle.name, "Salle")
        tables = self.salle.table_ids
        self.assertEqual(sorted(tables.mapped('table_number')), list(range(1, 82)))
        for table in tables:
            self.assertEqual(self._dessin(table), plan_salle.table_du_plan(table.table_number),
                             "table %d" % table.table_number)
            self.assertTrue(table.active)
        registre = self.env['ir.config_parameter'].sudo().get_param(REGISTRE)
        self.assertIn('salle:%d' % self.caisse.id, registre)
        self.assertIn('salle81:%d' % self.caisse.id, registre)

    def test_base_neuve_tables_creees_dans_l_ordre_des_numeros(self):
        """Sur un petit écran, Odoo liste les tables par ordre de création :
        de 2 à 81, l'ordre de création est l'ordre des numéros (la table 1
        est celle qu'Odoo pose d'office avec la salle)."""
        tables = self.salle.table_ids.sorted('id')
        self.assertEqual(tables.mapped('table_number'), list(range(1, 82)))

    def test_rejouer_ne_touche_plus_a_la_salle(self):
        """Une fois les 81 tables reçues, la salle est au client."""
        self._table(81).unlink()
        self._table(40).write({'position_h': 555, 'width': 200})
        self._table(7).active = False
        self._table(3).write(plan_salle.table_d_origine(3))   # remise à l'ancien dessin
        avant = {t.id: self._dessin(t) for t in self.Tables.search(
            [('floor_id', '=', self.salle.id)])}
        bilan = self._mettre_a_niveau()
        apres = {t.id: self._dessin(t) for t in self.Tables.search(
            [('floor_id', '=', self.salle.id)])}
        self.assertEqual(apres, avant)
        self.assertFalse(self._table(81), "une table supprimée ne revient pas")
        self.assertFalse(self._table(7).active)
        self.assertNotIn("La salle passe au plan de 81 tables", bilan)
        self.assertIn("salle : 79 tables.", bilan)

    # ------------------------------------------------------------------
    # Mise à niveau depuis la salle de 12 tables
    # ------------------------------------------------------------------

    def test_mise_a_niveau_depuis_12_tables_intactes(self):
        self._revenir_a_12_tables()
        anciennes = {numero: self._table(numero).id for numero in range(1, 13)}

        bilan = self._mettre_a_niveau()

        self.assertEqual(self._numeros(), list(range(1, 82)), "81 tables, aucun numéro en double")
        for numero in range(1, 82):
            table = self._table(numero)
            self.assertEqual(self._dessin(table), plan_salle.table_du_plan(numero),
                             "table %d" % numero)
        for numero, ancienne in anciennes.items():
            self.assertEqual(self._table(numero).id, ancienne,
                             "la table %d est replacée, pas recréée" % numero)
        self.assertIn("La salle passe au plan de 81 tables (une salle, tables 1 à 81) : 12 tables "
                      "d'origine replacées dans le nouveau plan.", bilan)
        self.assertIn("Créés cette fois : 69 tables.", bilan)
        self.assertIn("salle : 81 tables.", bilan)
        self.assertIn("Rechargez la caisse sur chaque tablette", bilan)
        self.assertIn('salle81:%d' % self.caisse.id,
                      self.env['ir.config_parameter'].sudo().get_param(REGISTRE))
        # Rejouée, la mise à niveau ne fait plus rien.
        avant = {t.id: self._dessin(t) for t in self.salle.table_ids}
        bilan = self._mettre_a_niveau()
        self.assertEqual({t.id: self._dessin(t) for t in self.salle.table_ids}, avant)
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
        renumerotee.table_number = 50
        self._table(11).unlink()
        self._table(12).unlink()
        terrasse = self.env['restaurant.floor'].create(
            {'name': "Terrasse", 'pos_config_ids': [(4, self.caisse.id)]})
        dehors = self.Tables.create({'table_number': 20, 'floor_id': terrasse.id, 'seats': 6,
                                     'position_h': 40, 'position_v': 40})
        temoins = deplacee | agrandie | ronde | archivee | renumerotee | dehors
        avant = {t.id: (self._dessin(t), t.table_number, t.active, t.floor_id.id) for t in temoins}

        bilan = self._mettre_a_niveau()

        self.assertEqual({t.id: (self._dessin(t), t.table_number, t.active, t.floor_id.id)
                          for t in temoins}, avant,
                         "aucune table modifiée par le client n'est touchée")
        numeros = self._numeros()
        self.assertEqual(len(numeros), len(set(numeros)), "jamais deux tables du même numéro")
        # 5, 11 et 12 ne reviennent pas ; 50 et 20 ne sont pas créées en double.
        self.assertEqual(numeros, [n for n in range(1, 82) if n not in (5, 11, 12)])
        self.assertEqual(self._table(50), renumerotee)
        self.assertFalse(self._table(20), "la table 20 est celle de la terrasse")
        # Les tables restées intactes sont replacées.
        for numero in (2, 4, 6, 8, 10):
            self.assertEqual(self._dessin(self._table(numero)), plan_salle.table_du_plan(numero),
                             "table %d" % numero)
        # Les nouvelles sont à leur place.
        for numero in (13, 49, 51, 81):
            self.assertEqual(self._dessin(self._table(numero)), plan_salle.table_du_plan(numero),
                             "table %d" % numero)
        self.assertIn("5 tables d'origine replacées dans le nouveau plan.", bilan)
        self.assertIn("Tables 1, 3, 7, 9, 20, 50 : créées ou modifiées par vous, elles sont "
                      "restées telles quelles", bilan)
        self.assertIn("Tables 5, 11, 12 : vous les aviez supprimées ou renumérotées, elles ne "
                      "sont pas recréées.", bilan)
        self.assertIn("Créés cette fois : 67 tables.", bilan)

    def test_table_avec_une_addition_ouverte_seulement_deplacee(self):
        self._revenir_a_12_tables()
        en_service = self._table(6)
        origine = plan_salle.table_d_origine(6)
        plan = plan_salle.table_du_plan(6)
        addition = self._ouvrir_une_addition(en_service)
        modifiee = self._table(4)
        modifiee.write({'position_h': 700})
        self._ouvrir_une_addition(modifiee)

        bilan = self._mettre_a_niveau()

        self.assertEqual(self._dessin(en_service),
                         dict(origine, position_h=plan['position_h'], position_v=plan['position_v']),
                         "seule la place change sur une table en service")
        self.assertEqual(self._dessin(modifiee), dict(plan_salle.table_d_origine(4), position_h=700),
                         "une table du client en service : rien du tout")
        self.assertEqual(addition.table_id, en_service)
        self.assertEqual(self._numeros(), list(range(1, 82)))
        self.assertIn("Table 6 : une addition y est ouverte, elle est seulement déplacée ; elle "
                      "prendra sa taille à la prochaine mise à niveau, ou par ce menu, une fois "
                      "l'addition réglée.", bilan)
        # Addition toujours ouverte : rien de plus.
        bilan = self._mettre_a_niveau()
        self.assertEqual(self._dessin(en_service)['width'], origine['width'])
        self.assertIn("Table 6 : une addition y est ouverte", bilan)
        # Addition réglée : la table prend sa taille.
        addition.state = 'paid'
        bilan = self._mettre_a_niveau()
        self.assertEqual(self._dessin(en_service), plan)
        self.assertIn("Table 6 : addition réglée, mise à la taille du plan.", bilan)
        # Et plus rien ensuite.
        bilan = self._mettre_a_niveau()
        self.assertNotIn("Table 6", bilan)

    def test_table_seulement_deplacee_puis_touchee_par_le_client(self):
        """Entre deux poses, le client a redimensionné la table en service :
        elle est à lui."""
        self._revenir_a_12_tables()
        table = self._table(2)
        addition = self._ouvrir_une_addition(table)
        self._mettre_a_niveau()
        table.width = 90
        addition.state = 'paid'
        avant = self._dessin(table)
        self._mettre_a_niveau()
        self.assertEqual(self._dessin(table), avant)

    def test_salle_ajoutee_par_le_client_qui_passe_devant(self):
        """Le client a ajouté une salle « Bar » : Odoo range les salles par
        nom, elle passe devant « Salle ». Les tables 13 à 81 vont quand même
        dans la salle qui porte les 12 tables du module, et celles-ci sont
        replacées ; la salle du client ne reçoit rien."""
        self._revenir_a_12_tables()
        bar = self.env['restaurant.floor'].create(
            {'name': "Bar", 'pos_config_ids': [(4, self.caisse.id)]})
        comptoir = self.Tables.create({'table_number': 90, 'floor_id': bar.id})
        self.caisse.invalidate_recordset(['floor_ids'])
        self.assertEqual(self.caisse.floor_ids[:1], bar, "la salle du client passe devant")

        bilan = self._mettre_a_niveau()

        self.assertEqual(bar.table_ids, comptoir, "rien n'est posé dans la salle du client")
        self.assertEqual(sorted(self.salle.table_ids.mapped('table_number')), list(range(1, 82)))
        for numero in (1, 12, 13, 81):
            self.assertEqual(self._dessin(self._table(numero)), plan_salle.table_du_plan(numero),
                             "table %d" % numero)
        self.assertIn("salle : 81 tables.", bilan)
        self.assertIn("12 tables d'origine replacées dans le nouveau plan.", bilan)
        self.assertNotIn("créées ou modifiées par vous", bilan)
        # Rejouée : la salle du module est toujours reconnue, rien ne change.
        avant = {t.id: self._dessin(t) for t in self.salle.table_ids | bar.table_ids}
        bilan = self._mettre_a_niveau()
        self.assertEqual({t.id: self._dessin(t) for t in self.salle.table_ids | bar.table_ids},
                         avant)
        self.assertIn("salle : 81 tables.", bilan)

    def test_caisse_sans_salle(self):
        """La salle a été retirée de la caisse avant le passage : une salle
        « Salle » de 81 tables est posée (sans les tables 1 à 12, déjà reçues
        et retirées par le client)."""
        self._revenir_a_12_tables()
        self.caisse.floor_ids = [(5, 0, 0)]
        self._mettre_a_niveau()
        salle = self.caisse.floor_ids
        self.assertEqual(len(salle), 1)
        self.assertEqual(salle.name, "Salle")
        self.assertEqual(sorted(salle.table_ids.mapped('table_number')), list(range(13, 82)))
