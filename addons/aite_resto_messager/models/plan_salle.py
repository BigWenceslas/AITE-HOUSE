# -*- coding: utf-8 -*-
"""Le plan des salles du Messager. Fichier Python pur, sans import d'Odoo :
il est testé tel quel par tests/restaurant/test_messager_logic.py.

Deux salles sur la caisse, dans cet ordre (onglets de la caisse) :

1. « Salle » : 58 tables en 6 blocs, placées comme sur le dessin du client
   (16/12/2026) : l'entrée du public en haut, le comptoir en bas. Numéros 1 à
   35 SANS 13 (demande du client du 18/12/2026 : « après 12 c'est 14 jusqu'à
   35 »), plus 100 à 111 et 200 à 211 :

    Hall 1 (18 à 14,   (place libre en haut)           Hall 2 (35 à 23)
    puis 12 à 5)       VIP 1 (211 à 200, 3 × 4)        une colonne
    une colonne        Bridge (19 20 / 22 21)          à droite,
    à gauche,          VIP 2 (111 à 100, 3 × 4)        de haut en bas
    de haut en bas     Comptoir (4 3 2 1)

2. « À emporter » (demande du client du 18/12/2026 : « une deuxième plan
   avec au moins 30 tables pour les emporter ») : 30 tables, 300 à 329,
   1 place chacune, 5 rangées de 6, numéros croissants de gauche à droite
   puis de haut en bas (300 en haut à gauche, 329 en bas à droite). Jusqu'en
   18.0.1.0.4, les tables 300 à 304 étaient un bloc « À emporter » en haut au
   centre de la salle « Salle » (``table_emporter_0104``) : depuis
   18.0.1.0.5, elles sont dans cette salle, et la place qu'elles laissent en
   haut au centre de la salle « Salle » reste libre (aucune autre table n'a
   bougé).

Les deux dessins sont calés sur la zone du plan d'une tablette tenue en
paysage de 1 024 × 768 (1 024 × 632 pixels une fois la barre, la rangée des
onglets des salles et de la phrase d'état, et la légende déduites : mesuré
le 18/12/2026 avec aite_pos_restaurant 18.0.1.0.20) et ont la même emprise,
1 016 × 621 pixels :
sur un autre écran (la tablette du Messager : 960 × 600 en plein écran ; une
tablette tenue en portrait), la caisse met le plan de la salle affichée —
tables et image des noms — à l'échelle de la place (aite_pos_restaurant
18.0.1.0.19 et 18.0.1.0.20), et les deux salles ont la même échelle. Les tables de la salle
« Salle » sont larges et basses (150 × 41 à 46 pixels) : c'est le prix de
13 tables l'une sous l'autre dans chaque hall ; celles de la salle « À
emporter » ont la place d'être grandes (148 × 105 pixels).

Les noms des blocs de la salle « Salle » ne sont pas des tables : ils sont
écrits sur son image de fond (``ETIQUETTES``, image data/fond_salle.png
fabriquée par data/fabriquer_fond_salle.py). La salle « À emporter » n'a pas
d'image : son nom est sur son onglet.

Trois anciens dessins sont gardés, pour reconnaître à la mise à niveau une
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
  (``etat_emporter``, ``emporter_a_faire``).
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

# Les quatre colonnes du centre (VIP 1, VIP 2, comptoir) et les deux du
# milieu (Bridge).
COLONNES_CENTRE = (196, 357, 518, 679)
LARGEUR = 150


def _colonne(bloc, numeros, gauche, haut):
    """13 tables l'une sous l'autre, dans l'ordre où les numéros sont donnés
    (de haut en bas)."""
    return [(numero, bloc, gauche, haut + 47 * rang, LARGEUR, 41)
            for rang, numero in enumerate(numeros)]


def _rangees(bloc, numeros, haut, colonnes=COLONNES_CENTRE):
    """Des rangées de tables de 46 pixels de haut, au pas de 50, dans l'ordre
    où les numéros sont donnés (de gauche à droite, puis la rangée dessous)."""
    return [(numero, bloc, colonnes[rang % len(colonnes)], haut + 50 * (rang // len(colonnes)),
             LARGEUR, 46)
            for rang, numero in enumerate(numeros)]


# Le bloc « À emporter » de la salle « Salle », de 18.0.1.0.2 à 18.0.1.0.4 :
# 300 à 304, en haut au centre, de gauche à droite.
BLOC_EMPORTER_0104 = [(300 + rang, 'emporter', 196 + 129 * rang, 30, 120, 46) for rang in range(5)]


def _dessin(hall1, bridge, hall2, emporter=False):
    """(numéro, bloc, gauche, haut, largeur, hauteur), en pixels, pour chaque
    table de la salle « Salle ». Seuls les numéros des deux halls et du Bridge
    changent d'une numérotation à l'autre ; les places, jamais. ``emporter`` :
    avec l'ancien bloc « À emporter » (jusqu'en 18.0.1.0.4)."""
    return (
        _colonne('hall1', hall1, 8, 16)
        + _colonne('hall2', hall2, 866, 16)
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
# Le plan de la salle « Salle » : 1 à 35 sans 13, 100 à 111, 200 à 211 (58
# tables). Hall 1 de haut en bas : 18 17 16 15 14 12 11 10 9 8 7 6 5 ;
# Bridge : 19 20 / 22 21 ; Hall 2 de haut en bas : 35 à 23.
TABLES = _tables(_dessin(
    hall1=(18, 17, 16, 15, 14, 12, 11, 10, 9, 8, 7, 6, 5),
    bridge=(19, 20, 22, 21),
    hall2=range(35, 22, -1)))
# Le même plan tel que le module le posait en 18.0.1.0.2 et 18.0.1.0.3
# (numéros 1 à 34, avec 13, et le bloc « À emporter » 300 à 304) : les mêmes
# places, chaque table 13 à 34 un numéro plus bas.
TABLES_0103 = _tables(_dessin(
    hall1=range(17, 4, -1),
    bridge=(18, 19, 21, 20),
    hall2=range(34, 21, -1),
    emporter=True))
# Le bloc « À emporter » de la salle « Salle », de 18.0.1.0.2 à 18.0.1.0.4.
TABLES_EMPORTER_0104 = _tables(BLOC_EMPORTER_0104)
NUMEROS_EMPORTER_0104 = tuple(sorted(TABLES_EMPORTER_0104))

# La salle « À emporter » : 300 à 329, 5 rangées de 6, de gauche à droite
# puis de haut en bas ; tables de 148 × 105 pixels, 24 pixels entre deux
# colonnes, 18 entre deux rangées ; même emprise que la salle « Salle »
# (1 016 × 621), donc même échelle à l'écran.
COLONNES_EMPORTER = 6
RANGEES_EMPORTER = 5
TABLES_EMPORTER = {
    300 + rang: ('emporter', 8 + 172 * (rang % COLONNES_EMPORTER),
                 24 + 123 * (rang // COLONNES_EMPORTER), 148, 105)
    for rang in range(COLONNES_EMPORTER * RANGEES_EMPORTER)}
NUMEROS_EMPORTER = tuple(sorted(TABLES_EMPORTER))
NB_TABLES_EMPORTER = len(NUMEROS_EMPORTER)
# Les numéros du plan, du plus petit au plus grand : l'ordre de création des
# tables, donc celui de la liste du téléphone (Odoo la trie par ordre de
# création).
NUMEROS = tuple(sorted(TABLES))
NB_TABLES = len(NUMEROS)
NUMEROS_0103 = tuple(sorted(TABLES_0103))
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
    ("VIP 1", 196, 85),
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
ETATS_DU_MODULE = ('plan', 'emporter_0104', 'plan_0103', 'origine')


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
    (1 à 35 sans 13, 100 à 111, 200 à 211) ; ``None`` pour un numéro qui
    n'est pas dans ce plan (13 et les tables à emporter compris)."""
    return _dessin_de(TABLES, numero)


