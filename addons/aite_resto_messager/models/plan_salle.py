# -*- coding: utf-8 -*-
"""Le plan de la salle du Messager : UNE salle « Salle », 63 tables en
7 blocs, placées comme sur le dessin du client (16/12/2026) : l'entrée du
public en haut, le comptoir en bas. Fichier Python pur, sans import d'Odoo :
il est testé tel quel par tests/restaurant/test_messager_logic.py.

    Hall 1 (17 à 5)   À emporter (300 à 304)          Hall 2 (34 à 22)
    une colonne       VIP 1 (211 à 200, 3 × 4)        une colonne
    à gauche,         Bridge (18 19 / 21 20)          à droite,
    de haut en bas    VIP 2 (111 à 100, 3 × 4)        de haut en bas
                      Comptoir (4 3 2 1)

Le dessin est calé sur la zone du plan d'une tablette tenue en paysage de
1 024 × 768 (1 024 × 633 pixels une fois la barre, la phrase d'état et la
légende déduites) : les 63 tables y tiennent sans défilement, à leur taille.
Sur un autre écran (la tablette du Messager : 960 × 600 en plein écran ; une
tablette tenue en portrait), la caisse met le plan — tables et image des
noms — à l'échelle de la place (aite_pos_restaurant 18.0.1.0.19). Les tables sont
larges et basses (150 × 41 à 46 pixels) : c'est le prix de 13 tables l'une
sous l'autre dans chaque hall.

Les noms des blocs ne sont pas des tables : ils sont écrits sur l'image de
fond de la salle (``ETIQUETTES``, image data/fond_salle.png fabriquée par
data/fabriquer_fond_salle.py).

Jusqu'en 18.0.1.0.1 le module posait 12 tables (3 rangées de 4, plus
grandes) : ``table_d_origine`` garde ce dessin, pour reconnaître à la mise à
niveau une table restée telle que le module l'avait posée.
"""

# Les blocs, dans l'ordre du dessin : clé → (nom écrit à l'écran, places par
# table). Les places sont une hypothèse dite au client, à corriger par lui.
BLOCS = {
    'comptoir': ("Comptoir", 1),
    'hall1': ("Hall 1", 4),
    'bridge': ("Bridge", 2),
    'hall2': ("Hall 2", 4),
    'vip2': ("VIP 2", 2),
    'vip1': ("VIP 1", 2),
    'emporter': ("À emporter", 1),
}

# Les quatre colonnes du centre (VIP 1, VIP 2, comptoir) et les deux du
# milieu (Bridge).
COLONNES_CENTRE = (196, 357, 518, 679)
LARGEUR = 150


def _colonne(bloc, premier_numero, gauche, haut):
    """13 tables l'une sous l'autre, le plus grand numéro en haut."""
    return [(premier_numero - rang, bloc, gauche, haut + 47 * rang, LARGEUR, 41)
            for rang in range(13)]


