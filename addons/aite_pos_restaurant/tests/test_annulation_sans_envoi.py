# -*- coding: utf-8 -*-
"""Les additions annulées sans rien d'envoyé (18.0.1.0.26 ; décision du
Messager du 20/12/2026 : « Tracer aussi l'annulation des additions jamais
envoyées »).

Avant : des boissons servies sans « J'envoie » (table 12, 5 000), puis
l'addition annulée — « Annuler ces tables » à la fermeture, « Annuler la
table » ou la corbeille en caisse, une autre tablette, la gestion — ne
laissaient AUCUNE ligne au journal des annulations. Maintenant chaque chemin
écrit, côté serveur, une ligne « Annulée sans envoi » par produit : quantité,
montant, table, serveur de l'addition, qui a annulé, le responsable et le
motif quand il y en a. Une addition vide ne laisse rien ; une réunion de
tables non plus ; rien n'est tracé deux fois.

Chaque addition passe par le chemin de la caisse (``_commande_caisse``).
"""
from uuid import uuid4

from odoo.tests import tagged
from odoo.tools import mute_logger

from .common import Addition, RestaurantCommon


@tagged('post_install', '-at_install', 'aite_pos_restaurant')
class TestAnnulationSansEnvoi(RestaurantCommon):

    def setUp(self):
        super().setUp()
        self.session = self._ouvrir_session()
        self.Annulation = self.env['aite.restaurant.annulation']
        self.motif = self.env.ref('aite_pos_restaurant.motif_client_parti')
        self.Commandes = self.env['pos.order'].with_user(self.compte_caisse)

    def _table_servie_sans_envoi(self, table=None, serveur=None):
        """La table 12 : 3 Castel et 1 Poulet DG saisis, jamais envoyés
        (3 000 + 6 500 = 9 500)."""
        serveur = serveur or self.awa
        addition = Addition(table or self.table_12, 2, serveur)
        addition.ajouter(self.castel, 3)
        addition.ajouter(self.poulet, 1)
        commande = self._commande_caisse(addition, serveur)
        self.assertEqual(commande.amount_total, 9500)
        self.assertFalse(commande.lines.filtered('aite_qte_envoyee'))
        return addition, commande

    def _journal(self, commande=None):
        domaine = [('order_id', '=', commande.id)] if commande else []
        return self.Annulation.search(domaine, order='id')

    def _resume(self, traces):
        return sorted((t.produit_nom, t.quantite, t.montant) for t in traces)

    def test_annulee_en_caisse_sans_code(self):
        """« Annuler la table » ou la corbeille sans rien d'envoyé : Odoo
        annule l'addition (``action_pos_order_cancel``) ; une ligne par
        produit, sans code ni motif, au nom de l'employé de l'addition."""
        _addition, commande = self._table_servie_sans_envoi()
        commande.with_user(self.compte_caisse).action_pos_order_cancel()
        self.assertEqual(commande.state, 'cancel')
        traces = self._journal(commande)
        self.assertEqual(self._resume(traces), [("Castel", 3, 3000), ("Poulet DG", 1, 6500)])
        self.assertEqual(set(traces.mapped('type_annulation')), {'sans_envoi'})
        self.assertEqual(set(traces.mapped('table_nom')), {"12"})
        self.assertEqual(set(traces.mapped('serveur_nom')), {"Awa"})
        self.assertEqual(set(traces.mapped('serveur_addition_nom')), {"Awa"})
        self.assertEqual(traces.session_id, self.session)
        self.assertFalse(any(traces.mapped('autorisee')))
        self.assertFalse(traces.motif_id)
        # La caisse renvoie l'annulation : rien de plus.
        commande.with_user(self.compte_caisse).action_pos_order_cancel()
        self.assertEqual(len(self._journal(commande)), 2)
        # Libellé de la nature, filtre « Sans envoi » du menu Annulations.
        self.assertEqual(dict(self.Annulation._fields['type_annulation']._description_selection(
            self.env))['sans_envoi'], "Annulée sans envoi")
        self.assertEqual(self.Annulation.search_count([('type_annulation', '=', 'sans_envoi')]),
                         2)

    def test_une_addition_vide_ne_laisse_rien(self):
        vide = self._commande_caisse(Addition(self.table_12, 2, self.awa), self.awa)
        vide.with_user(self.compte_caisse).action_pos_order_cancel()
        self.assertEqual(vide.state, 'cancel')
        self.assertFalse(self._journal())

    def test_produits_retires_puis_addition_vide(self):
        """Retirer un produit pas encore envoyé reste libre (aucun geste en
        plus) ; l'addition vidée puis annulée ne laisse rien."""
        addition, _commande = self._table_servie_sans_envoi()
        for uuid in list(addition.lignes):
            addition.supprimer(uuid)
        commande = self._commande_caisse(addition, self.awa)
        self.assertFalse(commande.lines)
        commande.with_user(self.compte_caisse).action_pos_order_cancel()
        self.assertFalse(self._journal())

    def test_annulee_par_une_autre_tablette(self):
        """Une autre tablette (copie en retard) synchronise l'addition
        annulée : tracée par le serveur, au nom de la personne identifiée
        sur cette tablette."""
        addition, commande = self._table_servie_sans_envoi()
        # Odoo 18 d'avant mars 2025 écrit au journal qu'il n'a pas pu
        # « régler » l'addition annulée (elle n'est pas payée) : sans effet.
        with mute_logger('odoo.addons.point_of_sale.models.pos_order'):
            self._commande_caisse(addition, self.moussa, etat='cancel')
        self.assertEqual(commande.state, 'cancel')
        traces = self._journal(commande)
        self.assertEqual(self._resume(traces), [("Castel", 3, 3000), ("Poulet DG", 1, 6500)])
        self.assertEqual(set(traces.mapped('serveur_nom')), {"Moussa"})
        self.assertEqual(set(traces.mapped('serveur_addition_nom')), {"Awa"})

    def test_remove_from_ui(self):
        """``remove_from_ui`` (requête possible du compte de la caisse) :
        annulée puis supprimée par Odoo ; la trace survit."""
        _addition, commande = self._table_servie_sans_envoi()
        reference = commande.pos_reference
        self.Commandes.remove_from_ui([commande.id])
        traces = self.Annulation.search([('order_ref', '=', reference)])
        self.assertEqual(self._resume(traces), [("Castel", 3, 3000), ("Poulet DG", 1, 6500)])
        self.assertEqual(set(traces.mapped('type_annulation')), {'sans_envoi'})

    def test_supprimee_ou_annulee_depuis_la_gestion(self):
        """Depuis la gestion : au nom de l'utilisateur Odoo ; la trace survit
        à la suppression de l'addition."""
        _addition, commande = self._table_servie_sans_envoi()
        reference = commande.pos_reference
        commande.with_user(self.compte_manager).unlink()
        self.env.invalidate_all()
        traces = self.Annulation.search([('order_ref', '=', reference)])
        self.assertEqual(self._resume(traces), [("Castel", 3, 3000), ("Poulet DG", 1, 6500)])
        self.assertEqual(set(traces.mapped('serveur_nom')), {"Manager du restaurant"})
        self.assertFalse(traces.serveur_id)
        _addition, autre = self._table_servie_sans_envoi(table=self.table_7)
        self.env.ref('point_of_sale.pos_order_set_cancel').with_user(
            self.compte_manager).with_context(
            active_model='pos.order', active_ids=autre.ids, active_id=autre.id).run()
        self.assertEqual(len(self._journal(autre)), 2)

    def test_fermeture_sans_aucun_envoi_au_nom_de_qui_ferme(self):
        """« Annuler ces tables » quand aucune table n'a rien d'envoyé (pas
        de fenêtre d'annulation) : la caisse fait noter sur ces additions la
        personne dont le code a autorisé la fermeture (Paul, chef de salle) ;
        l'annulation d'Odoo qui suit écrit les produits à son nom."""
        _addition, table_12 = self._table_servie_sans_envoi()
        _autre, table_7 = self._table_servie_sans_envoi(table=self.table_7, serveur=self.moussa)
        commandes = table_12 | table_7
        caisse = self.session.with_user(self.compte_caisse)
        # Sans fermeture autorisée : rien (l'annulation tracera sans code).
        self.assertEqual(self.Commandes.aite_noter_fermeture_sans_envoi(commandes.ids), 0)
        self.assertNotIn('erreur', caisse.aite_fermer_caisse('4444'))
        self.assertEqual(self.Commandes.aite_noter_fermeture_sans_envoi(commandes.ids), 2)
        # Noté, pas encore annulé : rien au journal (contrôle du 20/12/2026).
        self.assertFalse(self._journal())
        commandes.with_user(self.compte_caisse).action_pos_order_cancel()
        traces = self._journal()
        self.assertEqual(len(traces), 4)
        self.assertEqual(set(traces.mapped('type_annulation')), {'sans_envoi'})
        self.assertEqual(set(traces.mapped('serveur_nom')), {"Paul"})
        self.assertEqual(set(traces.mapped('superieur_nom')), {"Paul"})
        self.assertTrue(all(traces.mapped('autorisee')))
        self.assertEqual(sorted(set(traces.mapped('serveur_addition_nom'))), ["Awa", "Moussa"])
        self.assertEqual(sum(traces.mapped('montant')), 2 * 9500)
        # Une requête renvoyée (réseau) ne retrace rien.
        self.assertEqual(self.Commandes.aite_noter_fermeture_sans_envoi(commandes.ids), 0)

    def test_fermeture_avec_la_fenetre_le_motif_sert_a_tout(self):
        """« Annuler ces tables » avec une table envoyée et une table jamais
        envoyée : un seul code et un seul motif ; la table jamais envoyée
        est « Annulée sans envoi » avec ce motif, une seule fois, même si la
        demande est renvoyée."""
        envoyee = Addition(self.table_7, 2, self.moussa)
        envoyee.ajouter(self.castel, 2)
        envoyee.envoyer()
        table_7 = self._commande_caisse(envoyee, self.moussa)
        _addition, table_12 = self._table_servie_sans_envoi()
        commandes = table_7 | table_12
        demande = str(uuid4())
        for _essai in range(2):
            reponse = self.Commandes.aite_autoriser_annulation(
                commandes.ids, False, '4444', self.motif.id, False, self.paul.id, demande,
                'fermeture')
            self.assertNotIn('erreur', reponse)
        commandes.with_user(self.compte_caisse).action_pos_order_cancel()
        traces = self._journal()
        self.assertEqual(sorted((t.table_nom, t.type_annulation, t.quantite) for t in traces),
                         [("12", 'sans_envoi', 1), ("12", 'sans_envoi', 3),
                          ("7", 'fermeture', 2)])
        self.assertEqual(set(traces.mapped('motif_nom')), {"Client parti"})
        self.assertEqual(set(traces.mapped('superieur_nom')), {"Paul"})

    def test_fusion_n_est_pas_une_annulation(self):
        _addition, commande = self._table_servie_sans_envoi()
        self.Commandes.aite_marquer_fusion(commande.id)
        commande.with_user(self.compte_caisse).action_pos_order_cancel()
        self.assertFalse(self._journal())

    def test_le_rapport_avant_fermeture_les_montre(self):
        """Le rapport avant fermeture : la rubrique Annulations et le point à
        contrôler « Additions annulées sans envoi », avec leur montant ; le
        point « annulées sans trace » ne les compte plus."""
        _addition, commande = self._table_servie_sans_envoi()
        commande.with_user(self.compte_caisse).action_pos_order_cancel()
        donnees = self.env['report.aite_pos_restaurant.rapport_fermeture'] \
            ._aite_donnees_fermeture(self.session)
        sans_envoi = [a for a in donnees['annulations'] if a['type'] == 'sans_envoi']
        self.assertEqual(sorted((a['produit'], a['montant'], a['nature'], a['serveur'])
                                for a in sans_envoi),
                         [("Castel", 3000, "Annulée sans envoi", "Awa"),
                          ("Poulet DG", 6500, "Annulée sans envoi", "Awa")])
        point = next(p for p in donnees['points'] if p['cle'] == 'sans_envoi')
        self.assertEqual((point['montant'], point['nombre'], point['gravite']),
                         (9500, 1, 'manque'))
        self.assertIn("2 produits sans code ni motif", point['detail'])
        self.assertFalse([p for p in donnees['points'] if p['cle'] == 'sans_trace'])

    # ------------------------------------------------------------------
    # Contrôle du 20/12/2026
    # ------------------------------------------------------------------

    def test_fermeture_abandonnee_puis_table_payee_ne_laisse_rien(self):
        """Noter à la fermeture n'écrit rien : la fermeture abandonnée, la
        table payée, aucune ligne « Annulée sans envoi » ; une autre table
        notée puis annulée plus tard à la corbeille, la fermeture abandonnée,
        est tracée sans code au nom de l'employé, pas au nom du chef de
        salle."""
        addition, table_12 = self._table_servie_sans_envoi()
        _autre, table_7 = self._table_servie_sans_envoi(table=self.table_7, serveur=self.moussa)
        caisse = self.session.with_user(self.compte_caisse)
        self.assertNotIn('erreur', caisse.aite_fermer_caisse('4444'))
        self.assertEqual(self.Commandes.aite_noter_fermeture_sans_envoi(
            (table_12 | table_7).ids), 2)
        donnees = self.env['report.aite_pos_restaurant.rapport_fermeture'] \
            ._aite_donnees_fermeture(self.session)
        self.assertEqual(donnees['faits']['ouvertes_nombre'], 2)
        self.assertFalse([p for p in donnees['points'] if p['cle'] == 'sans_envoi'])
        caisse.aite_abandonner_code()
        self._commande_caisse(addition, self.carine, etat='paid', payer=self.cash_pm1)
        self.assertIn(table_12.state, ('paid', 'done'))
        table_7.with_user(self.compte_caisse).action_pos_order_cancel()
        self.assertFalse(self._journal(table_12))
        traces = self._journal(table_7)
        self.assertEqual(set(traces.mapped('type_annulation')), {'sans_envoi'})
        self.assertEqual(set(traces.mapped('serveur_nom')), {"Moussa"})
        self.assertFalse(any(traces.mapped('autorisee')))

    def test_la_fenetre_puis_la_table_payee_n_est_pas_comptee(self):
        """« Annuler ces tables » avec la fenêtre écrit ses lignes à
        l'autorisation ; si la table est finalement payée ailleurs, le
        rapport ne compte pas sa ligne « Annulée sans envoi »."""
        addition, table_12 = self._table_servie_sans_envoi()
        reponse = self.Commandes.aite_autoriser_annulation(
            table_12.ids, False, '4444', self.motif.id, False, self.paul.id, str(uuid4()),
            'fermeture')
        self.assertNotIn('erreur', reponse)
        self.assertEqual(len(self._journal(table_12)), 2)
        self._commande_caisse(addition, self.carine, etat='paid', payer=self.cash_pm1)
        donnees = self.env['report.aite_pos_restaurant.rapport_fermeture'] \
            ._aite_donnees_fermeture(self.session)
        self.assertFalse([a for a in donnees['annulations'] if a['type'] == 'sans_envoi'])
        self.assertFalse([p for p in donnees['points'] if p['cle'] == 'sans_envoi'])

    def _castel_envoyes(self, envoyes, en_plus=0):
        addition = Addition(self.table_7, 2, self.awa)
        uuid = addition.ajouter(self.castel, envoyes)
        addition.envoyer()
        commande = self._commande_caisse(addition, self.awa)
        if en_plus:
            addition.changer(uuid, envoyes + en_plus)
            commande = self._commande_caisse(addition, self.awa)
        return addition, uuid, commande

    def _annuler_un_produit(self, commande, uuid, quantite):
        reponse = self.Commandes.aite_autoriser_annulation(
            commande.ids, [{'uuid': uuid, 'quantite': quantite}], '4444', self.motif.id,
            False, self.awa.id, str(uuid4()), 'produit')
        self.assertNotIn('erreur', reponse)

    def test_produit_annule_avec_code_puis_addition_supprimee_aussitot(self):
        """Contrôle du 20/12/2026 (C11) : 3 Castel envoyés, 1 annulé avec le
        code, puis l'addition annulée avant que la tablette ait renvoyé la
        ligne : le Castel annulé avec le code n'est pas compté une seconde
        fois « sans envoi »."""
        _addition, _uuid, commande = self._castel_envoyes(3)
        self._annuler_un_produit(commande, _uuid, 1)
        commande.with_user(self.compte_caisse).action_pos_order_cancel()
        self.assertEqual(sorted((t.type_annulation, t.quantite) for t in self._journal(commande)),
                         [('annulation_sans_code', 2), ('produit', 1)])

    def test_produit_annule_avec_code_part_non_envoyee(self):
        """5 Castel dont 3 envoyés, 1 annulé avec le code : la part jamais
        envoyée reste 2, que la tablette ait renvoyé la ligne (4) ou non."""
        for synchronisee in (False, True):
            addition, uuid, commande = self._castel_envoyes(3, en_plus=2)
            self._annuler_un_produit(commande, uuid, 1)
            if synchronisee:
                addition.changer(uuid, 4)
                commande = self._commande_caisse(addition, self.awa)
                self.assertFalse(commande.lines.aite_qte_annulee_attente)
            else:
                self.assertEqual(commande.lines.aite_qte_annulee_attente, 1)
            commande.with_user(self.compte_caisse).action_pos_order_cancel()
            self.assertEqual(
                sorted((t.type_annulation, t.quantite) for t in self._journal(commande)),
                [('annulation_sans_code', 2), ('produit', 1), ('sans_envoi', 2)],
                "tablette synchronisée : %s" % synchronisee)
