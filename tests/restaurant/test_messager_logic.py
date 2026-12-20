# -*- coding: utf-8 -*-
"""
Restaurant Le Messager — le plan réel de la salle « Salle » (57 tables en
6 blocs, numérotées 1 à 35 sans 13, VIP des dessins du client du 19/12/2026),
la salle « À emporter » (40 tables, 300 à 339), le passage des anciens
dessins au nouveau, le passage de l'ancienne numérotation (1 à 34) à la nouvelle, celui
des tables 300 à 304 de la salle « Salle » à la salle « À emporter », et les
écrans de cuisine, et les quatre modes de paiement (réponse du client du
18/12/2026 à Q56), tests sans Odoo.

``addons/aite_resto_messager/models/plan_salle.py``, ``plan_ecrans.py`` et
``plan_paiement.py`` sont
des fichiers Python purs, sans import d'Odoo : ils sont chargés tels quels, et
c'est donc le code livré qui est testé, pas une copie.

Lancer : python3 -m unittest discover -s tests/restaurant -p "test_*.py"
"""
import hashlib
import importlib.util
import json
import os
import struct
import tempfile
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
plan_paiement, CHEMIN_PAIEMENT = _charger('plan_paiement')
plan_societe, CHEMIN_SOCIETE_PY = _charger('plan_societe')

# Zone du plan mesurée dans Chrome, barre, rangée des onglets des deux salles
# (avec la phrase d'état) et légende déduites : aite_pos_restaurant
# 18.0.1.0.20, Odoo du client, 18/12/2026 (avec une seule salle, le
# 16/12/2026 : 1 024 × 633 et 1 280 × 665), pour une tablette en paysage de
# 1 024 × 768 et de 1 280 × 800.
ZONES = {'1024x768': (1024, 632), '1280x800': (1280, 662)}

# Le plan attendu, écrit ici une seconde fois, bloc par bloc, tel que le
# client l'a dessiné, sans table 13 (demande du 18/12/2026 : « après 12 c'est
# 14 jusqu'à 35 »), avec les VIP de ses deux dessins du 19/12/2026 (« la
# disposition finale des tables », 18.0.1.0.9 : VIP 1 = 210 209 208 207 /
# 206 205 204 / (espace plus grand) / 203 202 201 200, VIP 2 = 111 110 109
# 108 / 107 106 105 104 / 103 102 101 100) : {bloc: rangées de numéros, de
# gauche à droite et de haut en bas}.
DESSIN_DU_CLIENT = {
    'comptoir': [[4, 3, 2, 1]],
    'hall1': [[n] for n in (18, 17, 16, 15, 14, 12, 11, 10, 9, 8, 7, 6, 5)],
    'bridge': [[19, 20], [22, 21]],
    'hall2': [[n] for n in range(35, 22, -1)],
    'vip2': [[111, 110, 109, 108], [107, 106, 105, 104], [103, 102, 101, 100]],
    'vip1': [[210, 209, 208, 207], [206, 205, 204], [203, 202, 201, 200]],
}
# Les VIP de 18.0.1.0.6 à 18.0.1.0.8 (demandes du 18/12/2026) : VIP 1 =
# 205|204 / 203|202 / 201|200, VIP 2 = 106|105 / 104 103 102 / 101|100.
DESSIN_0106 = dict(
    DESSIN_DU_CLIENT,
    vip2=[[106, 105], [104, 103, 102], [101, 100]],
    vip1=[[205, 204], [203, 202], [201, 200]],
)
# Le plan de 58 tables de 18.0.1.0.4 et 18.0.1.0.5 : VIP de 12 tables en 3
# rangées de 4, halls sans espace.
DESSIN_0105 = dict(
    DESSIN_DU_CLIENT,
    vip2=[[111, 110, 109, 108], [107, 106, 105, 104], [103, 102, 101, 100]],
    vip1=[[211, 210, 209, 208], [207, 206, 205, 204], [203, 202, 201, 200]],
)
# Le même plan tel que le module le posait en 18.0.1.0.2 et 18.0.1.0.3
# (numéros 1 à 34, avec 13) : seuls les halls et le Bridge changent ; le bloc
# « À emporter » (300 à 304) était dans la salle, en haut au centre.
DESSIN_0103 = dict(
    DESSIN_0105,
    hall1=[[n] for n in range(17, 4, -1)],
    bridge=[[18, 19], [21, 20]],
    hall2=[[n] for n in range(34, 21, -1)],
    emporter=[[300, 301, 302, 303, 304]],
)
NUMEROS_ATTENDUS = (list(range(1, 13)) + list(range(14, 36)) + list(range(100, 112))
                    + list(range(200, 211)))
NUMEROS_0106 = (list(range(1, 13)) + list(range(14, 36)) + list(range(100, 107))
                + list(range(200, 206)))
NUMEROS_0105 = (list(range(1, 13)) + list(range(14, 36)) + list(range(100, 112))
                + list(range(200, 212)))
RETIRES = [211]
# Retirées de 18.0.1.0.6 à 18.0.1.0.8 ; remises par les dessins du
# 19/12/2026, sauf la 211.
RETIRES_0106 = list(range(107, 112)) + list(range(206, 212))
REPRIS = list(range(107, 112)) + list(range(206, 211))
# Les numéros de la salle telle que la laissait 18.0.1.0.4 : sans 13, avec le
# bloc « À emporter ».
NUMEROS_0104 = NUMEROS_0105 + list(range(300, 305))
PLACES = {'comptoir': 1, 'hall1': 4, 'bridge': 2, 'hall2': 4, 'vip2': 2, 'vip1': 2}
# La salle « À emporter » telle que le client l'a demandée (18/12/2026 : « au
# moins 30 tables », puis 40, 300 à 339) et telle que nous l'avons dessinée :
# 5 rangées de 8, de gauche à droite puis de haut en bas (18.0.1.0.5 : 30
# tables, 5 rangées de 6).
DESSIN_EMPORTER = [list(range(300 + 8 * r, 308 + 8 * r)) for r in range(5)]
DESSIN_EMPORTER_0105 = [list(range(300 + 6 * r, 306 + 6 * r)) for r in range(5)]


def _boite(table):
    return (table['position_h'], table['position_v'],
            table['position_h'] + table['width'], table['position_v'] + table['height'])


def _separees(a, b):
    return a[2] <= b[0] or b[2] <= a[0] or a[3] <= b[1] or b[3] <= a[1]


class TestFichiersPurs(unittest.TestCase):

    def test_les_fichiers_ne_dependent_pas_d_odoo(self):
        for chemin in (CHEMIN_SALLE, CHEMIN_ECRANS, CHEMIN_PAIEMENT):
            with open(chemin, encoding='utf-8') as fichier:
                source = fichier.read()
            self.assertNotIn('import odoo', source, chemin)
            self.assertNotIn('from odoo', source, chemin)


