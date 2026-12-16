# -*- coding: utf-8 -*-
"""Plusieurs groupes sur une même table (demande du Messager : « sur une
table, deux groupes qui consomment et peuvent avoir deux factures
séparées »).

Le premier groupe est l'addition de la table (« 12 »). Un autre groupe est une
addition SANS table, nommée « 12B », qui garde sa table dans « Table du
groupe » (``aite_table_groupe_id``). Ici, ce que le serveur fait de ces
additions : les champs du groupe, son heure, les journaux, les rapports, la
fermeture, le réglage. Ce que fait la caisse (le bouton, la fenêtre « quel
groupe ? », le plan) est joué par les tours (``TestToursGroupes``).
"""
from datetime import timedelta
from uuid import uuid4

from lxml import etree

from odoo import fields
from odoo.exceptions import UserError
from odoo.tests import tagged
from odoo.tools.safe_eval import safe_eval

from .common import Addition, RestaurantCommon


@tagged('post_install', '-at_install', 'aite_pos_restaurant')
class TestGroupes(RestaurantCommon):

    def setUp(self):
        super().setUp()
        self.session = self._ouvrir_session()
        self.especes = self.config.payment_method_ids.filtered('is_cash_count')[:1]

    # ------------------------------------------------------------------
    # Aides
    # ------------------------------------------------------------------

    def _table(self, table=None, personnes=4, produits=((None, 2),)):
        """La table 12 ouverte par Awa (4 personnes, 2 Castel envoyées)."""
        addition = Addition(table or self.table_12, personnes, self.awa)
        for produit, quantite in produits:
            addition.ajouter(produit or self.castel, quantite)
        if produits:
            addition.envoyer()
        return addition, self._commande_caisse(addition, self.awa)

    def _groupe(self, origine, table=None, nom="12B", produits=((None, 1),), employe=None):
        """Ce que pose « Nouveau groupe à cette table » : une addition sans
        table, à ce nom, 0 personne, liée à la table ; son origine est
        l'addition affichée, sa clé de groupe est son propre identifiant.
        Elle n'arrive sur le serveur qu'avec son premier produit."""
        groupe = Addition(None, 0, self.awa, nom=nom)
        groupe.valeurs.update(
            aite_table_groupe_id=(table or self.table_12).id,
            aite_origine_uuid=origine.uuid,
            aite_groupe_uuid=groupe.uuid,
        )
        for produit, quantite in produits:
            groupe.ajouter(produit or self.poulet, quantite)
        groupe.envoyer()
        return groupe, self._commande_caisse(groupe, employe or self.awa)

    def _payer(self, addition, employe=None):
        return self._commande_caisse(addition, employe or self.carine, etat='paid',
                                     payer=self.especes)

    def _rapport(self):
        """« Personnes et tables », lu par le manager sur la session du
        test : (tables, personnes, ventes sans table, articles, total)."""
        action = self.env.ref('aite_pos_restaurant.action_personnes_tables')
        domaine = safe_eval(action.domain or '[]') + [('session_id', '=', self.session.id)]
        ligne = self.env['pos.order'].with_user(self.compte_manager).read_group(
            domaine, ['aite_tables:sum', 'aite_personnes:sum', 'aite_sans_table:sum',
                      'aite_articles:sum', 'amount_total:sum'], [], lazy=False)[0]
        return (ligne['aite_tables'], ligne['aite_personnes'], ligne['aite_sans_table'],
                ligne['aite_articles'], ligne['amount_total'])

    def _notes(self, commande):
        return " ".join(commande.message_ids.mapped(lambda m: m.body or ''))

    # ------------------------------------------------------------------
    # Deux additions, une seule table
    # ------------------------------------------------------------------

    def test_un_groupe_ne_touche_pas_l_addition_de_la_table(self):
        addition, table = self._table()
        groupe, commande = self._groupe(table)
        self.assertNotEqual(commande, table, "deux additions sur le serveur")
        self.assertFalse(commande.table_id, "le groupe n'a pas de table à lui")
        self.assertEqual(commande.aite_table_groupe_id, self.table_12)
        self.assertEqual(commande.floating_order_name, "12B")
        self.assertEqual(commande.aite_origine_uuid, table.uuid)
        self.assertEqual(commande.aite_groupe_uuid, commande.uuid,
                         "sa clé de groupe est la sienne, pas celle de la table")
        self.assertEqual(commande.aite_ouverte_par_id, self.awa)
        self.assertTrue(commande._aite_est_un_groupe())
        self.assertFalse(table._aite_est_un_groupe())
        self.assertEqual(commande.lines.mapped('product_id'), self.poulet)
        # L'addition de la table est intacte, et le reste quand elle est
        # renvoyée après le groupe.
        self.assertEqual(table.lines.mapped('product_id'), self.castel)
        self.assertEqual(table.lines.mapped('qty'), [2])
        addition.ajouter(self.castel, 1)
        self._commande_caisse(addition, self.awa)
        self.assertEqual(sorted(table.lines.mapped('qty')), [1, 2])
        self.assertEqual(commande.lines.mapped('qty'), [1])
        self.assertEqual(table.amount_total, 3000.0)
        self.assertEqual(commande.amount_total, 6500.0)
        self.assertEqual((table.state, commande.state), ('draft', 'draft'))

    def test_deux_additions_sur_la_meme_table_se_confondent(self):
        """Garde-fou : pourquoi un groupe n'a pas de table. Odoo retrouve
        l'addition en cours d'une table par sa table (``_get_open_order``) :
        une seconde addition posée sur la même table n'est pas créée, elle
        est écrite dans la première."""
        _addition, table = self._table()
        seconde = Addition(self.table_12, 2, self.awa)
        seconde.ajouter(self.poulet, 1)
        # La caisse envoie toujours le jeton d'accès de son addition.
        commande = self._commande_caisse(seconde, self.awa,
                                         en_plus={'access_token': str(uuid4())})
        self.assertEqual(commande, table, "Odoo a confondu les deux additions")
        en_cours = self.env['pos.order'].search(
            [('session_id', '=', self.session.id), ('table_id', '=', self.table_12.id),
             ('state', '=', 'draft')])
        self.assertEqual(len(en_cours), 1)

    def test_champs_du_groupe_figes(self):
        _addition, table = self._table()
        groupe, commande = self._groupe(table)
        uuid_origine, uuid_groupe = commande.aite_origine_uuid, commande.aite_groupe_uuid
        # Une synchronisation forgée, puis une écriture directe du compte de
        # la caisse : la table du groupe, son origine et sa clé ne bougent pas.
        self._commande_caisse(groupe, self.awa, en_plus={
            'aite_table_groupe_id': self.table_7.id,
            'aite_origine_uuid': "autre", 'aite_groupe_uuid': "autre"})
        commande.with_user(self.compte_caisse).write({
            'aite_table_groupe_id': self.table_7.id,
            'aite_origine_uuid': "autre", 'aite_groupe_uuid': "autre"})
        self.assertEqual(commande.aite_table_groupe_id, self.table_12)
        self.assertEqual(commande.aite_origine_uuid, uuid_origine)
        self.assertEqual(commande.aite_groupe_uuid, uuid_groupe)
        # Une addition de table ne devient pas un groupe après coup… mais le
        # champ, vide, peut encore être posé une fois (comme « ouverte par »).
        self.assertFalse(table.aite_table_groupe_id)
        # Le champ n'est pas recopié avec l'addition.
        self.assertFalse(self.env['pos.order']._fields['aite_table_groupe_id'].copy)

    def test_le_groupe_garde_zero_personne(self):
        _addition, table = self._table()
        groupe, commande = self._groupe(table)
        self.assertEqual(commande.customer_count, 0)
        self.assertEqual(table.customer_count, 4, "les personnes restent sur la table")
        groupe.ajouter(self.castel, 1)
        self._commande_caisse(groupe, self.awa)
        self.assertEqual(commande.customer_count, 0)
        self._payer(groupe)
        self.assertEqual(commande.state, 'paid')
        self.assertEqual((commande.aite_tables, commande.aite_personnes,
                          commande.aite_sans_table), (0, 0, 0))

    def test_heure_d_ouverture_propre_au_groupe(self):
        """Chaque groupe a sa propre heure, posée par le serveur à son
        premier enregistrement, même à 0 personne : le groupe arrivé plus
        tard ne prend pas l'heure de la table."""
        _addition, table = self._table()
        il_y_a_une_heure = fields.Datetime.now() - timedelta(hours=1)
        self.env.flush_all()
        self.env.cr.execute(
            "UPDATE pos_order SET aite_heure_ouverture = %s WHERE id = %s",
            (il_y_a_une_heure, table.id))
        table.invalidate_recordset(['aite_heure_ouverture'])
        avant = fields.Datetime.now().replace(microsecond=0)
        groupe, commande = self._groupe(table)
        self.assertTrue(commande.aite_heure_ouverture, "posée même à 0 personne")
        self.assertGreaterEqual(commande.aite_heure_ouverture, avant)
        self.assertEqual(table.aite_heure_ouverture, il_y_a_une_heure)
        # Elle ne bouge plus ensuite.
        heure = commande.aite_heure_ouverture
        groupe.ajouter(self.castel, 1)
        self._commande_caisse(groupe, self.awa)
        self.assertEqual(commande.aite_heure_ouverture, heure)
        # Témoin : une part née d'une division (0 personne, pas de table du
        # groupe) ne reçoit pas d'heure du serveur ; elle garde celle que la
        # caisse lui donne (celle de l'origine).
        part = Addition(None, 0, self.awa, nom="12C")
        part.valeurs['aite_origine_uuid'] = table.uuid
        part.ajouter(self.castel, 1)
        commande_part = self._commande_caisse(part, self.awa, deplacement=True)
        self.assertFalse(commande_part.aite_heure_ouverture)

    def test_pas_de_note_vente_sans_table_pour_un_groupe(self):
        self.assertFalse(self.config.aite_vente_sans_table)
        _addition, table = self._table()
        groupe, commande = self._groupe(table)
        self._payer(groupe)
        self.assertEqual(commande.state, 'paid')
        self.assertNotIn("vente sans table", self._notes(commande))
        # Témoin : la même addition sans origine ni table du groupe est notée.
        vente = Addition(None, 0, self.carine)
        vente.ajouter(self.castel, 1)
        commande_vente = self._payer(vente)
        self.assertIn("vente sans table", self._notes(commande_vente))

    def test_journaux_au_nom_du_groupe(self):
        """Le journal des saisies et le journal des annulations disent
        « 12B », pas « 12 » ni rien."""
        _addition, table = self._table()
        groupe, commande = self._groupe(table)
        saisies = self.env['aite.restaurant.saisie'].search([('order_id', '=', commande.id)])
        self.assertEqual(saisies.mapped('table_nom'), ["12B"])
        self.assertEqual(saisies.mapped('employe_nom'), ["Awa"])
        saisies_table = self.env['aite.restaurant.saisie'].search([('order_id', '=', table.id)])
        self.assertEqual(saisies_table.mapped('table_nom'), ["12"])
        # Le groupe annulé sans notre fenêtre : une trace par produit parti,
        # au nom du groupe.
        commande.with_user(self.compte_caisse).action_pos_order_cancel()
        self.assertEqual(commande.state, 'cancel')
        traces = self.env['aite.restaurant.annulation'].search([('order_id', '=', commande.id)])
        self.assertEqual(traces.mapped('table_nom'), ["12B"])
        self.assertFalse(self.env['aite.restaurant.annulation'].search(
            [('order_id', '=', table.id)]), "la table n'est pas touchée")
        self.assertEqual(table.state, 'draft')

    # ------------------------------------------------------------------
    # « Personnes et tables »
    # ------------------------------------------------------------------

    def test_un_groupe_compte_zero_table(self):
        """« 12 » de 4 personnes et « 12B », payées : 1 table, 4 personnes,
        les articles et le total des deux."""
        addition, table = self._table()
        groupe, commande = self._groupe(table)
        self._payer(addition)
        self._payer(groupe)
        self.assertEqual((table.aite_tables, table.aite_personnes), (1, 4))
        self.assertEqual((commande.aite_tables, commande.aite_personnes,
                          commande.aite_sans_table, commande.aite_articles), (0, 0, 0, 1.0))
        self.assertEqual(self._rapport(), (1, 4, 0, 3.0, 8500.0))

    def test_groupe_paye_avant_la_table(self):
        addition, table = self._table()
        groupe, commande = self._groupe(table)
        self._payer(groupe)
        self.assertEqual((commande.state, table.state), ('paid', 'draft'),
                         "la table reste ouverte quand son second groupe est payé")
        self.assertEqual(table.lines.mapped('qty'), [2])
        self.assertEqual(self._rapport(), (0, 0, 0, 1.0, 6500.0))
        self._payer(addition)
        self.assertEqual(table.state, 'paid')
        self.assertEqual(self._rapport(), (1, 4, 0, 3.0, 8500.0))

    def test_groupe_porte_sur_une_table_libre_compte_une_table(self):
        """« 12B » porté sur la table 7 libre (étape personnes : 3) : il
        devient l'addition de la table 7, ce n'est plus un groupe."""
        addition, table = self._table()
        groupe, commande = self._groupe(table)
        groupe.valeurs.update(table_id=self.table_7.id, customer_count=3)
        self._commande_caisse(groupe, self.awa, deplacement=True)
        self.assertEqual(commande.table_id, self.table_7)
        self.assertEqual(commande.aite_table_groupe_id, self.table_12, "champ figé")
        self.assertFalse(commande._aite_est_un_groupe())
        self._payer(groupe)
        self.assertEqual((commande.aite_tables, commande.aite_personnes), (1, 3))
        self._payer(addition)
        self.assertEqual(self._rapport(), (2, 7, 0, 3.0, 8500.0))

    def test_table_annulee_et_groupe_encaisse(self):
        """Limite connue : « 12 » ouverte sans consommation puis annulée,
        « 12B » encaissé : 0 table comptée (le groupe compte 0 table)."""
        _addition, table = self._table(produits=())
        groupe, commande = self._groupe(table)
        table.with_user(self.compte_caisse).action_pos_order_cancel()
        self.assertEqual(table.state, 'cancel')
        self._payer(groupe)
        self.assertEqual(commande.state, 'paid')
        self.assertEqual(self._rapport(), (0, 0, 0, 1.0, 6500.0))

    # ------------------------------------------------------------------
    # La fermeture, le chargement de la caisse, le réglage
    # ------------------------------------------------------------------

    def test_fermeture_refusee_avec_un_groupe_ouvert(self):
        """« 12 » payée, « 12B » encore ouvert : la caisse ne ferme pas, et
        le groupe est dans la liste des additions à régler."""
        addition, table = self._table()
        _groupe, commande = self._groupe(table)
        self._payer(addition)
        caisse = self.session.with_user(self.compte_caisse)
        self.assertNotIn('erreur', caisse.aite_fermer_caisse('4444') or {})
        reponse = caisse.close_session_from_ui()
        self.assertFalse(reponse.get('successful'))
        self.assertEqual(reponse.get('open_order_ids'), commande.ids)
        self.assertNotEqual(self.session.state, 'closed')

    def test_le_champ_du_groupe_arrive_en_caisse(self):
        """Un autre poste (ou la page rechargée) reçoit le groupe avec sa
        table : le plan et la fenêtre « quel groupe ? » le lisent."""
        _addition, table = self._table()
        _groupe, commande = self._groupe(table)
        donnees = self.session.with_user(self.compte_caisse).load_data(
            ['pos.config', 'pos.order'])
        lue = [o for o in donnees['pos.order']['data'] if o['id'] == commande.id]
        self.assertEqual(len(lue), 1)
        self.assertEqual(lue[0]['aite_table_groupe_id'], self.table_12.id)
        self.assertFalse(lue[0]['table_id'])
        self.assertEqual(lue[0]['floating_order_name'], "12B")
        self.assertEqual(lue[0]['customer_count'], 0)
        # La case arrive aussi (elle commande le bouton).
        self.assertIn('aite_groupes_table', donnees['pos.config']['data'][0])


