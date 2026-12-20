# -*- coding: utf-8 -*-
"""18.0.1.0.11 : le mode « Emporté » déjà posé par le module (registre
« mode_paiement:<caisse>:emporte:<id> ») est coché « À compter à part à la
fermeture » (aite_pos_restaurant 18.0.1.0.26) : le rapport avant fermeture le
range sous « À compter à part ». Une seule fois (à la mise à niveau vers
cette version) : décoché ensuite par le client, il le reste. En SQL : rien
d'autre ne change, même si une session de la caisse est ouverte."""
import json
import logging

_logger = logging.getLogger(__name__)


def migrate(cr, version):
    if not version:
        return
    cr.execute("SELECT value FROM ir_config_parameter WHERE key = %s",
               ('aite_resto_messager.elements_poses',))
    ligne = cr.fetchone()
    try:
        elements = json.loads(ligne[0]) if ligne and ligne[0] else []
    except ValueError:
        elements = []
    ids = set()
    for element in elements:
        morceaux = str(element).split(':')
        if len(morceaux) == 4 and morceaux[0] == 'mode_paiement' and morceaux[2] == 'emporte' \
                and morceaux[3].isdigit():
            ids.add(int(morceaux[3]))
    if not ids:
        return
    cr.execute("""UPDATE pos_payment_method SET aite_a_compter = TRUE
                   WHERE id IN %s AND aite_a_compter IS NOT TRUE""", (tuple(sorted(ids)),))
    _logger.info("Le Messager 18.0.1.0.11 : %s mode(s) Emporté « à compter à part ».",
                 cr.rowcount)
