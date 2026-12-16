# -*- coding: utf-8 -*-
"""
Restaurant Le Messager — le plan réel de la salle (63 tables en 7 blocs) et
les écrans de cuisine, tests sans Odoo.

``addons/aite_resto_messager/models/plan_salle.py`` et ``plan_ecrans.py`` sont
des fichiers Python purs, sans import d'Odoo : ils sont chargés tels quels, et
c'est donc le code livré qui est testé, pas une copie.

Lancer : python3 -m unittest discover -s tests/restaurant -p "test_*.py"
"""
import importlib.util
import json
import os
import struct
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
MODULE = os.path.join(HERE, '..', '..', 'addons', 'aite_resto_messager')


def _charger(nom):
    chemin = os.path.join(MODULE, 'models', nom + '.py')
    spec = importlib.util.spec_from_file_location('aite_messager_' + nom, chemin)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module, chemin


plan_salle, CHEMIN_SALLE = _charger('plan_salle')
plan_ecrans, CHEMIN_ECRANS = _charger('plan_ecrans')

# Zone du plan mesurée dans Chrome (16/12/2026, les deux versions d'Odoo 18),
# barre, phrase d'état et légende déduites, salle unique : la plus petite des
# deux versions pour une tablette en paysage de 1 024 × 768 et de 1 280 × 800.
ZONES = {'1024x768': (1024, 633), '1280x800': (1280, 665)}

# Le plan attendu, écrit ici une seconde fois, bloc par bloc, tel que le
# client l'a dessiné : {bloc: rangées de numéros, de gauche à droite et de
# haut en bas}.
DESSIN_DU_CLIENT = {
    'comptoir': [[4, 3, 2, 1]],
    'hall1': [[n] for n in range(17, 4, -1)],
    'bridge': [[18, 19], [21, 20]],
    'hall2': [[n] for n in range(34, 21, -1)],
    'vip2': [[111, 110, 109, 108], [107, 106, 105, 104], [103, 102, 101, 100]],
    'vip1': [[211, 210, 209, 208], [207, 206, 205, 204], [203, 202, 201, 200]],
    'emporter': [[300, 301, 302, 303, 304]],
}
PLACES = {'comptoir': 1, 'hall1': 4, 'bridge': 2, 'hall2': 4, 'vip2': 2, 'vip1': 2, 'emporter': 1}


def _boite(table):
    return (table['position_h'], table['position_v'],
            table['position_h'] + table['width'], table['position_v'] + table['height'])


def _separees(a, b):
    return a[2] <= b[0] or b[2] <= a[0] or a[3] <= b[1] or b[3] <= a[1]


class TestFichiersPurs(unittest.TestCase):

    def test_les_fichiers_ne_dependent_pas_d_odoo(self):
        for chemin in (CHEMIN_SALLE, CHEMIN_ECRANS):
            with open(chemin, encoding='utf-8') as fichier:
                source = fichier.read()
            self.assertNotIn('import odoo', source, chemin)
            self.assertNotIn('from odoo', source, chemin)


