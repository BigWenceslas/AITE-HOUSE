# -*- coding: utf-8 -*-
"""Les données de TEST du Restaurant Le Messager, générées une fois.

Tout est FICTIF (noms, codes, coûts, quantités) et sert à la démonstration,
à la formation et à la recette : les quatre tableaux de bord (Direction,
Achats, Stock & Inventaire, analyse de la caisse) affichent des chiffres dès
l'installation. Étapes, chacune faite UNE fois (registre
aite_resto_messager_demo.etapes), dans UNE seule société : la première qui
porte la caisse « Restaurant » (une seconde société de la base n'en reçoit
pas) :

1. l'équipe aux quatre niveaux de la caisse, avec un code : serveurs Brice
   1001, Nadège 1002, Loïc 1003 ; caissières Clarisse 2001, Prisca 2002 ;
   chef de salle Hervé 3001 ; manager Sandrine 4001 ;
2. trois comptes Odoo (mot de passe = identifiant, à changer) : « caisse »
   (la tablette), « manager » (caisse, rapports et les quatre tableaux de
   bord), « chef » (lecture des rapports du restaurant) ;
3. le coût estimé de chaque boisson suivie en stock (data/donnees_demo.json) ;
4. le stock de départ des boissons (un inventaire, il y a trois semaines) ;
5. trois fournisseurs fictifs et quatre commandes : trois réceptionnées et
   facturées (une payée, une à échéance proche, une en retard), une
   confirmée en attente de livraison ; prix d'achat en légère hausse ;
6. six journées de caisse, ouvertes et fermées avec les codes de l'équipe,
   avec des ventes payées dans les quatre modes du Messager (Espèces et
   Mobile Money ; chaque jour, une addition en Orange Money et une en
   Banque, depuis 18.0.1.0.5, et une vente à emporter payée en Emporté, à
   une table de la salle « À emporter », depuis 18.0.1.0.7), et une vente à
   l'ardoise d'un client fictif ;
7. un inventaire de contrôle avec quelques bouteilles manquantes (coulage).

Écritures techniques en ``sudo()``.
"""
import functools
import json
import logging
import os
from datetime import datetime, time, timedelta
from uuid import uuid4

from odoo import api, fields, models

from odoo.addons.aite_resto_messager.models.carte import MODULE_IDS

_logger = logging.getLogger(__name__)

REGISTRE = 'aite_resto_messager_demo.etapes'
MODULE_DEMO = '__aite_resto_messager_demo__'
CHEMIN_DONNEES = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data',
                              'donnees_demo.json')

# Codes de démonstration : le premier chiffre suit le niveau.
EQUIPE = [
    ("Brice", 'serveur', '1001'),
    ("Nadège", 'serveur', '1002'),
    ("Loïc", 'serveur', '1003'),
    ("Clarisse", 'caissiere', '2001'),
    ("Prisca", 'caissiere', '2002'),
    ("Hervé", 'superviseur', '3001'),
    ("Sandrine", 'manager', '4001'),
]
CODE_OUVERTURE = '2001'     # Clarisse, caissière
CODE_FERMETURE = '3001'     # Hervé, chef de salle

# Fournisseurs FICTIFS (aucun nom de vraie société).
FOURNISSEURS = [
    ('fournisseur_brasserie', "Brasserie du Wouri (fictif)", "Douala"),
    ('fournisseur_cave', "Cave de Bonanjo (fictif)", "Douala"),
    ('fournisseur_boissons', "Dépôt de boissons Akwa (fictif)", "Douala"),
]
CLIENT_ARDOISE = ('client_ardoise', "M. Essomba (client fictif)")

