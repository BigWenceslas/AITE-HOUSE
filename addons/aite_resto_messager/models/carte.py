# -*- coding: utf-8 -*-
"""La carte finale du Restaurant Le Messager, posée UNE FOIS.

Source unique : data/carte_finale.json (généré depuis le menu final PDF ; voir
CARTE_FINALE.md dans le dossier de livraison). Ce fichier ne contient AUCUNE
donnée de test : ni coût, ni stock, ni équipe. Ce qui est posé :

- la société « Restaurant Le Messager », à Douala, seulement si elle porte
  encore un nom par défaut (un vrai nom n'est jamais changé) ;
- sur la caisse « Restaurant » au service à table contrôlé (créée par
  aite_pos_restaurant) : UNE salle de 63 tables en 7 blocs, placées comme sur
  le dessin du client du 16/12/2026, numérotées 1 à 35 sans 13 (plan dans
  models/plan_salle.py ; les noms des blocs sont sur l'image de fond de la
  salle ; une base qui avait reçu la salle de 12 tables passe au plan réel à
  la mise à niveau, voir ``_poser_salle`` ; une base qui avait reçu le plan
  18.0.1.0.3, numéroté 1 à 34, est renumérotée sans 13, voir
  ``_renumeroter_sans_13``), « Grouper les produits par famille sur
  l'addition et le ticket » coché une fois, et « Plusieurs groupes sur une
  même table » coché une fois (demande du client : deux groupes à la même
  table, deux factures séparées) ;
- sur Odoo Enterprise, quand l'application « Écran de cuisine » est
  installée : les quatre écrans de cuisine Chaud, Pizza, Froid, Bar de cette
  caisse, chacun avec ses familles (voir ``_poser_ecrans_cuisine``) ;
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
import base64
import functools
import json
import logging
import os
import re
import unicodedata

from odoo import _, api, models

from . import plan_ecrans, plan_salle
from .plan_ecrans import MODELE_ECRAN, POSTES

_logger = logging.getLogger(__name__)

# Les identifiants externes de la carte (« produit_<clé> », « famille_<clé> »…)
# sont rangés sous ce nom de module fictif : désinstaller le module ne
# supprime pas la carte du client.
MODULE_IDS = '__aite_resto_messager__'
REGISTRE = 'aite_resto_messager.elements_poses'
CHEMIN_CARTE = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data',
                            'carte_finale.json')
CHEMIN_FOND = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data',
                           'fond_salle.png')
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
        salle = {}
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

        # --- la salle et ses tables (une fois par caisse). « salle: » : la
        # base a reçu une salle (12 tables jusqu'en 18.0.1.0.1) ;
        # « salle_plan: » : elle a reçu le plan réel (63 tables en 7 blocs) ;
        # « salle_sans_13: » : elle a reçu ce plan numéroté sans 13
        # (18.0.1.0.4). Une base qui n'a que la première clé passe des 12
        # tables au plan réel, directement sans 13 (``reprise``) ; une base
        # qui a les deux premières (plan 18.0.1.0.2 ou 18.0.1.0.3, numéroté 1
        # à 34) est renumérotée. La troisième clé n'est écrite qu'une fois la
        # renumérotation finie : tant qu'une table attend que le client
        # libère un numéro, chaque pose (mise à niveau ou menu) reprend là où
        # elle s'était arrêtée.
        if caisse:
            cle_salle, cle_plan = 'salle:%d' % caisse.id, 'salle_plan:%d' % caisse.id
            cle_sans_13 = 'salle_sans_13:%d' % caisse.id
            salle = self._poser_salle(caisse, reprise=cle_salle in deja,
                                      deja_plan=cle_plan in deja,
                                      deja_sans_13=cle_sans_13 in deja)
            crees['tables'] = salle['creees']
            recus |= {cle_salle, cle_plan}
            if not salle.get('bloquees'):
                recus.add(cle_sans_13)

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

        # --- plusieurs groupes sur une même table, coché une fois (à
        # l'installation, ou à la mise à niveau d'une base qui ne l'a jamais
        # reçu) ; décoché ensuite par le client, il le reste. Ce réglage ne se
        # change que caisse fermée dans les réglages ; il ne commande qu'un
        # bouton, et la pose le coche même caisse ouverte (contexte
        # ``aite_pose_technique``, lu par aite_pos_restaurant) : les postes
        # le voient à leur prochain chargement. Sans cela, une mise à niveau
        # faite caisse ouverte laisserait la fonction demandée éteinte.
        cle_groupes = 'reglage:groupes_table:%d' % caisse.id
        if caisse and 'aite_groupes_table' in caisse._fields:
            if cle_groupes not in deja and not caisse.aite_groupes_table:
                caisse.with_context(aite_pose_technique=True).aite_groupes_table = True
            recus.add(cle_groupes)

        # La base porte la carte du client : la graine de développement
        # seed_restaurant.py n'y posera jamais sa carte de démonstration.
        self.env['ir.config_parameter'].sudo().set_param('aite.carte_client', 'messager')
        premiere_fois = not any(e.startswith('produit:') for e in deja)

        # --- les écrans de cuisine (Odoo Enterprise), en dernier : les
        # familles sont posées. Un échec n'annule jamais la carte.
        ecrans, cles_ecrans = self._poser_ecrans_cuisine(caisse, deja)
        recus |= cles_ecrans

        self._ecrire_registre(deja | recus)
        return self._bilan(caisse, crees, premiere_fois, lies_differents,
                           salle=salle, ecrans=ecrans)

    def _salle_de_la_caisse(self, caisse):
        """La salle de ``caisse`` où le module pose ses tables : sa première
        salle. Quand le client en a ajouté d'autres (Odoo les range par ordre
        puis par nom : une salle « Bar » passe devant « Salle »), celle qui
        porte le plus de tables dessinées par le module — au plan réel, au
        plan 18.0.1.0.3 sous leur ancien numéro, ou restées au dessin
        d'origine des 12 ; à égalité, la première. Sans cela, une mise à
        niveau poserait les tables du plan dans la salle ajoutée par le
        client."""
        salles = caisse.floor_ids
        if len(salles) < 2:
            return salles
        du_module = dict.fromkeys(salles.ids, 0)
        numeros = sorted(set(plan_salle.NUMEROS) | set(plan_salle.NUMEROS_0103))
        for table in self.env['restaurant.table'].search(
                [('floor_id', 'in', salles.ids), ('table_number', 'in', numeros)]):
            etat = plan_salle.etat_table(
                table.table_number, {champ: table[champ] for champ in plan_salle.CHAMPS_DESSIN})
            if etat in plan_salle.ETATS_DU_MODULE:
                du_module[table.floor_id.id] += 1
        return max(salles, key=lambda salle: du_module[salle.id])   # à égalité : la première

    def _poser_salle(self, caisse, reprise=False, deja_plan=False, deja_sans_13=False):
        """La salle de la caisse : UNE salle, les 63 tables du plan réel
        (models/plan_salle.py : Comptoir 1 à 4, Hall 1 5 à 12 et 14 à 18,
        Bridge 19 à 22, Hall 2 23 à 35, VIP 2 100 à 111, VIP 1 200 à 211,
        À emporter 300 à 304 — aucune table 13), placées comme sur le dessin
        du client ; elles tiennent sans défilement, à leur taille, sur une
        tablette de 1 024 × 768 tenue en paysage, et la caisse met le plan à
        l'échelle d'un écran plus petit ou tenu en portrait
        (aite_pos_restaurant 18.0.1.0.19).

        La salle est la première salle de la caisse (« Salle », créée avec la
        caisse), ou, si le client en a ajouté d'autres, celle qui porte les
        tables du module (``_salle_de_la_caisse``) ; elle n'est créée que si
        la caisse n'en a aucune.

        Règle, table par table (les numéros du plan, du plus petit au plus
        grand) :

        - aucune table de la caisse ne porte ce numéro (toutes salles
          confondues, tables archivées comprises) : elle est créée à sa place
          du plan — jamais deux tables du même numéro ;
        - ``reprise`` (mise à niveau d'une base qui avait reçu la salle de
          12 tables, 18.0.1.0.1 ou avant) : une table 1 à 12 que le client a
          supprimée ou renumérotée n'est PAS recréée ; une table 1 à 12 restée
          exactement telle que le module l'avait posée (active, même salle,
          même forme, mêmes places, même taille, même place) prend la place,
          la taille, la forme et les places du plan réel — même avec une
          addition ouverte : ce ne sont que des champs de dessin, l'addition
          reste sur la table (le bilan le dit) ;
        - toute autre table existante — déplacée, redimensionnée, archivée,
          rangée dans une autre salle par le client, ou créée par lui — n'est
          JAMAIS modifiée : le bilan la nomme, à lui de la replacer.

        Les noms des blocs sont écrits sur l'image de fond de la salle
        (data/fond_salle.png), posée en même temps que le plan si la salle
        n'a pas d'image : une image mise par le client n'est jamais remplacée.

        ``deja_plan`` : la base a déjà reçu le plan réel ; plus rien n'est
        créé, replacé ni posé (une table supprimée, une image retirée ne
        reviennent pas). Seule exception : la base l'avait reçu numéroté 1 à
        34 (18.0.1.0.2 ou 18.0.1.0.3) et la renumérotation sans 13 n'est pas
        finie (``deja_sans_13`` faux) : ses tables 13 à 34 restées à leur
        place sont renumérotées (``_renumeroter_sans_13``).

        Rend {'creees': nombre, 'replacees', 'en_service', 'absentes',
        'du_client': listes de numéros, 'passage': vrai si la salle vient de
        passer des 12 tables au plan réel, 'fond': 'pose', 'du_client' ou
        rien, 'salle': la salle} ; après une renumérotation, les clés de
        ``_renumeroter_sans_13``."""
        bilan = {'creees': 0, 'replacees': [], 'en_service': [], 'absentes': [],
                 'du_client': [], 'passage': reprise and not deja_plan, 'fond': None}
        if deja_plan:
            if not deja_sans_13:
                bilan.update(self._renumeroter_sans_13(caisse))
            return bilan    # la salle est au client
        salle = self._salle_de_la_caisse(caisse)
        if not salle:
            salle = self.env['restaurant.floor'].create(
                {'name': "Salle", 'pos_config_ids': [(4, caisse.id)]})
        bilan['salle'] = salle
        Tables = self.env['restaurant.table'].with_context(active_test=False)
        salles = caisse.with_context(active_test=False).floor_ids | salle
        par_numero = {}
        for table in Tables.search([('floor_id', 'in', salles.ids),
                                    ('table_number', 'in', plan_salle.NUMEROS)], order='id'):
            par_numero.setdefault(table.table_number, Tables.browse())
            par_numero[table.table_number] |= table
        candidates = Tables.browse([t.id for tables in par_numero.values() for t in tables])
        en_service = set(self.env['pos.order'].sudo().search(
            [('state', '=', 'draft'), ('table_id', 'in', candidates.ids)]).mapped('table_id').ids)
        for numero in plan_salle.NUMEROS:
            tables = par_numero.get(numero)
            table, etat = Tables.browse(), None
            if tables:
                table = tables[:1]
                etat = plan_salle.etat_table(
                    numero, {champ: table[champ] for champ in plan_salle.CHAMPS_DESSIN},
                    active=table.active, dans_la_salle=table.floor_id == salle,
                    seule=len(tables) == 1)
            decision = plan_salle.decision_table(numero, etat, reprise)
            dessin = plan_salle.table_du_plan(numero)
            if decision == 'creer':
                Tables.create(dict(dessin, table_number=numero, floor_id=salle.id))
                bilan['creees'] += 1
            elif decision == 'replacer':
                table.write(dessin)
                bilan['replacees'].append(numero)
                if table.id in en_service:
                    bilan['en_service'].append(numero)
            elif decision == 'absente':
                bilan['absentes'].append(numero)
            elif etat == 'client':
                bilan['du_client'].append(numero)
        # Les noms des blocs : l'image de fond, jamais à la place de celle du client.
        if 'floor_background_image' in salle._fields:
            if salle.with_context(bin_size=False).floor_background_image:
                bilan['fond'] = 'du_client'
            else:
                with open(CHEMIN_FOND, 'rb') as fichier:
                    salle.floor_background_image = base64.b64encode(fichier.read())
                bilan['fond'] = 'pose'
        return bilan

    def _renumeroter_sans_13(self, caisse):
        """Sur une base qui avait reçu le plan de 63 tables numéroté 1 à 34
        (18.0.1.0.2 ou 18.0.1.0.3) : la numérotation passe à 1 à 35 sans 13
        (demande du client du 18/12/2026). Chaque table 13 à 34 restée à sa
        place du plan 18.0.1.0.3 (une seule table de ce numéro dans la caisse,
        active, dans la salle du module, même place et même taille ; la forme
        et les places assises ne comptent pas, elles ne sont pas touchées)
        prend le numéro suivant : seul son numéro change — c'est le même
        enregistrement, à la même place (la place du numéro suivant dans le
        nouveau plan), et ses additions, ouvertes ou payées, restent dessus.
        Les numéros sont écrits du plus grand au plus petit (34 → 35
        d'abord) : jamais deux tables du même numéro
        (``plan_salle.renumerotation``).

        Jamais touchée : une table 13 à 34 que le client a déplacée,
        redimensionnée, archivée, rangée dans une autre salle, ou dont le
        numéro est porté par deux tables (le bilan la nomme : elle garde son
        numéro) ; une table dont le numéro cible est encore porté par une
        autre table de la caisse (elle attend : le bilan dit quel numéro
        libérer, et la pose suivante la renumérote). Aucune table n'est créée
        ni supprimée, l'image de fond ne change pas (elle ne porte que les
        noms des blocs). Une table déjà renumérotée ne l'est jamais deux fois
        (``plan_salle.etat_renumerotation``).

        Rend {'renumerotees': [(ancien, nouveau)], 'bloquees': [(ancien,
        nouveau)] en attente, 'gardees': anciens numéros des tables du client,
        'obstacles': [(numéro, table)] qui bloquent, 'reste_13': une table
        active porte le 13, 'manquants': numéros 14 à 35 qu'aucune table
        active ne porte, 'en_service_sans_13': nouveaux numéros des tables
        renumérotées qui portent une addition ouverte, 'groupes': [(nom du
        groupe ouvert, nouveau numéro de sa table)], 'flottantes': noms des
        additions ouvertes sans table qui commencent par un numéro 13 à 35,
        'sans_13': vrai, 'salle': la salle}."""
        bilan = {'renumerotees': [], 'bloquees': [], 'gardees': [], 'obstacles': [],
                 'reste_13': False, 'manquants': [], 'en_service_sans_13': [], 'groupes': [],
                 'flottantes': [], 'sans_13': True}
        salle = self._salle_de_la_caisse(caisse)
        if not salle:
            return bilan
        bilan['salle'] = salle
        Tables = self.env['restaurant.table'].with_context(active_test=False)
        salles = caisse.with_context(active_test=False).floor_ids | salle

        def tables_par_numero():
            par_numero = {}
            for table in Tables.search([('floor_id', 'in', salles.ids)], order='id'):
                par_numero.setdefault(table.table_number, Tables.browse())
                par_numero[table.table_number] |= table
            return par_numero

        par_numero = tables_par_numero()
        intactes = {}
        for ancien in plan_salle.A_RENUMEROTER:
            tables = par_numero.get(ancien)
            if not tables:
                continue    # supprimée par le client, ou déjà renumérotée
            table = tables[:1]
            etat = plan_salle.etat_renumerotation(
                ancien, {champ: table[champ] for champ in plan_salle.CHAMPS_DESSIN},
                active=table.active, dans_la_salle=table.floor_id == salle,
                seule=len(tables) == 1)
            if etat == 'a_renumeroter':
                intactes[ancien] = table
            elif etat == 'client':
                bilan['gardees'].append(ancien)
        a_faire, bilan['bloquees'] = plan_salle.renumerotation(intactes, par_numero)
        bilan['obstacles'] = [(numero, par_numero[numero][:1])
                              for numero in plan_salle.obstacles(bilan['bloquees'])]
        a_renumeroter = Tables.browse([intactes[ancien].id for ancien, _nouveau in a_faire])
        for ancien, nouveau in a_faire:     # du plus grand au plus petit
            intactes[ancien].table_number = nouveau
            bilan['renumerotees'].append((ancien, nouveau))

        actives = [numero for numero, tables in tables_par_numero().items()
                   if any(tables.mapped('active'))]
        bilan['reste_13'] = plan_salle.NUMERO_RETIRE in actives
        bilan['manquants'] = plan_salle.manquants_sans_13(actives)

        # Les additions ouvertes (brouillons) touchées par le changement.
        Commandes = self.env['pos.order'].sudo()
        ouvertes = Commandes.search([('state', '=', 'draft'), ('config_id', '=', caisse.id)])
        bilan['en_service_sans_13'] = sorted(
            set(ouvertes.filtered(lambda c: c.table_id in a_renumeroter).table_id.mapped(
                'table_number')))
        groupe = 'aite_table_groupe_id' in Commandes._fields
        if groupe:
            bilan['groupes'] = sorted(
                (c.floating_order_name or "", c.aite_table_groupe_id.table_number)
                for c in ouvertes if c.aite_table_groupe_id in a_renumeroter)
        if a_faire:
            for commande in ouvertes:
                nom = (commande.floating_order_name or "").strip()
                debut = re.match(r'\d+', nom)
                if commande.table_id or (groupe and commande.aite_table_groupe_id) or not debut:
                    continue
                if plan_salle.NUMERO_RETIRE <= int(debut.group()) <= 35:
                    bilan['flottantes'].append(nom)
            bilan['flottantes'].sort()
        return bilan

    # ------------------------------------------------------------------
    # Les écrans de cuisine (Odoo Enterprise)
    # ------------------------------------------------------------------

    def _familles_par_poste(self):
        """({poste: familles de caisse}, familles sans poste). Chaque famille
        de la base va au poste de sa plus proche famille de la carte (elle-même,
        sinon son parent, en remontant), retrouvée par son identifiant externe :
        une famille renommée par le client garde son poste, une sous-famille
        qu'il a ajoutée sous une famille de la carte suit son parent. Une
        famille hors de la carte n'a pas de poste."""
        poste_de = {'famille_%s' % cle_de(nom): poste
                    for nom, _parent, _rang, _couleur, poste in familles_a_plat()}
        liens = self.env['ir.model.data'].sudo().search(
            [('module', '=', MODULE_IDS), ('model', '=', 'pos.category')])
        poste_par_id = {lien.res_id: poste_de[lien.name] for lien in liens if lien.name in poste_de}
        Familles = self.env['pos.category'].sudo()
        par_poste = {poste: Familles.browse() for poste in POSTES}
        sans_poste = Familles.browse()
        for famille in Familles.search([], order='id'):
            noeud, vus = famille, set()
            while noeud and noeud.id not in poste_par_id and noeud.id not in vus:
                vus.add(noeud.id)
                noeud = noeud.parent_id
            poste = poste_par_id.get(noeud.id) if noeud else None
            if poste in par_poste:
                par_poste[poste] |= famille
            else:
                sans_poste |= famille
        return par_poste, sans_poste

    @api.model
    def _champs_ecran(self):
        """Les champs du modèle de l'écran de cuisine INSTALLÉ, réduits à ce
        que ``plan_ecrans.plan_ecran`` regarde (rien n'est tenu pour acquis :
        les sources d'Odoo Enterprise n'étaient pas disponibles)."""
        return {
            nom: {'type': champ.type,
                  'comodele': getattr(champ, 'comodel_name', None),
                  'requis': bool(champ.required),
                  'defaut': champ.default is not None,
                  'calcule': bool(champ.related or (champ.compute and champ.readonly))}
            for nom, champ in self.env[MODELE_ECRAN]._fields.items()
        }

    def _ecrans_de_la_caisse(self, caisse, champ_caisses=None, archives=False):
        """Les écrans de cuisine qui reçoivent les commandes de ``caisse``
        (``archives`` : archivés compris) : ceux qui la nomment, et ceux qui
        ne nomment aucune caisse (ils pourraient les prendre toutes). Rien si
        le modèle n'existe pas ou n'a pas de lien vers la caisse."""
        if MODELE_ECRAN not in self.env:
            return None
        Ecrans = self.env[MODELE_ECRAN].sudo().with_context(active_test=not archives)
        if champ_caisses is None:
            champ_caisses = plan_ecrans.plan_ecran(self._champs_ecran())[0]
        if not champ_caisses:
            return Ecrans.browse()
        return Ecrans.search([]).filtered(
            lambda e: not e[champ_caisses] or caisse in e[champ_caisses])

    def _poser_ecrans_cuisine(self, caisse, deja):
        """Crée UNE FOIS les quatre écrans de cuisine Chaud, Pizza, Froid, Bar
        de ``caisse``, chacun avec les familles de son poste (chaque famille
        ET chaque sous-famille, cochées une à une ; jamais deux écrans pour la
        même famille). Rend ``(phrase de bilan, clés à retenir)``.

        NON ESSAYÉ SUR ODOO ENTERPRISE (sources indisponibles) : essayé avec
        un module factice du même nom (tests/restaurant/factice_enterprise).
        D'où les précautions :

        - le modèle n'existe pas (Odoo Community, ou application pas encore
          installée) : rien n'est créé, le bilan le dit ;
        - les champs sont choisis par leur nature (``plan_ecran``) ; s'il en
          manque un, ou si le modèle exige un champ inconnu, rien n'est créé
          et le bilan dit quoi régler à la main ;
        - les étapes de l'écran ne sont jamais écrites : celles du modèle par
          défaut ; le bilan le dit si un écran naît sans étape ;
        - une fois : clé « ecran_cuisine:<caisse>:<poste> » du registre ; un
          écran de ce nom qui reçoit déjà la caisse est gardé tel quel — le
          bilan nomme alors les familles de ce poste qui ne sont cochées sur
          AUCUN écran de la caisse (à cocher à la main : nous ne touchons pas
          à l'écran du client) ; un écran supprimé ensuite par le client ne
          revient pas ;
        - AUCUN écran existant n'est modifié ; ceux qui reçoivent déjà la
          caisse sont nommés dans le bilan (un plat s'y afficherait en double) ;
        - tout se fait dans un point de sauvegarde : un échec n'annule pas la
          carte, est écrit au journal du serveur et dit dans le bilan ; aucune
          clé n'est alors retenue (nouvel essai à la pose suivante)."""
        if not caisse:
            return "", set()
        cles = {poste: 'ecran_cuisine:%d:%s' % (caisse.id, poste) for poste in POSTES}
        if MODELE_ECRAN not in self.env:
            module = self.env['ir.module.module'].sudo().search(
                [('name', '=', MODELE_ECRAN.split('.')[0])], limit=1)
            if module.state in ('to install', 'to upgrade'):
                return _(" Écrans de cuisine : l'application « Écran de cuisine » est en cours "
                         "d'installation ; les quatre écrans Chaud, Pizza, Froid, Bar sont créés à "
                         "la fin de l'installation."), set()
            if module:
                return _(" Écrans de cuisine : l'application « Écran de cuisine » est sur ce "
                         "serveur mais n'est pas installée ; aucun écran n'est créé. Installez-la "
                         "(Applications), les quatre écrans Chaud, Pizza, Froid, Bar seront créés ; "
                         "en attendant, les imprimantes de préparation restent la solution."), set()
            return _(" Écrans de cuisine : ce serveur n'a pas l'application « Écran de cuisine » "
                     "(Odoo Enterprise) ; aucun écran n'est créé, les imprimantes de préparation "
                     "restent la solution."), set()
        a_poser = [poste for poste in POSTES if cles[poste] not in deja]
        if not a_poser:
            return "", set()
        recus, crees, gardes, sans_etape = set(), [], [], []
        non_cochees, sans_famille = [], []
        try:
            with self.env.cr.savepoint():
                Ecrans = self.env[MODELE_ECRAN].sudo().with_context(active_test=False)
                champs = self._champs_ecran()
                champ_caisses, champ_familles, manques = plan_ecrans.plan_ecran(champs)
                par_poste, sans_poste = self._familles_par_poste()
                if manques:
                    _logger.warning("Carte Le Messager — écrans de cuisine non créés, il manque : "
                                    "%s (champs du modèle : %s)", ", ".join(manques),
                                    ", ".join(sorted(champs)))
                    return _(" Écrans de cuisine : non créés — sur cette version d'Odoo, le "
                             "module de l'écran de cuisine n'a pas %(manques)s. Créez les quatre "
                             "écrans à la main (application Écran de cuisine), familles à cocher "
                             "ci-dessous, et prévenez AITE Consulting.",
                             manques=", ".join(manques)), set()
                couvrent = self._ecrans_de_la_caisse(caisse, champ_caisses, archives=True)
                for poste in a_poser:
                    existant = couvrent.filtered(
                        lambda e, p=poste: (e.name or '').strip().casefold() == p.casefold())
                    if existant:
                        gardes.append(poste)
                    elif par_poste[poste]:
                        valeurs = {'name': poste,
                                   champ_caisses: [(6, 0, caisse.ids)],
                                   champ_familles: [(6, 0, par_poste[poste].ids)]}
                        societe = champs.get('company_id') or {}
                        if societe.get('type') == 'many2one' and not societe.get('calcule') \
                                and societe.get('comodele') == 'res.company':
                            valeurs['company_id'] = caisse.company_id.id
                        ecran = Ecrans.create(valeurs)
                        if ecran[champ_familles] != par_poste[poste] or ecran[champ_caisses] != caisse:
                            raise ValueError(
                                "l'écran « %s » n'a pas gardé sa caisse ou ses familles" % poste)
                        if 'stage_ids' in champs and not ecran['stage_ids']:
                            sans_etape.append(poste)
                        crees.append((poste, len(par_poste[poste])))
                    else:
                        continue    # plus aucune famille de ce poste : pas d'écran vide
                    recus.add(cles[poste])
                autres = self._ecrans_de_la_caisse(caisse, champ_caisses).filtered(
                    lambda e: e in couvrent and (e.name or '').strip().casefold() not in
                    {poste.casefold() for poste in POSTES})
                noms_autres = autres.mapped('name')
                noms_sans_poste = sans_poste.mapped('name')
                # Un écran du même nom gardé tel quel : les familles de son
                # poste qui ne sont cochées sur aucun écran (en service) de
                # la caisse — personne ne les verrait en cuisine.
                if gardes:
                    en_service = self._ecrans_de_la_caisse(caisse, champ_caisses)
                    cochees = en_service.mapped(champ_familles)
                    non_cochees = [(poste, (par_poste[poste] - cochees).mapped('name'))
                                   for poste in gardes if par_poste[poste] - cochees]
                    sans_famille = en_service.filtered(
                        lambda e: not e[champ_familles]).mapped('name')
        except Exception as erreur:  # noqa: BLE001 — la carte ne doit pas être annulée
            _logger.exception("Carte Le Messager — écrans de cuisine")
            return _(" Écrans de cuisine : non créés (%(erreur)s). La carte, elle, est posée ; "
                     "prévenez AITE Consulting, puis rejouez Point de Vente → Configuration → "
                     "« Poser la carte Le Messager ».", erreur=erreur), set()
        phrase = ""
        if crees:
            phrase += _(" Écrans de cuisine créés pour la caisse « %(caisse)s » : %(liste)s — à "
                        "vérifier devant les écrans avant le premier service.",
                        caisse=caisse.name,
                        liste=", ".join("%s (%s)" % (poste, nombre(n, "famille"))
                                        for poste, n in crees))
        if gardes:
            phrase += _(" Écran%(s)s de cuisine déjà là, gardé%(s)s tel%(s)s quel%(s)s : %(liste)s.",
                        s="s" if len(gardes) > 1 else "", liste=", ".join(gardes))
        for poste, noms in non_cochees:
            phrase += _(" Poste %(poste)s : %(n)s %(ne_sont)s sur aucun écran de cette caisse "
                        "(%(liste)s) : à cocher à la main sur l'écran « %(poste)s ».",
                        poste=poste, n=nombre(len(noms), "famille"),
                        ne_sont="n'est cochée" if len(noms) == 1 else "ne sont cochées",
                        liste=", ".join(noms))
        if non_cochees and sans_famille:
            phrase += _(" (Écran%(s)s sans aucune famille cochée : %(liste)s — selon la version "
                        "d'Odoo, un tel écran peut recevoir toutes les familles : à vérifier "
                        "devant l'écran.)",
                        s="s" if len(sans_famille) > 1 else "", liste=", ".join(sans_famille))
        if sans_etape:
            phrase += _(" Sans étape (à régler dans l'application Écran de cuisine) : %s.",
                        ", ".join(sans_etape))
        if noms_autres:
            if len(noms_autres) == 1:
                phrase += _(" Attention : 1 autre écran reçoit déjà cette caisse (%s) ; un plat "
                            "peut s'y afficher en double : archivez-le s'il ne sert plus.",
                            noms_autres[0])
            else:
                phrase += _(" Attention : %(n)d autres écrans reçoivent déjà cette caisse "
                            "(%(liste)s) ; un plat peut s'y afficher en double : archivez-les "
                            "s'ils ne servent plus.",
                            n=len(noms_autres), liste=", ".join(noms_autres))
        if noms_sans_poste and (crees or gardes):
            phrase += _(" %(n)s hors de la carte n'%(est)s sur aucun écran (%(liste)s) : à cocher "
                        "à la main sur un écran.",
                        n=nombre(len(noms_sans_poste), "famille"),
                        est="est" if len(noms_sans_poste) == 1 else "sont",
                        liste=", ".join(noms_sans_poste))
        return phrase, recus

    def _register_hook(self):
        """Fin du chargement des modules. Quand l'application « Écran de
        cuisine » vient d'être installée ou mise à niveau dans CE chargement —
        par exemple en même temps que ce module sur une base qui avait déjà
        son plan comptable : la carte est alors posée avant que le modèle de
        l'écran n'existe —, les écrans manquants sont créés ici, une fois, dans
        le processus qui installe. Ne bloque jamais le démarrage."""
        super()._register_hook()
        registre = self.env.registry
        if MODELE_ECRAN not in self.env or getattr(registre, '_aite_messager_ecrans_vus', False):
            return
        registre._aite_messager_ecrans_vus = True
        if self.env[MODELE_ECRAN]._original_module not in registre.updated_modules:
            return
        try:
            with self.env.cr.savepoint():
                self.sudo()._poser_ecrans_partout()
        except Exception:  # noqa: BLE001 — le serveur doit démarrer
            _logger.exception("Carte Le Messager — écrans de cuisine : rejouer Point de Vente → "
                              "Configuration → « Poser la carte Le Messager ».")

    @api.model
    def _poser_ecrans_partout(self):
        """Les seuls écrans de cuisine, dans chaque société qui a déjà reçu
        la carte (``_register_hook``). Rend les phrases de bilan."""
        bilans = []
        deja = self._registre()
        recus = set()
        for company in self.env['res.company'].sudo().search([]):
            if not self._societe_posee(company, deja):
                continue
            env = self.env(context=dict(self.env.context, allowed_company_ids=[company.id]),
                           su=True)
            Carte = env[self._name]
            phrase, cles = Carte._poser_ecrans_cuisine(Carte._caisse_restaurant(company), deja)
            recus |= cles
            if phrase:
                _logger.info("Carte Le Messager — %s :%s", company.name, phrase)
                bilans.append("%s :%s" % (company.name, phrase))
        if recus:
            self._ecrire_registre(deja | recus)
        return bilans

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

    def _bilan(self, caisse, crees, premiere_fois, lies_differents=(), salle=None, ecrans=""):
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
            la_salle = (salle or {}).get('salle', self._salle_de_la_caisse(caisse))
            bilan += _(" ; salle : %s.", nombre(len(la_salle.table_ids), "table"))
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
        bilan += self._bilan_salle(salle or {})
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
        bilan += ecrans or ""
        bilan += " " + self._bilan_imprimantes(caisse)
        return bilan

    def _bilan_salle(self, salle):
        """Ce que la pose a fait de la salle, quand ce n'est pas « rien » :
        le passage des 12 tables au plan réel, les tables du client laissées
        telles quelles, celles qui avaient une addition ouverte, l'image de
        fond."""

        def liste(numeros):
            return ", ".join(str(n) for n in numeros)

        def accord(numeros, singulier, pluriel):
            return singulier if len(numeros) == 1 else pluriel

        phrase = ""
        if salle.get('passage'):
            phrase += _(" La salle passe au plan du restaurant (%(tables)s en %(blocs)d blocs : "
                        "%(noms)s)", tables=nombre(plan_salle.NB_TABLES, "table"),
                        blocs=len(plan_salle.BLOCS),
                        noms=", ".join(nom for nom, _places in plan_salle.BLOCS.values()))
            if salle.get('replacees'):
                phrase += _(" : %(n)s d'origine %(replacees)s dans le plan",
                            n=nombre(len(salle['replacees']), "table"),
                            replacees=accord(salle['replacees'], "replacée", "replacées"))
            phrase += "."
        if salle.get('en_service'):
            phrase += _(" %(tables)s %(numeros)s : une addition y est ouverte ; %(replacees)s "
                        "quand même, l'addition reste dessus.",
                        tables=accord(salle['en_service'], "Table", "Tables"),
                        numeros=liste(salle['en_service']),
                        replacees=accord(salle['en_service'], "elle est replacée",
                                         "elles sont replacées"))
        if salle.get('du_client') and (salle.get('passage') or salle.get('creees')):
            phrase += _(" %(tables)s %(numeros)s : %(a_vous)s, %(restees)s — vérifiez leur place "
                        "sur le plan (Point de Vente → Configuration → Plans de salle).",
                        tables=accord(salle['du_client'], "Table", "Tables"),
                        numeros=liste(salle['du_client']),
                        a_vous=accord(salle['du_client'],
                                      "créée ou modifiée par vous", "créées ou modifiées par vous"),
                        restees=accord(salle['du_client'], "elle est restée telle quelle",
                                       "elles sont restées telles quelles"))
        if salle.get('absentes'):
            phrase += _(" %(tables)s %(numeros)s : vous %(les)s aviez %(supprimees)s ou "
                        "%(renumerotees)s, %(pas_recreees)s.",
                        tables=accord(salle['absentes'], "Table", "Tables"),
                        numeros=liste(salle['absentes']),
                        les=accord(salle['absentes'], "l'", "les"),
                        supprimees=accord(salle['absentes'], "supprimée", "supprimées"),
                        renumerotees=accord(salle['absentes'], "renumérotée", "renumérotées"),
                        pas_recreees=accord(salle['absentes'], "elle n'est pas recréée",
                                            "elles ne sont pas recréées"))
        if salle.get('fond') == 'du_client':
            phrase += _(" La salle a déjà une image de fond : elle est gardée ; les noms des "
                        "blocs (Hall 1, VIP 1…) n'y sont pas écrits.")
        if salle.get('sans_13'):
            phrase += self._bilan_sans_13(salle)
        if salle.get('passage') or salle.get('renumerotees'):
            phrase += _(" Rechargez la caisse sur chaque tablette pour voir le nouveau plan.")
        return phrase

    def _bilan_sans_13(self, salle):
        """Ce que la renumérotation sans 13 a fait (``_renumeroter_sans_13``),
        et ce qu'il reste au client à faire quand elle n'est pas finie."""
        plages = plan_salle.plages

        def fleches(paires):
            return ", ".join("%d → %d" % paire for paire in paires)

        def accord(elements, singulier, pluriel):
            return singulier if len(elements) == 1 else pluriel

        renumerotees, bloquees = salle.get('renumerotees') or [], salle.get('bloquees') or []
        gardees = salle.get('gardees') or []
        if not (renumerotees or bloquees or gardees):
            return ""
        if not bloquees and not salle.get('reste_13'):
            phrase = _(" La salle passe aux numéros 1 à 35 sans 13 (après 12, c'est 14).")
        elif salle.get('reste_13'):
            phrase = _(" La salle n'est pas encore entièrement numérotée sans 13 : il reste une "
                       "table 13.")
        else:
            phrase = _(" La salle n'est pas encore entièrement numérotée sans 13.")
        if renumerotees:
            phrase += _(" %(tables)s %(renumerotees)s, à la même place (%(liste)s) ; les "
                        "additions, ouvertes ou payées, restent sur leur table.",
                        tables=nombre(len(renumerotees), "table"),
                        renumerotees=accord(renumerotees, "renumérotée", "renumérotées"),
                        liste=fleches(sorted(renumerotees)))
        if salle.get('en_service_sans_13'):
            phrase += _(" %(tables)s %(numeros)s : une addition y est ouverte, elle continue "
                        "sous le nouveau numéro.",
                        tables=accord(salle['en_service_sans_13'], "Table", "Tables"),
                        numeros=plages(salle['en_service_sans_13']))
        if salle.get('groupes'):
            groupes = salle['groupes']
            noms = []
            for nom, table in groupes:      # une boucle : _() lit la langue dans self
                noms.append(_("%(nom)s (désormais à la table %(table)d)", nom=nom, table=table))
            phrase += _(" %(groupes)s %(noms)s : %(garde)s jusqu'à l'encaissement, et %(bons)s "
                        "encore ce nom.",
                        groupes=accord(groupes, "Le groupe ouvert", "Les groupes ouverts"),
                        noms=", ".join(noms),
                        garde=accord(groupes, "il garde son nom", "ils gardent leur nom"),
                        bons=accord(groupes, "ses bons portent", "leurs bons portent"))
        if salle.get('flottantes'):
            flottantes = salle['flottantes']
            phrase += _(" %(additions)s %(noms)s : %(garde)s — vérifiez avec la salle à quelle "
                        "table %(elles)s.",
                        additions=accord(flottantes, "L'addition ouverte sans table",
                                         "Les additions ouvertes sans table"),
                        noms=", ".join(flottantes),
                        garde=accord(flottantes,
                                     "son nom commence par un numéro qui a changé, il ne change "
                                     "pas", "leur nom commence par un numéro qui a changé, il "
                                     "ne change pas"),
                        elles=accord(flottantes, "elle est", "elles sont"))
        if gardees:
            phrase += _(" %(tables)s %(numeros)s : %(modifiees)s par vous (%(quoi)s), %(garde)s "
                        "— le module ne touche jamais une table que vous avez modifiée. Si "
                        "besoin, renumérotez-%(les)s vous-même au numéro suivant (Point de Vente "
                        "→ Configuration → Plans de salle), en commençant par le plus grand "
                        "numéro.",
                        tables=accord(gardees, "Table", "Tables"), numeros=plages(gardees),
                        modifiees=accord(gardees, "modifiée", "modifiées"),
                        quoi=_("déplacée, redimensionnée, archivée, rangée dans une autre salle "
                               "ou numéro porté par deux tables"),
                        garde=accord(gardees, "elle garde son numéro", "elles gardent leur numéro"),
                        les=accord(gardees, "la", "les"))
        if bloquees:
            anciens = sorted(ancien for ancien, _n in bloquees)
            haut = anciens[-1]
            pourquoi = _("la %(haut)d ne peut pas devenir %(cible)d", haut=haut, cible=haut + 1)
            if haut - 1 in anciens:
                pourquoi += _(", ni donc la %(dessous)d devenir %(haut)d, et ainsi de suite",
                              dessous=haut - 1, haut=haut)
            la_salle = salle.get('salle')
            obstacles = []
            for numero, table in salle.get('obstacles') or []:
                if table and not table.active:
                    obstacles.append(_("la table %d (archivée)", numero))
                elif table and la_salle and table.floor_id != la_salle:
                    obstacles.append(_("la table %(numero)d (salle %(salle)s)",
                                       numero=numero, salle=table.floor_id.name))
                else:
                    obstacles.append(_("la table %d", numero))
            phrase += _(" %(tables)s %(numeros)s : %(attendent)s, car le numéro suivant est "
                        "encore porté par une autre table (%(pourquoi)s). Pour finir, donnez un autre numéro à %(obstacles)s (Point de "
                        "Vente → Configuration → Plans de salle), puis relancez Point de Vente → "
                        "Configuration → « Poser la carte Le Messager » (ou la mise à jour du "
                        "module) : les tables en attente seront alors renumérotées à leur tour.",
                        tables=accord(anciens, "Table", "Tables"), numeros=plages(anciens),
                        attendent=accord(anciens, "elle garde son numéro pour l'instant",
                                         "elles gardent leur numéro pour l'instant"),
                        pourquoi=pourquoi,
                        obstacles=", ".join(obstacles))
        if salle.get('manquants'):
            phrase += _(" Aucune table ne porte %(le)s %(numeros)s pour l'instant.",
                        le=accord(salle['manquants'], "le numéro", "les numéros"),
                        numeros=plages(salle['manquants']))
        if renumerotees:
            phrase += _(" Les bons et tickets déjà imprimés, et le journal des saisies et des "
                        "annulations, gardent l'ancien numéro.")
        return phrase

    @staticmethod
    def _francs(montant):
        """2000 → « 2 000 F » (espace insécable fine remplacée par une espace)."""
        return "{:,.0f} F".format(montant or 0).replace(",", " ")

    def _bilan_imprimantes(self, caisse=None):
        """Quelles familles cocher sur chaque imprimante de préparation (les
        imprimantes ne sont pas créées : leurs adresses IP sont inconnues).
        Quand des écrans de cuisine reçoivent déjà la caisse, les imprimantes
        deviennent facultatives : un plat sortirait sur l'écran ET sur papier."""
        par_imprimante = {}
        for noeud in charger_carte()['arbre']:
            par_imprimante.setdefault(noeud['imprimante'], []).append(noeud['nom'])
        morceaux = ["%s — %s" % (impr, ", ".join(noms)) for impr, noms in par_imprimante.items()]
        if caisse and self._ecrans_de_la_caisse(caisse):
            return _("Imprimantes de préparation : facultatives, les écrans de cuisine reçoivent "
                     "les commandes (avec des imprimantes en plus, un plat sort sur l'écran ET sur "
                     "papier). Familles de chaque poste, à cocher sur un écran ou une imprimante : "
                     "%(liste)s ; imprimante Autre — aucune famille, case « Prend tout ce "
                     "qu'aucune autre imprimante ne prend ».", liste=" ; ".join(morceaux))
        return _("Imprimantes de préparation à créer (Point de Vente → Configuration → "
                 "Imprimantes), une par poste, familles à cocher : %(liste)s ; Autre — aucune "
                 "famille, case « Prend tout ce qu'aucune autre imprimante ne prend ».",
                 liste=" ; ".join(morceaux))