@tagged('post_install', '-at_install', 'aite_pos_restaurant')
class TestReglageGroupes(RestaurantCommon):
    """La case « Plusieurs groupes sur une même table »."""

    def test_reglage_decoche_d_office(self):
        self.assertFalse(self.config.aite_groupes_table)
        self.assertFalse(self.env['pos.config']._fields['aite_groupes_table'].default(
            self.env['pos.config']))
        neuve = self.config.copy({'name': "Autre caisse"})
        self.assertFalse(neuve.aite_groupes_table)
        # La case se coche caisse fermée, depuis les réglages.
        self.config.aite_groupes_table = True
        donnees = self._charger_caisse()
        self.assertTrue(donnees['pos.config']['data'][0]['aite_groupes_table'])
        arch = self.env['res.config.settings'].get_view(view_type='form')['arch']
        reglage = etree.fromstring(arch).xpath("//setting[@id='aite_groupes_table']")
        self.assertEqual(len(reglage), 1)
        self.assertEqual(reglage[0].get('string'), "Plusieurs groupes sur une même table")
        self.assertIn("Actions → Nouveau groupe à cette table", reglage[0].get('help'))
        self.assertEqual(reglage[0].get('invisible'), "not pos_aite_mode_restaurant")

    def test_reglage_refuse_caisse_ouverte(self):
        """Comme la case du mode : elle se change seulement caisse fermée."""
        self._ouvrir_session()
        with self.assertRaises(UserError):
            self.config.aite_groupes_table = True
        self.assertFalse(self.config.aite_groupes_table)
        arch = self.env['res.config.settings'].get_view(view_type='form')['arch']
        reglage = etree.fromstring(arch).xpath("//setting[@id='aite_groupes_table']")[0]
        self.assertEqual(reglage.xpath(".//field[@name='pos_aite_groupes_table']/@readonly"),
                         ['pos_has_active_session'])
        self.assertIn("Se change seulement caisse fermée.", reglage.get('help'))

    def test_la_pose_d_une_carte_coche_caisse_ouverte(self):
        """La pose technique de la carte d'un client (contexte
        ``aite_pose_technique``) coche la case même caisse ouverte : la case
        ne commande qu'un bouton, les postes la voient à leur prochain
        chargement. Les autres réglages restent refusés caisse ouverte."""
        self._ouvrir_session()
        pose = self.config.with_context(aite_pose_technique=True)
        pose.aite_groupes_table = True
        self.assertTrue(self.config.aite_groupes_table)
        with self.assertRaises(UserError):
            pose.aite_vente_sans_table = True
        with self.assertRaises(UserError):
            pose.aite_mode_restaurant = False
