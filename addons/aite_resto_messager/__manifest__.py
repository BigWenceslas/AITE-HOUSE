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
  changé, et jamais deux sociétés du même nom), sauf le fichier de la
  livraison : avec le zip de production du client seulement, son nom, son
  NIU et son registre du commerce, posés une fois (voir « La société du
  client sur le ticket — 18.0.1.0.8 ») ;
* la caisse « Restaurant » au service à table contrôlé, avec DEUX salles
  (un onglet par salle sur la caisse) :

  - la salle « Salle » : 57 tables en 6 blocs, placées comme sur le dessin
    du client du 16/12/2026 (l'entrée du public en haut, le comptoir en bas),
    numérotées sans 13 (demande du client du 18/12/2026 : après 12, c'est
    14) : Comptoir 1 à 4, Hall 1 5 à 12 et 14 à 18 (la 18 en haut), Bridge
    19 à 22 (19 20 / 22 21), Hall 2 23 à 35 (la 35 en haut), et les VIP de
    la disposition finale du client (deux dessins du 19/12/2026) : VIP 2
    100 à 111 (111 110 109 108 / 107 106 105 104 / 103 102 101 100), VIP 1
    200 à 210 (210 209 208 207 / 206 205 204, à gauche, au centre, à
    droite / 203 202 201 200, un espace plus grand avant la rangée du bas) ;
    dans chaque hall, un espace après chaque groupe de 6 tables en partant
    du bas (entre 10 et 11 et entre 17 et 18, entre 28 et 29 et entre 34 et
    35) ; aucune table 13 ; les noms des blocs sont écrits sur l'image de
    fond de la salle (data/fond_salle.png, jamais posée à la place d'une
    image du client) ;
  - la salle « À emporter » (demande du client du 18/12/2026 : une deuxième
    salle d'au moins 30 tables pour les emporter, puis 40) : 40 tables, 300
    à 339, d'une place, en 5 rangées de 8 (300 à 307 en haut, 332 à 339 en
    bas), plus grandes que les tables de la salle, sans image de fond ; la
    caisse n'y demande pas le nombre de personnes (demande du client du
    19/12/2026 ; voir « Pas de nombre de personnes pour les tables à
    emporter — 18.0.1.0.7 ») ; la salle « Salle », si.

  Toutes les tables d'une salle sont visibles sans défilement sur une
  tablette, en paysage comme en portrait (la caisse met le plan de chaque
  salle à l'échelle de l'écran : aite_pos_restaurant 18.0.1.0.20 ; sur un
  téléphone, la liste des tables de la salle choisie) ; chaque salle a
  aussi un dessin portrait, montré quand la tablette est tenue en hauteur
  (voir « Dessin portrait de la salle — 18.0.1.0.6 ») ; places par table, à
  corriger : Hall 4, VIP 2, Bridge 2, Comptoir 1, À emporter 1. Le plan se
  retouche dans Point de Vente → Configuration → Plans de salle. La caisse
  n'est créée qu'à la première pose : une mise à niveau ne crée jamais de
  caisse ;
