# -*- coding: utf-8 -*-
"""Le plan de la salle du Messager : UNE salle « Salle », 63 tables en
7 blocs, placées comme sur le dessin du client (16/12/2026) : l'entrée du
public en haut, le comptoir en bas. Fichier Python pur, sans import d'Odoo :
il est testé tel quel par tests/restaurant/test_messager_logic.py.

Numéros 1 à 35 SANS 13 (demande du client du 18/12/2026 : « après 12 c'est
14 jusqu'à 35 »), plus 100 à 111, 200 à 211, 300 à 304 :

    Hall 1 (18 à 14,   À emporter (300 à 304)          Hall 2 (35 à 23)
    puis 12 à 5)       VIP 1 (211 à 200, 3 × 4)        une colonne
    une colonne        Bridge (19 20 / 22 21)          à droite,
    à gauche,          VIP 2 (111 à 100, 3 × 4)        de haut en bas
    de haut en bas     Comptoir (4 3 2 1)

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

Deux anciens dessins sont gardés, pour reconnaître à la mise à niveau une
table restée telle que le module l'avait posée :

- jusqu'en 18.0.1.0.1, 12 tables (3 rangées de 4, plus grandes) :
  ``table_d_origine`` ;
- en 18.0.1.0.2 et 18.0.1.0.3, le même plan de 63 tables numérotées 1 à 34
  (Hall 1 17 à 5, Bridge 18 19 / 21 20, Hall 2 34 à 22) : ``table_du_plan_0103``.
  Depuis 18.0.1.0.4, chaque table 13 à 34 de ce plan porte le numéro suivant,
  à la même place (``renumerotation``).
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


def _dessin(hall1, bridge, hall2):
    """(numéro, bloc, gauche, haut, largeur, hauteur), en pixels, pour chaque
    table. Seuls les numéros des deux halls et du Bridge changent d'une
    numérotation à l'autre ; les places, jamais."""
    return (
        _colonne('hall1', hall1, 8, 16)
        + _colonne('hall2', hall2, 866, 16)
        + [(300 + rang, 'emporter', 196 + 129 * rang, 30, 120, 46) for rang in range(5)]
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
# Le plan : 1 à 35 sans 13. Hall 1 de haut en bas : 18 17 16 15 14 12 11 10
# 9 8 7 6 5 ; Bridge : 19 20 / 22 21 ; Hall 2 de haut en bas : 35 à 23.
TABLES = _tables(_dessin(
    hall1=(18, 17, 16, 15, 14, 12, 11, 10, 9, 8, 7, 6, 5),
    bridge=(19, 20, 22, 21),
    hall2=range(35, 22, -1)))
# Le même plan tel que le module le posait en 18.0.1.0.2 et 18.0.1.0.3
# (numéros 1 à 34, avec 13) : les mêmes places, chaque table 13 à 34 un
# numéro plus bas.
TABLES_0103 = _tables(_dessin(
    hall1=range(17, 4, -1),
    bridge=(18, 19, 21, 20),
    hall2=range(34, 21, -1)))
# Les numéros du plan, du plus petit au plus grand : l'ordre de création des
# tables, donc celui de la liste du téléphone (Odoo la trie par ordre de
# création).
NUMEROS = tuple(sorted(TABLES))
NB_TABLES = len(NUMEROS)
NUMEROS_0103 = tuple(sorted(TABLES_0103))
NB_TABLES_ORIGINE = 12
# Les numéros du plan 18.0.1.0.3 qui changent : 13 à 34 deviennent 14 à 35.
A_RENUMEROTER = tuple(range(NUMERO_RETIRE, 35))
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
# Ceux qui disent sa PLACE sur le plan (coin et taille) : les seuls que
# regarde la renumérotation sans 13. Les places assises et la forme n'y
# entrent pas : changées par le client, la table est toujours au même
# endroit, et la renumérotation n'y touche pas.
CHAMPS_PLACE = ('width', 'height', 'position_h', 'position_v')
# Les états (``etat_table``) d'une table dessinée par le module, hier ou
# aujourd'hui : ils désignent la salle du module quand la caisse en a plusieurs.
ETATS_DU_MODULE = ('plan', 'plan_0103', 'origine')


def _dessin_de(tables, numero):
    if numero not in tables:
        return None
    bloc, gauche, haut, largeur, hauteur = tables[numero]
    return {
        'shape': 'square', 'seats': BLOCS[bloc][1], 'width': largeur, 'height': hauteur,
        'position_h': gauche, 'position_v': haut,
    }


def table_du_plan(numero):
    """Le dessin de la table ``numero`` dans le plan réel (1 à 35 sans 13,
    100 à 111, 200 à 211, 300 à 304) ; ``None`` pour un numéro qui n'est pas
    dans le plan (13 compris)."""
    return _dessin_de(TABLES, numero)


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

    - ``'plan'`` : déjà dessinée comme dans le plan réel ;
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
