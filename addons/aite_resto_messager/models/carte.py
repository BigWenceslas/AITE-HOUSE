# -*- coding: utf-8 -*-
"""La carte finale du Restaurant Le Messager, posée UNE FOIS.

Source unique : data/carte_finale.json (généré depuis le menu final PDF ; voir
CARTE_FINALE.md dans le dossier de livraison). Ce fichier ne contient AUCUNE
donnée de test : ni coût, ni stock, ni équipe. Ce qui est posé :

- la société « Restaurant Le Messager », à Douala, seulement si elle porte
  encore un nom par défaut (un vrai nom n'est jamais changé) ;
- sur la caisse « Restaurant » au service à table contrôlé (créée par
  aite_pos_restaurant) : une salle de 12 tables, configuration de départ à
  ajuster par le client, et « Grouper les produits par famille sur
  l'addition et le ticket » coché une fois ;
- les familles de caisse (pos.category) et les catégories de produit
  (product.category) du même nom, dans le même arbre (3 niveaux au plus) ;
  « Bar » et ses sous-catégories en « Coût moyen (AVCO) » ;
- les choix sans supplément (attributs « sans variante », aucun supplément
  de prix) ;
- tous les produits du menu final, aux prix du menu, en FCFA, sans taxe ;
  produits partagés entre les sociétés (aucune société sur la fiche) ;
  boissons revendues suivies en stock, coût vide.

Règle « la carte appartient au client » : ce que la base a reçu est retenu
dans le paramètre système aite_resto_messager.elements_poses. Une mise à
niveau (ou le menu « Poser la carte Le Messager ») ne modifie JAMAIS un
élément existant (nom, prix, coût, famille, catégorie, note, taxes, suivi en
stock, choix, présence en caisse, archivage) et ne recrée jamais un élément
que la base a déjà reçu (le client l'a supprimé) : elle pose seulement ce
qu'une version suivante du module ajoute à la carte.

Toutes les écritures sont techniques, en ``sudo()`` (le manager du
restaurant n'a pas les droits produit ni comptabilité).
"""
import functools
import json
import logging
import os
import re
import unicodedata

from odoo import _, api, models

_logger = logging.getLogger(__name__)

# Les identifiants externes de la carte (« produit_<clé> », « famille_<clé> »…)
# sont rangés sous ce nom de module fictif : désinstaller le module ne
# supprime pas la carte du client.
MODULE_IDS = '__aite_resto_messager__'
REGISTRE = 'aite_resto_messager.elements_poses'
CHEMIN_CARTE = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data',
                            'carte_finale.json')
NOMS_PAR_DEFAUT = ("My Company", "YourCompany", "Ma société", "Votre société",
                   "Mon entreprise", "Restaurant de démonstration")
NOM_SOCIETE = "Restaurant Le Messager"


@functools.lru_cache(maxsize=1)
def charger_carte():
    """La carte finale (data/carte_finale.json), lue une fois par processus."""
    with open(CHEMIN_CARTE, encoding='utf-8') as fichier:
        return json.load(fichier)


def familles_a_plat(carte=None):
    """[(nom, nom du parent ou None, rang, couleur, imprimante)] dans l'ordre de l'arbre."""
    sortie = []

    def descendre(noeuds, parent, imprimante):
        for rang, noeud in enumerate(noeuds, start=1):
            impr = noeud.get('imprimante') or imprimante
            sortie.append((noeud['nom'], parent, rang, noeud.get('couleur_caisse'), impr))
            descendre(noeud['enfants'], noeud['nom'], impr)

    descendre((carte or charger_carte())['arbre'], None, None)
    return sortie


def cle_de(nom):
    """Le nom en clé d'identifiant externe (« Café & thé » → « cafe_the »)."""
    texte = nom.replace('œ', 'oe').replace('Œ', 'Oe')
    ascii_ = unicodedata.normalize('NFKD', texte).encode('ascii', 'ignore').decode()
    return re.sub(r'[^a-z0-9]+', '_', ascii_.lower()).strip('_')


def nombre(n, singulier, pluriel=None):
    return "%d %s" % (n, singulier if n in (0, 1) else (pluriel or singulier + 's'))


