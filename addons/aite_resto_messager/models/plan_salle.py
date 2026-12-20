# -*- coding: utf-8 -*-
"""Le plan des salles du Messager. Fichier Python pur, sans import d'Odoo :
il est testé tel quel par tests/restaurant/test_messager_logic.py.

Deux salles sur la caisse, dans cet ordre (onglets de la caisse) :

1. « Salle » : 57 tables en 6 blocs, placées comme sur le dessin du client
   (16/12/2026, halls espacés à sa demande du 18/12/2026, VIP refaits sur
   ses deux dessins du 19/12/2026, « la disposition finale des tables ») :
   l'entrée du public en haut, le comptoir en bas. Numéros 1 à 35 SANS 13
   (demande du client du 18/12/2026 : « après 12 c'est 14 jusqu'à 35 »),
   plus 100 à 111 et 200 à 210 :

    Hall 1 (18 | 17 à 14,  VIP 1 (210 209 208 207 /         Hall 2 (35 | 34 à
    12, 11 | 10 à 5)       206 205 204 / (espace) /         29 | 28 à 23)
    une colonne            203 202 201 200)                 une colonne
    à gauche,              Bridge (19 20 / 22 21)           à droite,
    de haut en bas ;       VIP 2 (111 110 109 108 /         de haut en bas ;
    un espace après        107 106 105 104 /                un espace après
    chaque groupe de       103 102 101 100)                 chaque groupe de
    6 tables, du bas       Comptoir (4 3 2 1)               6 tables, du bas

   (VIP 1 : quatre tables en haut et en bas, trois au milieu, à gauche, au
   centre et à droite, un espace plus grand entre la rangée du milieu et
   celle du bas ; VIP 2 : trois rangées de quatre. Les rangées de quatre
   sont sur les quatre colonnes du Comptoir.)

2. « À emporter » (demande du client du 18/12/2026 : « une deuxième plan
   avec au moins 30 tables pour les emporter », puis 40 le même jour) : 40
   tables, 300 à 339, 1 place chacune, 5 rangées de 8, numéros croissants de
   gauche à droite puis de haut en bas (300 en haut à gauche, 339 en bas à
   droite). La caisse n'y demande pas le nombre de personnes (demande du
   client du 19/12/2026 ; ``personnes_emporter``). Jusqu'en 18.0.1.0.4,
   les tables 300 à 304 étaient un bloc « À emporter » en haut au centre de
   la salle « Salle » (``table_emporter_0104``) : depuis 18.0.1.0.5, elles
   sont dans cette salle, et la place qu'elles laissent en haut au centre de
   la salle « Salle » reste libre.

Les deux dessins sont calés sur la zone du plan d'une tablette tenue en
paysage de 1 024 × 768 (1 024 × 632 pixels une fois la barre, la rangée des
onglets des salles et de la phrase d'état, et la légende déduites : mesuré
le 18/12/2026 avec aite_pos_restaurant 18.0.1.0.20) et ont la même emprise,
1 016 × 621 pixels :
sur un autre écran (la tablette du Messager : 960 × 600 en plein écran ; une
tablette tenue en portrait), la caisse met le plan de la salle affichée —
tables et image des noms — à l'échelle de la place (aite_pos_restaurant
18.0.1.0.19 et 18.0.1.0.20), et les deux salles ont la même échelle. Les tables de la salle
« Salle » sont larges et basses (150 × 40 à 46 pixels) : c'est le prix de
13 tables l'une sous l'autre dans chaque hall, avec deux espaces ; celles de
la salle « À emporter » ont la place d'être grandes (112 × 105 pixels).

Les noms des blocs de la salle « Salle » ne sont pas des tables : ils sont
écrits sur son image de fond (``ETIQUETTES``, image data/fond_salle.png
fabriquée par data/fabriquer_fond_salle.py). La salle « À emporter » n'a pas
d'image : son nom est sur son onglet.

Les anciens dessins sont gardés, pour reconnaître à la mise à niveau une
table restée telle que le module l'avait posée :

- jusqu'en 18.0.1.0.1, 12 tables (3 rangées de 4, plus grandes) :
  ``table_d_origine`` ;
- en 18.0.1.0.2 et 18.0.1.0.3, le plan de 63 tables numérotées 1 à 34
  (Hall 1 17 à 5, Bridge 18 19 / 21 20, Hall 2 34 à 22, À emporter 300 à
  304) : ``table_du_plan_0103``. Depuis 18.0.1.0.4, chaque table 13 à 34 de
  ce plan porte le numéro suivant, à la même place (``renumerotation``) ;
- de 18.0.1.0.2 à 18.0.1.0.4, le bloc « À emporter » (300 à 304) de la salle
  « Salle » : ``table_emporter_0104``. Depuis 18.0.1.0.5, chaque table 300
  à 304 restée à cette place passe dans la salle « À emporter »
  (``etat_emporter``, ``emporter_a_faire``) ;
- de 18.0.1.0.4 à 18.0.1.0.5 (et la première version, non livrée, de
  18.0.1.0.6), la salle « Salle » de 58 tables (VIP 1 211 à 200 et VIP 2
  111 à 100 en 3 rangées de 4, halls sans espace) : ``table_du_plan_0105`` ;
  et la salle « À emporter » de 30 tables (300 à 329, 5 rangées de 6) :
  ``table_emporter_0105``. Depuis 18.0.1.0.6, chaque table restée à sa
  place d'alors prend sa place du nouveau dessin, et les tables que le
  client a retirées sont archivées (``etat_nouveau_plan``, ``etat_retrait``,
  ``nouveau_plan_a_faire`` ; jusqu'en 18.0.1.0.8, 206 à 211 et 107 à 111 ;
  depuis 18.0.1.0.9, la seule 211 : une telle base passe directement au
  plan du moment) ;
- de 18.0.1.0.6 à 18.0.1.0.8, la salle « Salle » de 47 tables (VIP 1 205 204
  / 203 202 / 201 200, VIP 2 106 105 / 104 103 102 / 101 100 ; tables 107 à
  111 et 206 à 211 archivées) : ``table_du_plan_0106``. Depuis 18.0.1.0.9
  (dessins du client du 19/12/2026), chaque table des VIP restée à sa place
  d'alors prend sa place du nouveau dessin, et les tables 107 à 111 et 206
  à 210 reviennent : la table archivée de ce numéro est réactivée (même
  enregistrement, ses ventes passées avec), sinon elle est créée
  (``etat_plan_vip``, ``plan_vip_a_faire``) ; seule la 211 reste archivée.

(Le premier dessin des VIP du 19/12/2026 — VIP 1 de 8 tables, VIP 2 de 11,
53 tables — n'a jamais été livré : remplacé avant livraison par ce dessin,
il n'a pas à être reconnu.)
"""

# Les blocs de la salle « Salle », dans l'ordre du dessin : clé → (nom écrit
# à l'écran, places par table). Les places sont une hypothèse dite au client,
# à corriger par lui.
BLOCS = {
    'comptoir': ("Comptoir", 1),
    'hall1': ("Hall 1", 4),
    'bridge': ("Bridge", 2),
    'hall2': ("Hall 2", 4),
    'vip2': ("VIP 2", 2),
    'vip1': ("VIP 1", 2),
}
# Le nom de la salle principale (créée avec la caisse par aite_pos_restaurant)
# et celui de la deuxième salle, et les places par table de celle-ci (comme
# l'ancien bloc « À emporter » : hypothèse à corriger par le client).
NOM_SALLE = "Salle"
NOM_SALLE_EMPORTER = "À emporter"
PLACES_EMPORTER = 1

# Les quatre colonnes du centre (Comptoir ; rangées de quatre des VIP), les
# trois d'une rangée de trois des VIP (à gauche, au milieu, à droite) et les
# deux du milieu (Bridge).
COLONNES_CENTRE = (196, 357, 518, 679)
COLONNES_VIP = (196, 437, 679)
LARGEUR = 150
# Le pas des rangées du centre (VIP, Bridge, Comptoir) : tables de 46 pixels
# de haut, 4 pixels entre deux rangées.
PAS_RANGEES = 50
# Les halls (18/12/2026 : « créer un espace après chaque 6 tables partant du
# bas ») : 13 tables de 40 pixels de haut, 5 pixels entre deux tables d'un
# groupe, 17 entre deux groupes (plus de trois fois plus : l'espace se voit) ;
# la première en haut à 17 pixels, sous le nom du hall, la dernière en bas
# à 621 : même emprise qu'avant les espaces (1 016 × 621), même échelle à
# l'écran. Chaque table n'a perdu qu'un pixel de haut (41 avant).
HAUT_HALL = 17
HAUTEUR_HALL = 40
ECART_HALL = 5
ECART_GROUPE_HALL = 17
TABLES_PAR_GROUPE = 6


def _colonne(bloc, numeros, gauche):
    """13 tables l'une sous l'autre, dans l'ordre où les numéros sont donnés
    (de haut en bas), par groupes de ``TABLES_PAR_GROUPE`` en partant du bas
    (6, 6 et 1 table en haut) séparés par un espace."""
    numeros = list(numeros)
    groupes = (len(numeros) - 1) // TABLES_PAR_GROUPE   # espaces dans la colonne
    places = []
    for rang, numero in enumerate(numeros):
        # Les espaces au-dessus de cette table : le nombre de groupes plus
        # hauts qu'elle, en comptant les groupes depuis le bas.
        au_dessus = groupes - (len(numeros) - 1 - rang) // TABLES_PAR_GROUPE
        places.append((numero, bloc, gauche,
                       HAUT_HALL + (HAUTEUR_HALL + ECART_HALL) * rang
                       + (ECART_GROUPE_HALL - ECART_HALL) * au_dessus,
                       LARGEUR, HAUTEUR_HALL))
    return places


def _colonne_0105(bloc, numeros, gauche, haut):
    """Jusqu'en 18.0.1.0.5 : 13 tables de 41 pixels l'une sous l'autre, au
    pas de 47, sans espace."""
    return [(numero, bloc, gauche, haut + 47 * rang, LARGEUR, 41)
            for rang, numero in enumerate(numeros)]