class TestPlanReel(unittest.TestCase):

    def setUp(self):
        self.tables = {n: plan_salle.table_du_plan(n) for n in plan_salle.NUMEROS}

    def test_63_tables_les_bons_numeros(self):
        self.assertEqual(plan_salle.NB_TABLES, 63)
        self.assertEqual(list(plan_salle.NUMEROS),
                         list(range(1, 35)) + list(range(100, 112)) + list(range(200, 212))
                         + list(range(300, 305)))
        self.assertEqual(len(set(plan_salle.NUMEROS)), 63, "aucun numéro en double")
        self.assertIsNone(plan_salle.table_du_plan(35))
        self.assertIsNone(plan_salle.table_du_plan(81))
        self.assertIsNone(plan_salle.table_du_plan(0))

    def test_sept_blocs_leurs_noms_et_leurs_places(self):
        self.assertEqual([nom for nom, _places in plan_salle.BLOCS.values()],
                         ["Comptoir", "Hall 1", "Bridge", "Hall 2", "VIP 2", "VIP 1", "À emporter"])
        self.assertEqual({cle: places for cle, (_nom, places) in plan_salle.BLOCS.items()}, PLACES)
        par_bloc = {}
        for numero in plan_salle.NUMEROS:
            par_bloc.setdefault(plan_salle.TABLES[numero][0], []).append(numero)
        self.assertEqual({cle: sorted(n for rangee in rangees for n in rangee)
                          for cle, rangees in DESSIN_DU_CLIENT.items()}, par_bloc)
        self.assertEqual(plan_salle.TABLES[105][0], 'vip2')
        self.assertEqual(plan_salle.TABLES[207][0], 'vip1')
        self.assertEqual(plan_salle.TABLES[300][0], 'emporter')
        for numero, table in self.tables.items():
            self.assertEqual(table['seats'], PLACES[plan_salle.TABLES[numero][0]], numero)
            self.assertEqual(table['shape'], 'square', numero)

    def test_chaque_bloc_est_dessine_comme_sur_le_dessin_du_client(self):
        """Dans chaque bloc : les rangées l'une sous l'autre, et dans une
        rangée les numéros de gauche à droite, comme sur le dessin."""
        for bloc, rangees in DESSIN_DU_CLIENT.items():
            hauts = []
            for rangee in rangees:
                haut = {self.tables[n]['position_v'] for n in rangee}
                self.assertEqual(len(haut), 1, "%s : %r sur une même ligne" % (bloc, rangee))
                hauts.append(haut.pop())
                gauches = [self.tables[n]['position_h'] for n in rangee]
                self.assertEqual(gauches, sorted(gauches), "%s : %r de gauche à droite"
                                 % (bloc, rangee))
                self.assertEqual(len(set(gauches)), len(gauches))
            self.assertEqual(hauts, sorted(hauts), "%s : rangées de haut en bas" % bloc)
            self.assertEqual(len(set(hauts)), len(hauts))

    def test_les_blocs_sont_places_comme_sur_le_dessin_du_client(self):
        """L'entrée du public en haut, le comptoir en bas ; Hall 1 à gauche,
        Hall 2 à droite ; au centre, de haut en bas : À emporter, VIP 1,
        Bridge, VIP 2, Comptoir."""
        def emprise(bloc):
            boites = [_boite(self.tables[n]) for n in plan_salle.NUMEROS
                      if plan_salle.TABLES[n][0] == bloc]
            return (min(b[0] for b in boites), min(b[1] for b in boites),
                    max(b[2] for b in boites), max(b[3] for b in boites))

        blocs = {bloc: emprise(bloc) for bloc in plan_salle.BLOCS}
        centre = ['emporter', 'vip1', 'bridge', 'vip2', 'comptoir']
        for dessus, dessous in zip(centre, centre[1:]):
            self.assertLessEqual(blocs[dessus][3], blocs[dessous][1], (dessus, dessous))
        for bloc in centre:
            self.assertLess(blocs['hall1'][2], blocs[bloc][0], bloc)
            self.assertGreater(blocs['hall2'][0], blocs[bloc][2], bloc)
        # Le Bridge est entre les deux blocs VIP, au milieu.
        self.assertEqual(blocs['bridge'][0] + blocs['bridge'][2],
                         blocs['vip1'][0] + blocs['vip1'][2])
        # Les deux halls sont des colonnes de 13 tables sur toute la hauteur.
        self.assertEqual(blocs['hall1'][1], blocs['hall2'][1])
        self.assertEqual(blocs['hall1'][3], blocs['hall2'][3])

    def test_chaque_table_se_touche_du_doigt(self):
        for numero, table in self.tables.items():
            self.assertGreaterEqual(table['width'], 120, numero)
            self.assertGreaterEqual(table['height'], 41, numero)

    def test_aucune_table_n_en_recouvre_une_autre(self):
        tables = list(self.tables.items())
        for i, (a, ta) in enumerate(tables):
            for b, tb in tables[i + 1:]:
                self.assertTrue(_separees(_boite(ta), _boite(tb)),
                                "les tables %d et %d se recouvrent" % (a, b))
                # Et au moins 4 pixels entre deux tables voisines.
                large = (_boite(ta)[0] - 4, _boite(ta)[1] - 4, _boite(ta)[2] + 4, _boite(ta)[3] + 4)
                self.assertTrue(_separees(large, _boite(tb)),
                                "les tables %d et %d se touchent" % (a, b))

    def test_le_plan_tient_sans_defilement_sur_tablette(self):
        droite = max(_boite(t)[2] for t in self.tables.values())
        bas = max(_boite(t)[3] for t in self.tables.values())
        self.assertEqual((droite, bas), (1016, 621))
        self.assertEqual(plan_salle.EMPRISE, (droite, bas))
        self.assertGreaterEqual(min(_boite(t)[0] for t in self.tables.values()), 8)
        for nom, (largeur, hauteur) in ZONES.items():
            self.assertLessEqual(droite, largeur, nom)
            self.assertLessEqual(bas, hauteur, nom)


