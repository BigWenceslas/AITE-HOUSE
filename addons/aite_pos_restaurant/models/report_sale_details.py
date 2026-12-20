# -*- coding: utf-8 -*-
"""Le rapport de fermeture : tables, personnes et annulations (REST-25
critère 5, Q51, REST-22 ; spécification, partie 5.3 ; incrément 6).

``get_sale_details`` d'Odoo sert les deux gabarits qui l'impriment : celui de
la caisse (« Imprimer le rapport », ``point_of_sale.SaleDetailsReport``) et
celui de la gestion (rapport de session et « Détails des ventes »,
``point_of_sale.pos_session_sales_details``). On y ajoute, sur les mêmes
additions réglées (le domaine d'Odoo : la session du rapport, ou la période
et les caisses choisies) :

- ``aite_tables``, ``aite_personnes``, ``aite_sans_table`` : les sommes des
  compteurs de « Personnes et tables » (partie 5.2) ;
- ``aite_annulations`` (table, produit, quantité, montant, motif, autorisée
  par) et ``aite_annulations_total`` : le journal des annulations de la
  session, ou de la période et des caisses ; il est lu en ``sudo()`` (le
  compte de la caisse ne le lit pas), dans les sociétés de l'utilisateur ;
  chaque quantité est aussi écrite par le serveur (``quantite_texte``), dans
  la langue de l'utilisateur et sans zéros inutiles (« 2 », « 1,5 ») ;
- ``aite_restaurant`` : vrai si le rapport porte sur une caisse au service à
  table contrôlé ; les gabarits n'affichent ces lignes que dans ce cas (une
  caisse de bar ou une boutique garde le rapport d'Odoo).

Le rapport par employé de ``pos_hr`` (``employee_id``, coché d'office dans
l'assistant de la session) garde le rapport d'Odoo : son gabarit pose les
variables une à une, sans les nôtres, et la spécification ne demande rien par
employé ; on n'y ajoute donc rien.

Le chef de salle n'a rien à rédiger : il signe le rapport.

L'attendu des espèces avant la fermeture (18.0.1.0.26) : Odoo calcule
« Prévu » = paiements en espèces + fond de caisse + ``cash_real_transaction``,
champ qu'il n'écrit qu'à la clôture. Tant que la session n'est pas fermée,
les entrées et sorties d'espèces manquaient donc (mesuré : 53 000 annoncés
pour 48 000 attendus après une entrée de 5 000 et une sortie de 10 000). Pour
une session pas encore fermée, on ajoute à « Prévu » la somme des lignes du
relevé de la session (les mouvements faits en caisse ; Odoo n'y écrit rien
d'autre avant la clôture) : c'est l'attendu de la fenêtre de fermeture.
Une session SANS vente en espèces (contrôle du 20/12/2026) : Odoo ajoute
une ligne « Espèces <session> » qui part du compté de la session précédente
et non du fond de la session (mesuré : 55 873,25 annoncés pour 21 000
attendus) ; avant la clôture, elle repart du fond de la session, plus les
mouvements.

Limite d'Odoo : dès qu'une session a une vente payée, ``get_sale_details``
lit les paiements comptables (``account.payment``) ; le compte qui ouvre le
rapport depuis la gestion doit avoir le droit Facturation (comme le compte de
la caisse, partie 4.4).
"""
from odoo import _, api, models