* sur cette caisse, les cinq modes de paiement du client (sa réponse du
  18/12/2026 à la question Q56, et « Emporté », sa demande du 19/12/2026),
  dans cet ordre à l'écran de paiement : **Orange Money, Mobile Money,
  Banque, Espèces, Emporté** (puis l'ardoise, réservée au manager), tous
  saisis à la main, sans liaison avec l'opérateur ni terminal (« Emporté » :
  l'argent des ventes à emporter, compté à part, sur un journal de banque
  « Emporté » ; voir « Le mode de paiement « Emporté » — 18.0.1.0.8 ») :
  « Espèces » (journal d'espèces) et « Mobile Money » (journal de
  banque « Mobile Money ») sont ceux de la caisse ; « Orange Money » est sur
  un journal de banque « Orange Money » (créé s'il manque) et « Banque » sur
  le journal de banque de la société créé avec le plan comptable (les
  paiements s'y rapprochent des relevés du compte bancaire ; à défaut, un
  journal de banque « Banque ») ;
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

Le menu d'ouverture — 18.0.1.0.10
---------------------------------

Le client, le 20/12/2026, avec son menu d'ouverture (menu_ouverture_sadi.pdf,
4 pages) : « les produits qu'il n'y a pas, tu les ajoutes dans les bonnes
catégories ; ce qu'il y a déjà mais dont le prix est différent, tu le
modifies ». Relu ligne par ligne contre data/carte_finale.json : toutes les
lignes du menu (139 produits de la carte, lignes groupées comprises : bières,
jus 1 L, sodas 33 cl, eaux, glaces, desserts à 3 000 F…) sont déjà dans la
carte, dans leur famille, au prix du menu : aucun prix de la carte du module
changé, aucun produit ajouté. « Maison castel blanc 200000 » est lu 20 000 F (faute de frappe : le
rouge est à 20 000 F ; la carte avait déjà 20 000 F). Les 60 produits de la
carte absents de ce menu sont gardés (rien n'est supprimé) : à confirmer par
le client. Le test pur TestMenuOuverture garde le menu ligne par ligne.

Les prix de la base du restaurant, UNE fois, à la mise à niveau vers
18.0.1.0.10 : chacun des 139 produits du menu (« menu_ouverture » dans la
carte) dont le prix diffère du menu (changé à la main en caisse ou sur la
fiche) reprend le prix du menu ; le bilan les liste, « Prix mis au prix du
menu, N produits : nom (ancien → nouveau) ». Les produits absents du menu
gardent leur prix. Registre « reglage:prix_menu_ouverture:<société> » : la
fois suivante, la règle ci-dessous.

Toutes les familles visibles sur la tablette (« Plat chaud » caché,
20/12/2026) : aite_pos_restaurant 18.0.1.0.25.

Le rapport avant fermeture — 18.0.1.0.11
----------------------------------------

Demande du client du 20/12/2026 (« Je veux le rapport complet avant
fermeture […] car il y a eu beaucoup de manquants ») et sa décision du même
jour (« Tracer aussi l'annulation des additions jamais envoyées ») : tout est
dans aite_pos_restaurant 18.0.1.0.26 (rapport avant fermeture en caisse et
dans la gestion, additions annulées sans envoi au journal des annulations),
à livrer avec cette version. Ici, seulement : le mode « Emporté » est coché
« À compter à part à la fermeture » (le rapport le range à part des
espèces, « argent à compter à part ») — à la pose du mode, et une fois à la
mise à niveau vers 18.0.1.0.11 pour un Emporté déjà posé par le module
(migrations/18.0.1.0.11 ; décoché ensuite par le client, il le reste).
Mise à niveau : aite_pos_restaurant → Mettre à niveau (ce module suit).
Contrôle indépendant du 20/12/2026, corrigé dans aite_pos_restaurant
18.0.1.0.26 avant toute livraison : une table saisie sans « J'envoie »
(table 18, 2 Burger poulet, 7 000 F) puis « Annuler la table » dans la même
visite arrivait vide au serveur et ne laissait aucune trace ; la caisse
enregistre maintenant l'addition avant de l'annuler, et la ligne « Annulée
sans envoi » est écrite (aussi par la corbeille de « Commandes »). Sans
réseau, la table n'est pas annulée et un message le dit.

Ensuite (models/plan_prix.py) : un produit déjà
posé prend le prix du menu SEULEMENT si son prix est encore l'un des anciens
prix posés par le module (« prix_precedents » du produit dans la carte) ; un
prix changé par le restaurant est gardé. Le bilan dit les prix mis au menu
(ancien → nouveau) et, à chaque pose, les prix gardés (prix de la base ; prix
du menu). Un produit nouveau de la carte est créé une fois, dans sa famille ;
les ventes passées gardent leur prix (écrit sur chaque ligne de vente).

Les VIP de la disposition finale — 18.0.1.0.9
---------------------------------------------

Deux dessins à la main du client du 19/12/2026 (« la disposition finale
des tables », le haut de la feuille en haut du plan) : VIP 1 de 11 tables
(210 209 208 207 en haut ; 206 205 204 au milieu, à gauche, au centre et à
droite ; un espace plus grand ; 203 202 201 200 en bas), VIP 2 de 12 tables
en trois rangées de 4 (111 110 109 108 / 107 106 105 104 / 103 102 101
100). Seule la table 211 reste archivée. La salle « Salle » passe de 47 à
57 tables ; les halls, le Bridge, le Comptoir et la salle « À emporter » ne
bougent pas ; le VIP 1 monte de 20 points dans la place libre en haut au
centre, et son nom avec lui (image paysage des noms refaite). Une fois,
sur la caisse du module (base de 18.0.1.0.6, 18.0.1.0.7 ou 18.0.1.0.8 —
le cas du client, restaurant ouvert) :

* chaque table des VIP restée à sa place de 18.0.1.0.6 (active, dans la
  salle du module, seule table active à porter son numéro, à 10 pixels
  près) prend sa nouvelle place et sa nouvelle taille : c'est la même
  table, ses additions (même ouvertes) et ses ventes restent dessus (ses
  places assises et sa forme ne sont pas touchées) ;
* les tables 107 à 111 et 206 à 210 reviennent : la table ARCHIVÉE de ce
  numéro (archivée en 18.0.1.0.6) est réactivée et mise à sa place — même
  table, ses ventes passées avec, jamais une seconde table du même numéro ;
  sur une base installée en 18.0.1.0.6 ou après (aucune table de ce
  numéro), elle est créée ; la 211 reste archivée ;
* en même temps, l'image des noms des blocs (paysage) est remplacée par la
  nouvelle (« VIP 1 » au-dessus de sa nouvelle rangée du haut) si c'est
  encore exactement celle livrée de 18.0.1.0.5 à 18.0.1.0.8 ; une image
  mise par vous n'est jamais touchée ;
* aucune table n'est archivée ; tout est fait d'un coup, ou rien : tant que
  la caisse est ouverte (une tablette qui n'a pas rechargé la caisse
  montrerait encore l'ancien plan), aucune table ne bouge, n'est réactivée
  ni créée ; la notification dit de fermer la caisse puis de relancer
  « Poser la carte Le Messager » (ou la mise à jour du module) ; la pose
  suivante fait tout, les additions restent sur leurs tables ;
* une table que vous avez déplacée, redimensionnée ou ajoutée (une table
  107 créée par vous, par exemple) n'est jamais touchée, et l'archivée de
  ce numéro n'est alors pas réactivée ; deux tables actives du même numéro
  ne sont pas touchées ; une autre table du plan que vous avez archivée ne
  revient pas (la notification les nomme) ; une table à déplacer réunie à
  une autre sans addition ouverte en est séparée, comme la caisse le fait à
  l'encaissement.

Le dessin portrait de la salle « Salle » est refait (VIP de 74 × 64 points,
13,3 × 11,5 mm, sur 4 colonnes ; la 205 au centre de sa rangée ; un espace
bien visible avant la rangée du bas du VIP 1) et posé avec le nouveau plan,
avec sa nouvelle image des noms (data/fond_salle_portrait.png) ; celui de
18.0.1.0.6 à 18.0.1.0.8 est remplacé. Une base de 18.0.1.0.5 (plan de 58
tables) passe directement à ce plan (voir « Nouveau plan de la salle
« Salle » et 40 tables à emporter — 18.0.1.0.6 » : seule la 211 y est
désormais retirée ; le VIP 2 y est déjà à sa place). Une fois posé (registre
salle_plan_0109:<caisse>), le plan est à vous. Après la mise à niveau :
recharger la caisse sur chaque tablette.

Garder l'employé identifié 5 minutes — 18.0.1.0.9
-------------------------------------------------

Demande du 19/12/2026 au soir : « pour le code des serveurs et caissières,
on doit pouvoir configurer le délai d'inactivité, car en pratique entrer le
code à chaque fois est un peu lourd ». Le réglage vient
d'aite_pos_restaurant 18.0.1.0.24 (Point de Vente → Configuration →
Paramètres, « Garder l'employé identifié (minutes sans activité) », 0
d'office). La pose le met à 5 minutes sur la caisse du module, UNE fois
(registre reglage:delai_identification:<caisse>), à l'installation et à la
mise à niveau d'une base déjà installée ; même caisse ouverte (chaque
tablette le lit à son prochain chargement). Une valeur déjà réglée par le
client est gardée ; changé ensuite (0 compris), il n'est plus jamais
réécrit. Après un code juste, l'employé reste identifié sur sa tablette :
son nom et le cadenas « Verrouiller » sont sur le plan, il touche ses
tables sans retaper son code ; après 5 minutes sans toucher l'écran, la
tablette revient au plan verrouillé. Le risque, dit par la notification :
pendant ce temps, un autre employé qui touche la tablette commande sous le
nom affiché (d'où le cadenas). Les gestes d'un responsable (annuler ce qui
est parti, espèces, ardoise, remboursement, fermeture) redemandent toujours
le code, y compris après une prise de main par le nom sur le plan.

Une couleur par envoi sur le plan — 18.0.1.0.9
----------------------------------------------

Demande du 19/12/2026, après l'ouverture : « Il faut aussi séparer les
couleurs. Quand je clique sur J'envoie, la couleur change à chaque fois,
pour qu'on sache qu'il y a une nouvelle commande » (sur le plan des tables,
une couleur par envoi). Le réglage vient d'aite_pos_restaurant 18.0.1.0.24
(Point de Vente → Configuration → Paramètres, « Une couleur par envoi »,
décoché d'office). La pose le coche sur la caisse du module, UNE fois
(registre reglage:couleur_par_envoi:<caisse>), à l'installation et à la
mise à niveau d'une base déjà installée ; même caisse ouverte (chaque
tablette le lit à son prochain chargement). Décoché ensuite par le client,
il n'est plus jamais recoché. Sur le plan : 1er envoi bleu, 2e rose, 3e
jaune, 4e vert, 5e vermillon, 6e bleu ciel, puis la suite reprend au bleu ;
ouverte sans envoi : blanche en tirets ; libre ou payée : grise. Le vert et
l'orange d'avant ne servent plus : le délai de la caisse (60 minutes) se voit
à un cadre noir dans la table et à la durée en blanc sur noir.

Pas de nombre de personnes pour les tables à emporter — 18.0.1.0.7
------------------------------------------------------------------

Le client, le 19/12/2026 : « Les tables à emporter doivent-elles demander le
nombre de personnes ? Non c'est pas nécessaire. » (et « Banque » reste un
seul bouton pour la carte et le virement : c'est déjà le cas, rien ne
change). aite_pos_restaurant 18.0.1.0.22 ajoute à chaque salle la case
« Demander le nombre de personnes », cochée d'office. Une fois, sur la
salle « À emporter » du module (à l'installation, et à la mise à niveau
d'une base 18.0.1.0.6 ou plus ancienne : clé
reglage:personnes_emporter:<caisse> du registre), la pose la décoche :

* tables 300 à 339 : quand on en touche une libre, la caisse demande le code
  de l'employé, puis ouvre l'écran de commande, sans demander le nombre de
  personnes ; de même depuis l'écran de commande (sélecteur « Table », numéro
  300 à 339 tapé) et pour une part d'addition portée sur une de ces tables ;
  une addition ouverte sur ces tables compte 1 personne (la place de la
  table), sans bouton du nombre de personnes, et le ticket n'imprime pas
  « Invités » : dans « Personnes et tables » et le rapport de fermeture, une
  table à emporter compte pour une table et une personne (pas comme une
  vente sans table, qui n'a pas de table) ;
* la salle « Salle » demande toujours le nombre de personnes ;
* une addition déjà ouverte, ou venue de la salle « Salle » par « Déplacer
  ou réunir », garde son nombre de personnes ; le bouton du nombre de
  personnes est alors là pour la ramener à 1.

La case se change dans Point de Vente → Configuration → Plans de salle →
« À emporter ». Recochée par vous, elle le reste : une mise à niveau ne la
décoche plus, et la notification dit, une fois, que votre choix est gardé
(clé reglage:personnes_emporter_client:<caisse> ; les mises à niveau
suivantes n'en reparlent plus). Si la salle
« À emporter » du module n'existe pas (vous avez gardé votre propre salle de
ce nom, ou supprimé la sienne), rien n'est changé. Le réglage ne dépend pas
de la caisse fermée : une mise à niveau faite pendant le service le pose, et
les tablettes le voient au prochain chargement de la caisse. Mise à niveau :
« -u aite_pos_restaurant » (qui met aussi ce module à niveau) ; lancée par
« -u aite_resto_messager » seul alors qu'aite_pos_restaurant n'est pas à
jour, la pose ne fait rien et la notification demande « -u
aite_pos_restaurant ». Rejouée, elle ne réécrit rien.

Le bilan de la mise à niveau dans le menu — 18.0.1.0.7
------------------------------------------------------

Jusqu'ici, le bilan d'une installation ou d'une mise à niveau n'allait qu'au
journal du serveur : « Mettre à niveau » n'affiche rien, et le menu « Poser
la carte Le Messager » ne disait que ce qu'il venait de faire lui-même (le
plus souvent : rien de nouveau). Le module garde maintenant le bilan de la
dernière installation ou mise à niveau dans la base, avec sa date et la
version du module (paramètre système aite_resto_messager.dernier_bilan,
remplacé à chaque mise à niveau). Le menu Point de Vente → Configuration →
« Poser la carte Le Messager » montre d'abord ce bilan, puis ce qu'il vient
de faire :

  Dernière mise à niveau (version 18.0.1.0.7), le 19/12/2026 à 10:15 :
  Restaurant Le Messager : Carte posée : … (le bilan de la mise à niveau)

  Ce que ce menu vient de faire :
  Restaurant Le Messager : Carte posée : … (rien de nouveau, le plus
  souvent)

L'heure est celle de l'utilisateur (son fuseau horaire ; sans fuseau, l'heure
UTC, et le texte le dit). Seules les sociétés de l'utilisateur sont
montrées. Sur une base neuve, la ligne « pas encore de plan comptable » est
remplacée par ce qui a été posé au chargement du plan comptable ; les
écrans de cuisine créés en fin de chargement (Odoo Enterprise) y sont
ajoutés. Le bilan d'une mise à niveau lancée par « -u aite_resto_messager »
seul, alors qu'aite_pos_restaurant n'est pas à jour, est gardé aussi : le
menu dit alors de lancer « -u aite_pos_restaurant ». Sans bilan gardé (le
code de cette version mis en place sans mise à niveau), le menu le dit, et
renvoie au journal du serveur. La fenêtre du bilan va à la ligne entre les
sociétés et entre les deux bilans, s'élargit (640 points au plus) et défile
quand le bilan est plus haut que l'écran ; elle reste ouverte jusqu'à ce
qu'on la ferme.

Le mode de paiement « Emporté » — 18.0.1.0.8
--------------------------------------------

Demande du client du 19/12/2026 : un mode de paiement « Emporté » pour
l'argent des ventes à emporter, reçu comme les autres mais compté à part
(ces ventes se voient séparées à la fermeture de caisse et dans les
rapports), visible par tous, placé juste après Espèces. Une fois, sur la
caisse du module, caisse fermée :

* le mode « Emporté » est ajouté, saisi à la main, sans terminal, visible
  par la caissière comme par le manager (il n'est pas réservé au manager
  comme l'ardoise) ; l'écran de paiement montre, dans cet ordre : Orange
  Money, Mobile Money, Banque, Espèces, Emporté, puis Ardoise client
  (manager). Seul « Emporté » prend sa place, juste après Espèces ; l'ordre
  des autres modes ne change pas (si vous avez mis Espèces en tête, Emporté
  vient en deuxième) ;
* il est sur un journal de BANQUE « Emporté », à lui (repris s'il existe et
  qu'aucun autre mode de la caisse ne l'a ; créé sinon, jamais du nom d'un
  de vos journaux : « Emporté (2) »). Pourquoi pas un second mode
  d'espèces : Odoo 18 accepte un second mode d'espèces sur une caisse, avec
  son propre journal de caisse, mais ne compte à la fermeture que le
  premier (« Espèces ») : le second n'y aurait ni champ de comptage ni
  écart (vérifié sur les deux versions d'Odoo 18 essayées). Un mode de
  banque, lui, a au contrôle de fermeture sa ligne (le total des ventes
  Emporté), sa case de comptage, préremplie (« Emporté Nombre », ou
  « Emporté Comptage » selon la version d'Odoo : tapez-y le montant compté
  de l'argent d'Emporté), et son écart. Conséquence : l'argent d'Emporté
  n'entre pas dans le comptage des espèces ; gardez-le à part et
  comptez-le à part ;
* la monnaie se rend en espèces : Odoo sort la monnaie du tiroir des
  Espèces. Sur Emporté, tapez le montant restant dû, pas le billet donné ;
  la caisse refuse maintenant « Valider » quand la monnaie à rendre dépasse
  les espèces payées (aite_pos_restaurant 18.0.1.0.23) ;
* les ventes payées en Emporté sont dans les rapports de session et
  l'analyse des ventes sous leur nom, à part des espèces ; en comptabilité,
  sur le journal « Emporté » : les paiements y restent « en cours » jusqu'à
  ce que le comptable les transfère en caisse ou les rapproche à la main
  (c'est de l'argent liquide, aucun relevé bancaire ne les rapprochera) ;
* un mode « Emporté » que vous avez créé vous-même (« Emporté », « À
  emporter », « Take away »…, comme le disait la fiche de réglages du
  19/12/2026) est repris : déjà sur la caisse, il est gardé tel quel, sans
  second mode ni second journal, et rangé une fois juste après Espèces s'il
  n'y est pas (Odoo le met en tête quand on l'ajoute à la main) ; sur un
  journal d'espèces, il est gardé aussi, et la notification dit qu'Odoo ne
  le compte pas à la fermeture ; hors de la caisse, il est repris s'il peut
  servir (sinon il reste tel quel, un mode est créé à côté et la
  notification le dit).

Caisse ouverte pendant la mise à niveau : rien n'est ajouté (Odoo refuse de
changer les modes d'une caisse ouverte) ; la notification le dit : fermez
la caisse, puis relancez « Poser la carte Le Messager » (Point de Vente →
Configuration) ou la mise à niveau. Ensuite le mode est à vous : retiré de
la caisse, il n'est pas remis (la notification le dit) ; déplacé ou
renommé, il est laissé tel quel (registre mode_emporte:<caisse>). Après la
mise à niveau : recharger la caisse sur chaque tablette. Écran de paiement :
de 720 à 991 points de large (la tablette couchée, 960 × 600), les cinq
boutons tiennent sur une rangée (six avec l'ardoise pour le manager) ;
tenue droite (600 × 960), deux colonnes, Emporté seul sur la troisième
rangée pour la caissière, à côté de l'ardoise pour le manager ; à partir
de 992 points (un écran d'ordinateur, 1280 × 800), les modes sont sur deux
colonnes à gauche, moins hauts, et « Valider » reste à l'écran.

La société du client sur le ticket — 18.0.1.0.8
-----------------------------------------------

Le zip de PRODUCTION du client contient un fichier
data/societe_client.json (nom « Restaurant Le Messager », NIU, registre du
commerce, e-mail vide). Ce fichier n'est pas dans le dépôt git du module ni
dans le zip avec données de test : sans lui, rien ne change. Avec lui, une
fois (à l'installation ou à la mise à niveau), sur la société de la caisse,
quand la base n'a qu'une société (sinon rien n'est posé : on ne sait pas
laquelle est le restaurant, la notification le dit) :

* le nom est posé ; l'e-mail est vidé (rien n'est imprimé) ;
* le NIU (champ « N° TVA » d'Odoo, ``vat`` : au Cameroun, le numéro
  d'identifiant unique) et le registre du commerce (champ « ID de la
  société », ``company_registry``) sont posés s'ils sont vides. Un numéro
  déjà écrit par vous est gardé (la notification le dit s'il diffère). Pas
  quand l'en-tête du ticket de la caisse les dit déjà : la fiche de
  réglages du 19/12/2026 vous a fait écrire « NIU : … » et « RC : … » dans
  l'en-tête personnalisé de la caisse et laisser « N° TVA » vide ; ils ne
  sont alors pas écrits dans la société, et le ticket ne les imprime
  qu'une fois. L'en-tête de la caisse et le logo ne sont jamais touchés ;
* Odoo n'a pas de contrôle de ce numéro pour le Cameroun : il est posé tel
  quel. Si un contrôle d'Odoo le refuse (base_vat, pour une société d'un
  autre pays), le nom et le RC sont posés quand même, et le NIU sans ce
  contrôle ; la notification le dit ;
* la notification dit ce qui a été posé ; ensuite ces champs sont à vous :
  changés dans Paramètres → Sociétés, une mise à niveau ne les réécrit
  jamais (registre societe_client:<société>) ;
* le ticket de caisse imprime sous le nom « NIU : … » et « RC : … », et
  plus le logo d'exemple « Your logo » d'Odoo (aite_pos_restaurant
  18.0.1.0.23 ; un vrai logo, ou l'image blanche de la fiche de réglages,
  s'imprime comme avant). Recharger la caisse sur chaque tablette.

Un fichier illisible n'est pas posé (la notification le dit, la pose
suivante réessaie) ; un fichier enregistré avec une marque d'ordre (BOM) se
lit.

Mise à niveau en 18.0.1.0.8 : « -u aite_pos_restaurant », depuis une base
installée avec les zips 18.0.1.0.2 à 18.0.1.0.7 ; la notification du
menu « Poser la carte Le Messager » dit ce qui a été fait.

Mise à niveau depuis 18.0.1.0.3, 18.0.1.0.4 ou 18.0.1.0.5 — 18.0.1.0.6
----------------------------------------------------------------------

Le client a répondu à la question Q56 le 18/12/2026, une ligne par mode :
« Orange money / Mobile money / Banque / Espèce / Voici les différents mode
de paiement ». Une fois, sur la caisse du module :

* « Espèces » et « Mobile Money » sont gardés tels quels : mêmes modes, mêmes
  journaux ; les ventes passées et leurs écritures ne changent pas ;
* « Orange Money » et « Banque » sont ajoutés, saisis à la main comme le
  Mobile Money. Un mode que vous avez déjà créé sous l'un de ces noms
  (« Orange money », « OM », « MoMo », « Bank »…, ou un nom qui commence par
  l'un d'eux : « Orange Money Douala », « Banque Atlantique » ; la casse, les
  accents et les tirets ne comptent pas) est repris tel quel, jamais
  renommé ; sinon le mode est créé : « Orange Money » sur le journal de
  banque « Orange Money » (repris s'il existe, créé s'il manque), « Banque »
  sur le journal de banque de la société créé avec le plan comptable
  (« Bank » / « Banque » ; jamais le journal d'un autre mode de la caisse
  ni un journal d'une autre devise ; s'il n'existe plus, un journal de
  banque « Banque », repris ou créé). Aucun journal existant n'est
  modifié, et un journal créé ne porte jamais le nom d'un de vos journaux
  (il devient alors « Orange Money (2) ») ;
* un mode à vous de ce nom qui ne peut pas servir tel quel (mode d'espèces,
  relié à un terminal ou à un QR code, journal archivé, dans une autre
  devise ou déjà celui d'un autre mode de la caisse) n'est pas repris : il
  reste tel quel, hors de la caisse, et la caisse reçoit un second mode de
  ce nom, saisi à la main ; la notification le nomme et dit pourquoi. Un
  mode à vous que le module ne reconnaît pas (« Carte bancaire »,
  « Virement ») reste sur la caisse, après les quatre ; la notification le
  nomme, et dit s'il est sur le même journal que Banque ;
* « Ardoise client » est ajoutée à la caisse si elle ne l'a pas encore ;
* les boutons de l'écran de paiement sont rangés dans l'ordre du client :
  Orange Money, Mobile Money, Banque, Espèces, puis les autres modes de la
  caisse (l'ardoise, un mode à vous) dans leur ordre ; seul le rang des
  modes change. Le rang est porté par le mode : une autre caisse qui a
  l'un de ces modes voit aussi ses boutons dans cet ordre (la notification
  la nomme). Rien n'est retiré de la caisse ;
* sur une tablette (720 points de large ou plus), les boutons des modes
  sont sur une seule rangée : quatre pour la caissière, cinq avec
  l'ardoise pour le manager ; à 960 × 430 (la tablette avec les barres
  d'Android), les boutons sont moins hauts. « Restant / Monnaie » reste
  ainsi visible sous les boutons (en plein écran, 960 × 600, la ligne de
  paiement aussi).

Une caisse ouverte pendant la mise à niveau n'est pas touchée : Odoo refuse
de changer les modes de paiement d'une caisse dont la session est ouverte.
La mise à niveau se termine normalement et la notification le dit : fermez
la caisse (« Fermer la caisse », contrôle de fermeture), puis relancez
« Poser la carte Le Messager » (Point de Vente → Configuration) ou la mise à
niveau (« -u aite_pos_restaurant », voir « Mise à niveau vers 18.0.1.0.6 »
ci-dessous) : les modes sont ajoutés alors. Ensuite, les modes sont à vous : un
mode que vous retirez de la caisse n'est pas remis (la notification le dit ;
un mode seulement renommé n'est pas « retiré »), un ordre que vous changez
est gardé ; Espèces ou Mobile Money déjà retirés avant la mise à niveau ne
sont pas remis. Après la mise à niveau : recharger la caisse sur chaque
tablette. Au contrôle de fermeture, les quatre modes sont listés : comptez
les espèces, et contrôlez Orange Money, Mobile Money et Banque d'après les
relevés de l'opérateur et de la banque. Odoo rend la monnaie en espèces même
quand le montant tapé dépasse l'addition sur Orange Money, Mobile Money ou
Banque : sur ces trois modes, tapez le montant exact reçu.

Dessin portrait de la salle — 18.0.1.0.6
----------------------------------------

Les serveurs tiennent la tablette en portrait : en paysage, la salle
« Salle » n'occupait que le haut de l'écran (436 points vides dessous sur
600 × 960), tables de Hall de 4,3 mm de haut. À chaque pose (installation,
mise à niveau, menu « Poser la carte ») :

* la salle « Salle » reçoit un dessin portrait de 600 × 800 : HALL 1 à
  gauche, HALL 2 à droite, l'entrée du public en haut, VIP 1, BRIDGE,
  VIP 2 et COMPTOIR au milieu, mêmes numéros dans le même ordre ; tables
  de Hall de 120 × 52 points (21,5 × 9,3 mm sur la tablette tenue en
  portrait, plein écran ; numéro, durée et pastilles sur une ligne, dans
  la table, comme en paysage), 6 points entre deux tables et 20 entre deux
  groupes de 6 ; tables du Bridge de 101 × 64 (18,1 × 11,5 mm), des VIP et
  du Comptoir de 74 × 64 (13,3 × 11,5 mm ; 18.0.1.0.9 : jusque-là 101 × 67
  aux VIP, 67 de haut partout ; neuf rangées au milieu depuis que le VIP 1
  en a trois) ; le dessin portrait est déduit
  du dessin paysage, bloc par bloc (rangées, colonnes et espaces entre
  groupes gardés) ;
* la salle « À emporter » reçoit un dessin portrait de 5 colonnes × 8
  rangées : tables de 106 × 85 points (19,0 × 15,3 mm) ;
* les noms des blocs sont écrits dans une image portrait
  (data/fond_salle_portrait.png, lettres de 16 pixels), posée seulement si
  la salle n'a pas d'image portrait et que son image paysage est celle du
  module (sinon le bilan le dit) ; COMPTOIR, plus large que la table 4, est
  écrit 14 points plus haut que les autres noms, au-dessus de la pastille
  rouge de cette table (qui en cachait le « O »).

La pose du dessin portrait ne déplace ni ne redimensionne aucune table :
seule sa place portrait est écrite, si elle est à sa place du plan du module (à 10
pixels près) et qu'elle n'en a pas, que la sienne ne vaut plus rien ou
qu'elle vient d'un dessin portrait livré avant ; une place portrait mise à
la main n'est jamais touchée. Une table ajoutée, déplacée ou
redimensionnée par vous ne reçoit pas de place portrait : le bilan la
nomme, dit que sa salle reste en paysage sur une tablette tenue en
portrait, et comment y remédier (la remettre à sa place, l'archiver, ou
lui donner une place portrait sur sa fiche, en mode développeur) ; les
tables qui attendent leur nouveau numéro ou leur passage dans la salle
« À emporter » sont nommées à part. Le cadre et l'image portrait sont
posés une fois par salle (registre salle_portrait:<salle>) et remplacés
quand ce sont ceux d'un dessin livré avant ; retirés ou changés par vous,
ils ne reviennent pas. Lancée par « -u aite_resto_messager » seul, alors
qu'aite_pos_restaurant n'est pas à jour, la pose ne fait rien et le bilan
demande « -u aite_pos_restaurant ».

Mise à niveau vers 18.0.1.0.6 : par « -u aite_pos_restaurant » (qui met
aussi ce module à niveau), et non par « -u aite_resto_messager » seul ;
rejouée, elle ne réécrit rien. Caisse fermée (et aucune table à retirer
servie), la même mise à niveau pose le nouveau plan de la salle « Salle »,
les 40 tables à emporter, le dessin portrait et les modes de paiement, et
la notification se termine par une seule consigne : recharger la caisse sur
chaque tablette pour voir le nouveau plan et les nouveaux boutons. Caisse
ouverte, seules la salle « À emporter » (40 tables, rien n'y est retiré) et
son dessin portrait sont posés : le nouveau plan de la salle « Salle », son
dessin portrait et les modes attendent la pose suivante, une fois la caisse
fermée (voir « Nouveau plan de la salle « Salle » et 40 tables à emporter —
18.0.1.0.6 » et « Mise à niveau depuis 18.0.1.0.3, 18.0.1.0.4 ou 18.0.1.0.5
— 18.0.1.0.6 »). Après la mise à niveau : recharger la caisse sur chaque
tablette.

Nouveau plan de la salle « Salle » et 40 tables à emporter — 18.0.1.0.6
-----------------------------------------------------------------------

Demandes du client du 18/12/2026 : VIP 1 de 6 tables (205 204 / 203 202 /
201 200, une colonne à gauche, une à droite, le milieu libre), VIP 2 de 7
tables (106 105 / 104 103 102 / 101 100), un espace bien visible après
chaque groupe de 6 tables dans les halls (en partant du bas), et 40 tables
à emporter (300 à 339). La salle « Salle » passe de 58 à 47 tables : Hall 1
13, Hall 2 13, VIP 1 6, Bridge 4, VIP 2 7, Comptoir 4. Une fois, sur la
caisse du module :

* chaque table du plan restée à sa place du plan de 58 tables (active, dans
  la salle du module, seule table active à porter son numéro, à 10 pixels
  près) prend sa
  nouvelle place et sa nouvelle taille : c'est la même table, ses additions
  et ses ventes restent dessus (ses places assises et sa forme ne sont pas
  touchées) ; le Comptoir, le Bridge, les tables 100 et 200 ne bougent pas ;
* les tables 107 à 111 et 206 à 211 restées à leur place sont ARCHIVÉES,
  jamais supprimées : leurs ventes passées restent dans les rapports
  (depuis 18.0.1.0.9, la seule 211 : les autres prennent leur place des VIP
  de la disposition finale) ;
* tout est fait d'un coup, ou rien : tant que la caisse est ouverte (une
  tablette qui n'a pas rechargé la caisse montrerait encore une table
  archivée et pourrait y ouvrir une addition), ou qu'une table à retirer a
  une addition ouverte ou un groupe ouvert, sur elle ou sur une table
  réunie à elle, aucune table ne bouge ni n'est archivée ; la notification
  dit quoi faire (« fermez la commande de la table 107… et fermez la caisse,
  puis relancez « Poser la carte Le Messager » ») ; la pose suivante fait
  tout ;
* des tables réunies sur la caisse SANS addition ouverte (une réunion
  restée d'un service : la caisse ne sépare des tables qu'à l'encaissement)
  sont séparées par la pose, caisse fermée, comme la caisse le fait à
  l'encaissement, si l'une est à retirer ou à déplacer (la notification le
  dit) : sinon la table ne pourrait jamais être retirée, ou serait dessinée
  contre sa table mère au lieu de sa nouvelle place ;
* seules les tables actives comptent : une table archivée (« Supprimer »
  dans la caisse archive la table) n'est jamais touchée et n'empêche rien ;
  deux tables actives du même numéro ne sont pas touchées (la notification
  le dit : gardez-en une seule) ;
* la salle « À emporter » reçoit les tables 330 à 339 (créées sauf si le
  numéro est déjà porté par une table à vous), et ses tables 300 à 329
  restées à leur place de 18.0.1.0.5 prennent leur place des 5 rangées de 8 :
  mêmes tables, leurs additions avec. Rien n'y est retiré : c'est fait même
  caisse ouverte.

Une table que vous avez déplacée, redimensionnée, archivée ou rangée dans
une autre salle n'est jamais touchée (la notification la nomme) ; une table
107 à 111 ou 206 à 211 que vous avez déplacée n'est pas archivée (vous vous
en servez peut-être) : retirez-la vous-même si elle ne sert plus. Si la
renumérotation sans 13 attend un numéro (18.0.1.0.4), le nouveau plan
attend aussi, pour ne pas mêler les deux dessins. Une fois posé (registre
salle_plan_0106:<caisse>, salle_emporter_40:<caisse>), le plan est à vous :
plus rien n'est déplacé ni archivé. L'image paysage des noms des blocs
(data/fond_salle.png) ne changeait pas en 18.0.1.0.6 (depuis 18.0.1.0.9,
« VIP 1 » monte avec son bloc : voir plus haut).
L'image portrait est refaite. Le dessin portrait de la salle « Salle » est
posé avec le nouveau plan ; celui de la première version de 18.0.1.0.6 (non
livrée) est remplacé, avec son image.

Mise à niveau depuis 18.0.1.0.3 ou 18.0.1.0.4 — 18.0.1.0.5
----------------------------------------------------------

Le client veut une deuxième salle d'au moins 30 tables pour les emporter.
Une fois, sur la caisse du module :

* la salle « À emporter » est créée et ajoutée à la caisse, après la salle
  « Salle », et aux autres caisses qui partagent la salle « Salle » (jamais
  deux sur la caisse) ; si la caisse a déjà une salle active de ce nom qui
  est à vous et qui porte des tables actives, elle est gardée telle quelle
  et rien n'est posé (la notification le dit) ; une salle active de ce nom
  sans table active reçoit les tables ; une salle de ce nom archivée
  (« Supprimer » dans la caisse archive la salle) ou qui n'est pas sur la
  caisse n'est jamais reprise ni touchée (la notification la nomme) ;
* les tables 300 à 304 du bloc « À emporter » de la salle restées à leur
  place du plan livré (active, dans la salle du module, seule à porter son
  numéro, même place, même taille) passent dans la salle « À emporter », à
  leur nouvelle place : c'est la même table (seuls sa salle, sa place et sa
  taille changent ; ses places assises et sa forme ne sont pas touchées) :
  ses additions, ouvertes ou payées, restent dessus, un groupe ouvert
  (« 302B ») la suit ;
* les tables 305 à 329, et toute table 300 à 304 qui n'existe nulle part
  dans la caisse, sont créées dans la salle « À emporter » ;
* l'image des noms des blocs de la salle « Salle » est remplacée par la
  nouvelle, sans « À EMPORTER », seulement si c'est encore l'image livrée
  par le module (une image à vous n'est jamais remplacée).

Une table 300 à 304 que vous avez déplacée, redimensionnée, archivée ou
rangée dans une autre salle reste où elle est (la notification la nomme) ;
un numéro 300 à 329 déjà porté par une table à vous n'est pas créé (jamais
deux tables du même numéro). Une table 300 à 304 réunie à une autre table
sur la caisse (tables réunies d'Odoo) n'est pas déplacée seule : elle
attend que les tables soient séparées (la caisse le fait quand l'addition
est encaissée). La notification dit quoi faire ; une fois la table rangée,
séparée ou le numéro libéré, relancez « Poser la carte Le Messager »
(Point de Vente → Configuration) ou la mise à niveau : le numéro en attente
est posé alors. Si vous supprimez (ou archivez) la salle « À emporter »
posée par le module, elle n'est jamais recréée. La renumérotation sans 13
(ci-dessous, 18.0.1.0.4) se fait avant, dans la salle « Salle », et ne
touche aucune table 300 à 329.

Avant de mettre à niveau : encaisser les additions et fermer les caisses
(une caisse restée ouverte reçoit quand même la salle, et une addition
ouverte sur une table 300 à 304 reste sur sa table) ; après : recharger la
caisse sur chaque tablette, qui montre alors un onglet par salle.

Mise à niveau depuis 18.0.1.0.2 ou 18.0.1.0.3 (tables 1 à 34) — 18.0.1.0.4
--------------------------------------------------------------------------

Le client ne veut pas de table 13 : la salle passe aux numéros 1 à 35 sans 13,
sans rien déplacer. Chaque table 13 à 34 restée à sa place du plan livré
(active, dans la salle du module, seule à porter son numéro, même place, même
taille ; ses places assises et sa forme peuvent avoir été changées, elles ne
sont pas touchées) prend le numéro suivant : 34 devient 35, 33 devient 34…
13 devient 14, écrits du plus grand au plus petit pour ne jamais avoir deux
tables du même numéro. C'est la même table (seul son numéro change) : ses
additions, ouvertes ou payées, restent dessus. Aucune table n'est créée ni
supprimée, l'image des noms des blocs ne change pas.

Une table que vous avez déplacée, redimensionnée, archivée, rangée dans une
autre salle, ou dont le numéro est porté par deux tables, garde son numéro
(la notification la nomme ; renumérotez-la vous-même si besoin). Si le
numéro suivant d'une table est encore porté par une autre table, elle garde
le sien pour l'instant, et les tables de numéro plus petit aussi : rien
n'est créé en double. La notification dit alors quel numéro libérer ; une
fois libéré, relancez « Poser la carte Le Messager » (Point de Vente →
Configuration) ou la mise à niveau : les tables en attente sont renumérotées
à leur tour. Tant qu'il reste une table 13 ou une table en attente, la
notification ne dit pas « sans 13 ».

Les bons et tickets déjà imprimés et le journal des saisies et des
annulations gardent l'ancien numéro ; un groupe (« 20B ») ou une part
encore ouverts gardent leur nom jusqu'à l'encaissement (la notification dit
à quelle table ils sont désormais). Avant de mettre à niveau : encaisser
toutes les additions et fermer les caisses ; après : recharger la caisse sur
chaque tablette.

Mise à niveau depuis 18.0.1.0.1 (salle de 12 tables)
----------------------------------------------------

La salle passe au plan réel (57 tables en 6 blocs, et la salle « À
emporter » de 40 tables), une fois : les tables 1
à 12 restées telles que le module les avait posées prennent la place, la
taille, la forme et les places du plan (même si une addition y est ouverte :
l'addition reste sur la table) ; tous les autres numéros du plan sont créés
s'ils n'existent nulle part dans la caisse ; une table que vous avez
déplacée, redimensionnée, renumérotée, archivée ou supprimée n'est ni
modifiée ni recréée (la notification la nomme) ; jamais deux tables du même
numéro. Les tables sont posées directement sans 13 (1 à 12, puis 14 à 35).
Si vous avez ajouté une salle à la caisse, les tables vont dans la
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
    'version': '18.0.1.0.11',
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
    # L'écran de paiement : les modes sur une rangée (18.0.1.0.6 ; cinq avec
    # « Emporté », 18.0.1.0.8) ; le bilan du menu « Poser la carte Le
    # Messager » lisible (18.0.1.0.7).
    'assets': {
        'point_of_sale._assets_pos': ['aite_resto_messager/static/src/**/*'],
        'web.assets_backend': ['aite_resto_messager/static/backend/bilan.scss'],
    },
    # Jamais avec l'ancienne carte de démonstration : Odoo refuse les deux
    # ensemble, dans les deux sens, avant tout chargement.
    'excludes': ['aite_resto_carte_messager'],
    'pre_init_hook': 'garde_fou_avant_installation',
    'installable': True,
    'application': True,
}