class TestNomsDesBlocs(unittest.TestCase):
    """Les noms des blocs, écrits sur l'image de fond de la salle."""

    def test_un_nom_par_bloc_et_l_entree(self):
        textes = [texte for texte, _gauche, _haut in plan_salle.ETIQUETTES]
        for nom, _places in plan_salle.BLOCS.values():
            self.assertIn(nom.upper(), textes)
        self.assertEqual(len(textes), len(plan_salle.BLOCS) + 1)
        self.assertTrue(any("ENTRÉE DU PUBLIC" in texte for texte in textes))

    def test_chaque_nom_est_au_dessus_de_son_bloc_et_ne_touche_aucune_table(self):
        boites = {n: _boite(plan_salle.table_du_plan(n)) for n in plan_salle.NUMEROS}
        for texte, gauche, haut in plan_salle.ETIQUETTES:
            # 9 pixels par lettre : large, pour une police grasse de 12 pixels.
            bande = (gauche, haut, gauche + 9 * len(texte), haut + plan_salle.HAUTEUR_ETIQUETTE)
            self.assertGreaterEqual(haut, 0, texte)
            self.assertLessEqual(bande[2], plan_salle.EMPRISE[0], texte)
            for numero, boite in boites.items():
                self.assertTrue(_separees(bande, boite),
                                "« %s » recouvre la table %d" % (texte, numero))
        hauts = {texte: (gauche, haut) for texte, gauche, haut in plan_salle.ETIQUETTES}
        for cle, (nom, _places) in plan_salle.BLOCS.items():
            du_bloc = [boites[n] for n in plan_salle.NUMEROS if plan_salle.TABLES[n][0] == cle]
            gauche, haut = hauts[nom.upper()]
            self.assertEqual(gauche, min(b[0] for b in du_bloc), nom)
            ecart = min(b[1] for b in du_bloc) - (haut + plan_salle.HAUTEUR_ETIQUETTE)
            self.assertTrue(0 <= ecart <= 4, "%s : %d pixels au-dessus de son bloc" % (nom, ecart))
        # L'entrée du public est tout en haut.
        self.assertEqual(min(haut for _t, _g, haut in plan_salle.ETIQUETTES), 1)

    def test_l_image_livree_a_la_taille_de_l_emprise_du_plan(self):
        """Odoo agrandit la zone qui défile à la taille de l'image de fond :
        elle ne doit jamais dépasser les tables. Lu dans l'en-tête du PNG,
        sans bibliothèque d'images."""
        with open(os.path.join(MODULE, 'data', 'fond_salle.png'), 'rb') as fichier:
            entete = fichier.read(26)
        self.assertEqual(entete[:8], b'\x89PNG\r\n\x1a\n')
        largeur, hauteur, _profondeur, couleur = struct.unpack('>IIBB', entete[16:26])
        self.assertEqual((largeur, hauteur), plan_salle.EMPRISE)
        self.assertEqual(couleur, 6, "PNG en couleurs avec transparence")
        self.assertTrue(os.path.exists(os.path.join(MODULE, 'data', 'fabriquer_fond_salle.py')),
                        "le script qui refait l'image est gardé à côté")


