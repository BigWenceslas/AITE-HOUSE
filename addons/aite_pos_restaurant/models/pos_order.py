# -*- coding: utf-8 -*-
"""L'addition côté serveur : qui a ouvert la table, quand, qui a encaissé,
qui a saisi quoi, ce qui est parti (spécification, T9, T11, T19, parties 3.1
et 4.2 ; incrément 3).

Le serveur écrit tout ce que la caisse lui envoie (``_process_order``) et
n'appelle jamais ``pos.order.line._is_field_accepted`` : les champs qu'il
tient seul sont donc retirés de la charge reçue (addition et commandes de
ligne), et des écritures directes du compte de la caisse.

- « Ouverte par », « Addition d'origine » et « Table du groupe » sont posés
  par la caisse à la création de l'addition, puis figés ;
- l'heure d'ouverture est posée par le serveur, à sa propre horloge, à la
  première synchronisation qui porte au moins une personne, ou à la première
  synchronisation d'un groupe (0 personne, voir plus bas) ; ensuite il
  n'accepte qu'une heure plus ancienne (réunion : la plus ancienne des deux
  tables ; part « 12B » : celle de l'origine) ;
- « Encaissée par » est l'employé de l'addition au moment du paiement (pos_hr
  y met la personne qui valide) ;
- à chaque synchronisation, chaque hausse de quantité d'une ligne va au
  journal des saisies, au nom de la personne identifiée sur le poste
  (contexte ``aite_employee_id`` posé par la caisse ; à défaut, l'employé de
  l'addition), sauf pendant une division ou une réunion (contexte
  ``aite_deplacement``) ; ce qui est parti (``aite_qte_envoyee``) suit les
  envois ;
- rien n'est refusé à la synchronisation (une erreur bloquerait toutes les
  synchronisations suivantes du poste, paiements compris) : un encaissement,
  un remboursement ou une vente sans table hors des droits, une table à 0
  personne, sont notés dans l'historique de l'addition.

Incrément 4 — annuler ce qui est parti (T9, T14, partie 4.2) :
- ``aite_autoriser_annulation`` est la requête de la fenêtre d'annulation :
  le code d'un responsable est vérifié par le serveur, le motif est exigé, la
  ligne du journal est écrite et le verrou (``aite_qte_envoyee``) baissé par
  le serveur lui-même ; une demande renvoyée avec la même clé rend la
  première réponse sans rien refaire ;
- ce qui arrive sans autorisation n'est jamais refusé, mais tracé au journal
  des annulations : une quantité envoyée qui baisse à la synchronisation
  (« Retrait sans code », hors division et réunion) et une addition qui porte
  encore des produits envoyés, annulée ou supprimée sans la fenêtre
  (« Annulation sans code ») — sauf l'addition absorbée par une réunion,
  marquée par la caisse (``aite_marquer_fusion``).

18.0.1.0.26 (décision du Messager du 20/12/2026 : « Tracer aussi
l'annulation des additions jamais envoyées ») : toute addition non vide
annulée en entier laisse aussi une ligne « Annulée sans envoi » par produit
pour la part qui n'était pas partie (``_aite_traces_sans_envoi``), quel que
soit le chemin : la fenêtre d'annulation d'une table ou « Annuler ces
tables » (avec son code et son motif), la fermeture sans rien d'envoyé
(``aite_noter_fermeture_sans_envoi`` : la personne qui ferme), la corbeille
ou « Annuler la table » sans envoi, une autre tablette, la gestion (sans
code, au nom de l'auteur, comme « Annulation sans code »). Écrit par le
serveur dans ``write`` et ``unlink`` : fiable même si la tablette n'est pas à
jour. Une quantité déjà tracée « sans envoi » ne l'est pas deux fois.

Hors du service à table contrôlé, rien de tout cela : la caisse n'est pas
touchée.

Plusieurs groupes sur une même table (demande du Messager : « sur une table,
deux groupes qui consomment et peuvent avoir deux factures séparées ») : le
premier groupe est l'addition de la table (« 12 ») ; un autre groupe est une
addition SANS table, nommée « 12B », qui garde sa table dans ``Table du
groupe`` (``aite_table_groupe_id``). Règle unique, ici comme en caisse :
« c'est un groupe si ``aite_table_groupe_id`` est rempli ET ``table_id`` est
vide ». Jamais deux additions en cours sur la même ``table_id`` : Odoo les
confondrait (``_get_open_order``). Le groupe compte 0 personne et 0 table
(``regles.compteurs`` n'est pas touché : il porte une origine), et il a sa
propre heure d'ouverture, posée à son premier enregistrement.

Une couleur par envoi (demande du Messager du 19/12/2026) : le numéro du
dernier envoi de la table (``aite_numero_envoi``) est tenu par le serveur
seul. Une synchronisation qui fait monter la quantité de préparation d'au
moins une ligne (``regles.envoi_parti``), hors division et réunion, sur une
addition encore en cours, est un envoi : l'addition prend le numéro qui suit
le plus grand des additions ouvertes de sa table (``regles.numero_suivant`` :
la table et ses groupes « 12B »). Le même envoi renvoyé (double toucher,
reconnexion), un envoi refusé (R29), un bon d'annulation seul ou une note
seule ne font rien monter. Une part née d'une division et l'addition qui en
absorbe une autre (réunion) reçoivent de la caisse le numéro de l'addition
d'où viennent leurs produits : accepté seulement pendant le déplacement, s'il
est plus grand et ne dépasse aucun numéro déjà donné dans la session. Le
numéro arrive sur les autres postes avec l'addition (synchronisation d'Odoo).

Incrément 6 — « Personnes et tables » (partie 5.2, T21) : quatre compteurs
calculés et stockés sur chaque addition (``regles.compteurs``), que la caisse
n'écrit jamais (``CHAMPS_SERVEUR``) ; une addition d'une caisse hors service à
table les a aussi (une vente sans personne y compte comme vente sans table).
"""
import json
import logging

from odoo import _, api, fields, models
from odoo.tools import float_compare

from . import regles
from .pos_order_line import CHAMPS_LIGNE_SERVEUR, contexte_synchro, dans_la_synchro
from .pos_session import contexte_serveur, ecrit_par_le_serveur

_logger = logging.getLogger(__name__)

