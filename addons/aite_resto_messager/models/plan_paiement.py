# -*- coding: utf-8 -*-
"""Les modes de paiement de la caisse du Messager (réponse du client du
18/12/2026 à la question Q56, une ligne par mode : « Orange money / Mobile
money / Banque / Espèce / Voici les différents mode de paiement »).

Fichier Python pur, sans import d'Odoo : il est testé tel quel par
tests/restaurant/test_messager_logic.py. Il décide ; models/carte.py
(``_poser_modes_paiement``) lit la base et écrit.

Les quatre modes, dans l'ordre donné par le client, qui est aussi l'ordre des
boutons de l'écran de paiement : Orange Money, Mobile Money, Banque, Espèces.
Tous saisis à la main, sans liaison avec l'opérateur ni terminal.

- « Espèces » et « Mobile Money » sont posés avec la caisse par
  aite_pos_restaurant (Q56 générique : deux modes) : ils sont gardés tels
  quels (mêmes enregistrements, mêmes journaux, l'historique reste).
- « Orange Money » et « Banque » sont ajoutés par ce module (18.0.1.0.6).
- Un mode que le client a déjà créé à la main sous l'un de ces noms (casse,
  accents, tirets, « OM », « MoMo »…, ou un nom qui commence par l'un d'eux :
  « Orange Money Douala », « Banque Atlantique ») est reconnu par son nom
  normalisé et repris tel quel, jamais renommé. Un mode de ce nom qui ne
  peut pas servir (mode d'espèces, terminal, QR code, autre devise, journal
  archivé ou déjà pris par un autre mode de la caisse) n'est pas repris :
  un mode saisi à la main est créé à côté, et le bilan le dit.
- Rien n'est retiré de la caisse : un mode que le client a ajouté reste
  (après les quatre) ; un mode posé par le module puis retiré par le client
  n'est pas remis.

Le mode « Emporté » (demande du client du 19/12/2026, 18.0.1.0.8) : l'argent
des ventes à emporter, reçu comme les autres, mais compté à part (le client
veut voir ces ventes séparées à la fermeture de caisse et dans les
rapports), visible par tous, JUSTE APRÈS Espèces : Orange Money, Mobile
Money, Banque, Espèces, Emporté, puis l'ardoise (manager). Il est posé une
fois, à part des quatre (``rangs_avec_emporte``), y compris sur une caisse
dont les quatre sont déjà posés (18.0.1.0.6). Sur un journal de BANQUE
« Emporté » : Odoo 18 ne compte à la fermeture qu'un seul mode d'espèces par
caisse (le premier ; un second mode d'espèces a bien son journal, mais ni
champ de comptage ni écart à la fermeture), alors qu'un mode de banque a sa
ligne, son champ de comptage et son écart au contrôle de fermeture.
"""
import re
import unicodedata

# (clé, nom à l'écran) dans l'ordre du client.
MODES = (
    ('orange_money', "Orange Money"),
    ('mobile_money', "Mobile Money"),
    ('banque', "Banque"),
    ('especes', "Espèces"),
)
ORDRE = tuple(cle for cle, _nom in MODES)
NOMS = dict(MODES)
# « Emporté » (18.0.1.0.8), juste après Espèces : posé à part des quatre
# (models/carte.py, ``_poser_mode_emporte``), mais rangé et reconnu avec eux.
EMPORTE = 'emporte'
ORDRE_ECRAN = ORDRE + (EMPORTE,)
NOMS_ECRAN = dict(NOMS, **{EMPORTE: "Emporté"})
# Posés avec la caisse par aite_pos_restaurant : jamais créés ni remis par ce
# module (absents de la caisse, c'est le client qui les a retirés).
HISTORIQUES = ('mobile_money', 'especes')
# Ajoutés par ce module (18.0.1.0.6).
NOUVEAUX = ('orange_money', 'banque')
# Les noms (normalisés) sous lesquels le client a pu créer chaque mode à la
# main. « Espèces » est reconnu à sa nature (mode d'espèces, compté à la
# fermeture), quel que soit son nom (« Cash » en anglais) : jamais deux modes
# d'espèces sur une caisse.
ALIAS = {
    'orange_money': ('orange money', 'orange', 'om', 'orange mobile money'),
    'mobile_money': ('mobile money', 'momo', 'mtn momo', 'mtn mobile money'),
    'banque': ('banque', 'bank'),
    EMPORTE: ('emporte', 'emportes', 'emporter', 'a emporter', 'vente a emporter',
              'ventes a emporter', 'take away', 'takeaway'),
}
# Le journal de banque d'« Orange Money », créé s'il manque (comme celui de
# « Mobile Money » dans aite_pos_restaurant) ; celui de « Banque » quand la
# société n'a plus le journal de banque de son plan comptable.
NOM_JOURNAL = {'orange_money': "Orange Money", 'banque': "Banque", EMPORTE: "Emporté"}


