# -*- coding: utf-8 -*-
"""Le rapport avant fermeture (18.0.1.0.26 ; demande du Messager du
20/12/2026 : « Je veux le rapport complet avant fermeture : paiement, facture
ouverte mais pas fermée, bref le flow complet, car il y a eu beaucoup de
manquants »).

Une journée type, montants exacts, chaque addition par le chemin de la caisse
(``_commande_caisse``) ; caisse « Restaurant » à six modes : Espèces, Orange
Money, Mobile Money, Banque, Emporté (banque, « à compter à part »),
Ardoise (payer plus tard). Castel 1 000, Poulet DG 6 500, sans taxe.

Session 1 (fond 50 000, ouverte par Carine) :

=====  ==========================  =========  ==========================
table  addition                    payé       mode
=====  ==========================  =========  ==========================
1      4 Castel (Awa)              10 000     Espèces, 6 000 rendus
2      2 Castel (Moussa)           2 000      Mobile Money
3      2 Castel (Awa)              2 000      Orange Money
4      4 Castel (Moussa)           4 000      Banque
5      2 Castel (Awa)              2 000      Emporté
6      1 Poulet (Moussa)           6 500      Ardoise (Fanta, un client)
9      4 Castel (Awa)              10 000     Orange Money, 6 000 rendus
10     3 Poulet, 1 annulé (Paul)   13 000     Espèces
11     4 Castel → 1 sans code      1 000      Espèces
2      remboursement d'1 Castel    −1 000     Espèces (Fanta)
14     1 Castel offert (prix 0)    0          —
=====  ==========================  =========  ==========================

Ouvertes : table 8 (2 Poulet envoyés, 13 000), table 12 (1 Castel envoyé,
1 000) et son groupe 12B (1 Poulet envoyé, 6 500), table 15 (2 Castel non
envoyés, 2 000, dont 2 000 d'espèces déjà saisis). Entrée 5 000 (« Monnaie
apportée ») et sortie 10 000 (« Achat glace ») par Paul.

Attendu des espèces : 50 000 + 24 000 − 12 000 − 1 000 − 5 000 = 56 000.
"""
from datetime import timedelta
from uuid import uuid4

from odoo import fields
from odoo.exceptions import AccessError, UserError
from odoo.tests import tagged

from .common import Addition, RestaurantCommon