class TestRepriseDes12Tables(unittest.TestCase):
    """Mise à niveau d'une base qui avait reçu la salle de 12 tables."""

    def test_dessin_d_origine(self):
        self.assertEqual(plan_salle.table_d_origine(1),
                         {'shape': 'square', 'seats': 4, 'width': 120, 'height': 120,
                          'position_h': 60, 'position_v': 50})
        self.assertEqual(plan_salle.table_d_origine(6)['shape'], 'round')
        self.assertEqual(plan_salle.table_d_origine(9)['width'], 160)
        self.assertEqual(plan_salle.table_d_origine(12)['position_h'], 60 + 220 * 3)
        self.assertIsNone(plan_salle.table_d_origine(13))
        self.assertIsNone(plan_salle.table_d_origine(0))

    def test_etat_d_une_table(self):
        origine = plan_salle.table_d_origine(5)
        plan = plan_salle.table_du_plan(5)
        self.assertEqual(plan_salle.etat_table(5, origine), 'origine')
        self.assertEqual(plan_salle.etat_table(5, plan), 'plan')
        # Le client l'a touchée : déplacée, agrandie, places, forme.
        for champ, valeur in (('position_h', 333), ('width', 200), ('seats', 8),
                              ('shape', 'square')):
            self.assertEqual(plan_salle.etat_table(5, dict(origine, **{champ: valeur})),
                             'client', champ)
        # Taille d'origine à la place du plan : ce n'est ni l'un ni l'autre.
        a_demi = dict(origine, position_h=plan['position_h'], position_v=plan['position_v'])
        self.assertEqual(plan_salle.etat_table(5, a_demi), 'client')
        # Archivée, rangée dans une autre salle, numéro porté deux fois.
        self.assertEqual(plan_salle.etat_table(5, origine, active=False), 'client')
        self.assertEqual(plan_salle.etat_table(5, origine, dans_la_salle=False), 'client')
        self.assertEqual(plan_salle.etat_table(5, origine, seule=False), 'client')
        # Au-delà de 12, pas de dessin d'origine ; hors du plan, pas de dessin du tout.
        self.assertEqual(plan_salle.etat_table(105, plan_salle.table_d_origine(5)), 'client')
        self.assertEqual(plan_salle.etat_table(50, plan_salle.table_d_origine(4)), 'client')
        # La table 1 qu'Odoo pose d'office avec une salle neuve.
        odoo = {'shape': 'square', 'seats': 1, 'width': 130, 'height': 130,
                'position_h': 100, 'position_v': 100}
        self.assertEqual(plan_salle.etat_table(1, odoo), 'odoo')
        # La table 1 du plan (comptoir, 1 place) n'est pas prise pour celle d'Odoo.
        self.assertEqual(plan_salle.etat_table(1, plan_salle.table_du_plan(1)), 'plan')

    def test_decisions_base_neuve(self):
        for numero in (1, 12, 13, 34, 100, 211, 304):
            self.assertEqual(plan_salle.decision_table(numero, None, False), 'creer')
        self.assertEqual(plan_salle.decision_table(1, 'odoo', False), 'replacer')
        # Une table créée à la main avant la pose reste au client, même si elle
        # ressemble à l'ancien dessin.
        self.assertEqual(plan_salle.decision_table(3, 'origine', False), 'laisser')
        self.assertEqual(plan_salle.decision_table(3, 'client', False), 'laisser')

    def test_decisions_mise_a_niveau(self):
        d = plan_salle.decision_table
        self.assertEqual(d(3, 'origine', True), 'replacer')
        self.assertEqual(d(3, 'client', True), 'laisser')
        self.assertEqual(d(3, 'plan', True), 'laisser')
        self.assertEqual(d(1, 'odoo', True), 'laisser')
        # Supprimée ou renumérotée par le client : elle ne revient pas.
        self.assertEqual(d(11, None, True), 'absente')
        self.assertEqual(d(12, None, True), 'absente')
        # Les autres numéros du plan, jamais reçus : créés.
        for numero in (13, 34, 100, 211, 300, 304):
            self.assertEqual(d(numero, None, True), 'creer')
        # Un numéro déjà porté (table renumérotée par le client) : jamais de doublon.
        self.assertEqual(d(105, 'client', True), 'laisser')

    def test_une_table_n_est_jamais_touchee_deux_fois(self):
        """Après le passage, une table est au plan : plus aucune décision ne
        la modifie."""
        for numero in plan_salle.NUMEROS:
            etat = plan_salle.etat_table(numero, plan_salle.table_du_plan(numero))
            self.assertEqual(etat, 'plan', numero)
            for reprise in (True, False):
                self.assertEqual(plan_salle.decision_table(numero, etat, reprise), 'laisser')

    def test_les_12_tables_d_origine_ne_ressemblent_a_aucune_table_du_plan(self):
        """Sans cela, une table d'origine pourrait être prise pour une table
        déjà replacée."""
        for numero in range(1, 13):
            self.assertNotEqual(plan_salle.table_d_origine(numero),
                                plan_salle.table_du_plan(numero), numero)


def champ(type_='char', comodele=None, requis=False, defaut=False, calcule=False):
    return {'type': type_, 'comodele': comodele, 'requis': requis, 'defaut': defaut,
            'calcule': calcule}


def modele_ecran(**surcharges):
    """Les champs du modèle de l'écran tels que les tests d'Odoo Community
    les montrent, plus les champs techniques d'Odoo."""
    champs = {
        'id': champ('integer', calcule=False),
        'name': champ('char', requis=True),
        'company_id': champ('many2one', 'res.company', requis=True, defaut=True),
        'pos_config_ids': champ('many2many', 'pos.config'),
        'category_ids': champ('many2many', 'pos.category'),
        'stage_ids': champ('one2many', 'pos_preparation_display.stage'),
        'create_uid': champ('many2one', 'res.users'),
        'display_name': champ('char', calcule=True),
    }
    for nom, valeur in surcharges.items():
        if valeur is None:
            champs.pop(nom, None)
        else:
            champs[nom] = valeur
    return champs


