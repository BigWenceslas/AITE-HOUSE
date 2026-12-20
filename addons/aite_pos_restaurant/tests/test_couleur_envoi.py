# -*- coding: utf-8 -*-
"""Une couleur par envoi (demande du Messager du 19/12/2026 : « Il faut aussi
séparer les couleurs. Quand je clique sur J'envoie, la couleur change à
chaque fois, pour qu'on sache qu'il y a une nouvelle commande »).

Ici, ce que le serveur tient : le numéro du dernier envoi de la table
(``pos.order.aite_numero_envoi``), compté à partir de ce qu'il enregistre
déjà (la quantité de préparation de chaque ligne,
``last_order_preparation_change``), jamais deux fois pour un même envoi ; le
réglage de la caisse ; la mise à niveau. Le plan lui-même (les couleurs, deux
tablettes, le groupe, le déplacement, le paiement) est joué par le tour
``AiteCouleurEnvoiTour`` (``TestToursCouleurEnvoi``).
"""
import importlib.util
import json
import os

from lxml import etree

from odoo.tests import tagged

from .common import Addition, RestaurantCommon
from ..models import regles
from ..models.pos_config import AIDE_COULEUR_PAR_ENVOI, phrase_delai


@tagged('post_install', '-at_install', 'aite_pos_restaurant')
class TestCouleurEnvoi(RestaurantCommon):

    def setUp(self):
        super().setUp()
        self.session = self._ouvrir_session()
        self.especes = self.config.payment_method_ids.filtered('is_cash_count')[:1]

    def _ouvrir(self, table=None, personnes=4):
        """Une table ouverte par Awa, enregistrée aussitôt, sans produit."""
        addition = Addition(table or self.table_12, personnes, self.awa)
        return addition, self._commande_caisse(addition, self.awa)

    def _envoyer(self, addition, *produits):
        """Des produits saisis puis « J'envoie » (la caisse note ce qui est
        parti, puis enregistre)."""
        for produit, quantite in produits:
            addition.ajouter(produit, quantite)
        addition.envoyer()
        return self._commande_caisse(addition, self.awa)

    # ------------------------------------------------------------------
    # Le compte
    # ------------------------------------------------------------------

    def test_ouverte_sans_envoi_puis_un_numero_par_envoi(self):
        addition, commande = self._ouvrir()
        self.assertEqual(commande.aite_numero_envoi, 0, "ouverte, rien d'envoyé")
        self._envoyer(addition, (self.castel, 2))
        self.assertEqual(commande.aite_numero_envoi, 1)
        # Un produit saisi, l'écran quitté sans « J'envoie » : rien n'est parti.
        uuid = addition.ajouter(self.poulet, 1)
        self._commande_caisse(addition, self.awa)
        self.assertEqual(commande.aite_numero_envoi, 1)
        # Puis « J'envoie » : 2.
        addition.envoyer()
        self._commande_caisse(addition, self.awa)
        self.assertEqual(commande.aite_numero_envoi, 2)
        # Une unité de plus d'un plat déjà parti : un envoi aussi.
        addition.changer(uuid, 2)
        addition.envoyer()
        self._commande_caisse(addition, self.awa)
        self.assertEqual(commande.aite_numero_envoi, 3)

    def test_le_meme_envoi_ne_compte_qu_une_fois(self):
        """Double toucher, réponse perdue puis nouvel essai, reconnexion après
        une coupure : la même addition arrive deux fois, avec la même
        préparation."""
        addition, commande = self._ouvrir()
        addition.ajouter(self.castel, 1)
        addition.envoyer()
        donnees = json.dumps(addition.preparation)
        self._commande_caisse(addition, self.awa)
        self.assertEqual(commande.aite_numero_envoi, 1)
        for _essai in range(2):
            addition.preparation = json.loads(donnees)
            self._commande_caisse(addition, self.awa)
            self._commande_caisse(addition, self.awa, contexte=False)
        self.assertEqual(commande.aite_numero_envoi, 1)

    def test_un_second_poste_renvoie_sa_copie(self):
        """Un second poste resté sur une copie qui connaît le premier envoi
        renvoie l'addition (écran quitté) : rien ne monte."""
        addition, commande = self._ouvrir()
        self._envoyer(addition, (self.castel, 1))
        copie = Addition(self.table_12, 4, self.awa)
        copie.uuid = addition.uuid
        copie.valeurs = dict(addition.valeurs)
        copie.lignes = {u: dict(l) for u, l in addition.lignes.items()}
        copie.preparation = json.loads(json.dumps(addition.preparation))
        self._envoyer(addition, (self.poulet, 1))
        self.assertEqual(commande.aite_numero_envoi, 2)
        self._commande_caisse(copie, self.moussa)
        self.assertEqual(commande.aite_numero_envoi, 2)

    def test_bon_d_annulation_seul_et_note_seule(self):
        addition, commande = self._ouvrir()
        uuid = addition.ajouter(self.castel, 3)
        addition.envoyer()
        self._commande_caisse(addition, self.awa)
        self.assertEqual(commande.aite_numero_envoi, 1)
        # Annulation d'une unité partie, autorisée par Paul, puis le bon
        # d'annulation (la préparation baisse) : la couleur ne change pas.
        reponse = self.env['pos.order'].with_user(self.compte_caisse).aite_autoriser_annulation(
            [commande.id], [{'uuid': uuid, 'quantite': 1}], '4444',
            self.env['aite.restaurant.motif'].search([], limit=1).id,
            demandeur_id=self.awa.id, demande_uuid='coul-annul-1')
        self.assertNotIn('erreur', reponse)
        addition.changer(uuid, 2)
        addition.envoyer()
        self._commande_caisse(addition, self.awa)
        self.assertEqual(commande.aite_numero_envoi, 1)
        # Une note générale seule : un bon, mais pas une nouvelle commande.
        addition.preparation['generalNote'] = "Sans piment"
        self._commande_caisse(addition, self.awa)
        self.assertEqual(commande.aite_numero_envoi, 1)

    def test_rien_n_est_parti_r29(self):
        """Un autre poste vient d'envoyer : le serveur garde son envoi, plus
        récent, et refuse celui-ci (R29) ; rien ne monte. Le nouvel essai,
        daté après, part et compte une fois."""
        if not hasattr(type(self.env['pos.order']), '_ensure_to_keep_last_preparation_change'):
            self.skipTest("cet Odoo ne contrôle pas la date des envois (rien n'y est refusé)")
        addition, commande = self._ouvrir()
        self._envoyer(addition, (self.castel, 1))
        self.assertEqual(commande.aite_numero_envoi, 1)
        envoi = json.loads(commande.last_order_preparation_change)
        envoi['metadata']['serverDate'] = '2999-01-01 00:00:00'
        commande.write({'last_order_preparation_change': json.dumps(envoi)})
        self._envoyer(addition, (self.poulet, 1))
        self.assertEqual(commande.aite_numero_envoi, 1, "R29 : rien n'est parti")
        # La caisse a repris l'envoi du serveur ; le nouvel essai (« J'envoie »
        # de nouveau), daté après celui de l'autre poste.
        addition.envoyer()
        addition.preparation['metadata']['serverDate'] = '2999-01-01 00:00:01'
        self._commande_caisse(addition, self.awa)
        self.assertEqual(commande.aite_numero_envoi, 2)
        self._commande_caisse(addition, self.awa)
        self.assertEqual(commande.aite_numero_envoi, 2)

    def test_payee_ne_compte_pas(self):
        """Un envoi fait avec le paiement (Odoo envoie ce qui reste en
        validant) : la table est libre, le numéro ne bouge plus."""
        addition, commande = self._ouvrir()
        self._envoyer(addition, (self.castel, 1))
        addition.ajouter(self.poulet, 1)
        addition.envoyer()
        self._commande_caisse(addition, self.carine, etat='paid', payer=self.especes)
        self.assertEqual(commande.state, 'paid')
        self.assertEqual(commande.aite_numero_envoi, 1)

    # ------------------------------------------------------------------
    # La table et ses groupes, les déplacements
    # ------------------------------------------------------------------

    def _groupe(self, origine, nom="12B"):
        groupe = Addition(None, 0, self.awa, nom=nom)
        groupe.valeurs.update(aite_table_groupe_id=self.table_12.id,
                              aite_origine_uuid=origine.uuid, aite_groupe_uuid=groupe.uuid)
        return groupe

    def test_un_groupe_prend_le_numero_suivant_de_sa_table(self):
        addition, table = self._ouvrir()
        self._envoyer(addition, (self.castel, 1))
        self._envoyer(addition, (self.castel, 1))
        self.assertEqual(table.aite_numero_envoi, 2)
        groupe = self._groupe(addition)
        commande = self._envoyer(groupe, (self.poulet, 1))
        self.assertEqual(commande.aite_numero_envoi, 3, "le 3e envoi de la table 12")
        self._envoyer(addition, (self.castel, 1))
        self.assertEqual(table.aite_numero_envoi, 4)
        # Le groupe payé : la table garde son dernier envoi (4).
        self._commande_caisse(groupe, self.carine, etat='paid', payer=self.especes)
        self.assertEqual(table.aite_numero_envoi, 4)
        # Une autre table ne compte que ses propres envois.
        autre, table_7 = self._ouvrir(self.table_7)
        self._envoyer(autre, (self.castel, 1))
        self.assertEqual(table_7.aite_numero_envoi, 1)

    def test_table_liberee_repart_de_un(self):
        addition, table = self._ouvrir()
        self._envoyer(addition, (self.castel, 1))
        self._envoyer(addition, (self.castel, 1))
        self._commande_caisse(addition, self.carine, etat='paid', payer=self.especes)
        suivante, commande = self._ouvrir()
        self.assertEqual(commande.aite_numero_envoi, 0)
        self._envoyer(suivante, (self.poulet, 1))
        self.assertEqual(commande.aite_numero_envoi, 1)

    def test_reunion_et_division_gardent_le_numero(self):
        """Pendant un déplacement, le numéro envoyé par la caisse (celui de
        l'addition d'où viennent les produits) est gardé s'il est plus grand
        et déjà donné dans la session ; jamais en dehors d'un déplacement."""
        source, commande_source = self._ouvrir(self.table_7)
        for _fois in range(3):
            self._envoyer(source, (self.castel, 1))
        self.assertEqual(commande_source.aite_numero_envoi, 3)
        arrivee, commande = self._ouvrir()
        self._envoyer(arrivee, (self.poulet, 1))
        self.assertEqual(commande.aite_numero_envoi, 1)
        # Hors déplacement : ignoré.
        arrivee.valeurs['aite_numero_envoi'] = 3
        self._commande_caisse(arrivee, self.awa)
        self.assertEqual(commande.aite_numero_envoi, 1)
        # Un numéro jamais donné (requête forgée) : ignoré.
        arrivee.valeurs['aite_numero_envoi'] = 40
        self._commande_caisse(arrivee, self.awa, deplacement=True)
        self.assertEqual(commande.aite_numero_envoi, 1)
        # La réunion : le plus grand des deux.
        arrivee.valeurs['aite_numero_envoi'] = 3
        self._commande_caisse(arrivee, self.awa, deplacement=True)
        self.assertEqual(commande.aite_numero_envoi, 3)
        # Jamais plus bas.
        arrivee.valeurs['aite_numero_envoi'] = 1
        self._commande_caisse(arrivee, self.awa, deplacement=True)
        self.assertEqual(commande.aite_numero_envoi, 3)
        # Une part née d'une division : le numéro de l'addition divisée ; ses
        # produits, déjà partis, ne font pas un envoi.
        part = Addition(None, 0, self.awa, nom="12B")
        part.valeurs.update(aite_origine_uuid=arrivee.uuid, aite_groupe_uuid=arrivee.uuid,
                            aite_numero_envoi=3)
        part.ajouter(self.poulet, 1)
        part.envoyer()
        commande_part = self._commande_caisse(part, self.awa, deplacement=True)
        self.assertEqual(commande_part.aite_numero_envoi, 3)

    def test_numero_ecrit_par_le_serveur_seul(self):
        addition, commande = self._ouvrir()
        commande.with_user(self.compte_caisse).write({'aite_numero_envoi': 9})
        self.assertEqual(commande.aite_numero_envoi, 0)
        addition.valeurs['aite_numero_envoi'] = 9
        self._commande_caisse(addition, self.awa)
        self.assertEqual(commande.aite_numero_envoi, 0)

    def test_le_numero_arrive_en_caisse(self):
        """Les autres postes lisent l'addition avec tous ses champs : le
        numéro arrive avec elle (synchronisation d'Odoo)."""
        addition, commande = self._ouvrir()
        self._envoyer(addition, (self.castel, 1))
        champs = self.env['pos.order']._load_pos_data_fields(self.config.id)
        self.assertTrue(not champs or 'aite_numero_envoi' in champs, "pos.order lu avec tous ses champs")
        self.assertEqual(commande.read(champs or None)[0]['aite_numero_envoi'], 1)

    # ------------------------------------------------------------------
    # La mise à niveau
    # ------------------------------------------------------------------

    def test_mise_a_niveau_additions_deja_envoyees(self):
        """Avant 18.0.1.0.24, la colonne n'existait pas : une addition en
        cours dont des produits sont partis prend le numéro 1 ; une table
        ouverte sans envoi et une addition réglée restent à 0."""
        envoyee, commande = self._ouvrir()
        self._envoyer(envoyee, (self.castel, 1))
        _vide, ouverte = self._ouvrir(self.table_7)
        reglee = Addition(None, 0, self.awa, nom="Comptoir")
        reglee.ajouter(self.castel, 1)
        reglee.envoyer()
        payee = self._commande_caisse(reglee, self.carine, etat='paid', payer=self.especes)
        toutes = commande | ouverte | payee
        self.env.cr.execute("UPDATE pos_order SET aite_numero_envoi = 0 WHERE id IN %s",
                            [tuple(toutes.ids)])
        toutes.invalidate_recordset(['aite_numero_envoi'])
        chemin = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'migrations',
                              '18.0.1.0.24', 'post-migrate.py')
        spec = importlib.util.spec_from_file_location('aite_migration_0124', chemin)
        migration = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(migration)
        migration.migrate(self.env.cr, '18.0.1.0.23')
        toutes.invalidate_recordset(['aite_numero_envoi'])
        self.assertEqual(toutes.mapped('aite_numero_envoi'), [1, 0, 0])


