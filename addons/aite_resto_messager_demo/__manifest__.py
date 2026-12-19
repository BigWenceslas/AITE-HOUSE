# -*- coding: utf-8 -*-
{
    'name': "AITE — Restaurant Le Messager : données de test",
    'summary': "Installez CE module sur une base neuve de DÉMONSTRATION : il installe la carte "
               "finale, toute la suite restaurant, les quatre tableaux de bord, et des données "
               "de test fictives (équipe, comptes, stock, achats, ventes)",
    'description': """
Restaurant Le Messager — données de test
========================================

**À installer uniquement sur une base neuve de DÉMONSTRATION, de formation ou
de recette. Jamais en production** : pour la base du client, installer
« AITE — Restaurant Le Messager (carte finale, tout installer) »
(aite_resto_messager).

Installer ce seul module installe tout : la carte finale de production
(aite_resto_messager : la caisse au service à table contrôlé et ses deux
salles, « Salle » de 47 tables en 6 blocs et « À emporter » de 40 tables,
l'ardoise,
l'analyse des ventes, les tableaux de bord Direction, Achats, Stock &
Inventaire et analyse de la caisse), puis génère une fois des données
FICTIVES, pour que chaque tableau de bord affiche des chiffres :

* une équipe aux quatre niveaux de la caisse, avec son code : serveurs
  Brice 1001, Nadège 1002, Loïc 1003 ; caissières Clarisse 2001, Prisca
  2002 ; chef de salle Hervé 3001 ; manager Sandrine 4001 ;
* trois comptes Odoo de démonstration (mot de passe = identifiant, à
  changer) : « caisse » (la tablette), « manager » (caisse, rapports et les
  quatre tableaux de bord), « chef » (rapports du restaurant) ;
* un coût d'achat estimé (fictif) pour chacune des 56 boissons suivies en
  stock, et un stock de départ (inventaire d'il y a trois semaines) ;
* trois fournisseurs fictifs et quatre commandes : trois réceptionnées et
  facturées (une payée, une à échéance proche, une en retard), une en
  attente de livraison ; prix d'achat en légère hausse ;
* six journées de caisse ouvertes et fermées avec les codes de l'équipe :
  ventes payées dans les cinq modes de la caisse (Espèces, Mobile Money,
  et chaque jour une addition en Orange Money, une en Banque et une vente à
  emporter payée en Emporté), une vente à l'ardoise d'un client fictif ;
* un inventaire de contrôle avec quelques bouteilles manquantes (coulage).

Chaque étape n'est faite qu'une fois (paramètre système
aite_resto_messager_demo.etapes) : une mise à niveau ne crée rien en double.
Une seule société reçoit les données de test (la première qui porte la
caisse « Restaurant ») : une société ajoutée ensuite n'en reçoit pas.
Tous les noms de personnes, de fournisseurs et de clients sont fictifs.
Les ventes de test sont faites aux tables 1 à 10 de la salle « Salle »,
sauf la vente « Emporté » de chaque jour, faite à une table de la salle « À
emporter » (une personne).

18.0.1.0.4 : suit aite_resto_messager 18.0.1.0.5 (la deuxième salle « À
emporter », 30 tables) ; les données de test ne changent pas.

18.0.1.0.5 : suit aite_resto_messager 18.0.1.0.6 (les quatre modes de
paiement du client : Orange Money, Mobile Money, Banque, Espèces). Sur une
base neuve, chaque journée de test a une addition payée en Orange Money et
une en Banque ; les modes sont reconnus par leur nom, plus par leur place
sur la caisse. Une base de démonstration déjà installée garde ses ventes de
test (elles ne sont faites qu'une fois) ; sa caisse reçoit Orange Money et
Banque à la mise à niveau, comme celle de production.

18.0.1.0.6 : suit aite_resto_messager 18.0.1.0.6 (nouveau plan de la salle
« Salle », 47 tables : VIP réduits, espaces dans les halls, tables 107 à 111
et 206 à 211 retirées ; salle « À emporter » de 40 tables, 300 à 339) ; les
données de test ne changent pas (les ventes de test sont aux tables 1 à 10,
qui restent).

18.0.1.0.7 : suit aite_resto_messager 18.0.1.0.8 (le mode de paiement
« Emporté », juste après Espèces : l'argent des ventes à emporter, compté à
part). Sur une base neuve, chaque journée de test a une vente à emporter
payée en Emporté, à une table de la salle « À emporter » (une personne) :
le contrôle de fermeture et les rapports de session la montrent à part des
espèces. Une base de démonstration déjà installée garde ses ventes de test
(elles ne sont faites qu'une fois) ; sa caisse reçoit « Emporté » à la mise
à niveau, comme celle de production.
""",
    'version': '18.0.1.0.7',
    'category': 'Sales/Point of Sale',
    'author': "AITE Consulting",
    'website': "https://aiteconsulting.com",
    'license': 'LGPL-3',
    'depends': ['aite_resto_messager'],
    'data': ['data/demo_data.xml'],
    'installable': True,
    'application': False,
}