@tagged('post_install', '-at_install', 'aite_pos_restaurant')
class TestRapportFermeture(RestaurantCommon):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        Journal = cls.env['account.journal']

        def mode_banque(nom, code, **valeurs):
            journal = Journal.create({'name': nom, 'code': code, 'type': 'bank',
                                      'company_id': cls.company.id})
            return cls.bank_pm1.copy({'name': nom, 'journal_id': journal.id, **valeurs})

        cls.especes = cls.cash_pm1
        cls.om = mode_banque("Orange Money", 'AOM')
        cls.momo = mode_banque("Mobile Money", 'AMM')
        cls.banque = cls.bank_pm1
        cls.emporte = mode_banque("Emporté", 'AEM', aite_a_compter=True)
        cls.ardoise = cls.pay_later_pm
        if 'is_aite_credit' in cls.ardoise._fields:
            cls.ardoise.is_aite_credit = True
        cls.config.write({
            'payment_method_ids': [(6, 0, (cls.especes | cls.om | cls.momo | cls.banque
                                           | cls.emporte | cls.ardoise).ids)],
            'cash_control': True,
        })
        Table = cls.env['restaurant.table']
        salle = cls.config.floor_ids[:1]
        cls.tables = {7: cls.table_7, 12: cls.table_12}
        for numero in (1, 2, 3, 4, 5, 6, 8, 9, 10, 11, 14, 15, 20, 21):
            cls.tables[numero] = Table.create({'floor_id': salle.id, 'table_number': numero,
                                               'seats': 4})
        cls.client = cls.env['res.partner'].create({'name': "Client de l'ardoise"})
        cls.motif = cls.env.ref('aite_pos_restaurant.motif_erreur_saisie')
        Users = cls.env['res.users'].with_context(no_reset_password=True)
        cls.chef = Users.create({
            'name': "Chef de salle", 'login': 'aite_chef_rapport',
            'company_id': cls.company.id, 'company_ids': [(6, 0, cls.company.ids)],
            'groups_id': [(6, 0, [cls.env.ref('aite_pos_restaurant.group_lecture_rapports').id])],
        })
        cls.Rapport = cls.env['report.aite_pos_restaurant.rapport_fermeture']

    # ------------------------------------------------------------------
    # La journée
    # ------------------------------------------------------------------

    def _ouvrir(self, fond):
        self.config.with_user(self.compte_caisse).open_ui()
        session = self.config.current_session_id
        caisse = session.with_user(self.compte_caisse)
        self.assertNotIn('erreur', caisse.aite_ouvrir_caisse('3333'))
        caisse.set_opening_control(fond, None)
        return session

    def _table(self, numero, serveur, produits, envoyer=True, personnes=2):
        addition = Addition(self.tables[numero], personnes, serveur)
        self._commande_caisse(addition, serveur)
        for produit, quantite in produits:
            addition.ajouter(produit, quantite)
        if envoyer:
            addition.envoyer()
        self._commande_caisse(addition, serveur)
        return addition

    def _payer(self, addition, paiements, retour=0.0, employe=None, client=None, **en_plus):
        maintenant = fields.Datetime.to_string(fields.Datetime.now())
        lignes = [[0, 0, {'amount': montant, 'name': maintenant, 'payment_method_id': mode.id}]
                  for mode, montant in paiements]
        valeurs = {'payment_ids': lignes, 'amount_paid': sum(m for _p, m in paiements),
                   'amount_return': retour, **en_plus}
        if client:
            valeurs['partner_id'] = client.id
        commande = self._commande_caisse(addition, employe or self.carine,
                                         etat='paid' if 'state' not in en_plus else en_plus['state'],
                                         en_plus=valeurs)
        return commande

    def _journee(self):
        """La session 1 du docstring, encore ouverte. Rend la session et les
        additions utiles."""
        session = self._ouvrir(50000)
        castel, poulet = self.castel, self.poulet
        res = {'session': session}
        res['t1'] = self._payer(self._table(1, self.awa, [(castel, 4)]),
                                [(self.especes, 10000)], retour=6000)
        res['t2'] = self._payer(self._table(2, self.moussa, [(castel, 2)]), [(self.momo, 2000)])
        self._payer(self._table(3, self.awa, [(castel, 2)]), [(self.om, 2000)])
        self._payer(self._table(4, self.moussa, [(castel, 4)]), [(self.banque, 4000)])
        self._payer(self._table(5, self.awa, [(castel, 2)]), [(self.emporte, 2000)])
        res['t6'] = self._payer(self._table(6, self.moussa, [(poulet, 1)]),
                                [(self.ardoise, 6500)], employe=self.fanta, client=self.client)
        res['t9'] = self._payer(self._table(9, self.awa, [(castel, 4)]),
                                [(self.om, 10000)], retour=6000)
        # Table 10 : 3 Poulet envoyés, 1 annulé avec le code de Paul.
        a10 = self._table(10, self.awa, [(poulet, 3)])
        uuid = next(iter(a10.lignes))
        reponse = self.env['pos.order'].with_user(self.compte_caisse).aite_autoriser_annulation(
            a10.record.ids, [{'uuid': uuid, 'quantite': 1}], '4444', self.motif.id, False,
            self.awa.id, str(uuid4()), 'produit')
        self.assertNotIn('erreur', reponse)
        a10.changer(uuid, 2)
        for entree in a10.preparation['lines'].values():
            if entree.get('uuid') == uuid:
                entree['quantity'] = 2
        self._commande_caisse(a10, self.awa)
        self._payer(a10, [(self.especes, 13000)])
        # Table 11 : 4 Castel envoyés, ramenés à 1 sans code.
        a11 = self._table(11, self.moussa, [(castel, 4)])
        a11.changer(next(iter(a11.lignes)), 1)
        self._commande_caisse(a11, self.moussa)
        self._payer(a11, [(self.especes, 1000)])
        # Remboursement d'un Castel de la table 2, en espèces, par Fanta.
        remb = Addition(None, 0, self.fanta)
        uuid_r = remb.ajouter(castel, -1)
        res['remb'] = self._commande_caisse(
            remb, self.fanta, etat='paid', en_plus={
                'payment_ids': [[0, 0, {'amount': -1000, 'payment_method_id': self.especes.id,
                                        'name': fields.Datetime.to_string(fields.Datetime.now())}]],
                'amount_paid': -1000, 'amount_total': -1000},
            en_plus_lignes={'refunded_orderline_id': res['t2'].lines[:1].id})
        self.assertTrue(uuid_r)
        # Table 14 : un Castel offert (prix 0).
        a14 = self._table(14, self.awa, [(castel, 1)])
        res['t14'] = self._commande_caisse(
            a14, self.carine, etat='paid',
            en_plus={'amount_total': 0.0, 'amount_paid': 0.0},
            en_plus_lignes={'price_unit': 0.0, 'price_subtotal': 0.0,
                            'price_subtotal_incl': 0.0})
        # Ouvertes
        self._table(8, self.awa, [(poulet, 2)])
        a12 = self._table(12, self.moussa, [(castel, 1)])
        groupe = Addition(None, 0, self.moussa, nom="12B")
        groupe.valeurs.update(aite_table_groupe_id=self.table_12.id,
                              aite_origine_uuid=a12.uuid, aite_groupe_uuid=groupe.uuid)
        groupe.ajouter(poulet, 1)
        groupe.envoyer()
        res['groupe'] = self._commande_caisse(groupe, self.moussa)
        a15 = self._table(15, self.awa, [(castel, 2)], envoyer=False)
        res['t15'] = self._payer(a15, [(self.especes, 2000)], state='draft')
        # Espèces
        caisse = session.with_user(self.compte_caisse)
        caisse.try_cash_in_out('in', 5000, "Monnaie apportée",
                               {'translatedType': 'in', 'employee_id': self.paul.id})
        caisse.try_cash_in_out('out', 10000, "Achat glace",
                               {'translatedType': 'out', 'employee_id': self.paul.id})
        return res

    def _donnees(self, session, **kwargs):
        return self.Rapport._aite_donnees_fermeture(session, **kwargs)

    def _mode(self, donnees, mode):
        return next(m for m in donnees['modes'] if m['id'] == mode.id)

    def _point(self, donnees, cle):
        return next((p for p in donnees['points'] if p['cle'] == cle), None)

    def _fermer(self, session, compte, ecarts=()):
        caisse = session.with_user(self.compte_caisse)
        self.assertNotIn('erreur', caisse.aite_fermer_caisse('4444'))
        ouvertes = session.order_ids.filtered(lambda o: o.state == 'draft')
        if ouvertes:
            reponse = self.env['pos.order'].with_user(self.compte_caisse) \
                .aite_autoriser_annulation(ouvertes.ids, False, '4444', self.motif.id, False,
                                           self.paul.id, str(uuid4()), 'fermeture')
            self.assertNotIn('erreur', reponse)
            ouvertes.with_user(self.compte_caisse).action_pos_order_cancel()
        self.assertTrue(caisse.post_closing_cash_details(compte)['successful'])
        caisse.update_closing_control_state_session("Fin du service")
        self.assertTrue(caisse.close_session_from_ui(
            [[mode.id, ecart] for mode, ecart in ecarts])['successful'])
        self.assertEqual(session.state, 'closed')

    # ------------------------------------------------------------------
    # Avant fermeture
    # ------------------------------------------------------------------

    def test_avant_fermeture_les_montants_exacts(self):
        res = self._journee()
        session = res['session']
        d = self._donnees(session)
        self.assertEqual(d['etat'], 'avant')
        self.assertEqual(d['etat_libelle'], "AVANT FERMETURE (provisoire)")
        self.assertEqual(d['ouverte_par'], "Carine")
        self.assertEqual(d['ca'], 37500)
        self.assertEqual(d['tickets'], 10)
        self.assertEqual(d['remboursements_total'], -1000)
        attendus = {self.especes: (11000, 4), self.om: (12000, 2), self.momo: (2000, 1),
                    self.banque: (4000, 1), self.emporte: (2000, 1), self.ardoise: (6500, 1)}
        for mode, (montant, nombre) in attendus.items():
            ligne = self._mode(d, mode)
            self.assertEqual((ligne['montant'], ligne['nombre']), (montant, nombre), mode.name)
        self.assertEqual(self._mode(d, self.emporte)['nature'], 'a_compter')
        self.assertEqual(self._mode(d, self.om)['nature'], 'a_rapprocher')
        self.assertEqual(self._mode(d, self.ardoise)['nature'], 'ardoise')
        self.assertEqual(d['encaisse'], 31000)
        cash = d['cash']
        self.assertEqual((cash['fond'], cash['encaissements'], cash['monnaie'],
                          cash['remboursements'], cash['total_mouvements'], cash['attendu']),
                         (50000, 24000, -12000, -1000, -5000, 56000))
        self.assertEqual([(m['sens'], m['motif'], m['employe'], m['montant'])
                          for m in cash['mouvements']],
                         [("Entrée", "Monnaie apportée", "Paul", 5000),
                          ("Sortie", "Achat glace", "Paul", -10000)])
        self.assertIs(cash['compte'], False)
        # L'attendu est celui de la fenêtre de fermeture d'Odoo.
        controle = session.with_user(self.compte_caisse).get_closing_control_data()
        self.assertEqual(controle['default_cash_details']['amount'], cash['attendu'])
        # Additions ouvertes
        ouvertes = {o['table']: o for o in d['ouvertes']}
        self.assertEqual(set(ouvertes), {'8', '12', '12B (groupe, table 12)', '15'})
        self.assertEqual(ouvertes['8']['montant'], 13000)
        self.assertTrue(ouvertes['8']['envoyee'])
        self.assertEqual(ouvertes['8']['montant_envoye'], 13000)
        self.assertEqual(ouvertes['8']['serveur'], "Awa")
        self.assertEqual(ouvertes['12B (groupe, table 12)']['montant'], 6500)
        self.assertFalse(ouvertes['15']['envoyee'])
        self.assertEqual(ouvertes['15']['paye'], 2000)
        self.assertEqual((d['ouvertes_total'], d['ouvertes_envoyees']), (22500, 3))
        # Annulations
        self.assertEqual([(a['produit'], a['montant'], a['type'], a['autorisee_par'],
                           a['demandee_par']) for a in d['annulations']],
                         [("Poulet DG", 6500, 'produit', "Paul", "Awa"),
                          ("Castel", 3000, 'retrait_sans_code', '', "Moussa")])
        self.assertEqual(d['annulations_total'], 9500)
        self.assertEqual(d['annulations'][0]['motif'], self.motif.name)
        # Remboursement, offert, ticket à 0
        self.assertEqual(len(d['remboursements']), 1)
        self.assertEqual(d['remboursements'][0]['origine'], res['t2'].name)
        self.assertEqual(d['remboursements'][0]['par'], "Fanta")
        self.assertEqual([(o['produit'], o['montant']) for o in d['offerts']], [("Castel", 1000)])
        self.assertEqual(len(d['tickets_zero']), 1)
        self.assertEqual([m['montant'] for m in d['monnaies']], [6000])
        # Par serveur
        serveurs = {s['nom']: s for s in d['par_serveur']}
        self.assertEqual(serveurs['Awa']['ouvertes'], 2)
        self.assertEqual(serveurs['Awa']['ouvertes_montant'], 15000)
        self.assertEqual(serveurs['Moussa']['ouvertes'], 2)
        self.assertEqual(serveurs['Moussa']['ouvertes_montant'], 7500)
        # Points à contrôler
        attendus = {'ouvertes': (22500, 4), 'monnaie_hors_especes': (6000, 1),
                    'sans_code': (3000, 1), 'sorties': (-10000, 1), 'prix': (1000, 1),
                    'tickets_zero': (0, 1), 'remboursements': (-1000, 1)}
        for cle, (montant, nombre) in attendus.items():
            point = self._point(d, cle)
            self.assertTrue(point, cle)
            self.assertEqual((point['montant'], point['nombre']), (montant, nombre), cle)
        self.assertEqual([p['nom'] for p in d['a_compter']], ["Emporté"])
        self.assertEqual(self._point(d, 'a_compter')['montant'], 2000)
        self.assertEqual(d['points'][0]['cle'], 'ouvertes', "le plus gros manquant possible d'abord")
        self.assertFalse(self._point(d, 'ecart_comptage'))
        self.assertFalse(self._point(d, 'sans_envoi'), "aucune addition annulée")
        # Écartés du lot par le client (20/12/2026) : ni écart maximum, ni
        # fond d'ouverture parmi les points à contrôler.
        self.assertFalse(self._point(d, 'sans_ecart_maximum'))
        self.assertFalse(self._point(d, 'ecart_ouverture'))
        self.assertFalse(self._point(d, 'paiements_annules'))
        # Le mode réellement concerné, pas une liste écrite en dur.
        self.assertIn("au-delà du dû sur Orange Money :",
                      self._point(d, 'monnaie_hors_especes')['detail'])

    def test_l_ardoise_de_la_session(self):
        res = self._journee()
        d = self._donnees(res['session'])
        if 'aite.pos.credit' not in self.env:
            self.assertFalse(d['ardoise'], "sans aite_pos_credit, pas de rubrique")
            return
        credit = self.env['aite.pos.credit'].search([('order_id', '=', res['t6'].id)])
        self.assertEqual(credit.amount_total, 6500)
        reglement = self.env['aite.pos.credit.payment'].create(
            {'credit_id': credit.id, 'amount': 1000, 'method': 'cash'})
        # Saisi pendant la session (dans un test, la date de création est
        # celle du début de la transaction, avant l'ouverture).
        self.env.cr.execute("UPDATE aite_pos_credit_payment SET create_date = %s WHERE id = %s",
                            (res['session'].start_at, reglement.id))
        reglement.invalidate_recordset(['create_date'])
        d = self._donnees(res['session'])
        self.assertEqual([(a['client'], a['montant']) for a in d['ardoise']['ardoises']],
                         [("Client de l'ardoise", 6500)])
        self.assertEqual(d['ardoise']['total_reglements'], 1000)
        self.assertEqual(self._point(d, 'ardoises_especes')['montant'], 1000)

    def test_ventes_du_jour_attendu_avant_fermeture(self):
        """« Ventes du jour » d'Odoo annonçait 61 000 (sans les mouvements) :
        l'attendu avant fermeture est maintenant celui de la fenêtre."""
        res = self._journee()
        donnees = self.env['report.point_of_sale.report_saledetails'].with_user(
            self.compte_manager).get_sale_details(False, False, False, [res['session'].id])
        especes = next(p for p in donnees['payments'] if p.get('cash'))
        self.assertEqual(especes['final_count'], 56000)

    # ------------------------------------------------------------------
    # Fermée, session suivante
    # ------------------------------------------------------------------

    def test_apres_fermeture_compte_et_ecart(self):
        res = self._journee()
        session = res['session']
        attendu = self._donnees(session)['cash']['attendu']
        self._fermer(session, attendu - 7000, ecarts=[(self.emporte, -500)])
        d = self._donnees(session)
        self.assertEqual(d['etat'], 'fermee')
        self.assertEqual(d['etat_libelle'], "SESSION FERMÉE")
        self.assertEqual(d['fermee_par'], "Paul")
        self.assertEqual((d['cash']['attendu'], d['cash']['compte'], d['cash']['ecart']),
                         (56000, 49000, -7000))
        emporte = self._mode(d, self.emporte)
        self.assertEqual((emporte['compte'], emporte['ecart'], emporte['pre_rempli']),
                         (1500, -500, False))
        om = self._mode(d, self.om)
        self.assertEqual((om['compte'], om['ecart'], om['pre_rempli']), (12000, 0, True))
        self.assertEqual(self._point(d, 'ecart_comptage')['montant'], -7000)
        # « Annuler ces tables » : les envoyées tracées « à la fermeture », la
        # table 15 (rien d'envoyé) « Annulée sans envoi » avec le même code
        # et le même motif (décision du 20/12/2026).
        self.assertEqual(self._point(d, 'fermeture')['montant'], 13000 + 1000 + 6500)
        self.assertEqual((self._point(d, 'sans_envoi')['montant'],
                          self._point(d, 'sans_envoi')['nombre']), (2000, 1))
        sans_envoi = [a for a in d['annulations'] if a['type'] == 'sans_envoi']
        self.assertEqual([(a['table'], a['quantite'], a['montant'], a['autorisee_par'],
                           a['serveur'], a['motif']) for a in sans_envoi],
                         [("15", "2", 2000, "Paul", "Awa", self.motif.name)])
        self.assertFalse(self._point(d, 'sans_trace'))
        self.assertFalse(d['ouvertes'])
        # Les 2 000 d'espèces saisis sur la table 15, annulée à la fermeture :
        # dans aucune vente, montrés (contrôle du 20/12/2026).
        self.assertEqual([(p['table'], p['mode'], p['montant'], p['serveur'])
                          for p in d['paiements_annules']],
                         [("15", self.especes.name, 2000, "Awa")])
        point = self._point(d, 'paiements_annules')
        self.assertEqual((point['montant'], point['nombre'], point['gravite']),
                         (2000, 1, 'manque'))
        self.assertIn("en espèces, hors de l'attendu du tiroir", point['detail'])
        # Les mouvements restent les deux de la caisse (pas les lignes de clôture).
        self.assertEqual(d['cash']['total_mouvements'], -5000)
        # Le titre d'une session fermée.
        html = self.env['ir.actions.report'].with_user(self.compte_manager)._render_qweb_html(
            'aite_pos_restaurant.action_rapport_fermeture', session.ids)[0].decode()
        self.assertIn('<div class="aite-rf-titre">Rapport de fermeture</div>', html)
        self.assertIn('data-aite="paiements_annules_total"', html)
        # Le nom du fichier suit l'état de la session.
        nom = self.env.ref('aite_pos_restaurant.action_rapport_fermeture_pdf').print_report_name
        self.assertTrue(nom.startswith("'%s - %s' % ('Rapport de fermeture' if object.state"))

    def test_session_suivante_precedente_et_ecart_d_ouverture(self):
        res = self._journee()
        session = res['session']
        self._fermer(session, 49000)
        s2 = self._ouvrir(40000)
        # Une vente faite avant l'ouverture (tablette restée hors ligne).
        avant = (s2.start_at - timedelta(hours=1)).strftime('%Y-%m-%d %H:%M:%S')
        a20 = Addition(self.tables[20], 2, self.awa)
        a20.ajouter(self.castel, 1)
        self._payer(a20, [(self.especes, 1000)], date_order=avant)
        # Encaissée par un serveur (hors droits).
        a21 = self._table(21, self.awa, [(self.castel, 1)])
        commande = self._payer(a21, [(self.especes, 1000)], employe=self.awa)
        self.assertEqual(commande.aite_encaissee_par_id, self.awa)
        d = self._donnees(s2)
        self.assertEqual(d['precedente']['nom'], session.name)
        self.assertEqual(d['precedente']['ecart'], -7000)
        self.assertEqual(d['precedente']['fermee_par'], "Paul")
        # Écrit dans la rubrique « Session précédente », pas un point à
        # contrôler (décision du 20/12/2026).
        self.assertEqual(d['ecart_ouverture'], -9000)
        self.assertFalse(self._point(d, 'ecart_ouverture'))
        self.assertEqual(self._point(d, 'avant_ouverture')['montant'], 1000)
        self.assertEqual(self._point(d, 'hors_droits')['montant'], 1000)
        self.assertEqual(d['cash']['attendu'], 42000)

    # ------------------------------------------------------------------
    # La requête de la caisse, les droits, la gestion
    # ------------------------------------------------------------------

    def test_la_requete_de_la_caisse_et_les_droits(self):
        res = self._journee()
        caisse = res['session'].with_user(self.compte_caisse)
        refus = "Seuls le chef de salle et le manager sortent le rapport avant fermeture."
        self.assertEqual(caisse.aite_rapport_fermeture('1111'), {'erreur': refus})
        self.assertEqual(caisse.aite_rapport_fermeture('3333'), {'erreur': refus})
        self.assertEqual(caisse.aite_rapport_fermeture('0000'),
                         {'erreur': "Code inconnu. Retapez votre code."})
        code_requis = {'erreur': "Tapez le code d'un chef de salle ou du manager.",
                       'code_requis': True}
        self.assertEqual(caisse.aite_rapport_fermeture(False), code_requis)
        for code in ('4444', '5555'):
            reponse = caisse.aite_rapport_fermeture(code, 2)
            self.assertEqual(reponse['session'], res['session'].name)
            for attendu in ('data-aite="attendu"', 'data-aite-point="ouvertes"',
                            'data-aite="en_attente"', 'AVANT FERMETURE', 'aite-rf-ouverte'):
                self.assertIn(attendu, reponse['html'])
        # Le code de la personne qui ferme sert, sans le retaper.
        caisse.aite_fermer_caisse('4444')
        self.assertIn('html', caisse.aite_rapport_fermeture(False))
        # Pas au-delà d'une heure (contrôle du 20/12/2026 : une autorisation
        # restée d'une fenêtre quittée servait sans limite) : la caisse
        # demande alors le code.
        self.env.flush_all()
        self.env.cr.execute(
            "UPDATE pos_session SET aite_autorisation_le = now() at time zone 'UTC' "
            "- interval '2 hours' WHERE id = %s", (res['session'].id,))
        res['session'].invalidate_recordset(['aite_autorisation_le'])
        self.assertEqual(caisse.aite_rapport_fermeture(False), code_requis)
        self.assertIn('html', caisse.aite_rapport_fermeture('4444'))
        caisse.aite_abandonner_code()
        self.assertEqual(caisse.aite_rapport_fermeture(False), code_requis)
        # Un code d'une autre société n'est pas reconnu.
        autre = self.env['res.company'].create({'name': "Autre restaurant"})
        self.env['hr.employee'].create({'name': "Chef ailleurs", 'pin': '6666',
                                        'aite_niveau_caisse': 'manager',
                                        'company_id': autre.id})
        self.assertIn('erreur', caisse.aite_rapport_fermeture('6666'))

    def test_caisse_hors_service_a_table(self):
        self.config.aite_mode_restaurant = False
        session = self._ouvrir_session()
        with self.assertRaises(UserError):
            session.with_user(self.compte_caisse).aite_rapport_fermeture('4444')

    def test_la_gestion_et_le_chef_de_salle(self):
        res = self._journee()
        session = res['session']
        Rapports = self.env['ir.actions.report']
        # Le manager, depuis la fiche de session.
        action = session.with_user(self.compte_manager).action_aite_rapport_fermeture()
        self.assertEqual(action['report_name'], 'aite_pos_restaurant.rapport_fermeture')
        # Jamais l'assistant d'agencement des documents d'Odoo, même pour un
        # administrateur dont la société n'a pas choisi de mise en page.
        self.env.company.external_report_layout_id = False
        for methode in ('action_aite_rapport_fermeture', 'action_aite_rapport_fermeture_pdf'):
            action = getattr(session, methode)()
            self.assertEqual(action['type'], 'ir.actions.report', methode)
            self.assertTrue(action['context'].get('discard_logo_check'), methode)
        html = Rapports.with_user(self.compte_manager)._render_qweb_html(
            'aite_pos_restaurant.action_rapport_fermeture', session.ids)[0]
        self.assertIn(b'data-aite="attendu"', html)
        # Le chef de salle, sans aucun droit sur la caisse : par l'assistant.
        self.assertFalse(self.chef.has_group('point_of_sale.group_pos_user'))
        choix = self.env['aite.rapport.fermeture.choix'].with_user(self.chef).create({})
        self.assertEqual(choix.session, str(session.id), "la session ouverte d'abord")
        action = choix.action_voir()
        html = Rapports.with_user(self.chef)._render_qweb_html(
            'aite_pos_restaurant.action_rapport_fermeture', None, data=action['data'])[0]
        self.assertIn(b'data-aite="attendu"', html)
        # Le compte de la caisse ne lit pas le rapport par la gestion.
        with self.assertRaises(AccessError):
            self.Rapport.with_user(self.compte_caisse)._get_report_values(session.ids)
        # Une session d'une autre société n'est pas rendue.
        autre = self.env['res.company'].create({'name': "Autre restaurant"})
        valeurs = self.Rapport.with_user(self.compte_manager).with_context(
            allowed_company_ids=[self.company.id])._get_report_values(session.ids)
        self.assertEqual(valeurs['docs'], session)
        self.assertTrue(autre)

    def test_le_pdf_de_80_mm(self):
        rapport = self.env.ref('aite_pos_restaurant.action_rapport_fermeture_pdf')
        self.assertEqual(rapport.report_type, 'qweb-pdf')
        self.assertEqual(rapport.paperformat_id.page_width, 80)
        self.assertEqual(rapport.binding_model_id.model, 'pos.session')

    # ------------------------------------------------------------------
    # Contrôle du 20/12/2026
    # ------------------------------------------------------------------

    def test_les_montants_s_ecrivent_sans_double_signe(self):
        """« − Monnaie rendue » s'écrit 12 000, pas -12 000 : une caissière
        qui retranche au crayon ne doit pas ajouter."""
        res = self._journee()
        html = str(self.Rapport._aite_rendre(res['session']))
        ligne = html.split('data-aite="monnaie"', 1)[1].split('</td>', 1)[0]
        self.assertIn("12", ligne)
        self.assertNotIn("-", ligne)
        self.assertNotIn("(s)", html)

    def test_pdf_lignes_insecables(self):
        """PDF : chaque ligne est un petit tableau en ligne (insécable avec
        wkhtmltopdf sans Qt patché) ; l'écran de la caisse garde ses
        tableaux."""
        res = self._journee()
        pdf_html = self.env['ir.actions.report']._render_qweb_html(
            'aite_pos_restaurant.action_rapport_fermeture_pdf', res['session'].ids,
            data={'report_type': 'pdf'})[0]
        self.assertIn(b"inline-table", pdf_html)
        self.assertNotIn("inline-table", str(self.Rapport._aite_rendre(res['session'])))

    def test_remise_et_prix_baisse_toutes_taxes_comprises(self):
        """Un produit vendu hors taxe (TVA 19,25 %) : la remise de 10 % sur
        1 000 HT vaut 119,25 TTC, comme le reste du rapport."""
        tva = self.env['account.tax'].create({
            'name': "TVA rapport 19,25", 'amount': 19.25, 'amount_type': 'percent',
            'price_include': False, 'company_id': self.company.id})
        jus = self.env['product.product'].create({
            'name': "Jus taxé", 'type': 'consu', 'available_in_pos': True,
            'list_price': 1000.0, 'taxes_id': [(6, 0, tva.ids)]})
        session = self._ouvrir(10000)
        addition = Addition(self.tables[1], 2, self.awa)
        addition.ajouter(jus, 1)
        self._commande_caisse(addition, self.carine, etat='paid', en_plus={
            'payment_ids': [[0, 0, {'amount': 1073.25, 'payment_method_id': self.especes.id,
                                    'name': fields.Datetime.to_string(fields.Datetime.now())}]],
            'amount_paid': 1073.25, 'amount_total': 1073.25, 'amount_tax': 173.25,
        }, en_plus_lignes={'discount': 10.0, 'tax_ids': [(6, 0, tva.ids)],
                           'price_subtotal': 900.0, 'price_subtotal_incl': 1073.25})
        addition = Addition(self.tables[2], 2, self.awa)
        addition.ajouter(jus, 2)
        self._commande_caisse(addition, self.carine, etat='paid', en_plus={
            'payment_ids': [[0, 0, {'amount': 1908.0, 'payment_method_id': self.especes.id,
                                    'name': fields.Datetime.to_string(fields.Datetime.now())}]],
            'amount_paid': 1908.0, 'amount_total': 1908.0, 'amount_tax': 308.0,
        }, en_plus_lignes={'price_unit': 800.0, 'tax_ids': [(6, 0, tva.ids)],
                           'price_subtotal': 1600.0, 'price_subtotal_incl': 1908.0})
        d = self._donnees(session)
        self.assertEqual([(r['produit'], r['montant']) for r in d['remises']],
                         [("Jus taxé", 119.25)])
        self.assertEqual([(r['produit'], r['montant']) for r in d['prix_baisses']],
                         [("Jus taxé", 477.0)])

    def test_ventes_du_jour_sans_vente_en_especes(self):
        """Session sans vente en espèces : Odoo partait du compté de la
        session précédente ; avant la clôture, c'est le fond plus les
        mouvements, comme la fenêtre de fermeture."""
        res = self._journee()
        self._fermer(res['session'], 49000)
        s2 = self._ouvrir(25000)
        self._payer(self._table(1, self.awa, [(self.castel, 2)]), [(self.om, 2000)])
        s2.with_user(self.compte_caisse).try_cash_in_out(
            'out', 4000, "Achat pain", {'translatedType': 'out', 'employee_id': self.paul.id})
        donnees = self.env['report.point_of_sale.report_saledetails'].with_user(
            self.compte_manager).get_sale_details(False, False, False, [s2.id])
        ligne = next(p for p in donnees['payments']
                     if 'cash' not in p and p.get('session') == s2.id)
        self.assertEqual(ligne['final_count'], 21000)
        self.assertEqual([m['amount'] for m in ligne['cash_moves']], [25000, -4000])
        self.assertEqual(self._donnees(s2)['cash']['attendu'], 21000)
