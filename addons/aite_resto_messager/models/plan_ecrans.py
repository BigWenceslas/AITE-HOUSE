# -*- coding: utf-8 -*-
"""Les écrans de cuisine du Messager (application « Écran de cuisine » d'Odoo
Enterprise, module pos_preparation_display) : quels champs écrire.

Fichier Python pur, sans import d'Odoo : il est testé tel quel par
tests/restaurant/test_messager_logic.py.

Les sources d'Odoo Enterprise n'étaient pas disponibles à l'écriture : rien
n'est tenu pour acquis sur le modèle de l'écran. Les champs sont choisis par
leur NATURE (lus sur le modèle installé), jamais écrits de confiance :

- le lien vers la caisse : ``pos_config_ids`` s'il relie bien l'écran à
  plusieurs caisses (many2many vers pos.config), sinon l'UNIQUE champ de
  cette nature ;
- les familles : ``category_ids`` s'il relie bien l'écran à plusieurs
  familles (many2many vers pos.category), sinon l'UNIQUE champ de cette
  nature ;
- s'il manque le nom, le lien vers la caisse ou les familles, ou si le modèle
  exige un champ que nous ne connaissons pas, rien n'est créé : un écran sans
  caisse ou sans famille pourrait prendre toutes les commandes.
"""

MODELE_ECRAN = 'pos_preparation_display.display'
# Les quatre postes de la carte (carte_finale.json, « imprimante » de chaque
# famille) : un écran par poste, dans cet ordre.
POSTES = ('Chaud', 'Pizza', 'Froid', 'Bar')
CHAMP_CAISSES, CHAMP_FAMILLES = 'pos_config_ids', 'category_ids'


def plan_ecran(champs):
    """Quels champs du modèle de l'écran écrire ?

    ``champs`` : {nom: {'type', 'comodele', 'requis', 'defaut', 'calcule'}},
    lu sur le modèle installé. Rend ``(champ de la caisse, champ des
    familles, manques)`` ; ``manques`` : ce qui empêche de créer un écran, en
    français, pour le bilan (vide : on peut créer)."""

    def lien(prefere, comodele):
        bons = sorted(nom for nom, c in champs.items()
                      if c.get('type') == 'many2many' and c.get('comodele') == comodele
                      and not c.get('calcule'))
        if prefere in bons:
            return prefere
        return bons[0] if len(bons) == 1 else None

    caisses = lien(CHAMP_CAISSES, 'pos.config')
    familles = lien(CHAMP_FAMILLES, 'pos.category')
    nom = champs.get('name') or {}
    manques = []
    if nom.get('type') != 'char' or nom.get('calcule'):
        manques.append("le nom de l'écran")
    if not caisses:
        manques.append("le lien vers la caisse")
    if not familles:
        manques.append("les familles de l'écran")
    connus = {'name', caisses, familles, 'company_id'}
    manques += ["le champ obligatoire « %s », que nous ne connaissons pas" % nom_champ
                for nom_champ, c in sorted(champs.items())
                if c.get('requis') and not c.get('defaut') and not c.get('calcule')
                and nom_champ not in connus]
    return caisses, familles, manques
