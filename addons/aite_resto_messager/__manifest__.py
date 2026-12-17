# -*- coding: utf-8 -*-
{
    'name': "AITE — Restaurant Le Messager (carte finale, tout installer)",
    'summary': "Installez CE module sur une base neuve : il installe toute la suite restaurant, "
               "les quatre tableaux de bord et pose la carte finale du Messager (199 produits)",
    'description': """
Restaurant Le Messager (Douala) — module de production
======================================================

**Installez ce seul module, sur une base neuve créée SANS données de
démonstration : il installe tout.**

Activer ce module installe, en une fois :

* le restaurant AITE (aite_house_restaurant) : la caisse au service à table
  contrôlé (aite_pos_restaurant), l'ardoise (aite_pos_credit), l'analyse des
  ventes (aite_pos_analytics, aite_pos_analytics_hr) et, sur Odoo Enterprise,
  l'écran de cuisine ;
* les quatre tableaux de bord : Direction (aite_direction_dashboard),
  Achats (aite_purchase_dashboard), Stock & Inventaire (aite_stock_dashboard)
  et l'analyse de la caisse (aite_pos_analytics).

Il pose ensuite, une seule fois :

* la société « Restaurant Le Messager », à Douala, seulement si elle porte
  encore un nom par défaut à la première pose (un vrai nom n'est jamais
  changé, et jamais deux sociétés du même nom) ;
* la caisse « Restaurant » au service à table contrôlé, avec UNE salle de
  63 tables en 7 blocs, placées comme sur le dessin du client du 16/12/2026
  (l'entrée du public en haut, le comptoir en bas) : Comptoir 1 à 4, Hall 1
  5 à 17, Bridge 18 à 21, Hall 2 22 à 34, VIP 2 100 à 111, VIP 1 200 à 211,
  À emporter 300 à 304. Toutes les tables sont visibles sans défilement sur
  une tablette, en paysage comme en portrait (la caisse met le plan à
  l'échelle de l'écran : aite_pos_restaurant 18.0.1.0.19 ; sur un
  téléphone, la liste des tables) ; les noms des blocs sont écrits sur l'image
  de fond de la salle (data/fond_salle.png, jamais posée à la place d'une
  image du client) ; places par table, à corriger : Hall 4, VIP 2, Bridge 2,
  Comptoir 1, À emporter 1. Le plan se retouche dans Point de Vente →
  Configuration → Plans de salle. La caisse n'est créée
  qu'à la première pose : une mise à niveau ne crée jamais de caisse, de
  journal ni de mode de paiement ;
* sur Odoo Enterprise, quand l'application « Écran de cuisine » est
  installée : les quatre écrans de cuisine Chaud, Pizza, Froid, Bar de cette
  caisse, chacun avec ses familles (Bar = toutes les boissons), créés une
  fois, jamais modifiés ensuite. NON ESSAYÉ SUR ODOO ENTERPRISE : à vérifier
  devant les écrans avant le premier service ;
* « Grouper les produits par famille sur l'addition et le ticket », coché
  une fois sur cette caisse ;
* « Plusieurs groupes sur une même table », coché une fois sur cette caisse
  (à l'installation, ou à la première mise à niveau qui apporte la
  fonction, caisse ouverte ou non) : deux groupes à la même table, chacun
  sa commande et son addition ; si le client le décoche ensuite, une mise à
  niveau ne le recoche pas ;
* les familles de la caisse de la carte finale (41 familles sur trois niveaux
  au plus : Petit déjeuner, Suppléments, Sandwiches, Salades, Entrées, Pizzas,
  Kid's menu, Poulet, Pâtes, Plats chauds, Fruits de mer, Grillades, Packs,
  Crêpes & gaufres, Glaces & desserts, Afternoon tea, Bar…), et les mêmes noms
  en catégories de produit ;
* les 193 produits du menu final, aux prix du menu, en FCFA, sans taxe (la TVA
  se règle avec le comptable) ; une taille = un produit (une touche en caisse) ;
  dont les 8 bières 65 cl à 2 000 F (Kadji, 33 Export, Castel, Booster Gin,
  Booster Mangue, Booster Zombie, Castle, Doppel) ;
* sur décision du client, 6 produits repris de l'ancien fichier Excel
  (Sardine, Pizza Trois fromages, Salade au thon, Bordeaux blanc, Bleu label,
  Bière importée 33 cl), chacun noté « Repris de l'ancien fichier Excel,
  absent du menu final : à confirmer par le client » ; la Salade au thon, sans
  prix connu, est posée à 0 F hors caisse (« Prix à saisir par le client, puis
  cocher Disponible dans le PdV ») : 199 produits en tout ;
* les choix sans supplément (accompagnement, cuisson, parfum, saveur, alcool
  et diluant du Conso) : une petite fenêtre de choix en caisse, le choix part
  sur le bon de préparation ;
* les 56 boissons revendues suivies en stock, leurs catégories (Bar) en
  « Coût moyen (AVCO) », SANS coût : chaque fiche dit « Prix d'achat à saisir
  (aucun coût posé par le module). ».

Ce module ne pose AUCUNE donnée fictive : ni équipe, ni compte de
démonstration, ni coût, ni stock de départ, ni vente, ni achat. L'équipe et
ses codes, les comptes, le stock de départ et les coûts sont saisis par le
client. **Avant la première ouverture de la caisse** : Employés → chaque
personne de l'équipe → « Niveau en caisse » (un code à 4 chiffres est
proposé) ; sans personne à code, la caisse le dit et ne s'ouvre pas. Pour une démonstration, installer à la place le module
« AITE — Restaurant Le Messager : données de test » (aite_resto_messager_demo).

Les produits n'ont pas de société : ils sont partagés entre les sociétés de
la base.

Les imprimantes de préparation ne sont pas créées (adresses IP inconnues) :
créer Chaud, Pizza, Froid, Bar et « Autre » (aucune famille, case « Prend tout
ce qu'aucune autre imprimante ne prend ») ; la notification du menu « Poser la
carte Le Messager » dit quelles familles cocher sur chacune. Quand les écrans
de cuisine servent, les imprimantes sont facultatives : avec les deux, un
plat sort sur l'écran ET sur papier. Sur Odoo Community (pas d'écran de
cuisine), aucun écran n'est créé et la notification le dit : les imprimantes
restent la solution.

Mise à niveau depuis 18.0.1.0.1 (salle de 12 tables)
----------------------------------------------------

La salle passe au plan réel (63 tables en 7 blocs), une fois : les tables 1
à 12 restées telles que le module les avait posées prennent la place, la
taille, la forme et les places du plan (même si une addition y est ouverte :
l'addition reste sur la table) ; tous les autres numéros du plan sont créés
s'ils n'existent nulle part dans la caisse ; une table que vous avez
déplacée, redimensionnée, renumérotée, archivée ou supprimée n'est ni
modifiée ni recréée (la notification la nomme) ; jamais deux tables du même
numéro. Si vous avez ajouté une salle à la caisse, les tables vont dans la
salle qui porte les tables du module, pas dans la vôtre. Les noms des blocs
sont posés en image de fond, sauf si la salle en a déjà une. Fermer les
caisses avant de mettre à niveau, puis recharger la caisse sur chaque
tablette.

Les points à confirmer par le client sont écrits dans les notes internes des
produits concernés (« À confirmer par le client : … »).

La carte appartient au client
-----------------------------

La carte est posée UNE FOIS. Ensuite elle est au client, qui la corrige à la
main ou par un import Excel (colonne « id » = identifiant externe
__aite_resto_messager__.produit_<clé>). Une mise à niveau du module (et le menu
Point de Vente → Configuration → « Poser la carte Le Messager ») :

* ne modifie AUCUN produit existant (nom, prix, coût, familles, catégorie,
  note, taxes, suivi en stock, choix, présence en caisse, archivage) ;
* ne renomme, ne re-range ni ne repasse en coût moyen aucune famille ni
  catégorie existante ; ne recoche pas un réglage décoché ;
* ne pose que ce qui manque ET que la base n'a jamais reçu (un produit ajouté
  à la carte par une version suivante du module) : ce que le client a archivé,
  sorti de la caisse ou supprimé ne revient pas (registre : paramètre système
  aite_resto_messager.elements_poses) ; de même pour les tables de la salle
  et les écrans de cuisine, une fois reçus ;
* le menu n'agit que dans les sociétés de l'utilisateur.

Un produit qui existait déjà sous le même nom (créé à la main avant la pose)
est gardé tel quel ; le bilan dit s'il a un autre prix que la carte.

Désinstaller le module ne retire pas la carte.

Ne jamais installer ce module avec l'ancien module de démonstration
« AITE — Carte du restaurant Le Messager (démonstration) »
(aite_resto_carte_messager) : l'installation est refusée avant tout
chargement, dans les deux sens et aussi quand les deux sont demandés
ensemble (manifeste ``excludes`` et message en français).
""",
    'version': '18.0.1.0.3',
    'category': 'Sales/Point of Sale',
    'author': "AITE Consulting",
    'website': "https://aiteconsulting.com",
    'license': 'LGPL-3',
    # Ce seul module installe le restaurant et les quatre tableaux de bord.
    # Jamais aite_exec_dashboard ni aite_demo_data : ils tirent l'hôtel.
    'depends': ['aite_house_restaurant', 'aite_direction_dashboard'],
    'data': [
        'data/carte_data.xml',
        'views/carte_views.xml',
    ],
    # Jamais avec l'ancienne carte de démonstration : Odoo refuse les deux
    # ensemble, dans les deux sens, avant tout chargement.
    'excludes': ['aite_resto_carte_messager'],
    'pre_init_hook': 'garde_fou_avant_installation',
    'installable': True,
    'application': True,
}