class TestPlanEcran(unittest.TestCase):

    def test_quatre_postes(self):
        self.assertEqual(plan_ecrans.POSTES, ('Chaud', 'Pizza', 'Froid', 'Bar'))
        self.assertEqual(plan_ecrans.MODELE_ECRAN, 'pos_preparation_display.display')

    def test_chaque_famille_de_la_carte_a_l_un_des_quatre_postes(self):
        """41 familles : Chaud 15, Pizza 1, Froid 8, Bar 17 ; une sous-famille
        suit toujours le poste de son parent."""
        with open(os.path.join(MODULE, 'data', 'carte_finale.json'), encoding='utf-8') as fichier:
            carte = json.load(fichier)
        compte = {}

        def descendre(noeuds, poste_parent):
            for noeud in noeuds:
                poste = noeud.get('imprimante') or poste_parent
                self.assertIn(poste, plan_ecrans.POSTES, noeud['nom'])
                if poste_parent:
                    self.assertEqual(poste, poste_parent, noeud['nom'])
                compte[poste] = compte.get(poste, 0) + 1
                descendre(noeud['enfants'], poste)

        descendre(carte['arbre'], None)
        self.assertEqual(compte, {'Chaud': 15, 'Pizza': 1, 'Froid': 8, 'Bar': 17})

    def test_modele_attendu(self):
        self.assertEqual(plan_ecrans.plan_ecran(modele_ecran()),
                         ('pos_config_ids', 'category_ids', []))

    def test_champ_des_familles_sous_un_autre_nom(self):
        champs = modele_ecran(category_ids=None,
                              pos_category_ids=champ('many2many', 'pos.category'))
        self.assertEqual(plan_ecrans.plan_ecran(champs),
                         ('pos_config_ids', 'pos_category_ids', []))

    def test_champ_des_familles_absent(self):
        caisses, familles, manques = plan_ecrans.plan_ecran(modele_ecran(category_ids=None))
        self.assertIsNone(familles)
        self.assertEqual(manques, ["les familles de l'écran"])

    def test_lien_vers_la_caisse_absent_ou_d_une_autre_nature(self):
        _c, _f, manques = plan_ecrans.plan_ecran(modele_ecran(pos_config_ids=None))
        self.assertEqual(manques, ["le lien vers la caisse"])
        # Un lien vers UNE seule caisse (many2one) n'est pas ce que nous savons écrire.
        _c, _f, manques = plan_ecrans.plan_ecran(
            modele_ecran(pos_config_ids=champ('many2one', 'pos.config')))
        self.assertEqual(manques, ["le lien vers la caisse"])
        # Un champ calculé ne s'écrit pas.
        _c, _f, manques = plan_ecrans.plan_ecran(
            modele_ecran(pos_config_ids=champ('many2many', 'pos.config', calcule=True)))
        self.assertEqual(manques, ["le lien vers la caisse"])

    def test_deux_champs_possibles_sans_le_nom_attendu(self):
        champs = modele_ecran(category_ids=None,
                              a_ids=champ('many2many', 'pos.category'),
                              b_ids=champ('many2many', 'pos.category'))
        _c, familles, manques = plan_ecrans.plan_ecran(champs)
        self.assertIsNone(familles, "on ne devine pas entre deux champs")
        self.assertEqual(manques, ["les familles de l'écran"])
        # Avec le nom attendu parmi plusieurs : c'est lui.
        champs = modele_ecran(autres_ids=champ('many2many', 'pos.category'))
        self.assertEqual(plan_ecrans.plan_ecran(champs)[1], 'category_ids')

    def test_champ_obligatoire_inconnu(self):
        champs = modele_ecran(mode=champ('selection', requis=True))
        _c, _f, manques = plan_ecrans.plan_ecran(champs)
        self.assertEqual(manques, ["le champ obligatoire « mode », que nous ne connaissons pas"])
        # Obligatoire avec une valeur par défaut, ou calculé : rien à écrire.
        for sur in (champ('selection', requis=True, defaut=True),
                    champ('selection', requis=True, calcule=True)):
            self.assertEqual(plan_ecrans.plan_ecran(modele_ecran(mode=sur))[2], [])

    def test_sans_nom(self):
        _c, _f, manques = plan_ecrans.plan_ecran(modele_ecran(name=None))
        self.assertEqual(manques, ["le nom de l'écran"])

    def test_modele_vide(self):
        caisses, familles, manques = plan_ecrans.plan_ecran({})
        self.assertEqual((caisses, familles), (None, None))
        self.assertEqual(len(manques), 3)


if __name__ == '__main__':
    unittest.main()
