# -*- coding: utf-8 -*-
"""Garder l'employé identifié (demande du Messager du 19/12/2026 : « pour le
code des serveurs et caissières, on doit pouvoir configurer le délai
d'inactivité, car en pratique entrer le code à chaque fois est un peu
lourd ») : les fonctions pures de la caisse
(addons/aite_pos_restaurant/static/src/utils/identification.js), essayées
telles quelles avec Node.js, hors d'Odoo, et comparées à leur jumelle
Python (models/regles.py : ``minutes_gardees``, ``delai_inactivite``,
``geste_de_responsable``) : le réglage ramené entre 0 et 30 minutes, le délai
d'inactivité (les 5 minutes d'avant à 0), les gestes qui redemandent le code
(chef de salle et au-dessus, un geste inconnu aussi) et le code au toucher
d'une table. (La caisse elle-même est essayée par le tour
AiteIdentificationGardeeTour.)

Sans Node.js sur la machine, ces tests sont sautés.

    python3 -m unittest tests/restaurant/test_identification_js.py
"""
import importlib.util
import json
import os
import shutil
import subprocess
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, '..', '..', 'addons', 'aite_pos_restaurant', 'static', 'src', 'utils',
                      'identification.js')
REGLES = os.path.join(HERE, '..', '..', 'addons', 'aite_pos_restaurant', 'models', 'regles.py')
NODE = shutil.which('node')


def _regles():
    spec = importlib.util.spec_from_file_location('aite_regles_identification', REGLES)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


regles = _regles()

# Les valeurs essayées des deux côtés (Python et caisse).
VALEURS = [0, 1, 2, 5, 29, 30, 31, 120, -1, -30, 2.7, "5", "", None, False, "abc"]

