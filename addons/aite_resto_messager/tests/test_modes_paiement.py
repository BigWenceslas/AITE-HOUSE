# -*- coding: utf-8 -*-
"""Recette des modes de paiement du Messager (réponse du client du 18/12/2026
à Q56, une ligne par mode : « Orange money / Mobile money / Banque / Espèce /
Voici les différents mode de paiement ») — aite_resto_messager 18.0.1.0.6.

- base neuve : la caisse a les quatre modes, dans l'ordre du client à l'écran
  de paiement (Orange Money, Mobile Money, Banque, Espèces), puis l'ardoise ;
  Orange Money sur un journal de banque « Orange Money », Banque sur le
  journal de banque du plan comptable, un seul mode d'espèces ;
- mise à niveau depuis 18.0.1.0.5 (Espèces et Mobile Money seulement) : les
  deux sont gardés (mêmes enregistrements, mêmes journaux, ventes passées
  intactes), Orange Money et Banque sont ajoutés, l'ordre est posé ;
- un mode « Orange money » (ou « Banque Atlantique ») créé à la main par le
  client est repris tel quel ; un mode de ce nom qui ne peut pas servir (mode
  d'espèces, journal d'un autre mode) n'est pas repris et le bilan le dit ;
- un mode du client renommé n'est pas annoncé « retiré » ; une autre caisse
  qui partage un mode est nommée ; l'ardoise manquante est ajoutée, après
  les quatre ;
- caisse ouverte pendant la mise à niveau : rien n'est changé, le bilan dit
  de fermer la caisse, la pose suivante le fait ;
- un mode retiré par le client n'est pas remis ; rejouée, la pose ne fait
  rien ;
- une vente payée en Orange Money et en Banque : le contrôle de fermeture
  montre les quatre modes, les écritures vont dans les bons journaux.
"""
import json

from odoo.tests import TransactionCase, tagged

from odoo.addons.aite_resto_messager.models import plan_paiement
from odoo.addons.aite_resto_messager.models.carte import REGISTRE

ORDRE = ["Orange Money", "Mobile Money", "Banque", "Espèces"]


