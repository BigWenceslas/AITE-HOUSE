# -*- coding: utf-8 -*-
"""Une couleur par envoi (demande du Messager du 19/12/2026 : « quand je
clique sur J'envoie, la couleur change à chaque fois, pour qu'on sache qu'il
y a une nouvelle commande ») : les règles du serveur (models/regles.py :
``envoi_parti``, ``numero_suivant``, ``couleur_envoi``, ``PALETTE_ENVOIS``)
et leurs jumelles de la caisse (static/src/utils/couleurs.js), essayées
telles quelles avec Node.js, hors d'Odoo ; la palette de la feuille de
style (restaurant.scss) est la même ; ses couleurs sont bien distinctes
entre elles et du gris, pour les daltoniens aussi, et le numéro s'y lit.
(Le plan lui-même est essayé par le tour AiteCouleurEnvoiTour.)

Sans Node.js sur la machine, l'essai de la caisse est sauté.

    python3 -m unittest tests/restaurant/test_couleurs_js.py
"""
import importlib.util
import itertools
import json
import math
import os
import re
import shutil
import subprocess
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
MODULE = os.path.join(HERE, '..', '..', 'addons', 'aite_pos_restaurant')
SOURCE = os.path.join(MODULE, 'static', 'src', 'utils', 'couleurs.js')
SCSS = os.path.join(MODULE, 'static', 'src', 'scss', 'restaurant.scss')
REGLES = os.path.join(MODULE, 'models', 'regles.py')
NODE = shutil.which('node')


def _regles():
    spec = importlib.util.spec_from_file_location('aite_regles_couleurs', REGLES)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


regles = _regles()

NUMEROS = [0, 1, 2, 5, 6, 7, 12, 13, -1, 2.7, "3", "", None, False, "abc"]

# Simulation des daltonismes (Machado, Oliveira et Fernandes, 2009, sévérité
# 1), sur les composantes linéaires.
SIMULATIONS = {
    'normal': None,
    'protanopie': ((0.152286, 1.052583, -0.204868), (0.114503, 0.786281, 0.099216),
                   (-0.003882, -0.048116, 1.051998)),
    'deutéranopie': ((0.367322, 0.860646, -0.227968), (0.280085, 0.672501, 0.047413),
                     (-0.011820, 0.042940, 0.968881)),
    'tritanopie': ((1.255528, -0.076749, -0.178779), (-0.078411, 0.930809, 0.147602),
                   (0.004733, 0.691367, 0.303900)),
}
GRIS_LIBRE = '#DFDFDF'  # rgba(0, 0, 0, 0.125) sur fond blanc
TEXTE_FONCE = '#212529'


def _lineaire(composante):
    c = composante / 255
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def _rgb(hexa):
    return [int(hexa[i:i + 2], 16) for i in (1, 3, 5)]


def _lab(hexa, simulation):
    r, g, b = (_lineaire(c) for c in _rgb(hexa))
    matrice = SIMULATIONS[simulation]
    if matrice:
        r, g, b = (max(0.0, min(1.0, m[0] * r + m[1] * g + m[2] * b)) for m in matrice)
    x = 0.4124 * r + 0.3576 * g + 0.1805 * b
    y = 0.2126 * r + 0.7152 * g + 0.0722 * b
    z = 0.0193 * r + 0.1192 * g + 0.9505 * b

    def f(t):
        return t ** (1 / 3) if t > 0.008856 else 7.787 * t + 16 / 116
    fx, fy, fz = f(x / 0.95047), f(y), f(z / 1.08883)
    return (116 * fy - 16, 500 * (fx - fy), 200 * (fy - fz))


def ecart(a, b, simulation='normal'):
    """L'écart de couleur ΔE (CIE 1976) vu avec ``simulation``."""
    return math.dist(_lab(a, simulation), _lab(b, simulation))