class ReportSaleDetails(models.AbstractModel):
    _inherit = 'report.point_of_sale.report_saledetails'

    @api.model
    def get_sale_details(self, date_start=False, date_stop=False, config_ids=False,
                         session_ids=False, **kwargs):
        donnees = super().get_sale_details(date_start, date_stop, config_ids, session_ids,
                                           **kwargs)
        if kwargs.get('employee_id'):
            # Rapport par employé de pos_hr : le rapport d'Odoo, tel quel.
            donnees['aite_restaurant'] = False
            return donnees
        self._aite_attendu_avant_fermeture(donnees)
        donnees.update(self._aite_restaurant(date_start, date_stop, config_ids, session_ids,
                                             **kwargs))
        return donnees

    @api.model
    def _aite_attendu_avant_fermeture(self, donnees):
        """« Prévu » des espèces d'une session pas encore fermée : les
        mouvements d'espèces y sont ajoutés (voir l'en-tête du fichier)."""
        for paiement in donnees.get('payments') or []:
            if 'cash' not in paiement and paiement.get('session') and 'final_count' in paiement:
                self._aite_ligne_especes_sans_vente(paiement)
                continue
            if not paiement.get('cash') or not paiement.get('session') \
                    or 'final_count' not in paiement:
                continue
            session = self.env['pos.session'].sudo().browse(paiement['session']).exists()
            if not session or session.state == 'closed':
                continue
            mouvements = sum(session.statement_line_ids.filtered(
                lambda ligne: ligne.journal_id.id == paiement.get('journal_id',
                                                                  ligne.journal_id.id)
            ).mapped('amount'))
            paiement['final_count'] += mouvements
            if 'money_counted' in paiement:
                paiement['money_difference'] = paiement['money_counted'] - paiement['final_count']

    @api.model
    def _aite_ligne_especes_sans_vente(self, paiement):
        """La ligne d'espèces qu'Odoo ajoute pour une session sans vente en
        espèces : avant la clôture, le fond de la session plus les entrées et
        sorties (l'attendu de la fenêtre de fermeture)."""
        session = self.env['pos.session'].sudo().browse(paiement['session']).exists()
        if not session or session.state == 'closed' or not session.payment_method_ids.filtered(
                lambda m: m.type == 'cash'):
            return
        fond = session.cash_register_balance_start
        paiement['final_count'] = session.currency_id.round(
            fond + sum(session.statement_line_ids.mapped('amount')))
        if 'money_counted' in paiement:
            paiement['money_difference'] = paiement['money_counted'] - paiement['final_count']
        # La liste d'Odoo part du compté précédent et, croyant à un écart,
        # retire le dernier mouvement : refaite (fond, puis chaque entrée ou
        # sortie).
        lignes = session.statement_line_ids.sorted(lambda l: (l.date, l.id))
        mouvements = [{'name': _('Cash Opening'), 'amount': fond}] if fond > 0 else []
        mouvements += [{'name': ligne.payment_ref or '', 'amount': ligne.amount} for ligne in lignes]
        paiement['cash_moves'] = mouvements

    @api.model
    def _aite_quantite_texte(self, quantite):
        """Une quantité écrite dans la langue de l'utilisateur, sans zéros
        inutiles : « 2 », « 1,5 », « 1 000 » en français (« 1.5 » en
        anglais)."""
        precision = self.env['decimal.precision'].precision_get('Product Unit of Measure')
        gabarit = '%.{}f'.format(precision)
        langue = self.env['res.lang']._lang_get(self.env.lang or self.env.user.lang or 'en_US')
        if langue:
            texte, virgule = langue.format(gabarit, quantite or 0.0, grouping=True), \
                langue.decimal_point
        else:  # langue absente de la base : l'écriture de Python
            texte, virgule = gabarit % (quantite or 0.0), '.'
        if virgule and virgule in texte:
            entier, decimales = texte.rsplit(virgule, 1)
            decimales = decimales.rstrip('0')
            texte = entier + (virgule + decimales if decimales else '')
        return texte

    @api.model
    def _aite_restaurant(self, date_start, date_stop, config_ids, session_ids, **kwargs):
        """Les lignes du restaurant, sur les additions mêmes du rapport."""
        if not session_ids:
            date_start, date_stop = self._get_date_start_and_date_stop(date_start, date_stop)
        commandes = self.env['pos.order'].search(
            self._get_domain(date_start, date_stop, config_ids, session_ids, **kwargs))
        sessions = self.env['pos.session'].browse(session_ids or []).exists()
        caisses = commandes.config_id | sessions.config_id \
            | self.env['pos.config'].browse(config_ids or []).exists()
        actif = any(caisse._aite_actif() for caisse in caisses)

        domaine = [('company_id', 'in', self.env.companies.ids)]
        if session_ids:
            domaine.append(('session_id', 'in', list(session_ids)))
        else:
            domaine += [('date', '>=', date_start), ('date', '<=', date_stop)]
            if config_ids:
                domaine.append(('config_id', 'in', list(config_ids)))
        natures = dict(self.env['aite.restaurant.annulation']._fields[
            'type_annulation']._description_selection(self.env))
        annulations = []
        quantite = montant = 0.0
        devise = self.env.company.currency_id
        for trace in self.env['aite.restaurant.annulation'].sudo().search(
                domaine, order='date, id'):
            motif = trace.motif_nom or natures.get(trace.type_annulation) or ''
            if trace.commentaire:
                motif = _("%(motif)s : %(precision)s", motif=motif,
                          precision=trace.commentaire)
            annulations.append({
                'table': trace.table_nom or '',
                'produit': trace.produit_nom or '',
                'quantite': trace.quantite,
                'quantite_texte': self._aite_quantite_texte(trace.quantite),
                'montant': trace.montant,
                'motif': motif,
                'autorisee_par': trace.superieur_nom or '',
            })
            quantite += trace.quantite
            montant += trace.montant
        return {
            'aite_restaurant': actif,
            'aite_tables': sum(commandes.mapped('aite_tables')),
            'aite_personnes': sum(commandes.mapped('aite_personnes')),
            'aite_sans_table': sum(commandes.mapped('aite_sans_table')),
            'aite_annulations': annulations,
            'aite_annulations_total': {
                'quantite': quantite, 'quantite_texte': self._aite_quantite_texte(quantite),
                'montant': devise.round(montant)},
        }