def nom_normalise(nom):
    """« Orange-money », « ORANGE MONEY », « Orange  money » → « orange money » ;
    « Espèce » → « espece » (minuscules, sans accent, ponctuation en espace)."""
    texte = (nom or '').replace('œ', 'oe').replace('Œ', 'Oe')
    ascii_ = unicodedata.normalize('NFKD', texte).encode('ascii', 'ignore').decode()
    return ' '.join(re.sub(r'[^a-z0-9]+', ' ', ascii_.lower()).split())


def _porte_l_alias(nom, alias):
    """``nom`` (normalisé) est ``alias`` ou commence par ses mots :
    « orange money douala » porte « orange money », « omelette » ne porte
    pas « om »."""
    return nom == alias or nom.startswith(alias + ' ')


def cle_du_mode(noms, especes=False):
    """La clé (``ORDRE``) d'un mode de paiement, ou None. ``noms`` : ses
    noms dans chaque langue de la base ; ``especes`` : c'est un mode
    d'espèces (compté à la fermeture). Un mode d'espèces est « Espèces » quel
    que soit son nom ; un autre mode n'est jamais « Espèces ». Un nom qui
    commence par un alias compte (« Orange Money Douala », « Mobile money
    MTN », « Banque Atlantique ») ; « Carte bancaire », « Virement » ou le
    seul nom d'une banque (« Afriland ») ne sont pas reconnus. « Emporté »
    (« À emporter », « Take away ») est reconnu aussi (18.0.1.0.8), MÊME sur
    un mode d'espèces : un client qui l'a créé lui-même sur un journal
    d'espèces garde son mode, qui n'est jamais pris pour « Espèces »."""
    normalises = {nom_normalise(nom) for nom in noms if nom}
    if especes:
        if any(_porte_l_alias(nom, alias) for nom in normalises
               for alias in ALIAS[EMPORTE]):
            return EMPORTE
        return 'especes'
    for cle in ORDRE_ECRAN:
        for alias in ALIAS.get(cle, ()):
            if any(_porte_l_alias(nom, alias) for nom in normalises):
                return cle
    return None


def nom_libre(nom, pris):
    """``nom``, ou « nom (2) », « nom (3) »… si un autre enregistrement porte
    déjà ce nom (``pris`` : les noms existants, comparés normalisés) : le
    journal créé pour un mode ne porte jamais le nom d'un journal du client
    qu'il n'a pas pu reprendre (un journal d'espèces « Orange Money », par
    exemple)."""
    pris = {nom_normalise(n) for n in pris if n}
    candidat, rang = nom, 1
    while nom_normalise(candidat) in pris:
        rang += 1
        candidat = "%s (%d)" % (nom, rang)
    return candidat


