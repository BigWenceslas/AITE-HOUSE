# -*- coding: utf-8 -*-
"""L'ardoise d'une session de caisse (18.0.2.0.10) : ce qui a été mis sur
ardoise par les additions de la session, et les règlements d'ardoise saisis
pendant qu'elle était ouverte.

Servi au « Rapport avant fermeture » d'``aite_pos_restaurant`` (18.0.1.0.26),
qui l'appelle s'il existe (aucune dépendance entre les deux modules) ; utile
à tout autre rapport de session.

Un règlement d'ardoise se saisit dans la gestion (assistant « Encaisser un
remboursement ») : il n'a aucun lien avec une caisse ni une session. Il est
donc rattaché à UNE session par son heure de saisie (``create_date``), dans
la société du règlement : parmi les sessions ouvertes à ce moment-là, celle
de la caisse où l'ardoise a été faite, sinon la plus ancienne. Avec deux
caisses ouvertes en même temps (restaurant et bar), un règlement n'est donc
compté que dans un seul rapport (contrôle du 20/12/2026 : il était compté
dans les deux). Un règlement en espèces reçu au comptoir n'est PAS dans
l'attendu du tiroir de la caisse : le rapport le dit.
"""
from odoo import _, fields, models


class PosSession(models.Model):
    _inherit = 'pos.session'

    def _aite_session_du_reglement(self, paiement):
        """La session à laquelle un règlement d'ardoise est rattaché : parmi
        les sessions de sa société ouvertes à l'heure de saisie, celle de la
        caisse de l'ardoise, sinon la plus ancienne ; aucune : vide."""
        moment = paiement.create_date
        sessions = self.env['pos.session'].sudo().search([
            ('company_id', '=', paiement.company_id.id), ('start_at', '!=', False),
            ('start_at', '<=', moment), '|', ('stop_at', '=', False), ('stop_at', '>=', moment),
        ], order='id')
        caisse = paiement.credit_id.order_id.config_id
        return sessions.filtered(lambda s: s.config_id == caisse)[:1] or sessions[:1]

    def aite_ardoises_de_la_session(self):
        """{'ardoises': [{'client', 'addition', 'montant'}], 'total_ardoises',
        'reglements': [{'client', 'montant', 'moyen', 'par', 'heure'}],
        'total_reglements', 'reglements_especes',
        'reglements_especes_nombre'} ; montants arrondis dans la devise de
        la session. Lu en ``sudo()`` : l'appelant contrôle les droits."""
        self.ensure_one()
        session = self.sudo()
        devise = session.currency_id
        credits = self.env['aite.pos.credit'].sudo().search([
            ('order_id.session_id', '=', session.id), ('state', '!=', 'cancelled'),
        ], order='id')
        ardoises = [{
            'client': credit.partner_id.display_name or '',
            'addition': credit.order_id.name or credit.name or '',
            'montant': devise.round(credit.amount_total),
        } for credit in credits]
        fin = session.stop_at or fields.Datetime.now()
        reglements = []
        especes = nombre_especes = 0.0
        if session.start_at:
            moyens = dict(self.env['aite.pos.credit.payment']._fields['method']
                          ._description_selection(self.env))
            for paiement in self.env['aite.pos.credit.payment'].sudo().search([
                    ('company_id', '=', session.company_id.id), ('state', '=', 'posted'),
                    ('create_date', '>=', session.start_at), ('create_date', '<=', fin),
            ], order='create_date, id'):
                if self._aite_session_du_reglement(paiement) != session:
                    continue  # compté dans une autre caisse ouverte en même temps
                heure = fields.Datetime.context_timestamp(self, paiement.create_date)
                reglements.append({
                    'client': paiement.partner_id.display_name or '',
                    'montant': devise.round(paiement.amount),
                    'moyen': moyens.get(paiement.method, paiement.method or ''),
                    'par': paiement.collected_by.name or _("(inconnu)"),
                    'heure': heure.strftime('%H:%M'),
                })
                if paiement.method == 'cash':
                    especes += paiement.amount
                    nombre_especes += 1
        return {
            'ardoises': ardoises,
            'total_ardoises': devise.round(sum(a['montant'] for a in ardoises)),
            'reglements': reglements,
            'total_reglements': devise.round(sum(r['montant'] for r in reglements)),
            'reglements_especes': devise.round(especes),
            'reglements_especes_nombre': int(nombre_especes),
        }