# Les commandes fournisseurs : (clé, fournisseur, il y a N jours, reçue,
# facture : None / 'payee' / 'proche' / 'retard', hausse du prix d'achat,
# [(clé produit, quantité)]).
ACHATS = [
    ('achat_1', 'fournisseur_brasserie', 18, True, 'payee', 0.00,
     [('castel_65cl', 48), ('export_33_65cl', 48), ('kadji_65cl', 24), ('booster_gin_65cl', 24)]),
    ('achat_2', 'fournisseur_boissons', 12, True, 'retard', 0.00,
     [('coca_cola_33cl', 48), ('fanta_33cl', 24), ('eau_minerale_05l', 48),
      ('eau_minerale_15l', 24), ('djino_1l', 12)]),
    ('achat_3', 'fournisseur_brasserie', 6, True, 'proche', 0.08,
     [('castel_65cl', 48), ('export_33_65cl', 24), ('castle_65cl', 24)]),
    ('achat_4', 'fournisseur_cave', 2, False, None, 0.05,
     [('tour_de_cantelou_rouge', 12), ('merlot', 6), ('moet', 3)]),
]

# Les ventes d'une journée de caisse (même panier chaque jour, décalé) :
# (clé produit, quantité). Plats sans stock et boissons suivies.
PANIERS = [
    [('poulet_dg_entier', 1), ('castel_65cl', 4), ('eau_minerale_15l', 1)],
    [('pizza_marguerite', 2), ('coca_cola_33cl', 2)],
    [('ndole_viande', 2), ('export_33_65cl', 3), ('jus_fruits_frais', 1)],
    [('bar_moyen', 1), ('tour_de_cantelou_blanc', 1), ('eau_minerale_05l', 2)],
    [('burger_poulet', 2), ('fanta_33cl', 1), ('sprite_33cl', 1)],
    [('brochettes_poulet', 3), ('kadji_65cl', 3), ('booster_mangue_65cl', 2)],
    [('omelette_fromage', 1), ('espresso', 2)],
    [('poulet_yassa', 1), ('castle_65cl', 2), ('malta_vanpur', 1)],
    [('mojito', 2), ('tour_de_cantelou_rouge', 1)],
    [('crepe_nutella', 2), ('milkshake', 2)],
]
JOURNEES = 6
HEURES = (12, 13, 13, 19, 20, 20, 21, 12, 21, 19)

# L'inventaire de contrôle (bouteilles manquantes : coulage).
MANQUANTS = [('castel_65cl', 3), ('baileys', 1), ('coca_cola_33cl', 2)]


@functools.lru_cache(maxsize=1)
def donnees_demo():
    with open(CHEMIN_DONNEES, encoding='utf-8') as fichier:
        return json.load(fichier)


