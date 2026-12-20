# -*- coding: utf-8 -*-
"""L'ardoise d'une session de caisse (18.0.2.0.10) :
``pos.session.aite_ardoises_de_la_session``, lue par le « Rapport avant
fermeture » d'aite_pos_restaurant (sans dépendance)."""
from odoo.tests import tagged

from .common import ArdoiseCaisseCommon


@tagged('post_install', '-at_install', 'aite_credit')
class TestArdoisesDeLaSession(ArdoiseCaisseCommon):

    def _saisi_pendant_la_session(self, reglement):
        # Dans un test, la date de création est celle du début de la
        # transaction, avant l'ouverture de la session.
        self.env.cr.execute("UPDATE aite_pos_credit_payment SET create_date = %s WHERE id = %s",
                            (self.session.start_at, reglement.id))
        reglement.invalidate_recordset(['create_date'])

    def test_ardoises_et_reglements_de_la_session(self):
        commande, _uuid = self._synchroniser('paid', total=6500.0)
        ardoise = self._ardoises(commande)
        self.assertEqual(ardoise.amount_total, 6500)
        especes = self._repay(ardoise, 1000, 'cash')
        momo = self._repay(ardoise, 2000, 'mtn')
        self._saisi_pendant_la_session(especes)
        self._saisi_pendant_la_session(momo)
        hors_session = self._repay(self._credit(3000), 500, 'cash')  # avant l'ouverture
        self.env.cr.execute(
            "UPDATE aite_pos_credit_payment SET create_date = %s - interval '1 hour' WHERE id = %s",
            (self.session.start_at, hors_session.id))
        hors_session.invalidate_recordset(['create_date'])
        resume = self.session.aite_ardoises_de_la_session()
        self.assertEqual(resume['ardoises'], [{
            'client': self.client_a.display_name, 'addition': commande.name, 'montant': 6500}])
        self.assertEqual(resume['total_ardoises'], 6500)
        self.assertEqual([(r['montant'], r['moyen']) for r in resume['reglements']],
                         [(1000, "Espèces"), (2000, "MTN Mobile Money")])
        self.assertEqual(resume['total_reglements'], 3000)
        self.assertEqual((resume['reglements_especes'], resume['reglements_especes_nombre']),
                         (1000, 1))

    def test_une_addition_ouverte_n_est_pas_une_ardoise(self):
        self._synchroniser('draft', total=6500.0)
        resume = self.session.aite_ardoises_de_la_session()
        self.assertEqual((resume['ardoises'], resume['total_ardoises']), ([], 0))

    def test_deux_caisses_ouvertes_un_reglement_compte_une_fois(self):
        """Contrôle du 20/12/2026 : avec deux caisses ouvertes en même temps
        (restaurant et bar), un règlement d'ardoise était compté dans les
        deux rapports. Il va à la caisse de l'ardoise ; un règlement d'une
        ardoise sans caisse (module Ventes), à la plus ancienne session
        ouverte."""
        bar = self.env['pos.config'].create({
            'name': "Bar test ardoise",
            'payment_method_ids': [(6, 0, self.method_credit.ids)],
        })
        bar.open_ui()
        session_bar = bar.current_session_id
        session_bar.set_opening_control(0, None)
        self.env.cr.execute("UPDATE pos_session SET start_at = %s WHERE id = %s",
                            (self.session.start_at, session_bar.id))
        session_bar.invalidate_recordset(['start_at'])
        commande, _uuid = self._synchroniser('paid', total=6500.0)
        de_la_caisse = self._repay(self._ardoises(commande), 1000, 'cash')
        sans_caisse = self._repay(self._credit(3000), 500, 'cash')
        self._saisi_pendant_la_session(de_la_caisse)
        self._saisi_pendant_la_session(sans_caisse)
        resto = self.session.aite_ardoises_de_la_session()
        self.assertEqual(sorted(r['montant'] for r in resto['reglements']), [500, 1000])
        self.assertEqual((resto['reglements_especes'], resto['reglements_especes_nombre']),
                         (1500, 2))
        bar_resume = session_bar.aite_ardoises_de_la_session()
        self.assertEqual((bar_resume['reglements'], bar_resume['total_reglements'],
                          bar_resume['reglements_especes_nombre']), ([], 0, 0))