def contraste(a, b):
    """Le rapport de contraste (WCAG 2)."""
    def lum(h):
        r, g, b_ = (_lineaire(c) for c in _rgb(h))
        return 0.2126 * r + 0.7152 * g + 0.0722 * b_
    claire, sombre = sorted([lum(a), lum(b)], reverse=True)
    return (claire + 0.05) / (sombre + 0.05)


class TestReglesCouleurs(unittest.TestCase):
    """La règle du serveur (regles.py)."""

    def test_envoi_parti(self):
        self.assertFalse(regles.envoi_parti([]))
        self.assertTrue(regles.envoi_parti([(0, 1)]), "un nouveau plat")
        self.assertTrue(regles.envoi_parti([(2, 2), (1, 2)]), "une unité de plus")
        self.assertFalse(regles.envoi_parti([(2, 2)]), "le même envoi, renvoyé")
        self.assertFalse(regles.envoi_parti([(3, 2)]), "un bon d'annulation seul")
        self.assertFalse(regles.envoi_parti([(1, 1.0000001)]), "arrondi")
        self.assertTrue(regles.envoi_parti([(3, 2), (0, 1)]), "annulation et nouveau plat")
        self.assertTrue(regles.envoi_parti([(None, '1')]))

    def test_numero_suivant(self):
        self.assertEqual(regles.numero_suivant([]), 1)
        self.assertEqual(regles.numero_suivant([0]), 1)
        self.assertEqual(regles.numero_suivant([2, 0, 3]), 4, "la table et ses groupes")
        self.assertEqual(regles.numero_suivant([None, False]), 1)

    def test_couleur_envoi(self):
        self.assertEqual([regles.couleur_envoi(n) for n in range(0, 14)],
                         [0, 1, 2, 3, 4, 5, 6, 1, 2, 3, 4, 5, 6, 1])
        self.assertEqual(regles.couleur_envoi(-4), 0)
        self.assertEqual(regles.couleur_envoi(None), 0)


class TestPalette(unittest.TestCase):

    def test_six_couleurs(self):
        self.assertEqual([c for _n, c in regles.PALETTE_ENVOIS],
                         ['#0072B2', '#CC79A7', '#F0E442', '#009E73', '#D55E00', '#56B4E9'])

    def test_distinctes_pour_tous(self):
        """Deux couleurs de la palette, et chacune avec le gris d'une table
        libre et le blanc d'une table sans envoi : bien distinctes, vues
        normalement et avec les trois daltonismes (ΔE de plus de 15) ; deux
        couleurs qui se suivent (le 6e envoi et le 7e, au bleu, compris) : de
        plus de 20."""
        couleurs = [c for _n, c in regles.PALETTE_ENVOIS]
        for simulation in SIMULATIONS:
            for a, b in itertools.combinations(couleurs + [GRIS_LIBRE, '#FFFFFF'], 2):
                if {a, b} == {GRIS_LIBRE, '#FFFFFF'}:
                    continue  # le blanc se distingue du gris par ses tirets
                with self.subTest(simulation=simulation, a=a, b=b):
                    self.assertGreater(ecart(a, b, simulation), 15)
            for i, a in enumerate(couleurs):
                b = couleurs[(i + 1) % len(couleurs)]
                with self.subTest(simulation=simulation, suivantes=(a, b)):
                    self.assertGreater(ecart(a, b, simulation), 20)

    def test_numero_lisible(self):
        """Le numéro (gras, 13 points au moins : grand texte) : contraste de
        3 au moins (WCAG 2, AA), avec la couleur de texte choisie, qui est la
        meilleure des deux à 0,2 près."""
        textes = {'#0072B2': '#FFFFFF', '#CC79A7': TEXTE_FONCE, '#F0E442': TEXTE_FONCE,
                  '#009E73': TEXTE_FONCE, '#D55E00': '#FFFFFF', '#56B4E9': TEXTE_FONCE}
        for fond, texte in textes.items():
            with self.subTest(fond=fond):
                self.assertGreaterEqual(contraste(fond, texte), 3.0)
                autre = TEXTE_FONCE if texte == '#FFFFFF' else '#FFFFFF'
                self.assertGreaterEqual(contraste(fond, texte) + 0.2, contraste(fond, autre))

    def test_meme_palette_dans_la_feuille_de_style(self):
        with open(SCSS, encoding='utf-8') as fichier:
            scss = fichier.read()
        liste = re.search(r'\$aite-envois:(.*?);', scss, re.S).group(1)
        lus = re.findall(r'\((\d), (#[0-9A-Fa-f]{6}), (#[0-9A-Fa-f]{3,6})\)', liste)
        self.assertEqual([(int(r), f.upper()) for r, f, _t in lus],
                         [(i + 1, c) for i, (_n, c) in enumerate(regles.PALETTE_ENVOIS)])
        blancs = [int(r) for r, _f, t in lus if t.lower() == '#fff']
        self.assertEqual(blancs, [1, 5], "texte blanc sur le bleu et le vermillon")