# Écrits par le serveur seul : retirés de toute charge reçue. Les compteurs
# de « Personnes et tables » (incrément 6) et « Réunie à une autre table »
# (incrément 4) sont déjà dans la liste : la caisse ne les écrira jamais. Le
# mode de la caisse, lu sur la caisse, ne s'écrit jamais par l'addition.
CHAMPS_SERVEUR = (
    'aite_encaissee_par_id', 'aite_heure_ouverture', 'aite_fusionnee',
    'aite_tables', 'aite_personnes', 'aite_sans_table', 'aite_articles',
    'aite_mode_restaurant', 'aite_numero_envoi', 'aite_annulation_notee_par_id',
)
# Posés par la caisse à la création, puis figés.
CHAMPS_FIGES = ('aite_ouverte_par_id', 'aite_origine_uuid', 'aite_groupe_uuid',
                'aite_table_groupe_id')
ETATS_REGLES = ('paid', 'done', 'invoiced')
PRECISION = 6
NATURES_AUTORISEES = ('produit', 'table', 'fermeture')
# Les natures d'une addition annulée en entier (la part envoyée et la part
# jamais envoyée) : ce qui est déjà au journal n'est pas retracé.
NATURES_ADDITION = ('table', 'fermeture', 'annulation_sans_code', 'sans_envoi')


