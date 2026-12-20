# -*- coding: utf-8 -*-
{
    'name': "AITE — Restaurant (service à table)",
    'summary': "Caisse de restaurant : code personnel, quatre niveaux, plan de salle "
               "toujours affiché, personnes à l'ouverture, annulations tracées, "
               "alerte de durée, refus des produits épuisés.",
    'description': """
AITE — Restaurant (service à table)
===================================

Incrément 1 du lot 1 (spécification « Restaurant, lot 1 », partie 7) :

* case « Service à table contrôlé » sur la caisse (réglages du Point de Vente,
  bloc Restaurant), qui pose d'office la connexion par code, le contrôle des
  prix, les remises désactivées, le partage et l'impression de l'addition ;
* quatre niveaux en caisse sur la fiche employé (serveur, caissière, chef de
  salle ou superviseur, manager) et un code de 4 chiffres propre à chacun,
  proposé d'office ;
* une caisse « Restaurant » (Espèces, Mobile Money, salle « Salle ») créée au
  premier lancement, sans toucher aux caisses existantes : à l'installation
  si le plan comptable est déjà chargé, sinon au premier chargement du plan
  comptable de la société (une société créée plus tard reçoit la sienne) ;
  jamais recréée par un rechargement du plan comptable ;
* les messages de la caisse (ouverture, espèces) ne demandent plus de
  courriel aux employés.

Incrément 2 (le code et le plan verrouillé ; les gestes réservés) :

* le plan de salle est l'écran de repos de chaque poste, toujours
  verrouillé : toucher une table demande le code à 4 chiffres (validé seul au
  quatrième chiffre), et tout retour au plan fait oublier l'employé (après
  « J'envoie », après l'encaissement, après 5 minutes sans toucher l'écran) ;
  plus d'écran « Déverrouiller la caisse » ni d'écran de veille ;
* ouvrir et fermer la caisse : le code d'une caissière (ouverture) ou d'un
  chef de salle (fermeture), vérifié par le serveur ; « Caisse ouverte par »
  et « Caisse fermée par » sur la fiche de session, écrits à l'ouverture et à
  la fermeture effectives ; un poste resté sur la caisse fermée n'est pas
  refusé quand un autre poste l'a ouverte ;
* encaisser (caissière et au-dessus ; le code est demandé sur « J'encaisse »),
  sortir ou entrer des espèces (chef de salle), imprimer le rapport
  (caissière), rembourser et mettre sur ardoise (manager) ;
* « J'envoie », « J'encaisse », « J'ouvre la caisse », « Entrée ou sortie
  d'espèces », « Retour » ; pas de « + » (vente sans table) sur la caisse.

Incrément 3 (la table) :

* une table libre demande le nombre de personnes, dans la même fenêtre que le
  code (huit gros boutons, « 9 et plus », pas de zéro) ; l'addition est
  enregistrée aussitôt, sans produit : la table est occupée sur tous les
  postes ; « 4 personnes » sur l'écran de commande change le nombre en deux
  touches ;
* « Ouverte par », « Heure d'ouverture » (horloge du serveur) et « Encaissée
  par » sur la fiche de l'addition ; une division garde les personnes sur
  l'origine (la part « 12B » en a 0), une réunion les additionne et garde
  l'heure la plus ancienne ;
* le journal des saisies : qui a ajouté chaque produit, à quelle heure
  (bouton « Saisies » de la fiche) ; ni la division ni la réunion ne sont
  des saisies ; ce qui est parti en cuisine ou au bar est tenu par le
  serveur ;
* un numéro tapé qui n'est pas sur le plan ouvre une table à ce nom ; le
  réglage « Autoriser la vente sans table » (décoché d'office, se change
  caisse fermée) fait paraître le « + » (caissière et au-dessus) ;
* « Addition », « Diviser l'addition », « Déplacer ou réunir », « Annuler la
  table » ; « Liste de prix » retirée de la caisse.

Incrément 4 (annuler ce qui est parti) :

* ce qui est parti en cuisine ou au bar est verrouillé : sur la caisse, ⌫
  retire librement ce qui n'est pas encore envoyé ; sous ce qui est parti, il
  ouvre une seule fenêtre — combien, le code d'un chef de salle (vérifié par
  le serveur), le motif, qui valide ; un chef de salle identifié ne retape pas
  son code ; la personne identifiée ne change pas ;
* « Annuler la table » et la corbeille de « Commandes » ouvrent directement
  cette fenêtre pour une table qui a des produits envoyés ; à la fermeture,
  « Annuler ces tables » annule toutes les tables encore ouvertes avec un seul
  motif ; ni la division ni la réunion ne sont des annulations ;
* le journal des annulations (Restaurant → Annulations : aujourd'hui par
  défaut, semaine, mois, année, « Sans code », par motif, par employé, par
  produit) ; ce qui arrive sans code n'est jamais refusé mais tracé
  (« Retrait sans code », « Annulation sans code ») ; cinq motifs posés
  d'office (Point de Vente → Configuration → Motifs d'annulation) ;
* le profil « Restaurant : lecture des rapports » pour le chef de salle : il
  lit les annulations sans aucun droit sur la caisse.

Incrément 5 (le plan en couleurs ; les produits épuisés) :

* sur le plan, chaque table dit son état d'un coup d'œil : gris = libre,
  vert = ouverte, orange = ouverte depuis plus que le délai de la caisse
  (60 minutes d'office, réglage « Délai avant l'orange (minutes) ») ; la durée
  s'écrit sous le numéro (« 35 min », « 1 h 05 »), comptée depuis l'ouverture
  de la table, même après un déplacement, une division ou une réunion ; elle
  est recalculée toutes les 30 secondes, sans toucher l'écran ; une légende
  en bas du plan ;
* un produit dont on suit le stock (« Suivre l'inventaire ») et qui n'en a
  plus n'est pas ajouté à une table — toucher de la carte, code-barres,
  quantité tapée au pavé, variante choisie : « Produit épuisé », avec ce
  qu'il faut faire ; ce qui est déjà parti sur les tables ouvertes est
  déduit, sur tous les postes ; une entrée de stock rend la vente aussitôt,
  sans recharger la caisse ; les plats sans suivi se vendent toujours ;
  hors connexion, la caisse vend (réglage « Refuser la vente des produits
  épuisés », coché d'office).

Incrément 6 (les rapports) :

* « Personnes et tables » (Point de Vente → Analyse) : pour la période choisie
  (aujourd'hui d'office, la semaine, le mois, l'année ou d'une date à une
  autre), le nombre de tables, de personnes, de ventes sans table, d'articles
  et le total encaissé, par jour, par session, par « Ouverte par » ou par
  « Encaissée par » ; une table divisée ne compte qu'une fois, une réunion
  additionne les personnes, les additions ouvertes ou annulées et les
  remboursements ne comptent pas ;
* le rapport de fermeture (« Imprimer le rapport » de la caisse, rapport de
  session de la gestion) donne aussi les tables, les personnes, les ventes
  sans table et les annulations de la session, avec leur motif et qui les a
  autorisées ;
* la fenêtre de fermeture dit « Entrée ou sortie d'espèces », comme le menu
  de la caisse, et « 1 commande » au singulier (18.0.1.0.6).

Table divisée (18.0.1.0.11) :

* « Addition » sur une table divisée (l'origine, une part ou la part d'une
  part) imprime toutes les additions encore ouvertes de la table, un ticket
  par addition, dans l'ordre de création ; sans imprimante, une seule
  fenêtre les montre empilées (nom, lignes, total) et « J'imprime les
  additions » les imprime depuis le navigateur ; une addition payée n'y
  figure plus ; sans division, rien ne change ; une part portée sur une
  autre table devient l'addition de cette table ; le groupe tient même
  quand une part intermédiaire est payée et la caisse rechargée (champ
  « Table divisée ») ; une imprimante en panne en cours de route ne fait
  reprendre que les additions pas encore imprimées.

Partager à parts égales (18.0.1.0.12) :

* sur l'écran de paiement, « Partager à parts égales » ouvre « Combien de
  personnes paient ? » : gros boutons 2 à 8 et « Plus » jusqu'à 20, le
  nombre de personnes de la table présélectionné (2 s'il y en a moins), la
  phrase « Chaque personne paiera 33 333 FCFA ; le dernier paie ce qui
  reste. » ;
* un bandeau dit la part en cours (« Part 1 sur 3 : 33 333 FCFA ») : toucher
  un mode de paiement crée une ligne du montant de la part, la dernière est
  exactement le reste dû (100 000 en 3 : 33 333, 33 333, 33 334) ; avec des
  paiements déjà faits, le reste dû est partagé et le bandeau le dit ;
  supprimer une ligne (ou la ramener à 0) remet le compteur en cohérence ;
  « Annuler le partage » rend le comportement habituel, tant que toutes les
  parts ne sont pas encaissées ;
* monnaie : une part intermédiaire ne dépasse jamais le reste dû ; si la
  caissière tape ce que la personne donne en espèces (50 000 pour 33 333),
  le bandeau dit « Monnaie à rendre : 16 667 FCFA » et la ligne revient à la
  part au mode suivant ou à la validation (la caisse enregistre ce qui reste
  dans le tiroir) ; sur la dernière part, la monnaie d'Odoo, comme
  d'habitude ;
* arrondi des espèces : chaque part intermédiaire est un multiple de
  l'arrondi, les pas restants vont un chacun aux dernières personnes (1 000
  en 7 au pas de 25 : 125, 125, 150 × 5) ; la dernière part en espèces est
  arrondie par Odoo et le bandeau dit les deux montants ;
* revenir au panier puis au paiement retrouve le partage, tant que le total
  (produits, pourboire) n'a pas changé ; sinon il se refait d'un toucher ;
* le ticket dit « Partagée en 3 parts égales » sous les paiements (champ
  « Partagée à parts égales » de l'addition, gardé pour la réimpression ; le
  serveur ne garde qu'un nombre possible) ; l'addition reste une seule
  commande (stock, cuisine, rapports, personnes, Ouverte par / Encaissée
  par inchangés) ; une table divisée se partage addition par addition ;
  une caisse hors mode n'a pas le bouton.

Bons de préparation et notes (18.0.1.0.13) :

* « Nombre d'exemplaires du bon » sur chaque imprimante de préparation (1
  d'office, de 1 à 5), avec la phrase « ce qui va se passer » ; un bon qui
  porte de nouveaux plats (même mêlés d'annulations) sort en autant
  d'exemplaires identiques, marqués « Exemplaire 1/3 » à « Exemplaire 3/3 »
  (rien s'il n'y en a qu'un) ; un bon fait seulement d'annulations, de notes
  ou de la note générale sort en un exemplaire ; une imprimante qui ne
  répond pas n'est pas relancée pour ses autres exemplaires et une seule
  alerte, en français, la nomme ; le réglage est lu par la caisse au
  démarrage ;
* un envoi donne un seul bon par imprimante, en français : « Sur place »,
  « Par : Awa », « Table 7 », puis « Nouveau », « Annulé », « Note » (note
  changée d'un plat déjà parti) et « Note générale » (plus de « New »,
  « Cancelled », « Message », ni de « Tableau 7 ») ;
* « Note cuisine » sur une ligne en partie envoyée (3 poulets partis, un 4ᵉ
  saisi) : la note va au 4ᵉ, sur une ligne à part, sans rouvrir la fenêtre
  des accompagnements ; l'addition garde sa quantité et son montant, et le
  journal des saisies compte 4 poulets (la coupure est un déplacement) ;
* une note posée sur un plat parti puis une unité de plus au pavé : le bon
  dit « Nouveau 1 Poulet DG » et « Note 3 Poulet DG » (Odoo écrivait
  « Nouveau 3 ») ; une note effacée sur un plat parti : « Note retirée :
  sans glaçon » ;
* « Ignorer » dans la fenêtre de note ne change plus rien (ni la note du
  plat, ni la note générale, ni la ligne) ; pour effacer une note, on vide
  le champ et on touche « Appliquer » ;
* « Note au client » s'ouvre sur une ligne déjà envoyée (elle plantait) ;
  elle ne coupe jamais la ligne : elle ne va pas en cuisine ;
* une note générale tapée seule est imprimée : sur les imprimantes qui ont
  déjà reçu un plat de la table, ou sur toutes si aucune n'en a reçu ; elle
  reste rappelée sous les nouveaux plats, comme avant ;
* la note générale (consigne pour la cuisine) ne figure plus sur l'addition,
  le ticket ni l'écran tourné vers le client ; la note au client, si ;
* « J'envoie » et la notification « Envoyé : … » disent « Note générale »
  (plus « Message ») ; si une imprimante de préparation n'a pas répondu, la
  notification dit quel bon n'est pas sorti ; une erreur au rendu d'un bon
  donne la même alerte « Bon non imprimé » qu'une imprimante en panne.

Les familles de la carte (18.0.1.0.14) :

* « J'envoie » imprime chaque plat sur l'imprimante de son poste (chaud,
  froid, bar, pizza…) d'après les familles cochées sur l'imprimante de
  préparation ; cocher une famille (« Bar ») couvre toutes ses sous-familles
  (vins blancs, bières…) ;
* nouvelle case « Prend tout ce qu'aucune autre imprimante ne prend » sur
  l'imprimante (l'imprimante « Autre »), avec sa phrase « ce qui va se
  passer » : un plat dont aucune autre imprimante de la caisse ne prend la
  famille, ou sans famille, sort sur cette imprimante, jamais perdu ; les
  annulations et la note générale suivent le même chemin ; une seule
  imprimante « Autre » par caisse (message clair sinon) ; les exemplaires et
  l'alerte de panne de 18.0.1.0.13 restent ; la case n'agit qu'au service à
  table contrôlé ; pourboire, remises, récompenses et ligne mère d'un menu
  ne partent jamais seuls sur « Autre » ;
* sans imprimante « Autre », le formulaire de l'imprimante et les réglages
  de la caisse (Imprimantes de préparation) listent les familles de la carte
  qu'aucune imprimante ne prend, et les produits sans famille (le cadre suit
  la saisie ; hors service à table contrôlé, il reste malgré l'« Autre » et
  le dit ; une caisse aux familles restreintes ne cite que ce qu'elle vend) ;
* envoi direct depuis la tablette, sans boîtier IoT, aux Epson en Wi-Fi
  (TM-m30III…) : le module dépend de pos_epson_printer (type « Epson » et
  adresse IP sur l'imprimante) ; « J'envoie » imprime sans aucune fenêtre ;
  en https, l'alerte « Bon non imprimé » dit d'accepter le certificat de
  l'imprimante (https://<IP>) ;
* réglage de la caisse « Grouper les produits par famille sur l'addition et
  le ticket » (décoché d'office) : l'addition (y compris les additions d'une
  table divisée), le ticket final et sa réimpression rangent les produits
  sous leur famille de niveau 1, dans l'ordre de la caisse, chacune suivie
  de « Sous-total Plats : 21 000 FCFA » ; produits sans famille sous
  « Autres » ; pourboire et remise globale ensuite, sans rubrique ni
  sous-total ; total, taxes, paiements, partage à parts égales et note au
  client inchangés ; le ticket final sort au paiement si « Impression
  automatique du reçu » est coché.
* le plus simple possible pour les serveurs, grande salle comprise
  (18.0.1.0.17) : sur le plan, le numéro de chaque table est gros ; une
  table basse et large (moins de 56 pixels de haut, au moins 120 de large)
  porte son numéro, sa durée et la pastille rouge sur une ligne, dans la
  table ; avec une
  seule salle, la rangée du bouton « Salle » laisse sa place au plan ; la
  légende tient sur une ligne ; sur petit écran (téléphone ; jusqu'en
  18.0.1.0.18, aussi une tablette tenue en portrait), la liste des tables
  est faite de cartes compactes ; le bouton de
  la barre s'appelle « Table » et la fenêtre du numéro propose « Ouvrir » ;
  « J'envoie » reste toujours écrit sur le bouton d'envoi (au-delà de deux
  familles, avec un seul compteur : le nombre d'articles à envoyer).
* plusieurs groupes sur une même table (18.0.1.0.17), réglage de la caisse
  « Plusieurs groupes sur une même table » (décoché d'office) : sur l'écran
  d'une table, « Actions » → « Nouveau groupe à cette table » ouvre une
  commande à part, nommée « 12B » (puis « 12C », « 12D » : quatre groupes au
  plus, le premier est la table elle-même) ; chaque groupe a ses bons en
  cuisine (« Table 12B »), son addition et son paiement ; sur le plan, la
  table porte la pastille sombre « ×2 » et ne se libère que quand tous ses
  groupes sont payés ; toucher une table de plusieurs groupes ouvre, après
  le code, la fenêtre « Table 12 — quel groupe ? » ; une table à un seul
  groupe s'ouvre comme avant, sans fenêtre ; un groupe vide disparaît au
  retour au plan ; « Déplacer ou réunir » porte un groupe sur une table
  libre, ou le réunit à une table ouverte (la sienne comprise) ; un groupe
  se divise comme une table ; la fiche de l'addition dit « Table du
  groupe ». Un groupe ne compte pas de personnes : elles restent sur la
  table.
* la rangée du bas « J'envoie / J'encaisse » tient toujours dans le volet de
  gauche (18.0.1.0.18) : une famille au nom long (« Sodas & jus en
  bouteille ») ne sort plus du bouton d'envoi et ne pousse plus
  « J'encaisse » hors du volet sur une tablette de 1 024 pixels. Les
  familles à envoyer sont écrites sous le mot « J'envoie », sur toute la
  largeur du bouton : un nom moyen (« Vins blancs », « Grillades ») reste
  entier, un nom très long est coupé par des points de suspension, le mot
  et les compteurs restent entiers, et la rangée garde sa hauteur (le pavé
  de chiffres ne bouge pas).
* le plan de salle sur la tablette du Messager (18.0.1.0.19 ; Lenovo Tab 3
  8 Plus, 8 pouces, Chrome sur Android 7, 960 × 600 points) : cette
  tablette affichait la liste des tables, en paysage comme en portrait, au
  lieu du plan dessiné (Odoo passe en liste sous 992 pixels de fenêtre). En
  service à table contrôlé, la liste ne reste que sur un téléphone (écran de
  moins de 480 points de petit côté, quelle que soit la fenêtre) ; partout
  ailleurs, le plan dessiné — tables à leur place et noms des blocs — est
  mis à l'échelle de la place : en entier, sans défilement, calé en haut,
  centré en largeur, agrandi d'une fois et demie au plus. Le choix et
  l'échelle suivent la rotation, le plein écran et la fenêtre, sans
  recharger (la liste du téléphone suit aussi la largeur de la fenêtre) ;
  le choix « liste » resté dans le navigateur ne compte plus. Les petits
  textes des tables gardent une taille lisible à l'écran quelle que soit
  l'échelle (numéro 13 points au moins ; durée, « ×2 » et chiffre de la
  pastille rouge 11 points au moins) ; sous l'échelle 0,5 (tablette avec
  ses barres), la durée n'est plus écrite. Sur une tablette ou un
  téléphone, le toucher qui suit le chargement met la caisse en plein
  écran (sans les barres d'Android et de Chrome : 960 × 600 au lieu de
  960 × 430) ; la demande part après le clic, une fois la table touchée
  ouverte ; après une sortie du plein écran (bouton retour), le toucher
  suivant le redemande. Un ordinateur à la souris n'est jamais mis en plein
  écran.
* plusieurs salles sur la caisse (18.0.1.0.20 ; au Messager, « Salle » et
  « À emporter ») : les onglets des salles d'Odoo restent en haut du plan,
  et la phrase d'état est écrite dans leur rangée, à droite des onglets (sur
  un téléphone, dessous), au lieu d'avoir sa propre rangée ; la rangée est
  plus basse que celle d'Odoo (44 points au lieu de 66 ; onglets de
  36 points de haut, 6,5 mm sur la tablette du Messager) : le plan garde à
  peu près l'échelle qu'il a avec une seule salle (tablette du Messager en
  plein écran : 0,749 au lieu de 0,755 ; 0,713 avec la rangée d'Odoo). Le plan de chaque salle est mis à
  l'échelle de ses propres tables et de sa propre image de fond (ou sans
  image), refaite dès le toucher sur l'onglet, avant que la caisse redessine
  le plan : il passe d'une salle à l'autre sans disparaître un instant ;
  tant que l'échelle de la nouvelle salle ne peut pas être calculée (image
  pas encore lue), le plan reste masqué, jamais montré à l'échelle de
  l'autre salle. Sous l'échelle 0,5, une table haute qui garde au moins
  40 points de haut à l'écran (tables « À emporter » du Messager) garde sa
  durée, écrite sous le numéro. Une seule salle : comme avant, la rangée des
  onglets est masquée.
* modes de paiement (18.0.1.0.21) : ceux d'une caisse « Restaurant »
  neuve restent Espèces et Mobile Money (Q56) pour tous les clients ; seul
  le test qui le vérifie tient compte de la carte du Restaurant Le Messager
  quand elle est installée dans la même base (aite_resto_messager
  18.0.1.0.6 ajoute à sa caisse Orange Money et Banque, réponse de ce
  client à Q56 du 18/12/2026).
* dessin portrait du plan (18.0.1.0.21 ; demande du Messager : « trop
  d'espace vide, les tables sont trop petites », les serveurs tiennent la
  tablette en portrait) : une salle peut avoir, en plus de son dessin
  d'Odoo (paysage), un dessin portrait — un cadre (largeur × hauteur), une
  place portrait par table et, si on veut, une image portrait (champs
  aite_portrait_* des salles et des tables, envoyés à la caisse ; visibles
  en mode développeur sur la fiche de la table et de la salle). Quand la
  place du plan est plus haute que large (tablette tenue en portrait), la
  caisse montre le dessin portrait, mis à l'échelle de la place comme le
  paysage ; en paysage, rien ne change. La caisse bascule d'un dessin à
  l'autre à la rotation, sans recharger. Une place portrait ne vaut que
  pour la place paysage et la salle qu'avait la table quand elle a été
  posée, à 10 pixels près (un glissement involontaire dans « Modifier le
  plan » ne compte pas) : une table ajoutée, déplacée, redimensionnée ou
  changée de salle (sur ce poste ou un autre) n'a plus de place portrait,
  et toute sa salle est alors montrée en paysage, comme avant — jamais une
  table cachée ou posée sur une autre ; la caisse écrit alors sous le plan
  quelle table en est la cause (« Plan affiché en largeur : la table 40
  n'a pas de place sur le dessin portrait… Prévenez le responsable. »).
  Une salle dont deux places portrait se chevauchent reste aussi en
  paysage. Une place portrait tapée à la main sur la fiche de la table
  prend d'elle-même sa référence. « Modifier le plan » montre toujours le
  dessin paysage d'Odoo, à sa taille. La liste du téléphone ne change pas.
  Le style des tables d'Odoo est gardé tel quel : la place portrait lui est
  ajoutée. Cette version ajoute des colonnes : la mise à niveau se fait par
  « -u aite_pos_restaurant » (qui met aussi à niveau aite_resto_messager).
* ticket de 80 mm à sa vraie taille et centré (18.0.1.0.21) : la page
  d'impression n'a plus de marge (@page { margin: 0 ; padding: 0 }) et le
  ticket (70 mm de large) est centré dans la largeur du papier. Mesuré dans
  Chromium (impression en PDF sans marge forcée) : sur un papier de 80 mm,
  le texte commençait à 17,2 mm du bord gauche et était réduit à 72 % ; il
  est à sa vraie taille, avec environ 5 mm de blanc de chaque côté — la
  zone que la tête d'une imprimante de 80 mm (72 mm imprimables)
  n'atteint pas, pour qu'aucune lettre ne soit coupée (sur un papier
  déclaré de 72 mm : moins de 1 mm). Les additions imprimées ensemble
  (« Imprimer les additions ») sont toujours une par page.
* « Demander le nombre de personnes », un réglage par salle (18.0.1.0.22 ;
  demande du Messager du 19/12/2026 : « Les tables à emporter
  doivent-elles demander le nombre de personnes ? Non c'est pas
  nécessaire. ») : une case dans le formulaire du plan de salle (Point de
  Vente → Configuration → Plans de salle), cochée d'office — rien ne change
  pour les salles existantes ni pour une salle créée ensuite. Décochée, la
  caisse ne demande jamais le nombre de personnes pour les tables de cette
  salle : ni après le code quand on touche une table libre sur le plan, ni
  depuis l'écran de commande (sélecteur « Table », numéro tapé qui tombe sur
  une de ces tables), ni pour une part portée sur une de ces tables libres ;
  le bouton du nombre de personnes n'y apparaît pas pour une addition à 1
  personne, et l'en-tête du ticket d'Odoo n'imprime pas « Invités ». Le
  code de l'employé, les
  droits, le verrou, la relecture de l'état des tables et l'addition
  enregistrée aussitôt (table occupée sur tous les postes) ne changent pas.
  L'addition s'ouvre à 1 personne (la place de la table), et non à 0 : 0
  personne est la marque d'une vente sans table ou d'une part « 12B » —
  « Personnes et tables » la compterait comme une vente sans table, Odoo
  remet 1 personne à une addition à 0 au chargement, le serveur ramène une
  table à 0 à 1 avec une note, et l'heure d'ouverture (l'alerte orange) part
  de la première personne. Une table de ces salles compte donc pour une
  table et une personne dans « Personnes et tables » et le rapport de
  fermeture, et le partage à parts égales y propose 2 parts d'office, comme
  pour une table à 1 personne. Une table déjà ouverte garde son nombre ; une
  addition venue d'une autre salle par « Déplacer ou réunir » garde le sien,
  et les personnes s'additionnent toujours à une réunion : tant qu'une
  addition de ces salles a plus d'une personne, le bouton du nombre de
  personnes reste là pour la corriger (ramenée à 1, il disparaît). Un
  numéro tapé qui
  n'est pas sur le plan (sans salle) demande toujours le nombre. Les
  caisses voient le réglage à leur prochain chargement. Cette version ajoute
  une colonne : la mise à niveau se fait par « -u aite_pos_restaurant ».
* « J'envoie » sur une tablette en retard (18.0.1.0.22 ; constat du
  Messager du 19/12/2026 : « lorsque l'on ajoute un nouvel article dans
  une commande déjà envoyée, ça ne part pas », R29 à chaque toucher) :
  Odoo 18 publié après mars 2025 date chaque envoi en cuisine ou au bar
  avec l'horloge de la tablette, et son serveur refuse un envoi daté
  d'avant le dernier qu'il a enregistré, qu'il date, lui, à son heure
  (journal du serveur : « Preparation changes were outdated »). Sur une
  tablette qui retarde sur le serveur, tout ajout à une addition déjà
  envoyée était refusé : les articles restaient « à envoyer » et la caisse
  disait R29 à chaque toucher. Un envoi (et le bon d'annulation, daté de
  la même façon) est désormais daté au plus tôt de l'envoi que le poste
  connaît : il part. Un envoi plus récent fait entre-temps par un autre
  poste est toujours gardé par le serveur (R29, voulu : rien ne part en
  double). Une tablette à l'heure ou en avance garde l'heure du poste,
  comme Odoo ; sur un Odoo plus ancien (celui du 19/03/2025), l'envoi
  n'est pas daté : rien ne change. Aucun changement de vue ni de données ;
  recharger la caisse sur chaque tablette après la mise à niveau.
* la société en tête du ticket (18.0.1.0.23 ; demande du Messager du
  19/12/2026 : son NIU et son registre du commerce sur le ticket, pas de
  logo) : le même en-tête sert au ticket, à l'addition et au ticket
  d'entrée ou de sortie d'espèces.

  - au Cameroun (pays de la société, ou à défaut son pays fiscal), le
    numéro fiscal de la société (Paramètres → Sociétés, champ « N° TVA »)
    s'imprime « NIU : … » ; Odoo imprimait « N° TVA : … » (« Numéro
    d'identification fiscale : … » sur l'Odoo de mars 2025 : le Cameroun
    n'a pas de libellé propre dans Odoo). Un pays qui a son libellé garde
    celui d'Odoo ;
  - le registre du commerce de la société (Paramètres → Sociétés, champ
    « ID de la société », ``company_registry``), quand il est rempli,
    s'imprime sous le numéro fiscal : « RC : … » (Odoo ne l'imprimait
    pas) ;
  - rien en double avec l'en-tête personnalisé de la caisse (Point de
    Vente → Configuration → Paramètres, « En-tête & pied de page
    personnalisés ») : quand il dit déjà le NIU (« NIU : … ») ou le RC
    (« RC : … », « RCCM : … »), ou leur numéro, la ligne du numéro fiscal
    ou du RC de la société n'est pas imprimée en plus (c'est ce qu'a fait
    le Messager avec sa fiche de réglages du 19/12/2026) ;
  - le logo n'est plus imprimé quand la société n'a pas de vrai logo :
    aucun logo, ou le logo d'exemple « Your logo » posé par Odoo à la
    création de la base (champ d'Odoo ``uses_default_logo``, maintenant
    chargé par la caisse). Un vrai logo, ou une image posée par le client
    (même une image blanche), s'imprime comme avant.

  Code : static/src/utils/ticket.js, static/src/overrides/receipt_header.js
  et .xml, models/res_company.py.
* la monnaie se rend en espèces (18.0.1.0.23 ; contrôle du mode
  « Emporté » du Messager) : Odoo enregistre la monnaie rendue sur le
  premier mode d'espèces de la caisse, quel que soit le mode payé au-delà
  de l'addition. Un montant tapé au-delà du dû sur un autre mode
  (« Emporté », Orange Money, Banque…) faussait les deux comptes de la
  fermeture : ce mode comptait le billet du client, les espèces la monnaie
  sortie du tiroir. « Valider » est maintenant refusé quand la monnaie à
  rendre dépasse ce qui a été payé en espèces ; la fenêtre dit de taper sur
  ce mode le montant restant dû (ou de toucher Espèces). La monnaie d'une
  part payée en espèces (« Partager à parts égales ») ne change pas. Code :
  static/src/utils/monnaie.js, static/src/overrides/payment_screen.js.

* garder l'employé identifié (18.0.1.0.24 ; demande du Messager du
  19/12/2026 : « pour le code des serveurs et caissières, on doit pouvoir
  configurer le délai d'inactivité, car en pratique entrer le code à chaque
  fois est un peu lourd ») : un réglage par caisse, Point de Vente →
  Configuration → Paramètres, bloc Restaurant, juste après le délai de
  l'orange : « Garder l'employé identifié (minutes sans activité) », de 0 à
  30, 0 d'office.

  - 0 : rien ne change (le code à chaque table, retour au plan verrouillé
    après 5 minutes sans toucher l'écran) ;
  - N > 0 : après un code juste, l'employé reste identifié sur CETTE
    tablette. Le retour au plan ne l'oublie plus : son nom et le cadenas
    « Verrouiller » sont sur le plan (dans la phrase d'état, en paysage
    comme en portrait), et toucher une table (libre : le nombre de
    personnes seul), « Commandes » ou un numéro ne redemande pas le code.
    Un seul délai d'inactivité : après N minutes sans toucher l'écran, la
    tablette revient au plan verrouillé (il remplace les 5 minutes) ; un
    paiement commencé n'est toujours pas interrompu ;
  - le cadenas (plan ; barre et menu ≡ d'Odoo), le rechargement de la page
    et les N minutes verrouillent (l'ouverture de la caisse aussi, avant le
    code ; la personne qui l'a ouverte reste ensuite identifiée, comme
    après une table) ; toucher le nom
    sur le plan permet à un autre employé de prendre la main avec son code ;
    chaque tablette a sa propre identification ;
  - une identification gardée (code pas retapé depuis le retour au plan) ne
    donne aucun geste de responsable (chef de salle et au-dessus :
    annuler ce qui est parti, espèces, fermer la caisse, rembourser,
    ardoise et modes « payer plus tard », prix, Backend) : le code est
    redemandé ; les droits d'un serveur restent ceux d'un serveur ;
  - le risque, dit dans l'aide et la phrase du réglage : pendant le délai,
    un autre employé qui touche la tablette commande sous le nom affiché ;
  - prendre la main par le nom sur le plan (bouton du nom, nom de la barre
    du haut) : la personne est gardée aussitôt, son code oublié ; sans
    cela, le plan restait identifié avec ce code et la personne suivante
    avait, sans code, ses droits de responsable (contrôle du lot) ;
  - « Mettre sur ardoise » (aite_pos_credit 18.0.2.0.9) reste proposé au
    manager gardé et redemande son code, comme le mode d'ardoise.

  Code : models/regles.py (minutes_gardees, delai_inactivite,
  geste_de_responsable), static/src/utils/identification.js,
  static/src/store/pos_store.js, overrides/floor_screen.xml, navbar.xml,
  control_buttons, ticket_screen.js, payment_screen.js ; vue des réglages.

* une couleur par envoi sur le plan (18.0.1.0.24 ; demande du Messager du
  19/12/2026 : « Il faut aussi séparer les couleurs. Quand je clique sur
  J'envoie, la couleur change à chaque fois, pour qu'on sache qu'il y a une
  nouvelle commande » ; où : sur le plan des tables) : un réglage par
  caisse, Point de Vente → Configuration → Paramètres, bloc Restaurant,
  juste après le délai de l'orange : « Une couleur par envoi », décoché
  d'office (les autres restaurants gardent vert et orange).

  - coché : chaque « J'envoie » qui fait partir quelque chose en cuisine ou
    au bar (un plat nouveau, une unité de plus) change la couleur de la
    table sur toutes les tablettes : 1er envoi bleu (#0072B2), 2e rose
    (#CC79A7), 3e jaune (#F0E442), 4e vert (#009E73), 5e vermillon
    (#D55E00), 6e bleu ciel (#56B4E9), puis la suite reprend au bleu
    (couleurs d'Okabe et Ito, distinctes aussi pour les daltoniens ; numéro
    blanc sur le bleu et le vermillon, foncé ailleurs). Ouverte sans rien
    d'envoyé : blanche, contour en tirets ; libre ou payée : grise ;
  - le serveur compte : numéro du dernier envoi de la table
    (``pos.order.aite_numero_envoi``, écrit par le serveur seul), qui monte
    quand une synchronisation fait monter la quantité de préparation d'une
    ligne. Rien ne monte pour « Rien n'est parti » (R29), un double
    toucher, une reconnexion, un bon d'annulation seul, une note seule, un
    paiement. Un groupe « 12B » prend le numéro suivant de sa table, la
    table la couleur de son plus grand numéro ouvert ; « Déplacer ou
    réunir » : l'addition garde son numéro, une réunion le plus grand des
    deux ; une part divisée celui de l'addition divisée. Le numéro arrive
    sur les autres tablettes avec l'addition (synchronisation d'Odoo) et
    après un rechargement ;
  - le délai avant l'addition se voit autrement : un cadre noir et blanc
    dans la table et la durée écrite en blanc sur noir ; la durée reste
    sous le numéro ; la légende montre les six couleurs, numérotées ;
  - le plan lit les additions d'une table en une passe (un seul parcours
    des additions en mémoire, trié pour la table seule) : la couleur
    n'alourdit plus le rendu du plan ; « Envoyé : . » vide n'est plus
    affiché au second toucher de « J'envoie » (Odoo 18 d'avant mars 2025).

  Code : models/regles.py (envoi_parti, numero_suivant, couleur_envoi,
  PALETTE_ENVOIS), models/pos_order.py, static/src/utils/couleurs.js,
  overrides/floor_screen.js et .xml, split_bill_screen.js,
  store/pos_store.js, scss/restaurant.scss ; vue des réglages ;
  migrations/18.0.1.0.24 (une addition en cours dont des produits sont déjà
  partis prend le numéro 1).

18.0.1.0.24 : des colonnes ajoutées (pos.config, pos.order) et la vue des
réglages ; redémarrer le service, « -u aite_pos_restaurant », puis
recharger la caisse sur chaque tablette.

* toutes les familles visibles sur la tablette (18.0.1.0.25 ; constat du
  Messager du 20/12/2026 : « Plat chaud » ne s'affichait pas, les serveurs
  passaient par la recherche) : Odoo limite la barre des familles à 9rem
  sous 768 px de large et à 13,5rem au-delà, avec un défilement dans la
  barre que rien ne montre. Avec le service à table contrôlé, la barre prend
  la hauteur de toutes ses familles et les boutons passent de 4rem à 3rem de
  haut. Mesuré sur la carte du Messager (17 familles) : tablette en hauteur
  600×960, 9 familles cachées avant, 0 après ; écran 1280×800, 2 avant,
  0 après. Code : scss/restaurant.scss.

18.0.1.0.25 : feuille de style seule, rien en base ; redémarrer le service,
« -u aite_pos_restaurant », puis recharger la caisse sur chaque tablette.

* le rapport avant fermeture (18.0.1.0.26 ; demande du Messager du
  20/12/2026 : « Je veux le rapport complet avant fermeture : paiement,
  facture ouverte mais pas fermée, bref le flow complet, car il y a eu
  beaucoup de manquants ») : un seul rapport, rendu par le serveur, qui se
  lit à l'écran (tablette 600×960, poste) et s'imprime en 80 mm, pour une
  session ouverte (« AVANT FERMETURE (provisoire) ») comme fermée
  (titre « Rapport de fermeture », « SESSION FERMÉE ») ; en PDF, une ligne
  (avec son détail), un point ou les signatures ne sont jamais coupés entre
  deux pages, même avec un wkhtmltopdf sans Qt patché (chaque ligne y est un
  petit tableau insécable), et un titre de rubrique n'est jamais seul en bas
  de page :

  - en-tête : caisse, session, ouverte par et à, fermée par et à, heure
    d'édition ; les additions de la tablette pas encore arrivées au serveur
    (réseau) sont comptées et dites en tête ;
  - ventes : chiffre d'affaires TTC, tickets, couverts, tables ; chaque mode
    de la caisse (même à 0) avec son montant et son nombre de paiements :
    Espèces, « à rapprocher » (Orange Money, Mobile Money, Banque), « à
    compter à part » (nouvelle case du mode de paiement, cochée sur
    « Emporté » par aite_resto_messager), Ardoise (« pas d'argent reçu ») ;
  - espèces : fond, encaissements, monnaie rendue, remboursements (écrits
    sans signe : le « − » est dans le libellé), chaque
    entrée et sortie (heure, motif, qui), ATTENDU DANS LE TIROIR (le même
    que la fenêtre de fermeture d'Odoo), et après la clôture le compté et
    l'écart ; les espèces nettes par personne qui encaisse ;
  - « à compter à part » et « à rapprocher » : l'attendu, et après la
    clôture le compté et l'écart (« pré-rempli » quand Odoo a recopié
    l'attendu) ;
  - additions ouvertes (non payées) : table ou groupe « 12B », serveur,
    depuis quand, montant, envoyée ou non (et le montant envoyé), paiements
    déjà saisis ; total, nombre, et celles restées d'une session
    précédente ;
  - annulations : chaque ligne du journal (heure, table, produit, quantité,
    montant, nature, motif, serveur de l'addition, demandée par, autorisée
    par), totaux par nature ; et les paiements saisis sur des additions
    ensuite annulées (table, mode, montant), qui ne sont dans aucune vente ;
  - remboursements (origine, mode, validé par), remises, prix baissés sous
    le prix de la carte, produits offerts (prix 0), tickets à 0, toutes
    taxes comprises comme le reste du rapport ;
  - ardoise (si aite_pos_credit est installé, sans dépendance) : ce qui a
    été mis sur ardoise par client, et les règlements d'ardoise saisis dans
    la gestion pendant la session (hors du tiroir), chacun compté dans un
    seul rapport quand deux caisses sont ouvertes en même temps ;
  - par serveur : additions payées, montant, montant par mode, additions
    encore ouvertes ;
  - session précédente : fermée par et à, compté, écart ; « fond
    d'ouverture − compté la veille », écrit sans jugement ;
  - POINTS À CONTRÔLER, en tête de la seconde partie, triés par gravité
    puis montant : additions ouvertes (dont envoyées, dont paiements
    saisis), paiements saisis sur des additions ensuite annulées, monnaie
    rendue sur un mode non-espèces (relue dans l'historique, avec le mode
    concerné), additions annulées sans envoi, retraits et annulations sans
    code ni motif, tables annulées à la fermeture, sorties d'espèces (sans
    motif), écart de comptage, chaque mode à compter à part et à
    rapprocher, remises et prix baissés, tickets à 0, remboursements, ventes
    datées d'avant l'ouverture (encaissées sur cette session), règlements
    d'ardoise en espèces, encaissements hors droits (relus sur « encaissée
    par » : rien n'est stocké) ; chacun avec son montant et son nombre. Le
    fond d'ouverture et l'écart maximum n'y sont pas : le Messager a écarté
    ces contrôles de cette version (décision du 20/12/2026) ;
  - signatures du chef de salle et du manager.

  Accès : en caisse, menu ≡ → « Rapport avant fermeture » (toujours, avec
  ou sans imprimante) et un bouton dans la fenêtre de fermeture (le code de
  la personne qui ferme sert, sans le retaper) ; le code d'un chef de salle
  ou du manager (nouveau geste « rapport_fermeture », niveau superviseur),
  vérifié par le serveur ; depuis la fenêtre de fermeture, sans le retaper
  pendant une heure après le code de fermeture, ensuite la caisse le
  redemande ; « J'imprime le rapport » l'envoie à l'imprimante
  de tickets, ou à l'impression du navigateur ; hors connexion : « Pas de
  réseau : le rapport avant fermeture vient du serveur. Réessayez quand le
  réseau revient. » Gestion : boutons « Rapport avant fermeture » et
  « Imprimer (80 mm) » sur la fiche de session (manager) ; Point de Vente →
  Analyse → « Rapport de fermeture » (manager) et Restaurant → « Rapport de
  fermeture » (profil « Restaurant : lecture des rapports », le chef de
  salle sans caisse), sessions des sociétés de l'utilisateur ; Imprimer →
  « Rapport avant fermeture (80 mm) » sur la session. Ces boutons ne passent
  pas par l'assistant « Configurer l'agencement de votre document » d'Odoo
  (le rapport a sa propre mise en page). Les heures, règlements d'ardoise
  compris, sont dans le fuseau de l'utilisateur (sinon celui de la
  société).

  « Ventes du jour » d'Odoo corrigé : avant la clôture, l'attendu des
  espèces n'y comptait pas les entrées et sorties (53 000 annoncés pour
  48 000 dans le tiroir), et une session sans vente en espèces partait du
  compté de la session précédente au lieu de son fond (55 873 annoncés pour
  21 000) ; il est maintenant celui de la fenêtre.

  Code : models/controles.py (Python pur : formules et points, testé par
  tests/restaurant/test_controles_logic.py), models/rapport_fermeture.py,
  models/report_sale_details.py, models/pos_payment_method.py
  (aite_a_compter), models/regles.py ; views/rapport_fermeture.xml ;
  static/src/components/rapport_fermeture_popup, store/pos_store.js,
  overrides/navbar.xml, closing_popup.xml.

* les additions annulées sans rien d'envoyé sont tracées (18.0.1.0.26 ;
  décision du Messager du 20/12/2026 : « Tracer aussi l'annulation des
  additions jamais envoyées ») : des boissons servies sans « J'envoie »
  (table 12, 5 000), puis l'addition annulée, ne laissaient aucune ligne au
  journal. Maintenant, le serveur écrit une ligne par produit, nature
  « Annulée sans envoi », pour toute addition non vide annulée en entier,
  quel que soit le chemin :

  - « Annuler ces tables » à la fermeture et « Annuler la table » avec la
    fenêtre d'annulation : le code et le motif de cette fenêtre (aucun
    geste en plus) ;
  - « Annuler ces tables » quand aucune table n'a rien d'envoyé (pas de
    fenêtre) : au nom de la personne dont le code a autorisé la fermeture
    (« demandée » et « autorisée » par elle), écrit au moment où l'addition
    est annulée : une fermeture abandonnée puis une table payée ne laissent
    rien ;
  - « Annuler la table » ou la corbeille sans rien d'envoyé, une autre
    tablette, une tablette pas à jour, la gestion (annuler, supprimer) :
    sans code ni motif, au nom de la personne identifiée, de l'employé de
    l'addition ou de l'utilisateur Odoo, comme « Annulation sans code ».
    Avant qu'Odoo l'annule, la caisse enregistre l'addition sur le serveur
    si des produits jamais partis n'y sont pas encore (saisis dans la même
    visite, ou addition jamais enregistrée) : sans cela, l'addition, créée
    vide au serveur à l'ouverture de la table, y était annulée sans ligne et
    rien n'était tracé (contrôle indépendant du 20/12/2026 : table 18,
    2 Burger poulet saisis puis « Annuler la table » dans la même visite,
    0 F, aucune trace). Vrai pour « Annuler la table », la corbeille de
    « Commandes » et toute suppression d'Odoo ; aucun geste en plus.
    Sans réseau, une telle addition n'est pas annulée : « Pas de réseau :
    la table 18 n'est pas annulée. Ses produits doivent d'abord arriver au
    serveur. Réessayez quand le réseau revient. » ; elle reste avec ses
    produits (une addition déjà connue du serveur s'annule comme avant ; une
    addition vide aussi). Limite : la gestion ne voit que ce qu'une
    tablette a déjà enregistré ; des produits restés sur une tablette sans
    réseau ne sont pas tracés si l'addition est annulée depuis la gestion
    ou un autre poste.

  Chaque ligne dit le produit, la quantité, le montant, la table, le
  serveur de l'addition (nouvelle colonne « Serveur de l'addition »), qui a
  demandé, le responsable et le motif s'il y en a. La part jamais envoyée
  d'une addition dont d'autres produits étaient partis est tracée de la
  même façon. Une addition vide, une réunion de tables (« Déplacer ou
  réunir »), un produit retiré avant l'envoi ne laissent rien ; rien n'est
  tracé deux fois (annulation renvoyée, demande rejouée, produit annulé avec
  le code puis l'addition supprimée avant que la tablette ait renvoyé la
  ligne). Une ligne écrite par la fenêtre d'une table finalement payée
  ailleurs n'est pas comptée par le rapport. Restaurant →
  Annulations : filtre « Sans envoi », colonnes « Nature » et « Serveur de
  l'addition », regroupements
  par nature et par serveur de l'addition ; « Sans code » ne montre que les
  retraits et annulations sans code après envoi. Le rapport avant fermeture
  les montre (rubrique Annulations et point « Additions annulées sans
  envoi », avec leur montant). Sur Odoo 18 du 19/03/2025, « Annuler la
  table » d'une addition en partie envoyée (un produit parti, un autre
  saisi ensuite) faisait tomber l'écran de commande après le motif
  (« Cannot read properties of undefined ») : la caisse passe maintenant
  au plan avant de retirer l'addition. Code : models/pos_order.py
  (_aite_traces_sans_envoi, aite_noter_fermeture_sans_envoi),
  models/restaurant_annulation.py, store/pos_store.js (aiteAnnulerTables,
  aiteEnregistrerAvantAnnulation, onDeleteOrder), utils/envoi.js
  (porteDuNonEnvoye, testé par tests/restaurant/test_envoi_js.py),
  views/restaurant_annulation_views.xml ; tours AiteAnnulerTableSansEnvoiTour,
  AiteSupprimerSansEnvoiTour, AiteAnnulerTableEnPartieEnvoyeeTour,
  AiteAnnulerTableSansEnvoiHorsLigneTour.

18.0.1.0.26 : des colonnes ajoutées (pos.payment.method, journal des
annulations, addition, ligne, session), des vues, un rapport et des menus ; redémarrer le service,
Apps → Mettre à jour la liste, aite_pos_restaurant → Mettre à niveau, puis
recharger la caisse sur chaque tablette. Les annulations d'avant la mise à
niveau ne sont pas reprises : une addition annulée avant, sans rien
d'envoyé, apparaît au rapport comme « Additions annulées sans trace ».

Aucune dépendance au socle hôtelier.
""",
    'version': '18.0.1.0.26',
    'author': "AITE Consulting",
    'website': "https://aiteconsulting.com",
    'category': 'Point of Sale',
    'license': 'LGPL-3',
    # pos_epson_printer : les tablettes impriment les bons directement sur les
    # imprimantes Epson du réseau (Wi-Fi), sans boîtier IoT (18.0.1.0.14).
    'depends': ['pos_restaurant', 'pos_hr', 'pos_epson_printer'],
    'data': [
        'security/restaurant_security.xml',
        'security/ir.model.access.csv',
        'data/restaurant_motif_data.xml',
        'views/hr_employee_views.xml',
        'views/res_config_settings_views.xml',
        'views/pos_order_views.xml',
        'views/pos_session_views.xml',
        'views/restaurant_saisie_views.xml',
        'views/restaurant_annulation_views.xml',
        'views/restaurant_motif_views.xml',
        'views/pos_printer_views.xml',
        'views/report_saledetails.xml',
        'views/rapport_fermeture.xml',
        'views/restaurant_menus.xml',
    ],
    'assets': {
        'point_of_sale._assets_pos': ['aite_pos_restaurant/static/src/**/*'],
        'web.assets_tests': ['aite_pos_restaurant/static/tests/tours/**/*'],
    },
    'post_init_hook': 'post_init_hook',
    'installable': True,
    'application': False,
}