ESSAIS = r'''
import assert from "node:assert/strict";
import { PALETTE_ENVOIS, couleurEnvoi, numeroDeLaTable } from "./couleurs.mjs";
import donnees from "./donnees.json" with { type: "json" };

const essais = [];
const essai = (nom, f) => essais.push([nom, f]);

essai("la palette, comme regles.PALETTE_ENVOIS", () => {
    assert.deepEqual(PALETTE_ENVOIS.map((c) => [c.nom, c.fond]), donnees.palette);
});

essai("la couleur d'un numéro, comme regles.couleur_envoi", () => {
    donnees.numeros.forEach((numero, i) => {
        assert.equal(couleurEnvoi(numero), donnees.couleursPython[i], JSON.stringify(numero));
    });
    assert.equal(couleurEnvoi(undefined), 0);
    assert.equal(couleurEnvoi(NaN), 0);
});

essai("le numéro de la table : le plus grand de ses additions ouvertes", () => {
    assert.equal(numeroDeLaTable([]), 0);
    assert.equal(numeroDeLaTable(undefined), 0);
    assert.equal(numeroDeLaTable([0, undefined, false]), 0);
    assert.equal(numeroDeLaTable([2, 0, 3]), 3);
    assert.equal(numeroDeLaTable([7]), 7);
});

let ok = 0;
for (const [nom, f] of essais) {
    try {
        f();
        ok++;
    } catch (e) {
        console.log(`ÉCHEC ${nom} : ${e.message}`);
    }
}
console.log(`${ok}/${essais.length}`);
process.exit(ok === essais.length ? 0 : 1);
'''


@unittest.skipUnless(NODE, "Node.js absent : essais des fonctions de la caisse sautés")
class TestCouleursJs(unittest.TestCase):

    def test_fonctions_pures_de_la_caisse(self):
        donnees = {
            'palette': [list(c) for c in regles.PALETTE_ENVOIS],
            'numeros': NUMEROS,
            'couleursPython': [regles.couleur_envoi(n) for n in NUMEROS],
        }
        with tempfile.TemporaryDirectory() as dossier:
            shutil.copy(SOURCE, os.path.join(dossier, 'couleurs.mjs'))
            with open(os.path.join(dossier, 'donnees.json'), 'w', encoding='utf-8') as fichier:
                json.dump(donnees, fichier)
            essais = os.path.join(dossier, 'essais.mjs')
            with open(essais, 'w', encoding='utf-8') as fichier:
                fichier.write(ESSAIS)
            sortie = subprocess.run([NODE, essais], capture_output=True, text=True, timeout=60,
                                    cwd=dossier)
        self.assertEqual(sortie.returncode, 0, sortie.stdout + sortie.stderr)
        self.assertIn("3/3", sortie.stdout)

    def test_aucun_import(self):
        """Le fichier reste pur : aucun import (il est copié seul pour Node)."""
        with open(SOURCE, encoding='utf-8') as fichier:
            self.assertNotIn("import ", fichier.read())


if __name__ == '__main__':
    unittest.main()
