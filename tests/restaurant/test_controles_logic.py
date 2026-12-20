# -*- coding: utf-8 -*-
"""Le rapport avant fermeture — règles sans Odoo (18.0.1.0.26).

``addons/aite_pos_restaurant/models/controles.py`` est un fichier Python pur :
il est chargé tel quel, c'est le code livré qui est testé. Les montants sont
ceux de la journée type du test Odoo ``test_rapport_fermeture.py``.

Lancer : python3 -m unittest discover -s tests/restaurant -p "test_*.py"
"""
import importlib.util
import os
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, '..', '..', 'addons', 'aite_pos_restaurant',
                   'models', 'controles.py')


def _charger():
    spec = importlib.util.spec_from_file_location('aite_controles', SRC)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


controles = _charger()


class TestFormules(unittest.TestCase):

    def test_le_fichier_ne_depend_pas_d_odoo(self):
        with open(SRC, encoding='utf-8') as fichier:
            source = fichier.read()
        self.assertNotIn('import odoo', source)
        self.assertNotIn('from odoo', source)

    def test_attendu_des_especes(self):
        # fond 50 000, encaissé 24 000, monnaie −12 000, remboursé −1 000,
        # entrée 5 000 et sortie 10 000.
        self.assertEqual(controles.attendu_especes(50000, 24000, -12000, -1000, -5000), 56000)
        self.assertEqual(controles.attendu_especes(0, 0, 0, 0, 0), 0)

    def test_ecart(self):
        self.assertEqual(controles.ecart(49000, 56000), -7000)
        self.assertEqual(controles.ecart(56000, 56000), 0)

    def test_monnaie_hors_especes(self):
        # Orange Money 10 000 pour 4 000 : 6 000 rendus pris au tiroir.
        self.assertEqual(controles.monnaie_hors_especes(
            [(10000, False, False), (-6000, True, True)]), 6000)
        # Espèces 10 000 pour 4 000 : normal.
        self.assertEqual(controles.monnaie_hors_especes(
            [(10000, False, True), (-6000, True, True)]), 0)
        # 3 000 en espèces + 7 000 OM pour 4 000 : 3 000 de trop.
        self.assertEqual(controles.monnaie_hors_especes(
            [(3000, False, True), (7000, False, False), (-6000, True, True)]), 3000)
        self.assertEqual(controles.monnaie_hors_especes([]), 0)
        # Un remboursement en espèces n'est pas de la monnaie donnée.
        self.assertEqual(controles.monnaie_hors_especes([(-1000, False, True)]), 0)

    def test_etats(self):
        self.assertEqual(controles.etat_du_rapport('opened'),
                         ('avant', "AVANT FERMETURE (provisoire)"))
        self.assertEqual(controles.etat_du_rapport('closing_control'),
                         ('en_cours', "EN COURS DE FERMETURE"))
        self.assertEqual(controles.etat_du_rapport('closed'), ('fermee', "SESSION FERMÉE"))
        self.assertEqual(controles.etat_du_rapport('opening_control')[0], 'pas_ouverte')
        self.assertEqual(controles.etat_du_rapport('inconnu')[0], 'avant')

    def test_motif_du_mouvement(self):
        f = controles.motif_du_mouvement
        self.assertEqual(f("POS/00001-out-Achat glace", "POS/00001"), "Achat glace")
        self.assertEqual(f("POS/00001-sortie-Taxi - retour", "POS/00001"), "Taxi - retour")
        self.assertEqual(f("POS/00001-out-", "POS/00001"), "")
        self.assertEqual(f("POS/00001-in", "POS/00001"), "")
        self.assertEqual(f("Monnaie", "POS/00001"), "Monnaie")
        self.assertEqual(f(False, "POS/00001"), "")


