# -*- coding: utf-8 -*-
"""Le rapport avant fermeture (18.0.1.0.26 ; demande du Messager du
20/12/2026 : « Je veux le rapport complet avant fermeture : paiement,
facture ouverte mais pas fermée, bref le flow complet, car il y a eu beaucoup
de manquants »).

Une seule source de données, ``_aite_donnees_fermeture(session)``, lue en
``sudo()`` APRÈS le contrôle des droits, et un seul gabarit QWeb
(``aite_pos_restaurant.rapport_fermeture_contenu``, 80 mm), servis :

- à la caisse, par ``pos.session.aite_rapport_fermeture(code)`` : le code
  d'un chef de salle ou du manager, vérifié par le serveur ; la caisse
  affiche le HTML rendu ici et l'imprime comme un ticket ;
- à la gestion, par les actions de rapport ``action_rapport_fermeture``
  (écran) et ``action_rapport_fermeture_pdf`` (PDF 80 mm) : un responsable
  du Point de Vente, ou le profil « Restaurant : lecture des rapports » (le
  chef de salle sans droit sur la caisse), sessions des sociétés de
  l'utilisateur seulement.

Ce qui est compté (session S) :

- les additions réglées : celles de la fenêtre de fermeture d'Odoo
  (``_get_closed_orders`` : ni brouillon ni annulée), remboursements
  compris ; les paiements : ceux de ces additions ;
- les espèces : le premier mode d'espèces de S (comme Odoo) ; les entrées et
  sorties : les lignes du relevé de S faites en caisse (``employee_id`` de
  pos_hr, ou la référence « <S>-<type>-<motif> » d'Odoo), sans les lignes
  écrites par Odoo à la clôture ; l'attendu est celui de la fenêtre de
  fermeture (``controles.attendu_especes``) ;
- les additions ouvertes : brouillons de S (et de la même caisse sur une
  autre session encore ouverte) ;
- les annulations : le journal ``aite.restaurant.annulation`` de S, les
  additions annulées sans rien d'envoyé comprises (« Annulée sans envoi »,
  décision du Messager du 20/12/2026) ;
- les paiements saisis sur des additions ensuite annulées (contrôle du
  20/12/2026) : l'argent reçu d'une table annulée « Client parti » n'est dans
  aucune vente ; le rapport le montre, avec la table et le mode ;
- l'ardoise : ``pos.session.aite_ardoises_de_la_session`` si aite_pos_credit
  est installé (sans dépendance).

Les règles des « points à contrôler » sont dans ``controles.py`` (Python pur,
testé sans Odoo).
"""
import datetime

import pytz

from odoo import _, api, fields, models
from odoo.exceptions import AccessError, UserError

from . import controles, regles

ETATS_REGLES = ('paid', 'done', 'invoiced')
# Depuis la fenêtre de fermeture, le rapport sort sans retaper le code tant
# que la fermeture a été autorisée il y a moins de ce délai.
MINUTES_AUTORISATION_RAPPORT = 60


