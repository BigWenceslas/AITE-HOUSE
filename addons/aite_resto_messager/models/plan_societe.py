# -*- coding: utf-8 -*-
"""La société du client sur le ticket (18.0.1.0.8) : règles sans Odoo,
essayées telles quelles (tests/restaurant/test_messager_logic.py).

La fiche de réglages donnée au client le 19/12/2026 lui a fait écrire le NIU
et le RC dans l'en-tête personnalisé du ticket de la caisse (« NIU : … »,
« RC : … », champ ``receipt_header``) et laisser le « N° TVA » vide. La pose
de la société (models/carte.py, ``_poser_societe_client``) ne remplit alors
ni le N° TVA ni l'« ID de la société » pour ce que l'en-tête dit déjà : le
ticket ne l'imprime pas deux fois.
"""
import re

# Les mots qui, dans l'en-tête du ticket, disent le numéro (« RCCM » : le
# registre du commerce et du crédit mobilier, le nom OHADA du RC).
MOTS = {
    'niu': ('NIU',),
    'rc': ('RC', 'RCCM'),
}
# Un numéro plus court n'est pas cherché tel quel dans l'en-tête (trop de
# rencontres par hasard) : seul le mot compte.
LONGUEUR_MINI = 5


def _compact(texte):
    """Le texte sans espaces ni ponctuation, en majuscules :
    « RC/DLA/2020 - B 1 » → « RCDLA2020B1 »."""
    return re.sub(r'[^0-9A-Z]+', '', (texte or '').upper())


def entete_dit(entete, cle, valeur=''):
    """L'en-tête du ticket ``entete`` dit-il déjà le NIU (``cle`` 'niu') ou
    le RC ('rc') ? Oui s'il porte le mot en entier (« NIU : … », « RC: … »,
    « RCCM … » ; majuscules ou minuscules, pas à l'intérieur d'un autre mot :
    « Arc » ou « Bureau » ne comptent pas), ou le numéro ``valeur`` lui-même
    (comparés sans espaces ni ponctuation)."""
    if not entete:
        return False
    for mot in MOTS.get(cle, ()):
        if re.search(r'(?<![0-9A-Za-z])%s(?![0-9A-Za-z])' % re.escape(mot), entete,
                     flags=re.IGNORECASE):
            return True
    numero = _compact(valeur)
    return len(numero) >= LONGUEUR_MINI and numero in _compact(entete)
