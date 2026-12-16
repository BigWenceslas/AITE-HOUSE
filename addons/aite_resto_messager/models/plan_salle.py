# -*- coding: utf-8 -*-
"""Le plan de la salle du Messager : UNE salle, tables 1 à 81 (demande du
client du 16/12/2026). Fichier Python pur, sans import d'Odoo : il est testé
tel quel par tests/restaurant/test_messager_logic.py.

Le plan retenu — 12 colonnes × 7 rangées, dans l'ordre des numéros (1 à 12,
13 à 24, … 73 à 81), tables carrées de 74 × 64 pixels au pas de 84 × 72 — est
le seul des plans essayés qui montre les 81 tables sans défilement sur une
tablette en paysage de 1 024 × 768 comme de 1 280 × 800, avec des tables d'au
moins 60 pixels dans les deux sens (emprise : 1 008 × 504 pixels).

Jusqu'en 18.0.1.0.1 le module posait 12 tables (3 rangées de 4, plus
grandes) : ``table_d_origine`` garde ce dessin, pour reconnaître à la mise à
niveau une table restée telle que le module l'avait posée.
"""

NB_TABLES = 81
NB_TABLES_ORIGINE = 12
COLONNES = 12
LARGEUR, HAUTEUR = 74, 64
PAS_H, PAS_V = 84, 72
MARGE_H, MARGE_V = 10, 8
PLACES = 4

# Les champs de restaurant.table qui dessinent une table.
CHAMPS_DESSIN = ('shape', 'seats', 'width', 'height', 'position_h', 'position_v')
CHAMPS_POSITION = ('position_h', 'position_v')
CHAMPS_TAILLE = ('shape', 'seats', 'width', 'height')
# Les états (``etat_table``) d'une table dessinée par le module, hier ou
# aujourd'hui : ils désignent la salle du module quand la caisse en a plusieurs.
ETATS_DU_MODULE = ('plan', 'origine', 'a_demi')


def table_du_plan(numero):
    """Le dessin de la table ``numero`` (1 à 81) dans le plan de 81 tables."""
    rangee, colonne = divmod(numero - 1, COLONNES)
    return {
        'shape': 'square', 'seats': PLACES, 'width': LARGEUR, 'height': HAUTEUR,
        'position_h': MARGE_H + PAS_H * colonne, 'position_v': MARGE_V + PAS_V * rangee,
    }


def table_d_origine(numero):
    """Le dessin de la table ``numero`` (1 à 12) tel que le module le posait
    jusqu'en 18.0.1.0.1 : 3 rangées de 4 (carrées de 4 places, rondes de 2,
    deux grandes de 6). ``None`` au-delà de 12."""
    if not 1 <= numero <= NB_TABLES_ORIGINE:
        return None
    rangee, colonne = divmod(numero - 1, 4)
    forme, places, largeur, hauteur = (
        ('square', 4, 120, 120) if rangee == 0 else
        ('round', 2, 110, 110) if rangee == 1 else
        ('square', 6 if numero in (9, 10) else 4, 160 if numero in (9, 10) else 120, 120))
    return {
        'shape': forme, 'seats': places, 'width': largeur, 'height': hauteur,
        'position_h': 60 + 220 * colonne, 'position_v': 50 + 180 * rangee,
    }


def etat_table(numero, dessin, active=True, dans_la_salle=True, seule=True):
    """Où en est la table ``numero`` trouvée dans la base ? ``dessin`` : ses
    valeurs pour CHAMPS_DESSIN.

    - ``'plan'`` : déjà dessinée comme dans le plan de 81 tables ;
    - ``'origine'`` : restée exactement telle que le module la posait jusqu'en
      18.0.1.0.1 (tables 1 à 12) ;
    - ``'a_demi'`` : taille d'origine, place du nouveau plan — une table qui
      avait une addition ouverte au passage, seulement déplacée ;
    - ``'odoo'`` : la table 1 qu'Odoo pose d'office avec une salle neuve
      (1 place, en 100 × 100) ;
    - ``'client'`` : tout le reste (déplacée, redimensionnée, archivée, rangée
      dans une autre salle, numéro porté par deux tables) : elle est au client.
    """
    if not (active and dans_la_salle and seule):
        return 'client'
    plan, origine = table_du_plan(numero), table_d_origine(numero)
    if numero == 1 and (dessin.get('position_h'), dessin.get('position_v'),
                        dessin.get('seats')) == (100, 100, 1):
        return 'odoo'

    def pareil(attendu, champs):
        return all(dessin.get(c) == attendu[c] for c in champs)

    if pareil(plan, CHAMPS_DESSIN):
        return 'plan'
    if origine and pareil(origine, CHAMPS_DESSIN):
        return 'origine'
    if origine and pareil(origine, CHAMPS_TAILLE) and pareil(plan, CHAMPS_POSITION):
        return 'a_demi'
    return 'client'


def decision_table(numero, etat, reprise, addition_ouverte=False):
    """Que faire de la table ``numero`` au passage à 81 tables ?

    ``etat`` : ``None`` si aucune table de la caisse ne porte ce numéro, sinon
    le résultat de ``etat_table`` ; ``reprise`` : la base avait déjà reçu la
    salle de 12 tables (mise à niveau depuis 18.0.1.0.1 ou avant).

    - ``'creer'`` : la créer à sa place du plan ;
    - ``'absente'`` : ne rien faire — table 1 à 12 que la base avait reçue et
      que le client a supprimée ou renumérotée : elle ne revient pas ;
    - ``'replacer'`` : table d'origine intacte, sans addition ouverte (ou
      table 1 posée d'office par Odoo, à la première pose) : place et taille
      du nouveau plan ;
    - ``'deplacer'`` : table d'origine intacte avec une addition ouverte :
      seulement sa place (rien d'autre ne change sur une table en service) ;
    - ``'finir'`` : table seulement déplacée la fois précédente, addition
      réglée depuis : elle prend sa taille ;
    - ``'attendre'`` : seulement déplacée, addition toujours ouverte ;
    - ``'laisser'`` : déjà au plan, ou table du client : jamais modifiée.
    """
    if etat is None:
        return 'absente' if reprise and numero <= NB_TABLES_ORIGINE else 'creer'
    if etat == 'origine' and reprise:
        return 'deplacer' if addition_ouverte else 'replacer'
    if etat == 'odoo' and not reprise:
        return 'replacer'
    if etat == 'a_demi':
        return 'attendre' if addition_ouverte else 'finir'
    return 'laisser'