ESSAIS = r'''
import assert from "node:assert/strict";
import {
    DELAI_IDENTIFICATION_MAX, RETOUR_PLAN_PAR_DEFAUT, minutesGardees, delaiInactivite,
    gesteDeResponsable, codeAuToucher,
} from "./identification.mjs";
import donnees from "./donnees.json" with { type: "json" };

const essais = [];
const essai = (nom, f) => essais.push([nom, f]);
const { droits, niveaux, responsable, valeurs, minutesPython, secondesPython,
        responsablesPython } = donnees;

essai("le maximum et le retour au plan d'avant", () => {
    assert.equal(DELAI_IDENTIFICATION_MAX, donnees.maximum);
    assert.equal(RETOUR_PLAN_PAR_DEFAUT, donnees.retourPlan);
});

essai("le réglage ramené entre 0 et 30 minutes, comme regles.minutes_gardees", () => {
    valeurs.forEach((valeur, i) => {
        assert.equal(minutesGardees(valeur), minutesPython[i], `valeur ${JSON.stringify(valeur)}`);
    });
    assert.equal(minutesGardees(undefined), 0);
    assert.equal(minutesGardees(NaN), 0);
    assert.equal(minutesGardees(Infinity), 0);
});

essai("un seul délai d'inactivité, comme regles.delai_inactivite", () => {
    valeurs.forEach((valeur, i) => {
        assert.equal(delaiInactivite(valeur, donnees.retourPlan), secondesPython[i] * 1000,
                     `valeur ${JSON.stringify(valeur)}`);
    });
    assert.equal(delaiInactivite(0), 300000, "0 : les 5 minutes d'avant");
    assert.equal(delaiInactivite(0, undefined), 300000, "délai d'avant absent : 5 minutes");
    assert.equal(delaiInactivite(2), 120000, "2 minutes, pas 5");
    assert.equal(delaiInactivite(10), 600000, "10 minutes, pas 5");
    assert.equal(delaiInactivite(45), 1800000, "au plus 30 minutes");
});

essai("les gestes qui redemandent le code, comme regles.geste_de_responsable", () => {
    for (const geste of Object.keys(droits)) {
        assert.equal(gesteDeResponsable(geste, droits, niveaux, responsable),
                     responsablesPython.includes(geste), geste);
    }
    for (const geste of ["annuler_envoye", "especes", "fermer_caisse", "rembourser", "ardoise",
                         "prix", "creer_produit", "fermer_avec_ecart", "rapport_fermeture"]) {
        assert.equal(gesteDeResponsable(geste, droits, niveaux, responsable), true, geste);
    }
    for (const geste of ["servir", "table_collegue", "encaisser", "rapport_ventes",
                         "vente_sans_table", "ouvrir_caisse"]) {
        assert.equal(gesteDeResponsable(geste, droits, niveaux, responsable), false, geste);
    }
    assert.equal(gesteDeResponsable("inconnu", droits, niveaux, responsable), true,
                 "un geste inconnu : le code");
    assert.equal(gesteDeResponsable("servir", null, null, responsable), true,
                 "tableau absent : le code");
});

essai("le code au toucher d'une table", () => {
    const awa = { id: 1, name: "Awa" };
    assert.equal(codeAuToucher(0, awa), true, "0 : le code à chaque table");
    assert.equal(codeAuToucher(5, null), true, "personne d'identifié : le code");
    assert.equal(codeAuToucher(5, awa), false, "5 minutes, Awa gardée : sans code");
    assert.equal(codeAuToucher(-3, awa), true);
    assert.equal(codeAuToucher(undefined, awa), true, "poste pas encore rechargé : le code");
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


class TestIdentificationPython(unittest.TestCase):
    """La jumelle Python (regles.py)."""

    def test_minutes_gardees(self):
        self.assertEqual(regles.DELAI_IDENTIFICATION_MAX, 30)
        self.assertEqual(regles.minutes_gardees(0), 0)
        self.assertEqual(regles.minutes_gardees(5), 5)
        self.assertEqual(regles.minutes_gardees(31), 30)
        self.assertEqual(regles.minutes_gardees(-2), 0)
        self.assertEqual(regles.minutes_gardees(None), 0)
        self.assertEqual(regles.minutes_gardees("abc"), 0)

    def test_delai_inactivite(self):
        self.assertEqual(regles.delai_inactivite(0), regles.DELAI_RETOUR_PLAN)
        self.assertEqual(regles.delai_inactivite(2), 120)
        self.assertEqual(regles.delai_inactivite(5), 300)
        self.assertEqual(regles.delai_inactivite(99), 1800)

    def test_gestes_de_responsable(self):
        self.assertEqual(regles.NIVEAU_RESPONSABLE, 'superviseur')
        self.assertEqual(regles.gestes_de_responsable(), [
            'annuler_envoye', 'ardoise', 'creer_produit', 'especes', 'fermer_avec_ecart',
            'fermer_caisse', 'prix', 'rapport_fermeture', 'rembourser'])
        self.assertTrue(regles.geste_de_responsable('inconnu'))
        self.assertTrue(regles.geste_de_responsable(None))
        self.assertFalse(regles.geste_de_responsable('encaisser'))
        self.assertFalse(regles.geste_de_responsable('table_collegue'))


@unittest.skipUnless(NODE, "Node.js absent : essais des fonctions de la caisse sautés")
class TestIdentificationJs(unittest.TestCase):

    def test_fonctions_pures_de_la_caisse(self):
        donnees = {
            'droits': regles.DROITS,
            'niveaux': [code for code, _libelle in regles.NIVEAUX],
            'responsable': regles.NIVEAU_RESPONSABLE,
            'maximum': regles.DELAI_IDENTIFICATION_MAX,
            'retourPlan': regles.DELAI_RETOUR_PLAN,
            'valeurs': VALEURS,
            'minutesPython': [regles.minutes_gardees(v) for v in VALEURS],
            'secondesPython': [regles.delai_inactivite(v) for v in VALEURS],
            'responsablesPython': regles.gestes_de_responsable(),
        }
        with tempfile.TemporaryDirectory() as dossier:
            shutil.copy(SOURCE, os.path.join(dossier, 'identification.mjs'))
            with open(os.path.join(dossier, 'donnees.json'), 'w', encoding='utf-8') as fichier:
                json.dump(donnees, fichier)
            essais = os.path.join(dossier, 'essais.mjs')
            with open(essais, 'w', encoding='utf-8') as fichier:
                fichier.write(ESSAIS)
            sortie = subprocess.run([NODE, essais], capture_output=True, text=True, timeout=60,
                                    cwd=dossier)
        self.assertEqual(sortie.returncode, 0, sortie.stdout + sortie.stderr)
        self.assertIn("5/5", sortie.stdout)

    def test_aucun_import(self):
        """Le fichier reste pur : aucun import (il est copié seul pour Node)."""
        with open(SOURCE, encoding='utf-8') as fichier:
            self.assertNotIn("import ", fichier.read())


if __name__ == '__main__':
    unittest.main()
