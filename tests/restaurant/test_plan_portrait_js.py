# -*- coding: utf-8 -*-
"""Les fonctions pures du dessin portrait de la caisse
(addons/aite_pos_restaurant/static/src/utils/plan_portrait.js), essayées
telles quelles avec Node.js, hors d'Odoo : la tolérance du glissement, la
salle de la référence, la table réunie, les places négatives, le
chevauchement, et la phrase écrite sous le plan quand une salle reste en
paysage. (La caisse elle-même est essayée par le tour AitePlanPortraitTour.)

Sans Node.js sur la machine, ces tests sont sautés.

    python3 -m unittest tests/restaurant/test_plan_portrait_js.py
"""
import os
import shutil
import subprocess
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, '..', '..', 'addons', 'aite_pos_restaurant', 'static', 'src', 'utils',
                      'plan_portrait.js')
NODE = shutil.which('node')

ESSAIS = r'''
import assert from "node:assert/strict";
import {
    TOLERANCE_REFERENCE, lireReference, placePortrait, causePaysage, placesPortrait,
    seChevauchent, zoneEnPortrait, phrasePaysage,
} from "./plan_portrait.mjs";

const essais = [];
const essai = (nom, f) => essais.push([nom, f]);

function table(numero, x, y, l, h, extra = {}) {
    // Place paysage 20;30;150;41 dans la salle 1 ; place portrait (x, y, l, h).
    return {
        table_number: numero, position_h: 20, position_v: 30, width: 150, height: 41,
        floor_id: { id: 1 }, parent_id: false,
        aite_portrait_x: x, aite_portrait_y: y, aite_portrait_largeur: l, aite_portrait_hauteur: h,
        aite_portrait_ref: "20;30;150;41;1", ...extra,
    };
}

essai("lireReference", () => {
    assert.deepEqual(lireReference("8;16;150;41;1"), { place: [8, 16, 150, 41], salle: 1 });
    assert.deepEqual(lireReference("8.5;16;150;41;12"), { place: [8.5, 16, 150, 41], salle: 12 });
    assert.equal(lireReference("8;16;150;41"), null, "référence sans salle");
    assert.equal(lireReference("8;16;a;41;1"), null);
    assert.equal(lireReference(""), null);
    assert.equal(lireReference(false), null);
    assert.equal(lireReference(undefined), null);
});

essai("une table à sa place a sa place portrait", () => {
    assert.deepEqual(placePortrait(table(5, 6, 24, 120, 54)), { x: 6, y: 24, largeur: 120, hauteur: 54 });
    // floor_id donné comme un nombre (objet simple)
    assert.ok(placePortrait(table(5, 6, 24, 120, 54, { floor_id: 1 })));
    assert.ok(placePortrait(table(5, 0, 0, 120, 54)), "gauche et haut nuls");
});

essai("tolérance : glissée de quelques pixels, la table garde sa place", () => {
    assert.equal(TOLERANCE_REFERENCE, 10);
    for (const d of [0.3, 3, 10, -10]) {
        assert.ok(placePortrait(table(5, 6, 24, 120, 54, { position_h: 20 + d })), `h ${d}`);
        assert.ok(placePortrait(table(5, 6, 24, 120, 54, { position_v: 30 + d })), `v ${d}`);
        assert.ok(placePortrait(table(5, 6, 24, 120, 54, { width: 150 + d })), `l ${d}`);
        assert.ok(placePortrait(table(5, 6, 24, 120, 54, { height: 41 + d })), `ht ${d}`);
    }
    for (const d of [10.5, 40, -11]) {
        assert.equal(placePortrait(table(5, 6, 24, 120, 54, { position_h: 20 + d })), null, `h ${d}`);
        assert.equal(placePortrait(table(5, 6, 24, 120, 54, { width: 150 + d })), null, `l ${d}`);
    }
});

essai("pas de place portrait", () => {
    assert.equal(placePortrait(table(5, 6, 24, 0, 54)), null, "largeur nulle");
    assert.equal(placePortrait(table(5, 6, 24, 120, 0)), null, "hauteur nulle");
    assert.equal(placePortrait(table(5, -1, 24, 120, 54)), null, "gauche négative");
    assert.equal(placePortrait(table(5, 6, -2, 120, 54)), null, "haut négatif");
    assert.equal(placePortrait(table(5, 6, 24, 120, 54, { aite_portrait_ref: false })), null, "sans référence");
    assert.equal(placePortrait(table(5, 6, 24, 120, 54, { floor_id: { id: 2 } })), null, "changée de salle");
    assert.equal(placePortrait(table(5, 6, 24, 120, 54, { parent_id: { id: 9 } })), null, "réunie");
    assert.equal(placePortrait(null), null);
});

essai("chevauchement", () => {
    const a = { x: 0, y: 0, largeur: 10, hauteur: 10 };
    assert.ok(seChevauchent(a, { x: 9, y: 9, largeur: 5, hauteur: 5 }));
    assert.ok(!seChevauchent(a, { x: 10, y: 0, largeur: 5, hauteur: 5 }), "bord commun");
    assert.ok(!seChevauchent(a, { x: 0, y: 10, largeur: 5, hauteur: 5 }), "bord commun");
});

essai("causePaysage et placesPortrait", () => {
    const t5 = table(5, 6, 24, 120, 54);
    const t6 = table(6, 6, 84, 120, 54);
    assert.equal(causePaysage([t5, t6]), null);
    const places = placesPortrait([t5, t6]);
    assert.equal(places.size, 2);
    assert.deepEqual(places.get(t6), { x: 6, y: 84, largeur: 120, hauteur: 54 });
    const t40 = table(40, 0, 0, 0, 0);
    const cause = causePaysage([t5, t40, t6]);
    assert.deepEqual(cause.sansPlace, [t40]);
    assert.equal(cause.chevauchement, null);
    assert.equal(placesPortrait([t5, t40, t6]), null);
    const t7 = table(7, 6, 60, 120, 54);
    assert.deepEqual(causePaysage([t5, t6, t7]).chevauchement, [t5, t7]);
    assert.equal(placesPortrait([t5, t6, t7]), null);
    assert.deepEqual(causePaysage([]), { sansPlace: [], chevauchement: null });
    assert.equal(placesPortrait([]), null);
    assert.equal(placesPortrait(undefined), null);
});

essai("zoneEnPortrait", () => {
    assert.ok(zoneEnPortrait(600, 803));
    assert.ok(!zoneEnPortrait(960, 500));
    assert.ok(!zoneEnPortrait(600, 600), "carré : paysage");
    assert.ok(!zoneEnPortrait(0, 100));
});

essai("phrasePaysage", () => {
    const t5 = table(5, 6, 24, 120, 54);
    assert.equal(phrasePaysage(null), "");
    assert.equal(phrasePaysage({ sansPlace: [], chevauchement: null }), "");
    assert.equal(
        phrasePaysage({ sansPlace: [table(40, 0, 0, 0, 0)], chevauchement: null }),
        "Plan affiché en largeur\u00a0: la table 40 n'a pas de place sur le dessin portrait " +
            "(ajoutée, déplacée ou agrandie dans «\u00a0Modifier le plan\u00a0»). Prévenez le responsable."
    );
    const plusieurs = [41, 7, 40].map((n) => table(n, 0, 0, 0, 0));
    assert.ok(phrasePaysage({ sansPlace: plusieurs, chevauchement: null }).includes(
        "les tables 7, 40, 41 n'ont pas de place sur le dessin portrait (ajoutées, déplacées ou agrandies"));
    const six = [1, 2, 3, 4, 5, 6].map((n) => table(n, 0, 0, 0, 0));
    assert.ok(phrasePaysage({ sansPlace: six, chevauchement: null }).includes("les tables 1, 2, 3, 4… n'ont"));
    assert.equal(
        phrasePaysage({ sansPlace: [], chevauchement: [t5, table(7, 0, 0, 1, 1)] }),
        "Plan affiché en largeur\u00a0: les tables 5 et 7 se recouvrent sur le dessin portrait. " +
            "Prévenez le responsable."
    );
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
class TestPlanPortraitJs(unittest.TestCase):

    def test_fonctions_pures_de_la_caisse(self):
        with tempfile.TemporaryDirectory() as dossier:
            shutil.copy(SOURCE, os.path.join(dossier, 'plan_portrait.mjs'))
            essais = os.path.join(dossier, 'essais.mjs')
            with open(essais, 'w', encoding='utf-8') as fichier:
                fichier.write(ESSAIS)
            sortie = subprocess.run([NODE, essais], capture_output=True, text=True, timeout=60,
                                    cwd=dossier)
        self.assertEqual(sortie.returncode, 0, sortie.stdout + sortie.stderr)
        self.assertIn("8/8", sortie.stdout)


if __name__ == '__main__':
    unittest.main()