def modes_a_faire(sur_la_caisse, deja, de_la_societe):
    """Que faire de chacun des quatre modes ?

    ``sur_la_caisse`` : {clé: [ids]} des modes de la caisse reconnus ;
    ``deja`` : clés déjà posées sur cette caisse par le module (registre) ;
    ``de_la_societe`` : {clé: id} d'un mode de la société, hors de la caisse,
    reconnu par son nom et utilisable (saisi à la main).

    Rend {clé: (décision, id)} ; décisions :

    - 'garder' : déjà sur la caisse (``id`` : le premier) — rien n'est touché ;
    - 'retire' : posé une fois par le module, retiré depuis par le client —
      pas remis ;
    - 'absent' : « Espèces » ou « Mobile Money » (posés avec la caisse par
      aite_pos_restaurant) n'est plus sur la caisse : le client l'a retiré,
      il n'est pas remis ;
    - 'reprendre' : un mode du client de ce nom, hors de la caisse, y est
      ajouté tel quel ;
    - 'creer' : créé (avec son journal s'il manque), puis ajouté."""
    decisions = {}
    for cle in ORDRE:
        ids = sur_la_caisse.get(cle) or []
        if ids:
            decisions[cle] = ('garder', ids[0])
        elif cle in deja:
            decisions[cle] = ('retire', None)
        elif cle in HISTORIQUES:
            decisions[cle] = ('absent', None)
        elif de_la_societe.get(cle):
            decisions[cle] = ('reprendre', de_la_societe[cle])
        else:
            decisions[cle] = ('creer', None)
    return decisions


def ordre_des_modes(modes):
    """Les rangs (``sequence`` d'Odoo) qui mettent les modes de la caisse dans
    l'ordre du client : les quatre d'abord (Orange Money, Mobile Money,
    Banque, Espèces, et Emporté juste après s'il est déjà sur la caisse),
    puis les autres modes de la caisse (l'ardoise, un mode ajouté par le
    client), dans leur ordre actuel.

    ``modes`` : [(id, rang actuel, clé ou None)]. L'écran de paiement d'Odoo
    18 range les boutons par rang, puis dans l'ordre de la caisse (rang,
    puis id). Rend {id: nouveau rang} pour les seuls modes dont le rang
    change ; vide si l'ordre est déjà le bon (rien n'est écrit)."""
    def actuel(mode):
        return (mode[1] or 0, mode[0])

    quatre = sorted((m for m in modes if m[2] in ORDRE_ECRAN),
                    key=lambda m: (ORDRE_ECRAN.index(m[2]),) + actuel(m))
    autres = sorted((m for m in modes if m[2] not in ORDRE_ECRAN), key=actuel)
    cible = quatre + autres
    if [m[0] for m in sorted(modes, key=actuel)] == [m[0] for m in cible]:
        return {}
    return {m[0]: rang for rang, m in enumerate(cible, start=1) if (m[1] or 0) != rang}


def rangs_avec_emporte(modes, emporte):
    """Les rangs qui mettent le mode ``emporte`` (son id) JUSTE APRÈS
    Espèces, sans changer l'ordre des autres modes de la caisse (l'ordre est
    au client : s'il a mis Espèces en tête, Emporté vient en deuxième).
    Sans Espèces sur la caisse (le client l'a retiré), après le dernier des
    quatre modes du client ; sans aucun des quatre, en premier.

    ``modes`` : [(id, rang actuel, clé ou None)] de la caisse, Emporté
    compris. Rend {id: nouveau rang} pour les seuls modes dont le rang
    change ; vide si Emporté est déjà à sa place (rien n'est écrit)."""
    def actuel(mode):
        return (mode[1] or 0, mode[0])

    lui = [m for m in modes if m[0] == emporte]
    if not lui:
        return {}
    autres = sorted((m for m in modes if m[0] != emporte), key=actuel)
    place = 0
    for rang, mode in enumerate(autres, start=1):
        if mode[2] == 'especes':
            place = rang
            break
        if mode[2] in ORDRE:
            place = rang
    cible = autres[:place] + lui + autres[place:]
    if [m[0] for m in sorted(modes, key=actuel)] == [m[0] for m in cible]:
        return {}
    return {m[0]: rang for rang, m in enumerate(cible, start=1) if (m[1] or 0) != rang}