class PosOrder(models.Model):
    _inherit = 'pos.order'

    aite_ouverte_par_id = fields.Many2one(
        'hr.employee', string="Ouverte par", readonly=True, copy=False,
        index='btree_not_null',
        help="L'employé qui a ouvert la table, reconnu par son code. Ne change "
             "plus ensuite.")
    aite_heure_ouverture = fields.Datetime(
        string="Heure d'ouverture", readonly=True, copy=False,
        help="Le moment où le nombre de personnes a été validé, à l'horloge du "
             "serveur. L'alerte orange se compte depuis cette heure, même après "
             "un déplacement, une division ou une réunion.")
    aite_encaissee_par_id = fields.Many2one(
        'hr.employee', string="Encaissée par", readonly=True, copy=False,
        help="L'employé qui a validé le paiement avec son code.")
    aite_origine_uuid = fields.Char(
        string="Addition d'origine", readonly=True, copy=False,
        help="Rempli sur une part née d'une division (12B), et aussi sur un "
             "groupe ouvert à une table déjà ouverte (« Nouveau groupe à cette "
             "table ») : l'addition qui était affichée.")
    aite_groupe_uuid = fields.Char(
        string="Table divisée", readonly=True, copy=False,
        help="Rempli sur une part née d'une division : l'addition divisée la "
             "première fois (la table), pour toutes ses parts, parts de parts "
             "comprises (12B, 12BB). « Addition » montre ensemble les additions "
             "ouvertes d'un même groupe, même quand une part intermédiaire est "
             "déjà payée. Rempli aussi sur un groupe ouvert à une table déjà "
             "ouverte : c'est alors sa propre clé, « Addition » n'imprime que "
             "ce groupe (et ses parts s'il est divisé).")
    aite_table_groupe_id = fields.Many2one(
        'restaurant.table', string="Table du groupe", readonly=True, copy=False,
        ondelete='set null', index='btree_not_null',
        help="Rempli sur un groupe ouvert à une table déjà ouverte (« Nouveau "
             "groupe à cette table », 12B) : la table où ce groupe est assis. "
             "Le groupe n'a pas de table à lui (champ « Table » vide) : il a "
             "ses commandes, ses bons et son paiement, compte 0 table et 0 "
             "personne, et la table reste occupée sur le plan tant qu'il est "
             "ouvert.")
    aite_annulation_notee_par_id = fields.Many2one(
        'hr.employee', string="Annulation notée par", readonly=True, copy=False,
        ondelete='set null',
        help="Technique (18.0.1.0.26) : à la fermeture, « Annuler ces tables » "
             "sans aucun produit envoyé ; la personne dont le code autorise la "
             "fermeture. Quand l'addition est ensuite annulée, ses produits sont "
             "notés « Annulée sans envoi » à son nom, si cette fermeture est "
             "toujours autorisée ; une addition finalement payée ne laisse rien.")
    aite_parts_egales = fields.Integer(
        string="Partagée à parts égales", readonly=True, copy=False,
        help="Le nombre de personnes entre lesquelles la caissière a partagé "
             "l'addition à parts égales sur l'écran de paiement (0 : pas de "
             "partage). Le ticket l'écrit sous les paiements : « Partagée en "
             "3 parts égales », même réimprimé. Le serveur ne garde qu'un "
             "nombre possible (2 à 20, et pas plus que de paiements). "
             "L'addition reste une seule commande.")
    aite_numero_envoi = fields.Integer(
        string="Numéro du dernier envoi", readonly=True, copy=False, default=0,
        help="Le numéro du dernier « J'envoie » de la table qui a fait partir "
             "quelque chose en cuisine ou au bar (1 au premier envoi, puis 2, "
             "3…), compté par le serveur sur la table et ses groupes. Avec « Une "
             "couleur par envoi », le plan donne à la table la couleur de ce "
             "numéro ; 0 : rien n'est encore parti.")
    # Le bouton « Saisies » de la fiche suit le mode de la caisse, et non
    # « Ouverte par » : une addition ouverte avant la mise à niveau, ou une
    # copie ancienne, a des saisies sans « ouverte par ».
    aite_mode_restaurant = fields.Boolean(
        related='config_id.aite_mode_restaurant', string="Service à table contrôlé")
    aite_fusionnee = fields.Boolean(
        string="Réunie à une autre table", readonly=True, copy=False,
        help="Cette addition a été versée dans une autre table : son annulation "
             "n'est pas une annulation de produits.")
    # « Personnes et tables » (incrément 6, partie 5.2 ; T21) : quatre
    # compteurs calculés et stockés, lus par une vue croisée de l'écran des
    # commandes (pas de vue SQL). La règle est regles.compteurs ; l'action
    # ne garde que les additions réglées (ni ouvertes ni annulées : les tables
    # absorbées par une réunion sont annulées).
    aite_tables = fields.Integer(
        string="Tables", compute='_compute_aite_compteurs', store=True, readonly=True,
        help="1 pour une table encaissée (ou un numéro tapé) qui a au moins une "
             "personne ; 0 pour une part d'addition divisée, une vente sans table "
             "ou un remboursement : une table divisée ne compte qu'une fois.")
    aite_personnes = fields.Integer(
        string="Personnes", compute='_compute_aite_compteurs', store=True, readonly=True,
        help="Le nombre de personnes de la table, compté une seule fois : une part "
             "d'addition divisée en a 0, une réunion de tables additionne les "
             "personnes.")
    aite_sans_table = fields.Integer(
        string="Ventes sans table", compute='_compute_aite_compteurs', store=True,
        readonly=True,
        help="1 pour une vente au comptoir ou à emporter, sans table ni personne : "
             "elle est comptée à part, hors des tables et des personnes.")
    aite_articles = fields.Float(
        string="Articles", compute='_compute_aite_compteurs', store=True, readonly=True,
        digits='Product Unit of Measure',
        help="La somme des quantités vendues sur l'addition (une quantité "
             "négative ne compte pas).")

    # ------------------------------------------------------------------
    # Champs protégés (partie 3.1)
    # ------------------------------------------------------------------

    @api.model_create_multi
    def create(self, vals_list):
        if not ecrit_par_le_serveur(self.env):
            vals_list = [{champ: valeur for champ, valeur in vals.items()
                          if champ not in CHAMPS_SERVEUR} for vals in vals_list]
        return super().create(vals_list)

    def write(self, vals):
        if vals.get('state') == 'cancel':
            # Annulée par Odoo (caisse, fermeture, gestion), par une
            # synchronisation ou par remove_from_ui : jamais refusé, tracé.
            self._aite_tracer_annulation_sans_code()
        if ecrit_par_le_serveur(self.env):
            return super().write(vals)
        vals = {champ: valeur for champ, valeur in vals.items() if champ not in CHAMPS_SERVEUR}
        figes = [champ for champ in CHAMPS_FIGES if champ in vals]
        if figes and len(self) > 1:
            for commande in self:
                commande.write(vals)
            return True
        if figes and self:
            vals = {champ: valeur for champ, valeur in vals.items()
                    if not (champ in figes and self[champ])}
        return super().write(vals)

    # ------------------------------------------------------------------
    # La synchronisation de la caisse
    # ------------------------------------------------------------------

    def unlink(self):
        """Une addition en cours supprimée (gestion, requête) : ce qui était
        parti est tracé avant la suppression ; la trace lui survit."""
        self.filtered(lambda commande: commande.state == 'draft') \
            ._aite_tracer_annulation_sans_code()
        return super().unlink()

    @api.model
    def _process_order(self, order, existing_order):
        config = (existing_order or self.env['pos.session'].browse(
            order.get('session_id')).exists()).config_id
        if len(config) != 1 or not config._aite_actif():
            # Le partage à parts égales n'existe qu'au service à table contrôlé.
            order.pop('aite_parts_egales', None)
            return super()._process_order(order, existing_order)

        # 1. Ce que le serveur tient seul est retiré de la charge reçue.
        heure_recue = order.pop('aite_heure_ouverture', False)
        numero_recu = order.pop('aite_numero_envoi', 0)
        for champ in CHAMPS_SERVEUR + CHAMPS_LIGNE_SERVEUR:
            order.pop(champ, None)
        if existing_order:
            for champ in CHAMPS_FIGES:
                if existing_order[champ]:
                    order.pop(champ, None)
        for commande in order.get('lines') or []:
            if isinstance(commande, (list, tuple)) and len(commande) > 2 \
                    and isinstance(commande[2], dict):
                for champ in CHAMPS_LIGNE_SERVEUR:
                    commande[2].pop(champ, None)

        # 2. Photographie des lignes avant l'écriture.
        avant = {}
        if existing_order:
            for ligne in existing_order.lines:
                avant[ligne.uuid] = (ligne.qty, ligne.aite_qte_envoyee,
                                     ligne.aite_qte_preparation, ligne.product_id,
                                     ligne.full_product_name,
                                     existing_order._aite_prix_ttc(ligne))
        etait_reglee = bool(existing_order) and existing_order.state in ETATS_REGLES

        # 3. L'écriture d'Odoo, sous le jeton de la synchronisation : les
        # lignes qu'elle baisse ou supprime sont jugées par le bilan
        # ci-dessous, pas tracées une seconde fois (pos_order_line.py).
        synchro = contexte_synchro()
        order_id = super(PosOrder, self.with_context(**synchro))._process_order(
            order, existing_order.with_context(**synchro) if existing_order else existing_order)

        commande = self.browse(order_id).with_context(**contexte_serveur())
        commande._aite_verifier_parts_egales()
        commande._aite_apres_synchronisation(avant, heure_recue, etait_reglee, numero_recu)
        return order_id

    @staticmethod
    def _aite_parts_possibles(parts, paiements):
        """« Partagée en N parts égales » est possible : 2 à 20 personnes, et
        au moins autant de paiements encaissés (hors monnaie rendue)."""
        return 2 <= parts <= 20 and parts <= paiements

    def _aite_verifier_parts_egales(self):
        """Le nombre de parts vient de la caisse : il n'est gardé que s'il est
        possible, sinon l'addition dit « pas de partage » (0) et le ticket
        n'en parle pas."""
        for commande in self.filtered('aite_parts_egales'):
            paiements = commande.payment_ids.filtered(
                lambda paiement: not paiement.is_change
                and not commande.currency_id.is_zero(paiement.amount))
            if not self._aite_parts_possibles(commande.aite_parts_egales, len(paiements)):
                commande.aite_parts_egales = 0

    def _aite_apres_synchronisation(self, avant, heure_recue, etait_reglee, numero_recu=0):
        """Après l'écriture d'Odoo : heure, personnes, « encaissée par »,
        journal des saisies, quantités parties, numéro d'envoi, notes."""
        self.ensure_one()
        notes = []
        vals = {}

        # Une table à 0 personne est ramenée à 1 (l'étape « personnes » n'a
        # pas de zéro ; une copie ancienne ou forgée peut l'envoyer).
        personnes = self.customer_count
        if self.table_id and personnes < 1 and self.state != 'cancel':
            personnes = vals['customer_count'] = 1
            notes.append(_(
                "La table %(table)s est arrivée à 0 personne : ramenée à 1.",
                table=self.table_id.table_number))

        # L'heure d'ouverture, à l'horloge du serveur.
        maintenant = fields.Datetime.now()
        heure = self._aite_heure(heure_recue)
        actuelle = self.aite_heure_ouverture
        if heure and heure <= maintenant and (not actuelle or heure < actuelle):
            vals['aite_heure_ouverture'] = heure
        elif not actuelle and (personnes >= 1 or self._aite_est_un_groupe()):
            # Un groupe (12B) a 0 personne : il a pourtant sa propre heure,
            # posée ici à son premier enregistrement (l'alerte orange du plan
            # suit le groupe ouvert le plus ancien).
            vals['aite_heure_ouverture'] = maintenant

        # « Encaissée par » : l'employé de l'addition au paiement.
        if self.state in ETATS_REGLES and not etait_reglee and not self.aite_encaissee_par_id:
            employe = self.employee_id
            if employe:
                vals['aite_encaissee_par_id'] = employe.id
            notes += self._aite_notes_d_encaissement(employe, personnes)

        if vals:
            self.write(vals)
        envoi = self._aite_bilan_des_lignes(avant)
        self._aite_numeroter_envoi(envoi, numero_recu)
        for note in notes:
            self._message_log(body=note)

    def _aite_table_de_l_envoi(self):
        """La table dont l'addition porte la couleur sur le plan : la sienne
        (sa table parente si elle est liée), ou celle de son groupe (« 12B ») ;
        rien pour une part divisée, un numéro tapé, une vente sans table."""
        self.ensure_one()
        table = self.table_id or (self.aite_table_groupe_id if self._aite_est_un_groupe()
                                  else self.env['restaurant.table'])
        return table.parent_id or table

    def _aite_numeros_de_la_table(self):
        """Les numéros d'envoi des additions ouvertes de la même table
        (l'addition de la table et ses groupes), celle-ci comprise."""
        self.ensure_one()
        table = self._aite_table_de_l_envoi()
        if not table:
            return [self.aite_numero_envoi]
        liees = table | table.search([('parent_id', '=', table.id)])
        autres = self.search([
            ('id', '!=', self.id), ('state', '=', 'draft'),
            '|', ('table_id', 'in', liees.ids),
            '&', ('table_id', '=', False), ('aite_table_groupe_id', '=', table.id),
        ])
        return [self.aite_numero_envoi] + autres.mapped('aite_numero_envoi')

    def _aite_numeroter_envoi(self, envoi, numero_recu):
        """Le numéro d'envoi (voir l'en-tête) : un envoi parti prend le
        suivant de sa table ; pendant une division ou une réunion, le numéro
        reçu de la caisse (celui de l'addition d'où viennent les produits) est
        gardé s'il est plus grand et déjà donné dans la session."""
        self.ensure_one()
        if self.state != 'draft':
            return
        if self.env.context.get('aite_deplacement'):
            try:
                numero = int(numero_recu or 0)
            except (TypeError, ValueError):
                numero = 0
            if numero > self.aite_numero_envoi:
                self.env.cr.execute(
                    "SELECT COALESCE(MAX(aite_numero_envoi), 0) FROM pos_order WHERE session_id = %s",
                    [self.session_id.id])
                if numero <= self.env.cr.fetchone()[0]:
                    self.write({'aite_numero_envoi': numero})
            return
        if envoi:
            self.write({'aite_numero_envoi': regles.numero_suivant(
                self._aite_numeros_de_la_table())})

    def _aite_est_un_groupe(self):
        """Un groupe ouvert à une table déjà ouverte (12B) : il garde sa
        table dans « Table du groupe » et n'a pas de table à lui (même règle
        que ``PosStore.aiteEstUnGroupe`` en caisse). Porté ensuite sur une
        table libre, il devient l'addition de cette table : ce n'est plus un
        groupe."""
        self.ensure_one()
        return bool(self.aite_table_groupe_id) and not self.table_id

    @api.model
    def _aite_heure(self, valeur):
        if not valeur:
            return False
        try:
            return fields.Datetime.to_datetime(valeur)
        except (TypeError, ValueError):
            _logger.info("Restaurant : heure d'ouverture illisible ignorée (%r).", valeur)
            return False

    def _aite_hors_droits(self, employe):
        """Vrai si ``employe`` encaisse sans le droit « encaisser », ou
        rembourse sans le droit « rembourser » (même règle que les notes).
        Lu par le rapport avant fermeture (18.0.1.0.26) sur « encaissée
        par » : rien n'est stocké, au niveau actuel de l'employé."""
        if not employe:
            return False
        niveau = employe.sudo().aite_niveau_caisse
        return not regles.autorise(niveau, 'encaisser') or (
            self._aite_est_un_remboursement() and not regles.autorise(niveau, 'rembourser'))

    def _aite_notes_d_encaissement(self, employe, personnes):
        """Ce qui est encaissé hors des droits n'est pas refusé (la
        synchronisation ne doit jamais échouer) : c'est noté."""
        notes = []
        niveau = employe.sudo().aite_niveau_caisse if employe else False
        nom = employe.name if employe else _("personne")
        remboursement = self._aite_est_un_remboursement()
        if employe and not regles.autorise(niveau, 'encaisser'):
            notes.append(_(
                "Encaissée par %(nom)s, qui n'a pas le droit d'encaisser.", nom=nom))
        if remboursement and not regles.autorise(niveau, 'rembourser'):
            notes.append(_(
                "Remboursement validé par %(nom)s, qui n'a pas le droit de rembourser.",
                nom=nom))
        if (not self.table_id and personnes < 1 and not self.aite_origine_uuid
                and not remboursement and not self.config_id.aite_vente_sans_table):
            notes.append(_(
                "Encaissée comme vente sans table, alors que cette caisse ne "
                "l'ouvre pas (case « Autoriser la vente sans table » décochée)."))
        return notes

    def _aite_est_un_remboursement(self):
        if self.lines.filtered('refunded_orderline_id'):
            return True
        if not self.currency_id:
            return self.amount_total < 0
        return float_compare(self.amount_total, 0.0,
                             precision_rounding=self.currency_id.rounding) < 0

    @api.depends('customer_count', 'aite_origine_uuid', 'amount_total', 'currency_id',
                 'lines.qty', 'lines.refunded_orderline_id')
    def _compute_aite_compteurs(self):
        """« Personnes et tables » (partie 5.2) : ce que l'addition compte,
        selon ``regles.compteurs`` (une part « 12B » a 0 personne, une vente
        sans table compte à part, un remboursement ne compte pas)."""
        for commande in self:
            tables, personnes, sans_table = regles.compteurs(
                commande.customer_count, bool(commande.aite_origine_uuid),
                commande._aite_est_un_remboursement())
            commande.aite_tables = tables
            commande.aite_personnes = personnes
            commande.aite_sans_table = sans_table
            commande.aite_articles = regles.articles(commande.lines.mapped('qty'))

    # ------------------------------------------------------------------
    # Lignes : saisies et quantités parties
    # ------------------------------------------------------------------

    def _aite_quantites_de_preparation(self, uuids):
        """La quantité de préparation de chaque ligne : la somme des
        ``quantity`` de ``last_order_preparation_change`` qui la désignent
        (par son ``uuid``, ou par une clé qui commence par lui : la clé peut
        porter la note)."""
        try:
            changement = json.loads(self.last_order_preparation_change or '{}')
        except ValueError:
            changement = {}
        entrees = (changement.get('lines') or {}) if isinstance(changement, dict) else {}
        quantites = dict.fromkeys(uuids, 0.0)
        for cle, entree in entrees.items():
            if not isinstance(entree, dict):
                continue
            uuid = entree.get('uuid')
            if uuid not in quantites:
                uuid = next((u for u in quantites if u and str(cle).startswith(u)), None)
            if uuid is not None:
                quantites[uuid] += regles._nombre(entree.get('quantity'))
        return quantites

    def _aite_employe_de_saisie(self):
        """La personne identifiée sur le poste (contexte posé par la caisse),
        sinon l'employé de l'addition (pos_hr : la dernière personne qui a
        ajouté un produit)."""
        identifiant = self.env.context.get('aite_employee_id')
        employe = self.env['hr.employee']
        if isinstance(identifiant, int) and identifiant:
            employe = employe.sudo().browse(identifiant).exists()
            if employe and employe.company_id and employe.company_id != self.company_id:
                employe = self.env['hr.employee']
        return employe or self.employee_id.sudo()

    def _aite_depuis_la_gestion(self):
        """Vrai si l'écriture ne vient pas de la caisse (revue de
        l'incrément 4, constat 3). Vient de la caisse : la synchronisation (le
        contexte qu'elle pose), ou une requête du compte qui porte la session
        (``session_id.user_id`` : la tablette est ouverte sous ce compte).
        Vient de la gestion : une action de la gestion (menu « Action » de la
        liste ou de la fiche, qui pose ``active_model``), ou tout autre compte
        Odoo."""
        self.ensure_one()
        contexte = self.env.context
        if dans_la_synchro(self.env) or 'aite_employee_id' in contexte:
            return False
        if contexte.get('active_model'):
            return True
        return self.env.user != self.session_id.user_id

    def _aite_auteur_de_trace(self):
        """Qui a fait le geste tracé sans code (partie 4.2) : depuis la
        caisse, la personne identifiée sur le poste, sinon l'employé de
        l'addition ; depuis la gestion, l'utilisateur Odoo, sans employé
        (pos_hr remplit l'employé de toute addition : la serveuse n'y est pour
        rien). Rend ``(employé, nom)``."""
        self.ensure_one()
        if self._aite_depuis_la_gestion():
            return self.env['hr.employee'], self.env.user.name
        employe = self._aite_employe_de_saisie()
        return employe, (employe.name if employe else self.env.user.name)

    def _aite_nom_table(self):
        if self.table_id:
            return str(self.table_id.table_number)
        return self.floating_order_name or ''

    def _aite_bilan_des_lignes(self, avant):
        """Chaque hausse de quantité d'une ligne, vue par le serveur depuis
        la synchronisation précédente, est une saisie ; chaque baisse sous ce
        qui est parti, hors division et réunion, est un « Retrait sans code »
        (incrément 4). Rend vrai si la synchronisation porte un envoi parti
        (``regles.envoi_parti`` : une quantité de préparation qui monte, hors
        division et réunion), pour le numéro d'envoi.

        Limite (revue de l'incrément 3, à écrire dans les notes de version
        avec celles de la partie 8.3) : un second poste resté sur une copie
        ancienne qui renvoie une ligne plus basse, puis le premier poste qui
        renvoie la sienne, font noter deux fois la même unité. Le serveur ne
        distingue pas cette copie ancienne d'un vrai retrait suivi d'un ajout
        (« retirer puis rajouter », sans code ni trace, Q34) : plafonner la
        saisie au plus haut déjà noté ferait perdre l'ajout réel du second
        employé. Le journal garde donc chaque geste reçu."""
        deplacement = bool(self.env.context.get('aite_deplacement'))
        # Annulée par cette synchronisation : l'annulation a déjà été jugée
        # (write), les lignes ne sont plus suivies.
        annulee = self.state == 'cancel'
        lignes = {ligne.uuid: ligne for ligne in self.lines}
        uuids = set(avant) | set(lignes)
        preparation = self._aite_quantites_de_preparation(uuids)
        employe = None
        saisies = []
        retraits = []
        preparations = []
        for uuid in uuids:
            ligne = lignes.get(uuid)
            qte_avant, envoyee, prep_avant, produit, nom, prix = avant.get(
                uuid, (0.0, 0.0, 0.0, None, None, None))
            prep = preparation.get(uuid, 0.0)
            if ligne:
                preparations.append((prep_avant, prep))
            qte = ligne.qty if ligne else 0.0
            saisie, retrait, nouvelle = regles.bilan_ligne(
                envoyee, prep_avant, prep, qte_avant, qte, deplacement)
            # Une ligne négative qui n'est pas un remboursement (« +/- » sur
            # une ligne neuve) baisse l'addition comme un retrait (revue de
            # l'incrément 4, constat 1) ; bilan_ligne ne compte que le positif.
            if ligne and not deplacement and not ligne.refunded_orderline_id:
                retrait += regles.part_negative(qte_avant, qte)
            if ligne and not annulee and (
                    float_compare(nouvelle, ligne.aite_qte_envoyee, precision_digits=PRECISION)
                    or float_compare(prep, ligne.aite_qte_preparation,
                                     precision_digits=PRECISION)):
                ligne.write({'aite_qte_envoyee': nouvelle, 'aite_qte_preparation': prep})
            if retrait > 0 and not annulee:
                if employe is None:
                    employe = self._aite_employe_de_saisie()
                retraits.append(self._aite_valeurs_annulation(
                    uuid, ligne.product_id if ligne else produit,
                    (ligne.full_product_name if ligne else nom),
                    prix if prix is not None else self._aite_prix_ttc(ligne),
                    retrait, 'retrait_sans_code', serveur=employe))
            if saisie > 0:
                if employe is None:
                    employe = self._aite_employe_de_saisie()
                produit = ligne.product_id if ligne else produit
                saisies.append({
                    'date': fields.Datetime.now(),
                    'company_id': self.company_id.id,
                    'config_id': self.config_id.id,
                    'order_id': self.id,
                    'order_ref': self.pos_reference or self.name,
                    'table_nom': self._aite_nom_table(),
                    'ligne_uuid': uuid,
                    'produit_id': produit.id if produit else False,
                    'produit_nom': (ligne.full_product_name if ligne else nom)
                    or (produit.display_name if produit else False),
                    'quantite': saisie,
                    'employe_id': employe.id or False,
                    'employe_nom': employe.name or False,
                })
        if saisies:
            self.env['aite.restaurant.saisie'].sudo().create(saisies)
        if retraits:
            self.env['aite.restaurant.annulation'].sudo().create(retraits)
        # Un envoi parti (une couleur par envoi) : jamais pendant une division
        # ou une réunion, ni sur une addition annulée.
        return not deplacement and not annulee and regles.envoi_parti(preparations)

    # ------------------------------------------------------------------
    # Le journal des annulations (incrément 4)
    # ------------------------------------------------------------------

    def _aite_prix_ttc(self, ligne):
        """Le prix unitaire TTC d'une ligne, remise comprise."""
        if not ligne:
            return 0.0
        if ligne.qty:
            return ligne.price_subtotal_incl / ligne.qty
        prix = ligne.price_unit * (1.0 - (ligne.discount or 0.0) / 100.0)
        taxes = ligne.tax_ids_after_fiscal_position
        if taxes:
            return taxes.compute_all(prix, ligne.order_id.currency_id, 1.0,
                                     product=ligne.product_id,
                                     partner=ligne.order_id.partner_id)['total_included']
        return prix

    def _aite_valeurs_annulation(self, uuid, produit, nom_produit, prix, quantite, nature,
                                 serveur=None, serveur_nom=None, superieur=None, motif=None,
                                 commentaire=False, demande=False):
        """Une ligne du journal des annulations pour cette addition. Les noms
        sont recopiés."""
        self.ensure_one()
        devise = self.company_id.currency_id
        prix = devise.round(prix or 0.0)
        return {
            'date': fields.Datetime.now(),
            'company_id': self.company_id.id,
            'config_id': self.config_id.id,
            'session_id': self.session_id.id,
            'order_id': self.id,
            'order_ref': self.pos_reference or self.name,
            'table_nom': self._aite_nom_table(),
            'produit_id': produit.id if produit else False,
            'produit_nom': nom_produit or (produit.display_name if produit else False),
            'quantite': quantite,
            'prix_unitaire': prix,
            'montant': devise.round(quantite * prix),
            'serveur_id': serveur.id if serveur else False,
            'serveur_nom': serveur_nom or (serveur.name if serveur else False),
            'serveur_addition_nom': self._aite_serveur_de_l_addition().name or False,
            'superieur_id': superieur.id if superieur else False,
            'superieur_nom': superieur.name if superieur else False,
            'motif_id': motif.id if motif else False,
            'motif_nom': motif.name if motif else False,
            'commentaire': commentaire or False,
            'autorisee': bool(superieur),
            'type_annulation': nature,
            'ligne_uuid': uuid,
            'demande_uuid': demande or False,
        }

    def _aite_serveur_de_l_addition(self):
        """Le serveur de l'addition : « ouverte par », à défaut l'employé
        (lu en ``sudo()`` : le compte de la caisse ne lit pas les employés)."""
        self.ensure_one()
        return (self.aite_ouverte_par_id or self.employee_id).sudo()

    def _aite_traces_sans_envoi(self, serveur=None, serveur_nom=None, superieur=None,
                                motif=None, commentaire=False, demande=False):
        """Les lignes « Annulée sans envoi » des additions ``self``, annulées
        en entier (18.0.1.0.26) : pour chaque produit vendu (quantité
        positive), la part qui n'est pas partie en cuisine ou au bar
        (quantité − ``aite_qte_envoyee``), moins ce qui est déjà au journal
        pour cette ligne au titre de l'annulation de l'addition entière
        (``NATURES_ADDITION`` : la fenêtre d'annulation a écrit la part
        envoyée et la part non envoyée et baissé le verrou, puis
        l'annulation d'Odoo arrive). Une addition vide, réunie à une
        autre (``aite_fusionnee``), déjà réglée ou annulée, ou d'une caisse
        hors service à table : rien. Rend les valeurs à créer (ne crée rien).
        ``demande`` : la clé de la fenêtre d'annulation, suffixée (une même
        ligne peut avoir sa part envoyée et sa part non envoyée)."""
        commandes = self.filtered(
            lambda c: c.state == 'draft' and not c.aite_fusionnee and c.config_id
            and c.config_id._aite_actif())
        if not commandes:
            return []
        deja = {}
        for trace in self.env['aite.restaurant.annulation'].sudo().search([
                ('order_id', 'in', commandes.ids),
                ('type_annulation', 'in', NATURES_ADDITION)]):
            cle = (trace.order_id.id, trace.ligne_uuid)
            deja[cle] = deja.get(cle, 0.0) + trace.quantite
        valeurs = []
        for commande in commandes:
            responsable = superieur
            if serveur or serveur_nom:
                auteur, nom = serveur, serveur_nom
            elif commande._aite_annulation_notee_valable():
                # « Annuler ces tables » à la fermeture, sans rien d'envoyé :
                # la personne qui ferme, notée avant l'annulation.
                auteur = responsable = commande.aite_annulation_notee_par_id.sudo()
                nom = auteur.name
            else:
                auteur, nom = commande._aite_auteur_de_trace()
            for ligne in commande.lines:
                if float_compare(ligne.qty, 0.0, precision_digits=PRECISION) <= 0:
                    continue
                # Ce qui est déjà annulé avec le code mais pas encore retiré
                # de la ligne par la tablette (aite_qte_annulee_attente) n'est
                # pas une part « jamais envoyée » (contrôle du 20/12/2026).
                reste = ligne.qty - max(ligne.aite_qte_envoyee, 0.0) \
                    - max(ligne.aite_qte_annulee_attente, 0.0) \
                    - deja.get((commande.id, ligne.uuid), 0.0)
                if float_compare(reste, 0.0, precision_digits=PRECISION) <= 0:
                    continue
                valeurs.append(commande._aite_valeurs_annulation(
                    ligne.uuid, ligne.product_id, ligne.full_product_name,
                    commande._aite_prix_ttc(ligne), reste, 'sans_envoi',
                    serveur=auteur or None, serveur_nom=nom, superieur=responsable,
                    motif=motif, commentaire=commentaire,
                    demande=('%s:sans-envoi' % demande) if demande else False))
        return valeurs

    def _aite_annulation_notee_valable(self):
        """Vrai si l'annulation de l'addition a été notée à la fermeture
        (``aite_noter_fermeture_sans_envoi``) et que cette fermeture est
        toujours autorisée par la même personne (une fermeture abandonnée ne
        compte plus)."""
        self.ensure_one()
        notee = self.aite_annulation_notee_par_id
        session = self.session_id.sudo()
        return bool(notee) and session.state in ('opened', 'closing_control') \
            and session.aite_autorisation_id == notee

    @api.model
    def aite_noter_fermeture_sans_envoi(self, order_ids):
        """Requête de la caisse, à la fermeture, juste avant « Annuler ces
        tables » quand aucune de ces additions ne porte de produit envoyé (pas
        de fenêtre d'annulation, donc ni code ni motif) : la personne dont le
        code vient d'autoriser la fermeture (``aite_autorisation_id`` de la
        session, vérifié par le serveur) est notée sur ces additions
        (``aite_annulation_notee_par_id``). Rien n'est écrit au journal ici :
        c'est l'annulation elle-même qui écrit « Annulée sans envoi » à son
        nom, « demandée » et « autorisée » par elle, si la fermeture est
        toujours autorisée (contrôle du 20/12/2026 : écrite ici, la trace
        restait quand la fermeture était abandonnée et la table payée).
        Sans fermeture autorisée sur la session : rien (l'annulation d'Odoo
        qui suit écrit alors la trace sans code). Rend le nombre
        d'additions notées."""
        identifiants = [i for i in (order_ids or []) if isinstance(i, int)]
        commandes = self.browse(identifiants).exists().filtered(
            lambda c: c.state == 'draft' and c.config_id._aite_actif())
        notees = self.browse()
        for session in commandes.session_id:
            session = session.sudo()
            responsable = session.aite_autorisation_id
            if not responsable or session.state not in ('opened', 'closing_control'):
                continue
            a_noter = commandes.filtered(lambda c, s=session: c.session_id == s)
            a_noter.with_context(**contexte_serveur()).write(
                {'aite_annulation_notee_par_id': responsable.id})
            notees |= a_noter
        return len(notees)

    def _aite_tracer_retrait(self, ligne, retrait, prix):
        """Une ligne envoyée baissée directement (hors synchronisation) :
        « Retrait sans code »."""
        self.ensure_one()
        employe, nom = self._aite_auteur_de_trace()
        self.env['aite.restaurant.annulation'].sudo().create(self._aite_valeurs_annulation(
            ligne.uuid, ligne.product_id, ligne.full_product_name, prix, retrait,
            'retrait_sans_code', serveur=employe or None, serveur_nom=nom))

    def _aite_tracer_annulation_sans_code(self):
        """Une addition en cours qui porte encore des produits envoyés,
        annulée sans la fenêtre d'annulation (sans autorisation de table ni
        réunion) : une ligne « Annulation sans code » par produit, et le
        verrou retombe ; la part jamais envoyée de chaque produit, « Annulée
        sans envoi » (18.0.1.0.26). Jamais d'erreur : la synchronisation du poste, qui
        renvoie cette annulation à chaque fois, resterait bloquée.
        Demandée par : depuis la caisse, la personne identifiée ou l'employé
        de l'addition ; depuis la gestion, l'utilisateur Odoo
        (``_aite_auteur_de_trace``)."""
        traces = []
        for commande in self:
            if (commande.state != 'draft' or commande.aite_fusionnee
                    or not commande.config_id or not commande.config_id._aite_actif()):
                continue
            # La part jamais envoyée (18.0.1.0.26), avant que le verrou ne
            # retombe : « Annulée sans envoi », au même auteur.
            traces += commande._aite_traces_sans_envoi()
            lignes = commande.lines.filtered(lambda ligne: ligne.aite_qte_envoyee > 0)
            if not lignes:
                continue
            employe, nom = commande._aite_auteur_de_trace()
            for ligne in lignes:
                traces.append(commande._aite_valeurs_annulation(
                    ligne.uuid, ligne.product_id, ligne.full_product_name,
                    commande._aite_prix_ttc(ligne), ligne.aite_qte_envoyee,
                    'annulation_sans_code', serveur=employe or None, serveur_nom=nom))
            lignes.with_context(**contexte_serveur()).write({'aite_qte_envoyee': 0.0})
        if traces:
            self.env['aite.restaurant.annulation'].sudo().create(traces)

    def _aite_refus_annulation(self, message):
        return {'erreur': message}

    def _aite_r8(self):
        return _("Ce code ne peut pas annuler. Il faut celui d'un chef de salle, d'un "
                 "superviseur ou du manager.")

    def _aite_demande_incomplete(self):
        return _("Demande d'annulation incomplète.")

    @api.model
    def _aite_meme_demande(self, deja, identifiants, lignes, nature):
        """Les traces d'une clé déjà enregistrée portent-elles sur la demande
        reçue : même nature, additions parmi celles demandées et, pour un
        produit, les mêmes lignes ?"""
        if set(deja.mapped('type_annulation')) != {nature}:
            return False
        commandes = {trace.order_id.id for trace in deja}
        if False in commandes or not commandes <= set(identifiants):
            return False
        if nature == 'produit':
            demandees = {demande.get('uuid') for demande in lignes or []
                         if isinstance(demande, dict)}
            return demandees == set(deja.mapped('ligne_uuid'))
        return True

    def _aite_r26(self):
        return _("Ce produit vient d'être annulé sur un autre poste. Rien n'a changé ici.")

    @api.model
    def aite_autoriser_annulation(self, order_ids, lignes, code, motif_id, commentaire=False,
                                  demandeur_id=False, demande_uuid=False, nature='produit'):
        """Requête de la fenêtre d'annulation (T9 ; partie 4.2).

        - ``order_ids`` : les additions (une, ou les tables encore ouvertes à
          la fermeture), en cours, d'une même caisse au service à table
          contrôlé ;
        - ``lignes`` : pour un produit, ``[{'uuid', 'quantite'}]`` ; pour une
          table ou la fermeture, ``False`` : tout ce qui est parti, d'après le
          serveur ;
        - ``code`` : le code d'un employé actif de la société, au niveau
          « annuler_envoye » (chef de salle, superviseur, manager), sinon R8 ;
        - ``motif_id``, ``commentaire`` : le motif touché, sa précision (R24
          pour un motif qui l'exige) ;
        - ``demandeur_id`` : la personne identifiée sur le poste ;
        - ``demande_uuid`` : la clé de la demande ; une demande déjà
          enregistrée avec cette clé rend la première réponse, sans rien
          refaire (réponse perdue, nouvel essai), si elle porte sur les mêmes
          additions et les mêmes lignes ; sinon, « Demande d'annulation
          incomplète. » ;
        - ``nature`` : ``produit``, ``table`` ou ``fermeture``.

        Écrit les lignes du journal et baisse lui-même ``aite_qte_envoyee`` :
        une copie de poste en retard ne relève pas le verrou (seul un nouvel
        envoi le fait). Le refus est **rendu** (``{'erreur': message}``), comme
        pour l'ouverture et la fermeture de la caisse : la fenêtre l'affiche
        et rien n'est écrit. Rend ``{'superieur_id', 'superieur_nom',
        'quantites': {uuid de ligne: quantité annulée}}`` ; pour une demande
        renvoyée, les quantités de la première fois (la caisse applique
        celles-là)."""
        Journal = self.env['aite.restaurant.annulation'].sudo()
        if not demande_uuid or not isinstance(demande_uuid, str) \
                or nature not in NATURES_AUTORISEES:
            return self._aite_refus_annulation(self._aite_demande_incomplete())
        identifiants = [i for i in (order_ids or []) if isinstance(i, int)]
        if identifiants:
            # Deux demandes simultanées avec la même clé (réponse perdue, puis
            # nouvel essai alors que la première tourne encore) : la seconde
            # attend la première ; son instantané est alors périmé, Odoo la
            # rejoue, et elle trouve la première réponse ci-dessous.
            self.env.cr.execute(
                "SELECT id FROM pos_order_line WHERE order_id IN %s FOR UPDATE",
                [tuple(identifiants)])
        deja = Journal.search([('demande_uuid', '=', demande_uuid)])
        if deja:
            # La première réponse, seulement pour la même demande (mêmes
            # additions, même nature, mêmes lignes) : une clé rejouée ailleurs
            # ne rend rien d'une autre addition (revue, constat 4).
            if not self._aite_meme_demande(deja, identifiants, lignes, nature):
                return self._aite_refus_annulation(self._aite_demande_incomplete())
            return {'superieur_id': deja[0].superieur_id.id,
                    'superieur_nom': deja[0].superieur_nom,
                    'quantites': {trace.ligne_uuid: trace.quantite for trace in deja}}

        commandes = self.browse(identifiants).exists()
        config = commandes.config_id
        if not commandes or len(config) != 1 or not config._aite_actif():
            return self._aite_refus_annulation(
                _("Cette caisse n'est pas au service à table contrôlé."))
        if len(commandes) != len(set(identifiants)) or \
                any(commande.state != 'draft' for commande in commandes):
            return self._aite_refus_annulation(self._aite_r26())

        employe = self.env['hr.employee']
        if regles.code_valide(code):
            employe = employe.sudo().search([
                ('company_id', '=', config.company_id.id),
                ('aite_niveau_caisse', '!=', False),
                ('pin', '=', code),
            ], limit=1)
        if not employe or not regles.autorise(employe.aite_niveau_caisse, 'annuler_envoye'):
            return self._aite_refus_annulation(self._aite_r8())

        motif = self.env['aite.restaurant.motif'].sudo().with_context(active_test=False) \
            .browse(motif_id if isinstance(motif_id, int) else []).exists()
        if not motif:
            return self._aite_refus_annulation(
                _("Motif inconnu : rouvrez la fenêtre d'annulation."))
        precision = commentaire.strip() if isinstance(commentaire, str) else ''
        if motif.precision_requise and not precision:
            return self._aite_refus_annulation(_("Écrivez en quelques mots pourquoi."))

        a_annuler = []
        if nature == 'produit':
            uuids = [demande.get('uuid') for demande in lignes or [] if isinstance(demande, dict)]
            if len(uuids) != len(set(uuids)):
                # La même ligne deux fois (requête forgée) : chaque quantité
                # passerait seule le contrôle (revue, constat 5).
                return self._aite_refus_annulation(self._aite_demande_incomplete())
            for demande in lignes or []:
                if not isinstance(demande, dict):
                    return self._aite_refus_annulation(self._aite_r26())
                quantite = regles._nombre(demande.get('quantite'))
                ligne = commandes.lines.filtered(lambda l: l.uuid == demande.get('uuid'))
                if len(ligne) != 1 or quantite <= 0 or float_compare(
                        quantite, ligne.aite_qte_envoyee, precision_digits=PRECISION) > 0:
                    return self._aite_refus_annulation(self._aite_r26())
                a_annuler.append((ligne, quantite))
            if not a_annuler:
                return self._aite_refus_annulation(self._aite_r26())
        else:
            a_annuler = [(ligne, ligne.aite_qte_envoyee) for ligne in commandes.lines
                         if ligne.aite_qte_envoyee > 0]

        demandeur = self.env['hr.employee'].sudo().browse(
            demandeur_id if isinstance(demandeur_id, int) else []).exists()
        if demandeur and demandeur.company_id and demandeur.company_id != config.company_id:
            demandeur = self.env['hr.employee']
        traces = []
        if nature != 'produit':
            # La table entière : la part jamais envoyée aussi (18.0.1.0.26),
            # avec le même code et le même motif, avant le verrou.
            traces += commandes._aite_traces_sans_envoi(
                serveur=demandeur or None, superieur=employe, motif=motif, commentaire=precision, demande=demande_uuid)
        for ligne, quantite in a_annuler:
            commande = ligne.order_id
            traces.append(commande._aite_valeurs_annulation(
                ligne.uuid, ligne.product_id, ligne.full_product_name,
                commande._aite_prix_ttc(ligne), quantite, nature,
                serveur=demandeur or commande.employee_id.sudo() or None,
                superieur=employe, motif=motif, commentaire=precision,
                demande=demande_uuid))
            valeurs_ligne = {'aite_qte_envoyee': max(ligne.aite_qte_envoyee - quantite, 0.0)}
            if nature == 'produit':
                # La tablette retire ce produit de la ligne à sa prochaine
                # synchronisation ; d'ici là, cette quantité n'est pas une
                # part « jamais envoyée » (_aite_traces_sans_envoi).
                valeurs_ligne['aite_qte_annulee_attente'] = \
                    ligne.aite_qte_annulee_attente + quantite
            ligne.with_context(**contexte_serveur()).write(valeurs_ligne)
        if traces:
            Journal.create(traces)
        return {'superieur_id': employe.id, 'superieur_nom': employe.name,
                'quantites': {ligne.uuid: quantite for ligne, quantite in a_annuler}}

    @api.model
    def aite_marquer_fusion(self, order_id):
        """Requête de la caisse, juste avant d'annuler l'addition absorbée par
        « Déplacer ou réunir » : ce n'est pas une annulation de produits.
        Déclaratif, comme l'identité dans pos_hr (partie 8.3)."""
        commande = self.browse(order_id if isinstance(order_id, int) else []).exists()
        if commande and commande.state == 'draft' and commande.config_id._aite_actif():
            commande.with_context(**contexte_serveur()).write({'aite_fusionnee': True})
            commande.lines.with_context(**contexte_serveur()).write({'aite_qte_envoyee': 0.0})
        return True

    # ------------------------------------------------------------------
    # Fiche de l'addition
    # ------------------------------------------------------------------

    def action_aite_annulations(self):
        """Bouton « Annulations » de la fiche : le journal filtré sur
        l'addition."""
        self.ensure_one()
        action = self.env['ir.actions.act_window']._for_xml_id(
            'aite_pos_restaurant.action_restaurant_annulation')
        action['domain'] = [('order_id', '=', self.id)]
        action['context'] = {'create': False}
        return action

    def action_aite_saisies(self):
        """Bouton « Saisies » de la fiche : le journal filtré sur l'addition."""
        self.ensure_one()
        action = self.env['ir.actions.act_window']._for_xml_id(
            'aite_pos_restaurant.action_restaurant_saisie')
        action['domain'] = [('order_id', '=', self.id)]
        action['context'] = {'create': False}
        return action