@tagged('post_install', '-at_install', 'aite_resto_messager')
class TestModesPaiement(TransactionCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.env['res.lang']._activate_lang('fr_FR')
        cls.caisse = cls.env['pos.config'].search(
            [('aite_mode_restaurant', '=', True), ('company_id', '=', cls.env.company.id)],
            order='id', limit=1)
        cls.company = cls.caisse.company_id
        cls.Carte = cls.env['aite.resto.messager.carte']
        cls.Methodes = cls.env['pos.payment.method'].with_context(lang='fr_FR')

    # ------------------------------------------------------------------
    # Outils
    # ------------------------------------------------------------------

    def _registre(self):
        return set(json.loads(self.env['ir.config_parameter'].sudo().get_param(REGISTRE)))

    def _ecrire_registre(self, registre):
        self.env['ir.config_parameter'].sudo().set_param(REGISTRE, json.dumps(sorted(registre)))

    def _modes(self):
        """Les modes de la caisse dans l'ordre de l'écran de paiement (rang,
        puis ordre de la caisse)."""
        self.caisse.invalidate_recordset(['payment_method_ids'])
        return self.caisse.with_context(lang='fr_FR').payment_method_ids.sorted(
            lambda m: (m.sequence or 0, m.id))

    def _mode(self, nom):
        return self._modes().filtered(lambda m: m.name == nom)

    def _cles_modes(self):
        return {cle for cle in self._registre()
                if cle.startswith(('mode_paiement:', 'modes_paiement:', 'ardoise_rangee:'))}

    def _mettre_a_niveau(self):
        """Ce que fait la mise à niveau du module (data/carte_data.xml)."""
        return "\n".join(self.Carte._poser_partout())

    def _revenir_a_0105(self):
        """La caisse telle que la laissait 18.0.1.0.5 : Espèces et Mobile
        Money seulement, au rang 0, sans les clés des modes dans le registre ;
        les modes Orange Money et Banque posés par le module sont supprimés,
        le journal « Orange Money » aussi."""
        ajoutes = self._mode("Orange Money") | self._mode("Banque")
        journal_om = self._mode("Orange Money").journal_id
        self.caisse.write({'payment_method_ids': [(3, mode.id) for mode in ajoutes]})
        ajoutes.unlink()
        journal_om.unlink()
        self._modes().write({'sequence': 0})
        self._ecrire_registre(self._registre() - self._cles_modes())
        self.assertEqual(sorted(self._modes().mapped('name')),
                         sorted(["Espèces", "Mobile Money", "Ardoise client"]))

    def _ouvrir_session(self):
        session = self.env['pos.session'].search(
            [('config_id', '=', self.caisse.id), ('state', '!=', 'closed')], limit=1)
        return session or self.env['pos.session'].create(
            {'config_id': self.caisse.id, 'user_id': self.env.uid})

    def _vente(self, session, mode, montant=2000.0):
        """Une addition payée dans ``mode`` (écrite comme par la caisse)."""
        produit = self.env['product.product'].search(
            [('available_in_pos', '=', True), ('list_price', '>', 0)], limit=1)
        commande = self.env['pos.order'].create({
            'session_id': session.id, 'company_id': self.company.id,
            'pricelist_id': self.caisse.pricelist_id.id,
            'lines': [(0, 0, {'product_id': produit.id, 'qty': 1, 'price_unit': montant,
                              'price_subtotal': montant, 'price_subtotal_incl': montant,
                              'tax_ids': [(6, 0, [])]})],
            'amount_tax': 0, 'amount_total': montant, 'amount_paid': 0, 'amount_return': 0,
        })
        commande.add_payment({'pos_order_id': commande.id, 'amount': montant,
                              'payment_method_id': mode.id, 'session_id': session.id})
        commande.action_pos_order_paid()
        return commande

    # ------------------------------------------------------------------
    # Base neuve
    # ------------------------------------------------------------------

    def test_base_neuve_quatre_modes_dans_l_ordre(self):
        modes = self._modes()
        self.assertEqual(modes.mapped('name')[:4], ORDRE)
        self.assertEqual(modes.mapped('name')[4:], ["Ardoise client"],
                         "l'ardoise (réservée au manager) reste, après les quatre")
        especes = modes.filtered('is_cash_count')
        self.assertEqual(especes.mapped('name'), ["Espèces"], "un seul mode d'espèces")
        self.assertEqual(especes.journal_id.type, 'cash')
        om, momo, banque = self._mode("Orange Money"), self._mode("Mobile Money"), self._mode("Banque")
        self.assertEqual((om.journal_id.type, om.journal_id.name), ('bank', "Orange Money"))
        self.assertEqual((momo.journal_id.type, momo.journal_id.name), ('bank', "Mobile Money"))
        self.assertEqual(banque.journal_id, self.env.ref('account.%d_bank' % self.company.id),
                         "Banque : le journal de banque du plan comptable")
        self.assertEqual(len(om.journal_id | momo.journal_id | banque.journal_id | especes.journal_id),
                         4, "un journal par mode")
        for mode in om | banque:
            self.assertFalse(mode.use_payment_terminal, "saisi à la main, sans terminal")
            self.assertFalse(mode.split_transactions)
            self.assertEqual(mode.type, 'bank')
        self.assertEqual(self.Methodes.search_count(
            [('company_id', '=', self.company.id), ('name', '=', "Orange Money")]), 1)
        cles = self._registre()
        self.assertIn('modes_paiement:%d' % self.caisse.id, cles)
        for cle, nom in plan_paiement.MODES:
            self.assertIn('mode_paiement:%d:%s:%d' % (self.caisse.id, cle, self._mode(nom).id),
                          cles)

    def test_rejouer_ne_change_rien(self):
        photo = [(m.id, m.sequence, m.journal_id.id) for m in self._modes()]
        nb = (self.Methodes.search_count([]), self.env['account.journal'].search_count([]))
        for _fois in range(2):
            bilan = self._mettre_a_niveau()
            self.assertEqual([(m.id, m.sequence, m.journal_id.id) for m in self._modes()], photo)
            self.assertEqual((self.Methodes.search_count([]),
                              self.env['account.journal'].search_count([])), nb)
            self.assertNotIn("Modes de paiement", bilan)
            self.assertNotIn("Ordre des boutons", bilan)

    # ------------------------------------------------------------------
    # Mise à niveau depuis 18.0.1.0.5
    # ------------------------------------------------------------------

    def test_mise_a_niveau_depuis_0105(self):
        self._revenir_a_0105()
        especes, momo = self._mode("Espèces"), self._mode("Mobile Money")
        journaux = (especes.journal_id, momo.journal_id)
        session = self._ouvrir_session()
        ventes = self._vente(session, especes, 3000) | self._vente(session, momo, 5000)
        session.write({'state': 'closed'})      # caisse fermée avant la mise à niveau
        paiements = [(p.id, p.payment_method_id.id, p.amount) for p in ventes.payment_ids]

        bilan = self._mettre_a_niveau()

        self.assertEqual(self._modes().mapped('name'), ORDRE + ["Ardoise client"])
        self.assertEqual((self._mode("Espèces"), self._mode("Mobile Money")), (especes, momo),
                         "mêmes enregistrements")
        self.assertEqual((especes.journal_id, momo.journal_id), journaux, "mêmes journaux")
        self.assertEqual(especes.with_context(lang='en_US').name, "Cash", "jamais renommé")
        self.assertEqual([(p.id, p.payment_method_id.id, p.amount) for p in ventes.payment_ids],
                         paiements, "les ventes passées ne changent pas")
        self.assertEqual(self._mode("Orange Money").journal_id.name, "Orange Money")
        self.assertIn("Modes de paiement (votre réponse du 18/12/2026) — ajoutés à la caisse, "
                      "saisis à la main, sans liaison avec l'opérateur ni terminal : Orange "
                      "Money, sur un nouveau journal de banque « Orange Money » ; Banque, sur « ",
                      bilan)
        self.assertIn("le journal de banque de la société (celui du plan comptable", bilan)
        self.assertIn("Mobile Money et Espèces restent tels quels (mêmes modes, mêmes journaux) : "
                      "les ventes passées ne changent pas.", bilan)
        self.assertIn("Ordre des boutons à l'écran de paiement : Orange Money, Mobile Money, "
                      "Banque, Espèces, puis Ardoise client (réservée au manager).", bilan)
        self.assertIn("Rien n'a été créé en double.", bilan)
        self.assertIn("Rechargez la caisse sur chaque tablette pour voir les nouveaux boutons.",
                      bilan)
        self.assertIn('modes_paiement:%d' % self.caisse.id, self._registre())

        # Rejouée deux fois : plus rien.
        photo = [(m.id, m.sequence) for m in self._modes()]
        for _fois in range(2):
            bilan = self._mettre_a_niveau()
            self.assertEqual([(m.id, m.sequence) for m in self._modes()], photo)
            self.assertNotIn("Modes de paiement", bilan)
        self.assertEqual(self.Methodes.search_count(
            [('company_id', '=', self.company.id), ('name', '=', "Orange Money")]), 1)
        self.assertEqual(self.env['account.journal'].search_count(
            [('company_id', '=', self.company.id), ('name', '=', "Orange Money")]), 1)

    def test_mise_a_niveau_plan_et_modes_une_seule_consigne(self):
        """La mise à niveau pose à la fois une place portrait (table 7, sans
        place comme avant le dessin portrait) et les modes : une seule
        consigne de recharger la caisse, après le texte des modes, qui cite
        le plan et les boutons."""
        self._revenir_a_0105()
        table_7 = self.env['restaurant.table'].search(
            [('floor_id', 'in', self.caisse.floor_ids.ids), ('table_number', '=', 7)])
        self.assertEqual(len(table_7), 1)
        table_7.write({'aite_portrait_x': 0, 'aite_portrait_y': 0, 'aite_portrait_largeur': 0,
                       'aite_portrait_hauteur': 0, 'aite_portrait_ref': False})

        bilan = self._mettre_a_niveau()

        self.assertTrue(table_7.aite_portrait_largeur)
        self.assertIn("Dessin portrait (tablette tenue en portrait) posé : salle « Salle », "
                      "1 table.", bilan)
        self.assertEqual(bilan.count("Rechargez"), 1, bilan)
        self.assertNotIn("pour voir le nouveau plan.", bilan)
        self.assertIn("Rechargez la caisse sur chaque tablette pour voir le nouveau plan et les "
                      "nouveaux boutons.", bilan)
        self.assertLess(bilan.index("Ordre des boutons"), bilan.index("Rechargez"))

    def test_mode_orange_money_deja_cree_par_le_client(self):
        """Le client avait créé « Orange money » à la main (hors de la caisse) :
        il est repris tel quel, pas renommé, pas de second mode ; son journal
        n'est pas touché."""
        self._revenir_a_0105()
        journal = self.env['account.journal'].create(
            {'name': "OM Douala", 'type': 'bank', 'company_id': self.company.id})
        du_client = self.env['pos.payment.method'].create(
            {'name': "Orange money", 'journal_id': journal.id, 'company_id': self.company.id})
        bilan = self._mettre_a_niveau()
        self.assertEqual(self._modes().mapped('name'),
                         ["Orange money", "Mobile Money", "Banque", "Espèces", "Ardoise client"])
        self.assertEqual(self._modes()[:1], du_client)
        self.assertEqual(du_client.journal_id, journal)
        self.assertEqual(journal.name, "OM Douala")
        self.assertFalse(self.Methodes.search([('name', 'ilike', 'orange money'),
                                               ('id', '!=', du_client.id)]))
        self.assertFalse(self.env['account.journal'].search([('name', '=', "Orange Money")]))
        self.assertIn("votre mode « Orange money », repris tel quel pour Orange Money "
                      "(journal « OM Douala »)", bilan)

    def test_banque_atlantique_du_client_reprise(self):
        """Un nom qui commence par « Banque » : le mode du client est repris."""
        self._revenir_a_0105()
        journal = self.env['account.journal'].create(
            {'name': "Atlantique", 'type': 'bank', 'company_id': self.company.id})
        du_client = self.env['pos.payment.method'].create(
            {'name': "Banque Atlantique", 'journal_id': journal.id, 'company_id': self.company.id})
        bilan = self._mettre_a_niveau()
        self.assertEqual(self._modes().mapped('name'),
                         ["Orange Money", "Mobile Money", "Banque Atlantique", "Espèces",
                          "Ardoise client"])
        self.assertEqual(self._mode("Banque Atlantique"), du_client)
        self.assertFalse(self.Methodes.search([('name', '=', "Banque")]))
        self.assertIn("votre mode « Banque Atlantique », repris tel quel pour Banque", bilan)

    def test_mode_du_client_inutilisable_signale(self):
        """Le client a un mode « Orange Money » sur un journal d'espèces
        « Orange Money », hors de la caisse : il ne peut pas servir (un
        second mode d'espèces) ; il reste tel quel, un mode saisi à la main
        est créé sur un journal de banque qui ne porte pas le même nom, et le
        bilan le dit."""
        self._revenir_a_0105()
        journal = self.env['account.journal'].create(
            {'name': "Orange Money", 'type': 'cash', 'code': 'OMC', 'company_id': self.company.id})
        du_client = self.env['pos.payment.method'].create(
            {'name': "Orange Money", 'journal_id': journal.id, 'company_id': self.company.id})
        self.assertTrue(du_client.is_cash_count)
        bilan = self._mettre_a_niveau()
        self.assertEqual(self._modes().mapped('name'), ORDRE + ["Ardoise client"])
        cree = self._mode("Orange Money")
        self.assertNotEqual(cree, du_client)
        self.assertEqual((cree.journal_id.type, cree.journal_id.name), ('bank', "Orange Money (2)"),
                         "jamais deux journaux du même nom")
        self.assertEqual((du_client.name, du_client.journal_id, journal.name),
                         ("Orange Money", journal, "Orange Money"), "rien n'est touché")
        self.assertIn("Votre mode « Orange Money » (journal « Orange Money ») n'est pas repris "
                      "pour Orange Money : c'est un mode d'espèces", bilan)
        self.assertIn("le mode Orange Money de la caisse est donc un second mode de ce nom",
                      bilan)
        self.assertIn("Orange Money, sur un nouveau journal de banque « Orange Money (2) »", bilan)
        self.assertIn("Rien d'autre n'a été créé en double.", bilan)
        self.assertNotIn("Rien n'a été créé en double.", bilan)

    def test_mode_du_client_sur_le_journal_d_un_autre_mode(self):
        """« OM », hors de la caisse, sur le journal de Mobile Money : pas
        repris (on ne rapprocherait plus chaque opérateur)."""
        self._revenir_a_0105()
        momo = self._mode("Mobile Money")
        du_client = self.env['pos.payment.method'].create(
            {'name': "OM", 'journal_id': momo.journal_id.id, 'company_id': self.company.id})
        bilan = self._mettre_a_niveau()
        cree = self._mode("Orange Money")
        self.assertTrue(cree)
        self.assertNotIn(du_client, self._modes())
        self.assertNotEqual(cree.journal_id, momo.journal_id)
        self.assertIn("Votre mode « OM » (journal « %s ») n'est pas repris pour Orange Money : son "
                      "journal est déjà celui de Mobile Money sur la caisse"
                      % self.Carte._nom_affiche(momo.journal_id), bilan)

    def test_mode_du_client_sur_le_journal_de_banque(self):
        """« Carte bancaire », sur la caisse et sur le journal de banque du plan
        comptable : il reste ; Banque est ajouté sur le même journal et le
        bilan le dit."""
        self._revenir_a_0105()
        journal = self.env.ref('account.%d_bank' % self.company.id)
        carte = self.env['pos.payment.method'].create(
            {'name': "Carte bancaire", 'journal_id': journal.id, 'company_id': self.company.id})
        self.caisse.write({'payment_method_ids': [(4, carte.id)]})
        bilan = self._mettre_a_niveau()
        self.assertEqual(self._modes().mapped('name'),
                         ORDRE + ["Ardoise client", "Carte bancaire"])
        self.assertEqual(self._mode("Banque").journal_id, journal)
        self.assertIn("Votre mode « Carte bancaire » reste sur la caisse, après les quatre ; il est "
                      "sur le même journal « %s » que Banque : deux boutons pour le même compte"
                      % self.Carte._nom_affiche(journal), bilan)

    def test_autre_caisse_qui_partage_un_mode(self):
        """Le rang est un champ du mode : une autre caisse qui a Mobile Money
        est nommée dans le bilan."""
        self._revenir_a_0105()
        momo = self._mode("Mobile Money")
        bar = self.env['pos.config'].create({'name': "Bar (test)",
                                              'payment_method_ids': [(6, 0, momo.ids)]})
        bilan = self._mettre_a_niveau()
        self.assertEqual(bar.payment_method_ids, momo, "rien n'est ajouté à l'autre caisse")
        self.assertIn("Le rang d'un mode vaut pour toutes les caisses qui l'ont : sur la caisse "
                      "« Bar (test) », « Mobile Money » suit aussi cet ordre.", bilan)

    def test_ardoise_manquante_ajoutee_apres_les_quatre(self):
        """La société a son mode d'ardoise mais la caisse ne l'a pas : il est
        ajouté par la pose, après les quatre (jamais créé par la pose)."""
        self._revenir_a_0105()
        ardoise = self._mode("Ardoise client")
        self.caisse.write({'payment_method_ids': [(3, ardoise.id)]})
        self._mettre_a_niveau()
        self.assertEqual(self._modes().mapped('name'), ORDRE + ["Ardoise client"])

    def test_ardoise_arrivee_apres_la_pose_rangee_une_fois(self):
        """Le mode d'ardoise d'une société créée après l'installation arrive
        sur la caisse à la mise à niveau suivante, sans rang : il est rangé
        après les autres modes, une fois."""
        ardoise = self._mode("Ardoise client")
        cle = 'ardoise_rangee:%d' % self.caisse.id
        self.assertIn(cle, self._registre())
        self._ecrire_registre(self._registre() - {cle})
        ardoise.sequence = 0
        self.assertEqual(self._modes()[:1], ardoise, "sans rang, devant les quatre")
        bilan = self._mettre_a_niveau()
        self.assertEqual(self._modes().mapped('name'), ORDRE + ["Ardoise client"])
        self.assertIn("« Ardoise client », ajoutée à la caisse depuis la pose des modes de "
                      "paiement, est rangée après eux", bilan)
        self.assertIn(cle, self._registre())
        # Une fois : remise devant par le client, elle y reste.
        ardoise.sequence = 0
        bilan = self._mettre_a_niveau()
        self.assertEqual(self._modes()[:1], ardoise)
        self.assertNotIn("Ardoise client », ajoutée", bilan)

    def test_mode_renomme_par_le_client_pas_retire(self):
        """Mobile Money renommé « MTN Douala », toujours sur la caisse : il
        n'est pas annoncé « retiré » (le registre retient l'id)."""
        momo = self._mode("Mobile Money")
        for langue in ('en_US', 'fr_FR'):
            momo.with_context(lang=langue).name = "MTN Douala"
        self.assertIsNone(self.Carte._cle_du_mode(momo), "plus reconnu par son nom")
        bilan = self._mettre_a_niveau()
        self.assertNotIn("retiré", bilan)

    def test_mode_om_du_client_deja_sur_la_caisse(self):
        """« OM », déjà sur la caisse : gardé tel quel, rangé en premier."""
        self._revenir_a_0105()
        du_client = self.env['pos.payment.method'].create(
            {'name': "OM", 'journal_id': self._mode("Mobile Money").journal_id.id,
             'company_id': self.company.id, 'sequence': 9})
        self.caisse.write({'payment_method_ids': [(4, du_client.id)]})
        self._mettre_a_niveau()
        self.assertEqual(self._modes().mapped('name'),
                         ["OM", "Mobile Money", "Banque", "Espèces", "Ardoise client"])
        self.assertFalse(self.Methodes.search([('name', '=', "Orange Money")]))

    def test_mobile_money_retire_avant_la_mise_a_niveau(self):
        self._revenir_a_0105()
        momo = self._mode("Mobile Money")
        self.caisse.write({'payment_method_ids': [(3, momo.id)]})
        bilan = self._mettre_a_niveau()
        self.assertEqual(self._modes().mapped('name'),
                         ["Orange Money", "Banque", "Espèces", "Ardoise client"])
        self.assertIn("Mobile Money n'est pas sur la caisse (retiré par vous) : il n'est pas "
                      "remis.", bilan)

    def test_banque_sans_le_journal_du_plan_comptable(self):
        """Le journal de banque du plan comptable n'est plus reconnu (lien
        supprimé) : un journal de banque nommé « Banque » (dans une des
        langues de la base) est repris ; renommé par le client, un journal de
        banque « Banque » est créé ; aucun journal existant n'est pris au
        hasard ni modifié."""
        self._revenir_a_0105()
        du_plan = self.env.ref('account.%d_bank' % self.company.id)
        lien = self.env['ir.model.data'].search(
            [('module', '=', 'account'), ('name', '=', '%d_bank' % self.company.id)])
        self.assertTrue(lien)
        lien.unlink()
        for langue in ('en_US', 'fr_FR'):
            du_plan.with_context(lang=langue).name = "Compte Afriland"
        self._mettre_a_niveau()
        journal = self._mode("Banque").journal_id
        self.assertNotEqual(journal, du_plan)
        self.assertEqual((journal.name, journal.type), ("Banque", 'bank'))
        self.assertEqual(du_plan.name, "Compte Afriland", "pas modifié")
        # Rejoué depuis 18.0.1.0.5 : le journal « Banque » existe, il est repris.
        self._revenir_a_0105()
        self._mettre_a_niveau()
        self.assertEqual(self._mode("Banque").journal_id, journal)

    # ------------------------------------------------------------------
    # Caisse ouverte pendant la mise à niveau
    # ------------------------------------------------------------------

    def test_caisse_ouverte_pendant_la_mise_a_niveau(self):
        self._revenir_a_0105()
        session = self._ouvrir_session()
        avant = [(m.id, m.sequence) for m in self._modes()]
        nb = (self.Methodes.search_count([]), self.env['account.journal'].search_count([]))

        bilan = self._mettre_a_niveau()

        self.assertEqual([(m.id, m.sequence) for m in self._modes()], avant, "rien n'est changé")
        self.assertEqual((self.Methodes.search_count([]),
                          self.env['account.journal'].search_count([])), nb, "rien n'est créé")
        self.assertFalse(self._cles_modes(), "rien n'est retenu")
        self.assertIn("Modes de paiement : la caisse « %s » est ouverte (session %s) et Odoo "
                      "refuse de changer les modes de paiement d'une caisse ouverte : Orange "
                      "Money et Banque ne sont pas encore ajoutés, rien n'est changé. Fermez la "
                      "caisse" % (self.caisse.name, session.name), bilan)
        self.assertIn("« Poser la carte Le Messager »", bilan)

        # Rejouée caisse encore ouverte : toujours rien. Fermée : posée.
        self._mettre_a_niveau()
        self.assertFalse(self._cles_modes())
        session.write({'state': 'closed'})
        bilan = self._mettre_a_niveau()
        self.assertEqual(self._modes().mapped('name'), ORDRE + ["Ardoise client"])
        self.assertIn("ajoutés à la caisse", bilan)

    def test_caisse_ouverte_rien_a_ajouter_ordre_pose(self):
        """Le client avait déjà mis Orange Money et Banque sur la caisse :
        caisse ouverte, seul l'ordre est posé (Odoo permet de changer le rang
        d'un mode en session ouverte)."""
        self._revenir_a_0105()
        Methodes = self.env['pos.payment.method']
        journal = self._mode("Mobile Money").journal_id
        a_lui = Methodes.create({'name': "Banque", 'journal_id': journal.id,
                                 'company_id': self.company.id}) \
            | Methodes.create({'name': "Orange Money", 'journal_id': journal.id,
                               'company_id': self.company.id})
        self.caisse.write({'payment_method_ids': [(4, m.id) for m in a_lui]})
        self._ouvrir_session()
        bilan = self._mettre_a_niveau()
        self.assertEqual(self._modes().mapped('name'), ORDRE + ["Ardoise client"])
        self.assertNotIn("est ouverte", bilan)
        self.assertIn("Ordre des boutons", bilan)
        self.assertIn('modes_paiement:%d' % self.caisse.id, self._registre())

    # ------------------------------------------------------------------
    # Le client retire un mode
    # ------------------------------------------------------------------

    def test_mode_retire_par_le_client_pas_remis(self):
        om = self._mode("Orange Money")
        self.caisse.write({'payment_method_ids': [(3, om.id)]})
        for _fois in range(2):
            bilan = self._mettre_a_niveau()
            self.assertNotIn(om, self._modes())
            self.assertEqual(self._modes().mapped('name'),
                             ["Mobile Money", "Banque", "Espèces", "Ardoise client"])
            self.assertIn("Mode de paiement Orange Money : retiré de la caisse par vous, il "
                          "n'est pas remis.", bilan)

    def test_ordre_change_par_le_client_garde(self):
        self._mode("Espèces").sequence = -5
        self._mettre_a_niveau()
        self.assertEqual(self._modes()[:1].name, "Espèces", "l'ordre est au client")

    # ------------------------------------------------------------------
    # Vendre en Orange Money et en Banque, puis fermer la caisse
    # ------------------------------------------------------------------

    def test_vente_orange_money_et_banque_fermeture(self):
        self.env['hr.employee'].create({'name': "Responsable (test)", 'company_id': self.company.id,
                                        'aite_niveau_caisse': 'manager', 'pin': '4826'})
        session = self._ouvrir_session()
        session.aite_ouvrir_caisse('4826')
        session.set_opening_control(0, "")
        om, banque = self._mode("Orange Money"), self._mode("Banque")
        momo, especes = self._mode("Mobile Money"), self._mode("Espèces")
        self._vente(session, om, 7000)
        self._vente(session, banque, 12000)
        self._vente(session, especes, 3000)
        controle = session.with_context(lang='fr_FR').get_closing_control_data()
        self.assertEqual(controle['default_cash_details']['name'], "Espèces")
        self.assertEqual(controle['default_cash_details']['payment_amount'], 3000)
        autres = {m['name']: m['amount'] for m in controle['non_cash_payment_methods']}
        self.assertEqual({nom: autres[nom] for nom in ("Orange Money", "Mobile Money", "Banque")},
                         {"Orange Money": 7000, "Mobile Money": 0, "Banque": 12000})
        session.aite_fermer_caisse('4826')
        session.post_closing_cash_details(3000)
        resultat = session.close_session_from_ui()
        self.assertTrue(resultat.get('successful'), resultat)
        self.assertEqual(session.state, 'closed')
        paiements = self.env['account.payment'].search([('pos_session_id', '=', session.id)]) \
            if 'pos_session_id' in self.env['account.payment']._fields else \
            self.env['account.payment'].search([('ref', 'ilike', session.name)])
        par_journal = {p.journal_id: p.amount for p in paiements}
        self.assertEqual(par_journal.get(om.journal_id), 7000)
        self.assertEqual(par_journal.get(banque.journal_id), 12000)
        self.assertNotIn(momo.journal_id, par_journal)
