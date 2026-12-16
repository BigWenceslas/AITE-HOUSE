# Modules FACTICES — jamais livrés

Ce dossier n'est PAS dans `addons/` et ne part jamais chez un client. Il sert
à exercer, sur Odoo Community, le code qui règle les écrans de cuisine d'Odoo
Enterprise (`addons/aite_resto_messager/models/carte.py`,
`_poser_ecrans_cuisine`), dont les sources n'étaient pas disponibles.

- `pos_preparation_display/` : un module FACTICE qui porte le nom du module
  d'Odoo Enterprise et un modèle `pos_preparation_display.display` réduit à
  ce que nous savons de lui par les tests d'Odoo Community (nom, caisses,
  familles) plus des étapes par défaut. Il n'affiche rien et ne reçoit aucune
  commande. Comme il porte le vrai nom, « AITE HOUSE — Restaurant »
  l'installe de lui-même : l'ordre réel d'installation est rejoué.
- `aite_essai_ecran_cuisine/` : les tests qui ont besoin de ce modèle.

Essai (base jetable, jamais une base de client) : ajouter ce dossier à
`addons_path`, puis

    odoo-bin -c <conf> -d <base neuve> -i aite_resto_messager,aite_essai_ecran_cuisine \
        --without-demo=all --test-enable --test-tags /aite_essai_ecran_cuisine --stop-after-init

Ce que ces essais ne prouvent pas : les vrais champs d'Odoo Enterprise, ses
étapes par défaut, son affichage, la réception des commandes par l'écran.