class AiteRestoMessagerCarte(models.AbstractModel):
    _name = 'aite.resto.messager.carte'
    _description = "Carte finale du Restaurant Le Messager (pose une fois)"

    # ------------------------------------------------------------------
    # Points d'entrée
    # ------------------------------------------------------------------

    @api.model
    def _poser_partout(self, societes=None):
        """Installation et mise à niveau (data/carte_data.xml) : pose la carte
        dans chaque société qui a un plan comptable (``societes`` : seulement
        celles-là, pour le menu) ; rend une ligne de bilan par société (aussi
        écrite dans le journal du serveur). Ne bloque jamais l'installation :
        une erreur est dite dans le bilan.

        La caisse « Restaurant » n'est créée qu'à la PREMIÈRE pose d'une
        société : ensuite, une mise à niveau ne crée jamais de caisse, de
        journal ni de mode de paiement, même si le manager a décoché
        « Service à table contrôlé » (la carte manquante est posée, sans salle)."""
        bilans = []
        if societes is None:
            societes = self.env['res.company'].sudo().search([])
        deja = self._registre()
        for company in societes.sudo():
            env = self.env(context=dict(self.env.context, allowed_company_ids=[company.id]),
                           su=True)
            Carte = env[self._name]
            premiere_pose = not Carte._societe_posee(company, deja)
            caisse = Carte._caisse_restaurant(company, creer=premiere_pose) \
                if company.chart_template else Carte.env['pos.config']
            if not company.chart_template:
                bilan = _("%s : pas encore de plan comptable — la carte sera posée juste "
                          "après son chargement.", company.name)
            elif premiere_pose and not caisse:
                bilan = _("%s : aucune caisse au service à table contrôlé — la carte n'est "
                          "pas posée.", company.name)
            else:
                try:
                    with self.env.cr.savepoint():
                        bilan = Carte._poser(company, caisse)
                    bilan = "%s : %s" % (company.name, bilan)
                except Exception as erreur:  # noqa: BLE001 — l'installation ne doit pas bloquer
                    _logger.exception("Carte Le Messager — %s", company.name)
                    bilan = _("%(societe)s : la carte n'a pas pu être posée (%(erreur)s). "
                              "Rien n'a été modifié ; prévenez AITE Consulting.",
                              societe=company.name, erreur=erreur)
            _logger.info("Carte Le Messager — %s", bilan)
            bilans.append(bilan)
        return bilans

    @api.model
    def action_poser_carte(self):
        """Le menu Point de Vente → Configuration → « Poser la carte Le
        Messager » : la même règle que la mise à niveau (pose ce qui manque et
        n'a jamais été posé, ne modifie rien d'existant) ; dit ce qui s'est
        passé."""
        # Seulement les sociétés de l'utilisateur (celles qu'il a cochées) :
        # le menu n'agit jamais dans une société où il n'a pas de droits.
        bilans = self._poser_partout(self.env.companies)
        return {
            'type': 'ir.actions.client', 'tag': 'display_notification',
            'params': {'title': _("Carte Le Messager"), 'message': "\n".join(bilans),
                       'sticky': True, 'type': 'info'},
        }

    @api.model
    def _caisse_restaurant(self, company, creer=False):
        """La caisse au service à table contrôlé de la société. Avec
        ``creer`` (première pose de la société, premier plan comptable
        seulement) : créée par aite_pos_restaurant si la société a un plan
        comptable mais pas encore de caisse. Une mise à niveau ne crée jamais
        de caisse sans geste de l'utilisateur."""
        Caisses = self.env['pos.config'].sudo()
        domaine = [('company_id', '=', company.id), ('aite_mode_restaurant', '=', True)]
        caisse = Caisses.search(domaine, order='id', limit=1)
        if not caisse and creer and company.chart_template:
            Caisses._aite_preparer_caisse(company)
            caisse = Caisses.search(domaine, order='id', limit=1)
        return caisse

    @api.model
    def _societe_posee(self, company, deja=None):
        """La carte a-t-elle déjà été posée une fois dans cette société ?"""
        deja = self._registre() if deja is None else deja
        return bool({'societe:%d' % company.id, 'cout_moyen:%d' % company.id} & deja)

    # ------------------------------------------------------------------
    # Registre et identifiants
    # ------------------------------------------------------------------

    def _registre(self):
        return set(json.loads(self.env['ir.config_parameter'].sudo().get_param(REGISTRE) or '[]'))

    def _ecrire_registre(self, elements):
        Parametres = self.env['ir.config_parameter'].sudo()
        if elements != self._registre():
            Parametres.set_param(REGISTRE, json.dumps(sorted(elements), ensure_ascii=False))

    def _par_identifiant(self, modele, nom_lien):
        lien = self.env['ir.model.data'].sudo().search(
            [('module', '=', MODULE_IDS), ('name', '=', nom_lien), ('model', '=', modele)], limit=1)
        Modele = self.env[modele].sudo().with_context(active_test=False)
        return Modele.browse(lien.res_id).exists() if lien else Modele.browse()

    def _marquer(self, modele, nom_lien, enregistrement):
        Identifiants = self.env['ir.model.data'].sudo()
        lien = Identifiants.search(
            [('module', '=', MODULE_IDS), ('name', '=', nom_lien), ('model', '=', modele)], limit=1)
        if not lien:
            Identifiants.create({'module': MODULE_IDS, 'name': nom_lien, 'model': modele,
                                 'res_id': enregistrement.id, 'noupdate': True})
        elif lien.res_id != enregistrement.id:
            lien.res_id = enregistrement.id

    def _deja_lie(self, modele, enregistrement):
        return bool(self.env['ir.model.data'].sudo().search_count(
            [('module', '=', MODULE_IDS), ('model', '=', modele), ('res_id', '=', enregistrement.id)]))

    # ------------------------------------------------------------------
    # La pose
    # ------------------------------------------------------------------

    def _poser(self, company, caisse=None):
        """Pose (une fois) la carte dans ``company`` ; ``caisse`` : sa caisse
        au service à table contrôlé (peut être vide après la première pose :
        la carte manquante est posée, sans salle). Rend la phrase de bilan
        lisible par un manager."""
        self = self.sudo()
        carte = charger_carte()
        deja = self._registre()
        recus = set()
        crees = {'familles': 0, 'categories': 0, 'produits': 0, 'choix': 0, 'tables': 0,
                 'couts_moyens': 0}
        if caisse is None:
            caisse = self._caisse_restaurant(company)
        lies_differents = []

        # --- la société : un nom par défaut est remplacé UNE fois (première
        # pose), et jamais si une autre société porte déjà ce nom (les noms de
        # société sont uniques).
        cle_societe = 'societe:%d' % company.id
        if not self._societe_posee(company, deja) and company.name in NOMS_PAR_DEFAUT \
                and not self.env['res.company'].search_count(
                    [('name', '=', NOM_SOCIETE), ('id', '!=', company.id)]):
            company.name = NOM_SOCIETE
            if not company.city:
                company.city = "Douala"
        recus.add(cle_societe)

        # --- la salle et ses 12 tables (une fois par caisse)
        if caisse:
            cle_salle = 'salle:%d' % caisse.id
            if cle_salle not in deja:
                crees['tables'] = self._poser_salle(caisse)
            recus.add(cle_salle)

        # --- familles et catégories
        familles, categories = {}, {}
        categories_creees = self.env['product.category']
        for nom, parent, rang, couleur, _impr in familles_a_plat(carte):
            for modele, prefixe, dico, cle_compte in (
                    ('pos.category', 'famille', familles, 'familles'),
                    ('product.category', 'categorie', categories, 'categories')):
                parent_rec = dico.get(parent) if parent else False
                if parent and not parent_rec:
                    dico[nom] = self.env[modele]    # parent supprimé par le client
                    continue
                element, nom_lien = '%s:%s' % (prefixe, nom), '%s_%s' % (prefixe, cle_de(nom))
                rec = self._par_identifiant(modele, nom_lien)
                if not rec:
                    rec = self.env[modele].search(
                        [('name', '=', nom), ('parent_id', '=', parent_rec.id if parent_rec else False)],
                        limit=1)
                if not rec and element not in deja:
                    valeurs = {'name': nom, 'parent_id': parent_rec.id if parent_rec else False}
                    if modele == 'pos.category':
                        valeurs['sequence'] = rang
                        if couleur is not None:
                            valeurs['color'] = couleur
                    rec = self.env[modele].create(valeurs)
                    crees[cle_compte] += 1
                    if modele == 'product.category':
                        categories_creees |= rec
                if rec:
                    self._marquer(modele, nom_lien, rec)
                    recus.add(element)
                dico[nom] = rec

        # --- « Bar » et ses sous-catégories en coût moyen (AVCO), une fois par
        # société (le mode de coût est propre à chaque société) ; une catégorie
        # remise ensuite en « Prix standard » par le client le reste.
        cle_avco = 'cout_moyen:%d' % company.id
        bar = categories.get("Bar")
        if 'property_cost_method' in self.env['product.category']._fields and bar:
            if cle_avco not in deja:
                boissons = self.env['product.category'].search([('id', 'child_of', bar.id)])
            else:   # une nouvelle sous-catégorie du Bar, ajoutée par une version suivante
                boissons = categories_creees.filtered(lambda c: c.parent_path.startswith(bar.parent_path))
            a_regler = boissons.with_company(company).filtered(
                lambda c: c.property_cost_method != 'average')
            if a_regler:
                a_regler.write({'property_cost_method': 'average'})
                crees['couts_moyens'] += len(a_regler)
            recus.add(cle_avco)

        # --- les choix sans supplément (attributs « sans variante »)
        valeurs_attr = {}
        for cle, attr in carte['attributs'].items():
            element, nom_lien = 'attribut:%s' % cle, 'attribut_%s' % cle
            rec = self._par_identifiant('product.attribute', nom_lien)
            if not rec:
                rec = self.env['product.attribute'].search(
                    [('name', '=', attr['nom']), ('create_variant', '=', 'no_variant')], limit=1)
            if not rec and element not in deja:
                rec = self.env['product.attribute'].create({
                    'name': attr['nom'], 'create_variant': 'no_variant',
                    'display_type': attr['affichage']})
            valeurs_attr[cle] = {}
            if not rec:
                continue
            self._marquer('product.attribute', nom_lien, rec)
            recus.add(element)
            for rang, nom in enumerate(attr['valeurs'], start=1):
                element_v = 'valeur:%s:%s' % (cle, nom)
                nom_lien_v = 'valeur_%s_%s' % (cle, cle_de(nom))
                valeur = self._par_identifiant('product.attribute.value', nom_lien_v)
                if not valeur:
                    valeur = rec.value_ids.filtered(lambda v, n=nom: v.name == n)[:1]
                if not valeur and element_v not in deja:
                    valeur = self.env['product.attribute.value'].create(
                        {'name': nom, 'attribute_id': rec.id, 'sequence': rang})
                if valeur:
                    self._marquer('product.attribute.value', nom_lien_v, valeur)
                    recus.add(element_v)
                    valeurs_attr[cle][nom] = valeur
            valeurs_attr[cle]['__attribut__'] = rec

        # --- les produits
        Produits = self.env['product.template'].with_context(active_test=False)
        for produit in carte['produits']:
            cle = produit['cle']
            element, nom_lien = 'produit:%s' % cle, 'produit_%s' % cle
            modele = self._par_identifiant('product.template', nom_lien)
            if not modele:
                # Un produit du même nom créé à la main avant la pose : retrouvé, lié,
                # laissé tel quel (jamais un produit déjà lié à une autre clé).
                modele = Produits.search([('name', '=', produit['nom'])], limit=1)
                if modele and self._deja_lie('product.template', modele):
                    modele = Produits.browse()
                if modele and modele.list_price != produit['prix']:
                    lies_differents.append((modele.name, modele.list_price, produit['prix']))
            if modele:
                self._marquer('product.template', nom_lien, modele)
                recus.add(element)
                continue
            famille, categorie = familles.get(produit['famille']), categories.get(produit['categorie'])
            if element in deja or not famille or not categorie:
                continue    # supprimé par le client, ou sa famille l'a été
            modele = Produits.create(self._valeurs_produit(produit, famille, categorie, valeurs_attr))
            self._marquer('product.template', nom_lien, modele)
            recus.add(element)
            crees['produits'] += 1
            crees['choix'] += len(modele.attribute_line_ids)

        # --- l'addition et le ticket groupés par famille, coché une fois
        cle_grouper = 'reglage:grouper_familles:%d' % caisse.id
        if caisse and 'aite_grouper_familles' in caisse._fields:
            if cle_grouper not in deja and not caisse.aite_grouper_familles:
                caisse.aite_grouper_familles = True
            recus.add(cle_grouper)

        # La base porte la carte du client : la graine de développement
        # seed_restaurant.py n'y posera jamais sa carte de démonstration.
        self.env['ir.config_parameter'].sudo().set_param('aite.carte_client', 'messager')
        premiere_fois = not any(e.startswith('produit:') for e in deja)
        self._ecrire_registre(deja | recus)
        return self._bilan(caisse, crees, premiere_fois, lies_differents)

    def _poser_salle(self, caisse):
        """La salle « Salle » de la caisse et ses 12 tables (3 rangées de 4 :
        carrées de 4 places, rondes de 2, deux grandes de 6). Rien n'est créé
        deux fois (table retrouvée par son numéro) ; rien n'est modifié, sauf
        la table 1 posée d'office par Odoo, placée dans le plan. Rend le
        nombre de tables créées."""
        salle = caisse.floor_ids[:1]
        if not salle:
            salle = self.env['restaurant.floor'].create(
                {'name': "Salle", 'pos_config_ids': [(4, caisse.id)]})
        Tables = self.env['restaurant.table'].with_context(active_test=False)
        creees = 0
        for i in range(12):
            numero = i + 1
            rangee, colonne = divmod(i, 4)
            forme, places, largeur, hauteur = (
                ('square', 4, 120, 120) if rangee == 0 else
                ('round', 2, 110, 110) if rangee == 1 else
                ('square', 6 if numero in (9, 10) else 4, 160 if numero in (9, 10) else 120, 120))
            valeurs = {
                'table_number': numero, 'floor_id': salle.id, 'shape': forme, 'seats': places,
                'width': largeur, 'height': hauteur,
                'position_h': 60 + 220 * colonne, 'position_v': 50 + 180 * rangee,
            }
            table = Tables.search([('floor_id', '=', salle.id), ('table_number', '=', numero)],
                                  limit=1)
            if not table:
                Tables.create(valeurs)
                creees += 1
            elif numero == 1 and (table.position_h, table.position_v, table.seats) == (100, 100, 1):
                table.write(valeurs)
        return creees

    @staticmethod
    def _html(texte):
        if not texte:
            return False
        from markupsafe import escape
        return "<p>%s</p>" % escape(texte)

    def _valeurs_produit(self, produit, famille, categorie, valeurs_attr):
        """Les valeurs de création d'un produit de la carte : prix du menu,
        sans taxe, coût vide, choix sans supplément (seulement les valeurs qui
        le concernent et que la base a gardées)."""
        lignes = []
        for cle, noms in produit['attributs'].items():
            disponibles = valeurs_attr.get(cle) or {}
            attribut = disponibles.get('__attribut__')
            valeurs = [disponibles[n].id for n in noms if n in disponibles]
            if attribut and valeurs:
                lignes.append((0, 0, {'attribute_id': attribut.id, 'value_ids': [(6, 0, valeurs)]}))
        return {
            'name': produit['nom'],
            'type': 'consu',
            'is_storable': produit['suivi_stock'],
            'available_in_pos': produit.get('disponible_pdv', True),
            'sale_ok': True,
            'purchase_ok': produit['suivi_stock'],
            'list_price': produit['prix'],
            'standard_price': 0.0,
            'company_id': False,
            'taxes_id': [(6, 0, [])],
            'supplier_taxes_id': [(6, 0, [])],
            'pos_categ_ids': [(6, 0, famille.ids)],
            'categ_id': categorie.id,
            'description': self._html(produit.get('note_interne')),
            'public_description': self._html(produit.get('description')),
            'attribute_line_ids': lignes,
        }

    # ------------------------------------------------------------------
    # Le bilan, dit au manager
    # ------------------------------------------------------------------

    def _bilan(self, caisse, crees, premiere_fois, lies_differents=()):
        Identifiants = self.env['ir.model.data'].sudo()
        ids_produits = Identifiants.search(
            [('module', '=', MODULE_IDS), ('model', '=', 'product.template')]).mapped('res_id')
        produits = self.env['product.template'].browse(ids_produits).exists()   # archivés exclus
        hors_caisse = produits.filtered(lambda p: not p.available_in_pos)
        ids_familles = Identifiants.search(
            [('module', '=', MODULE_IDS), ('model', '=', 'pos.category')]).mapped('res_id')
        nb_familles = len(self.env['pos.category'].browse(ids_familles).exists())
        bilan = _("Carte posée : %(produits)s en %(familles)s", produits=nombre(len(produits), "produit"),
                  familles=nombre(nb_familles, "famille"))
        if hors_caisse:
            if len(hors_caisse) == 1:
                bilan += _(" (dont 1 hors caisse en attendant son prix : %s)", hors_caisse.name)
            else:
                bilan += _(" (dont %(n)s hors caisse en attendant leur prix : %(noms)s)",
                           n=len(hors_caisse), noms=", ".join(hors_caisse.mapped('name')))
        if caisse:
            bilan += _(" ; salle : %s.", nombre(len(caisse.floor_ids[:1].table_ids), "table"))
        else:
            bilan += _(" ; aucune caisse au service à table contrôlé : la salle n'est pas "
                       "posée (aucune caisse n'est créée par une mise à niveau).")
        faits = [nombre(n, s, p) for n, s, p in (
            (crees['familles'], "famille", None), (crees['produits'], "produit", None),
            (crees['choix'], "choix sans supplément", "choix sans supplément"),
            (crees['tables'], "table", None)) if n]
        if faits:
            bilan += _(" Créés cette fois : %s.", ", ".join(faits))
        if crees['couts_moyens']:
            bilan += _(" %s en coût moyen (AVCO).", nombre(
                crees['couts_moyens'], "catégorie de boissons passée", "catégories de boissons passées"))
        bilan += _(" Rien n'a été créé en double.")
        if lies_differents:
            bilan += _(" %(n)s déjà dans la base sous le même nom, gardé%(s)s tel%(s)s quel%(s)s "
                       "avec un prix différent de la carte, à vérifier : %(liste)s.",
                       n=nombre(len(lies_differents), "produit"),
                       s="s" if len(lies_differents) > 1 else "",
                       liste=", ".join(_("%(nom)s (%(prix)s au lieu de %(carte)s)",
                                         nom=nom, prix=self._francs(prix), carte=self._francs(carte))
                                       for nom, prix, carte in lies_differents))
        if premiere_fois:
            bilan += _(" Dès maintenant, la carte est à vous : une mise à niveau ne modifie aucun de "
                       "vos produits (nom, prix, coût, famille, présence en caisse) et ne fait "
                       "revenir aucun produit que vous avez archivé, supprimé ou sorti de la caisse.")
        else:
            bilan += _(" La carte est à vous : une mise à niveau ne modifie aucun de vos produits "
                       "(nom, prix, coût, famille, présence en caisse) et ne fait revenir aucun "
                       "produit que vous avez archivé, supprimé ou sorti de la caisse.")
        bilan += _(" La carte ne pose aucune donnée de test : l'équipe et ses codes, le stock de "
                   "départ et les prix d'achat sont à saisir par le restaurant.")
        bilan += " " + self._bilan_imprimantes()
        return bilan

    @staticmethod
    def _francs(montant):
        """2000 → « 2 000 F » (espace insécable fine remplacée par une espace)."""
        return "{:,.0f} F".format(montant or 0).replace(",", " ")

    def _bilan_imprimantes(self):
        """Quelles familles cocher sur chaque imprimante de préparation (les
        imprimantes ne sont pas créées : leurs adresses IP sont inconnues)."""
        par_imprimante = {}
        for noeud in charger_carte()['arbre']:
            par_imprimante.setdefault(noeud['imprimante'], []).append(noeud['nom'])
        morceaux = ["%s — %s" % (impr, ", ".join(noms)) for impr, noms in par_imprimante.items()]
        return _("Imprimantes de préparation à créer (Point de Vente → Configuration → "
                 "Imprimantes), une par poste, familles à cocher : %(liste)s ; Autre — aucune "
                 "famille, case « Prend tout ce qu'aucune autre imprimante ne prend ».",
                 liste=" ; ".join(morceaux))