@tagged('post_install', '-at_install', 'aite_pos_restaurant')
class TestReglageCouleurEnvoi(RestaurantCommon):

    def test_reglage(self):
        """Décoché d'office (les autres restaurants ne voient aucun
        changement), visible au service à table contrôlé, juste après le délai
        de l'orange ; se change pendant le service ; arrive en caisse."""
        champ = self.env['pos.config']._fields['aite_couleur_par_envoi']
        self.assertEqual(champ.string, "Une couleur par envoi")
        self.assertFalse(self.env['pos.config'].create({'name': "Autre caisse"}).aite_couleur_par_envoi)
        self.assertFalse(self.config.aite_couleur_par_envoi)
        self.assertEqual(champ.help, AIDE_COULEUR_PAR_ENVOI)
        self.assertIn("1er envoi bleu, 2e rose, 3e jaune, 4e vert, 5e vermillon, 6e bleu ciel",
                      champ.help)
        self.assertNotIn('aite_couleur_par_envoi', self.config._get_forbidden_change_fields())
        arch = self.env['res.config.settings'].get_view(view_type='form')['arch']
        vue = etree.fromstring(arch)
        reglage = vue.xpath("//setting[@id='aite_couleur_par_envoi']")
        self.assertEqual(len(reglage), 1)
        self.assertEqual(reglage[0].get('invisible'), 'not pos_aite_mode_restaurant')
        self.assertEqual(reglage[0].get('string'), "Une couleur par envoi")
        self.assertIn("rien n'est parti", reglage[0].get('help'))
        self.assertEqual(len(reglage[0].xpath(".//span[contains(@class, 'badge')]")), 6)
        # La phrase du délai suit le réglage, à l'écran.
        reglages = self.env['res.config.settings'].new({'pos_config_id': self.config.id})
        reglages.pos_aite_delai_alerte = 60
        self.assertIn("passe à l'orange", reglages.pos_aite_phrase_delai)
        reglages.pos_aite_couleur_par_envoi = True
        self.assertIn("prend un cadre noir", reglages.pos_aite_phrase_delai)
        self.assertEqual(reglages.pos_aite_phrase_delai, phrase_delai(60, True))
        self.config.aite_couleur_par_envoi = True
        donnees = self._charger_caisse()
        self.assertTrue(donnees['pos.config']['data'][0]['aite_couleur_par_envoi'])

    def test_palette(self):
        """Six couleurs, les mêmes que la caisse (utils/couleurs.js) et la
        feuille de style."""
        self.assertEqual([c for _nom, c in regles.PALETTE_ENVOIS],
                         ['#0072B2', '#CC79A7', '#F0E442', '#009E73', '#D55E00', '#56B4E9'])
        self.assertEqual([regles.couleur_envoi(n) for n in (0, 1, 6, 7, 13)], [0, 1, 6, 1, 1])
