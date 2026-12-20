# -*- coding: utf-8 -*-
"""La carte finale du Restaurant Le Messager, posée UNE FOIS.

Source unique : data/carte_finale.json (généré depuis le menu final PDF ; voir
CARTE_FINALE.md dans le dossier de livraison). Ce fichier ne contient AUCUNE
donnée de test : ni coût, ni stock, ni équipe. Ce qui est posé :

- la société « Restaurant Le Messager », à Douala, seulement si elle porte
  encore un nom par défaut (un vrai nom n'est jamais changé), sauf le
  fichier de la livraison de production (data/societe_client.json, hors
  du dépôt git) : son nom, son NIU et son RC, posés une fois (voir
  ``_poser_societe_client``) ;
- sur la caisse « Restaurant » au service à table contrôlé (créée par
  aite_pos_restaurant) : DEUX salles (plan dans models/plan_salle.py) —
  « Salle », 57 tables en 6 blocs, placées comme sur le dessin du client du
  16/12/2026 (halls espacés le 18/12/2026, VIP refaits sur ses dessins du
  19/12/2026 ; une base qui avait le plan de 58 tables y passe, voir
  ``_poser_nouveau_plan`` ; une base qui avait celui de 47 tables, de
  18.0.1.0.6 à 18.0.1.0.8, voir ``_poser_plan_vip``),
  numérotées 1 à 35 sans 13, 100 à 111 et 200 à 210 (les noms
  des blocs sont sur l'image de fond de la salle ; une base qui avait reçu
  la salle de 12 tables passe au plan réel à la mise à niveau, voir
  ``_poser_salle`` ; une base qui avait reçu le plan 18.0.1.0.3, numéroté 1
  à 34, est renumérotée sans 13, voir ``_renumeroter_sans_13``), puis « À
  emporter », 40 tables 300 à 339 (demande du client du 18/12/2026 ; les
  tables 300 à 304 posées jusqu'en 18.0.1.0.4 dans la salle « Salle » y
  passent à la mise à niveau, voir ``_poser_salle_emporter``) ; « Grouper
  les produits par famille sur l'addition et le ticket » coché une fois, et
  « Plusieurs groupes sur une même table » coché une fois (demande du
  client : deux groupes à la même table, deux factures séparées) ; les
  quatre modes de paiement du client, une fois (réponse du 18/12/2026 à
  Q56 : Orange Money, Mobile Money, Banque, Espèces, dans cet ordre à
  l'écran de paiement ; « Espèces » et « Mobile Money », posés avec la
  caisse par aite_pos_restaurant, sont gardés ; voir
  ``_poser_modes_paiement``), puis « Emporté » juste après Espèces (demande
  du 19/12/2026, 18.0.1.0.8 ; un mode du client de ce nom est repris ; voir
  ``_poser_mode_emporte``) ; « Demander le nombre de personnes » décoché
  une fois sur la salle « À emporter » (demande du client du 19/12/2026 :
  pas de nombre de personnes pour les tables à emporter ; voir
  ``_poser_personnes_emporter``) ; et, à chaque pose, le dessin portrait des
  deux salles (tablette tenue en portrait ; seuls les champs aite_portrait_*
  sont écrits, voir ``_poser_portrait``) ;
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
qu'une version suivante du module ajoute à la carte. Seule exception
(18.0.1.0.10, menu d'ouverture) : un prix encore égal à un ancien prix posé
par le module (« prix_precedents » du produit) prend le nouveau prix de la
carte ; un prix changé par le client est gardé, et le bilan le dit
(``plan_prix.prix_a_poser``, ``_bilan_prix``).

Le bilan de la dernière installation ou mise à niveau (une phrase par
société, aussi écrite dans le journal du serveur) est gardé avec sa date dans
le paramètre système aite_resto_messager.dernier_bilan (18.0.1.0.7) : le menu
« Poser la carte Le Messager » le montre d'abord, puis ce qu'il vient de
faire lui-même.

Toutes les écritures sont techniques, en ``sudo()`` (le manager du
restaurant n'a pas les droits produit ni comptabilité).
"""
import base64
import functools
import hashlib
import json
import logging
import os
import re
import unicodedata

from odoo import _, api, fields, models
from odoo.modules.module import get_manifest
from odoo.tools import sql

from . import plan_ecrans, plan_paiement, plan_prix, plan_salle, plan_societe
from .plan_ecrans import MODELE_ECRAN, POSTES

_logger = logging.getLogger(__name__)

# Les identifiants externes de la carte (« produit_<clé> », « famille_<clé> »…)
# sont rangés sous ce nom de module fictif : désinstaller le module ne
# supprime pas la carte du client.
MODULE_IDS = '__aite_resto_messager__'
REGISTRE = 'aite_resto_messager.elements_poses'
# Le bilan de la dernière installation ou mise à niveau (18.0.1.0.7), montré
# par le menu « Poser la carte Le Messager » : JSON {date (UTC), operation
# (« installation » ou « mise_a_niveau »), version, lignes: [{societe (id ou
# null), texte, attente_plan}]}.
BILAN_MEMORISE = 'aite_resto_messager.dernier_bilan'
CHEMIN_CARTE = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data',
                            'carte_finale.json')
CHEMIN_FOND = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data',
                           'fond_salle.png')
CHEMIN_FOND_PORTRAIT = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data',
                                    'fond_salle_portrait.png')
# La société du client (18.0.1.0.8) : fichier FACULTATIF, jamais dans le dépôt
# git (.gitignore), ajouté au seul zip de PRODUCTION du client. Sans lui, rien
# ne change. JSON : {"nom": …, "niu": …, "rc": …, "email": ""} (chaque clé
# facultative ; « email » présent et vide : l'e-mail de la société est vidé).
CHEMIN_SOCIETE = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data',
                              'societe_client.json')
# Les colonnes d'aite_pos_restaurant dont la pose a besoin (dessin portrait ;
# « Demander le nombre de personnes » des salles, 18.0.1.0.22 ; « Garder
# l'employé identifié » de la caisse et « Une couleur par envoi »,
# 18.0.1.0.24) : absentes,
# aite_pos_restaurant n'a pas été mis à niveau.
COLONNES_REQUISES = (('restaurant_table', 'aite_portrait_ref'),
                     ('restaurant_floor', 'aite_portrait_largeur'),
                     ('restaurant_floor', 'aite_demander_personnes'),
                     ('pos_config', 'aite_delai_identification'),
                     ('pos_config', 'aite_couleur_par_envoi'))
# « Garder l'employé identifié » au Messager (demande du 19/12/2026 : « entrer
# le code à chaque fois est un peu lourd ») : 5 minutes sans activité, posées
# une fois par caisse (registre « reglage:delai_identification:<caisse> ») ;
# le client le change ensuite dans les Paramètres, une mise à niveau n'y
# touche plus.
DELAI_IDENTIFICATION_MESSAGER = 5
# « Une couleur par envoi » au Messager (demande du 19/12/2026 : « quand je
# clique sur J'envoie, la couleur change à chaque fois, pour qu'on sache qu'il
# y a une nouvelle commande ») : cochée une fois par caisse (registre
# « reglage:couleur_par_envoi:<caisse> ») ; décochée ensuite par le client,
# elle le reste.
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