def table_emporter(numero):
    """Le dessin de la table ``numero`` (300 à 329) dans la salle « À
    emporter » ; ``None`` hors de cette salle."""
    return _dessin_de(TABLES_EMPORTER, numero)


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

    - ``'faite'`` : à sa place du plan sans 13 sous ce numéro (posée sans 13,
      ou déjà renumérotée : elle ne l'est jamais deux fois) ;
    - ``'a_renumeroter'`` : table 13 à 34 restée à sa place du plan
      18.0.1.0.3, sous son ancien numéro ;
    - ``'client'`` : tout le reste (déplacée, redimensionnée, archivée, rangée
      dans une autre salle, numéro porté par deux tables) : jamais touchée.

    Aucune place du plan 18.0.1.0.3 n'est celle du même numéro dans le plan
    sans 13 (testé) : les deux premiers cas ne se confondent jamais.
    """
    if not (active and dans_la_salle and seule):
        return 'client'
    if _a_la_place(dessin, table_du_plan(numero)):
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
    329) trouvée dans la base ? ``dessin`` : ses valeurs pour CHAMPS_DESSIN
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
      une autre salle, numéro porté par deux tables, ou un numéro 305 à 329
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
    """La salle « À emporter », numéro par numéro (300 à 329). ``etats`` :
    {numéro: résultat de ``etat_emporter``, ou ``None`` si aucune table de la
    caisse ne porte ce numéro} (un numéro absent vaut ``None``) ; ``recus`` :
    les numéros que la salle a déjà reçus (registre) — jamais retouchés,
    même supprimés ou déplacés ensuite par le client.

    Rend un dictionnaire de listes de numéros, croissants :

    - ``'creer'`` : aucune table de la caisse ne porte ce numéro (305 à 329,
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
# bas, chaque table garde sa colonne (même gauche en paysage) et un écart
# plus grand que les autres entre deux rangées du paysage (un groupe de
# tables séparé du suivant) en reste un en portrait ; le pas et la taille
# des tables se calculent pour remplir le cadre. Une table du module n'a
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
# 6 pixels entre deux tables ; 12 de plus entre deux groupes.
HALLS_PORTRAIT = {'hall1': 6, 'hall2': 474}
LARGEUR_HALL_PORTRAIT = 120
HAUT_HALL_PORTRAIT = 24
ECART_HALL_PORTRAIT = 6
ECART_GROUPE_PORTRAIT = 12
# Le milieu, de 140 à 460 pixels (14 pixels de chaque hall : la pastille
# rouge d'une table du milieu, à cheval sur son coin en haut à droite, ne
# touche pas le Hall 2) : autant de colonnes que de gauches différentes
# parmi les tables du milieu en paysage (4), dans le même ordre, 8 pixels
# entre deux colonnes. Chaque bloc a son nom au-dessus (bande de 20 pixels
# sous 6 pixels d'écart avec le bloc précédent) ; 14 pixels entre deux
# rangées (la pastille rouge ne déborde pas sur la table du dessus).
CENTRE_PORTRAIT = (140, 460)
ECART_COLONNES_PORTRAIT = 8
HAUT_CENTRE_PORTRAIT = 24
BANDE_NOM_PORTRAIT = 20
ECART_BLOCS_PORTRAIT = 6
ECART_RANGEES_PORTRAIT = 14
ORDRE_CENTRE = ('vip1', 'bridge', 'vip2', 'comptoir')
# La salle « À emporter » : 5 colonnes × 6 rangées, 300 à 329 de gauche à
# droite puis de haut en bas, dans le même cadre (même échelle que la salle
# « Salle »). 12 pixels entre deux colonnes, 14 entre deux rangées ; 16
# pixels en haut et à droite : la pastille rouge, à cheval sur le coin en
# haut à droite d'une table, n'est pas coupée au bord de l'écran.
COLONNES_EMPORTER_PORTRAIT = 5
RANGEES_EMPORTER_PORTRAIT = 6
ECART_COLONNES_EMPORTER_PORTRAIT = 12


def _rangees_du_bloc(hauts):
    """Les rangées d'un bloc d'après les hauts de ses tables en paysage :
    ({haut: rang}, {rang: nombre d'écarts de groupe au-dessus}). Un pas
    entre deux rangées plus grand de 15 % que le plus petit pas du bloc
    (47 pixels dans les halls : un espace de plus de 7 pixels ajouté entre
    deux tables) sépare deux groupes."""
    hauts = sorted(set(hauts))
    rangs = {haut: rang for rang, haut in enumerate(hauts)}
    ecarts = [b - a for a, b in zip(hauts, hauts[1:])]
    pas = min(ecarts) if ecarts else 0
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
    colonnes = sorted({tables[n][1] for n in du_centre})
    if not colonnes:
        return places
    gauche_centre, droite_centre = CENTRE_PORTRAIT
    largeur = (droite_centre - gauche_centre
               - ECART_COLONNES_PORTRAIT * (len(colonnes) - 1)) // len(colonnes)
    blocs = []
    for bloc in ORDRE_CENTRE:
        numeros = [n for n in du_centre if tables[n][0] == bloc]
        if numeros:
            rangs, groupes = _rangees_du_bloc(tables[n][2] for n in numeros)
            blocs.append((numeros, rangs, groupes))
    rangees = sum(len(rangs) for _n, rangs, _g in blocs)
    fixe = (HAUT_CENTRE_PORTRAIT + (BANDE_NOM_PORTRAIT + ECART_BLOCS_PORTRAIT) * len(blocs)
            - ECART_BLOCS_PORTRAIT
            + sum(ECART_RANGEES_PORTRAIT * (len(rangs) - 1)
                  + ECART_GROUPE_PORTRAIT * groupes[len(rangs) - 1]
                  for _n, rangs, groupes in blocs))
    hauteur = (hauteur_cadre - fixe) // rangees
    haut_bloc = HAUT_CENTRE_PORTRAIT
    for numeros, rangs, groupes in blocs:
        for numero in numeros:
            rang = rangs[tables[numero][2]]
            places[numero] = (
                gauche_centre + (largeur + ECART_COLONNES_PORTRAIT)
                * colonnes.index(tables[numero][1]),
                haut_bloc + BANDE_NOM_PORTRAIT + (hauteur + ECART_RANGEES_PORTRAIT) * rang
                + ECART_GROUPE_PORTRAIT * groupes[rang],
                largeur, hauteur)
        dernier = len(rangs) - 1
        haut_bloc += (BANDE_NOM_PORTRAIT + (hauteur + ECART_RANGEES_PORTRAIT) * dernier
                      + ECART_GROUPE_PORTRAIT * groupes[dernier] + hauteur
                      + ECART_BLOCS_PORTRAIT)
    return places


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
    etiquettes += [(noms[bloc], min(p[0] for p in du_bloc(bloc)),
                    min(p[1] for p in du_bloc(bloc)) - HAUTEUR_ETIQUETTE_PORTRAIT)
                   for bloc in ORDRE_CENTRE if du_bloc(bloc)]
    return tuple(etiquettes)


ETIQUETTES_PORTRAIT = _etiquettes_portrait()
# L'empreinte (SHA-256) de l'image de fond paysage livrée depuis 18.0.1.0.5
# (data/fond_salle.png) : l'image portrait n'est posée que sur une salle qui
# a encore exactement cette image — sur une image du client, les noms du
# module seraient faux. Si l'image paysage est refaite, ajouter la nouvelle
# empreinte ici (et garder l'ancienne).
EMPREINTE_FOND = 'b682ffda217f329d675c248c8ed49a20eb271fb475a30003bc7ebe2bbf8c1fe7'
EMPREINTES_FONDS_PAYSAGE_DU_MODULE = (EMPREINTE_FOND,)
# L'empreinte de l'image portrait livrée (data/fond_salle_portrait.png).
EMPREINTE_FOND_PORTRAIT = 'e1253c47e750dfff21c7cab49dce203f175acad33afd6d4b838260c69ad749a7'

# Les dessins portrait livrés AVANT celui-ci, pour les reconnaître à la mise
# à niveau et les remplacer par le dessin du moment (le premier dessin
# portrait est celui-ci : rien encore). Quand le dessin portrait change (le
# plan paysage est retouché, ou les tailles du portrait), y ajouter
# l'ancien : ``PORTRAITS_ANCIENS`` ({numéro: place} de la salle « Salle »),
# ``PORTRAITS_EMPORTER_ANCIENS`` (salle « À emporter »), ``CADRES_PORTRAIT_
# ANCIENS`` (largeur, hauteur) et ``EMPREINTES_FOND_PORTRAIT_ANCIENNES``
# (SHA-256 de l'ancienne image portrait). Une table qui porte encore une
# ancienne place portrait du module reçoit la nouvelle ; un cadre ou une
# image portrait du module sont remplacés ; ce que le client a mis lui-même
# (fiche de la table ou de la salle, mode développeur) n'est jamais touché.
PORTRAITS_ANCIENS = ()
PORTRAITS_EMPORTER_ANCIENS = ()
CADRES_PORTRAIT_ANCIENS = ()
EMPREINTES_FOND_PORTRAIT_ANCIENNES = ()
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