class RapportFermeture(models.AbstractModel):
    _name = 'report.aite_pos_restaurant.rapport_fermeture'
    _description = "Rapport avant fermeture"

    # ------------------------------------------------------------------
    # Accès
    # ------------------------------------------------------------------

    @api.model
    def _aite_peut_lire(self):
        """Un responsable du Point de Vente, ou le profil « Restaurant :
        lecture des rapports » (le chef de salle sans caisse)."""
        return self.env.su or self.env.user.has_group('point_of_sale.group_pos_manager') \
            or self.env.user.has_group('aite_pos_restaurant.group_lecture_rapports')

    @api.model
    def _aite_sessions_lisibles(self, ids):
        if not self._aite_peut_lire():
            raise AccessError(_(
                "Le rapport avant fermeture est réservé au manager et au chef de "
                "salle (profil « Restaurant : lecture des rapports »)."))
        return self.env['pos.session'].sudo().browse(ids).exists().filtered(
            lambda s: s.company_id in self.env.companies)

    @api.model
    def _get_report_values(self, docids, data=None):
        ids = list(docids or []) or list((data or {}).get('session_ids') or [])
        sessions = self._aite_sessions_lisibles(ids)
        return {
            'doc_ids': sessions.ids,
            'doc_model': 'pos.session',
            'docs': sessions,
            'rapports': [self._aite_donnees_fermeture(session) for session in sessions],
        }

    @api.model
    def _aite_rendre(self, session, en_attente=0):
        """Le HTML du rapport d'une session (ce que reçoit la caisse)."""
        r = self._aite_donnees_fermeture(session, en_attente=en_attente)
        return self.env['ir.qweb']._render('aite_pos_restaurant.rapport_fermeture_contenu',
                                           {'r': r})

    # ------------------------------------------------------------------
    # Mise en forme
    # ------------------------------------------------------------------

    @api.model
    def _aite_fuseau(self, session):
        nom = self.env.user.tz or session.company_id.partner_id.tz or session.user_id.tz or 'UTC'
        try:
            return pytz.timezone(nom)
        except pytz.UnknownTimeZoneError:
            return pytz.utc

    @api.model
    def _aite_quantite(self, quantite):
        return self.env['report.point_of_sale.report_saledetails']._aite_quantite_texte(quantite)

    # ------------------------------------------------------------------
    # Les données
    # ------------------------------------------------------------------

    @api.model
    def _aite_donnees_fermeture(self, session, en_attente=0):
        """Toutes les rubriques du rapport d'une session (un dictionnaire de
        nombres et de textes ; montants arrondis dans la devise de la
        session)."""
        session = session.sudo()
        self = self.sudo()
        devise = session.currency_id
        rnd = devise.round
        fuseau = self._aite_fuseau(session)
        maintenant = fields.Datetime.now()

        def heure(moment, forme='%d/%m/%Y %H:%M'):
            if not moment:
                return ''
            return pytz.utc.localize(moment).astimezone(fuseau).strftime(forme)

        def argent(montant):
            return self._aite_argent(montant, devise)

        etat_code, etat_libelle = controles.etat_du_rapport(session.state)
        config = session.config_id
        commandes = session.order_ids.filtered(lambda o: o.state not in ('draft', 'cancel'))
        remboursements = commandes.filtered(lambda o: o._aite_est_un_remboursement())
        ventes = commandes - remboursements
        paiements = commandes.payment_ids
        especes = session.payment_method_ids.filtered(lambda m: m.type == 'cash')[:1]

        # --- Par mode de paiement : chaque mode de la caisse, même à 0
        modes_ordre = session.payment_method_ids.sorted(lambda m: (m.sequence or 0, m.id))
        modes_ordre |= paiements.payment_method_id - modes_ordre
        modes = []
        for mode in modes_ordre:
            lignes = paiements.filtered(lambda p, m=mode: p.payment_method_id == m)
            if mode == especes:
                nature = 'especes'
            elif mode.type == 'pay_later':
                nature = 'ardoise'
            elif getattr(mode, 'aite_a_compter', False):
                nature = 'a_compter'
            else:
                nature = 'a_rapprocher'
            modes.append({
                'id': mode.id, 'nom': mode.name, 'nature': nature,
                'montant': rnd(sum(lignes.mapped('amount'))),
                'nombre': len(lignes.filtered(
                    lambda p: not p.is_change and not devise.is_zero(p.amount))),
            })
        par_mode = {m['id']: m for m in modes}

        # --- Espèces
        lignes_especes = paiements.filtered(lambda p: p.payment_method_id == especes) \
            if especes else paiements.browse()
        encaissements = rnd(sum(p.amount for p in lignes_especes
                                if not p.is_change and p.amount > 0))
        monnaie = rnd(sum(p.amount for p in lignes_especes if p.is_change))
        remb_especes = rnd(sum(p.amount for p in lignes_especes
                               if not p.is_change and p.amount < 0))
        mouvements = []
        for ligne in self._aite_mouvements(session):
            mouvements.append({
                'heure': heure(ligne.create_date, '%H:%M'),
                'sens': _("Entrée") if ligne.amount > 0 else _("Sortie"),
                'motif': controles.motif_du_mouvement(ligne.payment_ref, session.name),
                'employe': ligne.employee_id.name or ligne.create_uid.name or '',
                'montant': rnd(ligne.amount),
            })
        total_mouvements = rnd(sum(m['montant'] for m in mouvements))
        fond = rnd(session.cash_register_balance_start)
        attendu = rnd(controles.attendu_especes(
            fond, encaissements, monnaie, remb_especes, total_mouvements))
        cash = {
            'actif': bool(especes),
            'nom': especes.name or '',
            'controle': bool(config.cash_control),
            'fond': fond, 'encaissements': encaissements, 'monnaie': monnaie,
            'remboursements': remb_especes, 'mouvements': mouvements,
            'total_mouvements': total_mouvements, 'attendu': attendu,
            'compte': False, 'ecart': False, 'ecart_odoo': False,
            'par_encaisseur': [],
        }
        if session.state == 'closed' and especes:
            cash['compte'] = rnd(session.cash_register_balance_end_real)
            cash['ecart'] = rnd(controles.ecart(cash['compte'], attendu))
            if not devise.is_zero(session.cash_register_difference - cash['ecart']):
                cash['ecart_odoo'] = rnd(session.cash_register_difference)
        encaisseurs = {}
        for paiement in lignes_especes:
            commande = paiement.pos_order_id
            employe = commande.aite_encaissee_par_id or commande.employee_id
            nom = employe.name or _("(sans nom)")
            encaisseurs[nom] = encaisseurs.get(nom, 0.0) + paiement.amount
        cash['par_encaisseur'] = [{'nom': nom, 'montant': rnd(montant)}
                                  for nom, montant in sorted(encaisseurs.items())]

        # --- Modes à compter à part et à rapprocher (à la clôture : l'écart)
        for mode in modes:
            mode['compte'] = mode['ecart'] = False
            mode['pre_rempli'] = False
            if mode['nature'] in ('a_compter', 'a_rapprocher') and session.state == 'closed':
                ecart_mode = self._aite_ecart_de_cloture(session, self.env[
                    'pos.payment.method'].browse(mode['id']))
                mode['ecart'] = rnd(ecart_mode)
                mode['compte'] = rnd(mode['montant'] + ecart_mode)
                mode['pre_rempli'] = devise.is_zero(ecart_mode)

        # --- Additions ouvertes
        domaine = [('session_id', '=', session.id)]
        if session.state != 'closed':
            # Restées d'une session précédente de la même caisse.
            domaine = ['|', ('session_id', '=', session.id), ('session_id', '<', session.id)]
        brouillons = self.env['pos.order'].search(
            [('config_id', '=', config.id), ('state', '=', 'draft')] + domaine,
            order='date_order, id')
        ouvertes, precedentes = [], []
        for commande in brouillons:
            lignes_envoyees = commande.lines.filtered(lambda l: l.aite_qte_envoyee > 0)
            envoye = sum(l.aite_qte_envoyee * commande._aite_prix_ttc(l) for l in lignes_envoyees)
            debut = commande.aite_heure_ouverture or commande.date_order
            minutes = int((maintenant - debut).total_seconds() // 60) if debut else 0
            table = commande._aite_nom_table()
            if commande.aite_table_groupe_id and not commande.table_id:
                table = _("%(groupe)s (groupe, table %(table)s)", groupe=table,
                          table=commande.aite_table_groupe_id.table_number)
            fiche = {
                'ref': commande.name, 'table': table or _("(sans table)"),
                'serveur': (commande.aite_ouverte_par_id or commande.employee_id).name or '',
                'depuis': heure(debut, '%H:%M'),
                'duree': self._aite_duree(minutes),
                'montant': rnd(commande.amount_total),
                'envoyee': bool(commande.aite_numero_envoi > 0 or lignes_envoyees),
                'montant_envoye': rnd(envoye),
                'paye': rnd(sum(commande.payment_ids.mapped('amount'))),
                'session': commande.session_id.name,
                'serveur_id': (commande.aite_ouverte_par_id or commande.employee_id).id,
            }
            (ouvertes if commande.session_id == session else precedentes).append(fiche)

        # --- Annulations
        natures = dict(self.env['aite.restaurant.annulation']._fields[
            'type_annulation']._description_selection(self.env))
        annulations, par_nature = [], {}
        traces = self.env['aite.restaurant.annulation'].search(
            [('session_id', '=', session.id), ('company_id', '=', session.company_id.id)],
            order='date, id')
        # « Annulée sans envoi » écrite par la fenêtre d'annulation d'une
        # table avant l'annulation elle-même : tant que l'addition n'est pas
        # annulée (fermeture abandonnée, table payée ailleurs), ce n'est pas
        # une annulation ; elle compte dès que l'addition l'est (ou est
        # supprimée).
        traces = traces.filtered(
            lambda t: t.type_annulation != 'sans_envoi' or not t.order_id
            or t.order_id.state == 'cancel')
        for trace in traces:
            motif = trace.motif_nom or ''
            if trace.commentaire:
                motif = _("%(motif)s : %(precision)s", motif=motif, precision=trace.commentaire) \
                    if motif else trace.commentaire
            nature = natures.get(trace.type_annulation, trace.type_annulation)
            annulations.append({
                'heure': heure(trace.date, '%H:%M'), 'table': trace.table_nom or '',
                'produit': trace.produit_nom or '',
                'quantite': self._aite_quantite(trace.quantite),
                'montant': rnd(trace.montant), 'demandee_par': trace.serveur_nom or '',
                'serveur': trace.serveur_addition_nom or '',
                'autorisee_par': trace.superieur_nom or '', 'motif': motif,
                'nature': nature, 'type': trace.type_annulation,
            })
            total = par_nature.setdefault(trace.type_annulation, {
                'nature': nature, 'nombre': 0, 'montant': 0.0})
            total['nombre'] += 1
            total['montant'] = rnd(total['montant'] + trace.montant)

        # --- Paiements saisis sur des additions ensuite annulées
        paiements_annules = []
        for commande in session.order_ids.filtered(lambda o: o.state == 'cancel'):
            for paiement in commande.payment_ids.filtered(
                    lambda p: not devise.is_zero(p.amount)):
                paiements_annules.append({
                    'ref': commande.name, 'table': commande._aite_nom_table() or _("(sans table)"),
                    'mode': paiement.payment_method_id.name or '',
                    'especes': paiement.payment_method_id == especes,
                    'serveur': commande._aite_serveur_de_l_addition().name or '',
                    'montant': rnd(paiement.amount),
                })

        # --- Remboursements
        liste_remb = []
        for commande in remboursements:
            origines = commande.lines.refunded_orderline_id.order_id
            liste_remb.append({
                'ref': commande.name, 'origine': ", ".join(origines.mapped('name')),
                'montant': rnd(commande.amount_total),
                'modes': ", ".join(commande.payment_ids.filtered(
                    lambda p: not p.is_change).payment_method_id.mapped('name')),
                'par': (commande.aite_encaissee_par_id or commande.employee_id).name or '',
            })

        # --- Remises, prix baissés, offerts, tickets à 0
        remises, prix_baisses, offerts = [], [], []
        for ligne in ventes.lines:
            if ligne.qty <= 0 or self._aite_ligne_de_menu(ligne):
                continue
            commande = ligne.order_id
            table = commande._aite_nom_table()
            par = (commande.aite_encaissee_par_id or commande.employee_id).name or ''
            # Montants TTC, comme le reste du rapport (contrôle du 20/12/2026 :
            # la remise d'un produit taxé hors taxe était comptée hors taxe).
            if ligne.discount:
                remises.append({'table': table, 'produit': ligne.full_product_name
                                or ligne.product_id.display_name,
                                'quantite': self._aite_quantite(ligne.qty),
                                'detail': "%s %%" % self._aite_quantite(ligne.discount),
                                'montant': rnd(self._aite_ttc(ligne, ligne.price_unit)
                                               - self._aite_ttc(ligne, ligne.price_unit,
                                                                ligne.discount)),
                                'par': par})
            prix_liste = self._aite_prix_de_liste(ligne)
            if devise.compare_amounts(ligne.price_unit, prix_liste) >= 0:
                continue
            liste_ttc = self._aite_ttc(ligne, prix_liste)
            prix_ttc = self._aite_ttc(ligne, ligne.price_unit)
            fiche = {'table': table, 'produit': ligne.full_product_name
                     or ligne.product_id.display_name,
                     'quantite': self._aite_quantite(ligne.qty),
                     'detail': _("%(prix)s au lieu de %(liste)s",
                                 prix=argent(prix_ttc / ligne.qty),
                                 liste=argent(liste_ttc / ligne.qty)),
                     'montant': rnd(liste_ttc - prix_ttc), 'par': par}
            (offerts if devise.is_zero(ligne.price_unit) else prix_baisses).append(fiche)
        tickets_zero = ventes.filtered(lambda o: o.lines and devise.is_zero(o.amount_total))

        # --- Ardoise (aite_pos_credit, s'il est installé)
        ardoise = False
        if hasattr(session, 'aite_ardoises_de_la_session'):
            # Les heures des règlements dans le même fuseau que le reste.
            ardoise = session.with_context(tz=fuseau.zone).aite_ardoises_de_la_session()

        # --- Par serveur
        serveurs = {}

        def fiche_serveur(employe):
            cle = employe.id or 0
            if cle not in serveurs:
                serveurs[cle] = {'nom': employe.name or _("(sans serveur)"), 'additions': 0,
                                 'montant': 0.0, 'modes': {}, 'ouvertes': 0,
                                 'ouvertes_montant': 0.0}
            return serveurs[cle]
        for commande in ventes:
            fiche = fiche_serveur(commande.aite_ouverte_par_id or commande.employee_id)
            fiche['additions'] += 1
            fiche['montant'] += commande.amount_total
            for paiement in commande.payment_ids:
                nom = paiement.payment_method_id.name
                fiche['modes'][nom] = fiche['modes'].get(nom, 0.0) + paiement.amount
        for ouverte in ouvertes:
            fiche = fiche_serveur(self.env['hr.employee'].browse(ouverte['serveur_id']))
            fiche['ouvertes'] += 1
            fiche['ouvertes_montant'] += ouverte['montant']
        par_serveur = []
        for fiche in sorted(serveurs.values(), key=lambda s: s['nom']):
            fiche['montant'] = rnd(fiche['montant'])
            fiche['ouvertes_montant'] = rnd(fiche['ouvertes_montant'])
            fiche['modes'] = [{'nom': nom, 'montant': rnd(montant)}
                              for nom, montant in fiche['modes'].items()
                              if not devise.is_zero(montant)]
            par_serveur.append(fiche)

        # --- Session précédente, écart d'ouverture
        precedente = self.env['pos.session'].search([
            ('config_id', '=', config.id), ('state', '=', 'closed'), ('id', '<', session.id),
        ], order='id desc', limit=1)
        prec = False
        ecart_ouverture = 0.0
        if precedente:
            prec = {
                'nom': precedente.name, 'fermee_le': heure(precedente.stop_at),
                'fermee_par': precedente.aite_fermee_par_id.name or '',
                'compte': rnd(precedente.cash_register_balance_end_real),
                'ecart': rnd(precedente.cash_register_balance_end_real
                             - self._aite_attendu_especes(precedente)),
                'gravite': '',
            }
            champ = precedente._fields.get('cash_discrepancy_severity')
            if champ and precedente.cash_discrepancy_severity:
                prec['gravite'] = dict(champ._description_selection(self.env)).get(
                    precedente.cash_discrepancy_severity, '')
            if config.cash_control and session.state != 'opening_control':
                ecart_ouverture = rnd(fond - precedente.cash_register_balance_end_real)
        # --- Faits pour les points à contrôler
        monnaies = []
        for commande in commandes:
            valeur = controles.monnaie_hors_especes([
                (p.amount, p.is_change, p.payment_method_id == especes)
                for p in commande.payment_ids])
            if not devise.is_zero(valeur):
                autres = commande.payment_ids.filtered(
                    lambda p: not p.is_change and p.payment_method_id != especes
                    and p.amount > 0).payment_method_id
                monnaies.append({'ref': commande.name, 'table': commande._aite_nom_table(),
                                 'modes': ", ".join(autres.mapped('name')),
                                 'montant': rnd(valeur)})
        annulees = session.order_ids.filtered(
            lambda o: o.state == 'cancel' and not o.aite_fusionnee
            and o.lines.filtered(lambda l: l.qty > 0))
        avec_trace = set(traces.order_id.ids)
        sans_trace = annulees.filtered(lambda o: o.id not in avec_trace)
        limite = session.start_at and session.start_at - datetime.timedelta(
            minutes=controles.MINUTES_AVANT_OUVERTURE)
        avant_ouverture = commandes.filtered(
            lambda o: limite and o.date_order and o.date_order < limite)
        # Encaissée (ou remboursée) par quelqu'un qui n'en a pas le droit :
        # pas refusé à la synchronisation, seulement noté sur l'addition ;
        # relu ici sur « encaissée par » (rien n'est stocké).
        hors_droits = commandes.filtered(
            lambda o: o.aite_encaissee_par_id and o._aite_hors_droits(o.aite_encaissee_par_id))
        sorties = [m for m in mouvements if m['montant'] < 0]
        sans_code = traces.filtered(
            lambda t: t.type_annulation in ('retrait_sans_code', 'annulation_sans_code'))
        a_fermeture = traces.filtered(lambda t: t.type_annulation == 'fermeture')
        sans_envoi = traces.filtered(lambda t: t.type_annulation == 'sans_envoi')
        faits = {
            'en_attente': int(en_attente or 0),
            'ouvertes_nombre': len(ouvertes),
            'ouvertes_montant': rnd(sum(o['montant'] for o in ouvertes)),
            'ouvertes_envoyees_nombre': len([o for o in ouvertes if o['envoyee']]),
            'ouvertes_envoyees_montant_texte': argent(sum(o['montant_envoye'] for o in ouvertes)),
            'ouvertes_payees_montant': rnd(sum(o['paye'] for o in ouvertes)),
            'ouvertes_payees_montant_texte': argent(sum(o['paye'] for o in ouvertes)),
            'precedentes_nombre': len(precedentes),
            'precedentes_montant': rnd(sum(o['montant'] for o in precedentes)),
            'ecart_comptage': cash['ecart'] or 0.0,
            'monnaie_hors_especes_nombre': len(monnaies),
            'monnaie_hors_especes_montant': rnd(sum(m['montant'] for m in monnaies)),
            'monnaie_hors_especes_modes': ", ".join(sorted(
                {nom for m in monnaies for nom in m['modes'].split(", ") if nom})),
            'paiements_annules_nombre': len(paiements_annules),
            'paiements_annules_additions': len({p['ref'] for p in paiements_annules}),
            'paiements_annules_montant': rnd(sum(p['montant'] for p in paiements_annules)),
            'paiements_annules_especes': rnd(sum(p['montant'] for p in paiements_annules
                                                 if p['especes'])),
            'paiements_annules_especes_texte': argent(sum(p['montant'] for p in paiements_annules
                                                          if p['especes'])),
            'sans_trace_nombre': len(sans_trace),
            'sans_trace_montant': rnd(sum(sans_trace.mapped('amount_total'))),
            'sans_code_nombre': len(sans_code),
            'sans_code_montant': rnd(sum(sans_code.mapped('montant'))),
            'sans_envoi_nombre': len({t.order_ref or t.id for t in sans_envoi}),
            'sans_envoi_produits': len(sans_envoi),
            'sans_envoi_montant': rnd(sum(sans_envoi.mapped('montant'))),
            'sans_envoi_sans_code': len(sans_envoi.filtered(lambda t: not t.autorisee)),
            'fermeture_nombre': len(a_fermeture),
            'fermeture_montant': rnd(sum(a_fermeture.mapped('montant'))),
            'sorties_nombre': len(sorties),
            'sorties_montant': rnd(sum(m['montant'] for m in sorties)),
            'sorties_sans_motif': len([m for m in sorties if not m['motif']]),
            'a_compter': [m for m in modes if m['nature'] == 'a_compter'],
            'a_rapprocher': [m for m in modes if m['nature'] == 'a_rapprocher'],
            'remises_nombre': len(remises),
            'remises_montant': rnd(sum(x['montant'] for x in remises)),
            'prix_baisses_nombre': len(prix_baisses),
            'prix_baisses_montant': rnd(sum(x['montant'] for x in prix_baisses)),
            'offerts_nombre': len(offerts),
            'offerts_montant': rnd(sum(x['montant'] for x in offerts)),
            'tickets_zero': len(tickets_zero),
            'remboursements_nombre': len(remboursements),
            'remboursements_montant': rnd(sum(remboursements.mapped('amount_total'))),
            'avant_ouverture_nombre': len(avant_ouverture),
            'avant_ouverture_montant': rnd(sum(avant_ouverture.mapped('amount_total'))),
            'ardoises_especes_nombre': (ardoise or {}).get('reglements_especes_nombre', 0),
            'ardoises_especes_montant': (ardoise or {}).get('reglements_especes', 0.0),
            'hors_droits_nombre': len(hors_droits),
            'hors_droits_montant': rnd(sum(hors_droits.mapped('amount_total'))),
        }
        points = controles.points_a_controler(faits, est_zero=devise.is_zero)

        return {
            'session_id': session.id,
            'societe': session.company_id.name,
            'caisse': config.name,
            'session': session.name,
            'etat': etat_code, 'etat_libelle': etat_libelle,
            'ouverte_par': session.aite_ouverte_par_id.name or session.user_id.name or '',
            'ouverte_a': heure(session.start_at),
            'fermee_par': session.aite_fermee_par_id.name or '',
            'fermee_a': heure(session.stop_at) if session.state in ('closing_control', 'closed')
            else '',
            'edite_a': heure(maintenant),
            'en_attente': int(en_attente or 0),
            'devise': devise,
            'ca': rnd(sum(commandes.mapped('amount_total'))),
            'ca_ventes': rnd(sum(ventes.mapped('amount_total'))),
            'tickets': len(ventes),
            'couverts': sum(ventes.mapped('aite_personnes')),
            'tables': sum(ventes.mapped('aite_tables')),
            'modes': modes,
            'encaisse': rnd(sum(m['montant'] for m in modes if m['nature'] != 'ardoise')),
            'cash': cash,
            'a_compter': [m for m in modes if m['nature'] == 'a_compter'],
            'a_rapprocher': [m for m in modes if m['nature'] == 'a_rapprocher'],
            'ouvertes': ouvertes,
            'ouvertes_total': faits['ouvertes_montant'],
            'ouvertes_envoyees': faits['ouvertes_envoyees_nombre'],
            'precedentes': precedentes,
            'annulations': annulations,
            'annulations_par_nature': list(par_nature.values()),
            'annulations_total': rnd(sum(traces.mapped('montant'))),
            'paiements_annules': paiements_annules,
            'paiements_annules_total': faits['paiements_annules_montant'],
            'remboursements': liste_remb,
            'remboursements_total': faits['remboursements_montant'],
            'remises': remises, 'prix_baisses': prix_baisses, 'offerts': offerts,
            'tickets_zero': [{'ref': o.name, 'table': o._aite_nom_table()} for o in tickets_zero],
            'monnaies': monnaies,
            'sans_trace': [{'ref': o.name, 'table': o._aite_nom_table(),
                            'montant': rnd(o.amount_total)} for o in sans_trace],
            'avant_ouverture': [{'ref': o.name, 'table': o._aite_nom_table(),
                                 'date': heure(o.date_order), 'montant': rnd(o.amount_total)}
                                for o in avant_ouverture],
            'ardoise': ardoise,
            'par_serveur': par_serveur,
            'precedente': prec,
            'ecart_ouverture': ecart_ouverture,
            'points': points,
            'faits': faits,
            'argent': argent,
        }

    # ------------------------------------------------------------------
    # Aides
    # ------------------------------------------------------------------

    @api.model
    def _aite_argent(self, montant, devise):
        """Un montant écrit comme sur les tickets : « 48 000 F »."""
        langue = self.env['res.lang']._lang_get(self.env.lang or self.env.user.lang or 'en_US')
        chiffres = '%.{}f'.format(devise.decimal_places)
        texte = langue.format(chiffres, devise.round(montant or 0.0), grouping=True) \
            if langue else chiffres % (montant or 0.0)
        texte = texte.replace('\u202f', '\u00a0')
        if devise.position == 'before':
            return '%s\u00a0%s' % (devise.symbol, texte)
        return '%s\u00a0%s' % (texte, devise.symbol)

    @api.model
    def _aite_duree(self, minutes):
        if minutes < 60:
            return "%d min" % max(minutes, 0)
        return "%d h %02d" % (minutes // 60, minutes % 60)

    @api.model
    def _aite_attendu_especes(self, session):
        """L'attendu des espèces d'une session (même calcul que la rubrique
        Espèces) : fond + paiements en espèces des additions réglées +
        entrées et sorties faites en caisse. Odoo d'avant mars 2025 compte
        aussi, dans son écart enregistré, les espèces saisies sur une addition
        restée ouverte puis annulée ; pas ce rapport."""
        session = session.sudo()
        especes = session.payment_method_ids.filtered(lambda m: m.type == 'cash')[:1]
        commandes = session.order_ids.filtered(lambda o: o.state not in ('draft', 'cancel'))
        paiements = commandes.payment_ids.filtered(lambda p: p.payment_method_id == especes) \
            if especes else commandes.payment_ids.browse()
        return session.currency_id.round(
            session.cash_register_balance_start + sum(paiements.mapped('amount'))
            + sum(self._aite_mouvements(session).mapped('amount')))

    @api.model
    def _aite_mouvements(self, session):
        """Les entrées et sorties d'espèces faites en caisse : les lignes du
        relevé de la session posées par ``try_cash_in_out`` (``employee_id``
        de pos_hr, ou la référence « <session>-<type>-<motif> »), sans les
        lignes qu'Odoo écrit à la clôture (total des espèces, écart)."""
        prefixe = '%s-' % session.name
        return session.sudo().statement_line_ids.filtered(
            lambda l: l.employee_id or (l.payment_ref or '').startswith(prefixe)
        ).sorted(lambda l: (l.create_date or fields.Datetime.now(), l.id))

    @api.model
    def _aite_ecart_de_cloture(self, session, mode):
        """L'écart compté à la clôture sur un mode de banque, lu comme le fait
        « Ventes du jour » d'Odoo : pour un mode regroupé, le paiement
        comptable de la session (``account.payment``, écart appliqué dessus) ;
        pour un mode « une écriture par paiement », l'écriture « Écart de
        clôture » (``_get_diff_account_move_ref``, dans la langue de la
        clôture), reconnue à son journal, à la session et au mode. 0 sans
        écart."""
        Paiements = self.env['account.payment'].sudo()
        if 'pos_session_id' in Paiements._fields and 'pos_payment_method_id' in Paiements._fields:
            paiements = Paiements.search([('pos_session_id', '=', session.id),
                                          ('pos_payment_method_id', '=', mode.id)])
            if paiements:
                montant = sum(session.order_ids.filtered(
                    lambda o: o.state not in ('draft', 'cancel')).payment_ids.filtered(
                    lambda p: p.payment_method_id == mode).mapped('amount'))
                return sum(paiements.mapped('amount_signed')) - montant
        journal = mode.journal_id
        if not journal:
            return 0.0
        for ecriture in self.env['account.move'].sudo().search([
                ('journal_id', '=', journal.id), ('ref', 'like', '(%s)' % session.name),
                ('state', '=', 'posted')]):
            if mode.name not in (ecriture.ref or ''):
                continue
            comptes = ecriture.line_ids.account_id
            if journal.loss_account_id and journal.loss_account_id in comptes:
                return -ecriture.amount_total
            if journal.profit_account_id and journal.profit_account_id in comptes:
                return ecriture.amount_total
        return 0.0

    @api.model
    def _aite_ttc(self, ligne, prix_unitaire, remise=0.0):
        """Le montant TTC de la ligne au prix ``prix_unitaire`` (prix de la
        ligne, hors ou toutes taxes comprises selon ses taxes) et à la remise
        ``remise`` (%)."""
        prix = (prix_unitaire or 0.0) * (1.0 - (remise or 0.0) / 100.0)
        taxes = ligne.tax_ids_after_fiscal_position
        if not taxes:
            return prix * ligne.qty
        return taxes.compute_all(prix, ligne.order_id.currency_id, ligne.qty,
                                 product=ligne.product_id,
                                 partner=ligne.order_id.partner_id)['total_included']

    @api.model
    def _aite_ligne_de_menu(self, ligne):
        """Une ligne d'un menu composé (combo) : son prix est une part du prix
        du menu, pas un prix baissé."""
        return bool(getattr(ligne, 'combo_parent_id', False)
                    or getattr(ligne, 'combo_line_ids', False))

    @api.model
    def _aite_prix_de_liste(self, ligne):
        """Le prix de la carte pour cette ligne : la liste de prix de
        l'addition, sinon le prix de vente de l'article."""
        liste = ligne.order_id.pricelist_id
        produit = ligne.product_id
        try:
            if liste:
                return liste._get_product_price(produit, ligne.qty or 1.0)
        except Exception:  # noqa: BLE001 — une liste de prix illisible : le prix de l'article
            pass
        return produit.lst_price


class PosSessionRapportFermeture(models.Model):
    _inherit = 'pos.session'

    def aite_rapport_fermeture(self, code=False, en_attente=0):
        """Requête de la caisse : le rapport avant fermeture de la session,
        en HTML (``{'html', 'session'}``). Il faut le code d'un employé de la
        société qui a le droit « rapport_fermeture » (chef de salle et
        au-dessus), vérifié par le serveur ; sans code, la personne dont le
        code vient d'autoriser la fermeture (fenêtre de fermeture ouverte).
        Refus rendu (``{'erreur': message}``), comme ``aite_fermer_caisse``.
        ``en_attente`` : les additions de la tablette pas encore arrivées
        (écrit en tête du rapport)."""
        self.ensure_one()
        if not self.config_id._aite_actif():
            raise UserError(_("Cette caisse n'est pas au service à table contrôlé."))
        refus = _("Seuls le chef de salle et le manager sortent le rapport avant fermeture.")
        if code:
            try:
                employe = self._aite_employe_par_code(code)
            except UserError as erreur:
                return {'erreur': erreur.args[0]}
        else:
            # Sans code : la fermeture autorisée il y a peu, caisse encore en
            # service (contrôle du 20/12/2026 : une autorisation restée d'une
            # fenêtre de fermeture quittée sans « Ignorer » servait sans
            # limite). Au-delà : la caisse demande le code.
            employe = self.sudo().aite_autorisation_id
            moment = self.sudo().aite_autorisation_le
            if not employe or self.state not in ('opened', 'closing_control') or not moment \
                    or fields.Datetime.now() - moment > datetime.timedelta(
                        minutes=MINUTES_AUTORISATION_RAPPORT):
                return {'erreur': _("Tapez le code d'un chef de salle ou du manager."),
                        'code_requis': True}
        if not regles.autorise(employe.sudo().aite_niveau_caisse, 'rapport_fermeture'):
            return {'erreur': refus}
        rapport = self.env['report.aite_pos_restaurant.rapport_fermeture']
        try:
            en_attente = max(0, int(en_attente or 0))
        except (TypeError, ValueError):
            en_attente = 0
        html = rapport._aite_rendre(self, en_attente=en_attente)
        self._message_log(body=_("Rapport avant fermeture sorti par %s", employe.name),
                          author_id=employe.sudo().work_contact_id.id or None)
        return {'html': str(html), 'session': self.name, 'employe': employe.name}

    def _aite_action_rapport(self, xmlid):
        """L'action du rapport, sans l'assistant « Configurer l'agencement
        de votre document » qu'Odoo ouvre à un administrateur tant que la
        société n'a pas choisi de mise en page : le rapport a sa propre mise
        en page (ticket 80 mm)."""
        return self.env.ref(xmlid).with_context(discard_logo_check=True)

    def action_aite_rapport_fermeture(self):
        """Bouton de la fiche de session : le rapport à l'écran."""
        return self._aite_action_rapport(
            'aite_pos_restaurant.action_rapport_fermeture').report_action(self)

    def action_aite_rapport_fermeture_pdf(self):
        """Bouton de la fiche de session : le PDF 80 mm."""
        return self._aite_action_rapport(
            'aite_pos_restaurant.action_rapport_fermeture_pdf').report_action(self)


class RapportFermetureChoix(models.TransientModel):
    """Point de Vente → Analyse et Restaurant → « Rapport de fermeture » :
    choisir une session (les sessions des sociétés de l'utilisateur, lues en
    ``sudo()`` après le contrôle du profil : le chef de salle n'a aucun droit
    sur les sessions)."""
    _name = 'aite.rapport.fermeture.choix'
    _description = "Rapport de fermeture : choix de la session"

    @api.model
    def _selection_sessions(self):
        rapport = self.env['report.aite_pos_restaurant.rapport_fermeture']
        if not rapport._aite_peut_lire():
            return []
        sessions = self.env['pos.session'].sudo().search(
            [('company_id', 'in', self.env.companies.ids),
             ('state', '!=', 'opening_control')], order='id desc', limit=60)
        etats = dict(self.env['pos.session']._fields['state']._description_selection(self.env))
        ouvertes = sessions.filtered(lambda s: s.state != 'closed')
        return [(str(s.id), "%s — %s (%s)" % (s.config_id.name, s.name, etats.get(s.state, '')))
                for s in ouvertes + (sessions - ouvertes)]

    @api.model
    def _session_par_defaut(self):
        choix = self._selection_sessions()
        return choix[0][0] if choix else False

    session = fields.Selection(selection='_selection_sessions', string="Session",
                               default=_session_par_defaut, required=True,
                               help="Les sessions encore ouvertes d'abord, puis les "
                                    "dernières fermées.")

    def _sessions(self):
        """La session choisie, si elle est dans la liste proposée (une
        session d'une autre société forcée par requête : rien)."""
        self.ensure_one()
        permises = {cle for cle, _libelle in self._selection_sessions()}
        return [int(self.session)] if self.session and self.session in permises else []

    def action_voir(self):
        return self.env['pos.session']._aite_action_rapport(
            'aite_pos_restaurant.action_rapport_fermeture').report_action(
            None, data={'session_ids': self._sessions()})

    def action_imprimer(self):
        return self.env['pos.session']._aite_action_rapport(
            'aite_pos_restaurant.action_rapport_fermeture_pdf').report_action(
            None, data={'session_ids': self._sessions()})
