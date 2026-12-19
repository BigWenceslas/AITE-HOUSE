# -*- coding: utf-8 -*-
"""La société en tête du ticket de caisse (`texteNiu`, `texteRc`,
`logoAImprimer`, addons/aite_pos_restaurant/static/src/utils/ticket.js),
essayée telle quelle avec Node.js, hors d'Odoo (demande du Messager du
19/12/2026 : son NIU et son registre du commerce sur le ticket, pas de
logo). Valeurs FICTIVES. Le ticket lui-même est essayé par les tours
AiteTicketSocieteTour et AiteTicketVraiLogoTour.

Sans Node.js sur la machine, ces tests sont sautés.

    python3 -m unittest tests/restaurant/test_ticket_js.py
"""
import os
import shutil
import subprocess
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, '..', '..', 'addons', 'aite_pos_restaurant', 'static', 'src', 'utils',
                      'ticket.js')
NODE = shutil.which('node')

ESSAIS = r'''
import assert from "node:assert/strict";
import { logoAImprimer, texteNiu, texteRc } from "./ticket.mjs";

const ESP = "\u00a0";
const CM = { code: "CM", vat_label: false };
const essais = [];
const essai = (nom, f) => essais.push([nom, f]);

essai("Cameroun : « NIU : … » au lieu de « N° TVA : … »", () => {
    assert.equal(texteNiu({ vat: "M000000000000X", country_id: CM }), `NIU${ESP}: M000000000000X`);
    assert.equal(texteNiu({ vat: " M000000000000X ", country_id: { code: "cm" } }),
                 `NIU${ESP}: M000000000000X`);
});

essai("pays fiscal du Cameroun, sans pays sur la société", () => {
    assert.equal(texteNiu({ vat: "M000000000000X", account_fiscal_country_id: CM }),
                 `NIU${ESP}: M000000000000X`);
});

essai("autre pays, ou pays qui a son libellé : le texte d'Odoo", () => {
    assert.equal(texteNiu({ vat: "FR00000000000", country_id: { code: "FR" } }), null);
    assert.equal(texteNiu({ vat: "X", country_id: { code: "CM", vat_label: "NUI" } }), null);
    assert.equal(texteNiu({ vat: "X" }), null);
});

essai("pas de numéro : rien", () => {
    for (const vat of [undefined, null, false, "", "  "]) {
        assert.equal(texteNiu({ vat, country_id: CM }), null, String(vat));
    }
    assert.equal(texteNiu(undefined), null);
});

essai("registre du commerce : « RC : … » s'il est rempli", () => {
    assert.equal(texteRc({ company_registry: "RC/TEST/2026/B/0001" }), `RC${ESP}: RC/TEST/2026/B/0001`);
    for (const rc of [undefined, null, false, "", "   "]) {
        assert.equal(texteRc({ company_registry: rc }), "", String(rc));
    }
    assert.equal(texteRc(undefined), "");
});

essai("logo : pas imprimé sans vrai logo, imprimé sinon", () => {
    assert.equal(logoAImprimer({ uses_default_logo: true }), false);
    assert.equal(logoAImprimer({ uses_default_logo: false }), true);
    // Champ absent (caisse pas encore rechargée) : rien ne change.
    assert.equal(logoAImprimer({}), true);
    assert.equal(logoAImprimer(undefined), true);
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
class TestTicketJs(unittest.TestCase):

    def test_societe_sur_le_ticket(self):
        with tempfile.TemporaryDirectory() as dossier:
            shutil.copy(SOURCE, os.path.join(dossier, 'ticket.mjs'))
            essais = os.path.join(dossier, 'essais.mjs')
            with open(essais, 'w', encoding='utf-8') as fichier:
                fichier.write(ESSAIS)
            sortie = subprocess.run([NODE, essais], capture_output=True, text=True, timeout=60,
                                    cwd=dossier)
        self.assertEqual(sortie.returncode, 0, sortie.stdout + sortie.stderr)
        self.assertIn("6/6", sortie.stdout)


if __name__ == '__main__':
    unittest.main()
