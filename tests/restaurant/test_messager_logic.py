# -*- coding: utf-8 -*-
"""
Restaurant Le Messager — le plan de 81 tables et les écrans de cuisine, tests
sans Odoo.

``addons/aite_resto_messager/models/plan_salle.py`` et ``plan_ecrans.py`` sont
des fichiers Python purs, sans import d'Odoo : ils sont chargés tels quels, et
c'est donc le code livré qui est testé, pas une copie.

Lancer : python3 -m unittest discover -s tests/restaurant -p "test_*.py"
"""
import importlib.util
import json
import os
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

# Zone du plan mesurée à l'écran (étude du 16/12/2026), barre, phrase d'état
# et légende déduites : tablette en paysage de 1 024 × 768 et de 1 280 × 800.
ZONES = {'1024x768': (1024, 532), '1280x800': (1280, 592)}


class TestFichiersPurs(unittest.TestCase):

    def test_les_fichiers_ne_dependent_pas_d_odoo(self):
        for chemin in (CHEMIN_SALLE, CHEMIN_ECRANS):
            with open(chemin, encoding='utf-8') as fichier:
                source = fichier.read()
            self.assertNotIn('import odoo', source, chemin)
            self.assertNotIn('from odoo', source, chemin)


class TestPlanDe81Tables(unittest.TestCase):

    def setUp(self):
        self.tables = {n: plan_salle.table_du_plan(n) for n in range(1, plan_salle.NB_TABLES + 1)}

    def test_81_tables_dans_l_ordre_des_numeros(self):
        self.assertEqual(plan_salle.NB_TABLES, 81)
        self.assertEqual(len(self.tables), 81)
        # douze par rangée : 1 à 12, 13 à 24, … 73 à 81
        self.assertEqual(self.tables[1]['position_h'], self.tables[13]['position_h'])
        self.assertEqual(self.tables[12]['position_v'], self.tables[1]['position_v'])
        self.assertGreater(self.tables[13]['position_v'], self.tables[12]['position_v'])
        self.assertEqual((self.tables[1]['position_h'], self.tables[1]['position_v']), (10, 8))
        self.assertEqual((self.tables[81]['position_h'], self.tables[81]['position_v']),
                         (10 + 84 * 8, 8 + 72 * 6))
        rangees = sorted({t['position_v'] for t in self.tables.values()})
        self.assertEqual(len(rangees), 7)

    def test_chaque_table_se_touche_du_doigt(self):
        for numero, table in self.tables.items():
            self.assertGreaterEqual(table['width'], 60, numero)
            self.assertGreaterEqual(table['height'], 60, numero)
            self.assertEqual(table['shape'], 'square', numero)

    def test_aucune_table_n_en_recouvre_une_autre(self):
        tables = list(self.tables.items())
        for i, (a, ta) in enumerate(tables):
            for b, tb in tables[i + 1:]:
                separees = (ta['position_h'] + ta['width'] <= tb['position_h']
                            or tb['position_h'] + tb['width'] <= ta['position_h']
                            or ta['position_v'] + ta['height'] <= tb['position_v']
                            or tb['position_v'] + tb['height'] <= ta['position_v'])
                self.assertTrue(separees, "les tables %d et %d se recouvrent" % (a, b))

    def test_le_plan_tient_sans_defilement_sur_tablette(self):
        droite = max(t['position_h'] + t['width'] for t in self.tables.values())
        bas = max(t['position_v'] + t['height'] for t in self.tables.values())
        self.assertEqual((droite, bas), (1008, 504))
        for nom, (largeur, hauteur) in ZONES.items():
            self.assertLessEqual(droite, largeur, nom)
            self.assertLessEqual(bas, hauteur, nom)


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
        a_demi = dict(origine, position_h=plan['position_h'], position_v=plan['position_v'])
        self.assertEqual(plan_salle.etat_table(5, a_demi), 'a_demi')
        # Le client l'a touchée : déplacée, agrandie, places, forme.
        for champ, valeur in (('position_h', 333), ('width', 200), ('seats', 8),
                              ('shape', 'square')):
            self.assertEqual(plan_salle.etat_table(5, dict(origine, **{champ: valeur})),
                             'client', champ)
        # Archivée, rangée dans une autre salle, numéro porté deux fois.
        self.assertEqual(plan_salle.etat_table(5, origine, active=False), 'client')
        self.assertEqual(plan_salle.etat_table(5, origine, dans_la_salle=False), 'client')
        self.assertEqual(plan_salle.etat_table(5, origine, seule=False), 'client')
        # Une table 13 à 81 n'a pas de dessin d'origine.
        self.assertEqual(plan_salle.etat_table(40, plan_salle.table_d_origine(4)), 'client')
        # La table 1 qu'Odoo pose d'office avec une salle neuve.
        odoo = {'shape': 'square', 'seats': 1, 'width': 130, 'height': 130,
                'position_h': 100, 'position_v': 100}
        self.assertEqual(plan_salle.etat_table(1, odoo), 'odoo')

    def test_decisions_base_neuve(self):
        for numero in (1, 12, 13, 81):
            self.assertEqual(plan_salle.decision_table(numero, None, False), 'creer')
        self.assertEqual(plan_salle.decision_table(1, 'odoo', False), 'replacer')
        # Une table créée à la main avant la pose reste au client, même si elle
        # ressemble à l'ancien dessin.
        self.assertEqual(plan_salle.decision_table(3, 'origine', False), 'laisser')
        self.assertEqual(plan_salle.decision_table(3, 'client', False), 'laisser')

    def test_decisions_mise_a_niveau(self):
        d = plan_salle.decision_table
        self.assertEqual(d(3, 'origine', True), 'replacer')
        self.assertEqual(d(3, 'origine', True, addition_ouverte=True), 'deplacer')
        self.assertEqual(d(3, 'a_demi', True), 'finir')
        self.assertEqual(d(3, 'a_demi', True, addition_ouverte=True), 'attendre')
        self.assertEqual(d(3, 'client', True), 'laisser')
        self.assertEqual(d(3, 'client', True, addition_ouverte=True), 'laisser')
        self.assertEqual(d(3, 'plan', True), 'laisser')
        self.assertEqual(d(1, 'odoo', True), 'laisser')
        # Supprimée ou renumérotée par le client : elle ne revient pas.
        self.assertEqual(d(11, None, True), 'absente')
        self.assertEqual(d(12, None, True), 'absente')
        # Les tables 13 à 81, jamais reçues : créées.
        self.assertEqual(d(13, None, True), 'creer')
        self.assertEqual(d(81, None, True), 'creer')
        # Un numéro déjà porté (table renumérotée par le client) : jamais de doublon.
        self.assertEqual(d(50, 'client', True), 'laisser')

    def test_une_table_n_est_jamais_touchee_deux_fois(self):
        """Après le passage, une table est au plan : plus aucune décision ne
        la modifie."""
        for numero in range(1, 82):
            etat = plan_salle.etat_table(numero, plan_salle.table_du_plan(numero))
            self.assertEqual(etat, 'plan', numero)
            for reprise in (True, False):
                for ouverte in (True, False):
                    self.assertEqual(plan_salle.decision_table(numero, etat, reprise, ouverte),
                                     'laisser')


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