def lire_societe_client(chemin=None):
    """Le fichier de la société du client (``CHEMIN_SOCIETE``). Rend
    ``(valeurs, erreur)`` : ``(None, None)`` sans fichier (le cas de tous les
    zips sauf celui de production du client) ; ``(None, raison)`` s'il est
    illisible ; sinon ``({'nom', 'niu', 'rc', 'email'}, None)``, chaque clé
    seulement si le fichier la donne (textes sans espaces autour)."""
    chemin = chemin or CHEMIN_SOCIETE
    if not os.path.isfile(chemin):
        return None, None
    try:
        # utf-8-sig : un fichier enregistré avec une marque d'ordre (BOM) se lit aussi.
        with open(chemin, encoding='utf-8-sig') as fichier:
            donnees = json.load(fichier)
    except (OSError, ValueError) as erreur:
        return None, str(erreur)
    if not isinstance(donnees, dict):
        return None, "ce n'est pas un objet JSON"
    valeurs = {}
    for cle in ('nom', 'niu', 'rc', 'email'):
        if cle not in donnees:
            continue
        valeur = donnees[cle]
        if valeur is None:
            valeur = ""
        if not isinstance(valeur, str):
            return None, "la valeur de « %s » n'est pas un texte" % cle
        valeurs[cle] = valeur.strip()
    if not any(valeurs.get(cle) for cle in ('nom', 'niu', 'rc')):
        return None, "ni nom, ni NIU, ni RC"
    return valeurs, None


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
        société : ensuite, une mise à niveau ne crée jamais de caisse, même
        si le manager a décoché « Service à table contrôlé » (la carte
        manquante est posée, sans salle). Les seuls journaux et modes de
        paiement qu'elle peut créer sont ceux d'« Orange Money » et de
        « Banque », une fois, sur la caisse du module
        (``_poser_modes_paiement``)."""
        bilans = []
        # Installation et mise à niveau (``societes`` vide) : le bilan est
        # aussi gardé dans la base, pour le menu (``_memoriser_bilan``).
        memoriser = societes is None
        lignes = []
        # Mise à niveau de ce module seul (« -u aite_resto_messager ») avec un
        # aite_pos_restaurant dont le code a de nouveaux champs : leurs
        # colonnes ne sont créées que par la mise à niveau
        # d'aite_pos_restaurant. Rien n'est posé (toute lecture des tables
        # échouerait), et le bilan dit quoi faire : « -u aite_pos_restaurant »
        # (qui met aussi ce module à niveau).
        manquants = [colonne for table, colonne in COLONNES_REQUISES
                     if not sql.column_exists(self.env.cr, table, colonne)]
        if manquants:
            bilan = _("La carte n'est pas posée : le module aite_pos_restaurant n'est pas à "
                      "jour dans la base (colonnes absentes : %s). Mettez-le à niveau "
                      "(« -u aite_pos_restaurant », qui met aussi ce module à niveau) : tant "
                      "qu'il ne l'est pas, la caisse ne peut pas lire ses tables.",
                      ", ".join(manquants))
            _logger.warning("Carte Le Messager — %s", bilan)
            if memoriser:
                self._memoriser_bilan([{'societe': None, 'texte': bilan}])
            return [bilan]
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
            attente_plan = not company.chart_template
            if attente_plan:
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
            lignes.append({'societe': company.id, 'texte': bilan, 'attente_plan': attente_plan})
        if memoriser:
            self._memoriser_bilan(lignes)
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
        # D'abord le bilan gardé de la dernière installation ou mise à
        # niveau (18.0.1.0.7 ; avant, il n'allait qu'au journal du serveur),
        # puis ce que le menu vient de faire.
        message = "%s\n\n%s\n%s" % (self._texte_dernier_bilan(self.env.companies),
                                     _("Ce que ce menu vient de faire :"), "\n".join(bilans))
        # Espaces insécables dans les guillemets et avant « : » (18.0.1.0.8) :
        # « salle « » ne finit plus une ligne de la fenêtre.
        message = re.sub(r'« ', '«\u00a0', message)
        message = re.sub(r' (»|:|;|\?|!)', '\u00a0\\1', message)
        return {
            'type': 'ir.actions.client', 'tag': 'display_notification',
            'params': {'title': _("Carte Le Messager"), 'message': message,
                       'sticky': True, 'type': 'info',
                       # Retours à la ligne gardés, défilement si long
                       # (static/backend/bilan.scss).
                       'className': 'o_aite_bilan_carte'},
        }

    # ------------------------------------------------------------------
    # Le bilan de la dernière installation ou mise à niveau (18.0.1.0.7)
    # ------------------------------------------------------------------

    def _operation_en_cours(self):
        """« installation » pendant l'installation du module, sinon
        « mise_a_niveau »."""
        module = self.env['ir.module.module'].sudo().search(
            [('name', '=', 'aite_resto_messager')], limit=1)
        return 'installation' if module.state == 'to install' else 'mise_a_niveau'

    def _bilan_memorise(self):
        """Le bilan gardé (dict), ou None : aucun (base installée avant
        18.0.1.0.7) ou illisible."""
        texte = self.env['ir.config_parameter'].sudo().get_param(BILAN_MEMORISE)
        try:
            valeur = json.loads(texte) if texte else None
        except ValueError:
            return None
        if not isinstance(valeur, dict) or not isinstance(valeur.get('lignes'), list):
            return None
        return valeur

    def _ecrire_bilan_memorise(self, valeur):
        self.env['ir.config_parameter'].sudo().set_param(
            BILAN_MEMORISE, json.dumps(valeur, ensure_ascii=False))

    def _memoriser_bilan(self, lignes):
        """Garde le bilan d'une installation ou d'une mise à niveau
        (``lignes`` : [{societe, texte, attente_plan}]), avec sa date et la
        version du module : le menu le montre ensuite. Remplace le précédent."""
        self._ecrire_bilan_memorise({
            'date': fields.Datetime.to_string(fields.Datetime.now()),
            'operation': self._operation_en_cours(),
            'version': (get_manifest('aite_resto_messager') or {}).get('version') or '',
            'lignes': [{'societe': ligne.get('societe'), 'texte': ligne['texte'],
                        'attente_plan': bool(ligne.get('attente_plan'))} for ligne in lignes],
        })

    def _completer_bilan_memorise(self, company, texte):
        """Base neuve : la carte est posée au chargement du plan comptable,
        APRÈS les données du module (account_chart_template.py). La ligne
        « pas encore de plan comptable » de cette société, dans le bilan
        gardé, est remplacée par ce qui a été posé. Rien d'autre : le
        chargement du plan comptable d'une société créée plus tard n'est ni
        une installation ni une mise à niveau."""
        valeur = self._bilan_memorise()
        if not valeur:
            return False
        remplacee = False
        for ligne in valeur['lignes']:
            if ligne.get('societe') == company.id and ligne.get('attente_plan'):
                ligne.update(texte=texte, attente_plan=False)
                remplacee = True
        if remplacee:
            self._ecrire_bilan_memorise(valeur)
        return remplacee

    def _ajouter_au_bilan_memorise(self, lignes):
        """Les écrans de cuisine créés en fin de chargement
        (``_register_hook``) : ajoutés au bilan gardé de ce chargement."""
        valeur = self._bilan_memorise()
        if not valeur:
            self._memoriser_bilan(lignes)
            return
        valeur['lignes'].extend({'societe': ligne.get('societe'), 'texte': ligne['texte'],
                                 'attente_plan': False} for ligne in lignes)
        self._ecrire_bilan_memorise(valeur)

    def _date_lisible(self, date_utc):
        """« 19/12/2026 à 09:52 » à l'heure de l'utilisateur ; sans fuseau
        connu, à l'heure UTC, et le texte le dit."""
        moment = fields.Datetime.to_datetime(date_utc)
        fuseau = self.env.context.get('tz') or self.env.user.tz
        if fuseau:
            moment = fields.Datetime.context_timestamp(self.with_context(tz=fuseau), moment)
            return moment.strftime("%d/%m/%Y à %H:%M")
        return moment.strftime("%d/%m/%Y à %H:%M") + " (heure UTC)"

    def _texte_dernier_bilan(self, societes):
        """Le bilan gardé de la dernière installation ou mise à niveau, pour
        le menu : seulement les lignes des ``societes`` de l'utilisateur (et
        celles qui ne sont d'aucune société)."""
        valeur = self._bilan_memorise()
        if not valeur:
            return _("Dernière installation ou mise à niveau : son bilan n'a pas été gardé "
                     "dans la base (il ne l'est que depuis la version 18.0.1.0.7 du module) ; "
                     "il est dans le journal du serveur.")
        try:
            date = self._date_lisible(valeur.get('date'))
        except (TypeError, ValueError):
            date = None
        version = valeur.get('version') or ''
        if valeur.get('operation') == 'installation':
            entete = _("Installation du module (version %s)", version) if version \
                else _("Installation du module")
        else:
            entete = _("Dernière mise à niveau (version %s)", version) if version \
                else _("Dernière mise à niveau")
        if date:
            entete = _("%(entete)s, le %(date)s", entete=entete, date=date)
        textes = [ligne.get('texte') or '' for ligne in valeur['lignes']
                  if not ligne.get('societe') or ligne.get('societe') in societes.ids]
        if not textes:
            return _("%s : rien pour vos sociétés.", entete)
        return "%s :\n%s" % (entete, "\n".join(textes))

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
        # Les prix des produits déjà posés (18.0.1.0.10, menu d'ouverture) :
        # mis au prix du menu s'ils sont encore à un ancien prix posé par le
        # module (``prix_precedents``), gardés sinon (prix du client).
        prix = {'changes': [], 'gardes': []}
        # Une fois par société (18.0.1.0.10) : les produits du menu d'ouverture
        # dont le prix diffère du menu prennent le prix du menu, même changé à
        # la main ; le bilan les liste (ancien → nouveau).
        cle_menu = 'reglage:prix_menu_ouverture:%d' % company.id
        aligner_menu = cle_menu not in deja
        recus.add(cle_menu)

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
        # --- le nom, le NIU et le RC du client (fichier de la livraison de
        # production seulement), une fois, sur la société de la caisse.
        societe_client = self._poser_societe_client(company, caisse, deja)
        recus |= societe_client['recus']

        # --- la salle et ses tables (une fois par caisse). « salle: » : la
        # base a reçu une salle (12 tables jusqu'en 18.0.1.0.1) ;
        # « salle_plan: » : elle a reçu le plan réel (63 tables en 7 blocs jusqu'en
        # 18.0.1.0.4, dont le bloc « À emporter » 300 à 304 ; 58 en 6 en
        # 18.0.1.0.5 ; 47 en 6 de 18.0.1.0.6 à 18.0.1.0.8, « salle_plan_0106: » ;
        # 57 en 6 depuis 18.0.1.0.9, « salle_plan_0109: ») ;
        # « salle_sans_13: » : elle a reçu ce plan numéroté sans 13
        # (18.0.1.0.4). Une base qui n'a que la première clé passe des 12
        # tables au plan réel, directement sans 13 (``reprise``) ; une base
        # qui a les deux premières (plan 18.0.1.0.2 ou 18.0.1.0.3, numéroté 1
        # à 34) est renumérotée. La troisième clé n'est écrite qu'une fois la
        # renumérotation finie : tant qu'une table attend que le client
        # libère un numéro, chaque pose (mise à niveau ou menu) reprend là où
        # elle s'était arrêtée. De même pour la salle « À emporter »
        # (18.0.1.0.5) : « table_emporter:<caisse>:<numéro> » pour chaque
        # table reçue, « salle_emporter: » quand les 30 le sont,
        # « salle_emporter_40: » quand les 40 le sont, au dessin de 18.0.1.0.6.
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
            # Le nouveau dessin de la salle « Salle » (18.0.1.0.6 : VIP
            # refaits, espaces dans les halls ; depuis 18.0.1.0.9, une base
            # de 18.0.1.0.5 passe directement aux VIP du 19/12/2026, et
            # seule la 211 est retirée), après la
            # renumérotation sans 13 : elle laisse les tables à leur place de
            # 18.0.1.0.5, d'où elles partent.
            attente_numero = [ancien for ancien, _nouveau in salle.get('bloquees') or []]
            salle['nouveau_plan'] = self._poser_nouveau_plan(caisse, deja, attente_numero)
            recus |= salle['nouveau_plan']['recus']
            # Les VIP du 19/12/2026 (18.0.1.0.9), sur une base qui avait la
            # salle de 47 tables (18.0.1.0.6 à 18.0.1.0.8) : après le
            # passage précédent, d'où elle part.
            salle['plan_vip'] = self._poser_plan_vip(caisse, deja, salle['nouveau_plan'])
            recus |= salle['plan_vip']['recus']
            crees['tables'] += len(salle['plan_vip']['creees'])
            # La deuxième salle, « À emporter » (18.0.1.0.5), après la
            # première : sur une base qui avait le plan 1 à 34, la
            # renumérotation sans 13 est faite (elle ne touche jamais les
            # tables 300 à 304) ; les deux travaux sont indépendants.
            salle['emporter'] = self._poser_salle_emporter(
                caisse, deja, premiere=cle_salle not in deja)
            crees['tables'] += len(salle['emporter']['creees'])
            recus |= salle['emporter']['recus']
            # La salle « À emporter » ne demande pas le nombre de personnes
            # (demande du client du 19/12/2026), une fois ; la salle
            # « Salle », si (la case est cochée d'office).
            salle['personnes'] = self._poser_personnes_emporter(caisse, deja)
            recus |= salle['personnes']['recus']
            # Le dessin portrait des deux salles (tablette tenue en
            # portrait), après les deux salles : il suit les tables là où
            # les deux poses les ont laissées. Rejoué à chaque pose.
            salle['portrait'] = self._poser_portrait(
                caisse, deja, attente_numero=attente_numero,
                attente_emporter=salle['emporter'].get('jointes') or [],
                attente_plan=salle['nouveau_plan']['attente'] or salle['plan_vip']['attente'])
            recus |= salle['portrait']['recus']
            # Les quatre modes de paiement du client (18.0.1.0.6), une fois ;
            # la caisse ouverte, rien n'est changé et la pose suivante le fait.
            modes = self._poser_modes_paiement(caisse, deja, premiere=cle_salle not in deja)
            recus |= modes['recus']
            # « Emporté » (demande du client du 19/12/2026), une fois, juste
            # après Espèces : après les quatre, sur une caisse neuve comme sur
            # une caisse dont les quatre sont déjà posés (18.0.1.0.6).
            modes['emporte'] = self._poser_mode_emporte(caisse, deja, modes)
            recus |= modes['emporte']['recus']
            if modes['emporte']['etat'] == 'ajoute':
                modes['ordre'] = self._ordre_ecran(caisse)   # pour le bilan
        else:
            modes = {}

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
            if modele and element in deja and modele.active:
                suite = plan_prix.prix_a_poser(modele.list_price, produit, aligner_menu)
                if suite == 'change':
                    ancien = modele.list_price
                    modele.list_price = produit['prix']
                    prix['changes'].append((modele.name, ancien, produit['prix']))
                elif suite == 'garde':
                    prix['gardes'].append((modele.name, modele.list_price, produit['prix']))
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

        # --- garder l'employé identifié : 5 minutes, posées une fois (à
        # l'installation, ou à la mise à niveau d'une base qui ne les a jamais
        # reçues). Le client le change ensuite (0 compris) : une mise à
        # niveau ne le réécrit jamais. Une valeur que le client aurait déjà
        # posée avant cette version est gardée. Ce n'est pas un réglage
        # réservé à la caisse fermée : posé même caisse ouverte, chaque
        # tablette le lit à son prochain chargement.
        identification = self._poser_delai_identification(caisse, deja)
        recus |= identification.pop('recus')

        # --- une couleur par envoi : cochée une fois, comme le réglage
        # précédent (même caisse ouverte : chaque tablette la lit à son
        # prochain chargement) ; décochée ensuite par le client, elle le reste.
        couleurs = self._poser_couleur_par_envoi(caisse, deja)
        recus |= couleurs.pop('recus')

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
                           salle=salle, ecrans=ecrans, modes=modes,
                           societe_client=societe_client, identification=identification,
                           couleurs=couleurs, prix=prix)

    def _poser_couleur_par_envoi(self, caisse, deja):
        """« Une couleur par envoi » de la caisse du module : cochée une fois
        (registre « reglage:couleur_par_envoi:<caisse> »). Rend {'recus':
        clés du registre, 'etat': None (rien à faire : déjà posée, pas de
        caisse), 'pose' (cochée cette fois) ou 'client' (déjà cochée par le
        client avant cette version)}."""
        if not caisse or 'aite_couleur_par_envoi' not in caisse._fields:
            return {'recus': set(), 'etat': None}
        cle = 'reglage:couleur_par_envoi:%d' % caisse.id
        if cle in deja:
            return {'recus': {cle}, 'etat': None}
        if caisse.aite_couleur_par_envoi:
            return {'recus': {cle}, 'etat': 'client'}
        caisse.aite_couleur_par_envoi = True
        return {'recus': {cle}, 'etat': 'pose'}

    def _poser_delai_identification(self, caisse, deja):
        """« Garder l'employé identifié (minutes sans activité) » de la caisse
        du module : ``DELAI_IDENTIFICATION_MESSAGER`` minutes, une fois
        (registre « reglage:delai_identification:<caisse> »). Rend {'recus':
        clés du registre, 'etat': None (rien à faire : déjà posé, pas de
        caisse), 'pose' (posé cette fois) ou 'client' (le client avait déjà
        réglé une autre valeur : gardée), 'minutes'}."""
        if not caisse or 'aite_delai_identification' not in caisse._fields:
            return {'recus': set(), 'etat': None}
        cle = 'reglage:delai_identification:%d' % caisse.id
        if cle in deja:
            return {'recus': {cle}, 'etat': None}
        minutes = caisse.aite_delai_identification
        if minutes:
            return {'recus': {cle}, 'etat': 'client', 'minutes': minutes}
        caisse.aite_delai_identification = DELAI_IDENTIFICATION_MESSAGER
        return {'recus': {cle}, 'etat': 'pose', 'minutes': DELAI_IDENTIFICATION_MESSAGER}

    def _poser_societe_client(self, company, caisse, deja):
        """Le nom, le NIU et le RC du client sur la société de la caisse, lus
        dans data/societe_client.json (``lire_societe_client``). Ce fichier
        n'est PAS dans le dépôt git : il n'est ajouté qu'au zip de production
        du client ; sans lui (zip avec données de test, autre client), rien
        ne change et le bilan n'en dit rien.

        Posé UNE fois dans la base (registre « societe_client:<société> »),
        à l'installation ou à la mise à niveau, sur la société qui porte la
        caisse au service à table contrôlé, et seulement si la base n'a
        qu'UNE société (sinon on ne sait pas laquelle est le restaurant :
        rien n'est posé, le bilan le dit) :

        - nom (``name``) ;
        - NIU (``vat``, le « N° TVA » d'Odoo : au Cameroun, le numéro
          d'identifiant unique) et RC (``company_registry``, « ID de la
          société »), seulement s'ils sont VIDES : un numéro déjà écrit par
          le client est gardé (le bilan le dit s'il diffère du fichier) ; et
          pas quand l'en-tête du ticket d'une caisse de la société les dit
          déjà (la fiche de réglages du 19/12/2026 : « NIU : … » et « RC :
          … » dans l'en-tête personnalisé, N° TVA laissé vide ;
          ``plan_societe.entete_dit``) : le ticket ne les imprime pas deux
          fois ;
        - e-mail vidé si le fichier le donne vide.

        Le nom, le RC et l'e-mail sont écrits d'abord ; le NIU à part : si
        Odoo le refuse (contrôle des numéros de TVA de base_vat, pour un pays
        qui en a un), il est posé sans ce contrôle, comme le permet base_vat
        (le numéro vient du client), et le bilan le dit. Ensuite, ces champs
        sont au client : changés par lui (Paramètres → Sociétés), une mise à
        niveau ne les réécrit jamais. Un fichier illisible ou un refus
        d'Odoo : rien n'est retenu, le bilan le dit, la pose suivante
        réessaie.

        Rend {'recus', 'etat' (None, 'pose', 'illisible', 'erreur',
        'plusieurs'), 'valeurs', 'ecrits', 'gardes', 'dans_entete',
        'niu_sans_controle', 'erreur', 'nb_societes'}."""
        res = {'recus': set(), 'etat': None, 'valeurs': {}, 'ecrits': {}, 'gardes': {},
               'dans_entete': {}, 'niu_sans_controle': None, 'erreur': None, 'nb_societes': 0}
        if not caisse or any(e.startswith('societe_client:') for e in deja):
            return res
        donnees, erreur = lire_societe_client()
        if erreur:
            res.update(etat='illisible', erreur=erreur)
            return res
        if not donnees:
            return res
        nb_societes = self.env['res.company'].sudo().search_count([])
        if nb_societes > 1:
            res.update(etat='plusieurs', nb_societes=nb_societes)
            return res
        entetes = self.env['pos.config'].sudo().with_context(active_test=False).search(
            [('company_id', '=', company.id)], order='id')
        valeurs = {}
        if donnees.get('nom') and company.name != donnees['nom']:
            valeurs['name'] = donnees['nom']
        numeros = {}
        for cle, champ in (('niu', 'vat'), ('rc', 'company_registry')):
            if not donnees.get(cle):
                continue
            actuel = (company[champ] or "").strip()
            if actuel == donnees[cle]:
                continue    # déjà dans la société (la fiche de réglages : le RC)
            caisses = entetes.filtered(
                lambda c, k=cle: plan_societe.entete_dit(c.receipt_header, k, donnees[k]))
            if caisses:
                res['dans_entete'][cle] = caisses
            elif not actuel:
                numeros[champ] = donnees[cle]
            elif actuel != donnees[cle]:
                res['gardes'][cle] = actuel
        if 'email' in donnees and (company.email or "") != donnees['email']:
            valeurs['email'] = donnees['email'] or False
        if 'company_registry' in numeros:
            valeurs['company_registry'] = numeros['company_registry']
        try:
            with self.env.cr.savepoint():
                if valeurs:
                    company.write(valeurs)
        except Exception as erreur:  # noqa: BLE001 — la carte ne doit pas être annulée
            _logger.exception("Carte Le Messager — société du client")
            res.update(etat='erreur', erreur=erreur)
            return res
        ecrits = dict(valeurs)
        if 'vat' in numeros:
            try:
                with self.env.cr.savepoint():
                    company.write({'vat': numeros['vat']})
            except Exception as refus:  # noqa: BLE001 — contrôle de base_vat
                _logger.info("Carte Le Messager — NIU refusé par le contrôle d'Odoo (%s) : "
                             "posé sans ce contrôle", refus)
                try:
                    with self.env.cr.savepoint():
                        company.with_context(no_vat_validation=True).write(
                            {'vat': numeros['vat']})
                    res['niu_sans_controle'] = str(refus)
                except Exception as erreur:  # noqa: BLE001
                    _logger.exception("Carte Le Messager — NIU du client")
                    res.update(etat='erreur', erreur=erreur, ecrits=ecrits)
                    return res
            ecrits['vat'] = numeros['vat']
        res.update(etat='pose', valeurs=donnees, ecrits=ecrits,
                   recus={'societe_client:%d' % company.id})
        res['societe'] = company
        return res

    def _bilan_societe_client(self, societe):
        """Ce que la pose a fait de la société du client
        (``_poser_societe_client``) ; rien sans le fichier."""
        etat = societe.get('etat')
        fichier = "data/societe_client.json"
        if etat == 'illisible':
            return _(" Société : le fichier %(fichier)s de la livraison est illisible "
                     "(%(erreur)s) : le nom, le NIU et le RC ne sont pas posés. Prévenez AITE "
                     "Consulting.", fichier=fichier, erreur=societe['erreur'])
        if etat == 'plusieurs':
            return _(" Société : la base a %(nombre)d sociétés ; le nom, le NIU et le RC du "
                     "fichier de la livraison ne sont posés sur aucune (on ne sait pas laquelle "
                     "est le restaurant). Écrivez-les vous-même sur la société du restaurant "
                     "(Paramètres → Sociétés).", nombre=societe['nb_societes'])
        if etat == 'erreur':
            deja = societe.get('ecrits') or {}
            phrase = _(" Société : le NIU n'a pas pu être posé (%(erreur)s)",
                       erreur=societe['erreur']) if deja else \
                _(" Société : le nom, le NIU et le RC n'ont pas pu être posés (%(erreur)s) ; "
                  "rien n'a été changé", erreur=societe['erreur'])
            return phrase + _(". Prévenez AITE Consulting.")
        if etat != 'pose':
            return ""
        valeurs = societe['valeurs']
        ecrits = societe.get('ecrits') or {}
        company = societe['societe']
        morceaux = []
        if 'name' in ecrits:
            morceaux.append(_("nom « %s »", company.name))
        if 'vat' in ecrits:
            morceaux.append(_("NIU %s (champ « N° TVA »)", company.vat))
        if 'company_registry' in ecrits:
            morceaux.append(_("RC %s (champ « ID de la société »)", company.company_registry))
        if 'email' in ecrits:
            morceaux.append(_("e-mail « %s »", company.email) if company.email
                            else _("e-mail vidé"))
        if morceaux:
            phrase = _(" Société (fichier de la livraison, posé une fois) : %s.",
                       ", ".join(morceaux))
        else:
            phrase = _(" Société (fichier de la livraison) : rien à changer.")
        libelles = {'niu': "NIU", 'rc': "RC"}
        for cle, caisses in (societe.get('dans_entete') or {}).items():
            phrase += _(" Le %(quoi)s est déjà dans l'en-tête du ticket de la caisse %(caisses)s "
                        "(Point de Vente → Configuration → Paramètres) : il n'est pas écrit dans "
                        "la société, pour ne pas l'imprimer deux fois.",
                        quoi=libelles[cle],
                        caisses=", ".join("« %s »" % c.name for c in caisses))
        for cle, garde in (societe.get('gardes') or {}).items():
            phrase += _(" Votre %(quoi)s « %(garde)s », déjà écrit dans la société, est gardé (le "
                        "fichier de la livraison dit « %(fichier)s »).",
                        quoi=libelles[cle], garde=garde, fichier=valeurs.get(cle))
        if societe.get('niu_sans_controle'):
            phrase += _(" Odoo refusait ce NIU (%s) : il est posé sans ce contrôle, tel que vous "
                        "l'avez donné.", societe['niu_sans_controle'])
        lignes = [ligne for champ, ligne in (('vat', "« NIU : … »"),
                                             ('company_registry', "« RC : … »"))
                  if champ in ecrits]
        if lignes:
            phrase += _(" Après rechargement de la caisse sur chaque tablette, le ticket imprime "
                        "sous le nom %s.", " et ".join(lignes))
        if morceaux:
            phrase += _(" Si vous les changez ensuite (Paramètres → Sociétés), une mise à "
                        "niveau ne les remet pas.")
        return phrase

    def _salle_de_la_caisse(self, caisse):
        """La salle principale de ``caisse``, où le module pose les 57 tables
        du plan (« Salle ») : sa première salle, hors la salle « À emporter »
        du module (``_salle_emporter``). Quand le client en a ajouté d'autres
        (Odoo les range par ordre puis par nom : une salle « Bar » passe
        devant « Salle »), celle qui porte le plus de tables dessinées par le
        module — au plan réel, au plan de 47 tables de 18.0.1.0.6 à
        18.0.1.0.8, au plan de 58 tables de 18.0.1.0.5, au bloc
        « À emporter » de 18.0.1.0.4, au plan 18.0.1.0.3 sous leur ancien
        numéro, ou restées au dessin d'origine des 12 ; à égalité, la
        première. Sans cela, une mise à niveau poserait les
        tables du plan dans la salle ajoutée par le client."""
        salles = caisse.floor_ids - self._salle_emporter(caisse)
        if len(salles) < 2:
            return salles
        du_module = dict.fromkeys(salles.ids, 0)
        numeros = sorted(set(plan_salle.NUMEROS) | set(plan_salle.NUMEROS_0105)
                         | set(plan_salle.NUMEROS_0103))
        for table in self.env['restaurant.table'].search(
                [('floor_id', 'in', salles.ids), ('table_number', 'in', numeros)]):
            etat = plan_salle.etat_table(
                table.table_number, {champ: table[champ] for champ in plan_salle.CHAMPS_DESSIN})
            if etat in plan_salle.ETATS_DU_MODULE:
                du_module[table.floor_id.id] += 1
        return max(salles, key=lambda salle: du_module[salle.id])   # à égalité : la première

    def _poser_salle(self, caisse, reprise=False, deja_plan=False, deja_sans_13=False):
        """La salle principale de la caisse, « Salle » : les 57 tables du plan
        réel (models/plan_salle.py : Comptoir 1 à 4, Hall 1 5 à 12 et 14 à 18,
        Bridge 19 à 22, Hall 2 23 à 35, VIP 2 100 à 111, VIP 1 200 à 210 —
        aucune table 13 ; les tables à emporter ont leur salle,
        ``_poser_salle_emporter``), placées comme sur le dessin
        du client ; elles tiennent sans défilement, à leur taille, sur une
        tablette de 1 024 × 768 tenue en paysage, onglets des deux salles
        compris (aite_pos_restaurant 18.0.1.0.20), et la caisse met le plan
        à l'échelle d'un écran plus petit ou tenu en portrait
        (aite_pos_restaurant 18.0.1.0.19).

        La salle est la première salle de la caisse (« Salle », créée avec la
        caisse), ou, si le client en a ajouté d'autres, celle qui porte les
        tables du module (``_salle_de_la_caisse`` ; jamais la salle « À
        emporter ») ; elle n'est créée que si la caisse n'en a aucune autre.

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
                {'name': plan_salle.NOM_SALLE, 'pos_config_ids': [(4, caisse.id)]})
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
    # Le nouveau dessin de la salle « Salle » (18.0.1.0.6)
    # ------------------------------------------------------------------

    def _tables_servies(self, tables):
        """Les ids des ``tables`` qui portent une addition ouverte (brouillon)
        ou un groupe ouvert (« 107B », aite_pos_restaurant)."""
        if not tables:
            return set()
        Commandes = self.env['pos.order'].sudo()
        ids = set(Commandes.search([('state', '=', 'draft'),
                                    ('table_id', 'in', tables.ids)]).table_id.ids)
        if 'aite_table_groupe_id' in Commandes._fields:
            ids |= set(Commandes.search([('state', '=', 'draft'),
                                         ('aite_table_groupe_id', 'in', tables.ids)]
                                        ).aite_table_groupe_id.ids)
        return ids

    def _groupe_reuni(self, table):
        """Les tables ACTIVES réunies à ``table`` sur la caisse (Odoo 18 :
        ``parent_id`` ; sa table mère, ses filles, de proche en proche),
        ``table`` comprise. Une table archivée n'est plus sur la caisse
        (« Supprimer » dans la caisse archive la table) : elle ne compte pas,
        même si elle garde sa table mère."""
        Tables = self.env['restaurant.table']
        if not table.active or 'parent_id' not in Tables._fields:
            return table
        groupe, a_voir = table, table
        while a_voir:
            liees = a_voir.parent_id.filtered('active') | Tables.search(
                [('parent_id', 'in', a_voir.ids)])
            a_voir = liees - groupe
            groupe |= a_voir
        return groupe

    def _tables_en_service(self, tables):
        """Les ids des ``tables`` actives en service : une addition ouverte ou
        un groupe ouvert sur la table, ou sur une table active réunie à elle
        (la caisse ouvre la table mère quand on touche une table réunie, et
        sépare les tables quand l'addition est encaissée). Des tables réunies
        sans addition ouverte ne sont pas en service : la caisse fermée, la
        pose les sépare elle-même (``_separer``)."""
        return {table.id for table in tables.filtered('active')
                if self._tables_servies(self._groupe_reuni(table))}

    def _separer(self, table):
        """Sépare ``table`` des tables réunies à elle (sa table mère et ses
        filles, archivées comprises), comme la caisse le fait à
        l'encaissement : ``parent_id`` vidé ; aucune place n'est touchée.
        Rend les numéros des tables actives qui lui étaient réunies."""
        if 'parent_id' not in table._fields:
            return []
        Tables = self.env['restaurant.table'].with_context(active_test=False)
        filles = Tables.search([('parent_id', '=', table.id)])
        liees = (table.parent_id | filles).filtered('active')
        filles.write({'parent_id': False})
        if table.parent_id:
            table.parent_id = False
        return sorted(liees.mapped('table_number'))

    def _poser_nouveau_plan(self, caisse, deja, attente_numero=()):
        """Le nouveau dessin de la salle « Salle » (demandes du client du
        18/12/2026, models/plan_salle.py) sur une base qui avait le plan de 58
        tables (18.0.1.0.4, 18.0.1.0.5, ou la première version de 18.0.1.0.6) :
        un espace après chaque groupe de 6 tables dans les halls (en partant
        du bas) et les VIP du moment — depuis 18.0.1.0.9, ceux du dessin du
        19/12/2026 : VIP 1 de 11 tables (210 209 208 207 / 206 205 204 /
        203 202 201 200), VIP 2 de 12 (111 110 109 108 / 107 106 105 104 /
        103 102 101 100), et la seule table 211 retirée (jusqu'en 18.0.1.0.8 : VIP 1 de
        6 tables, VIP 2 de 7, 107 à 111 et 206 à 211 retirées). Sur une base
        neuve, le plan est déjà posé ainsi : rien à faire.

        Règle (``plan_salle.etat_nouveau_plan``, ``etat_retrait``,
        ``nouveau_plan_a_faire``) :

        - une table du plan restée à sa place de 18.0.1.0.5 (à
          ``plan_salle.TOLERANCE_PORTRAIT`` pixels près, active, seule de son
          numéro, dans la salle « Salle » du module) prend sa nouvelle place et
          sa nouvelle taille : même enregistrement, ses additions avec ; sa
          forme et ses places assises ne sont pas touchées ;
        - une table retirée restée à sa place est ARCHIVÉE (jamais supprimée :
          ses ventes passées restent dans les rapports) ;
        - une table déplacée ou modifiée par le client, retirée ou non, n'est
          jamais touchée (le bilan la nomme) : une table retirée que le client
          a déplacée sert peut-être à sa nouvelle place, il l'archive lui-même
          si elle ne sert plus ;
        - seules les tables ACTIVES comptent : une table archivée (par le
          client, ou « Supprimer » dans la caisse) n'est jamais touchée et
          n'empêche rien (un double archivé d'une table restée à sa place ne
          la protège pas) ; deux tables actives du même numéro ne sont pas
          touchées (le bilan le dit) ;
        - RIEN n'est fait tant que la caisse est ouverte (une tablette qui n'a
          pas rechargé la caisse montrerait encore une table archivée et
          pourrait y ouvrir une addition), ni tant qu'une table à retirer a une
          addition ouverte ou un groupe ouvert, sur elle ou sur une table
          réunie à elle (rien n'est forcé ; elle resterait sur le plan, sous
          une table mise à sa place) : le bilan le dit, et la pose suivante
          (caisse fermée, addition encaissée) fait tout d'un coup ;
        - une table à retirer ou à déplacer encore réunie à une autre SANS
          addition ouverte (la caisse fermée : réunion restée d'un service)
          en est séparée (``_separer``, comme la caisse à l'encaissement) :
          sinon une table retirée ne pourrait jamais l'être (la caisse ne
          sépare des tables qu'à l'encaissement), et Odoo dessinerait une
          table déplacée contre sa table mère, pas à sa nouvelle place.

        ``attente_numero`` : les anciens numéros des tables qui attendent leur
        renumérotation sans 13 (base de 18.0.1.0.3 dont un numéro est pris
        par une table du client) : le nouveau dessin attend aussi, pour ne
        pas mêler les deux dessins ; il est posé d'un coup à la pose qui finit
        la renumérotation.

        Registre : « salle_plan_0106:<caisse> » une fois le passage fait ;
        ensuite la salle est au client, plus rien n'est déplacé ni archivé.

        Rend {'recus', 'salle', 'deplacees', 'archivees', 'en_service',
        'gardees' (tables retirées du client), 'client' (tables du plan du
        client), 'doublons' (numéros portés par plusieurs tables actives),
        'separees' ([(numéro, numéros des tables qui lui étaient réunies)]),
        'attente', 'ouverte' (session), 'renumerotation' (attend la
        renumérotation sans 13), 'finie'}."""
        bilan = {'recus': set(), 'salle': self.env['restaurant.floor'], 'deplacees': [],
                 'archivees': [], 'en_service': [], 'gardees': [], 'client': [],
                 'doublons': [], 'separees': [],
                 'attente': False, 'ouverte': None, 'renumerotation': False, 'finie': False}
        cle = 'salle_plan_0106:%d' % caisse.id
        if cle in deja:
            bilan['finie'] = True
            return bilan    # la salle est au client
        salle = self._salle_de_la_caisse(caisse)
        if not salle:
            return bilan
        bilan['salle'] = salle
        if attente_numero:
            bilan.update(attente=True, renumerotation=True)
            return bilan
        Tables = self.env['restaurant.table'].with_context(active_test=False)
        salles = caisse.with_context(active_test=False).floor_ids | salle
        numeros = list(plan_salle.NUMEROS) + list(plan_salle.NUMEROS_RETIRES)
        par_numero = {}
        for table in Tables.search([('floor_id', 'in', salles.ids),
                                    ('table_number', 'in', numeros)], order='id'):
            par_numero.setdefault(table.table_number, Tables.browse())
            par_numero[table.table_number] |= table
        # Seules les tables actives comptent (voir plus haut).
        actives = {numero: tables.filtered('active') for numero, tables in par_numero.items()}
        retirees = Tables.browse([t.id for numero in plan_salle.NUMEROS_RETIRES
                                  for t in actives.get(numero, Tables.browse())])
        en_service = self._tables_en_service(retirees)

        def dessin(table):
            return {champ: table[champ] for champ in plan_salle.CHAMPS_DESSIN}

        places, retraits = {}, {}
        for numero, tables in actives.items():
            if not tables:
                if numero in plan_salle.NUMEROS_RETIRES:
                    retraits[numero] = 'faite'
                continue    # une table du plan archivée : au client
            if len(tables) > 1:
                bilan['doublons'].append(numero)
            table, seule = tables[:1], len(tables) == 1
            if numero in plan_salle.NUMEROS_RETIRES:
                retraits[numero] = plan_salle.etat_retrait(
                    numero, dessin(table), active=True, dans_la_salle=table.floor_id == salle,
                    seule=seule, en_service=table.id in en_service)
            else:
                places[numero] = plan_salle.etat_nouveau_plan(
                    numero, dessin(table), active=True,
                    dans_la_salle=table.floor_id == salle, seule=seule)
        session = self.env['pos.session'].sudo().search(
            [('config_id', 'in', (caisse | salle.pos_config_ids).ids), ('state', '!=', 'closed')],
            order='id', limit=1)
        a_faire = plan_salle.nouveau_plan_a_faire(places, retraits, caisse_ouverte=bool(session))
        bilan['doublons'].sort()
        bilan.update(en_service=a_faire['en_service'], attente=a_faire['attente'],
                     gardees=[n for n in a_faire['gardees'] if n not in bilan['doublons']],
                     client=[n for n in a_faire['client'] if n not in bilan['doublons']])
        if a_faire['attente']:
            bilan['ouverte'] = session
            return bilan    # rien n'est fait ni retenu : la pose suivante le fera
        # Réunions restées sans addition ouverte (la caisse est fermée, et
        # aucune table à retirer n'est en service) : séparées d'abord.
        for numero in a_faire['deplacer'] + a_faire['archiver']:
            groupe = self._groupe_reuni(actives[numero])
            if len(groupe) > 1 and self._tables_servies(groupe):
                # Une table du plan réunie à une table servie (addition
                # restée d'une session fermée) : la caisse les séparera à
                # l'encaissement. (Une table à retirer servie attend : voir
                # plus haut.)
                continue
            liees = self._separer(actives[numero])
            if liees:
                bilan['separees'].append((numero, liees))
        for numero in a_faire['deplacer']:
            nouvelle = plan_salle.table_du_plan(numero)
            actives[numero].write({champ: nouvelle[champ] for champ in plan_salle.CHAMPS_PLACE})
            bilan['deplacees'].append(numero)
        for numero in a_faire['archiver']:
            actives[numero].write({'active': False})
            bilan['archivees'].append(numero)
        bilan['finie'] = True
        bilan['recus'].add(cle)
        return bilan

    # ------------------------------------------------------------------
    # Les VIP du 19/12/2026 (18.0.1.0.9)
    # ------------------------------------------------------------------

    def _poser_plan_vip(self, caisse, deja, nouveau_plan=None):
        """Les VIP des dessins du client du 19/12/2026 (« la disposition
        finale des tables », models/plan_salle.py) sur une base qui avait la
        salle de 47 tables (18.0.1.0.6 à 18.0.1.0.8) : VIP 1 de 11 tables
        (210 209 208 207 / 206 205 204 / 203 202 201 200, un espace plus
        grand avant la rangée du bas), VIP 2 de 12 tables (111 110 109 108 /
        107 106 105 104 / 103 102 101 100) ; la salle passe de 47 à 57
        tables. Les halls, le Bridge et le Comptoir ne bougent pas. Sur une base neuve, ou après le passage
        depuis le plan de 58 tables (``_poser_nouveau_plan``, qui pose
        directement ces VIP), tout est déjà à sa place : rien à faire.

        Règle (``plan_salle.etat_plan_vip``, ``plan_vip_a_faire``) — la même
        que celle du passage de 18.0.1.0.6 :

        - une table des VIP restée à sa place de 18.0.1.0.6 (à
          ``plan_salle.TOLERANCE_PORTRAIT`` pixels près, active, seule de son
          numéro, dans la salle « Salle » du module) prend sa nouvelle place
          et sa nouvelle taille : même enregistrement, ses additions et ses
          ventes avec ; sa forme et ses places assises ne sont pas touchées ;
        - les tables 107 à 111 et 206 à 210 reviennent : sans table active de
          ce numéro, la table ARCHIVÉE de ce numéro (archivée par 18.0.1.0.6,
          ou par le client) est réactivée et mise à sa place — même
          enregistrement, ses ventes passées avec, jamais une seconde table
          de ce numéro (``plan_salle.table_archivee_a_reprendre``) ; sans
          aucune table de ce numéro (base installée en 18.0.1.0.6 ou après),
          elle est créée ; seule la 211 reste archivée ;
        - une table déplacée, redimensionnée ou ajoutée par le client (une
          table 107 qu'il aurait créée lui-même, par exemple) n'est jamais
          touchée (le bilan la nomme) ; deux tables actives du même numéro
          non plus ; une autre table du plan qu'il a archivée ne revient pas ;
        - aucune table n'est archivée : une addition ouverte n'empêche rien,
          elle reste sur sa table ;
        - RIEN n'est fait tant que la caisse est ouverte (une tablette qui
          n'a pas rechargé la caisse montrerait encore l'ancien plan, sans
          les tables remises) : le bilan le dit, et la pose suivante (caisse
          fermée) fait tout d'un coup ; de même tant que le passage depuis le
          plan de 58 tables attend (``nouveau_plan`` : rendu par
          ``_poser_nouveau_plan``) ;
        - une table à déplacer encore réunie à une autre SANS addition
          ouverte en est séparée (``_separer``, comme la caisse à
          l'encaissement) ; une table réactivée n'est réunie à aucune ;
        - en même temps que les tables, l'image des noms des blocs de la
          salle (paysage) est remplacée par celle du module (data/
          fond_salle.png : « VIP 1 » monté avec son bloc) si c'est encore
          exactement l'image livrée de 18.0.1.0.5 à 18.0.1.0.8
          (``plan_salle.fond_paysage_a_remplacer``) ; une image du client
          n'est jamais touchée, une image retirée ne revient pas.

        Registre : « salle_plan_0109:<caisse> » une fois le passage fait ;
        ensuite la salle est au client, plus rien n'est déplacé ni réactivé.

        Rend {'recus', 'salle', 'deplacees', 'reactivees', 'creees',
        'client', 'doublons', 'separees', 'prevues' (à faire, quand la pose
        attend), 'attente', 'ouverte' (session), 'apres_nouveau_plan'
        (attend le passage depuis le plan de 58 tables), 'fond' ('remplace'
        quand l'image paysage est remplacée), 'finie'}."""
        bilan = {'recus': set(), 'salle': self.env['restaurant.floor'], 'deplacees': [],
                 'reactivees': [], 'creees': [], 'client': [], 'doublons': [], 'separees': [],
                 'prevues': [], 'attente': False, 'ouverte': None, 'apres_nouveau_plan': False,
                 'fond': None, 'finie': False}
        cle = 'salle_plan_0109:%d' % caisse.id
        if cle in deja:
            bilan['finie'] = True
            return bilan    # la salle est au client
        salle = self._salle_de_la_caisse(caisse)
        if not salle:
            return bilan
        bilan['salle'] = salle
        if nouveau_plan is not None and not nouveau_plan.get('finie'):
            bilan.update(attente=True, apres_nouveau_plan=True)
            return bilan
        Tables = self.env['restaurant.table'].with_context(active_test=False)
        salles = caisse.with_context(active_test=False).floor_ids | salle
        par_numero = {}
        for table in Tables.search([('floor_id', 'in', salles.ids),
                                    ('table_number', 'in', list(plan_salle.NUMEROS))], order='id'):
            par_numero.setdefault(table.table_number, Tables.browse())
            par_numero[table.table_number] |= table
        actives = {numero: tables.filtered('active') for numero, tables in par_numero.items()}

        def dessin(table):
            return {champ: table[champ] for champ in plan_salle.CHAMPS_DESSIN}

        places = {}
        for numero, tables in actives.items():
            if not tables:
                continue
            if len(tables) > 1:
                bilan['doublons'].append(numero)
            table = tables[:1]
            places[numero] = plan_salle.etat_plan_vip(
                numero, dessin(table), active=True, dans_la_salle=table.floor_id == salle,
                seule=len(tables) == 1)
        archivees = [numero for numero, tables in par_numero.items() if not actives[numero]]
        session = self.env['pos.session'].sudo().search(
            [('config_id', 'in', (caisse | salle.pos_config_ids).ids), ('state', '!=', 'closed')],
            order='id', limit=1)
        a_faire = plan_salle.plan_vip_a_faire(places, archivees, caisse_ouverte=bool(session))
        bilan['doublons'].sort()
        bilan.update(attente=a_faire['attente'], prevues=a_faire['prevues'],
                     client=[n for n in a_faire['client'] if n not in bilan['doublons']])
        if a_faire['attente']:
            bilan['ouverte'] = session
            return bilan    # rien n'est fait ni retenu : la pose suivante le fera
        # Réunions restées sans addition ouverte : séparées d'abord (une
        # table réunie est dessinée contre sa table mère, pas à sa place).
        for numero in a_faire['deplacer']:
            groupe = self._groupe_reuni(actives[numero])
            if len(groupe) > 1 and self._tables_servies(groupe):
                continue    # la caisse les séparera à l'encaissement
            liees = self._separer(actives[numero])
            if liees:
                bilan['separees'].append((numero, liees))
        for numero in a_faire['deplacer']:
            nouvelle = plan_salle.table_du_plan(numero)
            actives[numero].write({champ: nouvelle[champ] for champ in plan_salle.CHAMPS_PLACE})
            bilan['deplacees'].append(numero)
        for numero in a_faire['reactiver']:
            choisie = Tables.browse(plan_salle.table_archivee_a_reprendre(
                [(t.id, numero, dessin(t), t.floor_id == salle) for t in par_numero[numero]]))
            nouvelle = plan_salle.table_du_plan(numero)
            valeurs = dict({champ: nouvelle[champ] for champ in plan_salle.CHAMPS_PLACE},
                           active=True, floor_id=salle.id)
            if 'parent_id' in choisie._fields:
                valeurs['parent_id'] = False
            choisie.write(valeurs)
            bilan['reactivees'].append(numero)
        for numero in a_faire['creer']:
            Tables.create(dict(plan_salle.table_du_plan(numero), table_number=numero,
                               floor_id=salle.id))
            bilan['creees'].append(numero)
        # L'image des noms des blocs : « VIP 1 » monté avec son bloc, sur
        # l'image livrée de 18.0.1.0.5 à 18.0.1.0.8 seulement.
        if 'floor_background_image' in salle._fields:
            image = salle.with_context(bin_size=False).floor_background_image
            if image and plan_salle.fond_paysage_a_remplacer(
                    hashlib.sha256(base64.b64decode(image)).hexdigest()):
                with open(CHEMIN_FOND, 'rb') as fichier:
                    salle.floor_background_image = base64.b64encode(fichier.read())
                bilan['fond'] = 'remplace'
        bilan['finie'] = True
        bilan['recus'].add(cle)
        return bilan

    # ------------------------------------------------------------------
    # La deuxième salle : « À emporter » (18.0.1.0.5)
    # ------------------------------------------------------------------

    def _salle_emporter(self, caisse):
        """La salle « À emporter » posée par le module pour ``caisse``
        (archivée comprise), retrouvée par son identifiant externe
        (``salle_emporter_<caisse>``) : jamais par son nom, que le client peut
        changer. Rien si elle n'a pas encore été posée, ou si le client l'a
        supprimée (Odoo efface alors l'identifiant avec elle)."""
        if not caisse:
            return self.env['restaurant.floor']
        return self._par_identifiant('restaurant.floor', 'salle_emporter_%d' % caisse.id)

    def _poser_salle_emporter(self, caisse, deja, premiere=False):
        """La deuxième salle de la caisse, « À emporter » (demande du client
        du 18/12/2026 : « une deuxième plan avec au moins 30 tables pour les
        emporter », puis 40) : 40 tables, 300 à 339, 1 place chacune, 5
        rangées de 8 (models/plan_salle.py), sur la caisse, après la salle
        « Salle ». (En 18.0.1.0.5 : 30 tables, 300 à 329, 5 rangées de 6 ;
        voir plus bas.)

        La salle : celle du module (``_salle_emporter``) si elle existe ;
        sinon une salle ACTIVE de la caisse que le client a appelée « À
        emporter », si elle n'a aucune table active (elle est reprise telle
        quelle, son nom, sa couleur et sa place parmi les salles avec ; une
        salle « supprimée » dans la caisse est archivée, et n'est jamais
        reprise : elle cacherait les tables à emporter) ; sinon une salle
        créée, rangée après les autres salles de la caisse, sur la caisse et
        sur les autres caisses qui partagent la salle « Salle » (elles
        voyaient les tables 300 à 304). Jamais deux sur la caisse : une salle
        « À emporter » du client qui a des tables actives n'est pas touchée,
        et rien d'autre n'est posé (le bilan dit quoi faire). Une salle de ce
        nom qui n'est pas sur la caisse, ou archivée, n'est pas touchée non
        plus (le bilan la signale à côté de la nouvelle). Si le client
        supprime (ou archive) la salle posée par le module avant qu'elle ait
        tous ses numéros, elle n'est pas recréée : registre
        « salle_emporter_posee:<caisse> », écrit dès qu'elle est posée.

        Puis, numéro par numéro (``plan_salle.emporter_a_faire``) :

        - une table 300 à 304 restée à sa place du bloc « À emporter » de la
          salle « Salle » (18.0.1.0.2 à 18.0.1.0.4 : même place, même
          taille, active, seule de son numéro dans la caisse) est DÉPLACÉE :
          c'est le même enregistrement, seuls sa salle, sa place et sa taille
          changent (ses places assises et sa forme, si le client les a
          changées, ne sont pas touchées) ; ses additions, même ouvertes, et
          ses groupes (« 302B ») restent dessus ;
        - un numéro qu'aucune table de la caisse ne porte (toutes salles,
          tables archivées comprises) est créé à sa place de la salle ;
        - un numéro porté par une table du client (une table 300 à 304
          déplacée ou redimensionnée, une table à lui, archivée, dans une
          autre salle, ou deux tables de ce numéro) : sa table n'est jamais
          touchée et rien n'est créé (jamais deux tables du même numéro) ; le
          numéro attend que le client le libère, ou mette lui-même sa table
          dans la salle « À emporter » : la pose suivante (mise à niveau ou
          menu) le pose alors ;
        - une table 300 à 304 restée à sa place mais réunie à une autre table
          sur la caisse (``parent_id`` d'Odoo 18 : table mère ou fille) n'est
          pas déplacée cette fois : Odoo la dessine d'après sa table mère, et
          la toucher ouvre la mère. Elle attend que les tables soient séparées
          (la caisse le fait d'elle-même quand l'addition est encaissée).

        Le dessin de 18.0.1.0.6 (40 tables en 5 rangées de 8, au lieu de 30 en
        5 rangées de 6) : chaque table 300 à 329 de la salle « À emporter »
        restée à sa place de 18.0.1.0.5 (à ``plan_salle.TOLERANCE_PORTRAIT``
        pixels près, active, seule de son numéro) prend sa nouvelle place et
        sa nouvelle taille (``plan_salle.etat_nouveau_plan``) : même
        enregistrement, ses additions avec ; une table que le client a
        déplacée dans la salle n'est pas touchée (le bilan la nomme). Les
        numéros 330 à 339 suivent la règle ci-dessus (créés s'ils sont
        libres). Rien de tout cela ne retire une table : la pose est faite
        même caisse ouverte (les tablettes voient le nouveau dessin une fois
        la caisse rechargée).

        Registre : « table_emporter:<caisse>:<numéro> » pour chaque numéro
        reçu (créé, déplacé, ou déjà dans la salle) — il n'est plus jamais
        touché, même supprimé ensuite par le client ;
        « salle_emporter:<caisse> » quand les 30 numéros de 18.0.1.0.5 l'ont
        été, « salle_emporter_40:<caisse> » quand les 40 le sont et que le
        nouveau dessin est posé : la salle est alors au client, plus rien n'y
        est posé. Rejouée, la pose ne refait rien.

        L'image de fond de la salle « Salle » portait aussi « À EMPORTER » :
        si elle est encore exactement l'image livrée jusqu'en 18.0.1.0.4,
        elle est remplacée par la nouvelle (data/fond_salle.png, sans ce
        nom) ; une image du client n'est jamais touchée. La salle « À
        emporter » n'a pas d'image.

        ``premiere`` : première pose de la caisse (base neuve) — le bilan ne
        détaille pas. Rend {'recus': clés du registre, 'salle', 'nouvelle',
        'adoptee', 'salle_du_client', 'creees', 'deplacees', 'en_service',
        'groupes', 'gardees', 'occupes': [(numéro, table)], 'jointes', 'fond',
        'finie', 'premiere', 'retiree' (salle du module supprimée par le
        client), 'archivees' et 'ailleurs' (salles du client de ce nom,
        archivées ou hors de la caisse), 'autres_caisses', 'replacees'
        (tables mises à leur place du dessin de 18.0.1.0.6), 'du_client'
        (tables de la salle que le client a déplacées)}."""
        bilan = {'recus': set(), 'salle': self.env['restaurant.floor'], 'nouvelle': False,
                 'adoptee': False, 'salle_du_client': None, 'creees': [], 'deplacees': [],
                 'en_service': [], 'groupes': [], 'gardees': [], 'occupes': [], 'jointes': [],
                 'fond': None, 'finie': False, 'premiere': premiere, 'retiree': False,
                 'archivees': self.env['restaurant.floor'], 'ailleurs': self.env['restaurant.floor'],
                 'autres_caisses': self.env['pos.config'], 'replacees': [], 'du_client': []}
        cle = 'salle_emporter:%d' % caisse.id
        cle_finie = 'salle_emporter_40:%d' % caisse.id
        cle_posee = 'salle_emporter_posee:%d' % caisse.id
        salle = self._salle_emporter(caisse)
        if cle_finie in deja:
            bilan.update(salle=salle, finie=True)
            return bilan    # la salle est au client
        if cle_posee in deja and not (salle and salle.active):
            # Le client a supprimé (ou archivé : « Supprimer » dans la caisse
            # archive la salle et ses tables) la salle posée par le module
            # avant qu'elle ait tous ses numéros (ou avant le dessin de 40
            # tables) : c'est son choix, elle n'est pas recréée, plus rien
            # n'est posé.
            bilan.update(retiree=True, finie=True, recus={cle, cle_finie})
            return bilan
        principale = self._salle_de_la_caisse(caisse)
        bilan['principale'] = principale
        Salles = self.env['restaurant.floor'].with_context(active_test=False)
        Tables = self.env['restaurant.table'].with_context(active_test=False)
        if not salle:
            # Une salle du client du même nom : seulement une salle ACTIVE de
            # la caisse (une salle « supprimée » dans la caisse est archivée :
            # reprise, elle cacherait les tables à emporter). Elle n'est
            # reprise que si elle n'a aucune table active (retirer une table
            # dans la caisse l'archive).
            nom = cle_de(plan_salle.NOM_SALLE_EMPORTER)
            meme_nom = Salles.search([('active', 'in', [True, False])]).filtered(
                lambda s: s != principale and cle_de(s.name or '') == nom)
            de_la_caisse = meme_nom.filtered(lambda s: caisse in s.pos_config_ids)
            homonymes = de_la_caisse.filtered('active')
            if homonymes and self.env['restaurant.table'].search_count(
                    [('floor_id', 'in', homonymes.ids), ('active', '=', True)]):
                bilan['salle_du_client'] = homonymes[:1]
                return bilan
            if homonymes:
                salle = homonymes[:1]
                bilan['adoptee'] = True
            else:
                # Rangée après les autres salles de la caisse ; aussi sur les
                # autres caisses qui partagent la salle « Salle » (les tables
                # 300 à 304 y étaient visibles, elles le restent).
                rangs = caisse.with_context(active_test=False).floor_ids.mapped('sequence')
                caisses = caisse | principale.pos_config_ids
                salle = Salles.create({'name': plan_salle.NOM_SALLE_EMPORTER,
                                       'pos_config_ids': [(4, c.id) for c in caisses],
                                       'sequence': max(rangs or [0]) + 1})
                bilan.update(nouvelle=True, autres_caisses=caisses - caisse,
                             archivees=de_la_caisse - homonymes,
                             ailleurs=(meme_nom - de_la_caisse).filtered(
                                 lambda s: s.active and not self._deja_lie('restaurant.floor', s)))
            self._marquer('restaurant.floor', 'salle_emporter_%d' % caisse.id, salle)
            bilan['recus'].add(cle_posee)
        elif not salle.active:
            # Archivée avant la clé « posée » (ne devrait pas arriver) : même
            # règle, elle est au client.
            bilan.update(salle=salle, retiree=True, finie=True,
                         recus={cle, cle_finie, cle_posee})
            return bilan
        bilan['salle'] = salle

        salles = caisse.with_context(active_test=False).floor_ids | salle | principale
        par_numero = {}
        for table in Tables.search([('floor_id', 'in', salles.ids),
                                    ('table_number', 'in', plan_salle.NUMEROS_EMPORTER)],
                                   order='id'):
            par_numero.setdefault(table.table_number, Tables.browse())
            par_numero[table.table_number] |= table
        recus = {numero for numero in plan_salle.NUMEROS_EMPORTER
                 if 'table_emporter:%d:%d' % (caisse.id, numero) in deja}
        # Tables réunies sur la caisse (Odoo 18 : ``parent_id``) : une table
        # mère ou fille ne change pas de salle seule.
        jointes = set()
        if 'parent_id' in Tables._fields and par_numero:
            candidates = Tables.browse([t.id for tables in par_numero.values() for t in tables])
            jointes = set(candidates.filtered('parent_id').ids)
            jointes |= set(Tables.search([('parent_id', 'in', candidates.ids)]).parent_id.ids)
        etats = {}
        for numero, tables in par_numero.items():
            table = tables[:1]
            ou = ('emporter' if table.floor_id == salle else
                  'principale' if table.floor_id == principale else 'autre')
            etats[numero] = plan_salle.etat_emporter(
                numero, {champ: table[champ] for champ in plan_salle.CHAMPS_DESSIN},
                active=table.active, ou=ou, seule=len(tables) == 1, jointe=table.id in jointes)
        a_faire = plan_salle.emporter_a_faire(etats, recus)

        # Les additions ouvertes des tables qui changent de salle (le bilan
        # les nomme ; elles restent sur leur table).
        a_deplacer = Tables.browse([par_numero[numero].id for numero in a_faire['deplacer']])
        Commandes = self.env['pos.order'].sudo()
        ouvertes = Commandes.search([('state', '=', 'draft'), ('table_id', 'in', a_deplacer.ids)])
        bilan['en_service'] = sorted(set(ouvertes.table_id.mapped('table_number')))
        if 'aite_table_groupe_id' in Commandes._fields and a_deplacer:
            bilan['groupes'] = sorted(
                (commande.floating_order_name or "", commande.aite_table_groupe_id.table_number)
                for commande in Commandes.search([('state', '=', 'draft'),
                                                  ('aite_table_groupe_id', 'in', a_deplacer.ids)]))

        for numero in a_faire['deplacer']:
            dessin = plan_salle.table_emporter(numero)
            par_numero[numero].write(dict({champ: dessin[champ] for champ in plan_salle.CHAMPS_PLACE},
                                          floor_id=salle.id))
            bilan['deplacees'].append(numero)
        for numero in a_faire['creer']:
            Tables.create(dict(plan_salle.table_emporter(numero), table_number=numero,
                               floor_id=salle.id))
            bilan['creees'].append(numero)
        for numero in a_faire['occupes']:
            tables = par_numero[numero]
            table = tables[:1]
            if numero in plan_salle.NUMEROS_EMPORTER_0104 and len(tables) == 1 and table.active \
                    and table.floor_id == principale:
                bilan['gardees'].append(numero)     # une table 300 à 304 que le client a bougée
            else:
                bilan['occupes'].append((numero, tables))
        bilan['jointes'] = a_faire['jointes']
        bilan['recus'] |= {'table_emporter:%d:%d' % (caisse.id, numero)
                           for numero in a_faire['creer'] + a_faire['deplacer'] + a_faire['faites']}
        # Le dessin de 18.0.1.0.6 : les tables restées à leur place de
        # 18.0.1.0.5 dans la salle prennent leur nouvelle place.
        poses = set(a_faire['creer']) | set(a_faire['deplacer'])
        for numero, tables in sorted(par_numero.items()):
            table = tables[:1]
            if numero in poses or table.floor_id != salle or not table.active:
                continue
            etat = plan_salle.etat_nouveau_plan(
                numero, {champ: table[champ] for champ in plan_salle.CHAMPS_DESSIN},
                active=True, seule=len(tables) == 1, salle='emporter')
            if etat == 'a_deplacer':
                nouvelle = plan_salle.table_emporter(numero)
                table.write({champ: nouvelle[champ] for champ in plan_salle.CHAMPS_PLACE})
                bilan['replacees'].append(numero)
            elif etat == 'client' and len(tables) == 1:
                bilan['du_client'].append(numero)
        bilan['finie'] = a_faire['finie']
        if all(numero in recus or numero in a_faire['creer'] + a_faire['deplacer']
               + a_faire['faites'] for numero in plan_salle.NUMEROS_EMPORTER_0105):
            bilan['recus'].add(cle)
        if a_faire['finie']:
            bilan['recus'].add(cle_finie)

        # L'image des noms des blocs de la salle « Salle » : sans « À EMPORTER »,
        # seulement si c'est encore exactement l'image livrée jusqu'en 18.0.1.0.4.
        if principale and 'floor_background_image' in principale._fields:
            image = principale.with_context(bin_size=False).floor_background_image
            if image and hashlib.sha256(base64.b64decode(image)).hexdigest() \
                    in plan_salle.EMPREINTES_FONDS_0104:
                with open(CHEMIN_FOND, 'rb') as fichier:
                    principale.floor_background_image = base64.b64encode(fichier.read())
                bilan['fond'] = 'remplace'
        return bilan

    def _poser_personnes_emporter(self, caisse, deja):
        """« Demander le nombre de personnes » (aite_pos_restaurant
        18.0.1.0.22) décoché UNE fois sur la salle « À emporter » du module
        (demande du client du 19/12/2026 : « Les tables à emporter
        doivent-elles demander le nombre de personnes ? Non c'est pas
        nécessaire. ») : à l'installation, et à la mise à niveau d'une base
        qui ne l'a jamais reçu (clé ``reglage:personnes_emporter:<caisse>``
        du registre). Recochée ensuite par le client, la case le reste : son
        choix est gardé, et le bilan le dit une fois (seconde clé
        ``reglage:personnes_emporter_client:<caisse>`` ;
        ``plan_salle.personnes_emporter``).
        La salle « Salle » n'est pas touchée : elle demande toujours.

        Sans salle « À emporter » du module (le client a gardé sa propre
        salle de ce nom, ou a supprimé celle du module), rien n'est fait et
        la clé n'est pas écrite : une pose suivante le fera si la salle du
        module arrive. Le réglage n'attend pas la caisse fermée : il ne
        change que ce que la caisse demande à l'ouverture d'une table, et
        les postes le voient à leur prochain chargement (une table déjà
        ouverte garde son nombre de personnes).

        Rend {'recus': clés du registre, 'etat': None (rien à faire),
        'decocher' (décochée par cette pose), 'decochee' (déjà décochée),
        'client' (recochée par le client, gardée, à dire) ou 'client_dit'
        (gardée, déjà dit), 'salle'}."""
        bilan = {'recus': set(), 'etat': None, 'salle': None}
        salle = self._salle_emporter(caisse)
        if not salle or not salle.active:
            return bilan
        cle = 'reglage:personnes_emporter:%d' % caisse.id
        cle_choix = 'reglage:personnes_emporter_client:%d' % caisse.id
        etat = plan_salle.personnes_emporter(cle in deja, salle.aite_demander_personnes,
                                             choix_dit=cle_choix in deja)
        if etat == 'decocher':
            salle.aite_demander_personnes = False
        recus = {cle}
        if etat == 'client':
            # Le choix du client gardé n'est dit qu'une fois.
            recus.add(cle_choix)
        bilan.update(recus=recus, etat=etat, salle=salle)
        return bilan

    # ------------------------------------------------------------------
    # Les modes de paiement (18.0.1.0.6)
    # ------------------------------------------------------------------

    def _noms_du_mode(self, mode):
        """Les noms d'un mode de paiement dans chaque langue de la base (le
        nom est traduisible : « Cash » / « Espèces »)."""
        langues = {code for code, _nom in self.env['res.lang'].get_installed()} | {'en_US'}
        return {mode.with_context(lang=langue).name for langue in langues}

    def _nom_affiche(self, enregistrement):
        """Le nom d'un mode ou d'un journal pour le bilan, en français si la
        base a le français (« Espèces » plutôt que « Cash »)."""
        if 'fr_FR' in dict(self.env['res.lang'].get_installed()):
            return enregistrement.with_context(lang='fr_FR').name
        return enregistrement.name

    def _cle_du_mode(self, mode):
        return plan_paiement.cle_du_mode(self._noms_du_mode(mode), especes=mode.is_cash_count)

    @staticmethod
    def _devise_du_journal_ok(journal, company):
        return not journal.currency_id or journal.currency_id == company.currency_id

    def _est_l_ardoise(self, mode):
        """Le mode « Ardoise client » (payer plus tard), réservé au manager."""
        return bool(getattr(mode, 'is_aite_credit', False) or mode.split_transactions)

    def _raison_non_reprise(self, mode, company, exclus):
        """Pourquoi un mode du client, reconnu par son nom, ne peut pas être
        repris tel quel pour Orange Money ou Banque ; '' s'il le peut (saisi
        à la main : actif, de la société, sur un journal de banque actif dans
        la devise de la société, sans terminal, ni QR code, ni compte client,
        et pas sur le journal d'un autre des quatre modes). ``exclus`` :
        {journal: nom du mode de la caisse qui l'a déjà}."""
        # Le bilan nomme déjà le journal du mode : la raison ne le répète pas.
        journal = mode.journal_id
        if mode.is_cash_count or journal.type == 'cash':
            return _("c'est un mode d'espèces, compté au tiroir à la fermeture")
        if mode.split_transactions:
            return _("c'est un mode de compte client (payer plus tard)")
        if mode.use_payment_terminal:
            return _("il est relié à un terminal de paiement")
        if (getattr(mode, 'payment_method_type', 'none') or 'none') != 'none':
            return _("il est relié à un QR code de paiement")
        if not journal or mode.type != 'bank':
            return _("il n'est pas sur un journal de banque")
        if not (mode.active and mode.company_id == company):
            return _("il n'est pas actif dans la société")
        if not journal.active:
            return _("son journal est archivé")
        if not self._devise_du_journal_ok(journal, company):
            return _("son journal est dans une autre devise")
        if journal in exclus:
            return _("son journal est déjà celui de %s sur la caisse", exclus[journal])
        return ""

    def _journal_du_mode(self, company, cle, exclus):
        """Le journal de banque d'un mode créé par le module. Rend ``(journal,
        'plan' | 'repris' | 'cree')``. Jamais un journal d'espèces (un journal
        de banque ne porte pas de mode d'espèces), jamais le journal d'un
        autre des quatre modes de la caisse (``exclus`` : {journal: nom du
        mode}), jamais un journal archivé ou dans une autre devise ; aucun
        journal existant n'est modifié.

        - « Banque » : le journal de banque de la société créé avec son plan
          comptable (identifiant ``account.<société>_bank``, « Bank » /
          « Banque ») — là où Odoo poserait son mode « Carte »
          (``pos.config._create_journal_and_payment_methods`` le prend sur le
          premier journal de banque de la société) : les paiements « Banque »
          arrivent sur le compte d'attente des encaissements de ce journal et
          se rapprochent des relevés du compte bancaire. Sinon, un journal de
          banque « Banque », repris s'il existe, créé s'il manque ;
        - « Orange Money » : un journal de banque « Orange Money », repris s'il
          existe, créé s'il manque (comme « Mobile Money » dans
          aite_pos_restaurant : Odoo crée son compte de trésorerie).

        Un journal créé ne porte jamais le nom d'un journal existant de la
        société (un journal d'espèces « Orange Money » du client, par
        exemple) : il devient alors « Orange Money (2) »."""
        Journaux = self.env['account.journal']
        if cle == 'banque':
            du_plan = self.env.ref('account.%d_bank' % company.id, raise_if_not_found=False)
            if du_plan and du_plan._name == 'account.journal' and du_plan.active \
                    and du_plan.type == 'bank' and du_plan.company_id == company \
                    and self._devise_du_journal_ok(du_plan, company) and du_plan not in exclus:
                return du_plan, 'plan'
        nom = plan_paiement.nom_normalise(plan_paiement.NOM_JOURNAL[cle])
        for journal in Journaux.search([('company_id', '=', company.id), ('type', '=', 'bank')],
                                       order='id'):
            # Le nom dans chaque langue de la base (« Bank » / « Banque »).
            if nom in {plan_paiement.nom_normalise(n) for n in self._noms_du_mode(journal)} \
                    and self._devise_du_journal_ok(journal, company) and journal not in exclus:
                return journal, 'repris'
        pris = set()
        for journal in Journaux.with_context(active_test=False).search(
                [('company_id', '=', company.id)]):
            pris |= self._noms_du_mode(journal)
        return Journaux.create({'name': plan_paiement.nom_libre(plan_paiement.NOM_JOURNAL[cle],
                                                                pris), 'type': 'bank',
                                'company_id': company.id}), 'cree'

    def _poser_modes_paiement(self, caisse, deja, premiere=False):
        """Les quatre modes de paiement du client sur ``caisse`` (réponse du
        client du 18/12/2026 à Q56 : « Orange money / Mobile money / Banque /
        Espèce »), UNE fois, dans l'ordre du client à l'écran de paiement :
        Orange Money, Mobile Money, Banque, Espèces (models/plan_paiement.py).
        Tous saisis à la main, sans liaison avec l'opérateur ni terminal.

        - « Espèces » et « Mobile Money », posés avec la caisse par
          aite_pos_restaurant, sont gardés : mêmes enregistrements, mêmes
          journaux, les ventes passées ne changent pas. Absents de la caisse
          (le client les a retirés), ils ne sont pas remis ;
        - « Orange Money » et « Banque » sont ajoutés : un mode de la
          caisse ou de la société que le client a créé sous ce nom (casse,
          accents, « OM », « Banque Atlantique »…) est repris tel quel, jamais
          renommé ; un mode de ce nom qui ne peut pas servir
          (``_raison_non_reprise``) reste tel quel et le bilan dit pourquoi ;
          sinon le mode est créé, sur son journal (``_journal_du_mode``) ;
        - « Ardoise client » (aite_house_restaurant) est ajoutée d'abord si la
          société a ce mode et que la caisse ne l'a pas encore : elle est
          ainsi rangée après les quatre. Une ardoise arrivée sur la caisse
          après la pose (le mode d'ardoise d'une société créée après
          l'installation naît à la mise à niveau suivante) est rangée après
          les autres modes, une fois (« ardoise_rangee:<caisse> ») ;
        - rien n'est retiré de la caisse : les autres modes (l'ardoise, un
          mode du client) restent, rangés après les quatre ; seuls les rangs
          (``sequence``) changent, une fois, si l'ordre n'est pas le bon. Le
          rang d'un mode vaut pour toutes les caisses qui l'ont : le bilan
          nomme les autres caisses concernées.

        Caisse ouverte : Odoo refuse de changer les modes de paiement d'une
        caisse dont la session est ouverte (``pos.config`` :
        ``payment_method_ids`` est un champ interdit en session ouverte) ;
        s'il y a un mode à ajouter, RIEN n'est fait (ni mode, ni journal, ni
        rang) et rien n'est retenu : le bilan dit de fermer la caisse puis de
        relancer « Poser la carte Le Messager » ; la pose suivante le fait.

        Registre : « mode_paiement:<caisse>:<clé>:<id du mode> » pour chaque
        mode sur la caisse à la fin de la pose, « modes_paiement:<caisse> »
        quand elle est faite. Ensuite les modes sont au client : plus rien
        n'est ajouté ni rangé ; un mode posé que le client a retiré de la
        caisse (reconnu par son id : un mode renommé n'est pas « retiré »)
        n'est pas remis (le bilan le dit). Un échec n'annule pas la carte :
        rien n'est retenu, le bilan le dit, la pose suivante recommence.

        Rend {'recus', 'premiere', 'finie', 'ouverte' (session), 'a_ajouter',
        'ajoutes': [(clé, mode, 'cree' | 'repris', journal, 'plan' | 'repris' |
        'cree' | None)], 'gardes', 'absents', 'retires', 'non_repris': [(clé,
        mode du client, raison)], 'autres': [(mode du client sur la caisse,
        clé du mode créé sur le même journal ou None)], 'autres_caisses':
        [(caisse, noms des modes partagés)], 'ordre': [(nom à l'écran, clé ou
        None, ardoise)], 'reordonne', 'erreur'}."""
        bilan = {'recus': set(), 'premiere': premiere, 'finie': False, 'ouverte': None,
                 'a_ajouter': [], 'ajoutes': [], 'gardes': [], 'absents': [], 'retires': [],
                 'non_repris': [], 'autres': [], 'autres_caisses': [], 'ordre': [],
                 'reordonne': False, 'erreur': None, 'caisse': caisse}
        company = caisse.company_id
        cle_finie = 'modes_paiement:%d' % caisse.id
        prefixe = 'mode_paiement:%d:' % caisse.id
        posees = {}
        for element in deja:
            if element.startswith(prefixe):
                cle, _deux_points, ident = element[len(prefixe):].partition(':')
                if cle in plan_paiement.ORDRE:
                    posees[cle] = int(ident) if ident.isdigit() else None

        def reconnus():
            par_cle = {}
            for mode in caisse.payment_method_ids.sorted(lambda m: (m.sequence or 0, m.id)):
                cle = self._cle_du_mode(mode)
                if cle:
                    par_cle.setdefault(cle, []).append(mode.id)
            return par_cle

        sur_la_caisse = reconnus()
        cle_ardoise = 'ardoise_rangee:%d' % caisse.id
        if cle_finie in deja:
            # Les modes sont au client : rien n'est ajouté ni rangé. Retiré :
            # le mode posé n'est plus sur la caisse (par son id).
            presents = set(caisse.payment_method_ids.ids)
            bilan.update(finie=True, retires=[
                cle for cle in plan_paiement.ORDRE if cle in posees
                and (posees[cle] not in presents if posees[cle] else cle not in sur_la_caisse)])
            # Seule exception, une fois : « Ardoise client » arrivée sur la
            # caisse après la pose (société créée après l'installation : son
            # mode d'ardoise naît à la mise à niveau suivante,
            # aite_house_restaurant), sans rang, passerait devant les quatre
            # pour le manager ; elle est rangée après les autres modes.
            if cle_ardoise not in deja:
                modes = caisse.payment_method_ids
                ardoise = modes.filtered(self._est_l_ardoise)[:1]
                if ardoise:
                    if not ardoise.sequence and any(m.sequence for m in modes - ardoise):
                        ardoise.sequence = max(modes.mapped('sequence')) + 1
                        bilan['ardoise_rangee'] = ardoise
                    bilan['recus'] = {cle_ardoise}
            return bilan
        Methodes = self.env['pos.payment.method'].with_context(active_test=True)

        def journaux_des_autres(cle, ajoutes=()):
            """{journal: nom} des autres modes (non espèces) reconnus sur la
            caisse ou ajoutés par cette pose : jamais partagés avec ``cle``."""
            exclus = {}
            for autre, ids in sur_la_caisse.items():
                if autre != cle and autre != 'especes':
                    mode = Methodes.browse(ids[0])
                    exclus.setdefault(mode.journal_id, self._nom_affiche(mode))
            for autre, mode in ajoutes:
                if autre != cle:
                    exclus.setdefault(mode.journal_id, plan_paiement.NOMS[autre])
            return exclus

        # Les modes de la société hors de la caisse, reconnus par leur NOM
        # (un mode d'espèces nommé « Orange Money » compte ici : il ne peut
        # pas servir, le bilan le dit).
        candidats = {}
        for mode in Methodes.search([('company_id', '=', company.id),
                                     ('id', 'not in', caisse.payment_method_ids.ids)], order='id'):
            cle = plan_paiement.cle_du_mode(self._noms_du_mode(mode))
            if cle in plan_paiement.NOUVEAUX:
                candidats.setdefault(cle, []).append(mode)
        de_la_societe, refuses, choisis = {}, {}, []
        for cle in plan_paiement.NOUVEAUX:
            if sur_la_caisse.get(cle):
                continue
            for mode in candidats.get(cle, []):
                raison = self._raison_non_reprise(mode, company, journaux_des_autres(cle, choisis))
                if raison:
                    refuses.setdefault(cle, []).append((mode, raison))
                elif cle not in de_la_societe:
                    de_la_societe[cle] = mode.id
                    choisis.append((cle, mode))
        decisions = plan_paiement.modes_a_faire(sur_la_caisse, set(posees), de_la_societe)
        bilan['a_ajouter'] = [cle for cle in plan_paiement.ORDRE
                              if decisions[cle][0] in ('creer', 'reprendre')]
        bilan['gardes'] = [(cle, Methodes.browse(decisions[cle][1])) for cle in plan_paiement.ORDRE
                           if decisions[cle][0] == 'garder']
        bilan['absents'] = [cle for cle in plan_paiement.ORDRE
                            if decisions[cle][0] in ('absent', 'retire')]
        session = self.env['pos.session'].search(
            [('config_id', '=', caisse.id), ('state', '!=', 'closed')], order='id', limit=1)
        if session and bilan['a_ajouter']:
            bilan['ouverte'] = session
            return bilan    # rien n'est fait ni retenu : la pose suivante le fera
        try:
            with self.env.cr.savepoint():
                if not session and hasattr(self.env['pos.config'],
                                           '_aite_restaurant_ajouter_ardoise'):
                    # Le mode d'ardoise de la société, s'il existe et manque
                    # à la caisse, est ajouté avant de ranger les boutons
                    # (comme au premier chargement du plan comptable : sans
                    # créer de mode, aite_house_restaurant).
                    self.env['pos.config']._aite_restaurant_ajouter_ardoise(company, creer=False)
                a_lier, ajoutes = Methodes.browse(), []
                for cle in bilan['a_ajouter']:
                    decision, ident = decisions[cle]
                    if decision == 'reprendre':
                        mode = Methodes.browse(ident)
                        bilan['ajoutes'].append((cle, mode, 'repris', mode.journal_id, None))
                    else:
                        journal, etat = self._journal_du_mode(
                            company, cle, journaux_des_autres(cle, ajoutes))
                        mode = Methodes.create({'name': plan_paiement.NOMS[cle],
                                                'journal_id': journal.id,
                                                'company_id': company.id})
                        bilan['ajoutes'].append((cle, mode, 'cree', journal, etat))
                        bilan['non_repris'] += [(cle, du_client, raison)
                                                for du_client, raison in refuses.get(cle, [])]
                    ajoutes.append((cle, mode))
                    a_lier |= mode
                if a_lier:
                    caisse.write({'payment_method_ids': [(4, mode.id) for mode in a_lier]})
                # L'ordre du client à l'écran de paiement (rang des modes).
                modes = caisse.payment_method_ids
                cle_de_mode = {ident: cle for cle, ids in reconnus().items() for ident in ids}
                rangs = plan_paiement.ordre_des_modes(
                    [(mode.id, mode.sequence, cle_de_mode.get(mode.id)) for mode in modes])
                for rang in sorted(set(rangs.values())):
                    modes.filtered(lambda m, r=rang: rangs.get(m.id) == r).write({'sequence': rang})
                bilan['reordonne'] = bool(rangs)
                if rangs:
                    # Le rang est un champ du mode : il vaut pour toutes les
                    # caisses qui ont ce mode.
                    for autre in self.env['pos.config'].with_context(active_test=False).search(
                            [('id', '!=', caisse.id), ('payment_method_ids', 'in', list(rangs))],
                            order='id'):
                        partages = autre.payment_method_ids.filtered(lambda m: m.id in rangs)
                        bilan['autres_caisses'].append(
                            (autre, [self._nom_affiche(m) for m in partages]))
        except Exception as erreur:  # noqa: BLE001 — la carte ne doit pas être annulée
            _logger.exception("Carte Le Messager — modes de paiement")
            bilan.update(erreur=erreur, ajoutes=[], non_repris=[], autres_caisses=[],
                         reordonne=False)
            return bilan
        sur_la_caisse = reconnus()
        cle_de_mode = {ids[0]: cle for cle, ids in sur_la_caisse.items()
                       if cle in plan_paiement.ORDRE}
        journaux_crees = {journal: cle for cle, _mode, _comment, journal, _etat in bilan['ajoutes']}
        bilan['ordre'] = self._ordre_ecran(caisse)
        for mode in caisse.payment_method_ids:
            if not self._cle_du_mode(mode) and not self._est_l_ardoise(mode):
                bilan['autres'].append((mode, journaux_crees.get(mode.journal_id)))
        bilan['autres'].sort(key=lambda autre: (autre[0].sequence or 0, autre[0].id))
        bilan['recus'] = {cle_finie} | {'%s%s:%d' % (prefixe, cle, ident)
                                        for ident, cle in cle_de_mode.items()}
        if caisse.payment_method_ids.filtered(self._est_l_ardoise):
            bilan['recus'].add(cle_ardoise)     # rangée avec les autres modes
        bilan['finie'] = True
        return bilan

    def _ordre_ecran(self, caisse):
        """Les modes de la caisse dans l'ordre des boutons de l'écran de
        paiement : [(nom, clé ou None, ardoise)]."""
        return [(self._nom_affiche(mode), self._cle_du_mode(mode), self._est_l_ardoise(mode))
                for mode in caisse.payment_method_ids.sorted(lambda m: (m.sequence or 0, m.id))]

    def _marquer_a_compter(self, mode):
        """« À compter à part à la fermeture » sur le mode Emporté
        (aite_pos_restaurant 18.0.1.0.26) : le rapport avant fermeture le
        range sous « À compter à part ». Posé avec le mode (une fois) ; une
        base déjà posée le reçoit par la migration 18.0.1.0.11. Un échec ne
        change rien d'autre."""
        if 'aite_a_compter' not in mode._fields or mode.aite_a_compter:
            return
        try:
            with self.env.cr.savepoint():
                mode.sudo().write({'aite_a_compter': True})
        except Exception:  # noqa: BLE001 — la carte ne doit pas être annulée
            _logger.exception("Carte Le Messager — Emporté « à compter à part »")

    def _poser_mode_emporte(self, caisse, deja, modes):
        """Le mode de paiement « Emporté » sur ``caisse`` (demande du client
        du 19/12/2026) : l'argent des ventes à emporter, reçu comme les
        autres mais COMPTÉ À PART (ces ventes se voient séparées au contrôle
        de fermeture et dans les rapports), visible par tous (pas réservé au
        manager), JUSTE APRÈS Espèces à l'écran de paiement
        (``plan_paiement.rangs_avec_emporte`` : l'ordre des autres modes ne
        change pas). Saisi à la main, sans terminal.

        Sur un journal de BANQUE « Emporté » (repris s'il existe et qu'aucun
        autre mode de la caisse ne l'a, créé sinon, jamais du nom d'un de vos
        journaux : ``_journal_du_mode``). Pas un second mode d'espèces : Odoo
        18 l'accepte sur une caisse, avec son journal d'espèces, mais ne
        compte à la fermeture que le premier mode d'espèces de la caisse
        (« Only one cash register is supported by point_of_sale ») : le
        second n'y a ni champ de comptage ni écart. Un mode de banque, lui, a
        sa ligne, son champ de comptage (prérempli) et son écart au contrôle
        de fermeture. Conséquence : l'argent d'Emporté n'entre pas dans le
        comptage des espèces ; il se compte à part.

        Mêmes règles que les quatre modes (``_poser_modes_paiement``) :

        - posé UNE fois (registre « mode_emporte:<caisse> » et
          « mode_paiement:<caisse>:emporte:<id> ») ; ensuite il est au
          client : retiré de la caisse, il n'est pas remis (le bilan le
          dit) ; déplacé, renommé, il est laissé tel quel ;
        - un mode « Emporté » (« À emporter », « Take away »…) déjà sur la
          caisse est gardé tel quel, à sa place ; hors de la caisse, il est
          repris s'il peut servir (``_raison_non_reprise``), sinon il reste
          tel quel et un mode est créé à côté (le bilan le dit) ;
        - caisse ouverte (ou les quatre modes pas encore posés) : rien n'est
          fait ni retenu, le bilan le dit, la pose suivante le fait ;
        - un échec n'annule pas la carte : rien n'est retenu.

        Rend {'recus', 'etat' (None : rien à dire ; 'attente', 'ajoute',
        'garde', 'retire', 'erreur'), 'mode', 'comment' ('cree' | 'repris'),
        'journal', 'etat_journal', 'session', 'non_repris': [(mode du client,
        raison)], 'autres_caisses', 'reordonne', 'erreur'}."""
        cle = plan_paiement.EMPORTE
        res = {'recus': set(), 'etat': None, 'mode': None, 'comment': None, 'journal': None,
               'etat_journal': None, 'session': None, 'non_repris': [], 'autres_caisses': [],
               'reordonne': False, 'erreur': None, 'especes': False}
        company = caisse.company_id
        cle_finie = 'mode_emporte:%d' % caisse.id
        prefixe = 'mode_paiement:%d:%s:' % (caisse.id, cle)
        if cle_finie in deja:
            # Au client : retiré de la caisse (par son id), il n'est pas remis.
            poses = {int(e[len(prefixe):]) for e in deja
                     if e.startswith(prefixe) and e[len(prefixe):].isdigit()}
            if poses and not poses & set(caisse.payment_method_ids.ids):
                res['etat'] = 'retire'
            return res
        if modes.get('erreur') or not modes.get('finie'):
            # Les quatre attendent la caisse fermée (ou ont échoué) : Emporté,
            # rangé après Espèces, attend avec eux.
            res.update(etat='attente', session=modes.get('ouverte'))
            return res
        Methodes = self.env['pos.payment.method'].with_context(active_test=True)
        # Reconnu par son nom, même sur un journal d'espèces (créé à la main
        # par le client, comme le disait la fiche de réglages du 19/12/2026) :
        # jamais un second bouton « Emporté ».
        deja_la = caisse.payment_method_ids.filtered(lambda m: self._cle_du_mode(m) == cle)
        if deja_la:
            mode = deja_la.sorted(lambda m: (m.sequence or 0, m.id))[:1]
            # Compté à part au rapport avant fermeture (aite_pos_restaurant
            # 18.0.1.0.26), posé avec le mode, une fois.
            self._marquer_a_compter(mode)
            res.update(etat='garde', mode=mode, journal=mode.journal_id,
                       especes=bool(mode.is_cash_count or mode.journal_id.type == 'cash'),
                       recus={cle_finie, '%s%d' % (prefixe, mode.id)})
            # Juste après Espèces (Odoo le met en tête quand on l'ajoute à la
            # main) : seul Emporté change de place, une fois. Le rang d'un
            # mode s'écrit même caisse ouverte (Odoo ne refuse que les autres
            # champs).
            try:
                with self.env.cr.savepoint():
                    tous = caisse.payment_method_ids
                    rangs = plan_paiement.rangs_avec_emporte(
                        [(m.id, m.sequence, cle if m == mode else self._cle_du_mode(m))
                         for m in tous], mode.id)
                    for rang in sorted(set(rangs.values())):
                        tous.filtered(lambda m, r=rang: rangs.get(m.id) == r).write(
                            {'sequence': rang})
                    res['reordonne'] = bool(rangs)
            except Exception:  # noqa: BLE001 — l'ordre n'annule pas la reprise
                _logger.exception("Carte Le Messager — rang du mode Emporté du client")
            res['ordre'] = self._ordre_ecran(caisse)
            return res
        # Jamais le journal d'un autre mode de la caisse.
        exclus = {}
        for mode in caisse.payment_method_ids.sorted(lambda m: (m.sequence or 0, m.id)):
            if mode.journal_id:
                exclus.setdefault(mode.journal_id, self._nom_affiche(mode))
        choisi = Methodes.browse()
        for mode in Methodes.search([('company_id', '=', company.id),
                                     ('id', 'not in', caisse.payment_method_ids.ids)], order='id'):
            if plan_paiement.cle_du_mode(self._noms_du_mode(mode)) != cle:
                continue
            raison = self._raison_non_reprise(mode, company, exclus)
            if raison:
                res['non_repris'].append((mode, raison))
            elif not choisi:
                choisi = mode
        session = self.env['pos.session'].search(
            [('config_id', '=', caisse.id), ('state', '!=', 'closed')], order='id', limit=1)
        if session:
            res.update(etat='attente', session=session, non_repris=[])
            return res    # rien n'est fait ni retenu : la pose suivante le fera
        try:
            with self.env.cr.savepoint():
                if choisi:
                    mode, comment, journal, etat_journal = choisi, 'repris', choisi.journal_id, None
                    res['non_repris'] = []
                else:
                    journal, etat_journal = self._journal_du_mode(company, cle, exclus)
                    mode = Methodes.create({'name': plan_paiement.NOMS_ECRAN[cle],
                                            'journal_id': journal.id, 'company_id': company.id})
                    comment = 'cree'
                caisse.write({'payment_method_ids': [(4, mode.id)]})
                tous = caisse.payment_method_ids
                rangs = plan_paiement.rangs_avec_emporte(
                    [(m.id, m.sequence, cle if m == mode else self._cle_du_mode(m)) for m in tous],
                    mode.id)
                for rang in sorted(set(rangs.values())):
                    tous.filtered(lambda m, r=rang: rangs.get(m.id) == r).write({'sequence': rang})
                partages = [ident for ident in rangs if ident != mode.id]
                if partages:
                    # Le rang est un champ du mode : il vaut pour toutes les
                    # caisses qui ont ce mode.
                    for autre in self.env['pos.config'].with_context(active_test=False).search(
                            [('id', '!=', caisse.id), ('payment_method_ids', 'in', partages)],
                            order='id'):
                        res['autres_caisses'].append((autre, [
                            self._nom_affiche(m) for m in autre.payment_method_ids
                            if m.id in partages]))
        except Exception as erreur:  # noqa: BLE001 — la carte ne doit pas être annulée
            _logger.exception("Carte Le Messager — mode de paiement Emporté")
            res.update(etat='erreur', erreur=erreur, non_repris=[], autres_caisses=[])
            return res
        self._marquer_a_compter(mode)
        res.update(etat='ajoute', mode=mode, comment=comment, journal=journal,
                   etat_journal=etat_journal, reordonne=bool(rangs),
                   recus={cle_finie, '%s%d' % (prefixe, mode.id)})
        return res

    # ------------------------------------------------------------------
    # Le dessin portrait des deux salles (tablette tenue en portrait)
    # ------------------------------------------------------------------

    def _poser_portrait(self, caisse, deja, attente_numero=(), attente_emporter=(),
                        attente_plan=False):
        """Le dessin portrait des salles « Salle » et « À emporter » de la
        caisse (demande du client du 18/12/2026 : les serveurs tiennent la
        tablette en portrait ; plan dans models/plan_salle.py, affiché par
        aite_pos_restaurant quand la place du plan est plus haute que large).

        Rejoué à chaque pose (installation, mise à niveau, menu « Poser la
        carte Le Messager ») ; n'écrit que les champs du dessin portrait
        (``aite_portrait_*``), jamais la place, la taille, le numéro, la
        forme ou les places assises d'une table :

        - chaque table ACTIVE de la salle restée à sa place paysage du module
          (même place, même taille, à ``plan_salle.TOLERANCE_PORTRAIT``
          pixels près ; ``plan_salle.etat_portrait``) reçoit sa place
          portrait du dessin du moment, avec sa place paysage pour référence,
          si elle n'en a pas, si la sienne ne vaut plus rien (référence
          périmée) ou si c'est celle d'un dessin portrait livré avant ; une
          table qui a déjà sa place portrait n'est pas réécrite ; une table
          à qui quelqu'un a donné une AUTRE place portrait (fiche de la
          table, mode développeur) n'est jamais touchée ;
        - une table déplacée, redimensionnée ou ajoutée par le client n'est
          jamais touchée ; tant qu'elle n'a pas de place portrait valable, sa
          salle s'affiche en paysage sur une tablette tenue en portrait (le
          bilan la nomme, la caisse aussi, sous le plan) ;
        - le cadre du dessin portrait et, sur la salle « Salle », l'image des
          noms des blocs en portrait (data/fond_salle_portrait.png) sont
          posés une fois par salle (registre « salle_portrait:<salle> ») et
          remplacés quand ce sont ceux d'un dessin livré avant
          (``plan_salle.cadre_portrait_a_poser``, ``fond_portrait_a_poser``) ;
          retirés ou changés par le client, ils ne sont plus touchés.
          L'image portrait n'est posée que si la salle a encore une image
          paysage du module : sur une image du client, les noms du module
          seraient faux.

        ``attente_numero`` : les numéros des tables de la salle « Salle » qui
        attendent leur nouveau numéro (renumérotation sans 13 bloquée) ;
        ``attente_emporter`` : ceux des tables 300 à 304 qui attendent de
        passer dans la salle « À emporter » (réunies à une autre table) :
        elles n'ont pas encore de place portrait, le bilan le dit à part.
        ``attente_plan`` : le nouveau dessin de la salle « Salle »
        (``_poser_nouveau_plan``) attend (caisse ouverte, ou table à retirer
        encore servie) : ses tables sont à leur place de 18.0.1.0.5, rien
        n'est posé sur le dessin portrait de cette salle cette fois (une
        place portrait déjà posée pour le dessin d'avant reste valable) ;
        il l'est avec le nouveau dessin.

        Rend {'recus': clés du registre, 'salles': [{'salle', 'nom',
        'posees', 'faites', 'autres', 'sans_portrait', 'attente_numero',
        'attente_emporter', 'cadre', 'fond', 'attente_plan'}]} (``sans_portrait`` : numéros des
        tables actives de la salle qui n'ont pas de place portrait valable
        après la pose, hors tables en attente)."""
        bilan = {'recus': set(), 'salles': []}
        Tables = self.env['restaurant.table']
        if 'aite_portrait_x' not in Tables._fields:
            return bilan

        def empreinte(image):
            return hashlib.sha256(base64.b64decode(image)).hexdigest() if image else None

        for cle_salle, salle in (('principale', self._salle_de_la_caisse(caisse)),
                                 ('emporter', self._salle_emporter(caisse))):
            if not salle or not salle.active or len(salle) != 1:
                continue
            resultat = {'salle': salle, 'nom': salle.name, 'posees': [], 'faites': [],
                        'autres': [], 'sans_portrait': [], 'attente_numero': [],
                        'attente_emporter': [], 'cadre': False, 'fond': None,
                        'attente_plan': False}
            if cle_salle == 'principale' and attente_plan:
                resultat['attente_plan'] = True
                bilan['salles'].append(resultat)
                continue
            cle = 'salle_portrait:%d' % salle.id
            deja_recu = cle in deja
            if plan_salle.cadre_portrait_a_poser(
                    (salle.aite_portrait_largeur, salle.aite_portrait_hauteur), deja_recu):
                salle.write({'aite_portrait_largeur': plan_salle.CADRE_PORTRAIT[0],
                             'aite_portrait_hauteur': plan_salle.CADRE_PORTRAIT[1]})
                resultat['cadre'] = True
            if cle_salle == 'principale' and 'floor_background_image' in salle._fields:
                lue = salle.with_context(bin_size=False)
                resultat['fond'] = plan_salle.fond_portrait_a_poser(
                    empreinte(lue.aite_portrait_fond), empreinte(lue.floor_background_image),
                    deja_recu)
                if resultat['fond'] in ('poser', 'remplacer'):
                    with open(CHEMIN_FOND_PORTRAIT, 'rb') as fichier:
                        salle.aite_portrait_fond = base64.b64encode(fichier.read())
            bilan['recus'].add(cle)
            par_numero = {}
            for table in Tables.search([('floor_id', '=', salle.id), ('active', '=', True)],
                                       order='id'):
                par_numero.setdefault(table.table_number, Tables.browse())
                par_numero[table.table_number] |= table
            for numero, tables in sorted(par_numero.items()):
                if len(tables) != 1:
                    continue    # deux tables du même numéro : au client
                table = tables
                etat = plan_salle.etat_portrait(
                    numero, {champ: table[champ] for champ in plan_salle.CHAMPS_DESSIN},
                    (table.aite_portrait_x, table.aite_portrait_y,
                     table.aite_portrait_largeur, table.aite_portrait_hauteur),
                    table.aite_portrait_valide, salle=cle_salle)
                if etat == 'a_poser':
                    table.aite_poser_portrait(*plan_salle.place_portrait(numero, cle_salle))
                    resultat['posees'].append(numero)
                elif etat == 'faite':
                    resultat['faites'].append(numero)
                elif etat == 'autre':
                    resultat['autres'].append(numero)
            attente = (set(attente_numero), set(attente_emporter)) \
                if cle_salle == 'principale' else (set(), set())
            for table in salle.table_ids.filtered('active').sorted('table_number'):
                if table.aite_portrait_valide:
                    continue
                if table.table_number in attente[0]:
                    resultat['attente_numero'].append(table.table_number)
                elif table.table_number in attente[1]:
                    resultat['attente_emporter'].append(table.table_number)
                else:
                    resultat['sans_portrait'].append(table.table_number)
            bilan['salles'].append(resultat)
        return bilan

    def _bilan_portrait(self, portrait):
        """Ce que la pose a fait du dessin portrait, et les salles qui
        restent en paysage sur une tablette tenue en portrait (une table sans
        place portrait : ajoutée, déplacée ou redimensionnée par le client,
        ou qui attend son nouveau numéro ou son passage dans la salle « À
        emporter »)."""
        plages = plan_salle.plages
        salles = (portrait or {}).get('salles', [])
        phrase = ""
        # Une boucle ordinaire, pas une expression génératrice : _() lit la
        # langue dans le cadre qui l'appelle (sinon : « no translation
        # language detected » dans le journal).
        morceaux = []
        for r in salles:
            if r['posees']:
                morceaux.append(_("salle « %(nom)s », %(tables)s", nom=r['nom'],
                                  tables=nombre(len(r['posees']), "table")))
        if morceaux:
            phrase += _(" Dessin portrait (tablette tenue en portrait) posé : %s.",
                        " ; ".join(morceaux))
        for r in salles:
            if r.get('attente_plan'):
                phrase += _(" Salle « %s » : son dessin portrait sera posé avec le nouveau plan "
                            "(voir ci-dessus) ; d'ici là, une tablette tenue en portrait la "
                            "montre comme avant.", r['nom'])
                continue
            if r['fond'] == 'remplacer':
                phrase += _(" Salle « %s » : l'image des noms des blocs en portrait est mise "
                            "à jour.", r['nom'])
            elif r['fond'] == 'du_client':
                phrase += _(" La salle « %s » a votre propre image de fond : l'image des noms "
                            "des blocs en portrait du module n'y est pas posée.", r['nom'])
            n = len(r['attente_numero'])
            if n:
                phrase += _(" Salle « %(nom)s » : %(tables)s %(numeros)s %(verbe)s %(son)s "
                            "nouveau numéro (voir ci-dessus) : %(elles)s %(recevra)s %(sa)s "
                            "place sur le dessin portrait à la pose qui %(la)s renumérotera ; "
                            "d'ici là, une tablette tenue en portrait montre cette salle en "
                            "paysage.",
                            nom=r['nom'], tables="la table" if n == 1 else "les tables",
                            numeros=plages(r['attente_numero']),
                            verbe="attend" if n == 1 else "attendent",
                            son="son" if n == 1 else "leur", elles="elle" if n == 1 else "elles",
                            recevra="recevra" if n == 1 else "recevront",
                            sa="sa" if n == 1 else "leur", la="la" if n == 1 else "les")
            n = len(r['attente_emporter'])
            if n:
                phrase += _(" Salle « %(nom)s » : %(tables)s %(numeros)s %(verbe)s de passer "
                            "dans la salle « À emporter » (voir ci-dessus) ; d'ici là, une "
                            "tablette tenue en portrait montre cette salle en paysage.",
                            nom=r['nom'], tables="la table" if n == 1 else "les tables",
                            numeros=plages(r['attente_emporter']),
                            verbe="attend" if n == 1 else "attendent")
            n = len(r['sans_portrait'])
            if n:
                phrase += _(" Salle « %(nom)s » : %(tables)s %(numeros)s %(verbe)s pas de place sur "
                            "le dessin portrait (%(cause)s) ; tant que c'est le cas, une tablette "
                            "tenue en portrait montre cette salle en paysage, mise à l'échelle "
                            "comme avant, et la caisse le dit sous le plan. Pour retrouver le "
                            "dessin portrait : remettez %(chaque)s à sa place dans « Modifier le "
                            "plan » (à 10 pixels près ; une table du plan reçoit alors sa place "
                            "portrait à la pose suivante), archivez%(la)s si %(elle)s ne %(sert)s "
                            "plus, ou donnez-%(lui)s une place portrait sur %(sa)s fiche (mode "
                            "développeur, ou AITE Consulting).",
                            nom=r['nom'], tables="la table" if n == 1 else "les tables",
                            numeros=plages(r['sans_portrait']),
                            verbe="n'a" if n == 1 else "n'ont",
                            cause="ajoutée, déplacée ou redimensionnée" if n == 1
                            else "ajoutées, déplacées ou redimensionnées",
                            chaque="la table" if n == 1 else "chaque table",
                            la="-la" if n == 1 else "-les", elle="elle" if n == 1 else "elles",
                            sert="sert" if n == 1 else "servent", lui="lui" if n == 1 else "leur",
                            sa="sa" if n == 1 else "leur")
        return phrase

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
        lignes = []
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
                lignes.append({'societe': company.id, 'texte': bilans[-1]})
        if recus:
            self._ecrire_registre(deja | recus)
        if lignes:
            self._ajouter_au_bilan_memorise(lignes)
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

    def _bilan(self, caisse, crees, premiere_fois, lies_differents=(), salle=None, ecrans="",
               modes=None, societe_client=None, identification=None, couleurs=None, prix=None):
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
            emporter = self._salle_emporter(caisse)
            if emporter and emporter in caisse.floor_ids:
                bilan += _(" ; salle « %(salle)s » : %(tables)s ; salle « %(nom)s » : %(emporter)s.",
                           salle=la_salle.name,
                           tables=nombre(len(la_salle.table_ids.filtered('active')), "table"),
                           nom=emporter.name,
                           emporter=nombre(len(emporter.table_ids.filtered('active')), "table"))
            else:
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
        phrase_salle = self._bilan_salle(salle or {})
        # Le plan et les boutons changent ensemble (le cas courant d'une mise
        # à niveau caisse fermée) : une seule consigne de recharger, après le
        # texte des modes, qui cite les deux.
        plan = None
        emporter = ((salle or {}).get('emporter') or {}).get('salle')
        for quoi in (None, emporter):
            if (quoi is None or quoi) and phrase_salle.endswith(self._recharger_plan(quoi)):
                plan = self._ce_qui_change(quoi)
                recharger_plan = self._recharger_plan(quoi)
        phrase_modes = self._bilan_modes(modes or {}, plan=plan)
        if plan and "Rechargez la caisse" in phrase_modes:
            phrase_salle = phrase_salle[:-len(recharger_plan)]
        bilan += phrase_salle + phrase_modes
        if caisse:
            bilan += self._bilan_personnes((salle or {}).get('personnes') or {}, caisse,
                                           premiere=premiere_fois)
        bilan += self._bilan_societe_client(societe_client or {})
        bilan += self._bilan_identification(identification or {})
        bilan += self._bilan_couleurs((couleurs or {}).get('etat'))
        if (modes or {}).get('non_repris') or ((modes or {}).get('emporte') or {}).get('non_repris'):
            # Un mode du client qui ne pouvait pas servir : le bilan vient de
            # dire qu'un second mode de ce nom est créé.
            bilan += _(" Rien d'autre n'a été créé en double.")
        else:
            bilan += _(" Rien n'a été créé en double.")
        if lies_differents:
            bilan += _(" %(n)s déjà dans la base sous le même nom, gardé%(s)s tel%(s)s quel%(s)s "
                       "avec un prix différent de la carte, à vérifier : %(liste)s.",
                       n=nombre(len(lies_differents), "produit"),
                       s="s" if len(lies_differents) > 1 else "",
                       liste=", ".join(_("%(nom)s (%(prix)s au lieu de %(carte)s)",
                                         nom=nom, prix=self._francs(prix), carte=self._francs(carte))
                                       for nom, prix, carte in lies_differents))
        bilan += self._bilan_prix(prix or {})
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

    def _bilan_prix(self, prix):
        """Les prix des produits déjà posés (18.0.1.0.10) : ceux mis au prix
        du menu (ancien → nouveau) et ceux gardés (prix de la base, prix du
        menu). Rien quand tout est au prix du menu."""
        texte = ""
        changes, gardes = prix.get('changes') or [], prix.get('gardes') or []
        if changes:
            texte += _(" Prix mis au prix du menu, %(n)s : %(liste)s.", n=nombre(len(changes), "produit"),
                       liste=", ".join("%s (%s → %s)" % (nom, self._francs(ancien), self._francs(nouveau))
                                       for nom, ancien, nouveau in changes))
        if gardes:
            texte += _(" Prix gardés, changés par le restaurant, %(n)s : %(liste)s.",
                       n=nombre(len(gardes), "produit"),
                       liste=", ".join(_("%(nom)s (%(prix)s ; menu : %(carte)s)", nom=nom,
                                         prix=self._francs(base), carte=self._francs(menu))
                                       for nom, base, menu in gardes))
        return texte

    def _bilan_couleurs(self, etat):
        """Ce que la pose a fait de « Une couleur par envoi », la fois où elle
        l'a cochée (rien ensuite)."""
        if etat != 'pose':
            return ""
        return _(" Le plan des tables : « Une couleur par envoi » est cochée (Point de Vente → "
                 "Configuration → Paramètres). Chaque « J'envoie » qui fait partir quelque chose "
                 "en cuisine ou au bar change la couleur de la table, sur toutes les tablettes : "
                 "1er envoi bleu, 2e rose, 3e jaune, 4e vert, 5e vermillon, 6e bleu ciel, puis la "
                 "suite reprend au bleu. Une table ouverte sans rien d'envoyé est blanche au "
                 "contour en tirets, une table libre reste grise. Le vert et l'orange "
                 "d'avant ne servent plus : une table ouverte depuis plus longtemps que le délai "
                 "de la caisse (« Délai avant l'orange », 60 minutes d'office) prend un cadre noir et sa durée s'écrit en blanc sur noir. Les tablettes le "
                 "voient au prochain chargement de la caisse ; une mise à niveau ne change plus "
                 "ce réglage.")

    def _bilan_identification(self, identification):
        """Ce que la pose a fait de « Garder l'employé identifié », quand ce
        n'est pas « rien » : posé cette fois (5 minutes), ou une valeur du
        client gardée (dit une fois)."""
        etat, minutes = identification.get('etat'), identification.get('minutes')
        if etat == 'client':
            return _(" Le code des serveurs et des caissières : vous aviez déjà réglé « Garder "
                     "l'employé identifié » à %(minutes)s ; votre réglage est gardé (une mise à "
                     "niveau ne le change plus).", minutes=nombre(minutes, "minute"))
        if etat != 'pose':
            return ""
        return _(" Le code des serveurs et des caissières : après un code juste, l'employé reste "
                 "identifié sur sa tablette %(minutes)s sans activité (Point de Vente → "
                 "Configuration → Paramètres, « Garder l'employé identifié » ; 0 = le code à "
                 "chaque table, comme avant). Son nom s'affiche sur le plan et il touche ses "
                 "tables sans retaper son code ; après %(minutes)s sans toucher l'écran, la "
                 "tablette revient au plan verrouillé. Attention : pendant ce temps, un autre "
                 "employé qui touche la tablette commande sous le nom affiché ; touchez le "
                 "cadenas « Verrouiller » du plan en laissant la tablette. Annuler ce qui est "
                 "parti, les espèces, l'ardoise, le remboursement et la fermeture de la caisse "
                 "redemandent toujours le code. Les tablettes le voient au prochain chargement de "
                 "la caisse ; une mise à niveau ne change plus ce réglage.",
                 minutes=nombre(minutes, "minute"))

    def _bilan_personnes(self, personnes, caisse, premiere=False):
        """Ce que la pose a fait de « Demander le nombre de personnes » sur la
        salle « À emporter » (``_poser_personnes_emporter``), quand ce n'est
        pas « rien » : décochée par cette pose (à la première pose, une phrase
        courte), ou recochée par le client et gardée (dit une fois)."""
        etat, salle = personnes.get('etat'), personnes.get('salle')
        if etat not in ('decocher', 'client') or not salle:
            return ""
        principale = self._salle_de_la_caisse(caisse)
        nom_principale = principale.name if principale else plan_salle.NOM_SALLE
        if etat == 'client':
            return _(" Salle « %(nom)s » : vous avez coché « Demander le nombre de personnes » "
                     "sur cette salle ; votre choix est gardé (la caisse y demande le nombre de "
                     "personnes, et une mise à niveau ne le change plus).", nom=salle.name)
        if premiere:
            return _(" La caisse ne demande pas le nombre de personnes pour les tables de la "
                     "salle « %(nom)s » (une addition ouverte sur une de ces tables compte 1 "
                     "personne) ; elle le demande pour celles de la salle « %(principale)s ».",
                     nom=salle.name, principale=nom_principale)
        return _(" Salle « %(nom)s » : la caisse ne demande plus le nombre de personnes quand on "
                 "ouvre une de ses tables, et le bouton du nombre de personnes (« 2 personnes ») "
                 "n'y apparaît plus ; une addition ouverte sur une de ces tables compte 1 "
                 "personne (une table déjà ouverte, ou venue de la salle « %(principale)s » par "
                 "« Déplacer ou réunir », garde son nombre, et le bouton reste alors là pour le "
                 "corriger). La salle « %(principale)s » le demande toujours. Les tablettes le "
                 "voient au prochain chargement de la caisse. Pour que la caisse le demande de "
                 "nouveau : Point de Vente → Configuration → Plans de salle → « %(nom)s », "
                 "cochez la case « Demander le nombre de personnes » ; une mise à niveau ne la "
                 "décochera plus.",
                 nom=salle.name, principale=nom_principale)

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
                        "%(noms)s ; les tables à emporter ont leur salle)",
                        tables=nombre(plan_salle.NB_TABLES, "table"),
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
        nouveau = salle.get('nouveau_plan') or {}
        phrase += self._bilan_nouveau_plan(nouveau)
        vip = salle.get('plan_vip') or {}
        phrase += self._bilan_plan_vip(vip)
        emporter = salle.get('emporter') or {}
        phrase += self._bilan_emporter(emporter)
        portrait = salle.get('portrait') or {}
        phrase += self._bilan_portrait(portrait)
        portraits = [r for r in portrait.get('salles', []) if not emporter.get('premiere') and (
            r['posees'] or r['cadre'] or r['fond'] in ('poser', 'remplacer'))]
        emporter_change = emporter.get('replacees') or (
            not emporter.get('premiere') and (emporter.get('creees') or emporter.get('deplacees')
                                              or emporter.get('fond'))) or any(
            r['salle'] == emporter.get('salle') for r in portraits)
        salle_change = salle.get('passage') or salle.get('renumerotees') or \
            nouveau.get('deplacees') or nouveau.get('archivees') or vip.get('deplacees') or \
            vip.get('reactivees') or vip.get('creees') or vip.get('fond') or any(
                r['salle'] != emporter.get('salle') for r in portraits)
        if salle_change or emporter_change and not (nouveau.get('attente') or vip.get('attente')):
            phrase += self._recharger_plan()
        elif emporter_change:
            # Le nouveau plan de « Salle » attend : seule la salle « À
            # emporter » a changé, la consigne ne promet pas le nouveau plan.
            phrase += self._recharger_plan(emporter.get('salle'))
        return phrase

    def _recharger_plan(self, emporter=None):
        """La consigne de recharger la caisse après un changement du plan :
        « le nouveau plan », ou seulement la salle ``emporter`` (« À
        emporter ») quand le nouveau plan de la salle « Salle » attend."""
        return _(" Rechargez la caisse sur chaque tablette pour voir %s.",
                 self._ce_qui_change(emporter))

    def _ce_qui_change(self, emporter=None):
        """Ce que la tablette montrera de nouveau une fois la caisse
        rechargée (voir ``_recharger_plan``)."""
        if emporter:
            return _("la salle « %(nom)s » de %(tables)s", nom=emporter.name,
                     tables=nombre(len(emporter.table_ids.filtered('active')), "table"))
        return _("le nouveau plan")

    def _dessin_vip(self):
        """Les deux VIP du plan du moment, en clair (rangées de gauche à
        droite, de haut en bas)."""
        def rangees(vip):
            return " / ".join(" ".join(str(n) for n in rangee) for rangee in vip)

        return _("VIP 1 de %(n1)d tables (%(vip1)s, un espace plus grand avant la rangée du "
                 "bas) ; VIP 2 de %(n2)d tables (%(vip2)s)",
                 n1=sum(len(r) for r in plan_salle.VIP1), vip1=rangees(plan_salle.VIP1),
                 n2=sum(len(r) for r in plan_salle.VIP2), vip2=rangees(plan_salle.VIP2))

    def _bilan_plan_vip(self, vip):
        """Ce que la pose a fait des VIP du 19/12/2026 (``_poser_plan_vip``),
        ou pourquoi elle attend et quoi faire. Rien quand il n'y avait rien à
        faire, ou quand elle attend le passage depuis le plan de 58 tables
        (son bilan le dit déjà)."""
        def plages(numeros):
            # « 107 à 111 et 206 à 210 » : le dernier morceau après « et »
            # (comme ``_bilan_nouveau_plan``).
            debut, virgule, fin = plan_salle.plages(numeros).rpartition(", ")
            return "%s et %s" % (debut, fin) if virgule else fin

        def accord(elements, singulier, pluriel):
            return singulier if len(elements) == 1 else pluriel

        if not vip or vip.get('apres_nouveau_plan') or vip.get('finie') and not any(
                vip.get(cle) for cle in ('deplacees', 'reactivees', 'creees', 'doublons',
                                         'separees', 'fond')):
            return ""
        salle = vip.get('salle')
        nom = salle.name if salle else plan_salle.NOM_SALLE
        if vip.get('attente'):
            prevues = vip.get('prevues') or []
            return _(" Le nouveau plan des VIP de la salle « %(nom)s » (vos dessins du "
                     "19/12/2026 : %(dessin)s ; %(tables)s) attend : la caisse est ouverte "
                     "(session %(session)s) ; une tablette qui n'a pas rechargé la caisse "
                     "montrerait encore l'ancien plan. Rien n'est forcé : aucune table n'a "
                     "bougé ni n'est ajoutée (%(prevues)s à poser : %(numeros)s). Fermez la "
                     "caisse, puis relancez « Poser la carte Le Messager » (Point de Vente → "
                     "Configuration) ou la mise à jour du module : le nouveau plan sera posé "
                     "d'un coup ; les additions restent sur leurs tables.",
                     nom=nom, dessin=self._dessin_vip(),
                     tables=nombre(plan_salle.NB_TABLES, "table"),
                     session=vip['ouverte'].name if vip.get('ouverte') else "",
                     prevues=nombre(len(prevues), "table"), numeros=plages(prevues))
        phrase = ""
        deplacees = vip.get('deplacees') or []
        reactivees = vip.get('reactivees') or []
        creees = vip.get('creees') or []
        if deplacees or reactivees or creees:
            phrase += _(" Nouveau plan des VIP de la salle « %(nom)s » (vos dessins du "
                        "19/12/2026) : %(dessin)s ; %(tables)s.", nom=nom,
                        dessin=self._dessin_vip(), tables=nombre(plan_salle.NB_TABLES, "table"))
        if deplacees:
            phrase += _(" %(n)s %(mises)s à %(leur)s nouvelle place : %(memes)s, %(leurs)s "
                        "additions et %(leurs)s ventes restent dessus.",
                        n=nombre(len(deplacees), "table"),
                        mises=accord(deplacees, "mise", "mises"),
                        leur=accord(deplacees, "sa", "leur"),
                        memes=accord(deplacees, "même table", "mêmes tables"),
                        leurs=accord(deplacees, "ses", "leurs"))
        if reactivees:
            phrase += _(" %(tables)s %(numeros)s %(remise)s sur le plan : %(la_table)s "
                        "archivée%(s)s de %(ce)s %(numero)s %(est)s %(reactivee)s, à %(sa)s "
                        "place (%(memes)s, %(leurs)s ventes passées avec) ; aucune table n'est "
                        "créée en double.",
                        tables=accord(reactivees, "Table", "Tables"),
                        numeros=plages(reactivees),
                        remise=accord(reactivees, "remise", "remises"),
                        la_table=accord(reactivees, "la table", "les tables"),
                        s=accord(reactivees, "", "s"), ce=accord(reactivees, "ce", "ces"),
                        numero=accord(reactivees, "numéro", "numéros"),
                        est=accord(reactivees, "est", "sont"),
                        reactivee=accord(reactivees, "réactivée", "réactivées"),
                        sa=accord(reactivees, "sa", "leur"),
                        memes=accord(reactivees, "même table", "mêmes tables"),
                        leurs=accord(reactivees, "ses", "leurs"))
        if creees:
            phrase += _(" %(tables)s %(numeros)s %(creee)s à %(sa)s place.",
                        tables=accord(creees, "Table", "Tables"), numeros=plages(creees),
                        creee=accord(creees, "créée", "créées"), sa=accord(creees, "sa", "leur"))
        for numero, liees in vip.get('separees') or []:
            phrase += _(" La table %(numero)s était réunie à %(tables)s %(liees)s sans commande "
                        "ouverte : %(elles)s sont séparées, comme la caisse le fait à "
                        "l'encaissement.", numero=numero,
                        tables=accord(liees, "la table", "les tables"), liees=plages(liees),
                        elles=accord([numero] + liees, "elle", "elles"))
        doublons = vip.get('doublons') or []
        if doublons:
            phrase += _(" Plusieurs tables actives portent %(le)s %(numeros)s : aucune n'est "
                        "touchée. Gardez-en une seule par numéro, à sa place du nouveau plan "
                        "(Point de Vente → Configuration → Plans de salle).",
                        le=accord(doublons, "le numéro", "les numéros"), numeros=plages(doublons))
        client = vip.get('client') or []
        if client and (deplacees or reactivees or creees):
            phrase += _(" %(tables)s %(numeros)s : %(mise)s par vous (déplacée, modifiée ou "
                        "ajoutée), %(reste)s à %(sa)s place — vérifiez %(aucune)s sous une "
                        "table du nouveau plan (Point de Vente → Configuration → Plans de "
                        "salle).",
                        tables=accord(client, "Table", "Tables"), numeros=plages(client),
                        mise=accord(client, "mise", "mises"),
                        reste=accord(client, "elle reste", "elles restent"),
                        sa=accord(client, "sa", "leur"),
                        aucune=accord(client, "qu'elle n'est pas", "qu'aucune n'est"))
        if vip.get('fond') == 'remplace':
            phrase += _(" L'image des noms des blocs de la salle « %(nom)s » est mise à jour : "
                        "« VIP 1 » au-dessus de sa nouvelle rangée du haut.", nom=nom)
        return phrase

    def _bilan_nouveau_plan(self, nouveau):
        """Ce que la pose a fait du nouveau dessin de la salle « Salle »
        (``_poser_nouveau_plan``), ou pourquoi il attend et quoi faire."""
        def plages(numeros):
            # « 107 à 111 et 206 à 210 » : le dernier morceau après « et ».
            # (Texte simple : ``_`` ne trouve pas la langue dans une
            # fonction locale.)
            debut, virgule, fin = plan_salle.plages(numeros).rpartition(", ")
            return "%s et %s" % (debut, fin) if virgule else fin

        def accord(elements, singulier, pluriel):
            return singulier if len(elements) == 1 else pluriel

        if not nouveau or nouveau.get('finie') and not any(
                nouveau.get(cle) for cle in ('deplacees', 'archivees', 'gardees', 'doublons',
                                             'separees')):
            return ""
        salle = nouveau.get('salle')
        nom = salle.name if salle else plan_salle.NOM_SALLE
        relancer = _("« Poser la carte Le Messager » (Point de Vente → Configuration) ou la mise "
                     "à jour du module")
        dessin = _("%(vip)s ; un espace après chaque groupe de 6 tables dans les halls ; "
                   "%(tables)s %(retirees)s %(retiree)s", vip=self._dessin_vip(),
                   tables=accord(plan_salle.NUMEROS_RETIRES, "table", "tables"),
                   retirees=plages(plan_salle.NUMEROS_RETIRES),
                   retiree=accord(plan_salle.NUMEROS_RETIRES, "retirée", "retirées"))
        phrase = ""
        if nouveau.get('attente'):
            raisons, consignes = [], []
            en_service = nouveau.get('en_service') or []
            if en_service:
                raisons.append(_("%(tables)s %(numeros)s, qui %(doit)s être %(retiree)s, %(est)s "
                                 "encore %(servie)s (commande ouverte ou groupe ouvert, sur "
                                 "%(elle)s ou sur une table réunie à %(elle)s)",
                                 elle=accord(en_service, "elle", "elles"),
                                 tables=accord(en_service, "la table", "les tables"),
                                 numeros=plages(en_service),
                                 doit=accord(en_service, "doit", "doivent"),
                                 retiree=accord(en_service, "retirée", "retirées"),
                                 est=accord(en_service, "est", "sont"),
                                 servie=accord(en_service, "servie", "servies")))
                consignes.append(_("fermez la commande de %(tables)s %(numeros)s (encaissez-%(la)s ; "
                                   "la caisse sépare alors les tables réunies)",
                                   tables=accord(en_service, "la table", "des tables"),
                                   numeros=plages(en_service),
                                   la=accord(en_service, "la", "les")))
            if nouveau.get('ouverte'):
                raisons.append(_("la caisse est ouverte (session %s) : une tablette qui n'a pas "
                                 "rechargé la caisse montrerait encore les tables retirées",
                                 nouveau['ouverte'].name))
                consignes.append(_("fermez la caisse"))
            if nouveau.get('renumerotation'):
                raisons.append(_("la salle n'est pas encore entièrement numérotée sans 13 (voir "
                                 "ci-dessus) : les deux dessins ne sont pas mêlés"))
                consignes.append(_("libérez le numéro dit ci-dessus"))
            consigne = _(" et ").join(consignes)
            phrase += _(" Le nouveau plan de la salle « %(nom)s » (%(dessin)s) attend : "
                        "%(raisons)s. Rien n'est forcé : aucune table n'a bougé ni n'est "
                        "retirée. %(consigne)s, puis relancez %(relancer)s : le nouveau plan "
                        "sera posé d'un coup.",
                        nom=nom, dessin=dessin, raisons=" ; ".join(raisons),
                        consigne=consigne[:1].upper() + consigne[1:], relancer=relancer)
            return phrase
        deplacees, archivees = nouveau.get('deplacees') or [], nouveau.get('archivees') or []
        if deplacees or archivees:
            phrase += _(" Nouveau plan de la salle « %(nom)s » (vos demandes du 18 et du "
                        "19/12/2026) : %(dessin)s ; %(tables)s.", nom=nom, dessin=dessin,
                        tables=nombre(plan_salle.NB_TABLES, "table"))
        if deplacees:
            phrase += _(" %(n)s %(mises)s à %(leur)s nouvelle place : %(memes)s, %(leurs)s "
                        "additions et %(leurs)s ventes restent dessus.",
                        n=nombre(len(deplacees), "table"),
                        mises=accord(deplacees, "mise", "mises"),
                        leur=accord(deplacees, "sa", "leur"),
                        memes=accord(deplacees, "même table", "mêmes tables"),
                        leurs=accord(deplacees, "ses", "leurs"))
        if archivees:
            phrase += _(" %(tables)s %(numeros)s %(retiree)s du plan : %(archivee)s, pas "
                        "%(supprimee)s (%(leurs)s ventes passées restent dans les rapports).",
                        tables=accord(archivees, "Table", "Tables"), numeros=plages(archivees),
                        retiree=accord(archivees, "retirée", "retirées"),
                        archivee=accord(archivees, "archivée", "archivées"),
                        supprimee=accord(archivees, "supprimée", "supprimées"),
                        leurs=accord(archivees, "ses", "leurs"))
        gardees = nouveau.get('gardees') or []
        if gardees:
            phrase += _(" %(tables)s %(numeros)s : vous %(l)saviez %(deplacee)s ou %(modifiee)s, "
                        "%(elle)s %(n_est)s pas %(retiree)s — si %(elle)s ne %(sert)s plus, "
                        "retirez-%(la)s vous-même (« Modifier le plan » sur la caisse).",
                        tables=accord(gardees, "Table", "Tables"), numeros=plages(gardees),
                        l=accord(gardees, "l'", "les "),
                        deplacee=accord(gardees, "déplacée", "déplacées"),
                        modifiee=accord(gardees, "modifiée", "modifiées"),
                        elle=accord(gardees, "elle", "elles"),
                        n_est=accord(gardees, "n'est", "ne sont"),
                        retiree=accord(gardees, "retirée", "retirées"),
                        sert=accord(gardees, "sert", "servent"),
                        la=accord(gardees, "la", "les"))
        for numero, liees in nouveau.get('separees') or []:
            phrase += _(" La table %(numero)s était réunie à %(tables)s %(liees)s sans commande "
                        "ouverte : %(elles)s sont séparées, comme la caisse le fait à "
                        "l'encaissement.", numero=numero,
                        tables=accord(liees, "la table", "les tables"), liees=plages(liees),
                        elles=accord([numero] + liees, "elle", "elles"))
        doublons = nouveau.get('doublons') or []
        if doublons:
            phrase += _(" Plusieurs tables actives portent %(le)s %(numeros)s : aucune n'est "
                        "touchée.", le=accord(doublons, "le numéro", "les numéros"),
                        numeros=plages(doublons))
            du_plan = [n for n in doublons if n not in plan_salle.NUMEROS_RETIRES]
            if du_plan:
                phrase += _(" Pour %(le)s %(numeros)s, gardez-en une seule, à sa place du "
                            "nouveau plan (Point de Vente → Configuration → Plans de salle).",
                            le=accord(du_plan, "le numéro", "les numéros"),
                            numeros=plages(du_plan))
            retires = [n for n in doublons if n in plan_salle.NUMEROS_RETIRES]
            if retires:
                phrase += _(" %(le)s %(numeros)s %(n_est)s plus sur le plan : retirez ces tables "
                            "vous-même (« Modifier le plan » sur la caisse).",
                            le=accord(retires, "Le numéro", "Les numéros"),
                            numeros=plages(retires),
                            n_est=accord(retires, "n'est", "ne sont"))
        client = nouveau.get('client') or []
        if client and (deplacees or archivees):
            phrase += _(" %(tables)s %(numeros)s : %(deplacee)s ou %(modifiee)s par vous, "
                        "%(reste)s à %(sa)s place — vérifiez %(aucune)s sous une table du "
                        "nouveau plan (Point de Vente → Configuration → Plans de salle).",
                        tables=accord(client, "Table", "Tables"), numeros=plages(client),
                        deplacee=accord(client, "déplacée", "déplacées"),
                        modifiee=accord(client, "modifiée", "modifiées"),
                        reste=accord(client, "elle reste", "elles restent"),
                        sa=accord(client, "sa", "leur"),
                        aucune=accord(client, "qu'elle n'est pas", "qu'aucune n'est"))
        return phrase

    def _bilan_modes(self, modes, plan=None):
        """Ce que la pose a fait des modes de paiement
        (``_poser_modes_paiement``), et ce qu'il reste au client à faire quand
        la caisse était ouverte. ``plan`` : le plan a changé aussi (« le
        nouveau plan », ou « la salle « À emporter » de 40 tables ») ; la
        consigne de recharger la caisse cite alors le plan et les boutons (le
        bilan de la salle retire la sienne)."""
        if not modes:
            return ""
        noms = plan_paiement.NOMS_ECRAN
        EMPORTE = plan_paiement.EMPORTE
        relancer = _("Point de Vente → Configuration → « Poser la carte Le Messager » (ou la mise "
                     "à niveau du module)")
        # « Emporté » (``_poser_mode_emporte``) est dit avec les quatre : un
        # mode ajouté de plus, rangé de même.
        emporte = modes.get('emporte') or {}
        ajoutes = list(modes.get('ajoutes') or [])
        if emporte.get('etat') == 'ajoute':
            ajoutes.append((EMPORTE, emporte['mode'], emporte['comment'], emporte['journal'],
                            emporte['etat_journal']))
        non_repris = list(modes.get('non_repris') or []) \
            + [(EMPORTE, mode, raison) for mode, raison in emporte.get('non_repris') or []]
        autres_caisses = {}
        for autre, partages in (modes.get('autres_caisses') or []) \
                + (emporte.get('autres_caisses') or []):
            liste_partages = autres_caisses.setdefault(autre, [])
            liste_partages += [nom for nom in partages if nom not in liste_partages]
        # Emporté repris du client (« garde ») : son rang est dit à la fin.
        reordonne = modes.get('reordonne') or (emporte.get('etat') == 'ajoute'
                                               and emporte.get('reordonne'))
        nombres = {1: "le premier", 2: "les deux premiers", 3: "les trois premiers",
                   4: "les quatre premiers", 5: "les cinq premiers", 6: "les six premiers"}
        apres_les = {1: "après lui", 2: "après les deux", 3: "après les trois",
                     4: "après les quatre", 5: "après les cinq", 6: "après les six"}

        def liste(cles):
            return " et ".join(", ".join(noms[c] for c in cles).rsplit(", ", 1))

        def accord(elements, singulier, pluriel):
            return singulier if len(elements) == 1 else pluriel

        def guillemets(textes):
            return " et ".join(", ".join("« %s »" % t for t in textes).rsplit(", ", 1))

        def texte_ordre(ordre):
            quatre = [nom for nom, cle, _ardoise in ordre if cle]
            # Textes simples : ``_`` ne trouve pas la langue dans une
            # fonction locale.
            autres = ["%s (réservée au manager)" % nom if ardoise else nom
                      for nom, cle, ardoise in ordre if not cle]
            texte = ", ".join(quatre)
            if autres:
                texte += (", puis " if quatre else "") + ", ".join(autres)
            return texte

        phrase = ""
        if modes.get('erreur'):
            return _(" Modes de paiement : non posés (%(erreur)s) ; rien n'a été changé. Prévenez "
                     "AITE Consulting, puis relancez %(relancer)s.",
                     erreur=modes['erreur'], relancer=relancer)
        retires = list(modes.get('retires') or [])
        if emporte.get('etat') == 'retire':
            retires.append(EMPORTE)
        if retires:
            phrase += _(" Mode%(s)s de paiement %(liste)s : retiré%(s)s de la caisse par vous, "
                        "%(remis)s.", s="" if len(retires) == 1 else "s", liste=liste(retires),
                        remis=accord(retires, "il n'est pas remis", "ils ne sont pas remis"))
        def caisse_ouverte(session, a_ajouter, ordre_vise):
            # self.env._ : _() dans une fonction imbriquée ne trouve pas la langue.
            return self.env._(
                " Modes de paiement : la caisse « %(caisse)s » est ouverte (session %(session)s) et "
                "Odoo refuse de changer les modes de paiement d'une caisse ouverte : %(liste)s "
                "%(pas)s pas encore %(ajoute)s, rien n'est changé. Fermez la caisse (« Fermer la "
                "caisse », contrôle de fermeture), puis relancez %(relancer)s : %(liste)s "
                "%(sera)s alors %(ajoute)s, %(ordre)s.",
                caisse=session.config_id.name, session=session.name, liste=liste(a_ajouter),
                pas=accord(a_ajouter, "n'est", "ne sont"),
                ajoute=accord(a_ajouter, "ajouté", "ajoutés"),
                sera=accord(a_ajouter, "sera", "seront"), relancer=relancer, ordre=ordre_vise)

        if modes.get('ouverte'):
            a_ajouter = list(modes.get('a_ajouter') or [])
            if emporte.get('etat') == 'attente':
                a_ajouter.append(EMPORTE)
            return phrase + caisse_ouverte(
                modes['ouverte'], a_ajouter,
                _("et les boutons rangés dans l'ordre Orange Money, Mobile Money, Banque, "
                  "Espèces, Emporté"))
        # Les quatre déjà posés (ou rangés à l'instant), Emporté attend la
        # caisse fermée, ou n'a pas pu être posé : dit à la fin.
        fin = ""
        if emporte.get('etat') == 'attente' and emporte.get('session'):
            fin = caisse_ouverte(emporte['session'], [EMPORTE], _("juste après Espèces"))
        elif emporte.get('etat') == 'erreur':
            fin = _(" Mode de paiement Emporté : non posé (%(erreur)s) ; rien n'a été changé. "
                    "Prévenez AITE Consulting, puis relancez %(relancer)s.",
                    erreur=emporte['erreur'], relancer=relancer)
        elif emporte.get('etat') == 'garde':
            # Le mode « Emporté » créé à la main par le client : repris, rien
            # n'est créé en double.
            journal = emporte.get('journal')
            fin = _(" Mode de paiement Emporté : votre mode « %(mode)s »%(journal)s, déjà sur la "
                    "caisse, est repris tel quel ; aucun second mode « Emporté » n'est créé.",
                    mode=self._nom_affiche(emporte['mode']),
                    journal=_(" (journal « %s »)", self._nom_affiche(journal)) if journal else "")
            if emporte.get('reordonne'):
                fin += _(" Il est rangé juste après Espèces à l'écran de paiement (rechargez la "
                         "caisse sur chaque tablette) : %s.",
                         texte_ordre(emporte.get('ordre') or []))
            if emporte.get('especes'):
                fin += _(" Attention : il est sur un journal d'espèces. Odoo ne compte à la "
                         "fermeture que le premier mode d'espèces de la caisse (Espèces) : "
                         "Emporté n'y a ni case de comptage ni écart. Pour le compter à part, "
                         "créez un mode « Emporté » sur un journal de type Banque et retirez "
                         "celui-ci de la caisse.")
        if modes.get('ardoise_rangee'):
            phrase += _(" « %s », ajoutée à la caisse depuis la pose des modes de paiement, est "
                        "rangée après eux à l'écran de paiement.",
                        self._nom_affiche(modes['ardoise_rangee']))
        absents = modes.get('absents') or []
        if absents:
            phrase += _(" Modes de paiement : %(liste)s %(est)s pas sur la caisse (%(retire)s par "
                        "vous) : %(remis)s.",
                        liste=liste(absents), est=accord(absents, "n'est", "ne sont"),
                        retire=accord(absents, "retiré", "retirés"),
                        remis=accord(absents, "il n'est pas remis", "ils ne sont pas remis"))
        if not (ajoutes or reordonne):
            return phrase + fin
        morceaux = []
        for cle, mode, comment, journal, etat in ajoutes:
            nom_journal = self._nom_affiche(journal)
            if comment == 'repris':
                nom_mode = self._nom_affiche(mode)
                if nom_mode == noms[cle]:
                    morceaux.append(_("votre mode %(nom)s, repris tel quel (journal "
                                      "« %(journal)s »)", nom=noms[cle], journal=nom_journal))
                else:
                    morceaux.append(_("votre mode « %(mode)s », repris tel quel pour %(nom)s "
                                      "(journal « %(journal)s »)", mode=nom_mode, nom=noms[cle],
                                      journal=nom_journal))
            elif etat == 'plan':
                morceaux.append(_("%(nom)s, sur « %(journal)s », le journal de banque de la "
                                  "société (celui du plan comptable : les paiements s'y "
                                  "rapprochent des relevés de votre compte bancaire)",
                                  nom=noms[cle], journal=nom_journal))
            elif etat == 'repris':
                morceaux.append(_("%(nom)s, sur votre journal de banque « %(journal)s »",
                                  nom=noms[cle], journal=nom_journal))
            else:
                morceaux.append(_("%(nom)s, sur un nouveau journal de banque « %(journal)s »",
                                  nom=noms[cle], journal=nom_journal))
            if cle == EMPORTE:
                # Le sens du mode, dit une fois (demande du client du 19/12/2026).
                morceaux[-1] += _(" : l'argent des ventes à emporter, compté à part — au "
                                  "contrôle de fermeture, Emporté a sa ligne et son montant à "
                                  "compter, à côté des espèces ; il n'entre pas dans le "
                                  "comptage des espèces")
        ordre_modes = modes.get('ordre') or []
        ordre = texte_ordre(ordre_modes)
        nb_du_client = len([1 for _nom, cle, _ardoise in ordre_modes if cle])
        cles_ajoutees = {cle for cle, *_reste in ajoutes}
        if modes.get('premiere'):
            phrase += _(" Modes de paiement de la caisse, dans cet ordre à l'écran de paiement : "
                        "%(ordre)s ; %(premiers)s se saisissent à la main (sans liaison avec "
                        "l'opérateur ni terminal).", ordre=ordre,
                        premiers=nombres.get(nb_du_client, "les %d premiers" % nb_du_client))
            if morceaux:
                texte = " ; ".join(morceaux)
                phrase += " %s%s." % (texte[:1].upper(), texte[1:])
        elif morceaux:
            if cles_ajoutees == {EMPORTE}:
                demande = _("votre demande du 19/12/2026")
            elif EMPORTE in cles_ajoutees:
                demande = _("vos réponses des 18 et 19/12/2026")
            else:
                demande = _("votre réponse du 18/12/2026")
            phrase += _(" %(modes)s (%(demande)s) — %(ajoute)s à la "
                        "caisse, %(saisi)s à la main, sans liaison avec l'opérateur ni terminal : "
                        "%(liste)s.",
                        modes=accord(ajoutes, "Mode de paiement", "Modes de paiement"),
                        demande=demande,
                        ajoute=accord(ajoutes, "ajouté", "ajoutés"),
                        saisi=accord(ajoutes, "saisi", "saisis"), liste=" ; ".join(morceaux))
        else:
            phrase += _(" Modes de paiement (votre réponse du 18/12/2026) — les quatre sont déjà "
                        "sur la caisse : rien n'est ajouté, seul l'ordre des boutons change.")
        for cle, du_client, raison in non_repris:
            journal = self._nom_affiche(du_client.journal_id) if du_client.journal_id else ""
            phrase += _(" Votre mode « %(mode)s »%(journal)s n'est pas repris pour %(nom)s : "
                        "%(raison)s. Il reste tel quel, hors de la caisse ; le mode %(nom)s de la "
                        "caisse est donc un second mode de ce nom.",
                        mode=self._nom_affiche(du_client),
                        journal=_(" (journal « %s »)", journal) if journal else "",
                        nom=noms[cle], raison=raison)
        for mode, cle_meme_journal in modes.get('autres') or []:
            phrase += _(" Votre mode « %(mode)s » reste sur la caisse, %(apres)s",
                        mode=self._nom_affiche(mode),
                        apres=apres_les.get(nb_du_client, "après les %d" % nb_du_client))
            if cle_meme_journal:
                phrase += _(" ; il est sur le même journal « %(journal)s » que %(nom)s : deux "
                            "boutons pour le même compte, retirez-en un de la caisse s'ils font "
                            "double emploi", journal=self._nom_affiche(mode.journal_id),
                            nom=noms[cle_meme_journal])
            phrase += "."
        if not modes.get('premiere'):
            gardes = [cle for cle, _mode in modes.get('gardes') or []
                      if cle in plan_paiement.HISTORIQUES]
            if gardes and morceaux:
                phrase += _(" %(liste)s %(reste)s tel%(s)s quel%(s)s (même%(s)s mode%(s)s, "
                            "même%(s)s journa%(ux)s) : les ventes passées ne changent pas.",
                            liste=liste(gardes), s="" if len(gardes) == 1 else "s",
                            ux="l" if len(gardes) == 1 else "ux",
                            reste=accord(gardes, "reste", "restent"))
            phrase += _(" Ordre des boutons à l'écran de paiement : %s.", ordre)
        for autre, partages in autres_caisses.items():
            phrase += _(" Le rang d'un mode vaut pour toutes les caisses qui l'ont : sur la caisse "
                        "« %(caisse)s », %(modes)s %(suit)s aussi cet ordre.",
                        caisse=autre.name, modes=guillemets(partages),
                        suit=accord(partages, "suit", "suivent"))
        if not modes.get('premiere'):
            if len(ajoutes) == 1:
                boutons = _("le nouveau bouton « %s »", noms[ajoutes[0][0]])
            else:
                boutons = _("les nouveaux boutons") if morceaux else _("le nouvel ordre des boutons")
            if plan:
                phrase += _(" Rechargez la caisse sur chaque tablette pour voir %(plan)s et "
                            "%(boutons)s.", plan=plan, boutons=boutons)
            else:
                phrase += _(" Rechargez la caisse sur chaque tablette pour voir %s.", boutons)
        return phrase + fin

    def _bilan_emporter(self, emporter):
        """Ce que la pose a fait de la salle « À emporter »
        (``_poser_salle_emporter``), et ce qu'il reste au client à faire quand
        elle n'a pas encore tous ses numéros. Sur une base neuve, rien : le
        nombre de tables de chaque salle suffit."""
        plages = plan_salle.plages

        def accord(elements, singulier, pluriel):
            return singulier if len(elements) == 1 else pluriel

        if not emporter:
            return ""
        nom = plan_salle.NOM_SALLE_EMPORTER
        principale = emporter.get('principale')
        nom_principale = principale.name if principale else plan_salle.NOM_SALLE
        relancer = _("Point de Vente → Configuration → « Poser la carte Le Messager » (ou la mise "
                     "à niveau du module)")
        if emporter.get('retiree'):
            return _(" La salle « %(nom)s » posée par le module a été supprimée sur votre base : "
                     "elle n'est pas recréée, et les tables à emporter qui n'y étaient pas encore "
                     "ne sont pas posées.", nom=nom)
        if emporter.get('salle_du_client'):
            return _(" Votre caisse a déjà une salle « %(salle)s » à vous, avec des tables : elle "
                     "est gardée telle quelle, et les tables à emporter %(premier)d à %(dernier)d "
                     "ne sont pas posées (les tables 300 à 304 restent dans la salle "
                     "« %(principale)s »). Pour les recevoir dans une salle « %(nom)s » : renommez "
                     "votre salle (ou retirez-en toutes les tables), puis relancez %(relancer)s.",
                     salle=emporter['salle_du_client'].name, nom=nom, principale=nom_principale,
                     premier=plan_salle.NUMEROS_EMPORTER[0],
                     dernier=plan_salle.NUMEROS_EMPORTER[-1], relancer=relancer)
        gardees, occupes = emporter.get('gardees') or [], emporter.get('occupes') or []
        jointes = emporter.get('jointes') or []
        creees, deplacees = emporter.get('creees') or [], emporter.get('deplacees') or []
        if emporter.get('premiere') and not (gardees or occupes or jointes):
            return ""
        salle = emporter.get('salle')
        nom = salle.name if salle else nom
        phrase = ""
        details = dict(premier=plan_salle.NUMEROS_EMPORTER[0],
                       dernier=plan_salle.NUMEROS_EMPORTER[-1],
                       tables=nombre(plan_salle.NB_TABLES_EMPORTER, "table"),
                       rangees=plan_salle.RANGEES_EMPORTER,
                       colonnes=plan_salle.COLONNES_EMPORTER)
        if emporter.get('nouvelle'):
            phrase += _(" Nouvelle salle « %(nom)s » sur la caisse : les tables à emporter, "
                        "%(premier)d à %(dernier)d (%(tables)s d'une place, en %(rangees)d rangées "
                        "de %(colonnes)d), dans leur salle, après la salle « %(principale)s » (un "
                        "onglet par salle sur la caisse).", nom=nom, principale=nom_principale,
                        **details)
            autres = emporter.get('autres_caisses')
            if autres:
                phrase += _(" Elle est aussi sur %(caisses)s, qui partage%(nt)s la salle "
                            "« %(principale)s ».",
                            caisses=accord(autres, "la caisse ", "les caisses ")
                            + ", ".join("« %s »" % c.name for c in autres),
                            nt="nt" if len(autres) > 1 else "", principale=nom_principale)
            archivees, ailleurs = emporter.get('archivees'), emporter.get('ailleurs')
            if archivees:
                phrase += _(" %(salles)s %(noms)s que vous aviez %(supprimee)s (archivée"
                            "%(s)s) %(est)s pas %(reprise)s : %(elle)s reste%(nt)s archivée%(s)s.",
                            salles=accord(archivees, "Votre salle", "Vos salles"),
                            noms=", ".join("« %s »" % s.name for s in archivees),
                            supprimee=accord(archivees, "supprimée", "supprimées"),
                            s="" if len(archivees) == 1 else "s",
                            est=accord(archivees, "n'est", "ne sont"),
                            reprise=accord(archivees, "reprise", "reprises"),
                            elle=accord(archivees, "elle", "elles"),
                            nt="" if len(archivees) == 1 else "nt")
            if ailleurs:
                phrase += _(" %(salles)s %(noms)s, sur aucune caisse ou sur une autre caisse, "
                            "%(est)s pas %(touchee)s.",
                            salles=accord(ailleurs, "Votre salle", "Vos salles"),
                            noms=", ".join("« %s »" % s.name for s in ailleurs),
                            est=accord(ailleurs, "n'est", "ne sont"),
                            touchee=accord(ailleurs, "touchée", "touchées"))
        elif emporter.get('adoptee'):
            phrase += _(" Votre salle « %(nom)s », qui n'avait aucune table, reçoit les tables à "
                        "emporter, %(premier)d à %(dernier)d (%(tables)s d'une place, en "
                        "%(rangees)d rangées de %(colonnes)d).", nom=nom, **details)
        if deplacees:
            phrase += _(" %(tables)s %(numeros)s %(quittent)s la salle « %(principale)s » pour la "
                        "salle « %(nom)s », à une nouvelle place, plus %(grandes)s : %(memes)s, "
                        "%(leurs)s additions, ouvertes ou payées, restent dessus.",
                        tables=accord(deplacees, "La table", "Les tables"),
                        numeros=plages(deplacees), nom=nom, principale=nom_principale,
                        quittent=accord(deplacees, "quitte", "quittent"),
                        grandes=accord(deplacees, "grande", "grandes"),
                        memes=accord(deplacees, "c'est la même table", "ce sont les mêmes tables"),
                        leurs=accord(deplacees, "ses", "leurs"))
        if creees:
            phrase += _(" %(tables)s dans la salle « %(nom)s » : %(numeros)s.",
                        tables=nombre(len(creees), "table créée", "tables créées"), nom=nom,
                        numeros=plages(creees))
        replacees = emporter.get('replacees') or []
        if replacees:
            phrase += _(" Salle « %(nom)s » : %(tables)s %(numeros)s %(mises)s à %(leur)s place "
                        "du nouveau dessin (%(total)s en %(rangees)d rangées de %(colonnes)d) : "
                        "%(memes)s, %(leurs)s additions restent dessus.",
                        nom=nom, tables=accord(replacees, "la table", "les tables"),
                        numeros=plages(replacees), mises=accord(replacees, "mise", "mises"),
                        leur=accord(replacees, "sa", "leur"), total=details['tables'],
                        rangees=details['rangees'], colonnes=details['colonnes'],
                        memes=accord(replacees, "même table", "mêmes tables"),
                        leurs=accord(replacees, "ses", "leurs"))
        du_client = emporter.get('du_client') or []
        if du_client and (replacees or creees):
            phrase += _(" Salle « %(nom)s » : %(tables)s %(numeros)s, %(deplacee)s par vous, "
                        "%(reste)s à %(sa)s place — vérifiez %(aucune)s sous une table du "
                        "nouveau dessin.",
                        nom=nom, tables=accord(du_client, "la table", "les tables"),
                        numeros=plages(du_client),
                        deplacee=accord(du_client, "déplacée", "déplacées"),
                        reste=accord(du_client, "reste", "restent"),
                        sa=accord(du_client, "sa", "leur"),
                        aucune=accord(du_client, "qu'elle n'est pas", "qu'aucune n'est"))
        if emporter.get('en_service'):
            phrase += _(" %(tables)s %(numeros)s : une addition y est ouverte, elle continue dans "
                        "la salle « %(nom)s ».",
                        tables=accord(emporter['en_service'], "Table", "Tables"),
                        numeros=plages(emporter['en_service']), nom=nom)
        if emporter.get('groupes'):
            groupes = emporter['groupes']
            phrase += _(" %(groupes)s %(noms)s %(suit)s dans la salle « %(nom)s ».",
                        groupes=accord(groupes, "Le groupe ouvert", "Les groupes ouverts"),
                        noms=", ".join(groupe for groupe, _table in groupes), nom=nom,
                        suit=accord(groupes, "suit sa table", "suivent leur table"))
        if emporter.get('fond') == 'remplace':
            phrase += _(" L'image des noms des blocs de la salle « %(principale)s » n'a plus "
                        "« À EMPORTER ».", principale=nom_principale)
        if gardees:
            phrase += _(" %(tables)s %(numeros)s : %(deplacees)s par vous, %(reste)s « %(principale)s » "
                        "— le module ne touche jamais une table que vous avez modifiée.",
                        tables=accord(gardees, "Table", "Tables"), numeros=plages(gardees),
                        deplacees=accord(gardees, "déplacée ou redimensionnée",
                                         "déplacées ou redimensionnées"),
                        reste=accord(gardees, "elle reste dans la salle",
                                     "elles restent dans la salle"),
                        principale=nom_principale)
        if jointes:
            phrase += _(" %(tables)s %(numeros)s : %(reunie)s à une autre table sur la caisse "
                        "(tables réunies) ; %(reste)s dans la salle « %(principale)s » pour "
                        "l'instant (%(seule)s, dans l'autre salle). Encaissez l'addition de ces "
                        "tables (la "
                        "caisse les sépare alors d'elle-même), puis relancez %(relancer)s : "
                        "%(deplacee)s alors.",
                        tables=accord(jointes, "Table", "Tables"), numeros=plages(jointes),
                        reunie=accord(jointes, "réunie", "réunies"),
                        reste=accord(jointes, "elle reste", "elles restent"),
                        seule=accord(jointes, "déplacée seule, elle serait dessinée et ouverte "
                                     "avec sa table réunie",
                                     "déplacées seules, elles seraient dessinées et ouvertes "
                                     "avec leur table réunie"),
                        principale=nom_principale, relancer=relancer,
                        deplacee=accord(jointes, "elle sera déplacée", "elles seront déplacées"))
        if occupes:
            portees, archivees = [], []
            for numero, tables in occupes:
                table = tables[:1]
                if len(tables) > 1:
                    portees.append(_("%d (porté par deux tables)", numero))
                elif not table.active:
                    portees.append(_("%d (table archivée)", numero))
                    archivees.append(numero)
                else:
                    portees.append(_("%(numero)d (salle « %(salle)s »)", numero=numero,
                                     salle=table.floor_id.name or "—"))
            phrase += _(" %(numeros)s : %(deja)s par une table à vous ; aucune table n'est créée "
                        "sous %(ce)s (jamais deux tables du même numéro).",
                        numeros=accord(occupes, "Le numéro ", "Les numéros ") + ", ".join(portees),
                        deja=accord(occupes, "déjà porté", "déjà portés"),
                        ce=accord(occupes, "ce numéro", "ces numéros"))
            if archivees:
                phrase += _(" %(tables)s %(numeros)s %(est)s archivée%(s)s (retirée%(s)s sur la "
                            "caisse) : invisible%(s)s sur la caisse comme dans les Plans de salle, "
                            "%(elle)s garde%(nt)s %(son)s numéro. Pour %(l)savoir dans la salle "
                            "« %(nom)s », demandez à AITE de %(la)s réactiver ou de %(lui)s donner "
                            "un autre numéro, puis relancez %(relancer)s.",
                            tables=accord(archivees, "La table", "Les tables"),
                            numeros=plages(archivees), nom=nom, relancer=relancer,
                            est=accord(archivees, "est", "sont"),
                            s="" if len(archivees) == 1 else "s",
                            nt="" if len(archivees) == 1 else "nt",
                            elle=accord(archivees, "elle", "elles"),
                            son=accord(archivees, "son", "leur"),
                            l=accord(archivees, "l'", "les "),
                            la=accord(archivees, "la", "les"),
                            lui=accord(archivees, "lui", "leur"))
        else:
            archivees = []
        manquent = sorted(gardees + [numero for numero, _tables in occupes
                                     if numero not in archivees])
        if manquent:
            phrase += _(" La salle « %(nom)s » n'a donc pas encore %(les)s %(numeros)s : pour "
                        "qu'%(elle)s y %(soit)s, mettez-y vous-même %(votre)s (Point de Vente → "
                        "Configuration → Plans de salle) ou %(donnez)s un autre numéro, puis "
                        "relancez %(relancer)s : %(pose)s alors.",
                        nom=nom, numeros=plages(manquent),
                        les=accord(manquent, "la table", "les tables"),
                        elle=accord(manquent, "elle", "elles"),
                        soit=accord(manquent, "soit", "soient"),
                        votre=accord(manquent, "votre table", "vos tables"),
                        donnez=accord(manquent, "donnez-lui", "donnez-leur"),
                        relancer=relancer,
                        pose=accord(manquent, "le numéro libéré sera posé",
                                    "les numéros libérés seront posés"))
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
                        "Configuration → « Poser la carte Le Messager » (ou la mise à niveau du "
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
