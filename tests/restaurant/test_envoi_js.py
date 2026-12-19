# -*- coding: utf-8 -*-
"""La date d'un envoi en cuisine ou au bar (`dateDEnvoi`,
addons/aite_pos_restaurant/static/src/utils/envoi.js), essayée telle quelle
avec Node.js, hors d'Odoo : l'heure du poste, mais jamais avant l'envoi que
le poste connaît (constat du Messager du 19/12/2026 : une tablette en retard
sur le serveur voyait ses ajouts refusés, R29 à chaque toucher). La caisse
elle-même est essayée par les tours AiteEnvoiHorlogeEnRetardTour et
AiteEnvoiConflitTour.

Sans Node.js sur la machine, ces tests sont sautés.

    python3 -m unittest tests/restaurant/test_envoi_js.py
"""
import os
import shutil
import subprocess
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, '..', '..', 'addons', 'aite_pos_restaurant', 'static', 'src', 'utils',
                      'envoi.js')
NODE = shutil.which('node')

ESSAIS = r'''
import assert from "node:assert/strict";
import { dateDEnvoi } from "./envoi.mjs";

const essais = [];
const essai = (nom, f) => essais.push([nom, f]);

essai("tablette à l'heure : l'heure du poste", () => {
    assert.equal(dateDEnvoi("2026-12-19 08:52:10", "2026-12-19 08:50:00"), "2026-12-19 08:52:10");
});

essai("tablette en retard : la date de l'envoi connu", () => {
    // Le serveur a daté l'envoi précédent à 08:50:00, à son heure ; la
    // tablette retarde de 10 minutes.
    assert.equal(dateDEnvoi("2026-12-19 08:42:10", "2026-12-19 08:50:00"), "2026-12-19 08:50:00");
});

essai("même seconde", () => {
    assert.equal(dateDEnvoi("2026-12-19 08:50:00", "2026-12-19 08:50:00"), "2026-12-19 08:50:00");
});

essai("changement de jour et d'année (texte de largeur fixe)", () => {
    assert.equal(dateDEnvoi("2026-12-31 23:59:59", "2027-01-01 00:00:01"), "2027-01-01 00:00:01");
    assert.equal(dateDEnvoi("2027-01-01 00:00:01", "2026-12-31 23:59:59"), "2027-01-01 00:00:01");
});

essai("aucun envoi connu, ou date illisible : l'heure du poste", () => {
    for (const precedente of [undefined, null, false, "", "2026-12-19", "2026-12-19T08:50:00",
                              "2026-12-19 08:50:00.123", 1734598200]) {
        assert.equal(dateDEnvoi("2026-12-19 08:42:10", precedente), "2026-12-19 08:42:10",
                     String(precedente));
    }
});

essai("heure du poste illisible : rendue telle quelle", () => {
    assert.equal(dateDEnvoi("invalide", "2026-12-19 08:50:00"), "invalide");
    assert.equal(dateDEnvoi(undefined, "2026-12-19 08:50:00"), undefined);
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
class TestEnvoiJs(unittest.TestCase):

    def test_date_d_envoi(self):
        with tempfile.TemporaryDirectory() as dossier:
            shutil.copy(SOURCE, os.path.join(dossier, 'envoi.mjs'))
            essais = os.path.join(dossier, 'essais.mjs')
            with open(essais, 'w', encoding='utf-8') as fichier:
                fichier.write(ESSAIS)
            sortie = subprocess.run([NODE, essais], capture_output=True, text=True, timeout=60,
                                    cwd=dossier)
        self.assertEqual(sortie.returncode, 0, sortie.stdout + sortie.stderr)
        self.assertIn("6/6", sortie.stdout)


if __name__ == '__main__':
    unittest.main()