def _rangees(bloc, numeros, haut, colonnes=COLONNES_CENTRE):
    """Des rangées de tables de 46 pixels de haut, au pas de 50, dans l'ordre
    où les numéros sont donnés (de gauche à droite, puis la rangée dessous)."""
    return [(numero, bloc, colonnes[rang % len(colonnes)],
             haut + PAS_RANGEES * (rang // len(colonnes)), LARGEUR, 46)
            for rang, numero in enumerate(numeros)]


def _rangees_vip(bloc, rangees, hauts):
    """Un VIP : des rangées de 46 pixels de haut, données de gauche à droite,
    de haut en bas, chacune à son haut (``hauts``). Quatre tables : les
    quatre colonnes du Comptoir ; trois : à gauche, au milieu, à droite ;
    deux : une à gauche, une à droite, rien au milieu."""
    places = []
    for numeros, haut in zip(rangees, hauts):
        colonnes = {4: COLONNES_CENTRE, 3: COLONNES_VIP}.get(
            len(numeros), (COLONNES_VIP[0], COLONNES_VIP[-1]))
        places += [(numero, bloc, colonne, haut, LARGEUR, 46)
                   for numero, colonne in zip(numeros, colonnes)]
    return places


# Le bloc « À emporter » de la salle « Salle », de 18.0.1.0.2 à 18.0.1.0.4 :
# 300 à 304, en haut au centre, de gauche à droite.
BLOC_EMPORTER_0104 = [(300 + rang, 'emporter', 196 + 129 * rang, 30, 120, 46) for rang in range(5)]

# Les deux VIP (deux dessins à la main du client du 19/12/2026, « la
# disposition finale des tables », vus tels qu'ils sont dessinés : le haut de
# la feuille est le haut du plan) : rangées de gauche à droite, de haut en
# bas, et le haut de chaque rangée, en pixels. VIP 1, 11 tables, 4 / 3 / 4 :
# la rangée de trois à gauche, au centre et à droite, et un espace plus grand
# (24 pixels au lieu de 4) entre elle et la rangée du bas ; pour lui faire
# place, le VIP 1 et son nom montent de 20 pixels dans la bande laissée libre
# en haut au centre (la rangée du bas reste à 200 : le Bridge ne bouge pas ;
# la place de l'ancien bloc « À emporter », jusqu'à 76, reste libre).
# VIP 2, 12 tables, trois rangées de quatre, aux hauts d'avant.
VIP1 = ((210, 209, 208, 207), (206, 205, 204), (203, 202, 201, 200))
HAUTS_VIP1 = (80, 130, 200)
VIP2 = ((111, 110, 109, 108), (107, 106, 105, 104), (103, 102, 101, 100))
HAUTS_VIP2 = (390, 440, 490)
# Les VIP de 18.0.1.0.6 à 18.0.1.0.8 (demande du 18/12/2026) : VIP 1, 6
# tables, deux colonnes ; VIP 2, 7 tables, 2 / 3 / 2.
VIP1_0106 = ((205, 204), (203, 202), (201, 200))
HAUTS_VIP1_0106 = (100, 150, 200)
VIP2_0106 = ((106, 105), (104, 103, 102), (101, 100))


def _dessin(hall1, bridge, hall2, vip1=(VIP1, HAUTS_VIP1), vip2=(VIP2, HAUTS_VIP2)):
    """(numéro, bloc, gauche, haut, largeur, hauteur), en pixels, pour chaque
    table de la salle « Salle » (dessin du 18/12/2026, VIP du 19/12/2026 ;
    ``vip1``, ``vip2`` : (rangées, hauts) de chaque VIP)."""
    return (
        _colonne('hall1', hall1, 8)
        + _colonne('hall2', hall2, 866)
        + _rangees_vip('vip1', *vip1)
        + _rangees('bridge', bridge, 270, COLONNES_CENTRE[1:3])
        + _rangees_vip('vip2', *vip2)
        + _rangees('comptoir', (4, 3, 2, 1), 560)
    )


def _dessin_0105(hall1, bridge, hall2, emporter=False):
    """Le dessin de la salle « Salle » jusqu'en 18.0.1.0.5 (VIP de 12 tables
    en 3 rangées de 4, halls sans espace). Seuls les numéros des deux halls et
    du Bridge changent d'une numérotation à l'autre ; les places, jamais.
    ``emporter`` : avec l'ancien bloc « À emporter » (jusqu'en 18.0.1.0.4)."""
    return (
        _colonne_0105('hall1', hall1, 8, 16)
        + _colonne_0105('hall2', hall2, 866, 16)
        + (BLOC_EMPORTER_0104 if emporter else [])
        + _rangees('vip1', range(211, 199, -1), 100)
        + _rangees('bridge', bridge, 270, COLONNES_CENTRE[1:3])
        + _rangees('vip2', range(111, 99, -1), 390)
        + _rangees('comptoir', (4, 3, 2, 1), 560)
    )


def _tables(dessin):
    return {numero: (bloc, gauche, haut, largeur, hauteur)
            for numero, bloc, gauche, haut, largeur, hauteur in dessin}


# Le numéro que le client ne veut pas voir sur une table (18/12/2026).
NUMERO_RETIRE = 13
# Le plan de la salle « Salle » : 1 à 35 sans 13, 100 à 111, 200 à 210 (57
# tables). Hall 1 de haut en bas : 18 17 16 15 14 12 11 10 9 8 7 6 5 ;
# Bridge : 19 20 / 22 21 ; Hall 2 de haut en bas : 35 à 23.
HALL1 = (18, 17, 16, 15, 14, 12, 11, 10, 9, 8, 7, 6, 5)
HALL2 = tuple(range(35, 22, -1))
BRIDGE = (19, 20, 22, 21)
TABLES = _tables(_dessin(hall1=HALL1, bridge=BRIDGE, hall2=HALL2))
# Le plan de 47 tables tel que le module le posait de 18.0.1.0.6 à
# 18.0.1.0.8 : les mêmes halls, le même Bridge, le même Comptoir ; les VIP du
# 18/12/2026.
TABLES_0106 = _tables(_dessin(hall1=HALL1, bridge=BRIDGE, hall2=HALL2,
                              vip1=(VIP1_0106, HAUTS_VIP1_0106),
                              vip2=(VIP2_0106, HAUTS_VIP2)))
# Le plan de 58 tables tel que le module le posait de 18.0.1.0.4 à
# 18.0.1.0.5 (et dans la première version, non livrée, de 18.0.1.0.6).
TABLES_0105 = _tables(_dessin_0105(hall1=HALL1, bridge=BRIDGE, hall2=HALL2))
# Le même plan tel que le module le posait en 18.0.1.0.2 et 18.0.1.0.3
# (numéros 1 à 34, avec 13, et le bloc « À emporter » 300 à 304) : les mêmes
# places, chaque table 13 à 34 un numéro plus bas.
TABLES_0103 = _tables(_dessin_0105(
    hall1=range(17, 4, -1),
    bridge=(18, 19, 21, 20),
    hall2=range(34, 21, -1),
    emporter=True))
# Le bloc « À emporter » de la salle « Salle », de 18.0.1.0.2 à 18.0.1.0.4.
TABLES_EMPORTER_0104 = _tables(BLOC_EMPORTER_0104)
NUMEROS_EMPORTER_0104 = tuple(sorted(TABLES_EMPORTER_0104))

# La salle « À emporter » : 300 à 339, 5 rangées de 8, de gauche à droite
# puis de haut en bas ; tables de 112 × 105 pixels, 16 pixels entre deux
# colonnes, 18 entre deux rangées ; même emprise que la salle « Salle »
# (1 016 × 621), donc même échelle à l'écran.
COLONNES_EMPORTER = 8
RANGEES_EMPORTER = 5
TABLES_EMPORTER = {
    300 + rang: ('emporter', 8 + 128 * (rang % COLONNES_EMPORTER),
                 24 + 123 * (rang // COLONNES_EMPORTER), 112, 105)
    for rang in range(COLONNES_EMPORTER * RANGEES_EMPORTER)}
# La salle « À emporter » de 18.0.1.0.5 : 300 à 329, 5 rangées de 6, tables
# de 148 × 105 pixels.
TABLES_EMPORTER_0105 = {
    300 + rang: ('emporter', 8 + 172 * (rang % 6), 24 + 123 * (rang // 6), 148, 105)
    for rang in range(30)}
NUMEROS_EMPORTER = tuple(sorted(TABLES_EMPORTER))
NB_TABLES_EMPORTER = len(NUMEROS_EMPORTER)
NUMEROS_EMPORTER_0105 = tuple(sorted(TABLES_EMPORTER_0105))
# Les numéros du plan, du plus petit au plus grand : l'ordre de création des
# tables, donc celui de la liste du téléphone (Odoo la trie par ordre de
# création).
NUMEROS = tuple(sorted(TABLES))
NB_TABLES = len(NUMEROS)
NUMEROS_0103 = tuple(sorted(TABLES_0103))
NUMEROS_0105 = tuple(sorted(TABLES_0105))
NUMEROS_0106 = tuple(sorted(TABLES_0106))
# Les tables des VIP de 18.0.1.0.5 qui ne sont plus sur le plan : la seule
# 211 (jusqu'en 18.0.1.0.8, 107 à 111 et 206 à 211, retirées par le client
# le 18/12/2026 : ``NUMEROS_RETIRES_0106``). Elles sont archivées, jamais
# supprimées (leurs ventes restent).
NUMEROS_RETIRES = tuple(sorted(set(NUMEROS_0105) - set(NUMEROS)))
NUMEROS_RETIRES_0106 = tuple(sorted(set(NUMEROS_0105) - set(NUMEROS_0106)))
# Les tables que les dessins du 19/12/2026 remettent sur le plan : 107 à 111
# et 206 à 210 (archivées par 18.0.1.0.6 à 18.0.1.0.8, ou jamais créées).
NUMEROS_REPRIS = tuple(sorted(set(NUMEROS) - set(NUMEROS_0106)))
NB_TABLES_ORIGINE = 12
# Les numéros du plan 18.0.1.0.3 qui changent : 13 à 34 deviennent 14 à 35.
A_RENUMEROTER = tuple(range(NUMERO_RETIRE, 35))


def _emprise(tables):
    """Le coin bas-droit de la table la plus à droite et de la plus basse."""
    return (max(g + l for _b, g, _h, l, _ht in tables.values()),
            max(h + ht for _b, _g, h, _l, ht in tables.values()))


# L'emprise du plan de la salle « Salle ». L'image de fond a exactement cette
# taille (elle n'agrandit jamais la zone qui défile).
EMPRISE = _emprise(TABLES)
EMPRISE_EMPORTER = _emprise(TABLES_EMPORTER)

# Les noms écrits sur l'image de fond : (texte, gauche, haut), en pixels, dans
# les marges laissées entre les blocs.
ETIQUETTES = (
    ("HALL 1", 8, 1),
    ("HALL 2", 866, 1),
    ("▲ ENTRÉE DU PUBLIC", 440, 1),
    ("VIP 1", 196, 65),
    ("BRIDGE", 357, 255),
    ("VIP 2", 196, 375),
    ("COMPTOIR", 196, 545),
)
HAUTEUR_ETIQUETTE = 13
# L'empreinte (SHA-256) de l'image de fond livrée de 18.0.1.0.2 à 18.0.1.0.4,
# qui portait aussi « À EMPORTER » : une salle qui a encore exactement cette
# image reçoit la nouvelle, sans ce nom (une image du client n'est jamais
# remplacée).
EMPREINTES_FONDS_0104 = ('9a72b1bc06c9b0a7c9533261d5c784bdb8c37316cef5db1e8daed9c4fc8e1114',)

# Les champs de restaurant.table qui dessinent une table.
CHAMPS_DESSIN = ('shape', 'seats', 'width', 'height', 'position_h', 'position_v')
# Ceux qui disent sa PLACE sur le plan (coin et taille) : les seuls que
# regarde la renumérotation sans 13. Les places assises et la forme n'y
# entrent pas : changées par le client, la table est toujours au même
# endroit, et la renumérotation n'y touche pas.
CHAMPS_PLACE = ('width', 'height', 'position_h', 'position_v')
# Les états (``etat_table``) d'une table dessinée par le module dans la salle
# « Salle », hier ou aujourd'hui : ils désignent la salle du module quand la
# caisse en a plusieurs.
ETATS_DU_MODULE = ('plan', 'plan_0106', 'plan_0105', 'emporter_0104', 'plan_0103', 'origine')


def _dessin_de(tables, numero):
    if numero not in tables:
        return None
    bloc, gauche, haut, largeur, hauteur = tables[numero]
    places = PLACES_EMPORTER if bloc == 'emporter' else BLOCS[bloc][1]
    return {
        'shape': 'square', 'seats': places, 'width': largeur, 'height': hauteur,
        'position_h': gauche, 'position_v': haut,
    }


def table_du_plan(numero):
    """Le dessin de la table ``numero`` dans le plan de la salle « Salle »
    (1 à 35 sans 13, 100 à 111, 200 à 210) ; ``None`` pour un numéro qui
    n'est pas dans ce plan (13, la table 211 retirée des VIP et les tables à
    emporter compris)."""
    return _dessin_de(TABLES, numero)


def table_du_plan_0106(numero):
    """Le dessin de la table ``numero`` dans la salle « Salle » de 47 tables
    telle que le module la posait de 18.0.1.0.6 à 18.0.1.0.8 (1 à 35 sans 13,
    100 à 106, 200 à 205) ; ``None`` hors de ce plan."""
    return _dessin_de(TABLES_0106, numero)


def table_du_plan_0105(numero):
    """Le dessin de la table ``numero`` dans la salle « Salle » de 58 tables
    telle que le module la posait de 18.0.1.0.4 à 18.0.1.0.5 (1 à 35 sans
    13, 100 à 111, 200 à 211) ; ``None`` hors de ce plan."""
    return _dessin_de(TABLES_0105, numero)


def table_emporter(numero):
    """Le dessin de la table ``numero`` (300 à 339) dans la salle « À
    emporter » ; ``None`` hors de cette salle."""
    return _dessin_de(TABLES_EMPORTER, numero)


def table_emporter_0105(numero):
    """Le dessin de la table ``numero`` (300 à 329) dans la salle « À
    emporter » de 30 tables de 18.0.1.0.5 ; ``None`` hors de cette salle."""
    return _dessin_de(TABLES_EMPORTER_0105, numero)


def table_emporter_0104(numero):
    """Le dessin de la table ``numero`` (300 à 304) dans le bloc « À
    emporter » de la salle « Salle », tel que le module le posait de
    18.0.1.0.2 à 18.0.1.0.4 ; ``None`` hors de ce bloc."""
    return _dessin_de(TABLES_EMPORTER_0104, numero)


def table_du_plan_0103(numero):
    """Le dessin de la table ``numero`` dans le plan tel que le module le
    posait en 18.0.1.0.2 et 18.0.1.0.3 (1 à 34, avec 13) ; ``None`` hors de
    ce plan. ``table_du_plan_0103(n) == table_du_plan(n + 1)`` pour n de 13
    à 34 : même place, numéro suivant."""
    return _dessin_de(TABLES_0103, numero)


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

    - ``'plan'`` : déjà dessinée comme dans le plan de la salle « Salle » ;
    - ``'plan_0106'`` : restée exactement à sa place de la salle de 47
      tables (18.0.1.0.6 à 18.0.1.0.8) ;
    - ``'plan_0105'`` : restée exactement à sa place de la salle de 58
      tables (18.0.1.0.4 et 18.0.1.0.5) ;
    - ``'emporter_0104'`` : table 300 à 304 restée exactement à sa place du
      bloc « À emporter » de la salle « Salle » (jusqu'en 18.0.1.0.4) ;
    - ``'plan_0103'`` : restée exactement à sa place du plan 18.0.1.0.3, sous
      son ancien numéro (tables 13 à 34 ; pour les autres numéros, les deux
      plans sont les mêmes : ``'plan'``) ;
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
    for etat, attendu in (('plan', table_du_plan(numero)),
                          ('plan_0106', table_du_plan_0106(numero)),
                          ('plan_0105', table_du_plan_0105(numero)),
                          ('emporter_0104', table_emporter_0104(numero)),
                          ('plan_0103', table_du_plan_0103(numero)),
                          ('origine', table_d_origine(numero))):
        if attendu and all(dessin.get(champ) == attendu[champ] for champ in CHAMPS_DESSIN):
            return etat
    return 'client'


def _a_la_place(dessin, attendu):
    return bool(attendu) and all(dessin.get(champ) == attendu[champ] for champ in CHAMPS_PLACE)


def etat_renumerotation(numero, dessin, active=True, dans_la_salle=True, seule=True):
    """Où en est, pour la renumérotation sans 13, la table ``numero`` trouvée
    dans la base ? ``dessin`` : ses valeurs pour CHAMPS_DESSIN (seuls
    CHAMPS_PLACE comptent : la forme et les places assises peuvent avoir été
    changées par le client, elles ne sont pas touchées).

    - ``'faite'`` : à sa place du plan sans 13 sous ce numéro, celui du
      moment, celui de 47 tables (18.0.1.0.6 à 18.0.1.0.8) ou celui de 58
      tables (18.0.1.0.4 et 18.0.1.0.5) : posée sans
      13, ou déjà renumérotée (elle ne l'est jamais deux fois) ;
    - ``'a_renumeroter'`` : table 13 à 34 restée à sa place du plan
      18.0.1.0.3, sous son ancien numéro ;
    - ``'client'`` : tout le reste (déplacée, redimensionnée, archivée, rangée
      dans une autre salle, numéro porté par deux tables) : jamais touchée.

    Aucune place du plan 18.0.1.0.3 n'est celle du même numéro dans un
    plan sans 13 (testé) : les deux premiers cas ne se confondent
    jamais.
    """
    if not (active and dans_la_salle and seule):
        return 'client'
    if any(_a_la_place(dessin, attendu) for attendu in (
            table_du_plan(numero), table_du_plan_0106(numero), table_du_plan_0105(numero))):
        return 'faite'
    if numero in A_RENUMEROTER and _a_la_place(dessin, table_du_plan_0103(numero)):
        return 'a_renumeroter'
    return 'client'


def decision_table(numero, etat, reprise):
    """Que faire de la table ``numero`` (un numéro du plan de la salle
    « Salle ») à la pose du plan réel ?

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

    (Une base qui a reçu le plan 18.0.1.0.3 ne passe plus par ici : elle est
    renumérotée, voir ``renumerotation``.)
    """
    if etat is None:
        return 'absente' if reprise and numero <= NB_TABLES_ORIGINE else 'creer'
    if etat == 'origine' and reprise:
        return 'replacer'
    if etat == 'odoo' and not reprise:
        return 'replacer'
    return 'laisser'


def renumerotation(intactes, occupes):
    """Le passage du plan 18.0.1.0.3 (1 à 34) au plan sans 13 (1 à 12, 14 à
    35), pour une base qui avait reçu le plan 18.0.1.0.3 : chaque table 13 à
    34 restée à sa place prend le numéro suivant ; elle ne bouge pas (sa
    place est celle du numéro suivant dans le nouveau plan) et reste le même
    enregistrement, ses additions avec.

    ``intactes`` : les anciens numéros (13 à 34) dont la table est restée à
    sa place du plan 18.0.1.0.3 (``etat_renumerotation`` rend
    ``'a_renumeroter'`` : une seule table de ce numéro, active, dans la salle
    du module) ; ``occupes`` : tous les numéros portés par une table de la
    caisse (toutes salles, tables archivées comprises).

    Rend ``(a_faire, bloquees)``, deux listes de ``(ancien, nouveau)`` :

    - ``a_faire`` : les renumérotations, dans l'ordre où les écrire — du plus
      grand au plus petit (34 → 35 d'abord) : le numéro cible est toujours
      libre au moment de l'écrire, jamais deux tables du même numéro, même
      un instant ;
    - ``bloquees`` : le numéro cible est déjà porté par une autre table (du
      client, ou une table elle-même laissée) : la table garde son numéro,
      rien n'est créé en double. Un blocage gagne les numéros plus petits :
      si la 34 ne peut pas devenir 35, la 33 ne peut pas devenir 34. Une
      fois le numéro libéré par le client, une nouvelle pose finit le
      travail (les tables déjà renumérotées sont ``'faite'``).
    """
    occupes = set(occupes)
    a_faire, bloquees = [], []
    for ancien in sorted({n for n in intactes if n in A_RENUMEROTER}, reverse=True):
        nouveau = ancien + 1
        if nouveau in occupes:
            bloquees.append((ancien, nouveau))
            continue
        occupes.discard(ancien)
        occupes.add(nouveau)
        a_faire.append((ancien, nouveau))
    return a_faire, bloquees


def obstacles(bloquees):
    """Les numéros qui bloquent la renumérotation (``bloquees`` : rendu par
    ``renumerotation``) : ceux que portent des tables qui ne sont pas
    elles-mêmes en attente — une table du client, ou une table d'une autre
    salle ou archivée. Les libérer suffit : une nouvelle pose renumérote
    alors toutes les tables en attente."""
    return sorted({nouveau for _ancien, nouveau in bloquees}
                  - {ancien for ancien, _nouveau in bloquees})


def etat_emporter(numero, dessin, active=True, ou='principale', seule=True, jointe=False):
    """Où en est, pour la salle « À emporter », la table ``numero`` (300 à
    339) trouvée dans la base ? ``dessin`` : ses valeurs pour CHAMPS_DESSIN
    (seuls CHAMPS_PLACE comptent : la forme et les places assises changées
    par le client ne la protègent pas, elles ne sont pas touchées) ; ``ou`` :
    ``'emporter'`` (dans la salle « À emporter » du module), ``'principale'``
    (dans la salle « Salle » du module) ou ``'autre'`` (une autre salle de la
    caisse) ; ``seule`` : seule table de ce numéro dans la caisse (toutes
    salles, tables archivées comprises).

    - ``'faite'`` : active, seule de son numéro, dans la salle « À emporter »
      (à sa place, ou ailleurs dans la salle : posée par le module, ou mise
      là par le client) : la salle a ce numéro ;
    - ``'a_deplacer'`` : table 300 à 304 restée à sa place du bloc « À
      emporter » de la salle « Salle » (même place, même taille), active,
      seule de son numéro ;
    - ``'jointe'`` : une table qui serait à déplacer, mais réunie à une autre
      table sur la caisse (``jointe`` : elle a une table mère, ou elle est la
      table mère d'une autre ; champ ``parent_id`` d'Odoo 18). Odoo dessine
      une table réunie d'après sa table mère, et la toucher ouvre la mère :
      déplacée seule, elle serait dessinée et ouverte dans l'autre salle. Elle
      attend : une fois les tables séparées (la caisse les sépare d'elle-même
      quand l'addition est encaissée), une nouvelle pose la déplace ;
    - ``'client'`` : tout le reste (déplacée, redimensionnée, archivée, dans
      une autre salle, numéro porté par deux tables, ou un numéro 305 à 339
      déjà porté par une table du client) : jamais touchée.
    """
    if not (active and seule):
        return 'client'
    if ou == 'emporter':
        return 'faite'
    if ou == 'principale' and _a_la_place(dessin, table_emporter_0104(numero)):
        return 'jointe' if jointe else 'a_deplacer'
    return 'client'


def emporter_a_faire(etats, recus=()):
    """La salle « À emporter », numéro par numéro (300 à 339). ``etats`` :
    {numéro: résultat de ``etat_emporter``, ou ``None`` si aucune table de la
    caisse ne porte ce numéro} (un numéro absent vaut ``None``) ; ``recus`` :
    les numéros que la salle a déjà reçus (registre) — jamais retouchés,
    même supprimés ou déplacés ensuite par le client.

    Rend un dictionnaire de listes de numéros, croissants :

    - ``'creer'`` : aucune table de la caisse ne porte ce numéro (305 à 339,
      ou une table 300 à 304 supprimée par le client) : elle est créée à sa
      place de la salle « À emporter » ;
    - ``'deplacer'`` : table 300 à 304 restée à sa place de la salle
      « Salle » : la MÊME table passe dans la salle « À emporter », à sa
      place (ses additions, même ouvertes, restent dessus) ;
    - ``'faites'`` : déjà dans la salle « À emporter » ;
    - ``'occupes'`` : le numéro est porté par une table du client (une table
      300 à 304 qu'il a modifiée, une table à lui, archivée, dans une autre
      salle, ou deux tables de ce numéro) : elle n'est pas touchée, et rien
      n'est créé (jamais deux tables du même numéro). Le numéro attend :
      une fois libéré par le client (ou sa table mise par lui dans la salle
      « À emporter »), une nouvelle pose finit le travail ;
    - ``'jointes'`` : table 300 à 304 restée à sa place, mais réunie à une
      autre table (``etat_emporter`` rend ``'jointe'``) : elle n'est pas
      touchée cette fois, et attend que les tables soient séparées ;

    et ``'finie'`` : vrai quand chaque numéro est reçu, ou le sera par cette
    pose (créé, déplacé, déjà là).
    """
    recus = set(recus)
    sortie = {'creer': [], 'deplacer': [], 'faites': [], 'occupes': [], 'jointes': []}
    for numero in NUMEROS_EMPORTER:
        if numero in recus:
            continue
        etat = etats.get(numero)
        if etat is None:
            sortie['creer'].append(numero)
        elif etat == 'a_deplacer' and numero in TABLES_EMPORTER_0104:
            sortie['deplacer'].append(numero)
        elif etat == 'faite':
            sortie['faites'].append(numero)
        elif etat == 'jointe' and numero in TABLES_EMPORTER_0104:
            sortie['jointes'].append(numero)
        else:
            sortie['occupes'].append(numero)
    sortie['finie'] = not (sortie['occupes'] or sortie['jointes'])
    return sortie


# La salle « À emporter » ne demande pas le nombre de personnes (demande du
# client du 19/12/2026 : « Les tables à emporter doivent-elles demander le
# nombre de personnes ? Non c'est pas nécessaire. ») ; la salle « Salle »,
# si. Le réglage est la case « Demander le nombre de personnes » de la salle
# (aite_pos_restaurant 18.0.1.0.22, cochée d'office).


def personnes_emporter(deja_recue, cochee, choix_dit=False):
    """Ce que la pose fait de la case « Demander le nombre de personnes » de
    la salle « À emporter » du module. ``deja_recue`` : la base a déjà reçu
    ce réglage (clé du registre) ; ``cochee`` : la case, telle qu'elle est ;
    ``choix_dit`` : un bilan a déjà dit que le choix du client était gardé
    (seconde clé du registre).

    - ``'decocher'`` : jamais reçu, case cochée (installation, ou mise à
      niveau d'une base d'avant 18.0.1.0.7) : la pose la décoche, une fois ;
    - ``'decochee'`` : la case est déjà décochée : rien à faire ;
    - ``'client'`` : déjà reçu, et la case est cochée : le client l'a
      recochée après la pose. Son choix est gardé (jamais décochée une
      seconde fois), et le bilan le dit, une fois ;
    - ``'client_dit'`` : la même chose, déjà dite par un bilan précédent :
      rien à faire ni à dire (comme les autres réglages du registre, qui
      gardent le choix du client sans en reparler).
    """
    if not cochee:
        return 'decochee'
    if not deja_recue:
        return 'decocher'
    return 'client_dit' if choix_dit else 'client'


# ----------------------------------------------------------------------
# Le nouveau dessin de la salle « Salle » et de la salle « À emporter »
# (18.0.1.0.6, demandes du client du 18/12/2026 : VIP refaits, espaces dans
# les halls, 40 tables à emporter), à la mise à niveau d'une base qui avait
# les dessins de 18.0.1.0.5. Depuis 18.0.1.0.9, une telle base passe
# directement au plan du moment (VIP du 19/12/2026) : seule la 211 est
# retirée.
# ----------------------------------------------------------------------

def etat_nouveau_plan(numero, dessin, active=True, dans_la_salle=True, seule=True,
                      salle='principale'):
    """Où en est, pour le nouveau dessin, la table ``numero`` (un numéro du
    plan) trouvée dans la salle « Salle » (``salle='principale'``) ou « À
    emporter » (``salle='emporter'``) du module ? ``dessin`` : ses valeurs
    pour CHAMPS_DESSIN (seuls CHAMPS_PLACE comptent : la forme et les places
    assises changées par le client ne la protègent pas, elles ne sont pas
    touchées).

    - ``'faite'`` : exactement à sa place du nouveau dessin ;
    - ``'a_deplacer'`` : à sa place du dessin de 18.0.1.0.5 (salle de 58
      tables, ou salle « À emporter » de 30 tables), à ``TOLERANCE_PORTRAIT``
      pixels près (un glissement involontaire dans « Modifier le plan » ne
      compte pas, comme pour le dessin portrait) : elle prend sa nouvelle
      place et sa nouvelle taille — même enregistrement, ses additions avec ;
    - ``'client'`` : tout le reste (déplacée, redimensionnée, archivée, dans
      une autre salle, numéro porté par deux tables, ou un numéro hors du
      plan) : jamais touchée.
    """
    nouvelle = table_du_plan(numero) if salle == 'principale' else table_emporter(numero)
    ancienne = table_du_plan_0105(numero) if salle == 'principale' else table_emporter_0105(numero)
    if not (active and dans_la_salle and seule and nouvelle):
        return 'client'
    if _a_la_place(dessin, nouvelle):
        return 'faite'
    if _pres_de_la_place(dessin, ancienne):
        return 'a_deplacer'
    return 'client'


def etat_retrait(numero, dessin, active=True, dans_la_salle=True, seule=True, en_service=False):
    """Où en est la table ``numero``, l'une des tables retirées des VIP par le
    client (``NUMEROS_RETIRES`` : la seule 211 depuis 18.0.1.0.9), trouvée dans la
    base ? ``en_service`` : une addition ouverte (brouillon) ou un groupe
    ouvert (« 211B ») est sur la table, ou sur une table active réunie à elle
    sur la caisse (des tables réunies sans addition ouverte ne sont pas en
    service : la pose les sépare).

    - ``'faite'`` : déjà archivée (``active`` faux ; par le module ou par le
      client) : rien à faire ;
    - ``'a_archiver'`` : active, seule de son numéro, dans la salle « Salle »
      du module, à sa place du dessin de 18.0.1.0.5 (à ``TOLERANCE_PORTRAIT``
      pixels près), sans addition ouverte : elle est archivée — jamais
      supprimée, ses ventes passées restent ;
    - ``'en_service'`` : la même, mais en service (voir plus haut) : rien
      n'est forcé, elle attend ;
    - ``'client'`` : déplacée ou redimensionnée par le client, dans une autre
      salle, ou numéro porté par deux tables actives : elle est à lui, jamais
      archivée par le module (il s'en sert peut-être à sa nouvelle place ; une
      table archivée ne se réactive qu'en mode développeur).
    """
    if not active:
        return 'faite'
    if not (dans_la_salle and seule and _pres_de_la_place(dessin, table_du_plan_0105(numero))):
        return 'client'
    return 'en_service' if en_service else 'a_archiver'


def nouveau_plan_a_faire(places, retraits, caisse_ouverte=False):
    """Le passage de la salle « Salle » au nouveau dessin. ``places`` :
    {numéro du plan: résultat de ``etat_nouveau_plan``, ou ``None`` si aucune
    table de la caisse ne porte ce numéro} ; ``retraits`` : {numéro retiré:
    résultat de ``etat_retrait``, ou ``None``} ; ``caisse_ouverte`` : une
    session de caisse est ouverte sur une caisse de la salle.

    Rend un dictionnaire : ``'deplacer'``, ``'faites'``, ``'client'``
    (numéros du plan) ; ``'archiver'``, ``'archivees'`` (déjà archivées ou
    absentes), ``'en_service'``, ``'gardees'`` (numéros retirés : à archiver,
    déjà faits, qui attendent, au client) ; ``'attente'`` : vrai si RIEN
    n'est fait cette fois — la caisse est ouverte (une tablette qui n'a pas
    rechargé la caisse montrerait encore une table archivée et pourrait y
    ouvrir une addition), ou une table à retirer est en service (addition ou
    groupe ouvert, sur elle ou une table réunie à elle ; elle resterait sur
    le plan, sous une table déplacée à sa place) : les tables ne bougent pas,
    aucune n'est
    archivée, la pose suivante (caisse fermée, addition encaissée) fait tout
    d'un coup ; et ``'finie'`` : vrai quand le passage est fait (cette fois ou
    avant) — les tables du client ne l'empêchent pas, elles restent telles
    quelles.
    """
    sortie = {'deplacer': [], 'faites': [], 'client': [], 'archiver': [], 'archivees': [],
              'en_service': [], 'gardees': []}
    for numero in NUMEROS:
        etat = places.get(numero)
        if etat == 'a_deplacer':
            sortie['deplacer'].append(numero)
        elif etat == 'faite':
            sortie['faites'].append(numero)
        elif etat is not None:
            sortie['client'].append(numero)
    for numero in NUMEROS_RETIRES:
        etat = retraits.get(numero)
        cle = {'a_archiver': 'archiver', 'en_service': 'en_service', 'client': 'gardees'}.get(
            etat, 'archivees')
        sortie[cle].append(numero)
    sortie['attente'] = bool(caisse_ouverte or sortie['en_service']) and bool(
        sortie['deplacer'] or sortie['archiver'] or sortie['en_service'])
    if sortie['attente']:
        sortie['deplacer'], sortie['archiver'] = [], []
    sortie['finie'] = not sortie['attente']
    return sortie


# ----------------------------------------------------------------------
# Les VIP du 19/12/2026 (18.0.1.0.9, « la disposition finale des tables »),
# à la mise à niveau d'une base qui avait la salle de 47 tables de
# 18.0.1.0.6 à 18.0.1.0.8.
# ----------------------------------------------------------------------

def etat_plan_vip(numero, dessin, active=True, dans_la_salle=True, seule=True):
    """Où en est, pour les VIP du 19/12/2026, la table ACTIVE ``numero`` (un
    numéro du plan) trouvée dans la base ? ``dessin`` : ses valeurs pour
    CHAMPS_DESSIN (seuls CHAMPS_PLACE comptent : la forme et les places
    assises ne sont jamais touchées) ; ``dans_la_salle`` : dans la salle
    « Salle » du module ; ``seule`` : seule table active de ce numéro.

    - ``'faite'`` : exactement à sa place du plan du moment ; ou à sa place
      de 18.0.1.0.6, à ``TOLERANCE_PORTRAIT`` pixels près, quand cette place
      ne change pas (halls, Bridge, Comptoir : un glissement involontaire
      reste tel quel) ;
    - ``'a_deplacer'`` : à sa place de 18.0.1.0.6, à ``TOLERANCE_PORTRAIT``
      pixels près, et cette place change (les VIP) : elle prend sa nouvelle
      place et sa nouvelle taille — même enregistrement, ses additions avec ;
    - ``'client'`` : tout le reste (déplacée ou redimensionnée par le client,
      dans une autre salle, numéro porté par deux tables actives ; une table
      107 à 111 ou 206 à 210 ailleurs qu'à sa nouvelle place : mise là par
      le client) : jamais touchée.
    """
    nouvelle, ancienne = table_du_plan(numero), table_du_plan_0106(numero)
    if not (active and dans_la_salle and seule and nouvelle):
        return 'client'
    if _a_la_place(dessin, nouvelle):
        return 'faite'
    if _pres_de_la_place(dessin, ancienne):
        meme = all(ancienne[champ] == nouvelle[champ] for champ in CHAMPS_PLACE)
        return 'faite' if meme else 'a_deplacer'
    return 'client'


def table_archivee_a_reprendre(candidates):
    """Parmi ``candidates`` — [(identifiant, numéro, dessin, dans_la_salle)]
    des tables ARCHIVÉES d'un même numéro (107 à 111, 206 à 210), dans les
    salles de la caisse —, celle que le passage aux VIP du 19/12/2026
    réactive : d'abord une table de la salle « Salle » du module, puis une
    table restée à sa place de 18.0.1.0.5 (archivée par 18.0.1.0.6), puis la
    plus récente. Rend son identifiant (``None`` sans candidate)."""
    if not candidates:
        return None
    return min(candidates, key=lambda c: (
        not c[3], not _pres_de_la_place(c[2], table_du_plan_0105(c[1])), -c[0]))[0]


def plan_vip_a_faire(places, archivees, caisse_ouverte=False):
    """Le passage de la salle « Salle » de 47 tables (18.0.1.0.6 à
    18.0.1.0.8) aux VIP du 19/12/2026. ``places`` : {numéro du plan:
    résultat de ``etat_plan_vip`` pour sa table active, ou ``None`` si aucune
    table active de la caisse ne porte ce numéro} ; ``archivees`` : les
    numéros portés par une table archivée de la caisse ; ``caisse_ouverte``
    : une session de caisse est ouverte sur une caisse de la salle.

    Rend un dictionnaire de listes de numéros, croissants :

    - ``'deplacer'`` : tables des VIP restées à leur place de 18.0.1.0.6 ;
    - ``'reactiver'`` : 107 à 111, 206 à 210 sans table active, mais avec
      une table archivée de ce numéro (archivée par 18.0.1.0.6, ou par le
      client) : la MÊME table est réactivée et mise à sa place, ses ventes
      passées avec — jamais une seconde table de ce numéro ;
    - ``'creer'`` : 107 à 111, 206 à 210 qu'aucune table de la caisse, active
      ou archivée, ne porte (base installée en 18.0.1.0.6 ou après) : créée
      à sa place ;
    - ``'faites'`` : déjà à leur place ;
    - ``'client'`` : tables du client (voir ``etat_plan_vip``), jamais
      touchées ;
    - ``'absentes'`` : autres numéros du plan sans table active (archivée
      ou supprimée par le client) : rien n'est fait, elle ne revient pas ;

    et ``'prevues'`` : les numéros à déplacer, réactiver ou créer (même
    quand la pose attend) ; ``'attente'`` : vrai si RIEN n'est fait cette
    fois — la caisse est
    ouverte (une tablette qui n'a pas rechargé la caisse montrerait encore
    l'ancien plan, sans les tables remises) : aucune table ne bouge, aucune
    n'est réactivée ni créée, la pose suivante (caisse fermée) fait tout
    d'un coup ; ``'finie'`` : vrai quand le passage est fait (cette fois ou
    avant). Aucune table n'est archivée par ce passage : une addition
    ouverte ne l'empêche pas (elle reste sur sa table, qui change seulement
    de place).
    """
    archivees = set(archivees)
    sortie = {'deplacer': [], 'reactiver': [], 'creer': [], 'faites': [], 'client': [],
              'absentes': []}
    for numero in NUMEROS:
        etat = places.get(numero)
        if etat == 'a_deplacer':
            sortie['deplacer'].append(numero)
        elif etat == 'faite':
            sortie['faites'].append(numero)
        elif etat is not None:
            sortie['client'].append(numero)
        elif numero in NUMEROS_REPRIS:
            sortie['reactiver' if numero in archivees else 'creer'].append(numero)
        else:
            sortie['absentes'].append(numero)
    sortie['attente'] = bool(caisse_ouverte) and bool(
        sortie['deplacer'] or sortie['reactiver'] or sortie['creer'])
    # Ce qui sera fait, pour le dire quand la pose attend.
    sortie['prevues'] = sorted(sortie['deplacer'] + sortie['reactiver'] + sortie['creer'])
    if sortie['attente']:
        sortie['deplacer'], sortie['reactiver'], sortie['creer'] = [], [], []
    sortie['finie'] = not sortie['attente']
    return sortie


def manquants_sans_13(portes):
    """Les numéros 14 à 35 du plan qu'aucune table ne porte (``portes`` :
    les numéros des tables actives de la caisse)."""
    portes = set(portes)
    return [numero for numero in range(NUMERO_RETIRE + 1, 36) if numero not in portes]


def plages(numeros):
    """[13, 14, 15, 20, 22, 23] → « 13 à 15, 20, 22, 23 » : une suite d'au
    moins trois numéros qui se suivent est écrite « a à b »."""
    morceaux, numeros = [], sorted(set(numeros))
    debut = 0
    while debut < len(numeros):
        fin = debut
        while fin + 1 < len(numeros) and numeros[fin + 1] == numeros[fin] + 1:
            fin += 1
        if fin - debut >= 2:
            morceaux.append("%d à %d" % (numeros[debut], numeros[fin]))
        else:
            morceaux.extend(str(n) for n in numeros[debut:fin + 1])
        debut = fin + 1
    return ", ".join(morceaux)


# ----------------------------------------------------------------------
# Le dessin portrait (demande du client du 18/12/2026, tablette tenue en
# portrait : « Il y'a trop d'espace vide et les table sont trop petit. Il
# faut augmenter la taille et les employés vont travailler avec cette
# orientation de l'écran »).
#
# En portrait, le dessin paysage ci-dessus, mis à l'échelle de la largeur de
# la tablette (600 points), n'occupait que le haut de l'écran : tables de
# 89 × 24 points (16 × 4,3 mm), 56 % de la place vide dessous. Le dessin
# portrait garde la MÊME organisation (Hall 1 en colonne à gauche, Hall 2 en
# colonne à droite, l'entrée du public en haut, VIP 1, Bridge, VIP 2 et
# Comptoir au milieu, de haut en bas), les mêmes numéros dans le même
# ordre, mais il est dessiné pour un écran plus haut que large : un cadre de
# 600 × 800 pixels, la place du plan de la tablette du Messager tenue en
# portrait en plein écran (600 × 803 points ; 600 × 673 avec les barres
# d'Android et de Chrome ; mesuré le 18/12/2026, deux salles). La caisse
# (aite_pos_restaurant) l'affiche dès que la place du plan est plus haute
# que large, et garde le dessin paysage sinon.
#
# Les places portrait sont DÉDUITES du dessin paysage (``TABLES``), bloc par
# bloc : les rangées (même haut en paysage) gardent leur ordre de haut en
# bas, chaque table garde sa colonne (même gauche en paysage, dans son bloc)
# et un écart plus grand que les autres entre deux rangées du paysage (un
# groupe de tables séparé du suivant : les espaces des halls) en reste un en
# portrait ; le pas et la taille des tables se calculent pour remplir le
# cadre. Depuis 18.0.1.0.6 (VIP refaits), chaque bloc du milieu a ses
# colonnes (``_colonnes_du_bloc``) : Bridge au milieu, Comptoir sur quatre —
# comme la maquette validée avec le client le 18/12/2026 — et, depuis
# 18.0.1.0.9 (VIP du 19/12/2026), les deux VIP sur les quatre colonnes du
# Comptoir, la rangée de trois du VIP 1 à gauche, au centre et à droite ;
# l'espace plus grand entre la rangée du milieu et celle du bas du VIP 1
# reste un espace bien visible (``ECART_VIDE_PORTRAIT``). Une table du module n'a
# donc jamais deux places contradictoires, et un plan paysage retouché par
# le module (tables ajoutées, retirées, espacées) donne de lui-même son
# dessin portrait ; les tests purs (tests/restaurant) vérifient qu'il tient
# dans le cadre, sans chevauchement, avec des tables assez grandes.
# ----------------------------------------------------------------------

CADRE_PORTRAIT = (600, 800)
# Les deux halls : une colonne à chaque bord, tables de 120 pixels de large
# (6 pixels de marge au bord). Avec moins de 56 pixels de haut, elles sont
# « basses » pour la caisse, comme en paysage : numéro, durée et pastilles
# sur une ligne, DANS la table (la pastille rouge d'Odoo ne déborde pas sur
# la table du dessus). Nom du hall au-dessus, dans une bande de 24 pixels ;
# 6 pixels entre deux tables ; 14 de plus entre deux groupes (20 pixels en
# tout : plus de trois fois l'écart ordinaire), tables de 52 pixels de haut.
HALLS_PORTRAIT = {'hall1': 6, 'hall2': 474}
LARGEUR_HALL_PORTRAIT = 120
HAUT_HALL_PORTRAIT = 24
ECART_HALL_PORTRAIT = 6
ECART_GROUPE_PORTRAIT = 14
# Le milieu, de 140 à 460 pixels (14 pixels de chaque hall : la pastille
# rouge d'une table du milieu, à cheval sur son coin en haut à droite, ne
# touche pas le Hall 2), 8 pixels entre deux colonnes. Un bloc qui occupe
# toute la largeur du milieu en paysage (VIP 1, VIP 2, Comptoir) y est posé
# sur au moins ``COLONNES_MIN_PORTRAIT`` colonnes (autant que de tables dans
# sa plus longue rangée, s'il y en a plus : 4 aux VIP et au Comptoir), chaque
# table à la même proportion de la largeur qu'en paysage (une rangée de
# quatre : les quatre colonnes ; la table du milieu d'une rangée de trois :
# au centre) ; un bloc plus étroit (Bridge) garde ses colonnes côte à côte,
# au milieu, à la largeur d'une table sur trois colonnes.
# Chaque bloc a son nom au-dessus (bande de 20 pixels sous 3 pixels d'écart
# avec le bloc précédent ; le nom est écrit en bas de sa bande) ; 14 pixels
# entre deux rangées (la pastille rouge ne déborde pas sur la table du
# dessus). Un nom plus large que la première table de son bloc moins
# ``MARGE_PASTILLE_PORTRAIT`` (« COMPTOIR », environ 96 pixels, au-dessus
# d'une table de 74) passerait sous la pastille rouge de cette table, qui
# déborde d'environ 12 pixels au-dessus de son coin en haut à droite
# (« COMPT●IR ») : sa bande est montée d'autant (``bande_du_bloc_portrait`` ;
# ``LARGEUR_LETTRE_PORTRAIT`` : largeur comptée large d'une capitale ou d'un
# chiffre gras de 16 pixels, ``LARGEUR_ESPACE_PORTRAIT`` celle d'une espace :
# « VIP 1 », 47 pixels mesurés, compté 58, tient au-dessus d'une table de 74
# sans toucher sa pastille ; « COMPTOIR », 96 mesurés, compté 104, non).
CENTRE_PORTRAIT = (140, 460)
ECART_COLONNES_PORTRAIT = 8
COLONNES_MIN_PORTRAIT = 3
HAUT_CENTRE_PORTRAIT = 24
BANDE_NOM_PORTRAIT = 20
ECART_BLOCS_PORTRAIT = 3
ECART_RANGEES_PORTRAIT = 14
# Un espace plus grand entre deux rangées d'un bloc du milieu, en paysage
# (le VIP 1, entre sa rangée du milieu et celle du bas : un écart de plus de
# 1,15 fois ``PAS_RANGEES``) : 20 pixels de plus que l'écart ordinaire entre
# deux rangées (34 en tout, près de deux fois et demie l'écart ordinaire :
# l'espace se voit), sans trop réduire les tables (neuf rangées au milieu
# depuis que le VIP 1 en a trois : 64 pixels de haut ; 40 de plus les
# ferait passer à 62).
ECART_VIDE_PORTRAIT = 20
MARGE_PASTILLE_PORTRAIT = 14
LARGEUR_LETTRE_PORTRAIT = 13
LARGEUR_ESPACE_PORTRAIT = 6
ORDRE_CENTRE = ('vip1', 'bridge', 'vip2', 'comptoir')
# La salle « À emporter » : 5 colonnes × 8 rangées, 300 à 339 de gauche à
# droite puis de haut en bas (tables de 106 × 85 pixels), dans le même
# cadre (même échelle que la salle « Salle »). 12 pixels entre deux
# colonnes, 14 entre deux rangées ; 16
# pixels en haut et à droite : la pastille rouge, à cheval sur le coin en
# haut à droite d'une table, n'est pas coupée au bord de l'écran.
COLONNES_EMPORTER_PORTRAIT = 5
RANGEES_EMPORTER_PORTRAIT = 8
ECART_COLONNES_EMPORTER_PORTRAIT = 12


def largeur_nom_portrait(nom):
    """La largeur, comptée large, du nom ``nom`` écrit en portrait (police
    grasse de ``TAILLE_POLICE_PORTRAIT`` pixels) : ``LARGEUR_LETTRE_PORTRAIT``
    par lettre ou chiffre, ``LARGEUR_ESPACE_PORTRAIT`` par espace."""
    return (LARGEUR_LETTRE_PORTRAIT * len(nom.replace(' ', ''))
            + LARGEUR_ESPACE_PORTRAIT * nom.count(' '))


def bande_du_bloc_portrait(bloc, largeur):
    """La hauteur de la bande du nom au-dessus du bloc ``bloc`` du milieu,
    en portrait, quand ses tables ont ``largeur`` pixels de large :
    ``BANDE_NOM_PORTRAIT``, plus ``MARGE_PASTILLE_PORTRAIT`` si le nom est
    plus large que la table moins la place de la pastille rouge."""
    nom = BLOCS[bloc][0]
    if largeur_nom_portrait(nom) > largeur - MARGE_PASTILLE_PORTRAIT:
        return BANDE_NOM_PORTRAIT + MARGE_PASTILLE_PORTRAIT
    return BANDE_NOM_PORTRAIT


def _rangees_du_bloc(hauts, pas=None):
    """Les rangées d'un bloc d'après les hauts de ses tables en paysage :
    ({haut: rang}, {rang: nombre d'écarts de groupe au-dessus}). Un pas
    entre deux rangées plus grand de 15 % que le plus petit pas du bloc
    (45 pixels dans les halls : un espace de plus de 7 pixels ajouté entre
    deux tables ; les espaces des halls en ajoutent 12) sépare deux
    groupes. ``pas`` : le pas ordinaire des rangées, s'il est connu
    (``PAS_RANGEES`` au milieu : la rangée du bas du VIP 1, à 70 pixels de
    celle du milieu au lieu de 50, est un autre groupe)."""
    hauts = sorted(set(hauts))
    rangs = {haut: rang for rang, haut in enumerate(hauts)}
    ecarts = [b - a for a, b in zip(hauts, hauts[1:])]
    pas = min(ecarts + ([pas] if pas else [])) if ecarts else 0
    groupes, cumul = {0: 0}, 0
    for rang, ecart in enumerate(ecarts, start=1):
        cumul += 1 if ecart > 1.15 * pas else 0
        groupes[rang] = cumul
    return rangs, groupes


def _portrait_salle(tables=None, cadre=None):
    """{numéro: (gauche, haut, largeur, hauteur)} en portrait, pour chaque
    table de la salle « Salle » (``tables`` : le dessin paysage, ``TABLES``
    par défaut ; ``cadre`` : ``CADRE_PORTRAIT`` par défaut)."""
    tables = TABLES if tables is None else tables
    largeur_cadre, hauteur_cadre = cadre or CADRE_PORTRAIT
    places = {}
    for bloc, gauche in HALLS_PORTRAIT.items():
        numeros = [n for n in sorted(tables) if tables[n][0] == bloc]
        if not numeros:
            continue
        rangs, groupes = _rangees_du_bloc(tables[n][2] for n in numeros)
        nombre = len(rangs)
        pas = (hauteur_cadre - HAUT_HALL_PORTRAIT + ECART_HALL_PORTRAIT
               - ECART_GROUPE_PORTRAIT * groupes[nombre - 1]) // nombre
        if bloc == 'hall2':
            gauche = largeur_cadre - HALLS_PORTRAIT['hall1'] - LARGEUR_HALL_PORTRAIT
        for numero in numeros:
            rang = rangs[tables[numero][2]]
            places[numero] = (gauche, HAUT_HALL_PORTRAIT + pas * rang
                              + ECART_GROUPE_PORTRAIT * groupes[rang],
                              LARGEUR_HALL_PORTRAIT, pas - ECART_HALL_PORTRAIT)
    du_centre = [n for n in sorted(tables) if tables[n][0] in ORDRE_CENTRE]
    if not du_centre:
        return places
    blocs = []
    for bloc in ORDRE_CENTRE:
        numeros = [n for n in du_centre if tables[n][0] == bloc]
        if numeros:
            rangs, groupes = _rangees_du_bloc((tables[n][2] for n in numeros), PAS_RANGEES)
            colonnes = _colonnes_du_bloc(tables, numeros, du_centre)
            blocs.append((numeros, rangs, groupes, colonnes,
                          bande_du_bloc_portrait(bloc, colonnes[1])))
    rangees = sum(len(rangs) for _n, rangs, _g, _c, _b in blocs)
    fixe = (HAUT_CENTRE_PORTRAIT + ECART_BLOCS_PORTRAIT * (len(blocs) - 1)
            + sum(bande + ECART_RANGEES_PORTRAIT * (len(rangs) - 1)
                  + ECART_VIDE_PORTRAIT * groupes[len(rangs) - 1]
                  for _n, rangs, groupes, _c, bande in blocs))
    hauteur = (hauteur_cadre - fixe) // rangees
    haut_bloc = HAUT_CENTRE_PORTRAIT
    for numeros, rangs, groupes, (gauches, largeur), bande in blocs:
        for numero in numeros:
            rang = rangs[tables[numero][2]]
            places[numero] = (
                gauches[tables[numero][1]],
                haut_bloc + bande + (hauteur + ECART_RANGEES_PORTRAIT) * rang
                + ECART_VIDE_PORTRAIT * groupes[rang],
                largeur, hauteur)
        dernier = len(rangs) - 1
        haut_bloc += (bande + (hauteur + ECART_RANGEES_PORTRAIT) * dernier
                      + ECART_VIDE_PORTRAIT * groupes[dernier] + hauteur
                      + ECART_BLOCS_PORTRAIT)
    return places


def _colonnes_du_bloc(tables, numeros, du_centre):
    """Les colonnes portrait d'un bloc du milieu : ({gauche en paysage:
    gauche en portrait}, largeur des tables). ``du_centre`` : les numéros de
    tous les blocs du milieu (pour savoir si ce bloc en occupe toute la
    largeur en paysage)."""
    gauche_centre, droite_centre = CENTRE_PORTRAIT
    largeur_centre = droite_centre - gauche_centre
    gauches = sorted({tables[n][1] for n in numeros})
    tout = [tables[n][1] for n in du_centre]
    g_min, g_max = min(tout), max(tout)
    par_rangee = {}
    for numero in numeros:
        par_rangee[tables[numero][2]] = par_rangee.get(tables[numero][2], 0) + 1
    largeur_min = ((largeur_centre - ECART_COLONNES_PORTRAIT * (COLONNES_MIN_PORTRAIT - 1))
                   // COLONNES_MIN_PORTRAIT)
    if gauches[0] == g_min and gauches[-1] == g_max and g_max > g_min:
        # Toute la largeur : chaque table à la même proportion de la largeur
        # qu'en paysage (les quatre colonnes du Comptoir y tombent juste :
        # 140, 222, 304, 386 ; la table du milieu d'une rangée de trois, au
        # centre).
        colonnes = max(COLONNES_MIN_PORTRAIT, max(par_rangee.values()))
        largeur = (largeur_centre - ECART_COLONNES_PORTRAIT * (colonnes - 1)) // colonnes
        return ({gauche: gauche_centre + round((gauche - g_min) * (largeur_centre - largeur)
                                               / (g_max - g_min))
                 for gauche in gauches}, largeur)
    # Plus étroit : ses colonnes côte à côte, au milieu.
    largeur = min(largeur_min, (largeur_centre - ECART_COLONNES_PORTRAIT * (len(gauches) - 1))
                  // len(gauches))
    debut = gauche_centre + (largeur_centre - largeur * len(gauches)
                             - ECART_COLONNES_PORTRAIT * (len(gauches) - 1)) // 2
    return ({gauche: debut + (largeur + ECART_COLONNES_PORTRAIT) * rang
             for rang, gauche in enumerate(gauches)}, largeur)


def _portrait_emporter(cadre=None):
    largeur_cadre, hauteur_cadre = cadre or CADRE_PORTRAIT
    marge, haut = 6, 16
    largeur = (largeur_cadre - marge - 16 - ECART_COLONNES_EMPORTER_PORTRAIT
               * (COLONNES_EMPORTER_PORTRAIT - 1)) // COLONNES_EMPORTER_PORTRAIT
    hauteur = (hauteur_cadre - haut - ECART_RANGEES_PORTRAIT
               * (RANGEES_EMPORTER_PORTRAIT - 1)) // RANGEES_EMPORTER_PORTRAIT
    return {
        300 + rang: (marge + (largeur + ECART_COLONNES_EMPORTER_PORTRAIT)
                     * (rang % COLONNES_EMPORTER_PORTRAIT),
                     haut + (hauteur + ECART_RANGEES_PORTRAIT) * (rang // COLONNES_EMPORTER_PORTRAIT),
                     largeur, hauteur)
        for rang in range(COLONNES_EMPORTER_PORTRAIT * RANGEES_EMPORTER_PORTRAIT)}


PORTRAIT = _portrait_salle()
PORTRAIT_EMPORTER = _portrait_emporter()

# Les noms écrits sur l'image de fond portrait (data/fond_salle_portrait.png,
# faite par data/fabriquer_fond_salle.py) : (texte, gauche, haut), en
# pixels du dessin portrait, chacun dans la bande au-dessus de son bloc ;
# police grasse de 16 pixels (12 sur l'image paysage) : 2,6 mm de haut sur la
# tablette en plein écran.
HAUTEUR_ETIQUETTE_PORTRAIT = 20
TAILLE_POLICE_PORTRAIT = 16


def _etiquettes_portrait():
    def du_bloc(bloc):
        return [PORTRAIT[n] for n in NUMEROS if TABLES[n][0] == bloc]

    noms = {bloc: nom.upper() for bloc, (nom, _places) in BLOCS.items()}
    etiquettes = [(noms[bloc], min(p[0] for p in du_bloc(bloc)), 2)
                  for bloc in HALLS_PORTRAIT if du_bloc(bloc)]
    # L'entrée du public : en haut, au-dessus des colonnes du centre.
    etiquettes.append(("▲ ENTRÉE DU PUBLIC", CENTRE_PORTRAIT[0] + 62, 2))
    # En haut de la bande de son bloc (``bande_du_bloc_portrait`` : au-dessus
    # de la pastille rouge de la première table quand le nom est plus large
    # qu'elle).
    etiquettes += [(noms[bloc], min(p[0] for p in du_bloc(bloc)),
                    min(p[1] for p in du_bloc(bloc))
                    - bande_du_bloc_portrait(bloc, du_bloc(bloc)[0][2]))
                   for bloc in ORDRE_CENTRE if du_bloc(bloc)]
    return tuple(etiquettes)


ETIQUETTES_PORTRAIT = _etiquettes_portrait()
# L'empreinte (SHA-256) de l'image de fond paysage livrée (data/fond_salle.png,
# depuis 18.0.1.0.9 : « VIP 1 » monté avec son bloc) : l'image portrait n'est
# posée que sur une salle qui a une image paysage du module
# (``EMPREINTES_FONDS_PAYSAGE_DU_MODULE``) — sur une image du client, les
# noms du module seraient faux. Si l'image paysage est refaite, mettre la
# nouvelle empreinte ici et garder l'ancienne dans
# ``EMPREINTES_FONDS_PAYSAGE_ANCIENS``.
EMPREINTE_FOND = '3b620ce72d27e347c2008e7fe7c8174a02adbb1b494c884e9d9e51dc2d34a986'
# L'image paysage livrée de 18.0.1.0.5 à 18.0.1.0.8 (« VIP 1 » à (196, 85) :
# les dessins de 18.0.1.0.6 gardaient les noms à leur place) : une salle qui
# a encore exactement cette image reçoit la nouvelle avec les VIP du
# 19/12/2026 (``fond_paysage_a_remplacer``) ; une image du client n'est
# jamais touchée.
EMPREINTES_FONDS_PAYSAGE_ANCIENS = (
    'b682ffda217f329d675c248c8ed49a20eb271fb475a30003bc7ebe2bbf8c1fe7',
)
EMPREINTES_FONDS_PAYSAGE_DU_MODULE = (EMPREINTE_FOND,) + EMPREINTES_FONDS_PAYSAGE_ANCIENS
# L'empreinte de l'image portrait livrée (data/fond_salle_portrait.png).
EMPREINTE_FOND_PORTRAIT = 'dc4425de97f62e0dd6c48ac15857c496918635b005e1b76d2f6a5a04b6e089d2'


def fond_paysage_a_remplacer(empreinte):
    """L'image paysage (noms des blocs) de la salle « Salle », d'empreinte
    ``empreinte`` (SHA-256 ; ``None`` : aucune), est-elle à remplacer par
    celle du module (data/fond_salle.png) au passage aux VIP du 19/12/2026 ?
    Oui seulement si c'est exactement une image paysage livrée avant
    celle-ci (``EMPREINTES_FONDS_PAYSAGE_ANCIENS`` : son « VIP 1 » serait
    sous la rangée du haut du nouveau VIP 1) ; jamais une image du client,
    ni une salle sans image (retirée par le client)."""
    return empreinte in EMPREINTES_FONDS_PAYSAGE_ANCIENS

# Les dessins portrait livrés AVANT celui-ci, pour les reconnaître à la mise
# à niveau et les remplacer par le dessin du moment. Quand le dessin portrait
# change (le plan paysage est retouché, ou les tailles du portrait), y
# ajouter l'ancien : ``PORTRAITS_ANCIENS`` ({numéro: place} de la salle
# « Salle »), ``PORTRAITS_EMPORTER_ANCIENS`` (salle « À emporter »),
# ``CADRES_PORTRAIT_ANCIENS`` (largeur, hauteur) et
# ``EMPREINTES_FOND_PORTRAIT_ANCIENNES`` (SHA-256 de l'ancienne image
# portrait). Une table qui porte encore une ancienne place portrait du module
# reçoit la nouvelle ; un cadre ou une image portrait du module sont
# remplacés ; ce que le client a mis lui-même (fiche de la table ou de la
# salle, mode développeur) n'est jamais touché.
#
# Le premier dessin portrait (première version de 18.0.1.0.6, non livrée,
# sur le plan de 58 tables) : halls de 13 tables de 120 × 54 au pas de 60,
# sans espace ; milieu sur quatre colonnes de 74 × 67 pixels.
_HAUTS_0105 = {'vip1': (44, 125, 206), 'bridge': (299, 380), 'vip2': (473, 554, 635),
               'comptoir': (728,)}


def _portrait_0105():
    places = {}
    for bloc, gauche in (('hall1', 6), ('hall2', 474)):
        numeros = HALL1 if bloc == 'hall1' else HALL2
        for rang, numero in enumerate(numeros):
            places[numero] = (gauche, 24 + 60 * rang, 120, 54)
    for numero, (bloc, gauche, haut, _l, _h) in TABLES_0105.items():
        if bloc in _HAUTS_0105:
            rang = sorted({t[2] for t in TABLES_0105.values() if t[0] == bloc}).index(haut)
            places[numero] = (140 + 82 * COLONNES_CENTRE.index(gauche),
                              _HAUTS_0105[bloc][rang], 74, 67)
    return places


PORTRAIT_0105 = _portrait_0105()
# La salle « À emporter » de 30 tables (5 colonnes × 6 rangées de 106 × 119).
PORTRAIT_EMPORTER_0105 = {300 + rang: (6 + 118 * (rang % 5), 16 + 133 * (rang // 5), 106, 119)
                          for rang in range(30)}
# Le dessin portrait livré de 18.0.1.0.6 à 18.0.1.0.8 (salle de 47 tables),
# écrit tel qu'il était posé : halls de 120 × 52 ; VIP sur trois colonnes et
# Bridge, tables de 101 × 67 ; Comptoir de 74 × 67.
PORTRAIT_0106 = {
    1: (386, 733, 74, 67), 2: (304, 733, 74, 67), 3: (222, 733, 74, 67), 4: (140, 733, 74, 67),
    5: (6, 748, 120, 52), 6: (6, 690, 120, 52), 7: (6, 632, 120, 52), 8: (6, 574, 120, 52),
    9: (6, 516, 120, 52), 10: (6, 458, 120, 52), 11: (6, 386, 120, 52), 12: (6, 328, 120, 52),
    14: (6, 270, 120, 52), 15: (6, 212, 120, 52), 16: (6, 154, 120, 52), 17: (6, 96, 120, 52),
    18: (6, 24, 120, 52), 19: (195, 296, 101, 67), 20: (304, 296, 101, 67),
    21: (304, 377, 101, 67), 22: (195, 377, 101, 67), 23: (474, 748, 120, 52),
    24: (474, 690, 120, 52), 25: (474, 632, 120, 52), 26: (474, 574, 120, 52),
    27: (474, 516, 120, 52), 28: (474, 458, 120, 52), 29: (474, 386, 120, 52),
    30: (474, 328, 120, 52), 31: (474, 270, 120, 52), 32: (474, 212, 120, 52),
    33: (474, 154, 120, 52), 34: (474, 96, 120, 52), 35: (474, 24, 120, 52),
    100: (358, 629, 101, 67), 101: (140, 629, 101, 67), 102: (358, 548, 101, 67),
    103: (249, 548, 101, 67), 104: (140, 548, 101, 67), 105: (358, 467, 101, 67),
    106: (140, 467, 101, 67), 200: (358, 206, 101, 67), 201: (140, 206, 101, 67),
    202: (358, 125, 101, 67), 203: (140, 125, 101, 67), 204: (358, 44, 101, 67),
    205: (140, 44, 101, 67),
}
PORTRAITS_ANCIENS = (PORTRAIT_0105, PORTRAIT_0106)
PORTRAITS_EMPORTER_ANCIENS = (PORTRAIT_EMPORTER_0105,)
CADRES_PORTRAIT_ANCIENS = ()
EMPREINTES_FOND_PORTRAIT_ANCIENNES = (
    # première version de 18.0.1.0.6 (non livrée)
    'e1253c47e750dfff21c7cab49dce203f175acad33afd6d4b838260c69ad749a7',
    # 18.0.1.0.6 à 18.0.1.0.8
    '3648d14900f28ddfcd485941140569a879ac1d2d835548597cfba1fd45fa228b',
)
# L'écart toléré, en pixels du dessin paysage, entre la place paysage d'une
# table et celle du plan (ou celle de sa référence) : un glissement
# involontaire dans « Modifier le plan » ne compte pas. La même valeur
# qu'aite_pos_restaurant (models/restaurant_table.py, TOLERANCE_PORTRAIT ;
# la caisse : TOLERANCE_REFERENCE), vérifié par les tests du module.
TOLERANCE_PORTRAIT = 10


def place_portrait(numero, salle='principale'):
    """La place portrait ``(gauche, haut, largeur, hauteur)`` de la table
    ``numero`` dans la salle « Salle » (``salle='principale'``) ou « À
    emporter » (``salle='emporter'``) ; ``None`` si le numéro n'y est pas."""
    return (PORTRAIT if salle == 'principale' else PORTRAIT_EMPORTER).get(numero)


def _pres_de_la_place(dessin, attendu):
    return bool(attendu) and all(
        abs(float(dessin.get(champ) or 0) - attendu[champ]) <= TOLERANCE_PORTRAIT
        for champ in CHAMPS_PLACE)


def etat_portrait(numero, dessin, portrait, reference_ok, salle='principale'):
    """Où en est la place portrait de la table ``numero`` trouvée dans la
    salle « Salle » (``salle='principale'``) ou « À emporter »
    (``salle='emporter'``) du module ? ``dessin`` : ses valeurs pour
    CHAMPS_DESSIN (seuls CHAMPS_PLACE comptent) ; ``portrait`` : sa place
    portrait actuelle ``(gauche, haut, largeur, hauteur)`` (largeur 0 : aucune) ;
    ``reference_ok`` : sa place paysage de référence est sa place paysage du
    moment (à la tolérance près, dans la même salle).

    - ``'hors_plan'`` : la table n'est pas à sa place paysage du module, à
      ``TOLERANCE_PORTRAIT`` pixels près (déplacée, redimensionnée, ou une
      table du client, ou un numéro hors du plan) : elle n'est jamais
      touchée ; sa salle reste en paysage sur une tablette tenue en portrait
      tant qu'elle n'a pas de place portrait valable ;
    - ``'a_poser'`` : à sa place paysage, et sans place portrait, ou avec une
      place portrait qui ne vaut plus rien (sa référence n'est plus sa place
      paysage), ou avec une place portrait d'un dessin livré avant celui-ci
      (``PORTRAITS_ANCIENS``), ou avec la place portrait du module mais une
      référence à refaire : la pose écrit sa place portrait et sa référence ;
    - ``'faite'`` : déjà à sa place portrait du module, référence valable ;
    - ``'autre'`` : à sa place paysage, référence valable, mais avec une
      AUTRE place portrait, que le module n'a jamais posée (mise à la main
      sur la fiche de la table) : jamais touchée.
    """
    attendue = table_du_plan(numero) if salle == 'principale' else table_emporter(numero)
    place = place_portrait(numero, salle)
    if not place or not _pres_de_la_place(dessin, attendue):
        return 'hors_plan'
    portrait = tuple(portrait or (0, 0, 0, 0))
    if not (portrait[2] > 0 and portrait[3] > 0):
        return 'a_poser'
    if portrait == place:
        return 'faite' if reference_ok else 'a_poser'
    anciens = PORTRAITS_ANCIENS if salle == 'principale' else PORTRAITS_EMPORTER_ANCIENS
    if not reference_ok or any(portrait == ancien.get(numero) for ancien in anciens):
        return 'a_poser'
    return 'autre'


def cadre_portrait_a_poser(cadre, deja_recu):
    """Le cadre portrait d'une salle du module est-il à (re)poser ?
    ``cadre`` : son cadre actuel (largeur, hauteur) ; ``deja_recu`` : la
    salle a déjà reçu un cadre (registre). Oui pour une salle qui n'en a
    jamais reçu et n'en a pas, ou qui a encore un cadre d'un dessin livré
    avant celui-ci ; non sinon (un cadre retiré ou changé par le client ne
    revient pas)."""
    cadre = tuple(int(v or 0) for v in cadre)
    if cadre == tuple(CADRE_PORTRAIT):
        return False
    if cadre in CADRES_PORTRAIT_ANCIENS:
        return True
    return not deja_recu and cadre == (0, 0)


def fond_portrait_a_poser(empreinte_portrait, empreinte_paysage, deja_recu):
    """Que faire de l'image portrait (noms des blocs) de la salle « Salle » ?
    ``empreinte_portrait`` : SHA-256 de son image portrait (``None`` : aucune) ;
    ``empreinte_paysage`` : celle de son image paysage (``None`` : aucune) ;
    ``deja_recu`` : la salle a déjà reçu son dessin portrait (registre).

    - ``'faite'`` : elle a déjà l'image portrait du module ;
    - ``'remplacer'`` : elle a une image portrait d'un dessin livré avant
      celui-ci ;
    - ``'poser'`` : aucune image portrait, jamais reçue, et l'image paysage
      est une image livrée par le module ;
    - ``'du_client'`` : son image paysage est celle du client (les noms du
      module seraient faux), ou son image portrait a été mise par le client :
      jamais touchée ;
    - ``'aucune'`` : ni image paysage, ni image portrait ;
    - ``'retiree'`` : retirée par le client après la pose : ne revient pas.
    """
    if empreinte_portrait == EMPREINTE_FOND_PORTRAIT:
        return 'faite'
    if empreinte_portrait in EMPREINTES_FOND_PORTRAIT_ANCIENNES:
        return 'remplacer'
    if empreinte_portrait:
        return 'du_client'
    if deja_recu:
        return 'retiree'
    if empreinte_paysage in EMPREINTES_FONDS_PAYSAGE_DU_MODULE:
        return 'poser'
    return 'du_client' if empreinte_paysage else 'aucune'