class TestPlanReel(unittest.TestCase):

    def setUp(self):
        self.tables = {n: plan_salle.table_du_plan(n) for n in plan_salle.NUMEROS}

    def test_57_tables_les_bons_numeros(self):
        self.assertEqual(plan_salle.NB_TABLES, 57)
        self.assertEqual(list(plan_salle.NUMEROS), NUMEROS_ATTENDUS)
        self.assertEqual(len(set(plan_salle.NUMEROS)), 57, "aucun numéro en double")
        self.assertEqual(list(plan_salle.NUMEROS_RETIRES), RETIRES)
        self.assertEqual(list(plan_salle.NUMEROS_RETIRES_0106), RETIRES_0106)
        self.assertEqual(list(plan_salle.NUMEROS_REPRIS), REPRIS)
        self.assertEqual(list(plan_salle.NUMEROS_0106), NUMEROS_0106)
        self.assertFalse(set(plan_salle.NUMEROS) & set(RETIRES))
        for numero in RETIRES:
            self.assertIsNone(plan_salle.table_du_plan(numero), "%d retirée" % numero)
        self.assertNotIn(13, plan_salle.NUMEROS, "aucune table 13")
        self.assertIsNone(plan_salle.table_du_plan(13))
        self.assertIsNotNone(plan_salle.table_du_plan(35))
        self.assertIsNone(plan_salle.table_du_plan(36))
        self.assertIsNone(plan_salle.table_du_plan(81))
        self.assertIsNone(plan_salle.table_du_plan(0))
        for numero in range(300, 340):
            self.assertIsNone(plan_salle.table_du_plan(numero), "les tables à emporter ont leur salle")
        # Par bloc : Hall 1 13, Hall 2 13, VIP 1 11, Bridge 4, VIP 2 12, Comptoir 4.
        par_bloc = {}
        for numero in plan_salle.NUMEROS:
            par_bloc[plan_salle.TABLES[numero][0]] = par_bloc.get(plan_salle.TABLES[numero][0], 0) + 1
        self.assertEqual(par_bloc, {'hall1': 13, 'hall2': 13, 'vip1': 11, 'bridge': 4, 'vip2': 12,
                                    'comptoir': 4})

    def test_six_blocs_leurs_noms_et_leurs_places(self):
        self.assertEqual([nom for nom, _places in plan_salle.BLOCS.values()],
                         ["Comptoir", "Hall 1", "Bridge", "Hall 2", "VIP 2", "VIP 1"])
        self.assertEqual({cle: places for cle, (_nom, places) in plan_salle.BLOCS.items()}, PLACES)
        par_bloc = {}
        for numero in plan_salle.NUMEROS:
            par_bloc.setdefault(plan_salle.TABLES[numero][0], []).append(numero)
        self.assertEqual({cle: sorted(n for rangee in rangees for n in rangee)
                          for cle, rangees in DESSIN_DU_CLIENT.items()}, par_bloc)
        self.assertEqual(plan_salle.TABLES[105][0], 'vip2')
        self.assertEqual(plan_salle.TABLES[205][0], 'vip1')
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
        Hall 2 à droite ; au centre, de haut en bas : VIP 1, Bridge, VIP 2,
        Comptoir (la place de l'ancien bloc « À emporter », en haut, reste
        libre : aucune table n'a bougé)."""
        def emprise(bloc):
            boites = [_boite(self.tables[n]) for n in plan_salle.NUMEROS
                      if plan_salle.TABLES[n][0] == bloc]
            return (min(b[0] for b in boites), min(b[1] for b in boites),
                    max(b[2] for b in boites), max(b[3] for b in boites))

        blocs = {bloc: emprise(bloc) for bloc in plan_salle.BLOCS}
        centre = ['vip1', 'bridge', 'vip2', 'comptoir']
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
        # Les halls perdent un pixel de haut (41 → 40) pour faire place aux
        # espaces entre les groupes de 6 tables.
        for numero, table in self.tables.items():
            self.assertGreaterEqual(table['width'], 120, numero)
            self.assertGreaterEqual(table['height'], 40, numero)

    def test_vip_comme_sur_le_dessin_du_19_12_2026(self):
        """VIP 1 : 210 209 208 207 / 206 205 204 / 203 202 201 200, la rangée
        du milieu à gauche, au centre et à droite, un espace plus grand entre
        elle et la rangée du bas ; VIP 2 : 111 110 109 108 / 107 106 105 104 /
        103 102 101 100. Les rangées de quatre sont sur les quatre colonnes du
        Comptoir (même largeur que lui) ; « VIP 1 » monte avec son bloc,
        « VIP 2 » ne bouge pas."""
        t = self.tables
        comptoir = [t[n]['position_h'] for n in (4, 3, 2, 1)]
        vip1, vip2 = DESSIN_DU_CLIENT['vip1'], DESSIN_DU_CLIENT['vip2']
        for rangee in [vip1[0], vip1[2]] + vip2:
            self.assertEqual([t[n]['position_h'] for n in rangee], comptoir, rangee)
        # La rangée du milieu du VIP 1 : à gauche, au centre, à droite.
        gauche, droite = comptoir[0], comptoir[-1] + t[1]['width']
        self.assertEqual(t[206]['position_h'], gauche)
        self.assertEqual(t[204]['position_h'] + t[204]['width'], droite)
        self.assertAlmostEqual(t[205]['position_h'] + t[205]['width'] / 2,
                               (gauche + droite) / 2, delta=1)
        # L'espace plus grand du VIP 1, entre la rangée du milieu et celle du
        # bas : au moins cinq fois l'écart ordinaire entre deux rangées (celui
        # du VIP 1 en haut, celui du VIP 2), et au moins 20 pixels.
        def ecart(dessus, dessous):
            return t[dessous]['position_v'] - (t[dessus]['position_v'] + t[dessus]['height'])

        ordinaire = ecart(210, 206)
        self.assertEqual(ordinaire, ecart(111, 107))
        self.assertEqual(ordinaire, ecart(107, 103))
        self.assertGreaterEqual(ecart(206, 203), 5 * ordinaire)
        self.assertGreaterEqual(ecart(206, 203), 20)
        # Le Bridge ne bouge pas : la rangée du bas du VIP 1 reste à sa place
        # (même écart avant le nom « BRIDGE » qu'en 18.0.1.0.8).
        self.assertEqual(t[203]['position_v'], plan_salle.table_du_plan_0106(201)['position_v'])
        # Les tables des VIP gardent leur taille (150 × 46).
        self.assertEqual({(t[n]['width'], t[n]['height']) for n in t
                          if plan_salle.TABLES[n][0] in ('vip1', 'vip2')}, {(150, 46)})
        # Les noms : « VIP 1 » 15 pixels au-dessus de sa rangée du haut
        # (comme avant), « VIP 2 » à sa place.
        self.assertIn(("VIP 1", 196, t[210]['position_v'] - 15), plan_salle.ETIQUETTES)
        self.assertIn(("VIP 2", 196, 375), plan_salle.ETIQUETTES)

    def test_un_espace_apres_chaque_groupe_de_6_tables_dans_les_halls(self):
        """En partant du bas : un espace entre 10 et 11 et entre 17 et 18
        (Hall 1), entre 28 et 29 et entre 34 et 35 (Hall 2), au moins deux fois
        l'écart ordinaire entre deux tables."""
        t = self.tables

        def ecart(dessus, dessous):
            return t[dessous]['position_v'] - (t[dessus]['position_v'] + t[dessus]['height'])

        for colonne, groupes in ((DESSIN_DU_CLIENT['hall1'], ((11, 10), (18, 17))),
                                 (DESSIN_DU_CLIENT['hall2'], ((29, 28), (35, 34)))):
            numeros = [r[0] for r in colonne]
            ecarts = {(a, b): ecart(a, b) for a, b in zip(numeros, numeros[1:])}
            ordinaires = {e for paire, e in ecarts.items() if paire not in groupes}
            self.assertEqual(len(ordinaires), 1, ecarts)
            ordinaire = ordinaires.pop()
            self.assertGreaterEqual(ordinaire, 4)
            for paire in groupes:
                self.assertGreaterEqual(ecarts[paire], 2 * ordinaire, paire)
        # Les halls gardent toute la hauteur et leurs tables leur taille.
        for n in (18, 35):
            self.assertEqual(t[n]['position_v'], plan_salle.HAUT_HALL)
        self.assertEqual(plan_salle.HAUT_HALL, 17)
        self.assertEqual({(t[n]['width'], t[n]['height']) for n in plan_salle.NUMEROS
                          if plan_salle.TABLES[n][0] in ('hall1', 'hall2')}, {(150, 40)})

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
        self.assertEqual(min(_boite(t)[1] for t in self.tables.values()), 17)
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

    def test_l_image_n_est_plus_celle_de_18_0_1_0_4(self):
        """L'image livrée jusqu'en 18.0.1.0.4 portait « À EMPORTER » : la
        nouvelle n'a plus ce nom, et l'ancienne est reconnue par son
        empreinte (une salle qui l'a encore reçoit la nouvelle)."""
        textes = [texte for texte, _gauche, _haut in plan_salle.ETIQUETTES]
        self.assertNotIn("À EMPORTER", textes)
        with open(os.path.join(MODULE, 'data', 'fond_salle.png'), 'rb') as fichier:
            empreinte = hashlib.sha256(fichier.read()).hexdigest()
        self.assertNotIn(empreinte, plan_salle.EMPREINTES_FONDS_0104)
        self.assertEqual(len(plan_salle.EMPREINTES_FONDS_0104), 1)
        self.assertEqual(len(plan_salle.EMPREINTES_FONDS_0104[0]), 64)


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
        for numero in (1, 12, 14, 35, 100, 211):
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
        for numero in (14, 35, 100, 211):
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


class TestSans13(unittest.TestCase):
    """18.0.1.0.4 — le client ne veut pas de table 13 : la numérotation passe
    de 1 à 34 à 1 à 35 sans 13. Une base qui avait reçu le plan 18.0.1.0.2
    ou 18.0.1.0.3 est renumérotée à la mise à niveau, sans rien déplacer."""

    def test_l_ancien_dessin_est_garde(self):
        """Le plan 18.0.1.0.3, bloc par bloc, tel qu'il était livré."""
        self.assertEqual(list(plan_salle.NUMEROS_0103),
                         list(range(1, 35)) + list(range(100, 112)) + list(range(200, 212))
                         + list(range(300, 305)))
        for bloc, rangees in DESSIN_0103.items():
            for rangee in rangees:
                for numero in rangee:
                    self.assertEqual(plan_salle.TABLES_0103[numero][0], bloc, numero)
        self.assertEqual(plan_salle.table_du_plan_0103(17)['position_v'], 16, "17 en haut")
        self.assertEqual(plan_salle.table_du_plan_0103(5)['position_v'], 16 + 47 * 12)
        self.assertIsNone(plan_salle.table_du_plan_0103(35))

    def test_meme_place_numero_suivant(self):
        """Chaque table 13 à 34 de l'ancien plan est, à la même place, la
        table du numéro suivant dans le nouveau ; les autres n'ont pas bougé."""
        for numero in range(13, 35):
            self.assertEqual(plan_salle.table_du_plan_0103(numero),
                             plan_salle.table_du_plan_0105(numero + 1), numero)
            self.assertEqual(plan_salle.TABLES_0103[numero][0],
                             plan_salle.TABLES[numero + 1][0], "même bloc : %d" % numero)
        for numero in plan_salle.NUMEROS_0105:
            if numero < 13 or numero > 35:
                self.assertEqual(plan_salle.table_du_plan_0103(numero),
                                 plan_salle.table_du_plan_0105(numero), numero)
        self.assertEqual(plan_salle.A_RENUMEROTER, tuple(range(13, 35)))
        # Mêmes places en tout que le plan de 58 tables (18.0.1.0.4,
        # 18.0.1.0.5), plus l'ancien bloc « À emporter » (qui a, depuis
        # 18.0.1.0.5, sa propre salle).
        self.assertEqual(sorted(list(plan_salle.TABLES_0105.values())
                                + list(plan_salle.TABLES_EMPORTER_0104.values())),
                         sorted(plan_salle.TABLES_0103.values()))

    def test_etat_d_une_table_de_l_ancien_plan(self):
        ancienne = plan_salle.table_du_plan_0103(20)
        self.assertEqual(plan_salle.etat_table(20, ancienne), 'plan_0103')
        # Une fois renumérotée, à la même place, elle est au plan (le Bridge
        # n'a pas bougé depuis), ou au plan de 18.0.1.0.5 (les halls).
        self.assertEqual(plan_salle.etat_table(21, ancienne), 'plan')
        self.assertEqual(plan_salle.etat_table(14, plan_salle.table_du_plan_0103(13)),
                         'plan_0105')
        self.assertEqual(plan_salle.etat_table(13, plan_salle.table_du_plan_0103(13)),
                         'plan_0103')
        # Hors des numéros qui changent, le plan 18.0.1.0.3 est celui de
        # 18.0.1.0.5 : « plan » pour une table restée à la même place dans le
        # nouveau dessin (Comptoir, Bridge, VIP 2, rangée du bas du VIP 1),
        # « plan_0105 » sinon (halls, autres tables du VIP 1, table retirée).
        for numero in (1, 100, 105, 111, 200):
            self.assertEqual(plan_salle.etat_table(numero, plan_salle.table_du_plan_0103(numero)),
                             'plan', numero)
        for numero in (12, 205, 211):
            self.assertEqual(plan_salle.etat_table(numero, plan_salle.table_du_plan_0103(numero)),
                             'plan_0105', numero)
        self.assertIn('plan_0105', plan_salle.ETATS_DU_MODULE)
        # L'ancien bloc « À emporter » : une table du module (elle désigne la
        # salle du module), à faire passer dans la salle « À emporter ».
        self.assertEqual(plan_salle.etat_table(304, plan_salle.table_du_plan_0103(304)),
                         'emporter_0104')
        self.assertIn('emporter_0104', plan_salle.ETATS_DU_MODULE)
        # Déplacée, redimensionnée, archivée, dans une autre salle, en double : au client.
        for champ_, valeur in (('position_h', 9), ('position_v', 17), ('width', 151),
                               ('height', 40), ('seats', 6), ('shape', 'round')):
            self.assertEqual(plan_salle.etat_table(20, dict(ancienne, **{champ_: valeur})),
                             'client', champ_)
        self.assertEqual(plan_salle.etat_table(20, ancienne, active=False), 'client')
        self.assertEqual(plan_salle.etat_table(20, ancienne, dans_la_salle=False), 'client')
        self.assertEqual(plan_salle.etat_table(20, ancienne, seule=False), 'client')
        self.assertIn('plan_0103', plan_salle.ETATS_DU_MODULE)

    def _rejouer(self, occupes, a_faire):
        """Écrit les renumérotations une à une : jamais deux tables du même
        numéro, même un instant. Rend les numéros à la fin."""
        numeros = list(occupes)
        for ancien, nouveau in a_faire:
            self.assertNotIn(nouveau, numeros, "%d → %d : numéro déjà pris" % (ancien, nouveau))
            numeros[numeros.index(ancien)] = nouveau
        self.assertEqual(len(numeros), len(set(numeros)))
        return sorted(numeros)

    def test_tout_intact_du_plus_grand_au_plus_petit(self):
        occupes = list(plan_salle.NUMEROS_0103)
        a_faire, bloquees = plan_salle.renumerotation(set(range(13, 35)), occupes)
        self.assertEqual(bloquees, [])
        self.assertEqual(a_faire, [(n, n + 1) for n in range(34, 12, -1)])
        self.assertEqual(a_faire[0], (34, 35), "34 → 35 d'abord")
        self.assertEqual(self._rejouer(occupes, a_faire), NUMEROS_0104)

    def test_table_du_client_laissee_et_numero_cible_pris(self):
        """La table 20 modifiée par le client garde son numéro : la 19 ne
        peut pas prendre 20, ni la 18 prendre 19… jusqu'à la 13. Les tables
        21 à 34 passent à 22 à 35."""
        occupes = list(plan_salle.NUMEROS_0103)
        intactes = set(range(13, 35)) - {20}
        a_faire, bloquees = plan_salle.renumerotation(intactes, occupes)
        self.assertEqual(a_faire, [(n, n + 1) for n in range(34, 20, -1)])
        self.assertEqual(bloquees, [(n, n + 1) for n in range(19, 12, -1)])
        numeros = self._rejouer(occupes, a_faire)
        self.assertEqual(numeros, sorted(set(range(1, 21)) | set(range(22, 36))
                                         | set(range(100, 112)) | set(range(200, 212))
                                         | set(range(300, 305))))

    def test_numero_35_deja_pris_par_le_client(self):
        occupes = list(plan_salle.NUMEROS_0103) + [35]
        a_faire, bloquees = plan_salle.renumerotation(set(range(13, 35)), occupes)
        self.assertEqual(a_faire, [])
        self.assertEqual(bloquees[0], (34, 35))
        self.assertEqual(len(bloquees), 22)

    def test_tables_supprimees_par_le_client(self):
        """Les tables 34 et 20 supprimées : rien n'est recréé, les autres
        prennent le numéro suivant (la 33 devient 34, la 19 devient 20)."""
        occupes = [n for n in plan_salle.NUMEROS_0103 if n not in (20, 34)]
        intactes = set(range(13, 35)) - {20, 34}
        a_faire, bloquees = plan_salle.renumerotation(intactes, occupes)
        self.assertEqual(bloquees, [])
        self.assertIn((33, 34), a_faire)
        self.assertIn((19, 20), a_faire)
        numeros = self._rejouer(occupes, a_faire)
        self.assertNotIn(13, numeros)
        self.assertNotIn(35, numeros, "la 34 supprimée ne revient pas sous le numéro 35")
        self.assertNotIn(21, numeros, "la 20 supprimée ne revient pas sous le numéro 21")

    def test_une_table_13_du_client_reste(self):
        """La table 13 déplacée par le client garde son numéro (le bilan le
        dit) ; la 14 devient 15 quand même."""
        occupes = list(plan_salle.NUMEROS_0103)
        a_faire, bloquees = plan_salle.renumerotation(set(range(14, 35)), occupes)
        self.assertEqual(bloquees, [])
        self.assertEqual(a_faire[-1], (14, 15))
        self.assertIn(13, self._rejouer(occupes, a_faire))

    def test_hors_des_numeros_qui_changent_rien(self):
        a_faire, bloquees = plan_salle.renumerotation({5, 12, 35, 104}, plan_salle.NUMEROS_0103)
        self.assertEqual((a_faire, bloquees), ([], []))

    def test_rejouee_sur_le_nouveau_plan_rien(self):
        """Une table déjà au nouveau plan n'est jamais « de l'ancien plan » :
        une renumérotation rejouée ne fait rien."""
        intactes = {n for n in range(13, 35)
                    if plan_salle.etat_table(n, plan_salle.table_du_plan(n) or {}) == 'plan_0103'}
        self.assertEqual(intactes, set())

    def test_etat_pour_la_renumerotation(self):
        """Seules la place et la taille comptent : la forme et les places
        assises changées par le client n'empêchent pas la renumérotation
        (elles ne sont pas touchées)."""
        ancienne = plan_salle.table_du_plan_0103(20)
        etat = plan_salle.etat_renumerotation
        self.assertEqual(etat(20, ancienne), 'a_renumeroter')
        self.assertEqual(etat(20, dict(ancienne, seats=6, shape='round')), 'a_renumeroter')
        self.assertEqual(etat(21, ancienne), 'faite', "déjà renumérotée : jamais deux fois")
        self.assertEqual(etat(21, dict(ancienne, seats=6)), 'faite')
        for champ_, valeur in (('position_h', 9), ('position_v', 17), ('width', 151),
                               ('height', 40)):
            self.assertEqual(etat(20, dict(ancienne, **{champ_: valeur})), 'client', champ_)
        self.assertEqual(etat(20, ancienne, active=False), 'client')
        self.assertEqual(etat(20, ancienne, dans_la_salle=False), 'client')
        self.assertEqual(etat(20, ancienne, seule=False), 'client')
        self.assertEqual(etat(35, plan_salle.table_du_plan(35)), 'faite')
        self.assertEqual(etat(5, plan_salle.table_du_plan(5)), 'faite')

    def test_aucune_place_de_l_ancien_plan_n_est_celle_du_meme_numero(self):
        """Pour 13 à 35, la place d'un numéro dans l'ancien plan n'est jamais
        sa place dans le nouveau : une table renumérotée ne peut pas passer
        pour une table à renuméroter (aucun double décalage, même rejouée)."""
        for numero in range(13, 36):
            ancienne = plan_salle.table_du_plan_0103(numero)
            nouvelle = plan_salle.table_du_plan(numero)
            if ancienne and nouvelle:
                self.assertNotEqual(
                    [ancienne[c] for c in plan_salle.CHAMPS_PLACE],
                    [nouvelle[c] for c in plan_salle.CHAMPS_PLACE], numero)
        for numero in range(14, 36):
            self.assertEqual(plan_salle.etat_renumerotation(numero, plan_salle.table_du_plan(numero)),
                             'faite', numero)

    def test_reprise_apres_un_blocage(self):
        """La 34 déplacée par le client bloque les 13 à 33. Le client la
        renumérote 35 : une nouvelle pose finit le travail, sans doublon."""
        occupes = list(plan_salle.NUMEROS_0103)
        a_faire, bloquees = plan_salle.renumerotation(set(range(13, 34)), occupes)
        self.assertEqual(a_faire, [])
        self.assertEqual(plan_salle.obstacles(bloquees), [34])
        occupes[occupes.index(34)] = 35          # le client, à la main
        a_faire, bloquees = plan_salle.renumerotation(set(range(13, 34)), occupes)
        self.assertEqual(bloquees, [])
        self.assertEqual(self._rejouer(occupes, a_faire), NUMEROS_0104)

    def test_obstacles(self):
        self.assertEqual(plan_salle.obstacles([]), [])
        self.assertEqual(plan_salle.obstacles([(n, n + 1) for n in range(34, 12, -1)]), [35])
        # Deux obstacles : la 27 du client et la 20 (archivée).
        bloquees = [(26, 27), (25, 26), (19, 20), (18, 19)]
        self.assertEqual(plan_salle.obstacles(bloquees), [20, 27])

    def test_manquants_et_plages(self):
        self.assertEqual(plan_salle.manquants_sans_13(plan_salle.NUMEROS), [])
        self.assertEqual(plan_salle.manquants_sans_13(plan_salle.NUMEROS_0103), [35])
        self.assertEqual(plan_salle.plages([13, 14, 15, 20, 22, 23]), "13 à 15, 20, 22, 23")
        self.assertEqual(plan_salle.plages(range(14, 27)), "14 à 26")
        self.assertEqual(plan_salle.plages([21]), "21")
        self.assertEqual(plan_salle.plages([]), "")


class TestSalleEmporter(unittest.TestCase):
    """18.0.1.0.5 — demande du client du 18/12/2026 : « le client souhaite
    avoir une deuxième plan avec au moins 30 table pour les emporter ». Une
    deuxième salle, « À emporter » : 300 à 329 ; les tables 300 à 304 de la
    salle « Salle » y passent à la mise à niveau. 18.0.1.0.6 : 40 tables,
    300 à 339, en 5 rangées de 8."""

    def setUp(self):
        self.tables = {n: plan_salle.table_emporter(n) for n in plan_salle.NUMEROS_EMPORTER}

    def test_40_tables_300_a_339_une_place(self):
        self.assertEqual(plan_salle.NOM_SALLE_EMPORTER, "À emporter")
        self.assertEqual(plan_salle.NB_TABLES_EMPORTER, 40)
        self.assertEqual(list(plan_salle.NUMEROS_EMPORTER), list(range(300, 340)))
        self.assertEqual(list(plan_salle.NUMEROS_EMPORTER_0105), list(range(300, 330)))
        self.assertIsNone(plan_salle.table_emporter(299))
        self.assertIsNone(plan_salle.table_emporter(340))
        self.assertIsNone(plan_salle.table_emporter(5))
        for numero, table in self.tables.items():
            self.assertEqual((table['seats'], table['shape']), (1, 'square'), numero)
        # Aucun numéro commun avec la salle « Salle » : 97 numéros distincts.
        self.assertFalse(set(plan_salle.NUMEROS) & set(plan_salle.NUMEROS_EMPORTER))
        self.assertEqual(len(set(plan_salle.NUMEROS) | set(plan_salle.NUMEROS_EMPORTER)), 97)

    def test_l_ancien_dessin_de_30_tables_est_garde(self):
        """18.0.1.0.5 : 5 rangées de 6, 148 × 105 ; chaque place est reconnue
        (``table_emporter_0105``) et différente de la nouvelle, sauf la 300
        (en haut à gauche dans les deux dessins, mais plus étroite)."""
        for r, rangee in enumerate(DESSIN_EMPORTER_0105):
            for c, numero in enumerate(rangee):
                ancienne = plan_salle.table_emporter_0105(numero)
                self.assertEqual((ancienne['position_h'], ancienne['position_v'],
                                  ancienne['width'], ancienne['height']),
                                 (8 + 172 * c, 24 + 123 * r, 148, 105), numero)
                self.assertNotEqual(ancienne, plan_salle.table_emporter(numero), numero)
        self.assertIsNone(plan_salle.table_emporter_0105(330))

    def test_cinq_rangees_de_huit_de_gauche_a_droite_puis_de_haut_en_bas(self):
        hauts = []
        for rangee in DESSIN_EMPORTER:
            haut = {self.tables[n]['position_v'] for n in rangee}
            self.assertEqual(len(haut), 1, rangee)
            hauts.append(haut.pop())
            gauches = [self.tables[n]['position_h'] for n in rangee]
            self.assertEqual(gauches, sorted(set(gauches)), rangee)
        self.assertEqual(hauts, sorted(set(hauts)))
        # 300 en haut à gauche, 339 en bas à droite.
        coins = {n: (t['position_h'], t['position_v']) for n, t in self.tables.items()}
        self.assertEqual(coins[300], min(coins.values()))
        self.assertEqual(coins[339], max(coins.values()))
        # Les colonnes sont les mêmes d'une rangée à l'autre.
        for colonne in range(8):
            self.assertEqual(len({self.tables[r[colonne]]['position_h'] for r in DESSIN_EMPORTER}), 1)

    def test_aucune_table_n_en_recouvre_une_autre_et_toutes_sont_grandes(self):
        tables = list(self.tables.items())
        for i, (a, ta) in enumerate(tables):
            for b, tb in tables[i + 1:]:
                large = (_boite(ta)[0] - 12, _boite(ta)[1] - 12, _boite(ta)[2] + 12,
                         _boite(ta)[3] + 12)
                self.assertTrue(_separees(large, _boite(tb)),
                                "les tables %d et %d sont à moins de 12 pixels" % (a, b))
        # Nettement plus grandes que celles de la salle « Salle » (150 × 46
        # au plus) : plus d'une fois et demie leur surface.
        plus_grande = max(t[3] * t[4] for t in plan_salle.TABLES.values())
        for numero, table in self.tables.items():
            self.assertGreater(table['width'] * table['height'], 1.5 * plus_grande, numero)
            self.assertGreaterEqual(table['height'], 100, numero)

    def test_meme_emprise_que_la_salle(self):
        """Même emprise que la salle « Salle » : la caisse met les deux salles
        à la même échelle, et elles tiennent sans défilement à 1 024 × 768."""
        self.assertEqual(plan_salle.EMPRISE_EMPORTER, plan_salle.EMPRISE)
        self.assertEqual(plan_salle.EMPRISE_EMPORTER, (1016, 621))
        self.assertGreaterEqual(min(_boite(t)[0] for t in self.tables.values()), 8)
        self.assertGreaterEqual(min(_boite(t)[1] for t in self.tables.values()), 8)
        for nom, (largeur, hauteur) in ZONES.items():
            self.assertLessEqual(plan_salle.EMPRISE_EMPORTER[0], largeur, nom)
            self.assertLessEqual(plan_salle.EMPRISE_EMPORTER[1], hauteur, nom)
        # Sur la tablette du Messager en plein écran (zone du plan d'au moins
        # 940 × 380 points avec les onglets des salles), une table fait au
        # moins 65 × 60 points : bien plus qu'un doigt.
        echelle = min(940 / 1016, 380 / 621)
        for numero, table in self.tables.items():
            self.assertGreater(table['width'] * echelle, 65, numero)
            self.assertGreater(table['height'] * echelle, 60, numero)

    def test_l_ancien_bloc_est_garde(self):
        """Le bloc « À emporter » de la salle « Salle » (18.0.1.0.2 à
        18.0.1.0.4) : 300 à 304, en haut au centre, 120 × 46."""
        self.assertEqual(list(plan_salle.NUMEROS_EMPORTER_0104), [300, 301, 302, 303, 304])
        for numero in range(300, 305):
            ancienne = plan_salle.table_emporter_0104(numero)
            self.assertEqual(ancienne, plan_salle.table_du_plan_0103(numero), numero)
            self.assertEqual((ancienne['width'], ancienne['height'], ancienne['position_v']),
                             (120, 46, 30))
            self.assertNotEqual([ancienne[c] for c in plan_salle.CHAMPS_PLACE],
                                [plan_salle.table_emporter(numero)[c]
                                 for c in plan_salle.CHAMPS_PLACE], numero)
        self.assertIsNone(plan_salle.table_emporter_0104(305))
        # Sa place, en haut au centre de la salle, reste libre : elle ne
        # recouvre aucune table de la salle « Salle ».
        for numero in range(300, 305):
            for autre, table in ((n, plan_salle.table_du_plan(n)) for n in plan_salle.NUMEROS):
                self.assertTrue(_separees(_boite(plan_salle.table_emporter_0104(numero)),
                                          _boite(table)), (numero, autre))

    def test_etat_d_une_table(self):
        etat = plan_salle.etat_emporter
        ancienne = plan_salle.table_emporter_0104(302)
        self.assertEqual(etat(302, ancienne), 'a_deplacer')
        # Places et forme changées par le client : elle passe quand même
        # (elles ne sont pas touchées).
        self.assertEqual(etat(302, dict(ancienne, seats=3, shape='round')), 'a_deplacer')
        for champ_, valeur in (('position_h', 9), ('position_v', 31), ('width', 121),
                               ('height', 40)):
            self.assertEqual(etat(302, dict(ancienne, **{champ_: valeur})), 'client', champ_)
        self.assertEqual(etat(302, ancienne, active=False), 'client')
        self.assertEqual(etat(302, ancienne, seule=False), 'client')
        self.assertEqual(etat(302, ancienne, ou='autre'), 'client')
        # Déjà dans la salle « À emporter » : à sa place ou ailleurs.
        self.assertEqual(etat(302, plan_salle.table_emporter(302), ou='emporter'), 'faite')
        self.assertEqual(etat(302, ancienne, ou='emporter'), 'faite')
        self.assertEqual(etat(310, {'position_h': 1}, ou='emporter'), 'faite')
        self.assertEqual(etat(310, plan_salle.table_emporter(310), ou='emporter', active=False),
                         'client')
        # Un numéro 305 à 329 dans la salle « Salle » : une table du client.
        self.assertEqual(etat(310, plan_salle.table_emporter(310)), 'client')
        self.assertEqual(etat(310, plan_salle.table_emporter_0104(300)), 'client')

    def test_base_neuve_tout_est_cree(self):
        a_faire = plan_salle.emporter_a_faire({})
        self.assertEqual(a_faire['creer'], list(range(300, 340)))
        self.assertEqual((a_faire['deplacer'], a_faire['faites'], a_faire['occupes']), ([], [], []))
        self.assertTrue(a_faire['finie'])

    def test_depuis_18_0_1_0_4_les_cinq_passent_les_autres_sont_crees(self):
        etats = {n: 'a_deplacer' for n in range(300, 305)}
        a_faire = plan_salle.emporter_a_faire(etats)
        self.assertEqual(a_faire['deplacer'], [300, 301, 302, 303, 304])
        self.assertEqual(a_faire['creer'], list(range(305, 340)))
        self.assertTrue(a_faire['finie'])
        # Un état « à déplacer » hors des 300 à 304 ne déplace rien.
        self.assertEqual(plan_salle.emporter_a_faire({310: 'a_deplacer'})['occupes'], [310])

    def test_table_du_client_et_numero_pris(self):
        """La 303 déplacée par le client et une table 310 à lui : rien n'est
        touché ni créé sous ces numéros ; la salle n'est pas finie."""
        etats = {n: 'a_deplacer' for n in range(300, 305)}
        etats.update({303: 'client', 310: 'client'})
        a_faire = plan_salle.emporter_a_faire(etats)
        self.assertEqual(a_faire['deplacer'], [300, 301, 302, 304])
        self.assertEqual(a_faire['occupes'], [303, 310])
        self.assertNotIn(310, a_faire['creer'])
        self.assertNotIn(303, a_faire['creer'])
        self.assertEqual(len(a_faire['creer']), 34)
        self.assertFalse(a_faire['finie'])
        # Pose suivante : les autres sont reçues ; le client a renuméroté sa
        # 310 (plus aucune table ne la porte) et mis sa 303 dans la salle.
        recus = set(a_faire['creer'] + a_faire['deplacer'])
        a_faire = plan_salle.emporter_a_faire({303: 'faite'}, recus)
        self.assertEqual((a_faire['creer'], a_faire['faites'], a_faire['deplacer']),
                         ([310], [303], []))
        self.assertTrue(a_faire['finie'])

    def test_table_supprimee(self):
        """Une table 300 à 304 que le client avait supprimée est créée dans
        la salle « À emporter » ; une table reçue puis supprimée par le client
        ne revient pas."""
        etats = {n: 'a_deplacer' for n in (300, 301, 302, 303)}
        self.assertIn(304, plan_salle.emporter_a_faire(etats)['creer'])
        recus = set(range(300, 340))
        a_faire = plan_salle.emporter_a_faire({}, recus)
        self.assertEqual((a_faire['creer'], a_faire['occupes']), ([], []))
        self.assertTrue(a_faire['finie'])
        # Depuis 18.0.1.0.5 : 300 à 329 reçues, 330 à 339 à créer.
        a_faire = plan_salle.emporter_a_faire({n: 'faite' for n in range(300, 330)},
                                              set(range(300, 330)))
        self.assertEqual(a_faire['creer'], list(range(330, 340)))
        self.assertTrue(a_faire['finie'])

    def test_table_reunie_attend(self):
        """Une table 300 à 304 restée à sa place mais réunie à une autre
        table sur la caisse (``parent_id`` d'Odoo 18) n'est pas déplacée
        seule : elle attend, la salle n'est pas finie ; rien n'est créé sous
        son numéro. Les tables séparées : la pose suivante la déplace."""
        etat = plan_salle.etat_emporter
        ancienne = plan_salle.table_emporter_0104(304)
        self.assertEqual(etat(304, ancienne, jointe=True), 'jointe')
        # Réunie mais déjà dans la salle « À emporter », ou modifiée par le
        # client : comme avant.
        self.assertEqual(etat(304, ancienne, ou='emporter', jointe=True), 'faite')
        self.assertEqual(etat(304, dict(ancienne, position_h=9), jointe=True), 'client')
        self.assertEqual(etat(304, ancienne, active=False, jointe=True), 'client')
        etats = {n: 'a_deplacer' for n in range(300, 305)}
        etats.update({301: 'jointe', 304: 'jointe'})
        a_faire = plan_salle.emporter_a_faire(etats)
        self.assertEqual(a_faire['jointes'], [301, 304])
        self.assertEqual(a_faire['deplacer'], [300, 302, 303])
        self.assertEqual(a_faire['occupes'], [])
        self.assertNotIn(301, a_faire['creer'])
        self.assertNotIn(304, a_faire['creer'])
        self.assertFalse(a_faire['finie'])
        recus = set(a_faire['creer'] + a_faire['deplacer'])
        a_faire = plan_salle.emporter_a_faire({301: 'a_deplacer', 304: 'a_deplacer'}, recus)
        self.assertEqual((a_faire['deplacer'], a_faire['creer'], a_faire['jointes']),
                         ([301, 304], [], []))
        self.assertTrue(a_faire['finie'])
        # « jointe » hors des 300 à 304 : un numéro occupé.
        self.assertEqual(plan_salle.emporter_a_faire({310: 'jointe'})['occupes'], [310])

    def test_rejouee_rien(self):
        etats = {n: 'faite' for n in range(300, 340)}
        a_faire = plan_salle.emporter_a_faire(etats)
        self.assertEqual((a_faire['creer'], a_faire['deplacer']), ([], []))
        self.assertEqual(a_faire['faites'], list(range(300, 340)))
        self.assertTrue(a_faire['finie'])


class TestNouveauPlan(unittest.TestCase):
    """18.0.1.0.6 — demandes du client du 18/12/2026 : VIP réduits, un espace
    après chaque groupe de 6 tables dans les halls, tables retirées. Une base
    de 18.0.1.0.5 (58 tables) passe au nouveau dessin à la mise à niveau :
    les tables restées à leur place prennent leur nouvelle place, les tables
    retirées sont archivées, tout d'un coup, et rien tant que la caisse est
    ouverte ou qu'une table à retirer est servie. Depuis 18.0.1.0.9, une telle
    base passe directement aux VIP du 19/12/2026 : seule la 211 est
    retirée."""

    def test_l_ancien_dessin_est_garde(self):
        self.assertEqual(list(plan_salle.NUMEROS_0105), NUMEROS_0105)
        for bloc, rangees in DESSIN_0105.items():
            for rangee in rangees:
                for numero in rangee:
                    self.assertEqual(plan_salle.TABLES_0105[numero][0], bloc, numero)
        self.assertEqual(plan_salle.table_du_plan_0105(17)['position_v'], 16 + 47)
        self.assertEqual(plan_salle.table_du_plan_0105(5)['position_v'], 16 + 47 * 12)
        self.assertEqual(plan_salle.table_du_plan_0105(211)['position_h'], 196)
        self.assertIsNone(plan_salle.table_du_plan_0105(300))
        # Le Comptoir, le Bridge et le VIP 2 (trois rangées de quatre dans
        # les deux dessins) n'ont pas bougé ; les halls, si ; dans le VIP 1,
        # la rangée du bas (203 à 200) est à la même place dans les deux
        # dessins, les autres ont bougé.
        for numero in plan_salle.NUMEROS:
            pareil = plan_salle.table_du_plan(numero) == plan_salle.table_du_plan_0105(numero)
            self.assertEqual(pareil, plan_salle.TABLES[numero][0] in ('comptoir', 'bridge', 'vip2')
                             or numero in (200, 201, 202, 203), numero)

    def test_etat_d_une_table_du_plan(self):
        e = plan_salle.etat_nouveau_plan
        ancienne, nouvelle = plan_salle.table_du_plan_0105(16), plan_salle.table_du_plan(16)
        self.assertEqual(e(16, ancienne), 'a_deplacer')
        self.assertEqual(e(16, nouvelle), 'faite')
        self.assertEqual(e(19, plan_salle.table_du_plan(19)), 'faite')
        # Glissée de quelques pixels : encore à sa place ; d'une place : au client.
        t = plan_salle.TOLERANCE_PORTRAIT
        self.assertEqual(e(16, dict(ancienne, position_h=ancienne['position_h'] + t)), 'a_deplacer')
        self.assertEqual(e(16, dict(ancienne, position_v=ancienne['position_v'] - 3.5)),
                         'a_deplacer')
        self.assertEqual(e(16, dict(ancienne, position_v=ancienne['position_v'] + 47)), 'client')
        self.assertEqual(e(16, dict(ancienne, width=100)), 'client')
        # La forme et les places assises ne comptent pas.
        self.assertEqual(e(16, dict(ancienne, shape='round', seats=8)), 'a_deplacer')
        self.assertEqual(e(16, ancienne, active=False), 'client')
        self.assertEqual(e(16, ancienne, dans_la_salle=False), 'client')
        self.assertEqual(e(16, ancienne, seule=False), 'client')
        self.assertEqual(e(211, plan_salle.table_du_plan_0105(211)), 'client', "retirée")
        # 206 à 210 : sur le plan du moment, elles passent à leur nouvelle
        # place ; 107 à 111 y sont déjà (le VIP 2 n'a pas bougé).
        self.assertEqual(e(208, plan_salle.table_du_plan_0105(208)), 'a_deplacer')
        self.assertEqual(e(108, plan_salle.table_du_plan_0105(108)), 'faite')
        # La salle « À emporter ».
        self.assertEqual(e(310, plan_salle.table_emporter_0105(310), salle='emporter'),
                         'a_deplacer')
        self.assertEqual(e(310, plan_salle.table_emporter(310), salle='emporter'), 'faite')
        self.assertEqual(e(335, plan_salle.table_emporter(335), salle='emporter'), 'faite')
        self.assertEqual(e(310, dict(plan_salle.table_emporter_0105(310), position_h=900),
                           salle='emporter'), 'client')
        self.assertEqual(e(340, plan_salle.table_emporter(339), salle='emporter'), 'client')

    def test_etat_d_une_table_retiree(self):
        e = plan_salle.etat_retrait
        ancienne = plan_salle.table_du_plan_0105(211)
        self.assertEqual(e(211, ancienne), 'a_archiver')
        self.assertEqual(e(211, ancienne, en_service=True), 'en_service')
        self.assertEqual(e(211, ancienne, active=False), 'faite')
        self.assertEqual(e(211, ancienne, active=False, en_service=True), 'faite')
        self.assertEqual(e(211, dict(ancienne, position_h=ancienne['position_h'] + 4)),
                         'a_archiver')
        # Déplacée par le client : il s'en sert peut-être, jamais archivée.
        self.assertEqual(e(211, dict(ancienne, position_h=500)), 'client')
        self.assertEqual(e(211, dict(ancienne, position_h=500), en_service=True), 'client')
        self.assertEqual(e(211, ancienne, dans_la_salle=False), 'client')
        self.assertEqual(e(211, ancienne, seule=False), 'client')

    def _places(self, etat='a_deplacer'):
        return {n: ('faite' if plan_salle.table_du_plan(n) == plan_salle.table_du_plan_0105(n)
                    else etat) for n in plan_salle.NUMEROS}

    def test_base_intacte_caisse_fermee(self):
        a_faire = plan_salle.nouveau_plan_a_faire(
            self._places(), {n: 'a_archiver' for n in RETIRES})
        self.assertFalse(a_faire['attente'])
        self.assertTrue(a_faire['finie'])
        self.assertEqual(len(a_faire['deplacer']) + len(a_faire['faites']), 57)
        self.assertEqual(len(a_faire['faites']), 24,
                         "Comptoir, Bridge, 100 à 111 et 200 à 203")
        self.assertEqual(a_faire['archiver'], RETIRES)
        self.assertEqual((a_faire['client'], a_faire['en_service'], a_faire['gardees']),
                         ([], [], []))

    def test_caisse_ouverte_rien(self):
        a_faire = plan_salle.nouveau_plan_a_faire(
            self._places(), {n: 'a_archiver' for n in RETIRES}, caisse_ouverte=True)
        self.assertTrue(a_faire['attente'])
        self.assertFalse(a_faire['finie'])
        self.assertEqual((a_faire['deplacer'], a_faire['archiver']), ([], []))

    def test_table_211_servie_rien_meme_caisse_fermee(self):
        retraits = {n: 'a_archiver' for n in RETIRES}
        retraits[211] = 'en_service'
        a_faire = plan_salle.nouveau_plan_a_faire(self._places(), retraits)
        self.assertTrue(a_faire['attente'])
        self.assertEqual((a_faire['deplacer'], a_faire['archiver'], a_faire['en_service']),
                         ([], [], [211]))
        # Encaissée : tout d'un coup.
        retraits[211] = 'a_archiver'
        a_faire = plan_salle.nouveau_plan_a_faire(self._places(), retraits)
        self.assertFalse(a_faire['attente'])
        self.assertEqual(a_faire['archiver'], RETIRES)

    def test_tables_du_client_n_empechent_rien(self):
        places = self._places()
        places[15] = 'client'
        del places[16]      # supprimée par le client
        retraits = {211: 'client'}
        a_faire = plan_salle.nouveau_plan_a_faire(places, retraits)
        self.assertFalse(a_faire['attente'])
        self.assertTrue(a_faire['finie'])
        self.assertEqual(a_faire['client'], [15])
        self.assertNotIn(16, a_faire['deplacer'] + a_faire['faites'] + a_faire['client'])
        self.assertEqual(a_faire['gardees'], [211])
        self.assertEqual(a_faire['archivees'], [])
        self.assertNotIn(211, a_faire['archiver'])
        # Déjà archivée, ou absente : rien à faire.
        for etat in ('faite', None):
            a_faire = plan_salle.nouveau_plan_a_faire(places, {211: etat})
            self.assertEqual((a_faire['archivees'], a_faire['archiver'], a_faire['gardees']),
                             ([211], [], []), etat)

    def test_rejouee_rien(self):
        a_faire = plan_salle.nouveau_plan_a_faire(
            self._places('faite'), {n: 'faite' for n in RETIRES}, caisse_ouverte=True)
        self.assertFalse(a_faire['attente'], "rien à faire : la caisse ouverte n'y change rien")
        self.assertTrue(a_faire['finie'])
        self.assertEqual((a_faire['deplacer'], a_faire['archiver']), ([], []))

    def test_le_nouveau_plan_ne_recouvre_aucune_table_retiree_du_client(self):
        """Les tables retirées, à leur place de 18.0.1.0.5, seraient sous les
        tables du nouveau plan : c'est pourquoi elles sont archivées en même
        temps que les autres bougent, jamais avant ni après."""
        recouvertes = [r for r in RETIRES if any(
            not _separees(_boite(plan_salle.table_du_plan_0105(r)), _boite(plan_salle.table_du_plan(n)))
            for n in plan_salle.NUMEROS)]
        self.assertTrue(recouvertes)

    def test_anciens_dessins_portrait_gardes(self):
        """Le dessin portrait de la première version de 18.0.1.0.6 (non
        livrée) est reconnu et remplacé : ses places, son image."""
        self.assertIn(plan_salle.PORTRAIT_0105, plan_salle.PORTRAITS_ANCIENS)
        self.assertIn(plan_salle.PORTRAIT_0106, plan_salle.PORTRAITS_ANCIENS)
        self.assertIn(plan_salle.PORTRAIT_EMPORTER_0105, plan_salle.PORTRAITS_EMPORTER_ANCIENS)
        self.assertEqual(sorted(plan_salle.PORTRAIT_0105), NUMEROS_0105)
        self.assertEqual(sorted(plan_salle.PORTRAIT_EMPORTER_0105), list(range(300, 330)))
        self.assertEqual(plan_salle.PORTRAIT_EMPORTER_0105[300], (6, 16, 106, 119))
        self.assertEqual(plan_salle.PORTRAIT_0105[18], (6, 24, 120, 54))
        self.assertIn('e1253c47e750dfff21c7cab49dce203f175acad33afd6d4b838260c69ad749a7',
                      plan_salle.EMPREINTES_FOND_PORTRAIT_ANCIENNES)
        e = plan_salle.etat_portrait
        for numero in (18, 205, 104):
            self.assertEqual(e(numero, plan_salle.table_du_plan(numero),
                               plan_salle.PORTRAIT_0105[numero], True), 'a_poser', numero)
        self.assertEqual(e(320, plan_salle.table_emporter(320),
                           plan_salle.PORTRAIT_EMPORTER_0105[320], True, 'emporter'), 'a_poser')
        # Le Comptoir : même place en paysage, mais pas la même en portrait
        # (18.0.1.0.6 : 5 pixels plus bas, son nom passe au-dessus de la
        # pastille rouge ; 18.0.1.0.9 : les VIP sur quatre colonnes, neuf
        # rangées au milieu) : reposé.
        self.assertEqual(plan_salle.TABLES_0105[1], plan_salle.TABLES[1])
        self.assertEqual(plan_salle.PORTRAIT_0105[1], (386, 728, 74, 67))
        self.assertEqual(plan_salle.PORTRAIT[1], (386, 729, 74, 64))
        self.assertEqual(e(1, plan_salle.table_du_plan(1), plan_salle.PORTRAIT_0105[1], True),
                         'a_poser')
        self.assertEqual(e(1, plan_salle.table_du_plan(1), plan_salle.PORTRAIT[1], True), 'faite')


class TestPlanVip(unittest.TestCase):
    """18.0.1.0.9 — deux dessins à la main du client du 19/12/2026 (« la
    disposition finale des tables ») : VIP 1 de 11 tables (4 / 3 / 4), VIP 2
    de 12 (trois rangées de quatre). Une base de 18.0.1.0.6 à 18.0.1.0.8 (47
    tables) passe au nouveau plan (57 tables) à la mise à niveau : les
    tables des VIP restées à leur place prennent leur nouvelle place, 107 à
    111 et 206 à 210 reviennent (la table archivée de ce numéro est
    réactivée, sinon créée), tout d'un coup, et rien tant que la caisse est
    ouverte ; aucune table n'est archivée, la 211 reste archivée."""

    def test_l_ancien_dessin_de_47_tables_est_garde(self):
        self.assertEqual(list(plan_salle.NUMEROS_0106), NUMEROS_0106)
        for bloc, rangees in DESSIN_0106.items():
            hauts = []
            for rangee in rangees:
                self.assertEqual(len({plan_salle.TABLES_0106[n][2] for n in rangee}), 1, rangee)
                hauts.append(plan_salle.TABLES_0106[rangee[0]][2])
                gauches = [plan_salle.TABLES_0106[n][1] for n in rangee]
                self.assertEqual(gauches, sorted(set(gauches)), rangee)
                for numero in rangee:
                    self.assertEqual(plan_salle.TABLES_0106[numero][0], bloc, numero)
            self.assertEqual(hauts, sorted(set(hauts)), bloc)
        self.assertEqual(plan_salle.table_du_plan_0106(205)['position_h'], 196)
        self.assertEqual(plan_salle.table_du_plan_0106(103)['position_h'], 437)
        self.assertIsNone(plan_salle.table_du_plan_0106(107))
        self.assertIsNone(plan_salle.table_du_plan_0106(300))
        # Les halls, le Bridge et le Comptoir n'ont pas bougé ; dans les VIP,
        # seules 200 et 100 sont à la même place dans les deux dessins.
        for numero in plan_salle.NUMEROS_0106:
            pareil = plan_salle.table_du_plan(numero) == plan_salle.table_du_plan_0106(numero)
            self.assertEqual(pareil, plan_salle.TABLES[numero][0] not in ('vip1', 'vip2')
                             or numero in (100, 200), numero)
        # Une table de ce dessin est une table du module.
        self.assertEqual(plan_salle.etat_table(205, plan_salle.table_du_plan_0106(205)),
                         'plan_0106')
        self.assertIn('plan_0106', plan_salle.ETATS_DU_MODULE)

    def test_le_dessin_portrait_de_47_tables_est_garde(self):
        """Le dessin portrait livré de 18.0.1.0.6 à 18.0.1.0.8 est reconnu
        (une table qui le porte reçoit le nouveau), son image aussi."""
        self.assertEqual(sorted(plan_salle.PORTRAIT_0106), NUMEROS_0106)
        self.assertEqual(plan_salle.PORTRAIT_0106[205], (140, 44, 101, 67))
        self.assertEqual(plan_salle.PORTRAIT_0106[1], (386, 733, 74, 67))
        self.assertIn('3648d14900f28ddfcd485941140569a879ac1d2d835548597cfba1fd45fa228b',
                      plan_salle.EMPREINTES_FOND_PORTRAIT_ANCIENNES)
        e = plan_salle.etat_portrait
        # Le Bridge et le Comptoir n'ont pas bougé en paysage, mais bien en
        # portrait : reposés ; les halls n'ont bougé nulle part : faits.
        for numero in (1, 19, 22):
            self.assertNotEqual(plan_salle.PORTRAIT[numero], plan_salle.PORTRAIT_0106[numero])
            self.assertEqual(e(numero, plan_salle.table_du_plan(numero),
                               plan_salle.PORTRAIT_0106[numero], True), 'a_poser', numero)
        for numero in (5, 18, 35):
            self.assertEqual(plan_salle.PORTRAIT[numero], plan_salle.PORTRAIT_0106[numero])
            self.assertEqual(e(numero, plan_salle.table_du_plan(numero),
                               plan_salle.PORTRAIT_0106[numero], True), 'faite', numero)
        # Une table des VIP mise à sa nouvelle place : sa référence ne vaut
        # plus, sa place portrait est reposée.
        self.assertEqual(e(205, plan_salle.table_du_plan(205), plan_salle.PORTRAIT_0106[205],
                           False), 'a_poser')

    def test_etat_d_une_table(self):
        e = plan_salle.etat_plan_vip
        ancienne, nouvelle = plan_salle.table_du_plan_0106(205), plan_salle.table_du_plan(205)
        self.assertEqual(e(205, ancienne), 'a_deplacer')
        self.assertEqual(e(205, nouvelle), 'faite')
        t = plan_salle.TOLERANCE_PORTRAIT
        self.assertEqual(e(205, dict(ancienne, position_h=ancienne['position_h'] + t)),
                         'a_deplacer')
        self.assertEqual(e(205, dict(ancienne, position_h=ancienne['position_h'] + t + 1)),
                         'client')
        self.assertEqual(e(205, dict(ancienne, width=200)), 'client')
        # La forme et les places assises ne comptent pas.
        self.assertEqual(e(205, dict(ancienne, shape='round', seats=6)), 'a_deplacer')
        self.assertEqual(e(205, ancienne, dans_la_salle=False), 'client')
        self.assertEqual(e(205, ancienne, seule=False), 'client')
        self.assertEqual(e(205, ancienne, active=False), 'client')
        # Même place dans les deux dessins (200, halls) : faite, même glissée
        # de quelques pixels (elle n'est pas « recalée »).
        self.assertEqual(e(200, plan_salle.table_du_plan_0106(200)), 'faite')
        deux_cents = plan_salle.table_du_plan_0106(200)
        self.assertEqual(e(200, dict(deux_cents, position_h=deux_cents['position_h'] + 4)),
                         'faite')
        seize = plan_salle.table_du_plan(16)
        self.assertEqual(e(16, dict(seize, position_v=seize['position_v'] + 3)), 'faite')
        self.assertEqual(e(16, dict(seize, position_v=seize['position_v'] + 30)), 'client')
        # 107 à 111, 206 à 210 : à leur nouvelle place, faites (pour 107 à
        # 111, c'est aussi leur place de 18.0.1.0.5) ; ailleurs, au client
        # (posées par lui), même à leur place de 18.0.1.0.5.
        self.assertEqual(e(107, plan_salle.table_du_plan(107)), 'faite')
        self.assertEqual(e(107, plan_salle.table_du_plan_0105(107)), 'faite')
        self.assertEqual(e(207, plan_salle.table_du_plan_0105(207)), 'client')
        self.assertEqual(e(207, dict(plan_salle.table_du_plan(207), position_h=900)), 'client')
        # Hors du plan.
        self.assertEqual(e(211, plan_salle.table_du_plan_0105(211)), 'client')
        self.assertEqual(e(300, plan_salle.table_emporter(300)), 'client')

    def _places_0106(self, etat='a_deplacer'):
        """Une base de 18.0.1.0.6 à 18.0.1.0.8 intacte : chaque table du plan
        de 47 tables à sa place."""
        return {n: ('faite' if plan_salle.table_du_plan(n) == plan_salle.table_du_plan_0106(n)
                    else etat) for n in plan_salle.NUMEROS_0106}

    def test_base_venue_de_18_0_1_0_5_caisse_fermee(self):
        """Les tables 107 à 111 et 206 à 210 archivées par 18.0.1.0.6 :
        réactivées (jamais recréées) ; les 11 tables des VIP qui changent de
        place, déplacées ; rien n'est archivé (la 211 reste archivée)."""
        a_faire = plan_salle.plan_vip_a_faire(self._places_0106(), RETIRES_0106)
        self.assertFalse(a_faire['attente'])
        self.assertTrue(a_faire['finie'])
        self.assertEqual(a_faire['deplacer'],
                         [101, 102, 103, 104, 105, 106, 201, 202, 203, 204, 205])
        self.assertEqual(a_faire['reactiver'], REPRIS)
        self.assertEqual(a_faire['creer'], [])
        self.assertEqual(len(a_faire['faites']), 36)
        self.assertNotIn(211, a_faire['reactiver'] + a_faire['creer'] + a_faire['faites'])
        self.assertEqual((a_faire['client'], a_faire['absentes']), ([], []))
        self.assertNotIn('archiver', a_faire)

    def test_base_installee_en_18_0_1_0_6_ou_apres(self):
        """Aucune table 107 à 111, 206 à 210 dans la base : créées."""
        a_faire = plan_salle.plan_vip_a_faire(self._places_0106(), [])
        self.assertEqual(a_faire['creer'], REPRIS)
        self.assertEqual(a_faire['reactiver'], [])
        # Une seule archivée (la 108, par le client) : celle-là est reprise,
        # les autres créées.
        a_faire = plan_salle.plan_vip_a_faire(self._places_0106(), [108])
        self.assertEqual(a_faire['reactiver'], [108])
        self.assertEqual(a_faire['creer'], [107, 109, 110, 111, 206, 207, 208, 209, 210])

    def test_caisse_ouverte_rien(self):
        a_faire = plan_salle.plan_vip_a_faire(self._places_0106(), RETIRES_0106,
                                              caisse_ouverte=True)
        self.assertTrue(a_faire['attente'])
        self.assertFalse(a_faire['finie'])
        self.assertEqual((a_faire['deplacer'], a_faire['reactiver'], a_faire['creer']),
                         ([], [], []))
        self.assertEqual(len(a_faire['prevues']), 21, "dit dans le bilan")

    def test_rejouee_rien_meme_caisse_ouverte(self):
        places = {n: 'faite' for n in plan_salle.NUMEROS}
        a_faire = plan_salle.plan_vip_a_faire(places, RETIRES, caisse_ouverte=True)
        self.assertFalse(a_faire['attente'])
        self.assertTrue(a_faire['finie'])
        self.assertEqual((a_faire['deplacer'], a_faire['reactiver'], a_faire['creer'],
                          a_faire['prevues']), ([], [], [], []))

    def test_tables_du_client_n_empechent_rien(self):
        """La 105 déplacée par le client, une 107 qu'il a posée lui-même, la
        16 qu'il a archivée : jamais touchées, rien n'est recréé en double ;
        le reste est fait."""
        places = self._places_0106()
        places[105] = 'client'
        places[107] = 'client'
        del places[16]
        a_faire = plan_salle.plan_vip_a_faire(places, RETIRES_0106 + [16])
        self.assertFalse(a_faire['attente'])
        self.assertEqual(a_faire['client'], [105, 107])
        self.assertEqual(a_faire['absentes'], [16], "une table archivée par le client ne revient pas")
        self.assertEqual(a_faire['reactiver'], [108, 109, 110, 111, 206, 207, 208, 209, 210])
        self.assertNotIn(105, a_faire['deplacer'])

    def test_table_archivee_a_reprendre(self):
        choisir = plan_salle.table_archivee_a_reprendre
        a_sa_place = plan_salle.table_du_plan_0105(107)
        ailleurs = dict(a_sa_place, position_h=900)
        self.assertIsNone(choisir([]))
        self.assertEqual(choisir([(4, 107, ailleurs, True)]), 4)
        # La salle du module d'abord, puis la place de 18.0.1.0.5, puis la
        # plus récente.
        self.assertEqual(choisir([(4, 107, a_sa_place, False), (9, 107, ailleurs, True)]), 9)
        self.assertEqual(choisir([(4, 107, a_sa_place, True), (9, 107, ailleurs, True)]), 4)
        self.assertEqual(choisir([(4, 107, ailleurs, True), (9, 107, ailleurs, True)]), 9)

    def test_le_nouveau_plan_tient_dans_la_largeur(self):
        """Quatre tables par rangée, entre les deux halls, sans toucher
        aucune autre table, dans l'emprise inchangée (1 016 × 621)."""
        t = plan_salle.TABLES
        vip = [n for n in plan_salle.NUMEROS if t[n][0] in ('vip1', 'vip2')]
        droite_hall1 = t[18][1] + t[18][3]
        gauche_hall2 = t[35][1]
        for n in vip:
            self.assertGreater(t[n][1], droite_hall1, n)
            self.assertLess(t[n][1] + t[n][3], gauche_hall2, n)
        self.assertEqual(plan_salle.EMPRISE, (1016, 621))
        self.assertEqual(plan_salle.EMPRISE, plan_salle._emprise(plan_salle.TABLES_0106))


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


# La place du plan sur la tablette du Messager (Lenovo Tab 3 8 Plus, 8 pouces,
# 1 920 × 1 200, 2 pixels de l'écran par point) tenue en portrait, mesurée
# dans Chrome avec les deux salles (barre, rangée des onglets et légende
# déduites ; 18/12/2026) : en plein écran (600 × 960) et avec les barres
# d'Android et de Chrome (600 × 830).
ZONES_PORTRAIT = {'600x960': (600, 803), '600x830': (600, 673)}
# Un point de la tablette en millimètres : 25,4 / (2 264 pixels / 8 pouces) × 2.
MM_PAR_POINT = 25.4 / ((1920 ** 2 + 1200 ** 2) ** 0.5 / 8) * 2


def _boite_p(place):
    gauche, haut, largeur, hauteur = place
    return (gauche, haut, gauche + largeur, haut + hauteur)


def _echelle(zone, cadre=None):
    cadre = cadre or plan_salle.CADRE_PORTRAIT
    return min(zone[0] / cadre[0], zone[1] / cadre[1], 1.5)


class TestDessinPortrait(unittest.TestCase):
    """Le dessin portrait (demande du client du 18/12/2026 : tablette tenue
    en portrait, « trop d'espace vide et les tables sont trop petites »)."""

    def test_memes_tables_memes_numeros(self):
        self.assertEqual(sorted(plan_salle.PORTRAIT), list(plan_salle.NUMEROS))
        self.assertEqual(sorted(plan_salle.PORTRAIT_EMPORTER), list(plan_salle.NUMEROS_EMPORTER))
        self.assertIsNone(plan_salle.place_portrait(13))
        self.assertIsNone(plan_salle.place_portrait(300))
        self.assertIsNone(plan_salle.place_portrait(5, 'emporter'))
        self.assertEqual(plan_salle.place_portrait(18), plan_salle.PORTRAIT[18])
        self.assertEqual(plan_salle.place_portrait(329, 'emporter'), plan_salle.PORTRAIT_EMPORTER[329])

    def test_dans_le_cadre_sans_chevauchement(self):
        largeur, hauteur = plan_salle.CADRE_PORTRAIT
        for nom, places in (("Salle", plan_salle.PORTRAIT), ("À emporter", plan_salle.PORTRAIT_EMPORTER)):
            boites = {n: _boite_p(p) for n, p in places.items()}
            for numero, b in boites.items():
                self.assertGreaterEqual(b[0], 4, (nom, numero))
                self.assertGreaterEqual(b[1], 4, (nom, numero))
                # 16 pixels à droite : la pastille rouge, à cheval sur le coin, reste à
                # l'écran ; une table basse (au moins 120 de large, moins de 56 de haut)
                # l'a dans la table : 6 pixels suffisent.
                basse = places[numero][2] >= 120 and places[numero][3] < 56
                self.assertLessEqual(b[2], largeur - (6 if basse else 16), (nom, numero))
                self.assertLessEqual(b[3], hauteur, (nom, numero))
            liste = list(boites.items())
            for i, (a, ba) in enumerate(liste):
                for c, bc in liste[i + 1:]:
                    large = (ba[0] - 6, ba[1] - 6, ba[2] + 6, ba[3] + 6)
                    self.assertTrue(_separees(large, bc),
                                    "%s : les tables %d et %d sont à moins de 6 pixels" % (nom, a, c))

    def test_meme_organisation_que_le_dessin_du_client(self):
        """Les halls en colonne, à gauche et à droite ; au milieu, de haut en
        bas, VIP 1, Bridge, VIP 2, Comptoir ; dans chaque bloc, les rangées
        et les colonnes du dessin paysage, dans le même ordre."""
        p = plan_salle.PORTRAIT
        milieu = [n for n in plan_salle.NUMEROS if plan_salle.TABLES[n][0] not in ('hall1', 'hall2')]
        for cle, colonne in (('hall1', DESSIN_DU_CLIENT['hall1']), ('hall2', DESSIN_DU_CLIENT['hall2'])):
            numeros = [r[0] for r in colonne]
            self.assertEqual(len({p[n][0] for n in numeros}), 1, cle)
            hauts = [p[n][1] for n in numeros]
            self.assertEqual(hauts, sorted(set(hauts)), cle)
        for n in milieu:
            self.assertGreater(p[n][0], p[18][0] + p[18][2], "%d à droite du Hall 1" % n)
            self.assertLess(p[n][0] + p[n][2], p[35][0], "%d à gauche du Hall 2" % n)
        bas_precedent = 0
        for bloc in ('vip1', 'bridge', 'vip2', 'comptoir'):
            boites = [_boite_p(p[n]) for rangee in DESSIN_DU_CLIENT[bloc] for n in rangee]
            self.assertGreater(min(b[1] for b in boites), bas_precedent, bloc)
            bas_precedent = max(b[3] for b in boites)
            hauts = []
            for rangee in DESSIN_DU_CLIENT[bloc]:
                self.assertEqual(len({p[n][1] for n in rangee}), 1, rangee)
                hauts.append(p[rangee[0]][1])
                gauches = [p[n][0] for n in rangee]
                self.assertEqual(gauches, sorted(set(gauches)), rangee)
            self.assertEqual(hauts, sorted(set(hauts)), bloc)
        # L'ordre des colonnes est le même qu'en paysage ; dans un bloc, deux
        # tables de la même colonne en paysage le sont en portrait.
        for a in milieu:
            for b in milieu:
                pa, pb = plan_salle.TABLES[a][1], plan_salle.TABLES[b][1]
                if pa < pb:
                    self.assertLess(p[a][0], p[b][0], (a, b))
                if plan_salle.TABLES[a][0] == plan_salle.TABLES[b][0]:
                    self.assertEqual(pa == pb, p[a][0] == p[b][0], (a, b))
        # Comme sur les dessins du client du 19/12/2026 : les rangées de
        # quatre des VIP sur les quatre colonnes du Comptoir, la 205 au
        # centre de la rangée du milieu du VIP 1 ; le Bridge au milieu
        # (maquette validée le 18/12/2026).
        comptoir = [p[n][0] for n in (4, 3, 2, 1)]
        vip1 = DESSIN_DU_CLIENT['vip1']
        for rangee in [vip1[0], vip1[2]] + DESSIN_DU_CLIENT['vip2']:
            self.assertEqual([p[n][0] for n in rangee], comptoir, rangee)
            self.assertEqual({p[n][2:] for n in rangee}, {p[1][2:]}, rangee)
        self.assertEqual({p[n][2:] for n in vip1[1]}, {p[1][2:]})
        gauche, droite = p[4][0], p[1][0] + p[1][2]
        self.assertEqual(p[206][0], gauche)
        self.assertEqual(p[204][0] + p[204][2], droite)
        self.assertAlmostEqual(p[205][0] + p[205][2] / 2, (gauche + droite) / 2, delta=1)
        bridge = (p[19][0], p[20][0] + p[20][2])
        self.assertAlmostEqual(sum(bridge) / 2, (gauche + droite) / 2, delta=1)
        self.assertEqual(p[19][0], p[22][0])
        self.assertEqual(p[20][0], p[21][0])
        # L'espace plus grand du VIP 1, entre sa rangée du milieu et celle du
        # bas : au moins deux fois l'écart ordinaire entre deux rangées (celui
        # du haut du VIP 1, celui du VIP 2).
        espace = p[203][1] - (p[206][1] + p[206][3])
        ordinaire = p[107][1] - (p[111][1] + p[111][3])
        self.assertEqual(ordinaire, plan_salle.ECART_RANGEES_PORTRAIT)
        self.assertEqual(p[206][1] - (p[210][1] + p[210][3]), ordinaire)
        self.assertGreaterEqual(espace, 2 * ordinaire)
        self.assertGreaterEqual(espace, 30)
        # Les halls : un espace après chaque groupe de 6 tables, en partant du
        # bas, au moins deux fois l'écart ordinaire.
        for colonne, groupes in ((DESSIN_DU_CLIENT['hall1'], ((11, 10), (18, 17))),
                                 (DESSIN_DU_CLIENT['hall2'], ((29, 28), (35, 34)))):
            numeros = [r[0] for r in colonne]
            ecarts = {(a, b): p[b][1] - (p[a][1] + p[a][3]) for a, b in zip(numeros, numeros[1:])}
            ordinaires = {e for paire, e in ecarts.items() if paire not in groupes}
            self.assertEqual(len(ordinaires), 1, ecarts)
            ordinaire = ordinaires.pop()
            for paire in groupes:
                self.assertGreaterEqual(ecarts[paire], 2 * ordinaire, paire)

    def test_salle_emporter_cinq_colonnes_huit_rangees(self):
        p = plan_salle.PORTRAIT_EMPORTER
        rangees = [list(range(300 + 5 * r, 305 + 5 * r)) for r in range(8)]
        hauts = []
        for rangee in rangees:
            self.assertEqual(len({p[n][1] for n in rangee}), 1, rangee)
            hauts.append(p[rangee[0]][1])
            gauches = [p[n][0] for n in rangee]
            self.assertEqual(gauches, sorted(set(gauches)), rangee)
        self.assertEqual(hauts, sorted(set(hauts)))
        for colonne in range(5):
            self.assertEqual(len({p[r[colonne]][0] for r in rangees}), 1)

    def test_tables_nettement_plus_grandes_et_plus_de_grande_zone_vide(self):
        """Sur la tablette tenue en portrait : avant, le dessin paysage à
        l'échelle de la largeur (600 / 1 016 = 0,59) laissait 56 % de la place
        vide et des tables de 4,3 mm de haut dans les halls. Le dessin portrait
        remplit la place : en plein écran, à moins de 1 % près ; avec les
        barres d'Android et de Chrome (place moins haute), il est limité par
        la hauteur et laisse au plus 17 % de la largeur, partagés entre les
        deux côtés. En plein écran, les tables des halls font au moins 9 mm de
        haut, celles du milieu 11 mm (12 jusqu'au premier dessin des VIP du
        19/12/2026 ; neuf rangées au milieu depuis que le VIP 1 en a trois :
        11,5 mm, plus que les halls), celles à emporter 15 mm."""
        largeur, hauteur = plan_salle.CADRE_PORTRAIT
        for nom, zone in ZONES_PORTRAIT.items():
            e = _echelle(zone)
            vide_largeur = 1 - largeur * e / zone[0]
            vide_hauteur = 1 - hauteur * e / zone[1]
            self.assertLessEqual(vide_largeur, 0.01 if nom == '600x960' else 0.17, nom)
            self.assertLessEqual(vide_hauteur, 0.01, nom)
            avant = min(zone[0] / plan_salle.EMPRISE[0], zone[1] / plan_salle.EMPRISE[1])
            for n, place in plan_salle.PORTRAIT.items():
                self.assertGreater(place[3] * e, 1.6 * plan_salle.TABLES[n][4] * avant, (nom, n))
        e = _echelle(ZONES_PORTRAIT['600x960'])
        self.assertEqual(e, 1)
        for n, place in plan_salle.PORTRAIT.items():
            minimum = 9 if plan_salle.TABLES[n][0] in ('hall1', 'hall2') else 11
            self.assertGreaterEqual(place[3] * e * MM_PAR_POINT, minimum, n)
            self.assertGreaterEqual(place[2] * e, 70, n)
        # À emporter : 40 tables en 8 rangées de 5 (18.0.1.0.5 : 30 tables,
        # 21 mm) ; au moins 15 mm de haut, bien plus que celles des halls.
        for n, place in plan_salle.PORTRAIT_EMPORTER.items():
            self.assertGreaterEqual(place[3] * e * MM_PAR_POINT, 15, n)
            self.assertGreaterEqual(place[2] * e, 100, n)

    def test_etiquettes_portrait(self):
        """Un nom par bloc et l'entrée du public, dans le cadre, chacun dans
        sa bande au-dessus de son bloc, sans toucher aucune table."""
        textes = [t for t, _g, _h in plan_salle.ETIQUETTES_PORTRAIT]
        self.assertEqual(sorted(textes), sorted(t for t, _g, _h in plan_salle.ETIQUETTES))
        boites = {n: _boite_p(p) for n, p in plan_salle.PORTRAIT.items()}
        for texte, gauche, haut in plan_salle.ETIQUETTES_PORTRAIT:
            # 13 pixels par lettre : large, pour une police grasse de 16 pixels.
            bande = (gauche, haut, gauche + 13 * len(texte),
                     haut + plan_salle.HAUTEUR_ETIQUETTE_PORTRAIT)
            self.assertGreaterEqual(haut, 0, texte)
            self.assertLessEqual(bande[2], plan_salle.CADRE_PORTRAIT[0], texte)
            for numero, boite in boites.items():
                self.assertTrue(_separees(bande, boite), "« %s » recouvre la table %d" % (texte, numero))
        hauts = {t: (g, h) for t, g, h in plan_salle.ETIQUETTES_PORTRAIT}
        for cle, (nom, _places) in plan_salle.BLOCS.items():
            du_bloc = [boites[n] for n in plan_salle.NUMEROS if plan_salle.TABLES[n][0] == cle]
            gauche, haut = hauts[nom.upper()]
            self.assertEqual(gauche, min(b[0] for b in du_bloc), nom)
            ecart = min(b[1] for b in du_bloc) - (haut + plan_salle.HAUTEUR_ETIQUETTE_PORTRAIT)
            # « COMPTOIR » est (compté) plus large que sa première table moins
            # la pastille : monté au-dessus de la pastille rouge ; « VIP 1 »,
            # « VIP 2 » et « BRIDGE » tiennent à côté.
            marge = plan_salle.MARGE_PASTILLE_PORTRAIT if cle == 'comptoir' else 0
            self.assertTrue(marge <= ecart <= 6 + marge,
                            "%s : %d pixels au-dessus de son bloc" % (nom, ecart))
        self.assertEqual(min(h for _t, _g, h in plan_salle.ETIQUETTES_PORTRAIT), 2)
        # Les noms lisibles : 16 pixels (2,9 mm en plein écran), plus grands que
        # sur l'image paysage.
        self.assertGreaterEqual(plan_salle.TAILLE_POLICE_PORTRAIT, 16)

    def test_noms_hors_des_pastilles(self):
        """Aucun nom de bloc n'est caché par la pastille rouge d'une table
        (un rond de 24 pixels à cheval sur son coin en haut à droite) : avant,
        celle de la table 4 cachait le « O » de « COMPTOIR » (« COMPT●IR »)."""
        for texte, gauche, haut in plan_salle.ETIQUETTES_PORTRAIT:
            # Largeur comptée large : 13 pixels par lettre ou chiffre, 6 par
            # espace (mesurée plus bas avec la police, si elle est là).
            bande = (gauche, haut, gauche + plan_salle.largeur_nom_portrait(texte),
                     haut + plan_salle.HAUTEUR_ETIQUETTE_PORTRAIT)
            for numero, (x, y, l, _h) in plan_salle.PORTRAIT.items():
                if plan_salle.TABLES[numero][0] in ('hall1', 'hall2'):
                    continue    # tables basses : la pastille est dans la table
                pastille = (x + l - 12, y - 12, x + l + 12, y + 12)
                self.assertTrue(_separees(bande, pastille),
                                "« %s » sous la pastille de la table %d" % (texte, numero))
        self.assertEqual(plan_salle.bande_du_bloc_portrait('comptoir', 74),
                         plan_salle.BANDE_NOM_PORTRAIT + plan_salle.MARGE_PASTILLE_PORTRAIT)
        self.assertEqual(plan_salle.bande_du_bloc_portrait('vip1', 101),
                         plan_salle.BANDE_NOM_PORTRAIT)
        self.assertEqual(plan_salle.bande_du_bloc_portrait('vip1', 74),
                         plan_salle.BANDE_NOM_PORTRAIT)
        self.assertEqual(plan_salle.largeur_nom_portrait("VIP 1"), 58)
        self.assertEqual(plan_salle.largeur_nom_portrait("COMPTOIR"), 104)

    def test_largeur_comptee_des_noms_plus_grande_que_la_vraie(self):
        """La largeur comptée d'un nom (``largeur_nom_portrait``) est plus
        grande que sa largeur réelle dans la police de l'image portrait
        (DejaVu Sans Bold, 16 pixels) : un nom compté hors de la pastille
        l'est vraiment. Mesuré si Pillow et la police sont là."""
        try:
            from PIL import ImageFont
        except ImportError:
            self.skipTest("Pillow absent")
        polices = [c for c in ('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',
                               '/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf') if os.path.exists(c)]
        if not polices:
            self.skipTest("police DejaVu Sans Bold absente")
        fonte = ImageFont.truetype(polices[0], plan_salle.TAILLE_POLICE_PORTRAIT)
        for texte, _g, _h in plan_salle.ETIQUETTES_PORTRAIT:
            self.assertLess(fonte.getlength(texte), plan_salle.largeur_nom_portrait(texte), texte)
        # « VIP 1 » : 47 pixels, 15 de moins que la place libre avant la
        # pastille de la première table du VIP (74 - 12).
        self.assertLess(fonte.getlength("VIP 1"), 74 - 12 - 10)

    def test_images_livrees(self):
        """L'image portrait a la taille du cadre ; l'image paysage livrée est
        celle dont l'empreinte est connue (l'image portrait n'est posée que
        sur une salle qui l'a encore)."""
        with open(os.path.join(MODULE, 'data', 'fond_salle_portrait.png'), 'rb') as fichier:
            entete = fichier.read(26)
        self.assertEqual(entete[:8], b'\x89PNG\r\n\x1a\n')
        largeur, hauteur, _profondeur, couleur = struct.unpack('>IIBB', entete[16:26])
        self.assertEqual((largeur, hauteur), plan_salle.CADRE_PORTRAIT)
        self.assertEqual(couleur, 6, "PNG en couleurs avec transparence")
        with open(os.path.join(MODULE, 'data', 'fond_salle.png'), 'rb') as fichier:
            self.assertEqual(hashlib.sha256(fichier.read()).hexdigest(), plan_salle.EMPREINTE_FOND)
        self.assertIn(plan_salle.EMPREINTE_FOND, plan_salle.EMPREINTES_FONDS_PAYSAGE_DU_MODULE)
        with open(os.path.join(MODULE, 'data', 'fond_salle_portrait.png'), 'rb') as fichier:
            self.assertEqual(hashlib.sha256(fichier.read()).hexdigest(),
                             plan_salle.EMPREINTE_FOND_PORTRAIT,
                             "image portrait refaite : mettre l'empreinte à jour, et garder "
                             "l'ancienne dans EMPREINTES_FOND_PORTRAIT_ANCIENNES")
        self.assertNotIn(plan_salle.EMPREINTE_FOND_PORTRAIT,
                         plan_salle.EMPREINTES_FOND_PORTRAIT_ANCIENNES)

    def test_images_a_jour_du_dessin(self):
        """Les deux images livrées sont celles que fait aujourd'hui
        data/fabriquer_fond_salle.py d'après le dessin (noms des blocs à
        leur place) : un dessin retouché sans refaire l'image se voit ici.
        Sauté sans Pillow ou sans la police DejaVu Sans Bold."""
        if importlib.util.find_spec('PIL') is None:
            self.skipTest("Pillow absent")
        chemin = os.path.join(MODULE, 'data', 'fabriquer_fond_salle.py')
        spec = importlib.util.spec_from_file_location('fabriquer_fond_salle', chemin)
        fabrique = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(fabrique)
        if not any(os.path.exists(p) for p in fabrique.POLICES):
            self.skipTest("police DejaVu Sans Bold absente")
        with tempfile.TemporaryDirectory() as dossier:
            for portrait, empreinte in ((False, plan_salle.EMPREINTE_FOND),
                                        (True, plan_salle.EMPREINTE_FOND_PORTRAIT)):
                sortie = os.path.join(dossier, 'fond.png')
                fabrique.fabriquer(sortie, portrait=portrait)
                with open(sortie, 'rb') as fichier:
                    self.assertEqual(hashlib.sha256(fichier.read()).hexdigest(), empreinte,
                                     "portrait" if portrait else "paysage")

    def test_etat_portrait(self):
        e = plan_salle.etat_portrait
        dessin = plan_salle.table_du_plan(18)
        place = plan_salle.PORTRAIT[18]
        self.assertEqual(e(18, dessin, (0, 0, 0, 0), False), 'a_poser')
        self.assertEqual(e(18, dessin, None, False), 'a_poser')
        self.assertEqual(e(18, dessin, place, True), 'faite')
        self.assertEqual(e(18, dessin, place, False), 'a_poser', "référence à refaire")
        # Une autre place portrait, mise à la main (référence valable) : jamais
        # touchée ; la même, mais dont la référence ne vaut plus (la table a
        # bougé depuis, puis est revenue à sa place du plan) : reposée.
        self.assertEqual(e(18, dessin, (1, 2, 30, 40), True), 'autre')
        self.assertEqual(e(18, dessin, (1, 2, 30, 40), False), 'a_poser')
        # Déplacée, redimensionnée : jamais touchée.
        self.assertEqual(e(18, dict(dessin, position_h=500), (0, 0, 0, 0), False), 'hors_plan')
        self.assertEqual(e(18, dict(dessin, width=80), (0, 0, 0, 0), False), 'hors_plan')
        # Glissée de quelques pixels (au plus TOLERANCE_PORTRAIT), même d'une
        # fraction de pixel : à sa place.
        t = plan_salle.TOLERANCE_PORTRAIT
        for decalage in (0.3, 3, t):
            self.assertEqual(e(18, dict(dessin, position_h=dessin['position_h'] + decalage),
                               (0, 0, 0, 0), False), 'a_poser', decalage)
            self.assertEqual(e(18, dict(dessin, position_v=dessin['position_v'] - decalage),
                               place, True), 'faite', decalage)
        self.assertEqual(e(18, dict(dessin, position_h=dessin['position_h'] + t + 1),
                           (0, 0, 0, 0), False), 'hors_plan')
        # La forme et les places assises ne comptent pas.
        self.assertEqual(e(18, dict(dessin, shape='round', seats=6), (0, 0, 0, 0), False), 'a_poser')
        # Un numéro hors du plan (table du client), ou d'une autre salle.
        self.assertEqual(e(40, dessin, (0, 0, 0, 0), False), 'hors_plan')
        self.assertEqual(e(13, plan_salle.table_du_plan_0103(13), (0, 0, 0, 0), False), 'hors_plan')
        self.assertEqual(e(300, plan_salle.table_emporter(300), (0, 0, 0, 0), False), 'hors_plan')
        self.assertEqual(e(300, plan_salle.table_emporter(300), (0, 0, 0, 0), False, 'emporter'),
                         'a_poser')
        self.assertEqual(e(300, plan_salle.table_emporter_0104(300), (0, 0, 0, 0), False,
                           'emporter'), 'hors_plan')
        # Une table 13 à 34 du plan 18.0.1.0.3 sous son ancien numéro n'est
        # pas à sa place : elle attend sa renumérotation.
        self.assertEqual(e(20, plan_salle.table_du_plan_0103(20), (0, 0, 0, 0), False), 'hors_plan')

    def test_meme_cadre_pour_les_deux_salles(self):
        """Les deux salles tiennent dans le même cadre : même échelle à l'écran."""
        for places in (plan_salle.PORTRAIT, plan_salle.PORTRAIT_EMPORTER):
            boites = [_boite_p(p) for p in places.values()]
            self.assertLessEqual(max(b[2] for b in boites), plan_salle.CADRE_PORTRAIT[0])
            self.assertLessEqual(max(b[3] for b in boites), plan_salle.CADRE_PORTRAIT[1])
            self.assertGreaterEqual(max(b[3] for b in boites), plan_salle.CADRE_PORTRAIT[1] - 6)


class TestDessinPortraitEvolutions(unittest.TestCase):
    """Le dessin portrait suit le dessin paysage, et une mise à niveau
    remplace un dessin portrait livré avant (contrôle du 18/12/2026 : sans
    cela, une salle dont le module retouche le plan resterait en paysage
    pour toujours)."""

    def setUp(self):
        self._gardes = {nom: getattr(plan_salle, nom) for nom in (
            'PORTRAITS_ANCIENS', 'PORTRAITS_EMPORTER_ANCIENS', 'CADRES_PORTRAIT_ANCIENS',
            'EMPREINTES_FOND_PORTRAIT_ANCIENNES')}

    def tearDown(self):
        for nom, valeur in self._gardes.items():
            setattr(plan_salle, nom, valeur)

    def _verifier(self, places, tables):
        largeur, hauteur = plan_salle.CADRE_PORTRAIT
        boites = {n: _boite_p(p) for n, p in places.items()}
        self.assertEqual(set(places), set(tables))
        for numero, b in boites.items():
            self.assertTrue(0 <= b[0] and 0 <= b[1] and b[2] <= largeur and b[3] <= hauteur, numero)
        liste = list(boites.items())
        for i, (a, ba) in enumerate(liste):
            for c, bc in liste[i + 1:]:
                self.assertTrue(_separees(ba, bc), (a, c))

    def test_plan_paysage_retouche_par_le_module(self):
        """Un plan paysage retouché (comme le demande le client le
        18/12/2026 : tables 107 à 111 et 207 à 211 retirées, une rangée de 3
        dans le VIP 2 sur de nouvelles colonnes, un espace entre deux groupes
        de 6 tables dans les halls) donne de lui-même un dessin portrait :
        aucune erreur, tout dans le cadre, aucun chevauchement, chaque table
        dans sa colonne et sa rangée, et l'espace entre deux groupes gardé."""
        tables = {n: v for n, v in plan_salle.TABLES.items()
                  if n not in range(107, 112) and n not in range(207, 212)}
        # Un espace de 20 pixels après chaque groupe de 6 tables en partant du
        # bas : entre 11 et 10 et entre 18 et 17 (Hall 1), entre 29 et 28 et
        # entre 35 et 34 (Hall 2) ; chaque table plus bas décalée d'autant.
        for bloc, au_dessus in (('hall1', (18, 11)), ('hall2', (35, 29))):
            seuils = [plan_salle.TABLES[n][2] for n in au_dessus]
            for n, (b, g, h, l, ht) in list(tables.items()):
                if b == bloc:
                    tables[n] = (b, g, h + 20 * sum(1 for seuil in seuils if h > seuil), l, ht)
        # VIP 2 : 106 105 / 104 103 102 / 101 100, la rangée de 3 sur des
        # colonnes à elle.
        for n, (g, h) in {106: (196, 390), 105: (357, 390), 104: (276, 440), 103: (437, 440),
                          102: (598, 440), 101: (196, 490), 100: (357, 490)}.items():
            tables[n] = ('vip2', g, h, 150, 46)
        places = plan_salle._portrait_salle(tables)
        self._verifier(places, tables)
        p = places
        # Halls : un espace plus grand entre deux groupes qu'entre deux tables.
        ecart = {(a, b): p[b][1] - (p[a][1] + p[a][3])
                 for a, b in ((18, 17), (17, 16), (12, 11), (11, 10), (10, 9), (35, 34), (34, 33),
                              (30, 29), (29, 28))}
        self.assertGreater(ecart[(18, 17)], ecart[(17, 16)])
        self.assertGreater(ecart[(11, 10)], ecart[(12, 11)])
        self.assertEqual(ecart[(12, 11)], ecart[(10, 9)])
        self.assertGreater(ecart[(35, 34)], ecart[(34, 33)])
        self.assertGreater(ecart[(29, 28)], ecart[(30, 29)])
        # Les tables des halls restent assez grandes (au moins 9 mm en plein écran).
        self.assertGreaterEqual(min(p[n][3] for n in p if tables[n][0] in ('hall1', 'hall2'))
                                * MM_PAR_POINT, 9)
        # Le VIP 2 : trois rangées, la rangée du milieu entre les deux autres.
        self.assertLess(p[106][1], p[104][1])
        self.assertLess(p[104][1], p[101][1])
        self.assertLess(p[104][0], p[103][0])
        self.assertLess(p[103][0], p[102][0])

    def test_place_d_un_dessin_livre_avant_reposee(self):
        """Une table à sa place paysage du module, qui porte la place
        portrait d'un dessin livré avant (référence encore valable : le
        paysage n'a pas bougé), reçoit celle du dessin du moment ; une place
        portrait que le module n'a jamais posée n'est pas touchée."""
        e = plan_salle.etat_portrait
        dessin = plan_salle.table_du_plan(200)
        ancienne = (383, 193, 77, 67)
        self.assertEqual(e(200, dessin, ancienne, True), 'autre')
        plan_salle.PORTRAITS_ANCIENS = ({200: ancienne},)
        self.assertEqual(e(200, dessin, ancienne, True), 'a_poser')
        self.assertEqual(e(200, dessin, (1, 2, 30, 40), True), 'autre')
        dessin = plan_salle.table_emporter(310)
        ancienne = (6, 143, 106, 113)
        self.assertEqual(e(310, dessin, ancienne, True, 'emporter'), 'autre')
        plan_salle.PORTRAITS_EMPORTER_ANCIENS = ({310: ancienne},)
        self.assertEqual(e(310, dessin, ancienne, True, 'emporter'), 'a_poser')

    def test_cadre_portrait(self):
        c = plan_salle.cadre_portrait_a_poser
        cadre = plan_salle.CADRE_PORTRAIT
        self.assertTrue(c((0, 0), False))
        self.assertFalse(c((0, 0), True), "retiré par le client : ne revient pas")
        self.assertFalse(c(cadre, False))
        self.assertFalse(c(cadre, True))
        self.assertFalse(c((500, 900), True), "changé par le client")
        self.assertFalse(c((600, 760), True))
        plan_salle.CADRES_PORTRAIT_ANCIENS = ((600, 760),)
        self.assertTrue(c((600, 760), True), "cadre d'un dessin livré avant")

    def test_image_portrait(self):
        f = plan_salle.fond_portrait_a_poser
        module = plan_salle.EMPREINTE_FOND
        portrait = plan_salle.EMPREINTE_FOND_PORTRAIT
        self.assertEqual(f(None, module, False), 'poser')
        self.assertEqual(f(None, 'autre', False), 'du_client')
        self.assertEqual(f(None, None, False), 'aucune')
        self.assertEqual(f(None, module, True), 'retiree')
        self.assertEqual(f(portrait, module, True), 'faite')
        self.assertEqual(f(portrait, 'autre', True), 'faite')
        self.assertEqual(f('a' * 64, module, True), 'du_client')
        plan_salle.EMPREINTES_FOND_PORTRAIT_ANCIENNES = ('a' * 64,)
        self.assertEqual(f('a' * 64, module, True), 'remplacer')
        self.assertEqual(f('a' * 64, 'autre', True), 'remplacer')

    def test_meme_tolerance_que_la_caisse_et_le_serveur(self):
        """Le module de plan, le serveur (aite_pos_restaurant) et la caisse
        tolèrent le même glissement : une table que la pose dit à sa place
        garde son dessin portrait à la caisse."""
        restaurant = os.path.join(HERE, '..', '..', 'addons', 'aite_pos_restaurant')
        with open(os.path.join(restaurant, 'models', 'restaurant_table.py'), encoding='utf-8') as f:
            serveur = f.read()
        with open(os.path.join(restaurant, 'static', 'src', 'utils', 'plan_portrait.js'),
                  encoding='utf-8') as f:
            caisse = f.read()
        t = plan_salle.TOLERANCE_PORTRAIT
        self.assertIn("\nTOLERANCE_PORTRAIT = %d\n" % t, serveur)
        self.assertIn("export const TOLERANCE_REFERENCE = %d;" % t, caisse)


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



class TestModesDePaiement(unittest.TestCase):
    """Réponse du client du 18/12/2026, une ligne par mode : « Orange money /
    Mobile money / Banque / Espèce / Voici les différents mode de paiement »."""

    def test_les_quatre_modes_dans_l_ordre_du_client(self):
        self.assertEqual(plan_paiement.ORDRE, ('orange_money', 'mobile_money', 'banque', 'especes'))
        self.assertEqual([plan_paiement.NOMS[c] for c in plan_paiement.ORDRE],
                         ["Orange Money", "Mobile Money", "Banque", "Espèces"])
        self.assertEqual(set(plan_paiement.HISTORIQUES) | set(plan_paiement.NOUVEAUX),
                         set(plan_paiement.ORDRE))
        self.assertFalse(set(plan_paiement.HISTORIQUES) & set(plan_paiement.NOUVEAUX))

    def test_nom_normalise(self):
        for nom in ("Orange money", "ORANGE MONEY", "Orange-Money", " orange  money ", "Orange Money."):
            self.assertEqual(plan_paiement.nom_normalise(nom), "orange money", nom)
        self.assertEqual(plan_paiement.nom_normalise("Espèce"), "espece")
        self.assertEqual(plan_paiement.nom_normalise(None), "")

    def test_reconnaitre_un_mode_cree_a_la_main(self):
        cle = plan_paiement.cle_du_mode
        for nom in ("Orange money", "OM", "orange", "ORANGE-MONEY"):
            self.assertEqual(cle({nom}), 'orange_money', nom)
        for nom in ("Mobile money", "MoMo", "MTN MoMo", "mobile-money"):
            self.assertEqual(cle({nom}), 'mobile_money', nom)
        for nom in ("Banque", "banque", "BANK"):
            self.assertEqual(cle({nom}), 'banque', nom)
        # Le nom dans une autre langue suffit (« Cash » / « Espèces »).
        self.assertEqual(cle({"Card", "Banque"}), 'banque')
        # Un mode d'espèces est « Espèces » quel que soit son nom ; un mode
        # qui n'est pas d'espèces ne l'est jamais, même nommé ainsi.
        self.assertEqual(cle({"Cash"}, especes=True), 'especes')
        self.assertEqual(cle({"Caisse principale"}, especes=True), 'especes')
        self.assertIsNone(cle({"Espèces"}))
        for nom in ("Ardoise client", "Carte", "Wave", "Money", "", "Omelette", "Bankable",
                    "Carte bancaire", "Virement", "Afriland", "Mobile", "Orangeade"):
            self.assertIsNone(cle({nom}), nom)

    def test_reconnaitre_un_nom_qui_commence_par_un_alias(self):
        """Un nom qui commence par les mots d'un alias : « Orange Money
        Douala », « Mobile money MTN », « Banque Atlantique »."""
        cle = plan_paiement.cle_du_mode
        for nom, attendu in (("Orange Money Douala", 'orange_money'), ("OM Akwa", 'orange_money'),
                             ("Orange Money Pro", 'orange_money'),
                             ("Mobile money MTN", 'mobile_money'), ("MoMo Bonapriso", 'mobile_money'),
                             ("Banque Atlantique", 'banque'), ("Bank transfer", 'banque'),
                             ("Orange Mobile Money", 'orange_money')):
            self.assertEqual(cle({nom}), attendu, nom)

    def test_nom_libre_pour_un_journal(self):
        """Le journal créé ne porte jamais le nom d'un journal existant."""
        nom_libre = plan_paiement.nom_libre
        self.assertEqual(nom_libre("Orange Money", {"Banque", "Mobile Money"}), "Orange Money")
        self.assertEqual(nom_libre("Orange Money", {"orange money", "Banque"}), "Orange Money (2)")
        self.assertEqual(nom_libre("Banque", {"Banque", "BANQUE (2)"}), "Banque (3)")
        self.assertEqual(nom_libre("Banque", set()), "Banque")

    def test_base_neuve_et_mise_a_niveau(self):
        """La caisse a Espèces (id 1) et Mobile Money (id 2), posés par
        aite_pos_restaurant : gardés ; Orange Money et Banque sont créés."""
        decisions = plan_paiement.modes_a_faire({'especes': [1], 'mobile_money': [2]}, set(), {})
        self.assertEqual(decisions, {'orange_money': ('creer', None), 'mobile_money': ('garder', 2),
                                     'banque': ('creer', None), 'especes': ('garder', 1)})

    def test_mode_du_client_repris(self):
        # « Orange money » créé à la main, hors de la caisse : repris tel quel.
        decisions = plan_paiement.modes_a_faire(
            {'especes': [1], 'mobile_money': [2]}, set(), {'orange_money': 7})
        self.assertEqual(decisions['orange_money'], ('reprendre', 7))
        self.assertEqual(decisions['banque'], ('creer', None))
        # Déjà sur la caisse : gardé, rien de créé.
        decisions = plan_paiement.modes_a_faire(
            {'especes': [1], 'mobile_money': [2], 'orange_money': [9, 7]}, set(), {'banque': 4})
        self.assertEqual(decisions['orange_money'], ('garder', 9))
        self.assertEqual(decisions['banque'], ('reprendre', 4))

    def test_un_mode_retire_n_est_pas_remis(self):
        # Posé une fois par le module, retiré ensuite par le client.
        decisions = plan_paiement.modes_a_faire(
            {'especes': [1], 'mobile_money': [2], 'banque': [4]}, {'orange_money', 'banque'},
            {'orange_money': 7})
        self.assertEqual(decisions['orange_money'], ('retire', None))
        # Espèces ou Mobile Money retirés avant la mise à niveau : pas remis.
        decisions = plan_paiement.modes_a_faire({'especes': [1]}, set(), {'mobile_money': 2})
        self.assertEqual(decisions['mobile_money'], ('absent', None))
        decisions = plan_paiement.modes_a_faire({'mobile_money': [2]}, set(), {})
        self.assertEqual(decisions['especes'], ('absent', None))

    def test_ordre_des_boutons(self):
        # Base neuve : Espèces 1 et Mobile Money 2 au rang 0, ardoise 3 au
        # rang 0, Orange Money 8 et Banque 9 créés au rang 0.
        modes = [(1, 0, 'especes'), (2, 0, 'mobile_money'), (3, 0, None),
                 (8, 0, 'orange_money'), (9, 0, 'banque')]
        rangs = plan_paiement.ordre_des_modes(modes)
        self.assertEqual(rangs, {8: 1, 2: 2, 9: 3, 1: 4, 3: 5})
        apres = [(i, rangs.get(i, r), c) for i, r, c in modes]
        self.assertEqual([i for i, _r, _c in sorted(apres, key=lambda m: (m[1], m[0]))],
                         [8, 2, 9, 1, 3])
        # Rejoué : rien à changer.
        self.assertEqual(plan_paiement.ordre_des_modes(apres), {})

    def test_ordre_garde_les_modes_du_client_apres_les_quatre(self):
        # Un mode du client (« Wave », rang 1) et l'ardoise (rang 0) : après
        # les quatre, dans leur ordre actuel (ardoise, puis Wave).
        modes = [(5, 1, None), (3, 0, None), (1, 2, 'especes'), (2, 3, 'mobile_money'),
                 (8, 4, 'orange_money'), (9, 5, 'banque')]
        rangs = plan_paiement.ordre_des_modes(modes)
        apres = sorted(((i, rangs.get(i, r)) for i, r, _c in modes), key=lambda m: (m[1], m[0]))
        self.assertEqual([i for i, _r in apres], [8, 2, 9, 1, 3, 5])
        # Seuls les rangs qui changent sont rendus (Wave reste au rang 6 : non).
        modes = [(8, 1, 'orange_money'), (2, 2, 'mobile_money'), (9, 3, 'banque'),
                 (3, 5, None), (1, 4, 'especes'), (5, 6, None)]
        self.assertEqual(plan_paiement.ordre_des_modes(modes), {})
        modes[4] = (1, 9, 'especes')
        self.assertEqual(plan_paiement.ordre_des_modes(modes), {1: 4})

    def test_ordre_deja_bon_rien(self):
        modes = [(8, -2, 'orange_money'), (2, 0, 'mobile_money'), (9, 0, 'banque'),
                 (1, 7, 'especes'), (3, 9, None)]
        self.assertEqual(plan_paiement.ordre_des_modes(modes), {})
        self.assertEqual(plan_paiement.ordre_des_modes([]), {})


class TestModeEmporte(unittest.TestCase):
    """« Emporté » (demande du client du 19/12/2026) : l'argent des ventes à
    emporter, compté à part, juste après Espèces : Orange Money, Mobile
    Money, Banque, Espèces, Emporté, puis l'ardoise."""

    def test_ordre_a_l_ecran(self):
        self.assertEqual(plan_paiement.ORDRE_ECRAN,
                         ('orange_money', 'mobile_money', 'banque', 'especes', 'emporte'))
        self.assertEqual([plan_paiement.NOMS_ECRAN[c] for c in plan_paiement.ORDRE_ECRAN],
                         ["Orange Money", "Mobile Money", "Banque", "Espèces", "Emporté"])
        # Les quatre de la réponse du 18/12/2026 ne changent pas.
        self.assertNotIn('emporte', plan_paiement.ORDRE)
        self.assertNotIn('emporte', plan_paiement.NOUVEAUX)
        self.assertEqual(plan_paiement.NOM_JOURNAL['emporte'], "Emporté")

    def test_reconnaitre_emporte(self):
        cle = plan_paiement.cle_du_mode
        for nom in ("Emporté", "EMPORTE", "emportés", "À emporter", "A emporter",
                    "Ventes à emporter", "Take away", "Takeaway", "Emporté Akwa"):
            self.assertEqual(cle({nom}), 'emporte', nom)
        # Un mode d'espèces est « Espèces », quel que soit son nom… sauf
        # « Emporté » (18.0.1.0.8 : créé à la main par le client sur un
        # journal d'espèces, il n'est jamais pris pour Espèces ni doublé).
        self.assertEqual(cle({"Emporté"}, especes=True), 'emporte')
        self.assertEqual(cle({"Cash", "Espèces"}, especes=True), 'especes')
        self.assertEqual(cle({"Caisse Akwa"}, especes=True), 'especes')
        for nom in ("Espèces", "Emporium", "Emportement", "Livraison"):
            self.assertIsNone(cle({nom}), nom)

    def test_juste_apres_especes(self):
        # Ordre posé par 18.0.1.0.6 : OM 8, MoMo 2, Banque 9, Espèces 1,
        # ardoise 3 ; Emporté 20 ajouté au rang 0.
        modes = [(8, 1, 'orange_money'), (2, 2, 'mobile_money'), (9, 3, 'banque'),
                 (1, 4, 'especes'), (3, 5, None), (20, 0, 'emporte')]
        rangs = plan_paiement.rangs_avec_emporte(modes, 20)
        self.assertEqual(rangs, {20: 5, 3: 6})
        apres = [(i, rangs.get(i, r), c) for i, r, c in modes]
        self.assertEqual([i for i, _r, _c in sorted(apres, key=lambda m: (m[1], m[0]))],
                         [8, 2, 9, 1, 20, 3])
        # Rejoué : rien à changer.
        self.assertEqual(plan_paiement.rangs_avec_emporte(apres, 20), {})
        self.assertEqual(plan_paiement.rangs_avec_emporte(apres, 99), {})

    def test_l_ordre_du_client_est_garde(self):
        # Le client a mis Espèces en tête (rang -5) et son mode « Wave » (5)
        # avant l'ardoise : Emporté vient juste après Espèces, les autres ne
        # bougent pas entre eux.
        modes = [(1, -5, 'especes'), (8, 1, 'orange_money'), (2, 2, 'mobile_money'),
                 (9, 3, 'banque'), (5, 4, None), (3, 6, None), (20, 0, 'emporte')]
        rangs = plan_paiement.rangs_avec_emporte(modes, 20)
        apres = sorted(((i, rangs.get(i, r)) for i, r, _c in modes), key=lambda m: (m[1], m[0]))
        self.assertEqual([i for i, _r in apres], [1, 20, 8, 2, 9, 5, 3])

    def test_sans_especes_apres_le_dernier_des_quatre(self):
        # Espèces retiré par le client : après Banque (le dernier des quatre).
        modes = [(8, 1, 'orange_money'), (2, 2, 'mobile_money'), (9, 3, 'banque'),
                 (3, 4, None), (20, 0, 'emporte')]
        rangs = plan_paiement.rangs_avec_emporte(modes, 20)
        apres = sorted(((i, rangs.get(i, r)) for i, r, _c in modes), key=lambda m: (m[1], m[0]))
        self.assertEqual([i for i, _r in apres], [8, 2, 9, 20, 3])
        # Aucun des quatre : en premier.
        modes = [(3, 1, None), (20, 5, 'emporte')]
        self.assertEqual(plan_paiement.rangs_avec_emporte(modes, 20), {20: 1, 3: 2})

    def test_ordre_des_modes_avec_emporte(self):
        # Emporté déjà sur la caisse (créé par le client) quand les quatre
        # sont posés : rangé juste après Espèces, avant l'ardoise.
        modes = [(1, 0, 'especes'), (2, 0, 'mobile_money'), (3, 0, None), (20, 0, 'emporte'),
                 (8, 0, 'orange_money'), (9, 0, 'banque')]
        rangs = plan_paiement.ordre_des_modes(modes)
        apres = sorted(((i, rangs.get(i, r)) for i, r, _c in modes), key=lambda m: (m[1], m[0]))
        self.assertEqual([i for i, _r in apres], [8, 2, 9, 1, 20, 3])


class TestEnteteDuTicket(unittest.TestCase):
    """La société du client sur le ticket (18.0.1.0.8) : l'en-tête de la
    caisse dit-il déjà le NIU ou le RC (la fiche de réglages du 19/12/2026) ?
    Alors la pose ne les écrit pas dans la société (rien en double sur le
    ticket). Même règle que ``enteteDit`` (aite_pos_restaurant, utils/ticket.js).
    Valeurs FICTIVES."""

    def test_fiche_de_reglages(self):
        entete = "NIU : M000000000000X\nRC : RC/TEST/2026/B/0001"
        self.assertTrue(plan_societe.entete_dit(entete, 'niu', "M000000000000X"))
        self.assertTrue(plan_societe.entete_dit(entete, 'rc', "RC/TEST/2026/B/0001"))

    def test_le_mot_entier(self):
        dit = plan_societe.entete_dit
        self.assertTrue(dit("niu: 1", 'niu'))
        self.assertTrue(dit("RCCM : RC/TEST", 'rc'))
        self.assertTrue(dit("Rc:X", 'rc'))
        for entete in ("Bar de l'Arc, Merci", "Bureau du centre", "", None, False):
            self.assertFalse(dit(entete, 'rc'), entete)
            self.assertFalse(dit(entete, 'niu'), entete)

    def test_le_numero_ecrit_autrement(self):
        dit = plan_societe.entete_dit
        self.assertTrue(dit("Identifiant M 0000-0000-0000 X", 'niu', "M000000000000X"))
        self.assertTrue(dit("Registre RC / TEST / 2026 / B / 0001", 'rc', "RC-TEST-2026-B-0001"))
        self.assertFalse(dit("Table 12", 'niu', "12"), "numéro trop court : pas cherché")
        self.assertFalse(dit("Bienvenue", 'niu', "M000000000000X"))


class TestPersonnesEmporter(unittest.TestCase):
    """La salle « À emporter » ne demande pas le nombre de personnes (demande
    du client du 19/12/2026) : la case « Demander le nombre de personnes » est
    décochée une fois par la pose ; recochée ensuite par le client, elle le
    reste."""

    def test_premiere_pose_decoche(self):
        self.assertEqual(plan_salle.personnes_emporter(False, True), 'decocher')

    def test_deja_decochee(self):
        self.assertEqual(plan_salle.personnes_emporter(False, False), 'decochee')
        self.assertEqual(plan_salle.personnes_emporter(True, False), 'decochee')

    def test_recochee_par_le_client_gardee(self):
        self.assertEqual(plan_salle.personnes_emporter(True, True), 'client')

    def test_choix_du_client_dit_une_fois(self):
        """Le choix du client gardé n'est dit qu'une fois : ensuite, rien à
        faire ni à dire."""
        self.assertEqual(plan_salle.personnes_emporter(True, True, choix_dit=True), 'client_dit')
        self.assertEqual(plan_salle.personnes_emporter(True, False, choix_dit=True), 'decochee')
        self.assertEqual(plan_salle.personnes_emporter(False, True, choix_dit=False), 'decocher')

    def test_idempotente(self):
        """Une pose suivante, la case décochée et la clé reçue : rien."""
        etat = plan_salle.personnes_emporter(False, True)
        cochee = etat != 'decocher'
        self.assertEqual(plan_salle.personnes_emporter(True, cochee), 'decochee')


plan_prix, CHEMIN_PRIX = _charger('plan_prix')

# Le menu d'ouverture du client (menu_ouverture_sadi.pdf, 20/12/2026), ligne
# par ligne, en clés de la carte. Une ligne groupée du menu (« Bière »,
# « Jus 1L (djino, …) », « Frappe / Thé glacé »…) donne tous ses produits.
# « Maison castel blanc 200000 » : lu 20 000 F (faute de frappe du menu).
MENU_OUVERTURE = (
    ("Suppléments & accompagnements", [
        ('supplement_saucisson', 1000), ('supplement_petits_legumes', 1000),
        ('supplement_champignons', 1000), ('supplement_fromage', 2000), ('supplement_jambon', 2000),
        ('supplement_creme_fraiche', 2000), ('riz_nature', 1000), ('riz_le_messager', 1500),
        ('frites_plantain', 1000), ('frites_pomme', 1000), ('supplement_miel', 1000)]),
    ("Sandwiches", [('burger_viande', 3500), ('burger_poulet', 3500), ('double_cheese_burger', 4000)]),
    ("Salades", [('salade_avocat_oeufs', 4000), ('salade_verte', 3000)]),
    ("Entrée", [('samboussa_viande', 3000), ('rouleaux_printemps_precuits', 2000)]),
    ("Pizzas", [('pizza_marguerite', 5000), ('pizza_vegetarienne', 6000), ('pizza_poulet', 7500),
                ('pizza_viande', 7000), ('pizza_regina', 7500), ('pizza_thon', 7500),
                ('pizza_jambon_calzone', 7500), ('pizza_mediterraneenne', 12500)]),
    ("Poulet pané", [('quart_poulet_pane', 5000), ('demi_poulet_pane', 8500)]),
    ("Poulet DG", [('demi_poulet_dg', 8000), ('poulet_dg_entier', 12500)]),
    ("Pâtes", [('penne_arrabiata', 5000), ('spaghetti_bolognaise', 4000), ('pates_alfredo', 5000)]),
    ("Glaces", [('glace_1_boule', 1500), ('glace_2_boules', 2500), ('glace_3_boules', 3000)]),
    ("Desserts", [('tarte', 3000), ('mousse_chocolat', 3000), ('salade_fruits_saison', 3000),
                  ('parfait', 3000), ('glace_panee', 3000)]),
    ("Plats chauds", [('roti_poulet', 5000), ('roti_porc', 5000), ('poulet_yassa', 5500),
                      ('poulet_ail', 5500), ('poulet_mayo', 5000), ('steak_boeuf', 6000),
                      ('cotelette_porc', 6000), ('ndole_viande', 4000), ('ndole_poulet', 6500),
                      ('ndole_porc', 6500), ('ndole_crevettes', 8000), ('ndole_gambas', 10000)]),
    ("Grillades", [('saucisses_grillees', 4000), ('grille_poulet', 5000), ('grille_porc', 5000),
                   ('grille_gambas', 8000)]),
    ("Vins blancs", [('tour_de_cantelou_blanc', 12000), ('grand_versant_blanc', 12000),
                     ('chardonnay', 15000), ('sauvignon_blanc', 15000), ('carilonade_blanc', 20000),
                     ('maison_castel_blanc', 20000)]),
    ("Vins rouges", [('tour_de_cantelou_rouge', 12000), ('merlot', 15000), ('cabernet_sauvignon', 15000),
                     ('bordeaux_rouge', 20000), ('carilonade_rouge', 20000),
                     ('maison_castel_rouge', 20000), ('medoc', 25000)]),
    ("Rosés", [('bordeaux_rose', 15000), ('joven_rose', 15000)]),
    ("Vins mousseux", [('moscato', 20000), ('yby', 20000)]),
    ("Whisky / vodka", [('jack_daniels', 35000), ('monkey_shoulder', 40000), ('chivas_12', 35000),
                        ('black_label', 35000), ('double_black', 60000), ('chivas_18', 65000),
                        ('ciroc', 50000), ('belvedere', 60000), ('absolut', 35000),
                        ('martini', 25000), ('baileys', 20000)]),
    ("Champagnes", [('moet', 50000), ('veuve_clicquot', 70000), ('ruinart_brut', 70000)]),
    ("Mocktails", [('virgin_mojito', 3000), ('limonade_maison', 3000), ('shirley_temple', 3000),
                   ('virgin_frozen_margarita', 3000)]),
    ("Jus, milkshakes, smoothies", [('menthe_au_lait', 2500), ('jus_fruits_frais', 3000),
                                    ('milkshake', 3000), ('smoothie', 3500)]),
    ("Cocktails", [('mojito', 4500), ('pina_colada', 4500), ('cuba_libre', 4500),
                   ('sex_on_the_beach', 4500), ('margarita', 4500), ('tequila_sunrise', 4500),
                   ('special_le_messager', 5000), ('conso', 3500)]),
    ("Bière", [('kadji_65cl', 2000), ('export_33_65cl', 2000), ('castel_65cl', 2000),
               ('booster_gin_65cl', 2000), ('booster_mangue_65cl', 2000), ('booster_zombie_65cl', 2000),
               ('castle_65cl', 2000), ('doppel_65cl', 2000), ('biere_importee_33cl', 2000)]),
    ("Jus 1 L, sodas, eaux", [('djino_1l', 1500), ('grenadine_1l', 1500), ('schweppes_1l', 1500),
                              ('orangina_1l', 1500), ('vimto_1l', 1500), ('pamplemousse_1l', 1500),
                              ('fanta_33cl', 1000), ('sprite_33cl', 1000), ('coca_cola_33cl', 1000),
                              ('malta_vanpur', 2000), ('bavaria', 2000), ('eau_minerale_05l', 1000),
                              ('eau_minerale_15l', 1500), ('eau_petillante', 2000)]),
    ("Café", [('espresso', 1500), ('macchiato', 1500), ('double_espresso', 2000), ('americano', 2000),
              ('cappuccino', 3000), ('latte', 3000), ('iced_spanish_latte', 3000),
              ('chocolat_chaud', 3000), ('frappe', 2000), ('the_glace', 2000),
              ('the_infusion', 1500), ('the_le_messager', 2000)]),
)


class TestMenuOuverture(unittest.TestCase):
    """La carte suit le menu d'ouverture du client (18.0.1.0.10)."""

    @classmethod
    def setUpClass(cls):
        with open(os.path.join(MODULE, 'data', 'carte_finale.json'), encoding='utf-8') as fichier:
            cls.carte = json.load(fichier)
        cls.produits = {p['cle']: p for p in cls.carte['produits']}

    def test_chaque_ligne_du_menu_est_dans_la_carte_au_prix_du_menu(self):
        vus = set()
        for rubrique, lignes in MENU_OUVERTURE:
            for cle, prix in lignes:
                self.assertIn(cle, self.produits, rubrique)
                self.assertNotIn(cle, vus, cle)
                vus.add(cle)
                produit = self.produits[cle]
                self.assertEqual(produit['prix'], prix, produit['nom'])
                self.assertTrue(produit['disponible_pdv'], produit['nom'])
                self.assertIs(produit.get('menu_ouverture'), True, produit['nom'])
                # un ancien prix n'est jamais le prix du menu
                self.assertNotIn(prix, produit.get('prix_precedents') or [], produit['nom'])
        self.assertEqual(len(vus), 139)
        marques = {p['cle'] for p in self.carte['produits'] if p.get('menu_ouverture')}
        self.assertEqual(marques, vus)

    def test_boissons_du_menu_en_bouteille_suivies_en_stock(self):
        rubriques = dict(MENU_OUVERTURE)
        for rubrique in ("Vins blancs", "Vins rouges", "Rosés", "Vins mousseux", "Whisky / vodka",
                         "Champagnes", "Bière", "Jus 1 L, sodas, eaux"):
            for cle, _prix in rubriques[rubrique]:
                self.assertTrue(self.produits[cle]['suivi_stock'], cle)
        for cle, _prix in rubriques["Cocktails"] + rubriques["Café"]:
            self.assertFalse(self.produits[cle]['suivi_stock'], cle)

    def test_regle_du_prix_a_la_mise_a_niveau(self):
        produit = {'prix': 2500, 'prix_precedents': [2000]}
        self.assertIsNone(plan_prix.prix_a_poser(2500.0, produit), "déjà au prix du menu")
        self.assertEqual(plan_prix.prix_a_poser(2000.0, produit), 'change', "ancien prix du module")
        self.assertEqual(plan_prix.prix_a_poser(2200.0, produit), 'garde', "prix du client")
        self.assertEqual(plan_prix.prix_a_poser(2000.0, {'prix': 2500}), 'garde',
                         "sans ancien prix connu, rien n'est changé")
        self.assertIsNone(plan_prix.prix_a_poser(0, {'prix': 0}))
        # une fois, à la mise à niveau vers 18.0.1.0.10 : le menu d'ouverture
        menu = {'prix': 2000, 'menu_ouverture': True}
        self.assertEqual(plan_prix.prix_a_poser(2200.0, menu, True), 'change')
        self.assertIsNone(plan_prix.prix_a_poser(2000.0, menu, True))
        self.assertEqual(plan_prix.prix_a_poser(2200.0, menu), 'garde')
        self.assertEqual(plan_prix.prix_a_poser(2700.0, {'prix': 2000}, True), 'garde',
                         "absent du menu d'ouverture : gardé")

    def test_plan_prix_sans_odoo(self):
        with open(CHEMIN_PRIX, encoding='utf-8') as fichier:
            self.assertNotIn('odoo', fichier.read())


if __name__ == '__main__':
    unittest.main()