def _rangees(bloc, numeros, haut, colonnes=COLONNES_CENTRE):
    """Des rangées de tables de 46 pixels de haut, au pas de 50, dans l'ordre
    où les numéros sont donnés (de gauche à droite, puis la rangée dessous)."""
    return [(numero, bloc, colonnes[rang % len(colonnes)], haut + 50 * (rang // len(colonnes)),
             LARGEUR, 46)
            for rang, numero in enumerate(numeros)]


# (numéro, bloc, gauche, haut, largeur, hauteur), en pixels.
_DESSIN = (
    _colonne('hall1', 17, 8, 16)
    + _colonne('hall2', 34, 866, 16)
    + [(300 + rang, 'emporter', 196 + 129 * rang, 30, 120, 46) for rang in range(5)]
    + _rangees('vip1', range(211, 199, -1), 100)
    + _rangees('bridge', (18, 19, 21, 20), 270, COLONNES_CENTRE[1:3])
    + _rangees('vip2', range(111, 99, -1), 390)
    + _rangees('comptoir', (4, 3, 2, 1), 560)
)
TABLES = {numero: (bloc, gauche, haut, largeur, hauteur)
          for numero, bloc, gauche, haut, largeur, hauteur in _DESSIN}
# Les numéros du plan, du plus petit au plus grand : l'ordre de création des
# tables, donc celui de la liste du téléphone (Odoo la trie par ordre de
# création).
NUMEROS = tuple(sorted(TABLES))
NB_TABLES = len(NUMEROS)
NB_TABLES_ORIGINE = 12
# L'emprise du plan : le coin bas-droit de la table la plus à droite et de la
# plus basse. L'image de fond a exactement cette taille (elle n'agrandit
# jamais la zone qui défile).
EMPRISE = (max(g + l for _b, g, _h, l, _ht in TABLES.values()),
           max(h + ht for _b, _g, h, _l, ht in TABLES.values()))

# Les noms écrits sur l'image de fond : (texte, gauche, haut), en pixels, dans
# les marges laissées entre les blocs.
ETIQUETTES = (
    ("HALL 1", 8, 1),
    ("HALL 2", 866, 1),
    ("▲ ENTRÉE DU PUBLIC", 440, 1),
    ("À EMPORTER", 196, 15),
    ("VIP 1", 196, 85),
    ("BRIDGE", 357, 255),
    ("VIP 2", 196, 375),
    ("COMPTOIR", 196, 545),
)
HAUTEUR_ETIQUETTE = 13

# Les champs de restaurant.table qui dessinent une table.
CHAMPS_DESSIN = ('shape', 'seats', 'width', 'height', 'position_h', 'position_v')
# Les états (``etat_table``) d'une table dessinée par le module, hier ou
# aujourd'hui : ils désignent la salle du module quand la caisse en a plusieurs.
ETATS_DU_MODULE = ('plan', 'origine')


def table_du_plan(numero):
    """Le dessin de la table ``numero`` dans le plan réel ; ``None`` pour un
    numéro qui n'est pas dans le plan."""
    if numero not in TABLES:
        return None
    bloc, gauche, haut, largeur, hauteur = TABLES[numero]
    return {
        'shape': 'square', 'seats': BLOCS[bloc][1], 'width': largeur, 'height': hauteur,
        'position_h': gauche, 'position_v': haut,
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

    - ``'plan'`` : déjà dessinée comme dans le plan réel ;
    - ``'origine'`` : restée exactement telle que le module la posait jusqu'en
      18.0.1.0.1 (tables 1 à 12) ;
    - ``'odoo'`` : la table 1 qu'Odoo pose d'office avec une salle neuve
      (1 place, en 100 × 100) ;
    - ``'client'`` : tout le reste (déplacée, redimensionnée, archivée, rangée
      dans une autre salle, numéro porté par deux tables) : elle est au client.
    """
    if not (active and dans_la_salle and seule):
        return 'client'
    if numero == 1 and (dessin.get('position_h'), dessin.get('position_v'),
                        dessin.get('seats')) == (100, 100, 1):
        return 'odoo'
    for etat, attendu in (('plan', table_du_plan(numero)), ('origine', table_d_origine(numero))):
        if attendu and all(dessin.get(champ) == attendu[champ] for champ in CHAMPS_DESSIN):
            return etat
    return 'client'


def decision_table(numero, etat, reprise):
    """Que faire de la table ``numero`` (un numéro du plan) à la pose du plan
    réel ?

    ``etat`` : ``None`` si aucune table de la caisse ne porte ce numéro, sinon
    le résultat de ``etat_table`` ; ``reprise`` : la base avait déjà reçu la
    salle de 12 tables (mise à niveau depuis 18.0.1.0.1 ou avant).

    - ``'creer'`` : la créer à sa place du plan ;
    - ``'absente'`` : ne rien faire — table 1 à 12 que la base avait reçue et
      que le client a supprimée ou renumérotée : elle ne revient pas ;
    - ``'replacer'`` : table d'origine intacte (ou table 1 posée d'office par
      Odoo, à la première pose) : place, taille, forme et places du plan réel,
      même si une addition y est ouverte — ce ne sont que des champs de
      dessin, l'addition reste sur la table ;
    - ``'laisser'`` : déjà au plan, ou table du client : jamais modifiée.
    """
    if etat is None:
        return 'absente' if reprise and numero <= NB_TABLES_ORIGINE else 'creer'
    if etat == 'origine' and reprise:
        return 'replacer'
    if etat == 'odoo' and not reprise:
        return 'replacer'
    return 'laisser'
