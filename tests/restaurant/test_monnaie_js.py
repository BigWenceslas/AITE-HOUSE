# -*- coding: utf-8 -*-
"""La monnaie rendue (`monnaieHorsEspeces`,
addons/aite_pos_restaurant/static/src/utils/monnaie.js), essayée telle quelle
avec Node.js, hors d'Odoo : « Valider » est refusé quand la monnaie à rendre
dépasse les espèces payées (Odoo la sortirait du tiroir des Espèces alors
qu'elle vient d'un paiement sur « Emporté », Orange Money, Banque…). Le
refus lui-même est essayé par le tour AiteMonnaieHorsEspecesTour.

Sans Node.js sur la machine, ces tests sont sautés.

    python3 -m unittest tests/restaurant/test_monnaie_js.py
"""
import os
import shutil
import subprocess
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, '..', '..', 'addons', 'aite_pos_restaurant', 'static', 'src', 'utils',
                      'monnaie.js')
NODE = shutil.which('node')

ESSAIS = r'''
import assert from "node:assert/strict";
import { monnaieHorsEspeces } from "./monnaie.mjs";

const essais = [];
const essai = (nom, f) => essais.push([nom, f]);

essai("2 000 dus, 3 500 tapés sur Emporté : 1 500 hors des espèces", () => {
    assert.equal(monnaieHorsEspeces(1500, 0, 1), 1500);
});

essai("monnaie rendue sur des espèces payées : rien à dire", () => {
    assert.equal(monnaieHorsEspeces(1500, 5000, 1), 0);
    assert.equal(monnaieHorsEspeces(1500, 1500, 1), 0);
    // 2 000 en Emporté + 5 000 en espèces pour 4 000 : 3 000 rendus sur 5 000.
    assert.equal(monnaieHorsEspeces(3000, 5000, 1), 0);
});

essai("une partie seulement couverte par les espèces", () => {
    assert.equal(monnaieHorsEspeces(3000, 1000, 1), 2000);
});

essai("pas de monnaie, remboursement, arrondi : rien", () => {
    assert.equal(monnaieHorsEspeces(0, 0, 1), 0);
    assert.equal(monnaieHorsEspeces(-2000, 0, 1), 0);
    assert.equal(monnaieHorsEspeces(0.004, 0, 0.01), 0);
    assert.equal(monnaieHorsEspeces(0.02, 0, 0.01), 0.02);
    assert.equal(monnaieHorsEspeces(undefined, undefined), 0);
    // Une ligne d'espèces négative ne compte pas comme des espèces payées.
    assert.equal(monnaieHorsEspeces(500, -500, 1), 500);
});

let echecs = 0;
for (const [nom, f] of essais) {
    try {
        f();
        console.log(`OK ${nom}`);
    } catch (erreur) {
        echecs++;
        console.log(`ÉCHEC ${nom} : ${erreur.message}`);
    }
}
console.log(`${essais.length - echecs}/${essais.length}`);
process.exit(echecs ? 1 : 0);
'''


@unittest.skipUnless(NODE, "Node.js absent")
class TestMonnaieJs(unittest.TestCase):

    def test_monnaie_hors_especes(self):
        with tempfile.TemporaryDirectory() as dossier:
            shutil.copy(SOURCE, os.path.join(dossier, 'monnaie.mjs'))
            essais = os.path.join(dossier, 'essais.mjs')
            with open(essais, 'w', encoding='utf-8') as fichier:
                fichier.write(ESSAIS)
            sortie = subprocess.run([NODE, essais], capture_output=True, text=True, timeout=60,
                                    cwd=dossier)
        self.assertEqual(sortie.returncode, 0, sortie.stdout + sortie.stderr)
        self.assertIn("4/4", sortie.stdout)


if __name__ == '__main__':
    unittest.main()