class AiteRestoMessagerDemo(models.AbstractModel):
    _name = 'aite.resto.messager.demo'
    _description = "Données de test du Restaurant Le Messager (générées une fois)"

    # ------------------------------------------------------------------
    # Points d'entrée
    # ------------------------------------------------------------------

    @api.model
    def _generer_partout(self):
        """Installation et mise à niveau : chaque société qui porte la carte
        et la caisse du restaurant reçoit ses données de test (une fois)."""
        bilans = []
        for company in self.env['res.company'].sudo().search([]):
            if not company.chart_template:
                continue   # le plan comptable arrive après : models/account_chart_template.py
            env = self.env(context=dict(self.env.context, allowed_company_ids=[company.id]),
                           su=True)
            bilan = env[self._name]._generer_societe(company)
            _logger.info("Données de test Le Messager — %s : %s", company.name, bilan)
            bilans.append(bilan)
        return bilans

    @api.model
    def _generer_societe(self, company):
        """Les sept étapes, chacune une fois ; rend le bilan."""
        self = self.with_company(company).sudo()
        # Une seule société reçoit les données de test : les produits sont
        # partagés, une seconde société aurait des ventes sans stock de
        # départ, ni achats, ni comptes (données incohérentes).
        autres = {int(cle.split(':')[1]) for cle in self._registre()} - {company.id}
        if autres:
            societe = self.env['res.company'].browse(min(autres)).exists()
            return "données de test déjà générées dans la société %s : rien pour celle-ci" % (
                societe.name or "d'origine")
        caisse = self.env['aite.resto.messager.carte']._caisse_restaurant(company)
        if not caisse or not self._produit('castel_65cl'):
            return "carte non posée : aucune donnée de test"
        faites = []
        for etape, methode in (
                ('equipe', self._etape_equipe), ('comptes', self._etape_comptes),
                ('couts', self._etape_couts), ('stock_depart', self._etape_stock_depart),
                ('achats', self._etape_achats), ('ventes', self._etape_ventes),
                ('inventaire', self._etape_inventaire)):
            cle = '%s:%d' % (etape, company.id)
            if cle in self._registre():
                continue
            try:
                with self.env.cr.savepoint():
                    resultat = methode(company, caisse)
            except Exception as erreur:  # noqa: BLE001 — l'installation ne doit pas bloquer
                # Étape annulée (point de sauvegarde), non notée : rejouée à la
                # prochaine mise à niveau du module.
                _logger.exception("Données de test Le Messager — étape « %s »", etape)
                faites.append("%s (échec : %s)" % (etape, erreur))
                continue
            self._noter(cle)
            faites.append("%s (%s)" % (etape, resultat))
        return "faites cette fois : %s" % (", ".join(faites) or "rien, tout est déjà en place")

    # ------------------------------------------------------------------
    # Outils
    # ------------------------------------------------------------------

    def _registre(self):
        return set(json.loads(self.env['ir.config_parameter'].sudo().get_param(REGISTRE) or '[]'))

    def _noter(self, cle):
        Parametres = self.env['ir.config_parameter'].sudo()
        Parametres.set_param(REGISTRE, json.dumps(sorted(self._registre() | {cle})))

    def _produit(self, cle):
        """La variante du produit de la carte de clé ``cle`` (vide s'il a été supprimé)."""
        modele = self.env.ref('%s.produit_%s' % (MODULE_IDS, cle), raise_if_not_found=False)
        return modele.product_variant_id if modele else self.env['product.product']

    def _marquer(self, nom, enregistrement):
        Identifiants = self.env['ir.model.data'].sudo()
        if not Identifiants.search_count([('module', '=', MODULE_DEMO), ('name', '=', nom)]):
            Identifiants.create({'module': MODULE_DEMO, 'name': nom, 'model': enregistrement._name,
                                 'res_id': enregistrement.id, 'noupdate': True})

    def _ref(self, nom):
        return self.env.ref('%s.%s' % (MODULE_DEMO, nom), raise_if_not_found=False)

    @staticmethod
    def _jour(il_y_a, heure=10, minute=0):
        """Le jour J - ``il_y_a`` à l'heure dite (heure de Douala = UTC+1),
        en UTC pour la base."""
        jour = fields.Date.today()
        return datetime.combine(jour - timedelta(days=il_y_a), time(heure, minute)) - timedelta(hours=1)

    def _entrepot(self, caisse):
        return caisse.picking_type_id.warehouse_id or self.env['stock.warehouse'].search(
            [('company_id', '=', caisse.company_id.id)], limit=1)

    def _dater_mouvements(self, mouvements, quand):
        """Les mouvements faits aujourd'hui sont datés du jour de la donnée de
        test (stock de départ, réception), comme s'ils avaient eu lieu ce jour-là."""
        mouvements.write({'date': quand})
        mouvements.move_line_ids.write({'date': quand})

    # ------------------------------------------------------------------
    # 1-2. L'équipe et les comptes
    # ------------------------------------------------------------------

    def _etape_equipe(self, company, caisse):
        Employes = self.env['hr.employee'].with_context(active_test=False)
        codes_pris = set(Employes.search([('company_id', '=', company.id)]).mapped('pin'))
        creees = 0
        for nom, niveau, code in EQUIPE:
            if Employes.search_count([('name', '=', nom), ('company_id', '=', company.id)]):
                continue
            valeurs = {'name': nom, 'aite_niveau_caisse': niveau, 'company_id': company.id}
            if code not in codes_pris:
                valeurs['pin'] = code
            Employes.create(valeurs)
            creees += 1
        return "%d employés" % creees

    def _etape_comptes(self, company, caisse):
        Users = self.env['res.users'].with_context(no_reset_password=True, active_test=False)

        def groupes(*refs):
            return [(6, 0, [self.env.ref(r).id for r in ('base.group_user',) + refs])]

        # Chaque compte a un courriel : Odoo écrit l'ouverture et la fermeture
        # de la caisse au nom du compte connecté, et refuse sans courriel.
        comptes = [
            ('caisse', "Caisse de la salle", 'caisse@restaurant.example',
             groupes('point_of_sale.group_pos_user', 'account.group_account_invoice')),
            ('manager', "Manager de la salle", 'manager@restaurant.example', groupes(
                'point_of_sale.group_pos_manager', 'hr.group_hr_user',
                'account.group_account_invoice',
                'aite_pos_analytics.group_aite_pos_analytics_manager',
                'aite_pos_credit.group_pos_credit_user',
                'stock.group_stock_user', 'purchase.group_purchase_user')),
            ('chef', "Chef de salle (rapports)", 'chef@restaurant.example',
             groupes('aite_pos_restaurant.group_lecture_rapports')),
        ]
        crees = 0
        for login, nom, courriel, droits in comptes:
            if Users.search_count([('login', '=', login)]):
                continue
            Users.create({'login': login, 'name': nom, 'email': courriel, 'password': login,
                          'lang': 'fr_FR', 'tz': 'Africa/Douala', 'company_id': company.id,
                          'company_ids': [(6, 0, company.ids)], 'groups_id': droits})
            crees += 1
        return "%d comptes" % crees

    # ------------------------------------------------------------------
    # 3-4. Coûts estimés et stock de départ
    # ------------------------------------------------------------------

    def _etape_couts(self, company, caisse):
        n = 0
        for cle, d in donnees_demo()['boissons'].items():
            produit = self._produit(cle)
            if produit and not produit.standard_price:
                produit.standard_price = d['cout_estime']
                modele = produit.product_tmpl_id
                note = "Coût de test (fictif) : %d F, posé par le module de données de test." \
                    % d['cout_estime']
                modele.description = (modele.description or '') + "<p>%s</p>" % note
                n += 1
        return "%d coûts" % n

    def _etape_stock_depart(self, company, caisse):
        emplacement = self._entrepot(caisse).lot_stock_id
        Quants = self.env['stock.quant'].with_context(inventory_mode=True)
        quants = Quants.browse()
        for cle, d in donnees_demo()['boissons'].items():
            produit = self._produit(cle)
            if produit and produit.is_storable and not self.env['stock.move'].search_count(
                    [('product_id', '=', produit.id)]):
                quants |= Quants.create({'product_id': produit.id, 'location_id': emplacement.id,
                                         'inventory_quantity': d['stock_depart']})
        if quants:
            quants.action_apply_inventory()
            mouvements = self.env['stock.move'].search(
                [('product_id', 'in', quants.product_id.ids), ('is_inventory', '=', True)])
            self._dater_mouvements(mouvements, self._jour(21, 8))
        return "%d boissons en stock" % len(quants)

    # ------------------------------------------------------------------
    # 5. Les achats
    # ------------------------------------------------------------------

    def _etape_achats(self, company, caisse):
        Partenaires = self.env['res.partner']
        for cle, nom, ville in FOURNISSEURS:
            if not self._ref(cle):
                self._marquer(cle, Partenaires.create({
                    'name': nom, 'is_company': True, 'supplier_rank': 1, 'city': ville,
                    'country_id': company.country_id.id, 'company_id': company.id}))
        Commandes = self.env['purchase.order']
        n = 0
        for cle, fournisseur, il_y_a, recue, facture, hausse, lignes in ACHATS:
            if self._ref(cle):
                continue
            quand = self._jour(il_y_a, 9)
            valeurs_lignes = []
            for cle_produit, quantite in lignes:
                produit = self._produit(cle_produit)
                if not produit:
                    continue
                cout = donnees_demo()['boissons'][cle_produit]['cout_estime']
                valeurs_lignes.append((0, 0, {
                    'product_id': produit.id, 'product_qty': quantite,
                    'price_unit': round(cout * (1 + hausse)), 'taxes_id': [(6, 0, [])],
                    'date_planned': self._jour(il_y_a - 2 if il_y_a > 2 else -2, 9)}))
            commande = Commandes.create({
                'partner_id': self._ref(fournisseur).id, 'company_id': company.id,
                'date_order': quand, 'order_line': valeurs_lignes,
                'picking_type_id': self._entrepot(caisse).in_type_id.id,
            })
            self._marquer(cle, commande)
            commande.button_confirm()
            commande.date_approve = quand
            if recue:
                for reception in commande.picking_ids.filtered(lambda p: p.state not in ('done', 'cancel')):
                    for mouvement in reception.move_ids:
                        mouvement.quantity = mouvement.product_uom_qty
                    reception.move_ids.picked = True
                    reception.with_context(skip_backorder=True, skip_sms=True).button_validate()
                    self._dater_mouvements(reception.move_ids, self._jour(max(il_y_a - 2, 0), 10))
                    reception.date_done = self._jour(max(il_y_a - 2, 0), 10)
            if facture:
                self._facturer(commande, il_y_a, facture)
            n += 1
        return "%d commandes" % n

    def _facturer(self, commande, il_y_a, etat):
        commande.action_create_invoice()
        facture = commande.invoice_ids[:1]
        jour = fields.Date.today() - timedelta(days=il_y_a)
        echeance = {'payee': jour + timedelta(days=15),
                    'proche': fields.Date.today() + timedelta(days=4),
                    'retard': fields.Date.today() - timedelta(days=5)}[etat]
        facture.write({'invoice_date': jour, 'invoice_date_due': echeance,
                       'ref': "FAC-%s" % commande.name})
        if etat == 'retard':
            facture.invoice_date = jour - timedelta(days=30)
            facture.invoice_date_due = echeance
        facture.action_post()
        if etat == 'payee':
            self.env['account.payment.register'].with_context(
                active_model='account.move', active_ids=facture.ids).create(
                {'payment_date': jour + timedelta(days=3)})._create_payments()
        return facture

    # ------------------------------------------------------------------
    # 6. Les journées de caisse
    # ------------------------------------------------------------------

    def _etape_ventes(self, company, caisse):
        Sessions = self.env['pos.session']
        if Sessions.search_count([('config_id', '=', caisse.id), ('state', '!=', 'closed')]):
            return "une session de caisse est déjà ouverte : aucune vente de test"
        # Les modes reconnus comme le fait la carte (Orange Money, Mobile
        # Money, Banque, Espèces : aite_resto_messager 18.0.1.0.6), jamais
        # par leur place sur la caisse.
        Carte = self.env['aite.resto.messager.carte']
        par_cle = {}
        for mode in caisse.payment_method_ids:
            par_cle.setdefault(Carte._cle_du_mode(mode), mode)
        Methodes = self.env['pos.payment.method']
        especes = par_cle.get('especes') or Methodes
        mobile = par_cle.get('mobile_money') or Methodes
        orange = par_cle.get('orange_money') or Methodes
        banque = par_cle.get('banque') or Methodes
        emporte = par_cle.get('emporte') or Methodes
        # Les ventes « Emporté » (aite_resto_messager 18.0.1.0.7) : aux tables
        # de la salle « À emporter », une personne.
        salle_emporter = Carte._salle_emporter(caisse)
        tables_emporter = salle_emporter.table_ids.filtered('active').sorted('table_number') \
            if salle_emporter else self.env['restaurant.table']
        ardoise = caisse.payment_method_ids.filtered(lambda m: getattr(m, 'is_aite_credit', False))[:1]
        serveurs = self.env['hr.employee'].search(
            [('company_id', '=', company.id), ('aite_niveau_caisse', '=', 'serveur')])
        tables = caisse.floor_ids[:1].table_ids.sorted('table_number')
        client = self._ref(CLIENT_ARDOISE[0])
        if not client and ardoise:
            client = self.env['res.partner'].create({'name': CLIENT_ARDOISE[1], 'city': "Douala",
                                                     'phone': "+237 600 00 00 00"})
            self._marquer(CLIENT_ARDOISE[0], client)
        nb_ventes = 0
        for jour in range(JOURNEES, 0, -1):
            session = Sessions.create({'config_id': caisse.id, 'user_id': self.env.user.id})
            session.aite_ouvrir_caisse(CODE_OUVERTURE)
            session.set_opening_control(0, "")
            for i, panier in enumerate(PANIERS):
                rang = (i + jour) % len(PANIERS)
                lignes = [(self._produit(c), q) for c, q in PANIERS[rang] if self._produit(c)]
                if not lignes:
                    continue
                if ardoise and client and jour == 3 and i == 0:
                    methode, partenaire = ardoise, client
                elif i == 4 and orange:     # chaque jour, une addition en Orange Money
                    methode, partenaire = orange, False
                elif i == 6 and banque:     # et une en Banque
                    methode, partenaire = banque, False
                elif i == 8 and emporte:    # et une à emporter, payée en Emporté
                    methode, partenaire = emporte, False
                else:
                    methode, partenaire = (mobile if (i + jour) % 3 == 0 and mobile else especes), False
                quand = self._jour(jour, HEURES[i], (7 * i) % 60)
                if methode == emporte and tables_emporter:
                    table, personnes = tables_emporter[jour % len(tables_emporter)], 1
                else:
                    table, personnes = (tables[i % len(tables)] if tables else False), 2
                self._vendre(session, lignes, methode, partenaire, quand, table,
                             serveurs[i % len(serveurs)] if serveurs else False,
                             personnes=personnes)
                nb_ventes += 1
            especes_du_jour = sum(session.order_ids.payment_ids.filtered(
                lambda p: p.payment_method_id == especes).mapped('amount'))
            session.aite_fermer_caisse(CODE_FERMETURE)
            session.post_closing_cash_details(especes_du_jour)
            session.close_session_from_ui()
            session.write({'start_at': self._jour(jour, 8), 'stop_at': self._jour(jour, 23)})
            mouvements = session.picking_ids.move_ids | session.order_ids.picking_ids.move_ids
            self._dater_mouvements(mouvements, self._jour(jour, 23))
        return "%d journées, %d ventes" % (JOURNEES, nb_ventes)

    def _vendre(self, session, lignes, methode, partenaire, quand, table, serveur, personnes=2):
        """Une addition payée, envoyée par le chemin de la caisse (sync_from_ui)."""
        valeurs_lignes = []
        total = 0.0
        for produit, quantite in lignes:
            prix = produit.lst_price
            total += prix * quantite
            valeurs_lignes.append((0, 0, {
                'product_id': produit.id, 'qty': quantite, 'price_unit': prix, 'discount': 0,
                'price_subtotal': prix * quantite, 'price_subtotal_incl': prix * quantite,
                'tax_ids': [(6, 0, [])], 'full_product_name': produit.display_name,
                'uuid': str(uuid4())}))
        uuid = str(uuid4())
        self.env['pos.order'].sync_from_ui([{
            'uuid': uuid, 'name': "Commande %s" % uuid[:8], 'session_id': session.id,
            'pricelist_id': session.config_id.pricelist_id.id, 'user_id': self.env.user.id,
            'partner_id': partenaire.id if partenaire else False,
            'fiscal_position_id': False, 'to_invoice': False,
            'lines': valeurs_lignes,
            'payment_ids': [(0, 0, {'amount': total, 'payment_method_id': methode.id,
                                    'name': fields.Datetime.to_string(quand)})],
            'amount_paid': total, 'amount_total': total, 'amount_tax': 0, 'amount_return': 0,
            'date_order': fields.Datetime.to_string(quand), 'state': 'paid',
            'sequence_number': len(session.order_ids) + 1,
            'last_order_preparation_change': '{}',
            'table_id': table.id if table else False, 'customer_count': personnes,
            'employee_id': serveur.id if serveur else False,
        }])

    # ------------------------------------------------------------------
    # 7. L'inventaire de contrôle
    # ------------------------------------------------------------------

    def _etape_inventaire(self, company, caisse):
        emplacement = self._entrepot(caisse).lot_stock_id
        Quants = self.env['stock.quant'].with_context(inventory_mode=True)
        quants = Quants.browse()
        for cle, manquant in MANQUANTS:
            produit = self._produit(cle)
            quant = Quants.search([('product_id', '=', produit.id),
                                   ('location_id', '=', emplacement.id)], limit=1)
            if quant and quant.quantity > manquant:
                quant.inventory_quantity = quant.quantity - manquant
                quants |= quant
        if quants:
            quants.action_apply_inventory()
        return "%d écarts" % len(quants)