class TestPoints(unittest.TestCase):

    FAITS = {
        'ouvertes_nombre': 4, 'ouvertes_montant': 22500, 'ouvertes_envoyees_nombre': 3,
        'ouvertes_envoyees_montant_texte': "20 500 F", 'ouvertes_payees_montant': 2000,
        'ouvertes_payees_montant_texte': "2 000 F",
        'monnaie_hors_especes_nombre': 1, 'monnaie_hors_especes_montant': 6000,
        'monnaie_hors_especes_modes': "Orange Money",
        'sans_code_nombre': 1, 'sans_code_montant': 3000,
        'sorties_nombre': 1, 'sorties_montant': -10000, 'sorties_sans_motif': 0,
        'a_compter': [{'nom': "Emporté", 'montant': 2000, 'nombre': 1}],
        'a_rapprocher': [{'nom': "Orange Money", 'montant': 12000, 'nombre': 2},
                         {'nom': "Banque", 'montant': 0, 'nombre': 0}],
        'offerts_nombre': 1, 'offerts_montant': 1000, 'tickets_zero': 1,
        'remboursements_nombre': 1, 'remboursements_montant': -1000,
        # Écartés du lot par le client (20/12/2026) : plus jamais des points.
        'sans_ecart_maximum': True, 'ecart_ouverture': -9000,
    }

    def test_ordre_et_montants(self):
        points = controles.points_a_controler(self.FAITS)
        self.assertEqual([p['cle'] for p in points], [
            'ouvertes', 'monnaie_hors_especes', 'sans_code',
            'a_rapprocher', 'sorties', 'a_compter', 'prix', 'remboursements',
            'tickets_zero'])
        ouvertes = points[0]
        self.assertEqual((ouvertes['montant'], ouvertes['nombre'], ouvertes['gravite']),
                         (22500, 4, 'manque'))
        self.assertIn("dont 3 déjà envoyées", ouvertes['detail'])
        self.assertIn("2 000 F déjà saisis", ouvertes['detail'])
        sorties = next(p for p in points if p['cle'] == 'sorties')
        self.assertEqual((sorties['montant'], sorties['gravite']), (-10000, 'controle'))
        self.assertNotIn('reglage', {p['gravite'] for p in points})
        monnaie = next(p for p in points if p['cle'] == 'monnaie_hors_especes')
        self.assertIn("au-delà du dû sur Orange Money", monnaie['detail'])
        self.assertNotIn("Mobile Money", monnaie['detail'])

    def test_rien_a_signaler(self):
        self.assertEqual(controles.points_a_controler({}), [])

    def test_une_sortie_sans_motif_peut_manquer(self):
        points = controles.points_a_controler(
            {'sorties_nombre': 2, 'sorties_montant': -3000, 'sorties_sans_motif': 1})
        self.assertEqual(points[0]['gravite'], 'manque')
        self.assertIn("1 sans motif", points[0]['detail'])

    def test_ecarts(self):
        # L'écart d'ouverture n'est pas un point (décision du 20/12/2026).
        points = controles.points_a_controler({'ecart_comptage': -7000, 'ecart_ouverture': -9000})
        self.assertEqual([(p['cle'], p['montant'], p['gravite']) for p in points],
                         [('ecart_comptage', -7000, 'manque')])
        points = controles.points_a_controler({'ecart_comptage': 500})
        self.assertEqual(points[0]['gravite'], 'controle')
        self.assertIn("plus d'argent", points[0]['detail'])

    def test_zero_de_la_devise(self):
        """Un écart d'arrondi n'est pas un point."""
        points = controles.points_a_controler(
            {'ecart_comptage': 0.004}, est_zero=lambda m: abs(m) < 0.5)
        self.assertEqual(points, [])

    def test_en_attente_d_abord(self):
        points = controles.points_a_controler(dict(self.FAITS, en_attente=2))
        self.assertEqual(points[1]['cle'], 'ouvertes')
        self.assertTrue(any(p['cle'] == 'en_attente' for p in points))

    def test_additions_annulees_sans_envoi(self):
        """Décision du 20/12/2026 : la table 12 (5 000, rien d'envoyé)
        annulée ; un point « manque », avec son montant, avant les points
        « à contrôler »."""
        points = controles.points_a_controler({
            'sans_envoi_nombre': 1, 'sans_envoi_produits': 2, 'sans_envoi_montant': 5000,
            'sans_envoi_sans_code': 2, 'remboursements_nombre': 1,
            'remboursements_montant': -9000})
        self.assertEqual([(p['cle'], p['montant'], p['nombre'], p['gravite']) for p in points],
                         [('sans_envoi', 5000, 1, 'manque'),
                          ('remboursements', -9000, 1, 'controle')])
        self.assertIn("1 addition annulée avec des produits jamais envoyés en cuisine ou au bar (2 produits)",
                      points[0]['detail'])
        self.assertIn("2 produits sans code ni motif", points[0]['detail'])
        # Avec le code et le motif de « Annuler ces tables » : pas de mention.
        point = controles.points_a_controler({
            'sans_envoi_nombre': 2, 'sans_envoi_produits': 3, 'sans_envoi_montant': 7000})[0]
        self.assertNotIn("sans code", point['detail'])

    def test_autres_points(self):
        cles = {p['cle'] for p in controles.points_a_controler({
            'sans_trace_nombre': 1, 'sans_trace_montant': 2000,
            'fermeture_nombre': 3, 'fermeture_montant': 20500,
            'avant_ouverture_nombre': 1, 'avant_ouverture_montant': 1000,
            'ardoises_especes_nombre': 1, 'ardoises_especes_montant': 1000,
            'hors_droits_nombre': 1, 'hors_droits_montant': 1000,
            'precedentes_nombre': 1, 'precedentes_montant': 500,
            'remises_nombre': 1, 'remises_montant': 100,
            'prix_baisses_nombre': 1, 'prix_baisses_montant': 200,
        })}
        self.assertEqual(cles, {'sans_trace', 'fermeture', 'avant_ouverture',
                                'ardoises_especes', 'hors_droits', 'precedentes', 'prix'})


    def test_paiements_sur_des_additions_annulees(self):
        """Contrôle du 20/12/2026 : 5 850 d'espèces saisis sur la table 16,
        puis la table annulée « Client parti »."""
        points = controles.points_a_controler({
            'paiements_annules_nombre': 2, 'paiements_annules_additions': 1,
            'paiements_annules_montant': 7850, 'paiements_annules_especes': 5850,
            'paiements_annules_especes_texte': "5 850 F",
            'remboursements_nombre': 1, 'remboursements_montant': -9000})
        point = points[0]
        self.assertEqual((point['cle'], point['montant'], point['nombre'], point['gravite']),
                         ('paiements_annules', 7850, 2, 'manque'))
        self.assertIn("2 paiements saisis sur 1 addition ensuite annulée", point['detail'])
        self.assertIn("5 850 F en espèces", point['detail'])

    def test_monnaie_sans_mode_connu(self):
        points = controles.points_a_controler(
            {'monnaie_hors_especes_nombre': 2, 'monnaie_hors_especes_montant': 3000})
        self.assertIn("2 additions payées avec un montant au-delà du dû sur un mode autre "
                      "que les espèces", points[0]['detail'])


if __name__ == '__main__':
    unittest.main()
