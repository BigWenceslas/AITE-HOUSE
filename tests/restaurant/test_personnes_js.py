# -*- coding: utf-8 -*-
"""Les fonctions pures du nombre de personnes selon la salle
(addons/aite_pos_restaurant/static/src/utils/personnes.js), essayées telles
quelles avec Node.js, hors d'Odoo : la salle qui demande le nombre de
personnes (case cochée, réglage absent d'un poste pas encore rechargé),
celle qui ne le demande pas (au Messager, « À emporter »), la table réunie
qui suit sa table mère, le bouton du nombre de personnes (montré pour
corriger une addition de plus d'une personne venue d'ailleurs), l'étape
d'une table libre (titre ou nombre d'office) et l'en-tête du ticket (pas
d'« Invités »). (La caisse elle-même est essayée par le
tour AiteSansPersonnesTour.)

Sans Node.js sur la machine, ces tests sont sautés.

    python3 -m unittest tests/restaurant/test_personnes_js.py
"""
import os
import shutil
import subprocess
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, '..', '..', 'addons', 'aite_pos_restaurant', 'static', 'src', 'utils',
                      'personnes.js')
NODE = shutil.which('node')

ESSAIS = r'''
import assert from "node:assert/strict";
import {
    PERSONNES_SANS_QUESTION, tableDeTete, salleDemandePersonnes, boutonPersonnesVisible,
    etapeDeLaTable, personnesDuTicket,
} from "./personnes.mjs";

const essais = [];
const essai = (nom, f) => essais.push([nom, f]);

const salle = { id: 1, name: "Salle", aite_demander_personnes: true };
const emporter = { id: 2, name: "À emporter", aite_demander_personnes: false };
const ancienne = { id: 3, name: "Terrasse" };  // poste pas encore rechargé : pas de réglage
const table = (numero, floor, parent = false) => ({ table_number: numero, floor_id: floor,
                                                   parent_id: parent });

essai("1 personne d'office, jamais 0", () => {
    assert.equal(PERSONNES_SANS_QUESTION, 1);
});

essai("la salle qui demande, celle qui ne demande pas", () => {
    assert.equal(salleDemandePersonnes(table(5, salle)), true);
    assert.equal(salleDemandePersonnes(table(300, emporter)), false);
    assert.equal(salleDemandePersonnes(table(7, ancienne)), true, "réglage absent : on demande");
    assert.equal(salleDemandePersonnes(table(8, false)), true, "sans salle : on demande");
    assert.equal(salleDemandePersonnes(null), true, "sans table : on demande");
    assert.equal(salleDemandePersonnes(undefined), true);
});

essai("une table réunie suit sa table mère", () => {
    const mere = table(300, emporter);
    const fille = table(5, salle, mere);
    assert.equal(tableDeTete(fille), mere);
    assert.equal(salleDemandePersonnes(fille), false);
    const mereSalle = table(5, salle);
    assert.equal(salleDemandePersonnes(table(301, emporter, mereSalle)), true);
    // deux niveaux
    assert.equal(tableDeTete(table(9, salle, table(8, salle, mere))), mere);
    assert.equal(tableDeTete(null), null);
});

essai("le bouton « 4 personnes »", () => {
    assert.equal(boutonPersonnesVisible({ table_id: table(5, salle), customer_count: 4 }), true);
    assert.equal(boutonPersonnesVisible({ table_id: table(300, emporter), customer_count: 1 }),
                 false);
    assert.equal(boutonPersonnesVisible({ table_id: table(300, emporter), customer_count: 4 }),
                 true, "venue de la salle avec 4 personnes : le bouton, pour corriger");
    assert.equal(boutonPersonnesVisible({ table_id: table(300, emporter), customer_count: 2 }),
                 true);
    assert.equal(boutonPersonnesVisible({ table_id: table(300, emporter), customer_count: 0 }),
                 false);
    assert.equal(boutonPersonnesVisible({ table_id: table(7, ancienne), customer_count: 0 }), true);
    assert.equal(boutonPersonnesVisible({ table_id: false, customer_count: 2 }), true,
                 "numéro tapé hors du plan");
    assert.equal(boutonPersonnesVisible({ table_id: false, customer_count: 0 }), false,
                 "vente sans table ou part 12B");
    assert.equal(boutonPersonnesVisible(null), false);
});

essai("l'étape d'une table libre", () => {
    assert.equal(etapeDeLaTable(table(5, salle), "Table 5 — combien ?"), "Table 5 — combien ?");
    assert.equal(etapeDeLaTable(table(300, emporter), "Table 300 — combien ?"), 1);
    assert.equal(etapeDeLaTable(table(7, ancienne), "T7"), "T7");
});

essai("l'en-tête du ticket : pas d'« Invités » pour une table à emporter", () => {
    assert.equal(personnesDuTicket(table(300, emporter), 1), 0);
    assert.equal(personnesDuTicket(table(300, emporter), 4), 0);
    assert.equal(personnesDuTicket(table(5, salle), 4), 4);
    assert.equal(personnesDuTicket(table(7, ancienne), 2), 2);
    assert.equal(personnesDuTicket(table(5, salle, table(300, emporter)), 3), 0,
                 "réunie à une table à emporter");
    assert.equal(personnesDuTicket(false, 2), 2, "sans table");
    assert.equal(personnesDuTicket(null, 0), 0);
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
class TestPersonnesJs(unittest.TestCase):

    def test_fonctions_pures_de_la_caisse(self):
        with tempfile.TemporaryDirectory() as dossier:
            shutil.copy(SOURCE, os.path.join(dossier, 'personnes.mjs'))
            essais = os.path.join(dossier, 'essais.mjs')
            with open(essais, 'w', encoding='utf-8') as fichier:
                fichier.write(ESSAIS)
            sortie = subprocess.run([NODE, essais], capture_output=True, text=True, timeout=60,
                                    cwd=dossier)
        self.assertEqual(sortie.returncode, 0, sortie.stdout + sortie.stderr)
        self.assertIn("6/6", sortie.stdout)

    def test_aucun_import(self):
        """Le fichier reste pur : aucun import (il est copié seul pour Node)."""
        with open(SOURCE, encoding='utf-8') as fichier:
            self.assertNotIn("import ", fichier.read())


if __name__ == '__main__':
    unittest.main()
