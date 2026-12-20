# AITE HOUSE — Restaurant, lot 1 · notes de version (14 novembre 2026)

Contenu : la caisse de service à table du lot 1 du périmètre « restaurant »
(`docs/PERIMETRE_FONCTIONNEL_RESTAURANT.md`, partie 6.2), en six incréments,
sur Odoo 18. Deux modules nouveaux, deux modules modifiés, une correction
dans le pont hôtelier, et l'outillage « restaurant seul » d'AITE.

**Pour qui.** Un restaurant, un bar ou une pizzeria qui sert à table, avec ou
sans hôtel : chaque employé a un code personnel et un niveau (serveur,
caissière, chef de salle, manager), le plan de salle est l'écran de repos de
chaque tablette, ce qui est parti en cuisine ou au bar ne s'annule plus
qu'avec le code d'un chef de salle et un motif, et le manager lit le nombre
de tables, de personnes et les annulations. Pour le client pilote (hôtel),
seules les corrections d'`aite_pos_credit`, d'`aite_pos_analytics` et
d'`aite_hotel_pos_link` le concernent (voir « Base hôtelière »).

**Édition d'Odoo.** Développé et testé sur **Community**. Aucune base
**Enterprise** n'était disponible : rien n'a été joué sur Enterprise
(écran de cuisine, réservation de tables et deux sélecteurs d'écran par
texte ou par position restent à essayer, voir les points à valider).

---

## 1. En bref

| Module | Version | Livré ? | Rôle |
|---|---|---|---|
| `aite_pos_restaurant` | **18.0.1.0.6** (nouveau) | jamais livré | toute la caisse du lot 1 |
| `aite_pos_analytics_hr` | **18.0.1.0.0** (nouveau, passerelle) | jamais livré | le serveur et la caissière dans les analyses AITE ; s'installe seule |
| `aite_pos_credit` | 18.0.2.0.5 → **18.0.2.0.6** | 18.0.2.0.6 jamais livrée | l'ardoise ne naît que d'une addition réglée ; réservée au manager en mode restaurant |
| `aite_pos_analytics` | 18.0.2.1.4 → **18.0.2.1.6** | **18.0.2.1.4 livrée** chez le client pilote (18.0.2.1.5 n'a jamais été livrée) | ventes par famille sur trois niveaux ; rien ne change dans les rapports existants |
| `aite_hotel_pos_link` | **18.0.1.0.3** (inchangée, Python seul) | livrée | ne réécrit plus ses liens de folio renvoyés par la caisse |

Aucun de ces modules ne dépend du socle hôtelier (AH-12) : un restaurant
seul installe 4 dossiers (`docs/INSTALLATION.md`, §9).

**Le parcours en trois règles.**
1. Sur le plan, toucher une table demande toujours le code (4 chiffres,
   validés seuls au quatrième). Une table libre demande ensuite le nombre de
   personnes, dans la même fenêtre (huit gros boutons, 1 à 8).
2. Le plan est l'écran de repos, toujours verrouillé : tout retour au plan
   fait oublier l'employé (après « J'envoie », après l'encaissement, après
   « Plan », après 5 minutes sans toucher l'écran).
3. Annuler ce qui est parti tient dans une seule fenêtre : combien, le code
   d'un chef de salle vérifié par le serveur, le motif.

## 2. Ce qui est livré

### `aite_pos_restaurant` 18.0.1.0.6 — la caisse du restaurant

**Mise en service (incrément 1).**
- Case **« Service à table contrôlé »** sur la caisse (réglages du Point de
  Vente, bloc Restaurant, juste après « Est un bar/restaurant », avec sa
  phrase). La cocher pose la connexion par code, le contrôle des prix, les
  remises désactivées, le partage et l'impression de l'addition ; décocher
  « Se connecter avec Employés » ou « Est un bar/restaurant » est refusé
  tant qu'elle est cochée (R31) ; elle ne change pas caisse ouverte.
- **Caisse « Restaurant »** posée d'office (Espèces, Mobile Money, salle
  « Salle »), à l'installation si le plan comptable est déjà chargé, sinon
  au premier chargement du plan comptable de la société ; jamais recréée par
  un rechargement ; une caisse existante n'est jamais modifiée. Ses
  **Espèces** reprennent le journal d'espèces libre de la société (celui du
  plan comptable) : un seul journal « Espèces » ; un journal n'est créé que
  si aucun n'est libre (il y en avait deux).
- **Une caisse créée ensuite** (un bar, par exemple) reçoit ses propres
  **Espèces** (journal d'espèces libre, sinon créé à son nom : « Espèces
  Bar »), en plus des modes qu'Odoo lui propose (dont Mobile Money). Avant,
  une caisse créée ensuite n'avait pas d'espèces : celles de la caisse
  « Restaurant » ne se partagent pas (un mode d'espèces ne sert qu'une
  caisse), et Odoo n'en crée que si la société n'a aucun mode de paiement ;
  c'était aussi la cause de l'erreur du test d'Odoo `test_report_listing`.
- **« Espèces » porte le nom traduisible des modes d'espèces d'Odoo** :
  « Espèces » en français, « Cash » en anglais (il était forcé à
  « Espèces » dans toutes les langues ; sur une base en anglais, deux tours
  de fermeture de caisse d'Odoo comptaient alors le mauvais mode). Rien ne
  change pour une base créée en français (INSTALLATION §9.2). Sur une base
  créée en anglais puis passée au français, le chargement des traductions
  françaises (Paramètres → Langues) donne « Espèces » à tout mode d'espèces
  encore nommé « Cash » sans nom français ; un nom déjà traduit n'est pas
  touché.
- Fiche employé, première page : **« Niveau en caisse »** et **« Code
  caisse »** (4 chiffres, obligatoire, unique dans la société, proposé
  d'office ; le refus ne nomme jamais le collègue ; « Dupliquer » donne une
  copie sans niveau ni code). Aucun courriel demandé aux employés.
- Le tableau des droits (quatre niveaux) dans un seul fichier Python pur,
  envoyé à la caisse ; rôle de `pos_hr` dérivé du niveau ; badge retiré.

**Le code et le plan verrouillé ; les gestes réservés (incrément 2).**
- Plus d'écran « Déverrouiller la caisse » ni d'écran de veille ; un
  rechargement verrouille ; la prise de main par le nom en haut redemande un
  code.
- Ouverture et fermeture de la caisse par code **vérifié par le serveur**
  (caissière pour ouvrir, chef de salle pour fermer) ; « Caisse ouverte par »
  et « Caisse fermée par » sur la fiche de session.
- Gestes réservés : encaisser (caissière et au-dessus), espèces et fermeture
  (chef de salle), imprimer le rapport (caissière), rembourser, prix,
  ardoise (manager), écart de caisse au-delà du maximum (manager).
- « J'envoie » (notification « Envoyé : … », retour au plan), « J'encaisse »,
  « J'ouvre la caisse », « Retour » au lieu de « Discard » ; menu ≡ réduit à
  Commandes, Entrée ou sortie d'espèces, Fermer la caisse (et Imprimer le
  rapport s'il y a une imprimante).

**La table (incrément 3).**
- Personnes demandées à l'ouverture (pas de zéro ; « 9 et plus ») ; la table
  est réservée sur tous les postes dès la validation ; « 4 personnes » sur
  l'écran de commande change le nombre en deux touches.
- « Ouverte par » (figé), « Heure d'ouverture » (horloge du serveur),
  « Encaissée par » (écrit par le serveur) sur la fiche de l'addition.
- **Journal des saisies** : qui a ajouté chaque produit, à quelle heure
  (bouton « Saisies » de la fiche) ; ni la division ni la réunion ne sont
  des saisies.
- Un numéro tapé qui n'est pas sur le plan ouvre une table à ce nom ;
  réglage « Autoriser la vente sans table » (décoché d'office).
- Phrase d'état « Table 12 · ouverte par Awa · 35 min » ; « Addition »,
  « Diviser l'addition », « Déplacer ou réunir », « Annuler la table ».

**Annuler ce qui est parti (incrément 4).**
- Verrou après envoi, sur tous les chemins (⌫, « +/- », quantité tapée,
  « Annuler la table », corbeille des commandes, fermeture avec des tables
  ouvertes) ; ⌫ retire librement ce qui n'est pas parti.
- Fenêtre d'annulation : combien, code d'un chef de salle vérifié par le
  serveur, motif ; un chef de salle identifié ne retape pas son code ; la
  serveuse reste identifiée. À la fermeture, « Annuler ces tables » : une
  fenêtre, un motif.
- Rien n'est jamais refusé à la synchronisation : ce qui arrive sans code est
  tracé « Retrait sans code » ou « Annulation sans code ».
- **Restaurant → Annulations** (aujourd'hui d'office, semaine, mois, année,
  période ; « Sans code » ; par motif, employé, produit) ; cinq motifs posés
  d'office (Point de Vente → Configuration → Motifs d'annulation) ; profil
  **« Restaurant : lecture des rapports »** pour le chef de salle, sans accès
  à la caisse.

**Le plan en couleurs ; les produits épuisés (incrément 5).**
- Gris = libre, vert = ouverte, orange = ouverte depuis le délai (60 minutes
  d'office, réglable) ; durée sous le numéro (« 35 min », « 1 h 05 »),
  comptée depuis l'ouverture même après un déplacement ; minuterie de 30 s ;
  légende en bas du plan.
- Un produit suivi en stock et épuisé n'est pas ajouté (toucher, code-barres,
  pavé, variante choisie) : « Produit épuisé », avec ce qu'il faut faire ; ce
  qui est parti sur les tables ouvertes est déduit ; une entrée de stock rend
  la vente en moins d'une minute, sans recharger ; hors connexion, la caisse
  vend.

**Les rapports (incrément 6).**
- **« Personnes et tables »** (Point de Vente → Analyse) : tables,
  personnes, ventes sans table, articles et total, par jour, session,
  « Ouverte par », « Encaissée par » ; une division ne compte qu'une fois,
  une réunion additionne les personnes ; ni les additions ouvertes ou
  annulées, ni les remboursements.
- **Rapport de fermeture** (caisse et gestion) : tables, personnes, ventes
  sans table, annulations de la session avec leur motif et qui les a
  autorisées.
- Les quantités vendues de chaque produit (REST-25 critère 2) se lisent dans
  **« Détails des ventes »** d'Odoo (Point de Vente → Analyse), sur la même
  période, et dans le rapport de fermeture.
- La fenêtre de fermeture d'Odoo dit **« Entrée ou sortie d'espèces »**
  (bouton) et **« Entrées et sorties d'espèces »** (détail), comme le menu ≡,
  au lieu de « Cash entrant/sortant » ; « 1 commande » au singulier
  (18.0.1.0.6, revue de la partie 6b).

### `aite_pos_credit` 18.0.2.0.6 — l'ardoise
- **AH-01** : l'ardoise ne naît que d'une commande réglée (payée,
  terminée, facturée) ; annuler la commande annule son ardoise ouverte, sans
  remboursement.
- **AH-02** : sur une caisse au service à table contrôlé, « Mettre sur
  ardoise » et les modes « payer plus tard » réservés ne sont proposés qu'au
  manager. **Hors de ce mode** (toute autre caisse, hôtel compris), le
  bouton se comporte exactement comme avant.
- Réglages renommés `aite_credit_*` : Odoo n'écrit plus trois
  avertissements à chaque enregistrement des réglages du Point de Vente.

### `aite_pos_analytics` 18.0.2.1.6 — les ventes par famille
- Trois colonnes **Famille, Sous-famille, Sous-sous-famille** (familles de
  l'écran de commande, jusqu'à la racine ; un article rangé plus bas compte
  sous son ancêtre de 3ᵉ niveau ; un article dans plusieurs familles ne
  compte que dans la première).
- Un seul champ de recherche **« Famille »** : « Alcoolisé » tapé ne ramène
  que la famille de ce nom (pas « Non alcoolisé ») ; favori partagé **« Ventes
  par famille »** (Famille > Sous-famille en deux touches, une seule colonne
  « Total » avec ses quatre mesures : 18.0.2.1.6). Le favori est posé une
  fois (le client peut le renommer) : une base déjà en 18.0.2.1.5 — bases
  d'AITE seulement — garde l'ancien favori, qui répète les quatre mesures
  pour chaque catégorie de produit en colonne.
- La vue relit des données à jour (`flush_model`) ; point d'extension pour la
  passerelle. **Rien ne change** dans les rapports existants (vérifié par une
  mise à niveau d'une base qui a des ventes).
- **Correction (Python seul, défaut de la 18.0.2.1.4 livrée)** : ouvrir une
  commande dans la gestion (Point de Vente → Commandes, ou « Modifier le
  paiement » depuis la caisse) réécrivait ses lignes. Le calcul d'Odoo de
  « Marge (%) » pose aussi « Marge », que le module a remplacé par sa marge
  stockée (coût figé à la vente) : chaque lecture écrivait la ligne, et le
  journal du serveur portait une ligne ERROR « read-only transaction » (la
  requête était rejouée, sans effet visible). « Marge (%) » se lit
  maintenant sur la marge AITE, sans rien écrire ; une ligne de menu
  composé (combo) garde 0 %. La marge stockée n'est plus recalculée en
  douce à l'ouverture d'une commande (voir le §7 et le point 27 pour le
  coût).

### `aite_pos_analytics_hr` 18.0.1.0.0 — le serveur dans les analyses (AH-03)
« Serveur (ouverte par) » et « Encaissée par » dans l'analyse AITE ;
`user_id` affiché « Compte Odoo ». Passerelle `auto_install` : elle ne
s'installe que si le restaurant est installé.

### `aite_hotel_pos_link` 18.0.1.0.3 — correction (Python seul)
Une addition de table déjà enregistrée échouait à la synchronisation
suivante pour un caissier sans profil hôtel (« Access Denied … »). Version
inchangée (aucune vue ni donnée) : un **redémarrage** suffit.

### Outillage d'AITE (environnement de développement)
- `dev/setup_env.sh --restaurant` : base `aite_resto` créée comme l'écran de
  création (Cameroun, français, sans démonstration), modules du restaurant,
  graine `dev/seeds/seed_restaurant.py` (12 tables ; familles Nourriture >
  Pizzas, Petit déjeuner, Plats ; Boisson > Alcoolisé > Bière, Vin, Whisky ;
  Boisson > Non alcoolisé > Sodas, Café, et les mêmes catégories de produit ;
  33 produits en FCFA ; bières suivies avec leur stock de départ ; cinq
  employés fictifs aux quatre niveaux, sans courriel ; comptes « caisse »,
  « manager », « chef ») ; `websocket-client` installé (sans lui, les tours
  sont ignorés sans erreur). **Garde-fou** (revue de 6b) : une base existante
  qui n'est pas celle du restaurant (base hôtelière, ou base sans
  `aite_pos_restaurant`) est refusée, sans rien y installer — un
  `ODOO_DB=aite_dev` resté dans le shell ne peut plus y verser le restaurant
  et sa graine ; de même, le mode hôtel refuse la base du restaurant
  (`dev/etat_base.py`).
- `dev/run_tests.sh restaurant` : tests purs, scénario novice
  `tests/restaurant/scenario_restaurant.py`, audit des menus ; refuse une base
  absente, hôtelière ou sans restaurant, avec la commande à lancer. Le
  scénario se rejoue sur la base de travail après chaque service : la
  session « Contrôle d'ouverture » qu'Odoo rouvre après chaque fermeture est
  fermée le temps du scénario (rollback final). **Correction** : la ligne
  « Tests purs — vague 1 » ne faisait jamais échouer le script.
- `tests/restaurant/shots.py` : captures du parcours (`captures/restaurant/`),
  à prendre sur une copie jetable de la base (le parcours écrit des ventes et
  ferme la caisse).
- Tour **`AiteParcoursTour`** : un service complet joué à l'écran, qui compte
  les touches de chaque ligne de la partie 1.2 (partie 3 ci-dessous).
- Cahier de recette : domaine **R** (`recette/cas_de_test.py`).

### Évolutions demandées par le client

- **`aite_pos_restaurant` 18.0.1.0.12 — partager l'addition à parts égales**
  (demande du Messager : « diviser la facture à part égale par le nombre de
  personnes qui doivent payer » ; avant, la caissière calculait chaque part
  et la tapait). Seulement sur une caisse au service à table contrôlé.
  - **Le geste.** Écran de paiement → **Partager à parts égales** →
    « Combien de personnes paient ? » : gros boutons 2 à 8, **Plus** jusqu'à
    20 ; les personnes de la table sont présélectionnées (2 s'il y en a
    moins) ; la phrase « Chaque personne paiera 33 333 FCFA ; le dernier
    paie ce qui reste. » (« entre 2 650 et 2 675 FCFA » quand les parts
    diffèrent d'un pas). Un bandeau dit la part en cours (« Part 1 sur 3 :
    33 333 FCFA ») : toucher un mode de paiement crée une ligne du montant
    de la part ; la dernière est exactement le reste dû (100 000 en 3 :
    33 333, 33 333, 33 334). Avec un paiement déjà fait, c'est le reste dû
    qui se partage et le bandeau le dit. Supprimer une ligne (ou la ramener
    à 0) fait reculer le compteur. **Annuler le partage** rend le
    comportement habituel (les lignes déjà créées restent, la suivante paie
    le reste) ; il n'est plus proposé quand toutes les parts sont encaissées
    (« Les 3 parts sont encaissées. Validez le paiement. »).
  - **Monnaie rendue.** Odoo ne calcule la monnaie que sur l'addition
    entière. Si la caissière tape ce que la personne donne en espèces pour
    une part intermédiaire (50 000 pour 33 333), le bandeau dit « Monnaie à
    rendre : 16 667 FCFA » ; au mode suivant (ou à la validation) la ligne
    revient à 33 333 : la caisse enregistre ce qui reste dans le tiroir, et
    la dernière part ne change pas. Un autre mode que les espèces ne rend pas
    de monnaie : un montant tapé au-delà de la part y est payé et la
    dernière part diminue d'autant. Sur la dernière part, la monnaie d'Odoo
    s'affiche comme d'habitude (40 000 donnés pour 37 501 → 2 499 rendus).
  - **Arrondi des espèces d'Odoo.** Sans arrondi, chaque part est le
    montant divisé par le nombre de personnes, arrondi au franc inférieur,
    et le dernier paie ce qui reste (moins d'un franc de plus par personne).
    Avec l'arrondi, le montant se compte en pas de l'arrondi : laissé au
    dernier, le reste de la division pouvait lui faire payer le double des
    autres (1 000 en 7 au pas de 25 : 125 × 6 et 250). Chaque personne
    reçoit donc le même nombre de pas, les pas restants vont un chacun aux
    dernières personnes, et la dernière part prend ce qui reste
    (1 000 en 7 au pas de 25 : 125, 125, 150, 150, 150, 150, 150 ; 8 010 en
    3 : 2 650, 2 675, 2 685). Chaque part intermédiaire est un multiple de
    l'arrondi et passe le contrôle d'arrondi d'Odoo dans tous les modes ; la
    dernière, en espèces, est arrondie par Odoo et le bandeau dit les deux
    montants (« Part 3 sur 3 : 2 685 FCFA (2 675 FCFA en espèces) »).
  - **Retour au panier.** Le partage est gardé sur l'addition (mémoire du
    poste) et retrouvé au retour au paiement tant que le total n'a pas
    changé ; un produit ajouté ou retiré, ou un pourboire ajouté sur l'écran
    de paiement, le fait oublier (il se refait d'un toucher, sur le nouveau
    reste dû). Après un rechargement de la caisse, il est perdu.
  - **Le ticket** dit « Partagée en 3 parts égales » sous les paiements
    quand toutes les parts ont été encaissées (y compris une dernière part
    mise sur ardoise par **Mettre sur ardoise**). Le nombre est gardé sur
    l'addition (champ « Partagée à parts égales », sur la fiche) pour la
    réimpression ; le serveur ne garde qu'un nombre possible (2 à 20, et pas
    plus que de paiements encaissés), sinon 0. L'addition reste une seule
    commande : stock, cuisine, rapports, personnes, « Ouverte par » /
    « Encaissée par » inchangés ; une table divisée se partage addition par
    addition.
  - **Limite.** Le partage et les lignes de paiement ne vivent que sur le
    poste qui encaisse, comme les paiements d'Odoo avant validation : un
    partage se termine sur le poste où il a commencé.
  - Tests : `TestToursPartsEgales` (7 tours : 3 personnes, changer d'avis,
    annuler, arrondi, monnaie d'une part, arrondi réparti, pourboire),
    `TestToursPartsEgalesHorsMode`, `TestCommande.test_parts_egales_*` ;
    recette R106.
- **`aite_pos_restaurant` 18.0.1.0.13 — le bon de cuisine en plusieurs
  exemplaires, et des notes de commande fiables** (demandes du Messager :
  « imprimer 3 fois d'un coup en cuisine » et les défauts constatés sur les
  notes). Seulement sur une caisse au service à table contrôlé ; une autre
  caisse de la base garde les bons et les notes d'Odoo.
  - **Le réglage (gérant).** Point de Vente → Configuration → Imprimantes de
    préparation → une imprimante → **Nombre d'exemplaires du bon** (1
    d'office, de 1 à 5 ; « doit être entre 1 et 5 » sinon), avec la phrase
    « Chaque nouveau bon envoyé à cette imprimante sort en 3 exemplaires
    identiques, marqués « Exemplaire 1/3 » à « Exemplaire 3/3 ». Les
    annulations et les notes seules sortent en un exemplaire. » La colonne
    « Exemplaires » est aussi dans la liste. La caisse lit le réglage à son
    ouverture : **fermer puis rouvrir la caisse** (ou recharger la page)
    après un changement.
  - **Le bon.** Un envoi donne **un seul bon par imprimante**, en français :
    « Sur place », « Restaurant : 12:00 », « Par : Brice », « Table 7 # 101 »,
    puis les sections « Nouveau », « Annulé », « Note » (note changée d'un
    plat déjà parti) et « Note générale ». Odoo sortait jusqu'à quatre
    feuilles titrées « New », « Cancelled », « Note », « Message », et
    l'en-tête pouvait dire « Tableau 7 » (le mot « Table » traduit par
    l'éditeur de texte d'Odoo) : les textes du bon ne passent plus par les
    traductions d'Odoo. **Changement visible pour la cuisine, à annoncer.**
  - **Les exemplaires.** Un bon qui porte au moins un nouveau plat (même
    mêlé d'annulations) sort en N exemplaires identiques, marqués
    « Exemplaire k/N » dans un cadre en haut (rien si N = 1). Un bon fait
    seulement d'annulations, de notes ou de la note générale sort en un
    exemplaire. Les N exemplaires partent en N impressions successives.
  - **Imprimante injoignable.** Les exemplaires suivants ne sont pas tentés,
    une seule alerte « Bon non imprimé » nomme la ou les imprimantes, et la
    notification dit « Envoyé : Plats × 1, mais le bon « Cuisine » n'est pas
    sorti : prévenez de vive voix. » Comme dans Odoo, l'envoi reste
    enregistré (les plats sont marqués partis). Une erreur au rendu d'un bon
    donne la même alerte, au lieu de passer sans bruit. Pas encore de bouton
    « Réimprimer le dernier bon » (proposé pour un lot suivant).
  - **Les notes.**
    - « Note cuisine » sur une ligne en partie envoyée (3 poulets partis, un
      4ᵉ saisi) : la note va au 4ᵉ, sur une ligne à part, sans rouvrir la
      fenêtre des accompagnements ; l'addition garde sa quantité et son
      montant ; le journal des saisies compte 4 poulets (la coupure est
      enregistrée comme un déplacement : ni saisie, ni retrait).
    - Une note posée sur un plat parti, puis une unité de plus au pavé : le
      bon dit « Nouveau 1 Poulet DG » et « Note 3 Poulet DG » (Odoo écrivait
      « Nouveau 3 »).
    - Une note effacée sur un plat parti (champ vidé, « Appliquer ») : le bon
      dit « Note retirée : sans glaçon ».
    - « Ignorer » (ou la croix) ne change plus rien : ni la note du plat, ni
      la note générale, ni la ligne. Pour effacer une note : vider le champ
      et toucher « Appliquer ».
    - « Note au client » s'ouvre sur une ligne déjà envoyée (elle plantait)
      et ne coupe jamais la ligne : elle ne va pas en cuisine.
    - Une note générale tapée seule est imprimée, en un exemplaire, sur les
      imprimantes qui ont déjà reçu un plat de la table (ou qui en reçoivent
      un dans le même envoi) ; sur toutes si aucune n'en a reçu, pour ne pas
      la perdre. Elle reste rappelée en bas des bons qui portent de nouveaux
      plats, comme dans Odoo. Sur « J'envoie » et dans « Envoyé : … », elle
      s'appelle « Note générale » (plus « Message »).
    - La note générale est une consigne pour la cuisine : elle ne figure
      plus sur l'addition, le ticket ni l'écran tourné vers le client ; la
      note au client, si.
  - **Limites.** Rien n'a été essayé sur une vraie imprimante (les tests
    simulent les imprimantes Epson) : avec 3 exemplaires, « J'envoie » prend
    un peu plus de temps. Sur une table sans aucun plat, « Note générale »
    reste grisée (règle d'Odoo). Sans aucune imprimante de préparation, la
    caisse dit toujours « Envoyé » (comportement de la spécification,
    REST-02 : l'envoi est enregistré). Hors connexion, une note posée sur une
    ligne en partie envoyée est enregistrée avec la synchronisation
    suivante, qui peut noter l'unité coupée comme une saisie.
  - Tests : `TestToursBons` (exemplaires, rendu en erreur, notification de
    panne), `TestToursNotes` (12 tours : coupure, coupure après
    enregistrement, note puis +1, « Ignorer » en trois cas, note au client,
    note générale seule, libellé, note retirée, addition et écran du client,
    bon en français), `TestImpression` (réglage) ; recette R107 à R109.
- **`aite_pos_restaurant` 18.0.1.0.14 — les familles de la carte : une
  imprimante par poste et l'addition groupée par famille** (demandes du
  restaurant de Douala : « quand le serveur touche Envoyer, ça imprime
  directement sur chaque imprimante selon son type : chaud, froid, bar,
  pizza et autre » et « au niveau de la facture, grouper les produits par
  famille de produits »). `aite_resto_carte_messager` 18.0.1.3.6.
  - **Le routage par famille (déjà dans Odoo, vérifié).** Chaque plat va
    aux imprimantes dont une famille cochée est la sienne ou une famille
    parente : cocher « Bar » couvre Vins > Vins blancs (code d'Odoo :
    `ProductProduct.parentPosCategIds`, prouvé par `AiteFamilleParenteTour`,
    vert avant comme après).
  - **L'imprimante « Autre » (gérant).** Nouvelle case sur l'imprimante
    de préparation : **« Prend tout ce qu'aucune autre imprimante ne
    prend »**, avec sa phrase « ce qui va se passer ». Un plat dont aucune
    autre imprimante de la caisse ne prend la famille, ou sans famille,
    part sur cette imprimante (en plus des familles qui y sont cochées) :
    il n'est jamais perdu. Les annulations et la note générale suivent la
    même règle. **Au plus une imprimante « Autre » par caisse** : une
    seconde est refusée (« La caisse « Restaurant » ne peut avoir qu'une
    seule imprimante « Autre » … »). Les N exemplaires et l'alerte unique
    de panne (18.0.1.0.13) s'appliquent aussi à elle. Le pourboire et la
    remise globale ne partent jamais en préparation. Sur « J'envoie », les
    plats sans famille sont comptés sous « Sans famille ».
  - **Les familles orphelines.** Tant que la caisse n'a pas d'imprimante
    « Autre », le formulaire de chaque imprimante et les réglages de la
    caisse (sous « Imprimantes de préparation ») affichent un cadre orange :
    « Ces familles de la carte ne sont prises par aucune imprimante :
    Desserts, Pizzas & burgers / Pastas. 2 produits sans famille (…). Leurs
    plats ne sortiront sur aucun bon de préparation… ». Une famille sans
    produit en vente n'est jamais signalée ; une famille dont aucune
    sous-famille n'est prise est nommée au plus haut niveau.
  - **Envoi direct aux Epson en Wi-Fi.** `aite_pos_restaurant` dépend
    maintenant de `pos_epson_printer` (module Community d'Odoo, installé
    d'office avec le Point de Vente, mais rien ne garantissait sa présence) :
    type « Utiliser une imprimante Epson » et adresse IP sur l'imprimante.
    La dépendance est portée par la caisse du restaurant (et non par le
    chapeau `aite_house_restaurant`) : c'est elle qui imprime les bons et
    ses tests utilisent des imprimantes Epson. « J'envoie » envoie le bon à
    l'imprimante par une requête ePOS directe depuis la tablette, **sans
    fenêtre ni aperçu** (`AiteEpsonDirectTour`). L'adresse utilisée est
    `<protocole de la page>//<IP>/cgi-bin/epos/service.cgi` : si Odoo est
    servi en **https**, activer le SSL/ePOS sur l'imprimante et accepter
    une fois son certificat sur chaque tablette (https://<IP>) — voir le
    guide, §2.4. Une imprimante restée au type « IoT Box » sans boîtier ne
    reçoit rien : alerte « Bon non imprimé ».
  - **L'addition groupée (réglage de la caisse).** « Grouper les produits
    par famille sur l'addition et le ticket » (bloc Restaurant des
    réglages, sous les réglages du mode ; décoché d'office, coché par la
    graine du restaurant et une fois par la carte Le Messager — un client
    qui le décoche garde son choix, registre `elements_poses`). Coché :
    l'addition (« Addition », y compris la fenêtre des additions d'une
    table divisée), le ticket final et sa réimpression rangent les lignes
    sous leur famille de niveau 1 (la racine de la première famille de
    caisse du produit), dans l'ordre de la caisse (séquence), chaque
    famille suivie de « Sous-total Plats : 14 000 FCFA » (somme des
    montants imprimés des lignes, donc TTC comme elles). Les produits sans
    famille sont sous **« Autres »**, avec leur sous-total ; le pourboire,
    la remise globale et les récompenses viennent ensuite, **sans rubrique
    ni sous-total**, juste avant le total : ce ne sont pas des produits de
    la carte (un « Sous-total Autres : -150 FCFA » ne voulait rien dire), et
    la somme des sous-totaux et de ces lignes reste égale au total. À
    séquence égale, les familles suivent leur nom, comme dans Odoo. Une remise sur une
    ligne reste dans la ligne ; un produit rendu (ligne négative) reste dans
    sa famille et diminue son sous-total ; un élément de menu reste avec son
    menu. Le total, les taxes, les paiements, « Partagée en N parts
    égales » et la note au client sont inchangés. Décoché : le ticket
    d'Odoo, inchangé.
  - **Corrections après relecture (même version).**
    - Le cadre orange des familles orphelines suit la saisie sur le
      formulaire de l'imprimante : il ne disparaît plus dès qu'on coche une
      famille avant d'enregistrer (calcul avec les valeurs du formulaire).
    - L'imprimante « Autre » n'agit qu'au **service à table contrôlé** (hors
      de ce mode, la caisse garde le routage d'Odoo). Sur une autre caisse,
      le cadre orange reste affiché malgré l'« Autre », et le dit ; la phrase
      de la case le précise.
    - Une caisse aux familles restreintes (« Restreindre les catégories ») ne
      signale que les familles qu'elle vend.
    - Ne partent jamais seules sur « Autre » : le pourboire, la remise
      globale, la remise d'un programme de fidélité ou de promotion
      (pos_loyalty), et la ligne mère d'un menu (elle ne sort que là où sa
      famille est cochée, comme dans Odoo ; ses éléments partent chacun sur
      leur poste). Un produit offert part en préparation.
    - Odoo servi en https : l'alerte « Bon non imprimé » d'une Epson ajoute
      « ouvrez une fois https://<IP> dans le navigateur et acceptez le
      certificat de l'imprimante ».
    - La phrase du réglage d'addition dit que le ticket final ne sort au
      paiement que si « Impression automatique du reçu » est coché (avec une
      imprimante de tickets) — l'écran « Paiement réussi » étant sauté au
      service à table contrôlé —, sinon il se réimprime depuis Commandes. La
      carte ne coche pas ce réglage : elle ne pose pas d'imprimante de tickets,
      et sans elle chaque paiement ouvrirait la fenêtre d'impression du
      navigateur. À régler avec le client quand l'imprimante de caisse est là.
  - **Non fait (non demandé) :** la facture comptable (`account.move`
    imprimée depuis la caisse) n'est pas groupée ; c'est possible dans un
    lot suivant (rapport de facture hérité, sections par famille).
  - **Limites.** Rien n'a été essayé sur une vraie imprimante ni sur une
    vraie tablette en https (requêtes ePOS interceptées dans les tests). Le
    regroupement du ticket ne s'applique qu'au service à table contrôlé. Sur
    l'addition, un produit est rangé sous sa famille de niveau 1 (une crêpe
    de « Pizzas & burgers » y reste, même si elle part sur l'imprimante
    Froid). Le paramètre `point_of_sale.use_lna` (envoi en http aux
    imprimantes depuis une page https) n'est pas utilisé. Avec une
    imprimante « Autre », tout plat compte comme « à préparer » pour Odoo ;
    un pourboire saisi avant « J'envoie » est marqué envoyé, sans être
    imprimé.
  - Tests : `TestToursFamilles` (famille parente, imprimante « Autre »,
    Epson direct), `TestToursAdditionFamilles` (addition, ticket final et
    réimpression ; table divisée ; réglage décoché), `TestFamilles` (case,
    phrase, une seule « Autre », familles orphelines, dépendance Epson,
    réglage ; saisie en cours, caisse hors mode, familles restreintes,
    phrase du ticket final), `TestToursFamillesRelecture` (« Autre » seule
    sans famille, ordre des familles, règle « hors cuisine », conseil du
    certificat), `TestToursAdditionFamillesRelecture` (pourboire ni sur
    « Autre » ni dans « Autres ») ; carte :
    `TestCarteDuClient.test_addition_groupee_*` ; recette R110 à R112.
    `AiteEpsonDirectTour` et `AiteFamilleParenteTour` sont des
    vérifications de non-régression (le code d'Odoo le faisait déjà).

- **Restaurant Le Messager — la carte finale, en deux livraisons (14/12/2026)**
  (demande : « une version avec les données de test et une version sans,
  que j'installe directement comme module ; installer une fois installe
  tout, y compris les tableaux de bord »).
  - **Production : `aite_resto_messager` 18.0.1.0.0.** Sur une **base neuve
    créée sans données de démonstration** (pays Cameroun, français), Apps →
    Mettre à jour la liste → activer « AITE — Restaurant Le Messager (carte
    finale, tout installer) ». Ce seul module installe la suite restaurant
    (`aite_house_restaurant`) et les quatre tableaux de bord
    (`aite_direction_dashboard` → Stock, Achats, analyse de la caisse,
    ardoise ; jamais l'hôtel), puis pose une fois : la société « Restaurant
    Le Messager » (si nom par défaut), la caisse « Restaurant » au service
    à table contrôlé avec une salle de 12 tables (configuration de départ, à
    ajuster), l'addition groupée par famille, 41 familles et catégories,
    **199 produits** aux prix du menu final en FCFA sans taxe (193 du menu +
    6 repris de l'ancien fichier Excel, notés « à confirmer » ; la Salade au
    thon, sans prix, à 0 F hors caisse), les **8 bières 65 cl à 2 000 F**
    (Kadji, 33 Export, Castel, Booster Gin, Booster Mangue, Booster Zombie,
    Castle, Doppel), les choix sans supplément (accompagnement, cuisson,
    parfum, saveur), 56 boissons suivies en stock en coût moyen **sans
    coût** (« Prix d'achat à saisir »). **Aucune donnée fictive** : ni
    équipe, ni compte, ni stock, ni vente. Avant la première ouverture de la
    caisse, le manager donne un « Niveau en caisse » (et donc un code) à
    chaque personne de l'équipe (Employés) ; sinon la caisse dit « Personne
    n'a encore de code de caisse… ».
  - **Données de test : `aite_resto_messager_demo` 18.0.1.0.0.** La même
    chose, plus une équipe fictive à codes (serveurs 1001 à 1003,
    caissières 2001-2002, chef de salle 3001, manager 4001), trois comptes
    `caisse`, `manager`, `chef` (mot de passe = identifiant), coûts et stock
    de départ fictifs des boissons, trois fournisseurs fictifs et quatre
    achats, six journées de caisse (60 ventes, une ardoise), un inventaire
    avec coulage : Direction, Achats, Stock & Inventaire et analyse de la
    caisse affichent des chiffres. Une seule société reçoit ces données.
  - **La carte appartient au client** (même règle que
    `aite_resto_carte_messager` 18.0.1.3.5) : une mise à niveau ou le menu
    Point de Vente → Configuration → « Poser la carte Le Messager » ne
    modifie aucun produit existant, ne fait revenir rien de ce qui a été
    archivé ou supprimé, **ne crée jamais de caisse, de journal ni de mode
    de paiement** (même si « Service à table contrôlé » a été décoché), ne
    renomme la société qu'à la première pose et jamais en doublon ; le menu
    n'agit que dans les sociétés de l'utilisateur ; un produit qui existait
    sous le même nom est gardé et signalé dans le bilan s'il a un autre prix.
  - **Jamais avec l'ancienne carte de démonstration**
    `aite_resto_carte_messager` (inchangée) : refus avant tout chargement,
    dans les deux sens et quand les deux sont demandées ensemble
    (`excludes` du manifeste, message en français).
  - **Corrections trouvées à l'essai :** `aite_stock_dashboard` 18.0.1.1.6
    ne liste plus que les articles suivis en stock (`is_storable`) : un plat
    vendu en caisse n'apparaît plus comme « rupture » (13 fausses ruptures
    sur la base de test) ; `aite_pos_restaurant` 18.0.1.0.15 dit quoi faire
    quand personne n'a encore de code de caisse.
  - **Points à confirmer par le client** : `CARTE_FINALE_a_confirmer.md`
    (livré avec les zips) — 20 points dont l'orthographe « Booster Zombie »
    et « Doppel », le prix du Maison Castel blanc (200 000 F sur le menu),
    les tailles du bar et de la sole, les lignes surlignées en rouge du menu
    (grillades, packs, miel, Grenadine, Schweppes, Iced Spanish latte), le
    doublon possible « Gambas » / « Grillé de gambas », les 6 produits
    repris de l'Excel ; écarts de prix Excel / menu (le menu gagne).
  - Tests : `TestCarteFinale`, `TestCarteDuClient`, `TestGardeFou`,
    `TestRevueLivraison` (aite_resto_messager), `TestDonneesDeTest`
    (aite_resto_messager_demo), `TestArticlesNonSuivis`
    (aite_stock_dashboard), `TestOuvertureFermeture.test_personne_n_a_de_code`
    (aite_pos_restaurant).

- **Restaurant Le Messager — le plan réel de la salle (63 tables en
  7 blocs), écrans de cuisine, serveur au plus simple (16/12/2026)**
  (demandes du client : le plan de sa salle, dessiné par lui — 63 tables ;
  « que la gestion et l'utilisation soient le plus simple possible, surtout
  pour les serveurs » ; « configurer directement les catégories pour les
  écrans de cuisine » — son serveur est en Odoo Enterprise : Chaud, Pizza,
  Froid, Bar).
  Modules : `aite_resto_messager` 18.0.1.0.1 → **18.0.1.0.2**,
  `aite_resto_messager_demo` 18.0.1.0.1 → **18.0.1.0.2** (même contenu,
  suit la carte), `aite_pos_restaurant` 18.0.1.0.16 → **18.0.1.0.17**.
  - **La salle : UNE salle « Salle », 63 tables en 7 blocs, chacune à la
    place que le client a dessinée.** Il n'y a plus de grille de tables
    rangées par numéro (une première version de ce travail posait 81 tables
    en grille : elle est retirée en entier, et aucune reprise depuis ces
    81 tables n'est prévue — la base du client est restée à la salle de
    12 tables). Les blocs, vus de la tablette, l'entrée du public en haut :
    - **Hall 1**, tables 5 à 17 : la colonne de gauche, la 17 en haut, la 5
      en bas ;
    - **Hall 2**, tables 22 à 34 : la colonne de droite, la 34 en haut, la
      22 en bas ;
    - **À emporter**, 300 à 304 : en haut au centre, de gauche à droite ;
    - **VIP 1**, 200 à 211 : trois rangées de quatre (211 210 209 208 /
      207 206 205 204 / 203 202 201 200) ;
    - **Bridge**, 18 à 21 : au centre (18 19 / 21 20) ;
    - **VIP 2**, 100 à 111 : trois rangées de quatre (111 110 109 108 /
      107 106 105 104 / 103 102 101 100) ;
    - **Comptoir**, 1 à 4 : la rangée du bas (4 3 2 1).
    **Depuis la 18.0.1.0.4 (18/12/2026), il n'y a plus de table 13** : aux
    mêmes places, Hall 1 18 à 14 puis 12 à 5, Bridge 19 20 / 22 21, Hall 2
    35 à 23 (voir « Corrections après livraison ») ; les numéros cités
    ci-dessus et ci-dessous pour les halls et le Bridge sont ceux de la
    18.0.1.0.2. **Depuis la 18.0.1.0.5 (18/12/2026), les tables à emporter
    ont leur propre salle** « À emporter », 300 à 329 : le bloc « À
    emporter » et son nom quittent la salle « Salle », qui garde 58 tables
    en 6 blocs (voir « Corrections après livraison »). **Depuis la
    18.0.1.0.6 (demandes du 18/12/2026), « Salle » a 47 tables** (VIP 1
    205 204 / 203 202 / 201 200, VIP 2 106 105 / 104 103 102 / 101 100,
    tables 107 à 111 et 206 à 211 archivées, un espace après chaque groupe
    de 6 tables dans les halls) **et « À emporter » 40 tables, 300 à 339**
    (entrée « nouveau plan de la salle » des « Corrections après
    livraison »). **Depuis la 18.0.1.0.9 (deux dessins du client du
    19/12/2026, « la disposition finale des tables »), « Salle » a 57
    tables** : VIP 1 210 209 208 207 / 206 205 204 / 203 202 201 200 (un
    espace plus grand avant la rangée du bas), VIP 2 111 110 109 108 / 107
    106 105 104 / 103 102 101 100 ; les tables 107 à 111 et 206 à 210 sont
    réactivées (mêmes enregistrements), seule la 211 reste archivée (entrée
    « les VIP de la disposition finale » des « Corrections après
    livraison »).
    Le plan est dans `models/plan_salle.py` (place et taille de chaque
    table ; depuis la 18.0.1.0.6 : 150 × 40 pixels dans les halls, 150 × 46
    au centre — VIP, Bridge, Comptoir —, 112 × 105 dans la salle « À
    emporter »). Places : Hall 4, VIP 2, Bridge 2, Comptoir 1, À emporter 1 —
    **hypothèse à confirmer par le client**. Le plan se retouche dans Point
    de Vente → Configuration → Plans de salle.
  - **Les noms des blocs sont écrits sur le plan** (« HALL 1 », « VIP 1 »,
    « BRIDGE », « VIP 2 », « HALL 2 », « COMPTOIR », « À EMPORTER », et
    « ▲ ENTRÉE DU PUBLIC » en haut) : c'est l'image de fond de la salle
    (`data/fond_salle.png`, 1 016 × 621 pixels, transparente, fabriquée par
    `data/fabriquer_fond_salle.py` à partir du plan — à rejouer si le plan
    change). Odoo affiche cette image à sa taille, en haut à gauche, et la
    fait défiler avec les tables : chaque nom reste au-dessus de son bloc.
    Elle est posée seulement si la salle n'a pas d'image : **une image mise
    par le client n'est jamais remplacée** (la notification le dit, les
    noms n'y sont alors pas écrits). Dans la liste du téléphone (et,
    jusqu'à `aite_pos_restaurant` 18.0.1.0.18, d'une tablette tenue en
    portrait ou de moins de 992 pixels de large), Odoo n'affiche pas
    l'image : les tables y sont rangées par numéro, sans nom de bloc. Depuis
    la 18.0.1.0.19, une tablette garde le plan dessiné, mis à l'échelle de
    son écran, l'image avec (voir « Corrections après livraison »).
  - **Mesuré dans Chrome, sur les deux versions d'Odoo 18** (mêmes
    chiffres) : en 1 024 × 768 (zone du plan 1 024 × 633) et en 1 280 × 800
    (zone 1 280 × 665), les 63 tables sont entièrement visibles, sans
    défilement et sans chevauchement. À 1 280 pixels de large, le plan
    reste calé à gauche (il n'est pas centré : voir « Choix »). En
    1 280 × 650 (zone 1 280 × 515), le plan fait 621 pixels de haut : il
    défile de haut en bas ; 49 tables sont entièrement visibles sans
    toucher l'écran, le bas dépasse (Comptoir 1 à 4, tables 5, 6, 7 et 22,
    23, 24, rangée 103 à 100 du VIP 2). Petits écrans (liste) : 63 cartes à
    800 × 1 280, toutes visibles ; à 390 × 844, 40 cartes visibles, la
    liste défile jusqu'à la 304.
  - **Mise à niveau d'une base qui avait la salle de 12 tables**
    (18.0.1.0.1, trois rangées de quatre) : la salle passe au plan réel,
    une fois. Une table 1 à 12 restée exactement telle que le module
    l'avait posée prend la place et la taille du plan — **même si une
    addition y est ouverte** : l'addition reste sur la table, la
    notification nomme la table. Toutes les autres tables du plan sont
    créées si leur numéro n'existe nulle part dans la caisse (jamais deux
    tables du même numéro). Une table que le client a déplacée,
    redimensionnée, renumérotée, archivée, rangée dans une autre salle ou
    supprimée n'est ni modifiée ni recréée : la notification la nomme, à
    lui de la replacer (une table restée à son ancienne place peut
    recouvrir une table du plan). Si le client a ajouté une salle à la
    caisse (« Bar », « Terrasse »), les tables vont dans la salle qui porte
    les tables du plan, pas dans la sienne — même quand la sienne passe
    devant dans l'ordre d'Odoo. Rejouer la mise à niveau ne change plus
    rien : ensuite la salle est au client, une table supprimée ne revient
    pas. **Fermer les caisses avant de mettre à niveau, recharger la caisse
    sur chaque tablette après** (la caisse lit les tables à son
    chargement).
  - **Écrans de cuisine (Odoo Enterprise).** À la pose de la carte, si
    l'application « Écran de cuisine » (`pos_preparation_display`) est
    installée, les quatre écrans **Chaud** (15 familles), **Pizza** (1),
    **Froid** (8) et **Bar** (17 : toutes les boissons) sont créés une fois
    pour la caisse « Restaurant », chaque famille et chaque sous-famille
    cochée sur UN écran (y compris une sous-famille ajoutée par le client
    sous une famille de la carte). Rien d'existant n'est modifié : un écran
    de ce nom déjà là est gardé tel quel, un écran supprimé ne revient pas,
    un autre écran qui reçoit déjà la caisse est signalé (« un plat peut
    s'y afficher en double »). Quand un écran du même nom est gardé tel
    quel, la notification dit aussi **quelles familles de ce poste ne sont
    cochées sur aucun écran de la caisse** (elles n'arriveraient nulle
    part) : à cocher à la main ; et elle nomme un écran qui n'a aucune
    famille cochée (selon la version d'Odoo, un tel écran peut recevoir
    toutes les familles : à vérifier devant l'écran). Si l'application est
    installée après la carte, les écrans sont créés à la fin de son
    installation ; sinon le menu Point de Vente → Configuration → « Poser
    la carte Le Messager » les crée. Sur Odoo Community, aucun écran n'est
    créé et la notification le dit : les imprimantes de préparation restent
    la solution. Avec les écrans, les imprimantes deviennent facultatives
    (avec les deux, un plat sort sur l'écran ET sur papier).
    **NON ESSAYÉ SUR ODOO ENTERPRISE** : les sources d'Enterprise n'étaient
    pas disponibles. Le code lit les champs du modèle installé et ne crée
    rien s'il n'y trouve pas le nom, le lien vers la caisse et les
    familles, ou s'il y trouve un champ obligatoire inconnu ; il a été
    essayé avec un module factice du même nom
    (`tests/restaurant/factice_enterprise/`, jamais livré). Voir
    « À vérifier chez le client » ci-dessous.
  - **Le serveur au plus simple** (`aite_pos_restaurant` 18.0.1.0.17, pour
    toute caisse au service à table contrôlé) : le numéro de chaque table
    est gros (27 pixels au lieu de 17) ; **une table basse et large**
    (moins de 56 pixels de haut, au moins 120 de large : toutes celles du
    plan du Messager) écrit sur UNE ligne son numéro, sa durée et, à
    droite, la pastille rouge — sur deux lignes ils ne tenaient pas dans
    41 pixels ; le numéro d'une table ouverte y fait 24 pixels, la durée
    12,8, la pastille 24 ; mesuré sur les deux versions : tout reste dans
    la table, rien ne se recouvre, rien n'est coupé, jusqu'à « 10 h 06 »
    sur une table de 150 pixels et « 1 h 16 » avec une pastille « 12 » sur
    une table de 120 (il reste alors environ 1 pixel) ; les autres tables
    (plus hautes ou plus étroites) gardent l'affichage sur deux lignes ;
    avec une seule salle, la rangée du bouton « Salle » disparaît et rend
    66 pixels au plan (elle revient d'elle-même avec une deuxième salle) ;
    la légende tient sur une ligne à 1 024 pixels ; sur petit écran
    (téléphone ; jusqu'en 18.0.1.0.18, aussi une tablette tenue en
    portrait), où Odoo remplace le plan par
    une liste, les cartes sont compactes (environ 66 pixels au lieu de
    120) ; le bouton de la barre s'appelle « Table » (un Odoo 18 d'avant le
    printemps 2025 écrivait « Tableau ») et la fenêtre du numéro propose
    « Ouvrir » au lieu de « Sauter » ; « J'envoie » reste écrit sur le
    bouton d'envoi même quand la commande touche plus de deux familles — il
    porte alors un seul compteur, le nombre d'articles à envoyer (le mot et
    quatre compteurs ne tenaient pas dans le bouton d'une tablette de
    1 024 pixels : vu à l'essai, corrigé) ; avec une ou deux familles, le
    compteur de chaque famille reste, et le détail par famille est toujours
    dit par « Envoyé : … ». Aucune règle ne change : codes, table d'un
    collègue, annulations, encaissement.
  - **Choix faits à la place du client, à lui de dire s'il veut autre
    chose** : les places par bloc (ci-dessus) ; le plan calé à gauche à
    1 280 pixels de large (le centrer aurait demandé de décaler aussi
    l'image des noms et le déplacement des tables à la main : trop risqué
    pour le gain) ; les noms des blocs en capitales grises de 12 pixels,
    nets sur un écran ordinaire, un peu moins nets sur un écran à haute
    densité (l'image est dessinée à 1 pixel par pixel de plan, Odoo ne
    sait pas afficher une image plus fine à cette taille) ; une table
    d'origine qui a une addition ouverte est replacée tout de suite.
  - **Consignes de mise en service** : la tablette se tient en paysage ou
    en portrait (depuis la 18.0.1.0.19, le plan dessiné est mis à
    l'échelle de l'écran ; le paysage donne les plus grandes tables : sur la
    tablette du Messager, 91 × 31 points en paysage contre 71 × 24 en
    portrait) ; toucher l'écran une fois (la phrase du haut ou un endroit
    vide) met la caisse en plein écran ; seul
    un téléphone affiche la liste par numéro, sans les blocs ; un serveur **touche sa
    table** (6 touchers avant le premier produit : la table, 4 chiffres, le
    nombre de personnes) ; le bouton « Table » de la barre, pour taper le
    numéro (« 207 », « Ouvrir »), est un secours — un numéro hors plan (95)
    ouvrirait une table à ce nom.
  - **À vérifier chez le client, sur son Odoo Enterprise, avant le premier
    service** : (1) Applications : « Écran de cuisine » installé ; (2)
    exactement quatre écrans pour la caisse « Restaurant », chacun avec ses
    étapes et ses familles, aucun autre écran sur cette caisse ; (3) table
    105 : un Poulet DG, une pizza, une salade, une Castel, « J'envoie » —
    chaque plat une fois, sur son écran, avec le numéro de table ; (4)
    second envoi, note cuisine, note générale : seuls les changements
    arrivent ; (5) **annulation d'UNE ligne déjà envoyée** (code du chef de
    salle) : le plat disparaît-il de l'écran tout de suite, au « J'envoie »
    suivant, ou jamais ? — c'est le seul chemin de la caisse qui ne passe
    pas par la fonction d'envoi standard d'Odoo (il imprime son bon
    d'annulation lui-même) ; il n'a pas été modifié faute de pouvoir
    l'essayer ; (6) annulation d'une table entière, table déplacée, tables
    réunies, addition divisée ; (7) écran éteint ou tablette hors réseau au
    moment de « J'envoie » : la caisse dit « Envoyé » d'après ses
    imprimantes, elle ne sait rien de l'écran ; (8) une famille créée plus
    tard par le client est à cocher à la main sur un écran.
  - **Non essayé** : Odoo Enterprise (rien) ; une tablette réelle (les
    tailles sont des fenêtres de Chrome ; la précision du doigt sur des
    tables de 41 pixels de haut, espacées de 4 à 6 pixels, n'est pas
    mesurée) ; la caisse en plein écran sur la tablette du client, et la
    hauteur réellement laissée au plan par son navigateur (en dessous de
    633 pixels de zone, le bas du plan défile) ; un téléphone réel — sur
    l'Odoo du client, l'écran de commande déborde à droite à 390 pixels de
    large (défaut d'Odoo corrigé dans les versions récentes) : pas de
    téléphone pour les serveurs tant que le serveur n'est pas mis à jour.
  - **Le menu « Poser la carte Le Messager » n'apparaissait chez personne**
    (trouvé à la vérification finale du 16/12/2026, corrigé dans
    `aite_resto_messager` 18.0.1.0.2) : ni le manager ni l'administrateur
    ne le voyaient dans Point de Vente → Configuration. Odoo masque un menu
    dont l'action vise un modèle que l'utilisateur ne peut pas lire, et le
    modèle de la carte n'a aucun droit d'accès (défaut présent depuis la
    première livraison du module ; aucun test ne regardait si le menu était
    visible). L'action vise désormais la caisse : le manager du point de
    vente voit le menu et le joue, une caissière ne le voit pas (test
    `test_menu_poser_la_carte_visible_et_jouable_par_le_manager`). Ce menu
    est celui que nomme la notification des écrans de cuisine : sans cette
    correction, seule une mise à niveau du module rejouait la pose.
  - Tests : `TestSalle`, `TestEcransCuisine` (aite_resto_messager),
    `TestToursUneSalle` (aite_pos_restaurant, trois tours dont
    `AiteTableBasseTour` : la table basse, mesurée dans le navigateur),
    `tests/restaurant/test_messager_logic.py` (sans Odoo : le plan est
    celui du client, aucune table n'en recouvre une autre, tout tient en
    1 024 × 633, chaque nom de bloc est au-dessus de son bloc et ne touche
    aucune table), `TestEcransCuisineFactice` (module d'essai, jamais
    livré).
    Résultats du 16/12/2026, bases neuves : sur l'Odoo 18 du client (mars
    2025), les dix modules du lot : 697 tests, 5 échecs et 1 erreur — les
    échecs déjà connus avant ce travail, aucun nouveau ; sur les deux
    versions d'Odoo 18, `aite_resto_messager` en entier, le module factice
    et les tours du plan de salle : 67 tests, 0 échec ; sans Odoo
    (`tests/restaurant`) : 56 tests, 0 échec. La suite des dix modules n'a
    pas été rejouée sur l'Odoo 18 récent après ce changement seul ; elle
    l'a été ensuite avec les groupes (voir « État final du 16/12/2026 »
    dans la note suivante).
    Joués en vrai sur les deux versions : une base neuve (63 tables, les
    bons numéros, aucun doublon, aucun chevauchement, l'image des noms
    posée) ; la mise à niveau d'une base 18.0.1.0.1 aux 12 tables intactes
    (51 tables créées, 12 replacées, 63 tables au plan, une seconde mise à
    niveau ne change rien) ; la même avec une table déplacée, une agrandie,
    une archivée, une supprimée, une renumérotée et deux additions
    ouvertes (les tables du client et les additions inchangées, aucun
    numéro en double, la notification nomme chaque table) ; le serveur 1001 qui ouvre la table
    105, ajoute une pizza et envoie ; le bouton « Table » avec 207.

- **Restaurant Le Messager — deux groupes sur une même table, deux
  additions (16/12/2026)**
  (demande du client : « sur une table, deux groupes qui consomment et
  peuvent avoir deux factures séparées » ; et toujours : le plus simple
  possible pour les serveurs.)
  Modules : `aite_pos_restaurant` **18.0.1.0.17** et `aite_resto_messager`
  / `aite_resto_messager_demo` **18.0.1.0.2** — versions inchangées : elles
  n'ont pas encore été livrées au client.
  - **La fonction.** Les deux groupes sont séparés dès la commande. Le
    premier groupe est la table elle-même (« 12 ») ; le serveur ouvre le
    second par **Actions → Nouveau groupe à cette table** (2 touches depuis
    l'écran de la table). La caisse ne pose aucune question : elle ouvre
    l'écran de commande de « Table 12B » et dit « Nouveau groupe : table
    12B. Saisissez sa commande. » Viennent ensuite « 12C » et « 12D » :
    quatre groupes au plus par table. Chaque groupe a ses commandes, ses
    bons de préparation (« Table 12B » en tête), son addition et son
    paiement. Sur le plan, la table porte une pastille sombre « ×2 »
    (« ×3 », « ×4 ») ; la couleur et la durée sont celles du groupe ouvert
    le plus ancien ; la pastille rouge compte aussi les produits pas encore
    envoyés des groupes. La table ne redevient grise que quand tous ses
    groupes sont payés.
  - **Choisir le groupe.** Toucher une table qui a plusieurs groupes
    ouverts ouvre, après le code, la fenêtre « Table 12 — quel groupe ? » :
    un gros bouton par groupe (son nom, son nombre d'articles, son montant,
    ses deux premiers produits) et « Retour ». Une table à un seul groupe
    s'ouvre comme avant, sans fenêtre — même si c'est « 12B » qui reste.
    Depuis l'écran de commande, le bouton « Table » et le numéro ouvrent la
    même fenêtre.
  - **Les autres gestes.** « Addition » sur un groupe n'imprime que ce
    groupe, puis la caisse revient au plan. Un groupe ouvert par erreur,
    sans produit, disparaît en touchant « Plan » : rien n'est enregistré.
    « Annuler ce groupe » (le bouton « Annuler la table », avec ce nom
    sur un groupe) suit les mêmes règles : code d'un chef de salle et
    motif dès qu'un produit est envoyé ; seul le groupe est annulé, la
    table reste ouverte. « Déplacer
    ou réunir » : vers sa table, le groupe est réuni à l'addition de la
    table ; vers une table libre, il devient l'addition de cette table (la
    caisse demande les personnes) ; vers sa propre table déjà payée, la
    caisse dit « Ce groupe est déjà à la table 12. » Un groupe se divise
    comme une table.
  - **Le réglage.** Case « Plusieurs groupes sur une même table » de la
    caisse (Point de Vente → Configuration → Paramètres), décochée
    d'office : sans elle, rien ne change. `aite_resto_messager` la coche
    **une fois** sur la caisse « Restaurant », à l'installation comme à la
    mise à niveau, caisse ouverte ou non ; si le client la décoche, une
    mise à niveau ne la recoche pas. À la main, la case ne se change que
    caisse fermée. Décochée avec des groupes ouverts : le bouton
    disparaît, les groupes existants restent lisibles et encaissables.
  - **Touches** (table 1 + code 4), comptées par les tours et dans Chrome
    à 1 024 × 768 sur les deux versions d'Odoo : ouvrir un second groupe
    depuis l'écran de la table 2 ; depuis le plan 7, et 8 + n avec les
    produits et « J'envoie » ; revenir sur une table de deux groupes 6
    (5 pour une table simple) ; l'addition d'un groupe 7 sur tablette ;
    groupe ouvert par erreur 1 ; réunir un groupe à sa table 3 ; la
    caissière encaisse un groupe en 9 touches (8 pour une table simple).
    **Sur téléphone, l'addition d'un groupe demande 9 touches, pas 8**
    comme prévu : « Actions » est dans le volet du panier (« Panier » →
    « Actions » → « Addition »).
  - **Correction dans le même lot : le nom des parts de « Diviser
    l'addition ».** Pour nommer une part, Odoo regarde les noms ouverts
    dont « tout sauf le dernier caractère » vaut le numéro de la table :
    la table 13 ouverte comptait donc pour la table 1, et la première
    part de la table 1 s'appelait « 14 » (défaut d'Odoo, lu dans le code
    des deux versions ; le bon de cuisine aurait dit « Table 14 »). Le nom
    d'une part suit désormais la même règle que celui d'un groupe : « 1B »,
    puis « 1C »… ; la part d'un groupe « 4B » s'appelle « 4BB ». Aucun tour
    existant n'attendait un autre nom : aucun n'a été modifié.
  - **Écran de commande à 1 024 px** : quand la rangée « Addition »,
    « Client », « Note cuisine », « N personnes », « Actions » est trop
    large, elle passe sur deux lignes au lieu de glisser sous les produits
    (à 1 024 px, « Actions » était à moitié caché et ne se touchait pas —
    trouvé pendant l'essai, présent avant ce travail).
  - **La légende du plan** finit par « · ×2 : deux groupes » quand la case
    est cochée. Pour tenir sur une ligne à 1 024 px avec les 63 tables, le
    texte est court et la police de la légende suit la largeur de l'écran
    (13,1 px à 1 024 px, 14,4 px à partir de 1 125 px) : mesurée à 32 px
    de haut, une ligne, les 63 tables visibles sans défilement.
  - **Décisions prises à la place du client** (à lui dire) : (1) le second
    groupe ne demande pas les personnes et en compte 0 — si de nouvelles
    personnes s'assoient, le serveur corrige « N personnes » sur le premier
    groupe ; (2) le premier groupe garde le nom « 12 », sans mention
    « 1er groupe » sur ses bons ; (3) quatre groupes au plus ; (4) le
    groupe appartient au serveur de la table, aucun droit nouveau ; (5) un
    groupe vide n'est pas enregistré ; (6) chaque groupe a sa propre heure,
    le plan montre la plus ancienne ; (7) une pastille « ×2 », pas de table
    coupée en deux ; (8) « Addition » sur un groupe n'imprime que ce
    groupe ; (9) réunir = « Déplacer ou réunir » vers la table ; déplacer
    la table n'emporte pas ses autres groupes ; (10) une part née de
    « Diviser l'addition » ne se choisit pas en touchant la table (comme
    avant : par son onglet) ; (11) les tables à emporter 300 à 304
    acceptent aussi des groupes ; (12) la case est cochée même si la caisse
    est ouverte au moment de la mise à niveau.
  - **Limites.** Dans les rapports, « 12 » compte 1 table et ses
    personnes ; « 12B » compte ses articles et son montant, 0 table et
    0 personne : une table « 12 » annulée sans consommation dont le groupe
    « 12B » est encaissé compte 0 table. Un groupe n'est connu du serveur,
    donc des autres postes, qu'à son premier « J'envoie » (ou quand le
    serveur quitte son écran avec un produit saisi) : deux postes qui
    ouvrent un groupe sur la même table, le second avant ce premier envoi,
    créent deux « 12B » (vu à l'essai avec dix secondes d'écart ; la
    fenêtre montre les deux, et les deux bons disent « Table 12B »). Un
    poste qui n'a pas encore reçu le groupe d'un autre poste ouvre la table
    sans proposer le groupe, jusqu'à la synchronisation ; « Nouveau
    groupe » relit le serveur avant de nommer.
    Le nom « 12B » peut resservir dans la journée, une fois le premier
    « 12B » payé. Le pavé du bouton « Table » n'a que des chiffres : on n'y
    tape pas « 12B », on tape « 12 » et on choisit dans la fenêtre.
    L'onglet « 12B » est visible dans la barre du haut, comme les parts
    d'une table divisée. Sur l'Odoo du client, l'en-tête du ticket dit
    « Tableau 12B » ou « Table 12B » selon la traduction d'Odoo de cette
    version : le groupe a le même mot que les tables.
  - **Ce qui n'a pas été essayé** : Odoo Enterprise (rien : ni l'écran de
    cuisine, ni les autres modules « pos_ » d'Enterprise) ; une tablette,
    un téléphone et une imprimante réels (Chrome sur ordinateur, fenêtres
    de 1 024 × 768, 1 280 × 800 et 390 × 844 ; imprimantes simulées dans
    les tours, aperçu d'Odoo dans l'essai) ; deux postes en même temps
    sur un vrai réseau (le tour du poste en retard crée le groupe de
    l'autre poste par un appel au serveur) ; « Partager à parts égales »
    et l'ardoise sur un groupe ; le PDF du guide n'a pas été refait
    (`docs/guides/src/guide_restaurant/guide.html` est à jour).
  - **À vérifier chez le client, sur son Odoo Enterprise, avant le premier
    service** (aucun de ces points n'a pu être lu ici) :
    1. **L'écran de cuisine** : ce qu'il affiche pour une addition sans
       table. Ouvrir un second groupe « 12B », un produit, « J'envoie »,
       regarder la carte à l'écran : voit-on « 12B », ou seulement le
       numéro de suivi ? C'est le point bloquant : si le groupe n'est pas
       lisible en cuisine, il faut un petit module pont, écrit avec les
       sources Enterprise.
    2. Le même essai avec une part de « Diviser l'addition » et avec un
       numéro tapé (« 99 »).
    3. Après « réunir 12B dans 12 » : l'écran ne montre pas deux fois les
       plats.
    4. La liste des modules « pos_ » installés (Enterprise compris), pour
       savoir si l'un d'eux change l'ouverture d'une table, le déplacement
       d'une addition ou le plan.
    5. La date exacte de la version d'Odoo du client (14/03 ou
       19/03/2025).
    6. Le mot d'Odoo en tête du ticket sur cette version (« Table » ou
       « Tableau ») : le groupe a le même que les tables.
    7. À l'écran : la lisibilité de « ×2 » sur le plan de 63 tables et sur
       téléphone ; la légende sur une ligne à 1 024 px ; le passage de la
       fenêtre du code à la fenêtre de choix, sans clignotement gênant.
    8. Le délai d'arrivée d'un groupe sur les autres postes : mesuré à la
       relecture dans Chrome, deux postes sur la même machine, entre
       0,4 et 2 secondes après la correction décrite plus bas ; à mesurer
       sur le réseau du restaurant.
  - **Mise à niveau** : fermer les caisses si possible, déposer les
    dossiers, redémarrer, Apps → **Mettre à niveau** `aite_pos_restaurant`
    (les modules qui en dépendent, dont `aite_resto_messager`, suivent) ;
    recharger la caisse sur chaque tablette. **Ne jamais mettre à niveau
    `aite_resto_messager` seul** : Odoo annonce un succès, mais la pose
    échoue (2 lignes d'erreur au journal, il reste 12 tables, la case des
    groupes n'existe pas) ; mettre ensuite à niveau `aite_pos_restaurant`
    répare tout (63 tables, case cochée, ventes intactes) — rejoué le
    16/12/2026 sur l'Odoo 18 du client. Joué en vrai sur les deux
    versions d'Odoo 18 : une base au code livré le 15/12
    (`aite_pos_restaurant` 18.0.1.0.16, `aite_resto_messager` 18.0.1.0.1,
    12 tables), une session de caisse ouverte, puis la mise à niveau :
    63 tables, la case cochée sur « Restaurant », la session toujours
    ouverte, 0 erreur au journal ; la case décochée à la main puis une
    seconde mise à niveau : elle reste décochée.
  - Tests : `TestGroupes`, `TestReglageGroupes` (16 tests Python),
    `TestToursGroupes` (24 tests, 25 tours), `TestToursGroupesBons`
    (2 tests, 2 tours, imprimantes simulées) dans `aite_pos_restaurant` ;
    `TestReglageGroupesTable` (4 tests) dans `aite_resto_messager` :
    46 tests nouveaux, dont 3 ajoutés à la relecture (voir plus bas).
    Aucun tour existant n'a été modifié. Un seul test
    existant a changé : `TestInstallation.test_l_ordre_des_reglages_du_restaurant`
    fige la liste des réglages du restaurant ; elle compte un réglage de
    plus (`aite_groupes_table`, après la vente sans table), et le test
    vérifie aussi qu'il n'est visible qu'au service à table contrôlé.
    Résultats du 16/12/2026 avant la relecture, bases neuves, les dix
    modules du lot, sur les deux versions d'Odoo 18 : sur l'Odoo 18 du
    client (mars 2025), 740 tests, 5 échecs et 1 erreur ; sur l'Odoo 18
    récent, 740 tests, 6 échecs et 1 erreur — les échecs déjà connus avant
    ce travail (697 tests avant, 43 nouveaux), aucun nouveau, aucun dans
    les tests des groupes. Sans Odoo (`tests/restaurant`) : 56 tests,
    0 échec.
    Relecture du 16/12/2026 : trois défauts trouvés et corrigés, chacun
    avec un test écrit d'abord (en échec avant la correction, vert après).
    (1) Un groupe dont un produit était saisi mais pas encore envoyé, relu
    de la mémoire du poste après un rechargement de la page, prenait
    1 personne : une fois envoyé, il comptait 1 table et 1 personne de
    trop dans les rapports. Il garde maintenant 0 personne
    (`static/src/models/pos_order.js`), test
    `test_groupe_recharge_avant_l_envoi`.
    (2) Le plan des autres postes ne montrait pas tout de suite un groupe
    créé ailleurs : le poste connaissait le groupe en moins d'une seconde,
    mais « ×2 » et la pastille rouge du groupe n'apparaissaient qu'au tic
    suivant du plan, jusqu'à 30 secondes plus tard sur l'Odoo du client.
    Le plan est maintenant redessiné après chaque lecture des additions
    des autres postes (`static/src/overrides/devices_synchronisation.js`),
    test `test_groupe_d_un_autre_poste_sur_le_plan`.
    (3) Après « Déplacer ou réunir » de deux additions déjà envoyées (un
    groupe dans sa table, mais aussi deux tables ordinaires), « J'envoie »
    affichait « -1 » : la cuisine recevait un bon « annulé » faux, puis le
    même produit une seconde fois. Défaut de la réunion de l'Odoo 18 du
    client (mars 2025), corrigé depuis par Odoo ; les groupes rendent la
    réunion plus fréquente. La caisse remet maintenant la bonne marque sur
    les produits versés avant d'enregistrer (`aiteMarquerLesProduitsVerses`
    dans `static/src/store/pos_store.js`, sans effet sur l'Odoo récent),
    test `test_reunir_un_groupe_n_envoie_rien`.
    **État final du 16/12/2026**, code complet, bases neuves, les dix
    modules du lot : sur l'Odoo 18 du client (mars 2025), 743 tests,
    5 échecs et 1 erreur ; sur l'Odoo 18 récent, 743 tests, 6 échecs et
    1 erreur — exactement les échecs déjà connus avant ce travail (697 tests
    avant, 46 nouveaux), aucun nouveau, aucun dans les tests des groupes.
    Module factice des écrans de cuisine, sur les deux versions : 15 tests,
    0 échec. Sans Odoo (`tests/restaurant`) : 56 tests, 0 échec. Base au
    code livré le 15/12 (12 tables, 60 ventes) puis mise à niveau de tous
    les modules AITE sur l'Odoo du client : 0 erreur, 63 tables, la case
    cochée, les 60 ventes inchangées, une seconde mise à niveau ne change
    rien.
    Joué en vrai dans Chrome sur les deux versions (base de démonstration
    neuve, 1 024 × 768) : le serveur 1001 ouvre la table 12, envoie, ouvre
    « 12B », envoie ; le plan montre « ×2 » ; la fenêtre de choix ;
    l'addition de « 12B » seule (« Table 12B ») ; la caissière 2001
    encaisse « 12B » puis « 12 » ; la table redevient libre ; sur le
    serveur, deux additions payées de 5 000 FCFA, « 12 » avec 2 personnes,
    « 12B » avec 0. Touches conformes à celles prévues, sauf l'addition
    sur téléphone (9). Table basse 304 (120 × 46) avec « 1 h 15 », la
    pastille rouge « 12 » et « ×2 » : rien ne se recouvre, tout reste dans
    la table (« ×2 » se range sous la durée). Sur téléphone (390 × 844) :
    « ×2 » au coin de la carte, la fenêtre de choix tient à l'écran
    (boutons de 356 × 96). 0 erreur de console venue des modules (un seul
    message : `/favicon.ico` introuvable sur l'Odoo du client, page de
    connexion) ; 0 ligne d'erreur au journal des serveurs.

### Corrections après livraison

- **`aite_pos_restaurant` 18.0.1.0.11 — « Addition » sur une table divisée**
  (constat du client, table 7B : « je ne vois que l'autre partie ») :
  « Addition » depuis l'origine, une part ou la part d'une part imprime
  toutes les additions encore ouvertes de la table, un ticket par addition,
  dans l'ordre de création ; sans imprimante, la fenêtre « Les additions de
  la table 7 » les empile (nom, total, ticket d'Odoo), avec le total des
  additions et « J'imprime les additions » (impression du navigateur, un
  ticket par page). Une addition payée n'y figure plus ; le groupe tient
  quand une part intermédiaire est payée et la caisse rechargée (nouveau
  champ « Table divisée », `aite_groupe_uuid`, posé à la division) ; une
  part portée sur une autre table devient l'addition de cette table ; une
  imprimante en panne en cours de route ne fait reprendre que les additions
  pas encore imprimées. Sans division, ou hors « service à table
  contrôlé », rien ne change. Tests : `TestToursAdditionPart` (5 tours, dont
  `AiteAdditionPartDeplaceeTour` et `AiteAdditionApresRechargementTour`) ;
  recette R105. Limites : une part divisée avant cette version, dont
  l'addition intermédiaire est payée et n'est plus sur le poste, n'a pas de
  groupe et n'est plus rattachée au reste de la table ; une part dont
  l'origine est payée garde un titre sans table (« Les additions 3B, 3C »).
  Hors de ce changement, signalé pour une livraison séparée : une mise à
  niveau avec le français actif et un mode « Cash » non traduit, utilisé par
  une session ouverte, échoue (`_aite_traduire_especes`) : fermer les
  caisses avant de « Mettre à niveau ».
- **`aite_resto_carte_messager` 18.0.1.3.5 — la carte appartient au client
  une fois posée** (avant l'envoi au client de l'Excel de ses produits à
  corriger puis à réimporter) : jusqu'en 18.0.1.3.4, chaque mise à niveau
  du module remettait nom, prix, coût, familles, catégories, notes, taxes
  vidées, présence en caisse et réactivation, et retirait de la caisse tout
  produit ajouté par le client dans les familles de la carte. Désormais, la
  carte de démonstration n'est posée qu'une fois ; une mise à niveau — et le
  menu « Poser la carte Le Messager », qui suit la même règle — ne modifie
  plus aucun produit, aucune famille, catégorie (nom, place, méthode de coût)
  ni valeur d'accompagnement existante, ne retire rien de la caisse et ne
  crée que ce que la base n'a jamais reçu (un produit ajouté à la carte par
  une version suivante) : un produit archivé, sorti de la caisse, renommé ou
  supprimé par le client ne revient pas. Ce que la base a reçu est retenu
  dans le paramètre système `aite_resto_carte_messager.elements_poses` ; une
  base posée en 1.3.4 est réputée avoir reçu la carte de la 1.3.4 (figée
  dans `LIVRE_1_3_4_*`, donc une base qui saute des livraisons reçoit les
  ajouts suivants), ses sous-familles sans identifiant sont retrouvées par
  leur nom même si le client a renommé la famille parente. La notification
  énonce la règle. La graine de développement
  (`dev/seeds/seed_carte_messager.py`) remet toujours les valeurs du script
  et, désormais, rend son nom et sa place à une famille renommée au lieu de
  la créer en double. Tests : `test_carte_du_client.py` (16 tests).
  **Import Excel des produits (procédure AITE)** : colonne `id` =
  `__aite_messager__.produit_<clé>` (vide = nouveau produit) ; famille de
  caisse en colonne `pos_categ_ids/id` = `__aite_messager__.famille_<nom>`
  (le libellé « Bar / Bières » d'un export standard fait échouer tout
  l'import : la recherche d'une famille ne porte que sur son nom) ;
  catégorie de produit en `categ_id` (« Bar / Bières » passe) ; pour une
  ligne nouvelle, colonne `available_in_pos` = 1 (sinon le produit n'est pas
  en caisse) et colonnes `taxes_id/id` et `supplier_taxes_id/id` présentes
  et vides (sinon Odoo pose les taxes par défaut de la société et la caisse
  vendrait ce produit TVA en sus, alors que la carte est saisie taxes
  comprises) ; le coût (`standard_price`) dépend de la société : importer
  dans la société du restaurant. La mise à niveau suivante ne touche à rien
  de ce qui a été importé.
- **`aite_pos_restaurant` 18.0.1.0.18 — la rangée « J'envoie /
  J'encaisse » débordait avec une famille au nom long (16/12/2026)**
  (constat à l'essai du 16/12/2026, après la livraison de la 18.0.1.0.17 :
  table 12B, un Coca-Cola 33 cl et une Pizza Marguerite, tablette de
  1 024 pixels de large.)
  `aite_resto_messager` et `aite_resto_messager_demo` passent de 18.0.1.0.2
  à **18.0.1.0.3** sans aucun changement de contenu : seulement pour que
  cette livraison porte un nouveau numéro.
  - **Le défaut.** Sur l'écran de commande, dès qu'une famille au nom long
    était à envoyer (« Sodas & jus en bouteille », seule ou avec une
    autre), le nom sortait du bouton « J'envoie », les compteurs
    s'écrivaient sur « J'encaisse » et la rangée dépassait du volet de
    gauche. Mesuré à 1 024 × 768, sur les deux versions d'Odoo : volet de
    0 à 400 px, « J'envoie » de 8 à 215 px, « J'encaisse » de 223 à
    **422 px**, le nom de 104 à 251 px, les compteurs de 259 à 281 px. À
    1 280 × 800, la rangée restait dans le volet (500 px) mais le nom et
    les compteurs sortaient aussi du bouton. Sur un téléphone (390 px),
    « J'encaisse » sortait de l'écran (jusqu'à 478 px).
  - **La cause.** Odoo écrit sur une seule ligne le mot du bouton puis, à
    sa droite, le nom et le compteur de chaque famille. Le nom est dans un
    libellé fait pour être coupé (`text-truncate`), mais les boîtes
    flexibles qui le contiennent gardent leur largeur minimale d'office :
    elles ne deviennent jamais plus étroites que leur contenu, et le nom
    n'est jamais coupé. Le défaut vient du gabarit d'Odoo : une caisse hors
    du mode déborde de la même façon.
  - **Une première correction, abandonnée.** Laisser ces boîtes rétrécir
    (`min-width: 0`) suffit à couper le nom, mais à côté du mot « J'envoie »
    il ne reste que **46 px** par nom sur une tablette de 1 024 pixels :
    30 des 41 familles de la carte étaient coupées, et « Vins blancs »
    comme « Vins rouges » s'écrivaient tous deux « Vins … ». Après un
    « Retour » depuis l'écran de paiement (Odoo laisse alors sa flèche de
    retour dans la rangée, 56 px), il ne restait que 18 px : « Pizzas »
    devenait « P… ». Le serveur ne pouvait plus lire ce qu'il envoyait.
  - **La correction retenue.** Du style seulement
    (`static/src/scss/restaurant.scss`), ni gabarit ni JavaScript, aucune
    règle de la caisse, et seulement en « service à table contrôlé »
    (`.product-screen.aite-mode`) : les familles sont écrites **sous** le
    mot « J'envoie », sur toute la largeur du bouton. Les marges du bouton
    sont resserrées pour que le mot et deux familles tiennent dans la
    hauteur de la rangée : elle ne change pas quand une famille s'ajoute,
    le pavé de chiffres ne bouge pas sous le doigt. Un nom encore trop long
    se coupe par des points de suspension ; « J'envoie » et les compteurs
    restent entiers ; les deux boutons gardent la même largeur. La flèche
    de retour d'Odoo n'est pas touchée.
  - **Mesuré après la correction**, dans Chrome, base de démonstration.
    À 1 024 × 768 : « J'envoie » de 8 à 196 px, « J'encaisse » de 204 à
    392 px, volet de 400 px, rangée de 70 px de haut dans tous les cas ;
    **141 px par nom** (133 avec un compteur à deux chiffres) : « Vins
    blancs » (72 px) et « Vins rouges » (74 px) entiers, « Sodas & jus en
    bouteille » (148 px) coupé de quelques lettres (« Sodas & jus en
    bou… »), « Jus frais, milkshakes & smoothies » (210 px) coupé à
    138 px. À 1 280 × 800 : 191 px par nom, « Sodas & jus en bouteille »
    entier ; seul le nom le plus long de la carte est coupé. Sur un
    téléphone (390 × 844) : la rangée tient dans l'écran et « Vins
    blancs » est entier. Au-delà de deux familles (le mot et un seul
    compteur) et après l'envoi, le bouton garde la disposition d'avant.
  - **Les tests.** `TestToursEnvoiNomLong` (3 tests, tours
    `AiteEnvoiNomLong1024Tour`, `AiteEnvoiNomLong1280Tour` et
    `AiteEnvoiRetourPaiement1024Tour`,
    `static/tests/tours/envoi_nom_long_tour.js`) mesure dans le navigateur :
    nom long seul, nom long et nom court, compteur à deux chiffres, trois
    familles, plus rien à envoyer, « Vins blancs » et « Vins rouges »
    (entiers), le nom le plus long de la carte (coupé par des points de
    suspension, au moins 120 px lisibles), puis la rangée après un
    « Retour » depuis l'écran de paiement (« Pizzas » entier malgré la
    flèche d'Odoo). À chaque mesure : les deux boutons dans le volet, de
    même largeur, rien hors du bouton d'envoi, mot et compteurs entiers,
    hauteur de la rangée inchangée. Les tours d'Odoo tournent d'office à
    1 366 × 768, où le volet fait 500 px : chaque test pose donc la taille
    de la fenêtre (`browser_size`, 1 024 × 768 et 1 280 × 800) et le tour
    la vérifie.
  - **Hors du mode.** Une caisse de restaurant sans « service à table
    contrôlé » garde le rendu d'Odoo, y compris son débordement avec un nom
    long, qui n'est pas corrigé hors du mode.
  - **Ce qui n'est pas mesuré.** Aucune tablette réelle (Chrome sur
    ordinateur) ; ni Safari ni Firefox ; ni autre langue que le français ;
    ni Odoo Enterprise. Le nom coupé ne s'affiche pas en entier au toucher
    (pas d'infobulle) : le détail par famille reste dans la notification
    « Envoyé : … ».
  - **Mise à niveau.** Redémarrer Odoo, puis mettre à niveau
    `aite_pos_restaurant` (Applications → « Mettre à niveau ») ;
    `aite_resto_messager` et `aite_resto_messager_demo` suivent et portent
    le nouveau numéro, sans rien changer à la base. Recharger ensuite la
    caisse sur chaque tablette (fermer l'onglet, rouvrir la caisse).
    Aucune donnée n'est modifiée.
  - **Résultats des essais (16/12/2026).**
    - Suite complète des dix modules du lot, bases neuves : sur l'Odoo 18
      du client (mars 2025), **746 tests, 5 échecs et 1 erreur** ; sur
      l'Odoo 18 récent, **746 tests, 6 échecs et 1 erreur** — exactement
      les échecs déjà connus (liste inchangée), aucun nouveau. Ces deux
      suites ont tourné avant deux retouches finales (la hauteur minimale
      du bouton écrite en `rem`, sans effet à la taille de police normale ;
      une étape de test limitée à 1 024 pixels) ; `TestToursEnvoiNomLong`
      et `TestToursUneSalle` ont été rejoués ensuite sur le code final :
      6 tests, 0 échec, sur les deux versions.
    - Les tests refusent bien l'ancien code : `TestToursEnvoiNomLong` sur
      le code livré (18.0.1.0.17), 3 échecs sur 3 avec les messages du
      défaut ; sur la première correction abandonnée, 3 échecs sur 3
      (« Sodas & jus en bouteille » à 46 px, « Vins blancs » pas entier).
    - Contre-vérification dans Chrome, Odoo 18 du client, base mise à
      niveau depuis le code livré : 23 cas à chacune des quatre tailles
      1 024 × 768, 1 280 × 800, 768 × 1 024 et 390 × 844, **aucun en
      défaut** (au code livré : 14, 10, 4 et 15 cas en défaut). Rangée de
      70 px et pavé de chiffres à la même place dans tous les cas ;
      « J'envoie » et « J'encaisse » répondent au toucher sur toute leur
      surface ; 0 erreur de console. Sur l'Odoo 18 récent : 19 cas par
      taille, aucun en défaut, y compris avec le zoom du navigateur à
      125 %.
    - Les 41 familles de la carte sur le bouton : à 1 024 pixels, 38
      s'écrivent en entier ; 3 sont coupées (« Formules petit déjeuner »
      de 6 px, « Sodas & jus en bouteille » de 7 px, « Jus frais,
      milkshakes & smoothies » de 69 px). À 1 280 pixels, 40 en entier.
      Sur un téléphone de 390 pixels, 33 en entier.
    - Hors du mode : toutes les boîtes et tous les styles calculés de la
      page identiques avec et sans la correction (1 024 et 1 280, Odoo 18
      récent). Autres écrans en mode (plan, division, paiement, tickets) :
      aucun élément touché.
    - Mise à niveau depuis le code livré, Odoo 18 du client, en ligne de
      commande (`-u aite_pos_restaurant`) avec trois additions ouvertes
      dont un groupe « 12B » : 0 erreur, versions 18.0.1.0.18 et
      18.0.1.0.3, 63 tables, réglage des groupes conservé, les 60 ventes
      de test et les additions ouvertes inchangées ; une seconde mise à
      niveau ne change rien.
  - **À savoir.** Avec deux familles, le texte du bouton est serré (4 px
    au-dessus du mot et sous le dernier compteur). Le mot « J'envoie »
    monte de 10 à 20 px selon le nombre de familles ; le bouton, lui, ne
    bouge pas. Sur un bouton large (1 280 pixels, tablette en portrait),
    le compteur est aligné à droite, loin d'un nom court. Avec une police
    de base agrandie dans le navigateur (20 px au lieu de 16), la rangée
    passe à 87,5 px, dans tous les cas. Les largeurs en pixels valent pour
    la police du système de l'essai (Inter) : une tablette qui en a une
    autre donnera d'autres chiffres (essayé avec quatre autres polices :
    aucun défaut, « Vins blancs » et « Vins rouges » toujours entiers).
    Non essayé : une ligne annulée après envoi, une vraie tablette, Odoo
    Enterprise.
- **`aite_pos_restaurant` 18.0.1.0.19 — le plan de salle en plein écran sur
  la tablette du Messager (17/12/2026)** (constat du client sur sa
  tablette : une Lenovo Tab 3 8 Plus, 8 pouces, 1 920 × 1 200 pixels,
  Android 7, donc Chrome 119 au plus ; Chrome la voit comme 960 × 600
  points, dont 960 × 430 pour la page avec les barres d'Android et de
  Chrome.)
  - **Le défaut.** La caisse affichait la liste des tables rangées par
    numéro, sans les blocs, en paysage comme en portrait, au lieu du plan
    dessiné. Odoo choisit la liste quand la fenêtre fait moins de
    992 pixels de large au chargement (ou quand le navigateur a gardé le
    choix « liste »), et ne revient jamais sur ce choix ; il ne sait pas
    non plus réduire le plan (1 016 × 621 pixels) à la taille de l'écran.
  - **La décision du client : « Plan en plein écran ».** En service à table
    contrôlé :
    - le **plan dessiné** (tables à leur place, noms des blocs) s'affiche
      sur une tablette, quelle que soit la largeur, en paysage comme en
      portrait. Il est **mis à l'échelle** de la place laissée par la
      barre, la phrase « Touchez une table, puis tapez votre code. » et la
      légende : échelle = la plus petite de (largeur / 1 016) et
      (hauteur / 621), une fois et demie au plus ; calé en haut, centré en
      largeur, sans défilement. Les tables et l'image des noms sont réduites
      ensemble : elles restent accordées. Toucher une table réduite ouvre
      cette table. Tant que l'échelle n'est pas calculée, le plan reste
      masqué (il n'apparaît plus un instant à sa taille réelle) ; la taille
      de l'image est lue une fois pour toute la vie de la caisse ;
    - les **petits textes des tables gardent une taille lisible** à
      l'écran, quelle que soit l'échelle : numéro 13 points au moins ;
      durée, « ×2 » et chiffre de la pastille rouge 11 points au moins ;
      pastille rouge de 16 points au moins. Sous l'échelle 0,5 (tablette
      avec ses barres, avant le plein écran), la durée n'est plus écrite :
      elle ne tiendrait pas à côté du numéro et des pastilles ; la couleur
      dit toujours l'état ;
    - la **liste** ne reste que sur un **téléphone** : un écran de moins de
      480 points de petit côté, à pointeur tactile, mesuré sur l'écran de
      l'appareil (`window.screen`), pas sur la fenêtre : il ne dépend ni des
      barres ni de l'orientation. Les téléphones ont de 320 à 440 points de
      petit côté, les plus petites tablettes 600 ;
    - le choix, l'échelle et la largeur de la liste sont refaits quand la
      taille change (rotation, entrée et sortie du plein écran, fenêtre),
      sans recharger, et au retour sur le plan ; le choix « liste » resté
      dans le navigateur de la tablette ne compte plus ;
    - **plein écran au premier toucher** sur une tablette ou un téléphone
      (Chrome ne l'accepte que juste après un geste de l'utilisateur) : les
      barres disparaissent, la page passe de 960 × 430 à 960 × 600. Le
      toucher n'empêche rien : la demande part après le clic, une fois la
      table touchée ouverte (le plan peut alors grandir sans que le clic
      tombe sur une autre table). Après une sortie du plein écran (bouton
      retour d'Android, rechargement), le toucher suivant le redemande. Un
      ordinateur à la souris n'est jamais mis en plein écran. Le plein écran
      marche en http (la caisse du client est servie en
      http://192.168.1.186:8069) : l'API n'est pas réservée aux pages
      sécurisées ; vérifié dans Chrome sur une adresse http hors de la
      machine (`isSecureContext` faux) ;
    - une **image de salle bien plus grande** que les tables (plus d'un
      quart au-delà de leur étendue, une photo ou un scan par exemple) ne
      fait pas rapetisser les tables : elle est coupée au cadre des tables.
      Une image de salle doit donc être dessinée à 1 pixel par pixel de plan
      (comme celle du Messager, 1 016 × 621).
  - **Mesuré dans Chrome, sur les deux versions d'Odoo 18** (mêmes
    chiffres ; 63 tables entières, aucun défilement, aucun chevauchement,
    chaque table à sa place du dessin, chaque nom de bloc à sa place
    au-dessus de son bloc, phrase et légende entières ; la légende tient
    sur une ligne à 960 pixels) :

    | Fenêtre | Cas | Échelle | Plus petite table | Durée à l'écran |
    |---|---|---|---|---|
    | 960 × 430 | tablette du client, barres visibles | 0,481 | 58 × 20 points (10,4 × 3,5 mm) | non écrite |
    | 960 × 600 | la même en plein écran | 0,755 | 91 × 31 points (16,3 × 5,6 mm) | 11 points |
    | 600 × 830 / 600 × 960 | portrait, barres / plein écran | 0,591 | 71 × 24 points (12,7 × 4,3 mm) | 11 points |
    | 1 024 × 768 | tablette en paysage | 1,008 | 121 × 41 points (avant : 1, au même endroit) | 12,9 points |
    | 1 280 × 800 | tablette en paysage | 1,071 | 129 × 44 points, plan centré | 13,7 points |
    | 1 280 × 650 | fenêtre basse | 0,829 | 100 × 34 points (avant : le plan défilait) | 11 points |
    | 1 366 × 768 | ordinateur à la souris | 1,019 | pas de plein écran | 13 points |
    | 390 × 844 | téléphone | liste | cartes de 67 × 66 points | 14,4 points |

    En portrait, le plan entier tient en haut de l'écran, plus petit ; le
    bas de l'écran reste vide (441 points à 600 × 960). Rotation 960 × 600
    → 600 × 960 → 960 × 600 sans recharger : le plan suit. Téléphone chargé
    en paysage puis tourné (et l'inverse) : la liste prend la largeur de la
    fenêtre, sans défilement en largeur. La table 12 à deux groupes,
    orange, avec un produit pas encore envoyé : numéro, durée, pastille
    rouge et « ×2 » dans la table, sans se recouvrir, à toutes les tailles.
    Une image de salle deux fois trop grande (2 032 × 1 242) laisse
    l'échelle à 0,755 à 960 × 600 (elle la ferait tomber à 0,357 sans la
    règle du quart).
  - **Les tests.** `AitePlanTabletteTour` (fenêtre de 960 × 600, où Odoo
    mettait la liste) : plan à l'échelle sans défilement, table touchée
    ouverte, numéro, durée et pastille lisibles à l'écran, liste à la
    largeur de la fenêtre sur un écran de téléphone imité, retour du plan
    malgré un style « liste » imposé, plein écran demandé après un toucher
    et jamais à la souris (espion). `AiteModeInactifTour` vérifie qu'une
    caisse hors mode garde le plan d'Odoo (aucune échelle).
    `AiteUneSalleTour` vérifie que le plan est à l'échelle de sa place
    (1 366 × 768) ; `AiteTableBasseTour` compare la hauteur des tables en
    pixels du plan (échelle déduite).
  - **Hors du mode.** Une caisse sans « service à table contrôlé » garde
    exactement le comportement d'Odoo (liste sous 992 pixels, plan à sa
    taille, pas de plein écran).
  - **À savoir.** Sur la tablette du Messager en plein écran, une table
    fait 5,6 mm de haut pour 16,3 mm de large ; deux rangées d'un hall sont
    séparées de 4,5 points (0,8 mm), deux rangées de VIP 1, VIP 2 ou
    À emporter de 3 points (0,5 mm) ; en portrait, 3,5 et 2,4 points ; avec
    les barres, 2,9 et 1,9 points. Avant le premier toucher (barres
    visibles), le plan est plus petit et la durée n'est pas écrite :
    **consigne aux serveurs, toucher d'abord la phrase du haut ou un
    endroit vide** pour passer en plein écran, puis viser sa table. Laisser
    la « Taille d'affichage » d'Android de la tablette **par défaut** :
    agrandie de plus d'un quart, l'écran compterait moins de 480 points et
    la caisse passerait en liste. Sur la tablette (moins de 992 pixels), le
    bouton « Table » de la barre n'a que son icône (table entourée de
    chaises). Les autres écrans de la caisse (commande, paiement,
    fermeture) ne changent pas : à 960 pixels, Odoo les met dans sa
    disposition « petit écran » (la commande en deux volets, « Payer » et
    « Panier »). **Non essayé sur la vraie tablette** (Chrome 119 ; le code
    n'emploie rien de plus récent que Chrome 80) : premier toucher sur une
    table loin du coin (104, 22), rotation, bouton retour ; ni sur Odoo
    Enterprise.
  - **Mise à niveau.** Redémarrer Odoo, puis mettre à niveau
    `aite_pos_restaurant` ; recharger la caisse sur chaque tablette.
    Aucune donnée n'est modifiée.
  - **Résultats des essais (17/12/2026).** Tests d'`aite_pos_restaurant` et
    d'`aite_resto_messager` (tours compris), bases neuves, avant (code de la
    18.0.1.0.18 : 411 tests) et après (412 tests, avec
    `test_plan_tablette`) : sur l'Odoo 18 du client (mars 2025), **3 échecs
    avant et les 3 mêmes après** ; sur l'Odoo 18 récent, **5 échecs avant,
    4 après** (les mêmes, moins `test_deplacement_apres_un_abandon`,
    instable) — aucun nouvel échec ; `TestToursUneSalle` (dont
    `test_plan_tablette`) et `TestTours.test_mode_inactif` passent sur les
    deux. Les échecs déjà présents, sans lien avec ce correctif :
    `TestFamilles.test_familles_orphelines`,
    `TestToursPartsEgalesHorsMode.test_pas_de_partage_hors_mode`,
    `TestToursAdditionFamilles.test_addition_groupee`, et sur l'Odoo récent
    `TestRapportDeFermeture.test_sans_facturation_odoo_refuse_le_rapport_de_session`.
    `tests/restaurant/test_messager_logic.py` : 27 tests, tous passent. Mise
    à niveau des deux bases du banc (`-u aite_pos_restaurant`, trois
    additions ouvertes dont un groupe « 12B ») : 0 erreur. Mesures et
    captures : 14 cas par version (les tailles du tableau, le premier
    toucher, la rotation de la tablette et du téléphone, un
    « floorPlanStyle » resté à « kanban », une adresse http hors de la
    machine), aucun en défaut, 0 erreur de console (hors l'icône du site,
    absente du serveur d'essai de l'Odoo du client). Au premier toucher
    d'une table (104, 22), l'ordre est : `touchend`, clic de la table, puis
    demande de plein écran.

- **`aite_resto_messager` 18.0.1.0.4 — plus de table 13 (18/12/2026)**
  (demande du client : « Le client souhaite qu'on retire le chiffre 13.
  Donc après 12 c'est 14 jusqu'à 35. »)
  - **Le plan.** Toujours 63 tables, aux mêmes places, dans les mêmes
    blocs ; seuls les numéros 13 à 34 changent, chacun prend le suivant :
    - **Hall 1**, de haut en bas : 18 17 16 15 14 12 11 10 9 8 7 6 5 ;
    - **Bridge** : 19 20 / 22 21 (même serpentin qu'avant) ;
    - **Hall 2**, de haut en bas : 35 à 23 ;
    - Comptoir (1 à 4), VIP 1 (200 à 211), VIP 2 (100 à 111), À emporter
      (300 à 304) : inchangés.
    Aucune table ne porte le numéro 13. Sur le téléphone, la liste va de 1 à
    12, puis 14 à 35. L'image des noms des blocs (`data/fond_salle.png`) ne
    change pas : elle ne porte que les noms, et les places sont les mêmes
    (refaite par `data/fabriquer_fond_salle.py` : fichier identique, octet
    pour octet). Une base neuve reçoit directement ce plan ; une base qui
    avait la salle de 12 tables (18.0.1.0.1) passe directement à ce plan.
  - **Mise à niveau d'une base qui avait le plan 1 à 34 (18.0.1.0.2 ou
    18.0.1.0.3 — le cas du client, livré dans les zips « 18.0.1.0.4 » du
    17/12/2026, qui contenaient `aite_resto_messager` 18.0.1.0.3).** À la
    mise à niveau du module (ou au menu « Poser la carte Le Messager ») :
    chaque table 13 à 34 restée à sa place du plan livré (seule de son
    numéro dans la caisse, active, dans la salle du module, même place et
    même taille) **prend le numéro suivant**. Ses places assises et sa forme
    ne comptent pas : changées par le client, la table est toujours au même
    endroit, et elles ne sont pas touchées. Seul le numéro change : c'est le
    même enregistrement, à la même place, et ses additions — ouvertes, de
    groupe ou payées — restent dessus. Les numéros sont écrits du plus grand
    au plus petit (34 → 35 d'abord) : jamais deux tables du même numéro,
    même un instant. Aucune table n'est créée ni supprimée.
    - Une table que le client a déplacée, redimensionnée, archivée, rangée
      dans une autre salle, ou dont le numéro est porté par deux tables,
      **garde son numéro** ; la notification la nomme (« renumérotez-la
      vous-même au numéro suivant si besoin, en commençant par le plus grand
      numéro »). Une table 13 déplacée par le client reste donc 13, et la
      notification ne dit alors pas « sans 13 » mais « il reste une table
      13 ».
    - Si le numéro suivant est encore porté par une autre table (une table
      du client, ou une table elle-même en attente), la table **garde son
      numéro pour l'instant**, et celles de numéro plus petit aussi (la 33 ne
      peut pas devenir 34 si la 34 est restée) : rien n'est créé en double.
      La notification dit quel numéro libérer (« donnez un autre numéro à la
      table 35 (salle Terrasse) ») ; tant qu'une table attend, la clé
      « salle_sans_13:<caisse> » du registre n'est pas écrite, et chaque pose
      suivante (mise à niveau ou menu) reprend là où elle s'était arrêtée.
      Une table déjà renumérotée ne l'est jamais deux fois : aucune place du
      plan 1 à 34 n'est celle du même numéro dans le plan sans 13 (testé).
    - Une table supprimée par le client ne revient pas, sous aucun numéro ;
      la notification dit les numéros 14 à 35 qu'aucune table ne porte.
    - La notification dit aussi quelles tables renumérotées portent une
      addition ouverte, à quelle table est désormais un groupe ouvert
      (« Le groupe ouvert 20B (désormais à la table 21) : il garde son nom
      jusqu'à l'encaissement, et ses bons portent encore ce nom »), et les
      additions ouvertes sans table (parts de « Diviser l'addition ») dont le
      nom commence par un numéro qui a changé (« 20C »), à vérifier avec la
      salle.
    - Une fois tout renuméroté, rejouer la mise à niveau ne change plus rien
      (clé « salle_sans_13:<caisse> » du registre).
  - **Ce que devient une addition (vérifié dans le code d'Odoo 18).**
    Odoo n'a **aucune contrainte d'unicité** sur le numéro de table
    (`restaurant.table.table_number`, entier obligatoire, sans
    `_sql_constraints` ni `@api.constrains`, dans les deux versions d'Odoo
    18) : c'est le module qui veille à ne jamais en faire deux. Une addition
    (`pos.order`) ne garde pas le numéro : elle pointe la table
    (`table_id`) ; le nom affiché d'une table est calculé (« Salle, 21 »).
    Une addition, ouverte ou payée, montre donc partout le nouveau numéro
    (écran, réimpression, rapports qui lisent la table). Gardent l'ancien
    numéro : les **bons et tickets déjà imprimés** ; le **journal des
    saisies et des annulations** d'`aite_pos_restaurant`
    (`restaurant.saisie` et `restaurant.annulation`, champ texte « Table »
    écrit au moment de la saisie) ; le **nom d'un groupe ou d'une part
    déjà ouverts** (« 20B » : un texte, `floating_order_name`) jusqu'à son
    encaissement — le groupe reste rattaché à sa table, désormais la 21 ; un
    nouveau groupe sur cette table s'appellera « 21B ».
  - **Mise à niveau.** Encaisser toutes les additions ouvertes (un groupe
    ou une part ouverts garderaient leur ancien nom), fermer les caisses,
    puis la procédure habituelle (mettre à niveau `aite_pos_restaurant` :
    `aite_resto_messager` suit, 18.0.1.0.3 → 18.0.1.0.4 ; aucun autre module
    ne change), puis **recharger la caisse sur chaque tablette** (la caisse
    lit les tables à son chargement ; une tablette pas rechargée montre les
    anciens numéros).
  - **Les tests.** Sans Odoo (`tests/restaurant/test_messager_logic.py`) :
    le plan sans 13, l'ancien dessin gardé (`table_du_plan_0103`), même
    place numéro suivant, l'état d'une table pour la renumérotation
    (`etat_renumerotation` : places et forme ignorées, aucune confusion
    entre ancien et nouveau plan), l'ordre décroissant, les blocages, leur
    reprise après que le client a libéré le numéro, les numéros qui bloquent
    et ceux qui manquent. Dans Odoo (`tests/test_salle.py`) : base neuve (63
    tables, 1 à 12 et 14 à 35, aucune 13, Hall 1, Bridge et Hall 2 dans
    l'ordre du dessin) ; mise à niveau depuis le plan 1 à 34 avec une
    addition ouverte, un groupe « 20B » et une part « 20C » sur l'ancienne
    20, une addition payée sur la 34 et les places de la 13 changées (même
    enregistrement, numéros 21, 35 et 14, même place, additions toujours
    dessus, seconde mise à niveau sans effet) ; table 13 déplacée, 27
    archivée et 34 supprimée par le client (14 à 26 en attente, puis
    renumérotées une fois le 27 libéré) ; table 35 déjà créée par le client
    sur sa terrasse (rien, puis tout une fois renumérotée) ; salle « Bar »
    du client qui passe devant ; les reprises depuis 12 tables (posées
    directement sans 13).
  - **Résultats des essais (18/12/2026).** Sans Odoo
    (`tests/restaurant`) : 71 tests (56 avant, dont 42 au lieu de 27 pour
    `test_messager_logic.py`), tous passent. Tests d'`aite_pos_restaurant`
    et d'`aite_resto_messager` (tours compris), bases neuves : **416 tests**
    (412 avant, plus 4 nouveaux dans `TestSalle`) ; sur l'Odoo 18 du client
    (mars 2025), **3 échecs**, et sur l'Odoo 18 récent **4 échecs** — les
    mêmes qu'avant cette demande, aucun nouveau :
    `TestFamilles.test_familles_orphelines`,
    `TestToursPartsEgalesHorsMode.test_pas_de_partage_hors_mode`,
    `TestToursAdditionFamilles.test_addition_groupee`, et sur l'Odoo récent
    `TestRapportDeFermeture.test_sans_facturation_odoo_refuse_le_rapport_de_session`.
    Les 53 tests d'`aite_resto_messager` (dont les 14 de `TestSalle`)
    passent sur les deux versions. Les bases neuves ont 63 tables, 63
    numéros distincts, aucune 13.
    **Mise à niveau réelle, sur les deux versions d'Odoo 18** : base
    installée avec le code livré le 17/12 (`aite_resto_messager`
    18.0.1.0.3), une addition ouverte sur la table 20, un groupe « 20B »
    ouvert sur elle, une part « 20C » ouverte sans table, une addition payée
    sur la 34, session ouverte ; puis mise à niveau avec le nouveau code
    (Odoo du client : `-u aite_pos_restaurant`, comme dans la notice ; Odoo
    récent : `-u aite_resto_messager`) : 0 erreur, version 18.0.1.0.4 ; en
    SQL, les 22 tables 13 à 34 sont devenues 14 à 35 (mêmes identifiants ;
    places, tailles, places assises, formes, salle et état identiques), 63
    tables, 63 numéros distincts, aucune 13 ; l'addition ouverte est sur la
    même table (désormais 21), le groupe « 20B » toujours rattaché à elle,
    la part « 20C » inchangée, l'addition payée sur la même table
    (désormais 35), états inchangés ; la notification du journal du serveur
    dit les 22 renumérotations, la table 21 ouverte, le groupe 20B à la
    table 21 et la part 20C. Une seconde mise à niveau ne change rien
    (tables et additions identiques en SQL). **Cas bloqué** (Odoo du
    client) : la table 34 déplacée de 8 pixels avant la mise à niveau ; la
    mise à niveau ne renumérote rien (la 34 est au client, les 13 à 33
    attendent), la notification dit « pas encore entièrement numérotée sans
    13 : il reste une table 13 » et « donnez un autre numéro à la table
    34 » ; une seconde mise à niveau ne change rien ; la 34 renumérotée 35 à
    la main, une troisième mise à niveau renumérote les 13 à 33 en 14 à 34,
    sans doublon, et dit « La salle passe aux numéros 1 à 35 sans 13 ».
  - **À savoir.** Une table du client parmi les 13 à 34 (déplacée,
    archivée…) met en attente celles de numéro plus petit : c'est le prix
    de « jamais deux tables du même numéro » et de « une table du client
    n'est jamais touchée » ; la notification dit quel numéro libérer, puis
    « Poser la carte Le Messager » finit. Une table archivée ou d'une autre
    salle de la caisse qui porte un numéro cible bloque de la même façon.
    Taper « 13 » avec le bouton « Table » ouvre, comme tout numéro absent
    du plan, une table à ce nom. Le guide PDF
    (`docs/guides/AITE_Guide_Restaurant.pdf`) n'est pas refait : seul
    `guide.html` est corrigé. Non vérifiable ici : l'écran de cuisine
    d'Odoo Enterprise (sources absentes) et les étiquettes de QR codes de
    `pos_self_order` (non utilisé au Messager), qui garderaient l'ancien
    numéro. **Non essayé** sur la base du client, sur la vraie tablette ni
    sur Odoo Enterprise.

- **`aite_resto_messager` 18.0.1.0.5 et `aite_pos_restaurant` 18.0.1.0.20 —
  une deuxième salle « À emporter » de 30 tables (18/12/2026)** (demande du
  client : « le client souhaite avoir une deuxième plan avec au moins 30
  table pour les emporter »). Modules : `aite_resto_messager` 18.0.1.0.4 →
  **18.0.1.0.5**, `aite_resto_messager_demo` 18.0.1.0.3 → **18.0.1.0.4**
  (suit, données de test inchangées), `aite_pos_restaurant` 18.0.1.0.19 →
  **18.0.1.0.20**.
  - **Les deux salles de la caisse « Restaurant »**, dans cet ordre (un
    onglet par salle en haut du plan) :
    - **« Salle »** : 58 tables en 6 blocs, aux mêmes places qu'avant (Hall
      1, Hall 2, VIP 1, Bridge, VIP 2, Comptoir ; 1 à 12 et 14 à 35, 100 à
      111, 200 à 211). Le bloc « À emporter » (300 à 304, en haut au
      centre) la quitte ; aucune autre table ne bouge. Le nom « À
      EMPORTER » disparaît de l'image des noms des blocs
      (`data/fond_salle.png`, refaite par `data/fabriquer_fond_salle.py`,
      toujours 1 016 × 621 pixels).
    - **« À emporter »** : 30 tables, **300 à 329**, une place chacune, en
      **5 rangées de 6** (300 à 305 en haut, 324 à 329 en bas). Chaque
      table fait 148 × 105 pixels de dessin (plus de deux fois la surface
      d'une table de la salle, 150 × 41 ou 150 × 46), espacées de 24 pixels
      en largeur et 18 en hauteur : colonnes à 8 + 172 × c, rangées à 24 +
      123 × r. La salle a exactement la même emprise que la salle « Salle »
      (1 016 × 621) : les deux salles ont donc **la même échelle** à
      l'écran (les tables à emporter, dessinées plus grandes, restent plus
      grandes). Pas d'image de fond : le nom de la salle est sur son
      onglet. Le plan est dans `models/plan_salle.py` (`TABLES_EMPORTER`).
  - **La caisse avec deux salles (`aite_pos_restaurant` 18.0.1.0.20).**
    - Avec une salle, la rangée des onglets d'Odoo était masquée ; avec
      deux, elle revient. Pour ne pas rapetisser le plan, la phrase d'état
      (« Touchez une table, puis tapez votre code. ») est écrite dans cette
      rangée, à droite des onglets, au lieu d'avoir sa propre rangée (sur
      un téléphone : dessous), et la rangée est plus basse que celle
      d'Odoo : **44 points au lieu de 66**, onglets de 36 points de haut
      (6,5 mm sur la tablette du Messager). Sur la tablette en plein écran
      (960 × 600), le plan est à l'échelle **0,749** dans les deux salles
      (0,755 avec une seule salle ; 0,713 avec la rangée d'Odoo, premier
      essai de ce jour).
    - Le plan de chaque salle est mis à l'échelle de SES tables et de SON
      image (ou sans image), refaite **dès le toucher sur l'onglet**, avant
      que la caisse redessine le plan : il passe d'une salle à l'autre sans
      disparaître, pas même le temps d'une image (mesuré image par image,
      processeur normal et ralenti six fois : 0 image masquée). Tant que
      l'échelle de la nouvelle salle ne peut pas être calculée (image pas
      encore lue), le plan reste masqué — jamais montré à l'échelle de
      l'autre salle. La salle choisie reste choisie au retour d'une table.
    - Sous l'échelle 0,5 (la tablette avec ses barres, avant le premier
      toucher), la durée n'est plus écrite dans les tables, **sauf** dans
      une table haute qui garde au moins 40 points de haut à l'écran : les
      tables à emporter (70 × 50 points) gardent leur durée sous le numéro.
    - Sur un téléphone, la liste montre les tables de la salle choisie, les
      onglets restent au-dessus. Hors du service à table contrôlé, et avec
      une seule salle, rien ne change.
  - **Base neuve** : les deux salles sont posées directement (58 + 30
    tables, 88 numéros distincts, aucune 13). Une base qui avait la salle de
    12 tables (18.0.1.0.1) reçoit le plan de 58 tables et la salle « À
    emporter ».
  - **Mise à niveau depuis 18.0.1.0.3 (plan 1 à 34) ou 18.0.1.0.4 (sans
    13)** — à la mise à niveau (ou au menu « Poser la carte Le Messager ») :
    - la renumérotation sans 13 (18.0.1.0.3 seulement) se fait d'abord,
      dans la salle « Salle » ; elle ne touche aucune table 300 à 329 ;
    - la salle « À emporter » est créée, rangée après les autres salles de
      la caisse, sur la caisse **et sur les autres caisses qui partagent la
      salle « Salle »** (elles voyaient les tables 300 à 304) ; jamais deux
      sur la caisse (lien `__aite_resto_messager__.salle_emporter_<caisse>`).
      Si la caisse a déjà une salle « À emporter » **active** à vous **qui
      porte des tables actives**, elle est gardée telle quelle et rien
      n'est posé : la notification le dit (renommez-la, ou retirez-en les
      tables, puis relancez). Une salle active de ce nom **sans table
      active** est reprise et reçoit les tables. Une salle de ce nom
      **archivée** (« Supprimer » dans la caisse archive la salle et ses
      tables) ou qui n'est pas sur la caisse n'est **jamais reprise** ni
      touchée : reprise, une salle archivée cacherait les tables à emporter
      (constat du contrôle contradictoire) ; une salle neuve est créée et
      la notification nomme l'ancienne ;
    - chaque table **300 à 304 restée à sa place du plan livré** (active,
      dans la salle « Salle », seule de son numéro dans la caisse, même
      place, même taille) **change de salle** : c'est le même
      enregistrement, seuls sa salle, sa place et sa taille changent (ses
      places assises et sa forme ne sont pas touchées) ; ses additions,
      ouvertes ou payées, restent dessus, un groupe ouvert (« 302B ») la
      suit ;
    - une table 300 à 304 restée à sa place mais **réunie à une autre
      table** sur la caisse (tables réunies d'Odoo 18, champ `parent_id` :
      table mère ou fille) **n'est pas déplacée** cette fois : Odoo dessine
      une table réunie d'après sa table mère et la toucher ouvre la mère,
      elle serait donc dessinée et ouverte dans l'autre salle. Elle attend :
      la notification dit d'encaisser l'addition (la caisse sépare alors
      les tables d'elle-même) puis de relancer ;
    - 305 à 329, et toute table 300 à 304 qui n'existe nulle part dans la
      caisse, sont créées dans la salle « À emporter » ;
    - une table 300 à 304 **modifiée par vous** (déplacée, redimensionnée)
      reste dans la salle « Salle », et un numéro 300 à 329 **déjà porté**
      par une table à vous (autre salle, archivée, deux tables du même
      numéro) n'est pas créé : jamais deux tables du même numéro. La
      notification nomme chaque cas et dit quoi faire (pour une table
      archivée, invisible dans les Plans de salle : la faire réactiver ou
      renuméroter par AITE) ; une fois la table rangée dans la salle « À
      emporter » ou le numéro libéré, la pose suivante pose le numéro en
      attente (registre « table_emporter:<caisse>:<numéro> » par numéro
      reçu, « salle_emporter_posee:<caisse> » dès que la salle est posée,
      « salle_emporter:<caisse> » quand les 30 numéros sont reçus ; ensuite
      la salle est à vous, plus rien n'y est posé) ;
    - si vous **supprimez (ou archivez) la salle « À emporter »** posée par
      le module avant qu'elle ait ses 30 numéros, elle n'est **jamais
      recréée** (la notification le dit une fois) ;
    - l'image des noms des blocs de la salle « Salle » est remplacée par la
      nouvelle **seulement si c'est encore exactement l'image livrée**
      jusqu'en 18.0.1.0.4 (empreinte SHA-256) : une image à vous n'est
      jamais remplacée ;
    - **Procédure** : encaisser les additions et fermer les caisses
      (conseillé ; une caisse restée ouverte reçoit quand même la salle,
      essayé), mettre à niveau `aite_pos_restaurant` (`aite_resto_messager`
      suit ; `-u aite_resto_messager` seul ne suffit pas sur une base venue
      de 18.0.1.0.1, comme avant), puis **recharger la caisse sur chaque
      tablette**.
  - **Contrôles contradictoires (18/12/2026)** — deux relectures
    indépendantes, l'une de la logique de mise à niveau (essais réels avec
    pièges), l'autre de l'écran de caisse et des textes ; corrigé :
    - salle « À emporter » archivée du client reprise (ses tables
      invisibles) : seules les salles actives sont reprises ;
    - tables réunies (`parent_id`) déplacées seules : elles attendent ;
    - salle du module supprimée par le client recréée vide au passage
      suivant : plus jamais recréée (clé « salle_emporter_posee ») ;
    - conseil « retirez-en toutes les tables » inopérant (retirer une table
      dans la caisse l'archive) : seules les tables actives comptent ;
    - conseil faux pour une table 300 à 304 archivée : phrase à part ;
    - caisse qui partage la salle « Salle » privée des tables 300 à 304 :
      la nouvelle salle est aussi sur elle ;
    - tables de la salle trop basses à 960 × 600 avec la rangée des
      onglets d'Odoo (5,2 mm) : rangée plus basse, 5,5 mm (0,749 au lieu
      de 0,713) ;
    - plan masqué une image à chaque changement de salle : échelle calculée
      dès le toucher sur l'onglet ;
    - durée jamais écrite sous l'échelle 0,5, même dans les grandes tables
      à emporter : décidée par la hauteur de la table à l'écran ;
    - textes (accords, guillemets, nom de la salle principale lu dans la
      base au lieu de « Salle » écrit en dur, « à leur taille à 1 024 ×
      768 » de nouveau vrai : échelle 1,008), guide, notes, commentaires
      datés « 63 tables ».
    Non corrigé, signalé : une table à emporter demande le nombre de
    personnes (à décider avec le client) ; le rapport de fermeture et
    « Personnes et tables » comptent une vente à emporter comme une table
    servie (à décider) ; une salle « À emporter » du client qui n'est sur
    aucune caisse n'empêche pas d'en créer une sur la caisse (« jamais
    deux » s'entend par caisse) ; quand le plan touche le bord de l'écran
    (1 024 × 768, tablette en portrait), la pastille rouge des tables de la
    colonne de droite (Hall 2, 305 à 329) est coupée de moitié (déjà le cas
    pour Hall 2 depuis 18.0.1.0.19 ; pas sur la tablette en paysage).
  - **Les tests.** Sans Odoo (`tests/restaurant/test_messager_logic.py`) :
    le plan à 58 tables, l'ancien dessin 18.0.1.0.4 gardé
    (`table_emporter_0104`), la salle « À emporter » (30 tables, aucune
    hors de l'emprise, aucun chevauchement, même emprise que la salle),
    `etat_emporter` et `emporter_a_faire` (à déplacer, à créer, déjà
    faites, occupées par le client, réunies, table supprimée, rejouée), la
    nouvelle image (plus celle de 18.0.1.0.4). Dans Odoo
    (`tests/test_salle.py`, 27 tests) : base neuve (2 salles,
    58 + 30, numéros uniques, aucune 13) ; mise à niveau depuis le plan
    18.0.1.0.4 avec une addition ouverte sur 302, un groupe « 302B », une
    addition payée sur 300 et les places de 301 changées, jouée deux fois ;
    depuis le plan 18.0.1.0.3 (1 à 34) avec addition ouverte sur 302, sans
    13 puis À emporter, jouée deux fois ; 303 déplacée et 304 supprimée par
    le client ; 310 déjà portée par une table du client ; salle « À
    emporter » du client avec des tables, vide, aux tables archivées,
    archivée ; tables réunies ; salle du module supprimée ou archivée par
    le client ; caisse qui partage la salle ; table 300 archivée ; image du
    client jamais remplacée. `aite_pos_restaurant` :
    `TestToursUneSalle.test_deux_salles` (tour `AiteDeuxSallesTour`,
    960 × 600 : phrase dans la rangée des onglets, rangée basse et onglets
    touchables, échelle de chaque salle, aller-retour entre les salles sans
    plan masqué (observateur), table de la deuxième salle ouverte puis
    retour, liste du téléphone).
  - **Résultats des essais (18/12/2026).** Sans Odoo
    (`tests/restaurant`) : **84 tests** (71 avant), tous passent.
    Tests d'`aite_pos_restaurant` et d'`aite_resto_messager` (tours
    compris), bases neuves : **429 tests** (416 avant) ; sur l'Odoo
    18 récent, **4 échecs (les 3 de l'Odoo du client et `test_sans_facturation_odoo_refuse_le_rapport_de_session`), les mêmes qu'avant (aucun nouveau)** ; sur l'Odoo 18 du client (mars 2025),
    **3 échecs (`test_familles_orphelines`, `test_pas_de_partage_hors_mode`, `test_addition_groupee`), les mêmes qu'avant (aucun nouveau)**. Un premier passage, avant les contrôles, avait
    trouvé `TestInstallation.test_la_salle_s_appelle_salle`
    d'`aite_pos_restaurant`, qui attendait une seule salle sur la caisse
    d'une base où `aite_resto_messager` est installé : le test vérifie
    maintenant que la première salle s'appelle « Salle » et qu'aucune ne
    porte le nom de la société. Les bases neuves ont 88 tables, 88 numéros
    distincts (1 à 329), aucune 13.
    - **Mise à niveau réelle, quatre essais** (code livré le 17/12, commit
      9a9fee2, `aite_resto_messager` 18.0.1.0.3, plan 1 à 34 ; et code du
      18/12 matin, commit d7490a9, 18.0.1.0.4, sans 13 ; chacun sur l'Odoo
      du client avec `-u aite_pos_restaurant` et sur l'Odoo récent avec
      `-u aite_resto_messager`) : session ouverte, additions ouvertes sur
      la 302 et sur la 20, groupe « 302B » ouvert sur la 302, addition
      payée sur la 300. Sur les quatre : renumérotation sans 13 faite avant (22 tables depuis 9a9fee2, aucune depuis d7490a9) ; « Salle » 58 tables et « À emporter » 30 (rangs 1 et 2, une seule salle de ce nom) ; 88 tables, 88 numéros, aucune 13 ; comparaison SQL avant/après : les 63 enregistrements gardés, 25 créés (305 à 329), seules 300 à 304 changent de place et de salle ; additions ouvertes sur la 302 (dans « À emporter ») et sur la 20 (devenue 21 depuis 9a9fee2), groupe « 302B » sur la 302, addition payée sur la 300 dans « À emporter » ; image des noms des blocs remplacée ; seconde mise à niveau identique (tables, additions, salles, liens aux caisses) ; aucune ERROR ni WARNING.
    - **Essais réels avec pièges** (Odoo du client) : depuis 9a9fee2, salle « À emporter » archivée par le client, 304 réunie à 211 et 200 réunie à 301, 303 déplacée, 300 archivée, table 310 du client, additions ouvertes sur 302, « 302B » et 34 : une nouvelle salle « À emporter » créée (rang 2), l'archivée laissée telle quelle ; 301 et 304 (réunies), 303 (déplacée) et 300 (archivée) restent dans « Salle » ; 302 passe avec ses additions et son groupe ; 310 n'est pas créée une seconde fois ; seconde mise à niveau identique, registre compris ; aucune ERROR. Depuis d7490a9, avec une caisse « Bar » qui partage « Salle » : la nouvelle salle est sur les deux caisses ; la salle du module supprimée ensuite par le client n'est pas recréée à la mise à niveau suivante, et la notification le dit.
    - **Captures** (Playwright, base de démonstration neuve, Odoo du
      client) : 960 × 600 (tablette en plein écran) : échelle 0,749 dans les deux salles, rangée des onglets de 44 points, onglets de 36 points de haut ; plus petite table de « Salle » 112 × 31 points (5,5 mm sur la tablette), de « À emporter » 111 × 79 ; 960 × 430 (barres d'Android) : 0,475, durée écrite sur la 305 ; portrait 600 × 960 et 600 × 790 : 0,591 ; 1 280 × 800 : 1,066 ; 1 024 × 768 : 1,008 ; téléphone 390 × 844 : liste de la salle choisie, deux onglets. Partout : aucun chevauchement, rien hors de l'écran ni sous les onglets, plan jamais masqué au changement de salle (mesuré image par image, aussi avec le processeur ralenti six fois) ; la 305 s'ouvre (code, « 1 » personne, commande sur la 305 de « À emporter »).
  - **À savoir.** Une table à emporter demande, comme toute table, le
    nombre de personnes (une touche ; « 1 » est proposé). Une salle « À
    emporter » reprise (sans table) garde son rang parmi les salles de la
    caisse. Une salle du module que vous retirez de la caisse n'y est pas
    remise. Taper « 310 » avec le bouton « Table » ouvre la table 310 de la
    salle « À emporter », quelle que soit la salle affichée (lu dans le code
    d'Odoo 18 : la table est cherchée dans la salle affichée, puis dans
    toutes ; non essayé). **Non essayé** sur la base du client, sur la
    vraie tablette ni sur Odoo Enterprise (l'écran de cuisine affiche la
    table : à vérifier pour 300 à 329).

- **`aite_resto_messager` 18.0.1.0.6 — les quatre modes de paiement du
  client (18/12/2026)** (réponse du client à Q56, une ligne par mode :
  « Orange money / Mobile money / Banque / Espèce / Voici les différents
  mode de paiement »). Modules : `aite_resto_messager` 18.0.1.0.5 →
  **18.0.1.0.6**, `aite_resto_messager_demo` 18.0.1.0.4 → **18.0.1.0.5**
  (ventes de test dans les quatre modes), `aite_pos_restaurant`
  18.0.1.0.20 → **18.0.1.0.21** (pour les modes, un test seulement : la
  caisse générique garde Espèces et Mobile Money ; la même version apporte
  aussi le dessin portrait et le ticket de 80 mm, entrée suivante).
  - **Les modes de la caisse « Restaurant »**, dans cet ordre à l'écran de
    paiement : **Orange Money**, **Mobile Money**, **Banque**, **Espèces**
    (puis « Ardoise client », que seul le manager voit). Tous saisis à la
    main : ni liaison avec l'opérateur, ni terminal. L'ordre est celui de
    la réponse du client ; il est écrit dans la « séquence » des modes de
    la caisse (Odoo 18 range les boutons par séquence, dans les deux
    versions), une fois.
    - **Espèces** et **Mobile Money** : les modes posés depuis la
      18.0.1.0.0, gardés tels quels (mêmes enregistrements, mêmes
      journaux « Cash » / « Espèces » et « Mobile Money ») : les ventes
      passées ne changent pas.
    - **Orange Money** : nouveau mode, sur un journal de banque « Orange
      Money » à lui, créé s'il n'existe pas ; un journal de banque du
      client déjà nommé « Orange Money » est repris. Comme Mobile Money :
      un journal par opérateur, pour rapprocher chaque journal de
      l'historique de son opérateur.
    - **Banque** : nouveau mode, sur **le journal de banque de la
      société** posé par le plan comptable (« Banque », code BNK1), là où
      Odoo poserait son mode « Carte » (`_create_journal_and_payment_methods`
      prend le premier journal de banque de la société ; la caisse
      d'`aite_pos_restaurant` n'a pas de mode « Carte »). Choisi parce que
      les encaissements par carte ou virement arrivent sur le compte
      bancaire de la société : ils se rapprochent ainsi des relevés de ce
      compte, sans journal en double. Il n'est pris que s'il est actif, de
      type banque, de la société, dans sa monnaie (ou sans monnaie) et
      n'est pas le journal d'un autre des quatre modes ; sinon, un journal
      de banque nommé « Banque » (dans une des langues de la base) est
      repris, ou un journal « Banque » est créé. Aucun journal existant
      n'est modifié.
    - **L'écran de paiement** (`static/src/scss/paiement.scss`, premier
      fichier d'affichage du module) : à 720 points de large et plus, les
      boutons des modes sont sur une seule rangée au lieu de deux colonnes
      (quatre pour la caissière, cinq avec l'ardoise pour le manager, par
      `:has` ; sans `:has`, l'ardoise passe dessous), et moins hauts sous
      500 points de haut. Avant : à 960 × 430 (la tablette avec les barres
      d'Android), la deuxième rangée de boutons réduisait à 0 la zone
      « Restant / Monnaie ». Mesuré après (Odoo du client) : caissière à
      960 × 430, boutons de 41 points, « Restant » entier (243–274),
      « Valider » entier (352–422), la ligne de paiement reste cachée
      comme avec deux modes ; caissière et manager à 960 × 600 :
      « Restant » et la ligne de paiement visibles ; manager à 960 × 430 :
      « Restant » caché et « Valider » coupé de 9 points (sous « Mettre
      sur ardoise » ; avant : 0 et « Valider » hors de l'écran) ;
      téléphone 390 × 844 : deux colonnes, tout visible. Un téléphone tenu
      droit garde deux colonnes.
  - **Reconnaissance des modes du client.** Un mode créé à la main est
    reconnu par son nom, sans casse ni accents, dans toutes les langues de
    la base, s'il est l'un des noms connus ou commence par ses mots :
    « Orange money », « Orange », « OM », « Orange Mobile Money »
    (« Orange Money Douala ») ; « Mobile money », « MoMo », « MTN MoMo »,
    « MTN Mobile Money » (« Mobile money MTN ») ; « Banque », « Bank »
    (« Banque Atlantique ») ; un mode d'espèces est Espèces quel que soit
    son nom. « Carte bancaire », « Virement » ou le seul nom d'une banque
    ne sont pas reconnus. Sur la caisse, un mode reconnu est gardé ; hors
    de la caisse, il est repris s'il peut servir tel quel (saisi à la
    main, de la société, sur un journal de banque actif dans la monnaie de
    la société, pas le journal d'un autre des quatre modes). Il n'est
    jamais renommé ni supprimé ; rien n'est retiré de la caisse.
    - Un mode du client de ce nom qui ne peut pas servir (mode d'espèces,
      terminal, QR code, compte client, journal archivé, autre devise,
      journal déjà pris par un autre des quatre modes) reste tel quel,
      hors de la caisse : la caisse reçoit un second mode de ce nom, saisi
      à la main, et la notification nomme le mode du client et dit
      pourquoi (« … n'est pas repris pour Orange Money : c'est un mode
      d'espèces… ; le mode Orange Money de la caisse est donc un second
      mode de ce nom », puis « Rien d'autre n'a été créé en double »). Le
      journal créé ne porte jamais le nom d'un journal existant : il
      devient « Orange Money (2) ».
    - Un mode du client que le module ne reconnaît pas (« Carte
      bancaire ») reste sur la caisse, après les quatre : la notification
      le nomme, et dit s'il est sur le même journal que Banque (deux
      boutons pour le même compte).
    - Le rang est un champ du mode : une autre caisse qui a l'un de ces
      modes voit aussi ses boutons dans cet ordre ; la notification la
      nomme (rien n'est ajouté ni retiré sur cette caisse).
    - « Ardoise client » manquante sur la caisse (caisse d'une société
      créée après l'installation) : ajoutée par la pose
      (`_aite_restaurant_ajouter_ardoise` d'`aite_house_restaurant`), donc
      rangée après les quatre au lieu d'arriver, sans rang, à la mise à
      niveau suivante.
  - **Mise à niveau depuis 18.0.1.0.3, 18.0.1.0.4 ou 18.0.1.0.5.**
    - Odoo refuse de changer les modes d'une caisse ouverte
      (`payment_method_ids` est interdit en session ouverte ; seul le rang
      d'un mode peut s'écrire, dans les deux versions). Si la caisse est
      ouverte et qu'un mode est à ajouter, rien n'est fait, la mise à
      niveau ne s'arrête pas, et la notification dit : « la caisse
      « Restaurant » est ouverte (session …) … Fermez la caisse (« Fermer
      la caisse », contrôle de fermeture), puis relancez Point de Vente →
      Configuration → « Poser la carte Le Messager » (ou la mise à jour du
      module) ». Rien n'est noté : la pose suivante le fait. Le contrôle
      de fermeture de cette session montre donc encore les seuls modes
      d'avant (Espèces, Mobile Money, Ardoise).
    - Caisse fermée : Orange Money et Banque ajoutés, boutons rangés, la
      notification le dit (« Rechargez la caisse sur chaque tablette pour
      voir les nouveaux boutons »). Le registre « posé une fois »
      (`mode_paiement:<caisse>:<mode>:<id>`, `modes_paiement:<caisse>`)
      n'est écrit qu'une fois le travail fait.
    - Ensuite, les modes sont au client : un mode retiré de la caisse n'est
      pas remis (la notification le dit ; reconnu par son id, un mode
      seulement renommé n'est pas « retiré »), un ordre changé est gardé ;
      une mise à niveau suivante ne change rien.
    - Mobile Money retiré de la caisse par le client avant la mise à
      niveau : pas remis (la notification le dit).
  - **Fermeture de la caisse.** Les espèces se comptent ; Orange Money,
    Mobile Money et Banque se contrôlent : chacun a son montant du jour, et
    un mode qui a reçu des paiements a sa case, au nom du mode
    (« … Comptage » ou « … Nombre » selon la traduction chargée par Odoo),
    déjà remplie : une différence tapée ouvre « Écart de règlement »,
    comme pour les espèces. Avec cinq blocs, la fenêtre défile pour
    atteindre « Comptage de caisse ». À la fermeture, Odoo crée un
    paiement par mode dans son journal (Orange Money dans « Orange
    Money », Banque dans « Banque »). Guide du restaurant mis à jour
    (écran de paiement, monnaie, fermeture du soir).
  - **Le code.** `models/plan_paiement.py` (sans Odoo : modes, alias,
    `nom_normalise`, `cle_du_mode`, `nom_libre`, `modes_a_faire`,
    `ordre_des_modes`) ; `models/carte.py` (`_poser_modes_paiement`,
    `_raison_non_reprise`, `_journal_du_mode`, `_bilan_modes`) ;
    `static/src/scss/paiement.scss`. `aite_resto_messager_demo` : les
    modes sont reconnus par leur nom (plus par leur place sur la caisse) ;
    chaque journée de test a une addition en Orange Money et une en
    Banque.
  - **Les tests.** Sans Odoo (`tests/restaurant/test_messager_logic.py`,
    `TestModesDePaiement`, 11 tests) : ordre, noms normalisés, modes
    reconnus (dont les noms qui commencent par un alias, et ceux qui ne
    doivent pas l'être), nom libre d'un journal, base neuve, modes repris,
    modes retirés ou absents, modes du client rangés après les quatre,
    ordre déjà juste. Dans Odoo (`tests/test_modes_paiement.py`,
    20 tests) : base neuve (quatre modes dans l'ordre puis l'ardoise,
    journaux, Banque sur le journal du plan comptable, un seul mode
    d'espèces, registre avec l'id de chaque mode) ; pose rejouée sans
    effet ; mise à niveau depuis 18.0.1.0.5 avec des ventes (mêmes modes,
    journaux et paiements) ; « Orange money » et « Banque Atlantique » du
    client repris ; « Orange Money » d'espèces du client non repris et
    signalé (journal « Orange Money (2) ») ; « OM » sur le journal de
    Mobile Money non repris et signalé ; « Carte bancaire » sur le journal
    de banque signalée ; autre caisse qui partage Mobile Money nommée ;
    ardoise manquante ajoutée après les quatre ; ardoise arrivée après la
    pose rangée une fois ; mode renommé pas
    « retiré » ; « OM » déjà sur la caisse gardé ; Mobile Money retiré
    avant la mise à niveau non remis ; Banque sans le journal du plan
    comptable (journal « Banque » créé, puis repris) ; caisse ouverte
    (rien ne change, notification, puis pose après la fermeture) ; caisse
    ouverte sans rien à ajouter ; Orange Money retiré par le client non
    remis (deux poses) ; ordre changé par le client gardé ; ventes en
    Orange Money, Banque et Espèces, contrôle de fermeture et fermeture,
    paiements comptables dans les journaux « Orange Money » et « Banque ».
    `aite_pos_restaurant` : `test_especes_et_mobile_money_seuls` tient
    compte de la carte du Messager quand elle est installée.
    `aite_resto_messager_demo` :
    `test_ventes_dans_les_quatre_modes_de_paiement`.
  - **Après deux revues** (logique et comptabilité ; caisse et textes) :
    second mode « Orange Money » créé sans le dire → dit, et journal à
    nom libre ; noms approchants (« Banque Atlantique ») reconnus ; mode du
    client sur le journal de Banque signalé ; mode renommé n'est plus
    « retiré » (registre par id) ; autre caisse qui partage un mode
    nommée ; mode du client sur le journal d'un autre mode ou sur un
    journal archivé non repris ; ardoise d'une nouvelle société rangée
    après les quatre ; écran de paiement sur une rangée de quatre à 960 ×
    430 ; guide (monnaie rendue en espèces seulement, cases au nom du
    mode, défilement jusqu'à « Comptage de caisse ») ; français de la
    notification (accords, ardoise « réservée au manager », cas « seul
    l'ordre change ») ; citation du client mot pour mot ; réponse à Q56
    notée dans le périmètre.
  - **Résultats.** Sans Odoo : 95 tests, tous passent. Bases neuves
    (`aite_pos_restaurant` et `aite_resto_messager`, parcours à l'écran
    compris, avec `paiement.scss`), 449 tests : Odoo du client 3 échecs
    (`test_familles_orphelines`, `test_pas_de_partage_hors_mode`,
    `test_addition_groupee`), Odoo récent 4 échecs (les mêmes et
    `test_sans_facturation_odoo_refuse_le_rapport_de_session`) : les mêmes
    qu'avant, aucun nouveau (un passage précédent sur Odoo récent avait en
    plus `test_deplacement_apres_un_abandon`, instable connu, repassé seul :
    8 sur 8) ; 88 tables, aucune 13. Démonstration : 12 tests, aucun échec,
    sur les deux ; 60 ventes : Espèces 32, Mobile Money 15, Orange Money 6,
    Banque 6, Ardoise 1. Mise à niveau réelle depuis 639b1f6 (18.0.1.0.5),
    base de démonstration, sur les deux versions (`-u aite_pos_restaurant`
    sur l'Odoo du client, `-u aite_resto_messager` sur l'Odoo récent ;
    c'était avant le dessin portrait : pour cette livraison,
    `-u aite_pos_restaurant` sur les deux Odoo) :
    session POS/00007 ouverte avec une addition en Espèces (4 000) et une
    en Mobile Money (6 000) ; deux mises à niveau caisse ouverte : rc 0,
    notification « … est ouverte (session POS/00007) … », modes, journaux,
    paiements et registre identiques à avant ; contrôle de fermeture avec
    les modes d'avant (Espèces 4 000, Mobile Money 6 000, Ardoise 0),
    session fermée, paiement de 6 000 dans le journal « Mobile Money » ;
    mise à niveau suivante : Orange Money (nouveau journal BNK3) et Banque
    (journal BNK1 du plan comptable) ajoutés, ordre 1 à 5, registre
    `mode_paiement:1:<mode>:<id>` et `modes_paiement:1` ; suivante sans
    effet ; paiements passés identiques ; aucune erreur (seulement des
    DeprecationWarning de l'Odoo du client). Captures sur une base neuve
    (Odoo du client, 960 × 600) : boutons dans l'ordre Orange Money,
    Mobile Money, Banque, Espèces ; une vente dans chacun des quatre
    modes ; contrôle de fermeture avec chaque mode à son montant.
  - **À savoir.** « Banque » couvre la carte et le virement : le client
    n'a pas dit lequel ; un seul mode, saisi à la main. Odoo rend la
    monnaie en espèces même quand le montant tapé dépasse l'addition sur
    Orange Money, Mobile Money ou Banque (comportement d'Odoo, déjà vrai
    pour Mobile Money) : le guide dit de taper le montant exact reçu ;
    un garde-fou à « Valider » toucherait la caisse générique, non fait.
    La séquence est aussi écrite, une fois, sur « Ardoise client » et sur
    les modes du client restés sur la caisse (placés après les quatre) ;
    c'est leur seul changement. Un mode ajouté plus tard par Odoo ou par
    un module (séquence 0) passe avant les quatre : le client le range
    dans Point de Vente → Configuration → Modes de paiement. Une société
    sans entrepôt fait échouer toute la pose (`_caisse_restaurant` hors du
    point de sauvegarde, déjà vrai en 18.0.1.0.5 ; vu seulement sur une
    société créée par programme). **Non essayé** sur la base du client, la
    vraie tablette ni sur Odoo Enterprise.

- **`aite_pos_restaurant` 18.0.1.0.21, `aite_resto_messager` 18.0.1.0.6 — le
  plan en portrait sur la tablette, le ticket de 80 mm sans marges
  (18/12/2026)** (demande du Messager : « Il y a trop d'espace vide et les
  tables sont trop petites. Il faut augmenter la taille ; les employés vont
  travailler avec cette orientation de l'écran » — tablette tenue en
  portrait ; et, pour le ticket, « trop d'espace entre les bordures et
  l'écriture »). Mêmes versions que les quatre modes de paiement (entrée
  précédente) : la livraison n'était pas encore partie, les deux travaux
  sont livrés ensemble.
  - **Avant** : en portrait, la caisse montrait le dessin paysage réduit à
    l'échelle 0,59 : sur 600 × 960 points, le plan occupait le haut de
    l'écran et laissait 436 points vides dessous (56 % de la place du plan
    vide) ; tables de Hall de 89 × 24 points, soit 4,3 mm de haut.
  - **Après** : quand la place du plan est plus haute que large, la caisse
    montre un dessin portrait de la salle, organisé comme le dessin du
    client (Hall 1 à gauche, Hall 2 à droite, entrée en haut, VIP 1,
    Bridge, VIP 2 et Comptoir au milieu, mêmes numéros dans le même
    ordre). En paysage (960 × 600, 1366 × 768), rien ne change. La caisse
    bascule à la rotation, sans recharger. Une table ajoutée ou déplacée
    (de plus de 10 pixels) : sa salle revient au dessin paysage (jamais
    une table cachée ou posée sur une autre), la caisse nomme la table
    sous le plan, et le bilan de la pose le dit avec la marche à suivre.
    « Modifier le plan » : dessin paysage d'Odoo, comme avant. Téléphone :
    la liste, comme avant.
  - **Mesures** (tablette du Messager, Lenovo Tab 3 8 Plus, 8 pouces,
    1920 × 1200 pixels, vue en 600 × 960 points ; base neuve, Odoo du
    client) :

    | Écran                          | Avant                          | Après                           |
    |--------------------------------|--------------------------------|---------------------------------|
    | Salle, portrait 600 × 960      | échelle 0,59 ; 56 % vide       | échelle 1 ; 5,6 % vide          |
    | Table de Hall                  | 89 × 24 points (15,9 × 4,3 mm) | 120 × 54 points (21,5 × 9,7 mm) |
    | Table du centre (VIP, Bridge)  | 89 × 27 points (15,9 × 4,9 mm) | 74 × 67 points (13,3 × 12,0 mm) |
    | À emporter, portrait 600 × 960 | 87 × 62 points ; 56 % vide     | 106 × 119 points (19,0 × 21,4 mm) ; 6 % vide |
    | Salle, portrait 600 × 830      | échelle 0,59 ; 47 % vide       | échelle 0,84 ; Hall 101 × 45 points (18,1 × 8,2 mm) |
    | Salle, paysage 960 × 600       | Hall 112 × 31 points           | identique, au pixel près        |

    En 600 × 830 (barre du navigateur visible), la hauteur limite le
    dessin : 13 tables empilées dans 673 points ; il reste environ 16 % de
    vide sur les côtés.
  - **Le mécanisme** (`aite_pos_restaurant`, générique) : champs
    `aite_portrait_*` des salles (cadre largeur × hauteur, image portrait)
    et des tables (place portrait et sa référence : la place paysage et la
    salle au moment de la pose), envoyés à la caisse, visibles en mode
    développeur ; une place portrait tapée à la main prend d'elle-même sa
    référence ; `static/src/utils/plan_portrait.js` (fonctions pures,
    essayées sous node) ; cette version ajoute des colonnes.
  - **La pose** (`aite_resto_messager`, à chaque pose : installation, mise
    à niveau, menu « Poser la carte Le Messager », après les deux salles
    et avant les modes de paiement) : « Salle » reçoit un cadre portrait
    de 600 × 800 et l'image portrait des noms des blocs
    (`data/fond_salle_portrait.png`, seulement si son image paysage est
    celle du module) ; « À emporter » un dessin de 5 colonnes × 6 rangées ;
    seule la place portrait d'une table restée à sa place du plan du
    module est écrite ; une table du client n'est jamais touchée et le
    bilan la nomme. Lancée par « -u aite_resto_messager » seul alors
    qu'`aite_pos_restaurant` n'est pas à jour, la pose ne fait rien et le
    bilan demande « -u aite_pos_restaurant ».
  - **Ticket de 80 mm** : il est désormais imprimé à sa vraie taille,
    centré dans la largeur du papier, sans la marge de la page
    (`@page { margin: 0 ; padding: 0 }`). Mesuré sur le PDF imprimé par le
    navigateur : sur 80 mm, le texte du ticket allait de 17,2 mm à gauche
    à 15,2 mm à droite, réduit ; il va maintenant de 6,9 mm à 7,1 mm, à sa
    vraie taille (ticket d'espèces : 4,8 et 5,0 mm ; sur du 72 mm : 3,2 et
    3,0 mm). Le résultat sur le papier dépend aussi du pilote de
    l'imprimante (format de papier déclaré, marges non imprimables) : à
    vérifier par un ticket d'essai sur l'Xprinter du restaurant.
  - **Mise à niveau** : `-u aite_pos_restaurant` (qui met aussi à niveau
    `aite_resto_messager` ; « -u aite_resto_messager » seul ne suffit pas
    pour cette version, sur aucun des deux Odoo) ; rejouée, elle ne
    réécrit rien.
  - **Fusion des deux travaux** (modes de paiement et dessin portrait, faits
    en parallèle depuis 18.0.1.0.5) : `_poser` pose le dessin portrait puis
    les modes de paiement ; un seul conflit, dans `models/carte.py`, résolu
    en gardant les deux. Quand une pose change à la fois le plan et les
    modes (mise à niveau caisse fermée, le cas recommandé), la notification
    ne dit qu'une fois de recharger la caisse, après le texte des modes :
    « Rechargez la caisse sur chaque tablette pour voir le nouveau plan et
    les nouveaux boutons ». Vérifié après la fusion : tests sans Odoo
    110 (tous passent, dont `plan_portrait.js` sous node) ; bases neuves,
    468 tests (`/aite_pos_restaurant,/aite_resto_messager`) : Odoo du
    client 3 échecs, Odoo récent 4 échecs, les mêmes qu'avant (aucun
    nouveau ; `test_plan_portrait` et les 21 tests des modes de paiement,
    dont celui de la consigne unique, passent) ; mise à niveau réelle par `-u aite_pos_restaurant` depuis
    9a9fee2 (18.0.1.0.3), 639b1f6 (18.0.1.0.5) et 2a2152e (les modes seuls)
    sur l'Odoo du client (depuis 639b1f6 aussi sur l'Odoo récent), base de
    démonstration, caisse ouverte avec une vente en Espèces et une en
    Mobile Money : 1er passage caisse ouverte — dessin portrait posé (58 et
    30 tables sur 58 et 30, cadres 600 × 800, image portrait), modes non
    touchés et notification ; fermeture ; 2e passage — Orange Money et
    Banque ajoutés, dessin portrait inchangé (même empreinte) ; 3e passage
    sans aucun changement ; plan paysage (md5 de la géométrie) identique
    avant et après depuis 639b1f6 et 2a2152e, et depuis 9a9fee2 égal à
    celui des deux autres (renumérotation et « À emporter » des
    migrations existantes) ; paiements passés identiques ; 0 ERROR.
    Captures 600 × 960 (Salle, À emporter, écran de paiement) et 960 × 600
    sur la base venue de 639b1f6 : portrait à l'échelle 1, 5,6 % vide,
    Hall 120 × 54, aucun chevauchement ; paysage à l'échelle 0,7488 comme
    avant.
  - **Non essayé** sur la base du client, la vraie tablette (rotation,
    plein écran, au doigt), l'imprimante du restaurant ni Odoo Enterprise.
- **`aite_resto_messager` 18.0.1.0.6 — nouveau plan de la salle, 40 tables
  à emporter (19/12/2026)** (demandes du client du 18/12/2026, plan dessiné
  à la main : VIP plus petits, « créer un espace après chaque 6 tables
  partant du bas » dans les halls, 40 tables à emporter ; maquette portrait
  validée avec lui). Même version que les deux entrées précédentes (pas
  encore livrée) ; `aite_pos_restaurant` 18.0.1.0.21 inchangé ;
  `aite_resto_messager_demo` 18.0.1.0.5 → **18.0.1.0.6** (sa description
  seulement : ses données de test, aux tables 1 à 10, ne changent pas).
  - **Salle « Salle » : 47 tables** (58 avant) — Hall 1 13, Hall 2 13,
    VIP 1 6, Bridge 4, VIP 2 7, Comptoir 4 :
    - **VIP 1** (200 à 205) : 205 204 / 203 202 / 201 200, une colonne à
      gauche, une à droite, le milieu libre ;
    - **VIP 2** (100 à 106) : 106 105 / 104 103 102 / 101 100 ;
    - **halls** : un espace après chaque groupe de 6 tables en partant du
      bas — entre 10 et 11 et entre 17 et 18 (Hall 1), entre 28 et 29 et
      entre 34 et 35 (Hall 2) ;
    - **tables retirées** : 107 à 111 et 206 à 211, **archivées, jamais
      supprimées** (leurs ventes restent dans les rapports).
  - **Dessin paysage** (cadre inchangé 1 016 × 621, donc même échelle) :
    tables de hall 150 × 40 (41 avant), 5 pixels entre deux tables d'un
    groupe, 17 entre deux groupes (3,4 fois plus) ; VIP sur trois colonnes
    (gauches 196, 437, 679 ; rangées à 100, 150, 200 et 390, 440, 490 ;
    150 × 46), Bridge et Comptoir à leur place. Les noms des blocs ne
    bougent pas : `data/fond_salle.png` refaite est identique à l'octet
    près (même empreinte).
  - **Dessin portrait** (600 × 800, comme la maquette) : halls 120 × 52
    (54 avant), 6 pixels entre deux tables, 20 entre deux groupes ; VIP 1
    sur deux colonnes (gauche et droite), VIP 2 sur trois, Bridge centré,
    tables de 101 × 67 ; Comptoir sur quatre colonnes (74 × 67), son nom
    écrit 14 pixels plus haut que les autres (« COMPTOIR » est plus large
    que la table 4 : la pastille rouge de cette table en cachait le « O ») ;
    `data/fond_salle_portrait.png` refaite (nouvelle empreinte, l'ancienne
    gardée pour la reconnaître).
  - **Salle « À emporter » : 40 tables, 300 à 339** (330 à 339 nouvelles,
    1 place), de gauche à droite puis de haut en bas : paysage 8 colonnes
    × 5 rangées (112 × 105), portrait 5 colonnes × 8 rangées (106 × 85).
  - **Mise à niveau** (`-u aite_pos_restaurant`, depuis 18.0.1.0.5 ou
    plus ancien, ou la première version de 18.0.1.0.6) — fonctions pures
    `etat_nouveau_plan`, `etat_retrait`, `nouveau_plan_a_faire`
    (`models/plan_salle.py`), pose `_poser_nouveau_plan` (`models/carte.py`) :
    - une table du plan restée à sa place du plan de 58 tables (à 10
      pixels près, active, seule table active de son numéro, dans la salle
      du module)
      prend sa nouvelle place et sa nouvelle taille (même enregistrement :
      additions et ventes avec ; forme et places assises non touchées) ;
      une table retirée restée à sa place est archivée ;
    - **tout ou rien** : tant que la caisse est ouverte, ou qu'une table à
      retirer a une commande ouverte ou un groupe ouvert, sur elle ou sur
      une table réunie à elle, rien ne bouge dans « Salle » et rien n'est
      archivé (sinon une
      table retirée resterait sous une table déplacée à sa place, et une
      tablette non rechargée montrerait des tables archivées) ; la
      notification dit quoi faire (« Fermez la commande de la table 107
      (encaissez-la ; …) et fermez la caisse, puis relancez « Poser la carte
      Le Messager » ») ; le dessin portrait de « Salle » attend avec lui ;
    - des tables réunies sur la caisse **sans** commande ouverte (réunion
      restée d'un service : Odoo 18 ne sépare des tables qu'à
      l'encaissement, ou quand on fait glisser la table hors du groupe) sont
      séparées par la pose, caisse fermée, si l'une est à retirer ou à
      déplacer (la notification le dit) ; sans cela une table retirée
      réunie à une autre ne pouvait jamais l'être (la consigne « encaissez
      la commande » était impossible à suivre) ;
    - seules les tables **actives** comptent : une table archivée
      (« Supprimer » dans la caisse archive) n'empêche rien et n'est jamais
      touchée (une 111 archivée encore réunie à la 110 bloquait tout ; un
      double archivé de la 107 l'empêchait d'être retirée ; une 105
      d'origine archivée faisait oublier sa copie active) ; deux tables
      actives du même numéro ne sont pas touchées, la notification le dit
      (« Plusieurs tables actives portent le numéro 107… ») ;
    - une table déplacée par le client n'est jamais touchée (la
      notification la nomme) ; une table retirée qu'il a déplacée n'est pas
      archivée (il s'en sert peut-être ; une table archivée ne se réactive
      qu'en mode développeur) : la notification lui dit de la retirer
      lui-même si elle ne sert plus ;
    - « À emporter » : 330 à 339 créées (sauf numéro déjà porté par une
      table du client) et 300 à 329 restées à leur place remises en 5
      rangées de 8, même caisse ouverte (rien n'y est retiré) ; la
      consigne dit alors « Rechargez la caisse … pour voir la salle « À
      emporter » de 40 tables » (pas « le nouveau plan », qui attend) ;
    - anciens dessins gardés pour les reconnaître (`TABLES_0105`,
      `TABLES_EMPORTER_0105`, `PORTRAIT_0105`, `PORTRAIT_EMPORTER_0105`,
      ancienne empreinte de l'image portrait) ; registre
      `salle_plan_0106:<caisse>` et `salle_emporter_40:<caisse>` : une fois
      posé, le plan est au client ; rejouée, la mise à niveau ne change
      rien.
  - **Revue contradictoire** (corrigé avant livraison) : tables réunies
    sans commande, tables archivées, numéros en double (voir plus haut) ;
    la consigne de recharger ne promet plus « le nouveau plan » quand il
    attend ; « Tables 107 à 111 et 206 à 211 » écrit partout de la même
    façon ; le nom COMPTOIR au-dessus de la pastille rouge en portrait.
  - **Vérifié** : tests sans Odoo 125 (tous passent) ; bases neuves,
    478 tests (`/aite_pos_restaurant,/aite_resto_messager`) : Odoo du
    client 3 échecs, Odoo récent 4 échecs, les mêmes qu'avant
    (aucun nouveau ; quatre tests du nouveau plan ajoutés : tables réunies
    sans commande séparées, table réunie à une table servie qui attend,
    tables archivées qui ne comptent pas, numéro porté par deux tables) ;
    démonstration : 12 tests, aucun échec. Mise à niveau
    réelle par `-u aite_pos_restaurant`, base de démonstration :
    - depuis **639b1f6** (18.0.1.0.5, le cas du client), sur les deux Odoo,
      caisse ouverte avec une vente payée (table 5) et une **commande
      ouverte sur la table 107** : 1er passage — « Salle » inchangée (58
      tables, aucune archivée), « À emporter » 40 tables, notification
      « … attend : la table 107, qui doit être retirée, est encore servie
      … ; la caisse est ouverte … Fermez la commande de la table 107 … et
      fermez la caisse, puis relancez … » ; la 107 encaissée et la caisse
      fermée, 2e passage — 37 tables déplacées, 11 archivées, la vente de
      la 107 sur sa table archivée, dessin portrait et modes de paiement
      posés, une seule consigne de recharger ; 3e passage sans aucun
      changement ; 0 ERROR ;
    - depuis **93a7dd2** (première version de 18.0.1.0.6, dessin portrait
      déjà posé), même scénario : le dessin portrait d'avant reste valable
      au 1er passage, remplacé au 2e (les 47 places portrait, le Comptoir
      compris, et la nouvelle image) ;
    - depuis **9a9fee2** (18.0.1.0.3, plan numéroté 1 à 34 avec le bloc
      « À emporter »), caisse fermée : un seul passage renumérote, crée la
      salle « À emporter » et pose le nouveau plan ;
    - les quatre bases finissent avec les mêmes tables, actives et
      archivées, aux mêmes places et tailles (paysage et portrait) ; seule
      différence, depuis 93a7dd2 : les tables archivées gardent leur place
      portrait d'avant (sans effet, elles ne sont plus sur le plan).
    Captures (Playwright, base venue de 639b1f6) : 600 × 960 — « Salle »
    en portrait à l'échelle 1, tables de hall 120 × 52 points (9,3 mm),
    espace entre groupes 20 points (6 entre deux tables), aucun
    chevauchement, COMPTOIR lisible au-dessus de la pastille rouge de la
    table 4 ; « À emporter » 5 × 8, tables 106 × 85 ; 960 × 600 —
    échelle 0,7488 comme avant, tables de hall 112 × 30 (5,4 mm), espace
    entre groupes 12,7 points (3,7 entre deux tables) ; « À emporter »
    8 × 5, tables 84 × 79.
  - **Non essayé** sur la base du client, la vraie tablette ni Odoo
    Enterprise.
- **`aite_pos_restaurant` 18.0.1.0.22, `aite_resto_messager` 18.0.1.0.7 —
  pas de nombre de personnes pour les tables à emporter (19/12/2026)**
  (réponse du client : « Les tables à emporter doivent-elles demander le
  nombre de personnes ? Non c'est pas nécessaire » ; « Banque » reste un
  seul bouton pour la carte et le virement, rien à changer).
  `aite_resto_messager_demo` 18.0.1.0.6 inchangé.
  - **Réglage par salle** (`aite_pos_restaurant`) : case « Demander le
    nombre de personnes » sur chaque plan de salle (Point de Vente →
    Configuration → Plans de salle), cochée d'office, rubrique « À
    l'ouverture d'une table » avec une phrase qui dit ce que fait la case
    cochée ou décochée ; envoyée à la caisse avec les salles. Décochée :
    - toucher une table libre de cette salle demande le code de
      l'employé (inchangé), puis ouvre l'écran de commande **sans l'étape
      « combien de personnes ? »** ;
    - l'écran de commande ne montre pas le bouton « N personnes » (ni dans
      la rangée de boutons, ni dans « Actions » sur petit écran) tant que
      l'addition compte 1 personne ; une addition venue d'une autre salle
      par « Déplacer ou réunir » (ou ouverte avant la mise à niveau) avec
      plus d'une personne garde son nombre, et le bouton reste là pour la
      ramener à 1 ;
    - l'en-tête du ticket d'Odoo n'imprime pas « Invités : 1 » pour ces
      tables (le nombre enregistré ne change pas) ;
    - déplacer une addition (ou une part) vers une table libre de cette
      salle ne demande pas non plus le nombre de personnes ;
    - le code, les niveaux, le verrouillage du plan, la table tapée par son
      numéro (hors plan) ne changent pas.
  - **Combien de personnes est enregistré : 1, pas 0.** Ce qui lit le nombre
    de personnes a été relu : les compteurs « Personnes et tables » et le
    rapport de fermeture (0 personne = « vente sans table », pas une table
    servie), la synchronisation du serveur (une table à 0 est remise à 1
    avec une note), l'heure d'ouverture de la table (posée seulement à
    partir d'une personne), Odoo lui-même (`customer_count || 1` au
    chargement), le déplacement d'une part, les parts égales, l'en-tête du
    ticket d'Odoo (le nombre de personnes, seulement s'il n'est pas 0). Avec
    1, une table à emporter compte **une table et une personne** dans
    « Personnes et tables » et le rapport de fermeture, a son heure
    d'ouverture et n'est jamais prise pour une vente sans table ; avec 0,
    elle aurait disparu des tables servies. Une addition déjà ouverte garde
    son nombre.
  - **Le Messager** (`aite_resto_messager`, une seule fois par caisse,
    registre `reglage:personnes_emporter:<caisse>`) : la case est décochée
    sur « À emporter », jamais sur « Salle » ni sur une salle du client ;
    même caisse ouverte (la tablette le voit à son prochain chargement) ;
    une fois posé, le réglage est au client : s'il recoche la case, une
    mise à niveau ne la décoche plus (la notification le dit une fois :
    seconde clé `reglage:personnes_emporter_client:<caisse>`) ; salle « À
    emporter » supprimée ou archivée : rien n'est fait. Notification de
    mise à niveau : « Salle « À emporter » : la caisse ne demande plus le
    nombre de personnes quand on ouvre une de ses tables, et le bouton du
    nombre de personnes (« 2 personnes ») n'y apparaît plus ; une addition
    ouverte sur une de ces tables compte 1 personne (une table déjà
    ouverte, ou venue de la salle « Salle » par « Déplacer ou réunir »,
    garde son nombre, et le bouton reste alors là pour le corriger). La
    salle « Salle » le demande toujours. … Pour que la caisse le demande de
    nouveau : Point de Vente → Configuration → Plans de salle → « À
    emporter », cochez la case « Demander le nombre de personnes » ; une
    mise à niveau ne la décochera plus. »
  - **Vérifié** : tests sans Odoo 131 (125 + 6 : les fonctions de
    `static/src/utils/personnes.js` jouées par Node, la règle de pose) ;
    bases neuves, 490 tests (`/aite_pos_restaurant,/aite_resto_messager`,
    12 nouveaux : 3 sur le réglage et le formulaire, 8 sur la pose du
    Messager, 1 parcours en caisse `AiteSansPersonnesTour`) : Odoo du
    client 3 échecs, Odoo récent 4 échecs, les mêmes qu'avant (aucun
    nouveau). Le parcours : table libre d'une salle sans question → code
    seul, 1 personne, pas de bouton ; réouverture ; table de l'autre salle
    → la question revient ; une part déplacée vers une table de la salle
    sans question → pas de question, la part y arrive à 1. Mise à niveau
    réelle par `-u aite_pos_restaurant`, base de démonstration, caisse
    ouverte avec une **commande ouverte sur la table 300 (2 personnes)** :
    - depuis **39390da** (18.0.1.0.21 / 18.0.1.0.6, le cas du client), sur
      les deux Odoo : 1er passage — « À emporter » décochée, « Salle »
      cochée, la commande de la 300 garde 2 personnes, notification
      ci-dessus ; la 300 encaissée et la caisse fermée, 2e et 3e passages
      sans aucun changement ; 0 ERROR ;
    - depuis **639b1f6** (18.0.1.0.5), Odoo du client : 1er passage, caisse
      ouverte — réglage posé avec la salle « À emporter » de 40 tables, le
      nouveau plan de « Salle » et les modes de paiement attendent la
      fermeture (comme avant) ; caisse fermée, 2e passage — plan et modes
      posés, le réglage n'est pas reposé ; 3e passage sans changement ; 0
      ERROR.
    Captures (Playwright, 600 × 960, base venue de 39390da) : table 300
    touchée → « Table 300 — votre code », code tapé → écran de commande
    directement (1 personne, « Table 300 · ouverte par Brice »), « Actions »
    sans bouton « N personnes » ; table 14 de « Salle » → « Table 14 —
    combien de personnes ? » toujours là, « Actions » montre « 2
    personnes » ; formulaire du plan « À emporter » avec la case décochée et
    sa phrase.
  - **Non essayé** sur la base du client, la vraie tablette ni Odoo
    Enterprise. Le guide PDF n'est pas régénéré (le HTML est à jour).
  - **Corrigé après les deux contrôles contradictoires** (même version) :
    - le bouton « N personnes » reparaît sur une table d'une salle sans
      question tant que l'addition y a plus d'une personne (venue de
      « Salle » par « Déplacer ou réunir », ou ouverte avant la mise à
      niveau) : avant, ce nombre ne pouvait plus être corrigé ; ramenée à
      1, le bouton disparaît (`boutonPersonnesVisible`) ;
    - l'en-tête du ticket d'Odoo (Odoo du client) n'imprime plus
      « Invités : 1 » pour ces tables (`personnesDuTicket`, dans
      `getReceiptHeaderData` ; le nombre enregistré ne change pas) ;
    - le bilan « votre choix est gardé » n'est dit qu'une fois (seconde clé
      `reglage:personnes_emporter_client:<caisse>`), comme les autres
      réglages du registre qui gardent le choix du client ;
    - textes : « 4 personnes » remplacé par « le bouton du nombre de
      personnes (« 2 personnes ») » dans l'aide, le formulaire et le
      bilan ; fin du bilan « Pour que la caisse le demande de nouveau : …
      cochez la case … ; une mise à niveau ne la décochera plus » ; titre
      « Tables » devant la liste des tables du formulaire du plan de salle ;
      guide (paragraphe des plans de salle déplacé hors du §2.2 avec son
      titre, le manager peut changer la case, « Règle d'or » qui nomme
      « Service à table contrôlé », légende « Gris », parts égales qui
      proposent 2 sur une table à 1 personne, versions de la carte
      d'identité) ; ROADMAP (colonnes Fichiers et État des lignes 16, 18,
      19) ; `docs/INSTALLATION.md` (version d'`aite_pos_restaurant`).
    - Vérifié : tests sans Odoo 132 (tous passent) ; bases neuves, 490
      tests : Odoo du client 3 échecs (test_familles_orphelines,
      test_pas_de_partage_hors_mode, test_addition_groupee), Odoo récent 4
      (les mêmes + test_sans_facturation_odoo_refuse_le_rapport_de_session),
      aucun nouveau ; `AiteSansPersonnesTour` vérifie aussi l'en-tête du
      ticket (0 pour une table sans question, 3 pour une table de l'autre
      salle) et une table à 3 personnes déplacée sur une table libre sans
      question : elle garde 3, le bouton « 3 personnes » est là, ramenée à
      1 il disparaît ; mises à niveau réelles depuis 39390da (les deux Odoo)
      et 639b1f6 (les deux Odoo), caisse ouverte avec une commande ouverte
      sur la 300 (2 personnes), puis caisse fermée, puis une troisième sans
      changement : 0 ERROR, versions 18.0.1.0.22 / 18.0.1.0.7 /
      18.0.1.0.6 ; captures finales (deviceScaleFactor 2) : table 300
      ouverte sans question, table 14 avec la question, formulaires des
      deux plans de salle.
- **`aite_pos_restaurant` 18.0.1.0.22 — « J'envoie » refusé sur une
  tablette en retard, R29 en boucle (19/12/2026)** (vidéo du Messager :
  « lorsque l'on ajoute un nouvel article dans une commande déjà envoyée,
  ça ne part pas » ; R29, « Rien n'est parti : un autre poste a modifié
  cette table », à chaque toucher de « J'envoie »). Même version que la
  case « Demander le nombre de personnes ». Livrée dans les zips express
  18.0.1.0.7 du 19/12/2026 (commit d834346).
  - **Cause** (reproduite) : Odoo 18 publié après mars 2025 date chaque
    envoi en cuisine ou au bar avec l'horloge de la tablette
    (`updateLastOrderChange` → `metadata.serverDate`), et son serveur
    (`_ensure_to_keep_last_preparation_change`, appelé par
    `sync_from_ui`) refuse un envoi daté d'avant le dernier qu'il a
    enregistré, qu'il date, lui, à son heure ; il garde l'ancien et la
    caisse recharge l'addition, articles « à envoyer » : R29. Sur une
    tablette qui retarde sur le serveur, le premier envoi d'une table passe,
    puis tout ajout est refusé tant que l'écart dure (journal du serveur :
    « Preparation changes were outdated, probably linked to a synching
    issue »). L'Odoo du 19/03/2025 ne fait pas ce contrôle : la boucle ne
    s'y reproduit pas ; le serveur du client est donc probablement plus
    récent. Le bon d'annulation d'AITE datait de la même façon (une
    annulation refusée laissait un second bon « annulé » en attente).
  - **Correction** (caisse seulement) : un envoi est daté au plus tôt de
    l'envoi que le poste connaît (`dateDEnvoi`, `static/src/utils/envoi.js`,
    dans le patch de `updateLastOrderChange` et dans le bon d'annulation).
    Tablette à l'heure ou en avance : l'heure du poste, comme Odoo ; envoi
    plus récent fait entre-temps par un autre poste : le serveur le garde,
    R29 (voulu : rien ne part en double ni ne se perd) ; Odoo de mars 2025 :
    l'envoi n'y est pas daté, rien ne change. Aucun changement de vue ni de
    données ; recharger la caisse sur chaque tablette après la mise à
    niveau.
  - **Vérifié** : tests écrits avant la correction (ils échouaient sur
    39390da avec l'Odoo récent) : tours `AiteEnvoiHorlogeEnRetardTour`
    (tablette 10 minutes en retard, trois envois successifs, ce qui est
    parti vérifié côté serveur), `AiteAnnulationHorlogeEnRetardTour`,
    `AiteEnvoiConflitTour` (un autre poste envoie pendant qu'on ajoute un
    article : R29 au premier toucher, l'article part une seule fois au
    second ; sauté sur l'Odoo de mars 2025, qui ne date pas l'envoi), et un
    essai Node.js de `dateDEnvoi` (`tests/restaurant/test_envoi_js.py`).
    Tests sans Odoo 133 (tous passent) ; bases neuves, 503 tests
    (`/aite_pos_restaurant,/aite_resto_messager`, avec le bilan ci-dessous)
    : Odoo du client 3 échecs (test_familles_orphelines,
    test_pas_de_partage_hors_mode, test_addition_groupee), Odoo récent 4
    (les mêmes + test_sans_facturation_odoo_refuse_le_rapport_de_session),
    aucun nouveau ; les trois tours passent sur les deux (le conflit sauté
    sur l'Odoo du client). Rejoué à l'écran, le scénario de la vidéo (Odoo
    récent, base de démonstration, 600 × 960, horloge de la tablette
    10 minutes en retard, sans imprimante) : table 8, plats et alcools
    « Envoyé » ; rouverte, Booster Gin + 2 Booster Mangue « Envoyé :
    Bières × 3 » (R29 avant la correction) ; Bleu label + Bordeaux blanc
    « Envoyé : Vins blancs × 1, Whisky & spiritueux × 1 » ; un Booster Gin
    de plus « Envoyé : Bières × 1 » ; le serveur a tout reçu, aucune ligne
    « outdated » dans son journal.
  - **Non traité** (comptes rendus de lecture) : un rechargement venu d'un
    autre poste pendant une impression lente (un R29 isolé, et un bon en
    double au second toucher) ; rien de visible tant que l'impression n'est
    pas finie ; le bouton « Ordre N changements » d'Odoo du volet produits,
    qui contourne AITE. **Non essayé** sur la vraie tablette, l'imprimante
    du restaurant, la base du client ni Odoo Enterprise. À vérifier chez le
    client : la ligne « Preparation changes were outdated » dans le journal
    de son Odoo, et l'heure des tablettes (« Date et heure automatiques »).
- **`aite_resto_messager` 18.0.1.0.7 — le bilan de la mise à niveau dans le
  menu (19/12/2026)**. Même version que les tables à emporter sans nombre
  de personnes. Livrée dans les zips express 18.0.1.0.7 du 19/12/2026
  (commit d834346).
  - **Avant** : le bilan d'une installation ou d'une mise à niveau
    n'allait qu'au journal du serveur ; « Mettre à niveau » n'affiche rien,
    et le menu « Poser la carte Le Messager », que le LISEZMOI donnait comme
    « le bilan », ne disait que ce qu'il venait de faire lui-même (le plus
    souvent : rien de nouveau). Une phrase comme « Salle « À emporter » : la
    caisse ne demande plus le nombre de personnes… » ne se lisait donc
    nulle part à l'écran.
  - **Maintenant** : le bilan de la dernière installation ou mise à niveau
    est gardé dans la base (paramètre système
    `aite_resto_messager.dernier_bilan`, JSON : date UTC, installation ou
    mise à niveau, version du module, une ligne par société), remplacé à
    chaque mise à niveau. Le menu montre d'abord ce bilan, puis ce qu'il
    vient de faire :
    « Dernière mise à niveau (version 18.0.1.0.7), le 19/12/2026 à 10:15 :
    Restaurant Le Messager : … » puis « Ce que ce menu vient de faire :
    Restaurant Le Messager : … » (« Installation du module (version …) »
    après une installation). Heure de l'utilisateur (sans fuseau : l'heure
    UTC, et le texte le dit) ; seulement les sociétés de l'utilisateur (les
    lignes de toute la base, comme « aite_pos_restaurant n'est pas à
    jour », toujours) ; sans bilan gardé, le menu le dit et renvoie au
    journal du serveur. Base neuve : la carte est posée au chargement du
    plan comptable, après les données du module ; la ligne « pas encore de
    plan comptable » de la société est alors remplacée par ce qui a été
    posé (`_completer_bilan_memorise`) ; le plan comptable d'une société
    créée plus tard ne touche pas au bilan gardé. Les écrans de cuisine
    créés en fin de chargement (Odoo Enterprise, `_register_hook`) y sont
    ajoutés. Le menu ne remplace jamais le bilan gardé.
  - **La fenêtre** (notification d'Odoo, classe `o_aite_bilan_carte`,
    `static/backend/bilan.scss` dans `web.assets_backend`) : à la ligne
    entre les sociétés et entre les deux bilans, 640 points de large (au
    plus la largeur de l'écran moins 2 rem), défilement au-delà de 70 % de
    la hauteur de l'écran ; elle reste ouverte jusqu'à ce qu'on la ferme.
    La première version du style utilisait `min(640px, calc(…))` : la
    fonction `min()` de Sass refuse `calc()`, et l'erreur de compilation
    cassait TOUT le style de l'interface d'Odoo (vu à la capture, pas par
    les tests) ; corrigé, et un test compile désormais le style de
    l'interface (`test_style_du_bilan_compile`).
  - **Vérifié** : 10 tests (`tests/test_bilan_memorise.py` : bilan de
    l'installation gardé, ligne du plan comptable remplacée ; mise à niveau
    gardée ; menu = bilan gardé, puis ce qu'il fait, heure de Douala et
    UTC ; installation ; base sans bilan ou illisible ; sociétés de
    l'utilisateur seulement ; plan comptable chargé après les données ;
    écrans de cuisine ajoutés ; aite_pos_restaurant pas à jour ;
    compilation du style) ; deux tests existants lisent désormais la
    seconde partie du message ; suites ci-dessus. Mise à niveau réelle par
    `-u aite_pos_restaurant`, base de production : depuis **39390da**
    (zips 18.0.1.0.6, le cas du client) sur l'Odoo récent et depuis
    **0ebb191** sur l'Odoo du client : 0 ERROR, versions 18.0.1.0.22 /
    18.0.1.0.7, aucun bilan gardé avant, bilan « mise_a_niveau » gardé
    après ; capture du menu (1 280 × 800) : la fenêtre de 640 points
    montre « Dernière mise à niveau (version 18.0.1.0.7), le 19/12/2026 à
    06:20 : » et, depuis 39390da, la phrase des tables à emporter, puis
    « Ce que ce menu vient de faire : » ; elle défile.
- **`aite_resto_messager` 18.0.1.0.8 et `aite_resto_messager_demo`
  18.0.1.0.7 — le mode de paiement « Emporté » (19/12/2026)** (demande du
  client : l'argent reçu pour les ventes à emporter, compté à part, visible
  par toute l'équipe). Zips 18.0.1.0.8 du 19/12/2026 (écrite d'abord en
  18.0.1.0.7 ; ce numéro est celui des zips express faits depuis d834346,
  qui n'ont pas Emporté).
  - **Le mode** : « Emporté », cinquième bouton de l'écran de paiement,
    juste après Espèces : Orange Money, Mobile Money, Banque, Espèces,
    Emporté, puis Ardoise client (manager). Visible par tous ; saisi à la
    main.
  - **Son journal : un journal de banque « Emporté », à lui.** Vérifié dans
    les deux Odoo 18 : une caisse accepte un second mode « espèces » avec
    son propre journal d'espèces (seules contraintes : un mode d'espèces ne
    sert qu'à une caisse, un journal d'espèces ne porte qu'un mode), mais
    Odoo ne gère qu'un tiroir-caisse par caisse (« Only one cash register is
    supported by point_of_sale ») : le contrôle de fermeture ne compte que
    le premier mode d'espèces (`default_cash_details`) ; un second tombe
    dans les autres modes, sans champ de comptage ni écart, et les entrées
    et sorties d'espèces comme l'écart de caisse ne portent que sur le
    premier. Un mode de banque, lui, a au contrôle de fermeture sa ligne, son
    montant à compter (prérempli) et son écart. L'argent d'Emporté n'entre
    donc pas dans le comptage des espèces. **Limite** : la monnaie rendue est
    toujours enregistrée par Odoo sur le mode d'espèces (une ligne négative
    sur Espèces) ; sur Emporté, taper le montant restant dû (comme pour
    Orange Money, Mobile Money et Banque). Depuis `aite_pos_restaurant`
    18.0.1.0.23, « Valider » est refusé quand la monnaie à rendre dépasse les
    espèces payées (fenêtre « La monnaie se rend en espèces », qui nomme le
    mode). **Comptabilité** : les paiements d'Emporté restent « en cours »
    sur le journal de banque « Emporté » jusqu'à ce que le comptable les
    transfère en caisse ou les rapproche à la main (aucun relevé bancaire).
  - **La pose** suit les règles des quatre modes : caisse ouverte, Emporté
    attend (et le bilan le dit) ; posé une fois (registre `mode_emporte:` et
    `mode_paiement:<caisse>:emporte:<id>`) ; un mode « Emporté » déjà sur la
    caisse, ou un mode de la société du même nom, est repris ; un mode
    retiré par le client n'est pas remis ; l'ordre des boutons choisi par le
    client n'est pas réécrit : Emporté est rangé juste après Espèces sans
    déplacer les autres. Un « Emporté » créé à la main par le client (fiche
    de réglages du 19/12/2026 : journal de banque « Emporté », ajouté à la
    caisse, glissé sous Espèces) est repris tel quel, aucun second mode ni
    journal ; s'il n'est pas juste après Espèces (Odoo met en tête un mode
    ajouté à la main), il y est rangé une fois ; un « Emporté » du client sur
    un journal d'ESPÈCES est reconnu comme Emporté (jamais pris pour
    Espèces), gardé, et le bilan dit qu'Odoo ne le compte pas à la
    fermeture et comment faire. Un journal « Emporté » qui ne peut pas servir donne
    « Emporté (2) ». Bilan : « Mode de paiement (votre demande du
    19/12/2026) — ajouté à la caisse … : Emporté, sur un nouveau journal de
    banque « Emporté » : l'argent des ventes à emporter, compté à part — au
    contrôle de fermeture, Emporté a sa ligne et son montant à compter, à
    côté des espèces ; il n'entre pas dans le comptage des espèces. »
  - **L'écran de paiement** (`static/src/scss/paiement.scss`) : de 720 à
    991 points de large, une rangée de cinq boutons (six avec l'ardoise du
    manager), plus basse sous 500 points de haut (960 × 430, la tablette
    avec les barres d'Android : total, boutons et « Valider » moins hauts,
    la ligne du paiement et « Valider » visibles) ; en dessous de 720, la
    grille d'Odoo (deux par rangée, le dernier seul sur toute la largeur
    quand ils sont cinq) ; à partir de 992 points (ordinateur, disposition
    d'Odoo à deux volets), deux colonnes de boutons moins hauts : à
    1 280 × 800, la liste des modes défilait et cachait Emporté, Espèces
    et l'ardoise ; maintenant tout est visible et « Valider » reste à
    l'écran.
  - **Démonstration** (`aite_resto_messager_demo` 18.0.1.0.7) : une vente
    Emporté par jour, sur une table de la salle « À emporter », 1 personne.
- **`aite_pos_restaurant` 18.0.1.0.23 et `aite_resto_messager` 18.0.1.0.8 —
  la société du client sur le ticket (19/12/2026).** Zips 18.0.1.0.8 du
  19/12/2026 (écrite d'abord en 18.0.1.0.22 / 18.0.1.0.7, numéros pris par
  les zips express).
  - **Le ticket** (générique, `aite_pos_restaurant`) : sous le nom de la
    société, « NIU : … » au lieu de « N° TVA : … » quand la société (ou son
    pays fiscal) est au Cameroun et que le pays n'a pas de libellé de TVA
    propre (le NIU est le champ « N° TVA » d'Odoo, `vat`) ; « RC : … » quand
    le champ « ID de la société » (`company_registry`) est rempli ; plus
    d'image « Your logo » quand la société n'a pas de logo ou garde celui
    d'Odoo par défaut (champ d'Odoo `uses_default_logo`, ajouté au
    chargement de la caisse). Un vrai logo s'imprime comme avant ; hors du
    Cameroun, rien ne change.
  - **Le nom, le NIU et le RC du Messager** : jamais dans le dépôt (il est
    public). Un fichier `addons/aite_resto_messager/data/societe_client.json`
    (nom, niu, rc, email), ignoré par git, est ajouté au seul zip
    PRODUCTION. S'il est là, l'installation ou la mise à niveau écrit une
    fois (registre `societe_client:`) le nom, le NIU et le RC sur la société
    de la caisse et vide son e-mail ; ensuite, plus jamais : ce que le
    client change (Paramètres → Sociétés) reste. Sans le fichier, rien ne
    change ; fichier illisible (un BOM en tête est accepté) ou base à
    plusieurs sociétés : rien n'est écrit et le bilan le dit. Bilan :
    « Société (fichier de la livraison, posé une fois) : nom « … », NIU …
    (champ « N° TVA »), RC … (champ « ID de la société »), e-mail vidé.
    Après rechargement de la caisse sur chaque tablette, le ticket imprime
    sous le nom « NIU : … » et « RC : … ». Si vous les changez ensuite
    (Paramètres → Sociétés), une mise à niveau ne les remet pas. »
  - **Le client qui a suivi la fiche de réglages du 19/12/2026** (« N° TVA »
    vide, RC dans « ID de la société », « NIU : … » et « RC : … » dans
    l'en-tête du ticket de la caisse, image blanche en logo) : rien n'est
    imprimé deux fois ni défait. Le module ne pose pas un numéro que
    l'en-tête d'une caisse de la société dit déjà (le mot « NIU » ou « RC »
    en mot entier, sans casse, ou le numéro lui-même, sans espaces ni
    ponctuation) : le bilan dit « Le NIU est déjà dans l'en-tête du ticket
    de la caisse « … » … : il n'est pas écrit dans la société ». Un NIU ou un
    RC déjà écrits dans la société sont gardés, même différents (« Votre NIU
    « … », déjà écrit dans la société, est gardé »). Le ticket
    (`aite_pos_restaurant`, `enteteDit`, `numeroFiscalAImprimer`) n'imprime
    pas la ligne NIU ni la ligne RC de la société quand l'en-tête de la
    caisse les dit déjà (sur l'Odoo de mars 2025, la ligne d'Odoo s'appelle
    « Numéro d'identification fiscale » : même règle). Le logo du client,
    même une image blanche, n'est jamais touché. Un NIU refusé par le
    contrôle de TVA d'Odoo (`base_vat`) est posé sans ce contrôle, dans un
    point de reprise à part (le nom et le RC restent posés), et le bilan le
    dit.
  - **Vérifié** (première version, commit 27aea45) : tests écrits avec des valeurs fictives (jamais le NIU ni
    le RC du client) : 9 tests d'Emporté (`tests/test_modes_paiement.py` :
    base neuve, mise à niveau depuis 18.0.1.0.6, caisse ouverte, retiré pas
    remis, ordre du client gardé, mode du client repris, déjà sur la
    caisse, journal du même nom, vente comptée à part à la fermeture), les
    tests existants des modes mis à jour (cinq modes) ; 6 tests de la société
    (`tests/test_societe_client.py` : posée une fois puis jamais réécrite,
    sans fichier, fichier illisible, nom déjà pris, fichier partiel, fichier
    ignoré par git) ; 3 tours du ticket (`AiteTicketSocieteTour`,
    `AiteTicketVraiLogoTour` : logo d'exemple d'Odoo, aucun logo, vrai
    logo) ; essais sans Odoo (`TestModeEmporte`, `tests/restaurant/test_ticket_js.py`) ;
    le test de la démonstration (Emporté chaque jour, salle « À emporter »,
    journal de banque). Tests sans Odoo : 140, tous passent. Bases neuves,
    `/aite_pos_restaurant,/aite_resto_messager`, 521 tests : une seule
    nouvelle erreur, `test_especes_et_mobile_money_seuls` (le test ne
    connaissait pas Emporté), corrigée ; ensuite, sur les deux Odoo, aucun
    échec en dehors des connus (Odoo du client : test_familles_orphelines,
    test_pas_de_partage_hors_mode, test_addition_groupee ; Odoo récent : les
    mêmes + test_sans_facturation_odoo_refuse_le_rapport_de_session).
    Démonstration (`/aite_resto_messager_demo`) : 12 tests, tous passent
    sur les deux. Mise à niveau réelle par `-u aite_pos_restaurant`, base de
    production, sur les deux Odoo, depuis **39390da** (18.0.1.0.6) et depuis
    **639b1f6** (18.0.1.0.5), avec et sans le fichier de la société (et une
    fois avec `base_vat` installé : le NIU passe le contrôle d'Odoo) :
    caisse ouverte avec deux ventes, mise à niveau (Emporté attend, la
    société est posée), fermeture, mise à niveau (Emporté ajouté après
    Espèces, journal de banque « Emporté »), mise à niveau sans changement
    (modes, journaux, paiements, registre, société identiques), société
    renommée par le client puis mise à niveau (nom gardé) : 0 ERROR partout,
    versions 18.0.1.0.22 / 18.0.1.0.7. Captures (Odoo du client et Odoo
    récent, base de démonstration, 960 × 600 et 600 × 960) : cinq boutons
    pour la caissière, six pour la manager, tous entiers à l'écran ;
    contrôle de fermeture : Emporté à sa ligne, « Emporté Comptage » (Odoo
    du client) ou « Emporté Nombre » (Odoo récent : la traduction d'Odoo),
    à côté du comptage des espèces. Ticket de 80 mm (PDF, vraies valeurs,
    rangé hors du dépôt) : « Restaurant Le Messager », « NIU : … »,
    « RC : … », sans logo. **Non essayé** sur la vraie tablette,
    l'imprimante du restaurant ni la base du client.
  - **Corrigé après les deux contrôles** (logique ; écrans, ticket et
    textes), zips 18.0.1.0.8 :
    - monnaie rendue sur un autre mode qu'Espèces (Odoo la sort du tiroir
      des Espèces, et la fermeture la comptait sur les espèces) : « Valider »
      est refusé quand la monnaie dépasse les espèces payées
      (`static/src/utils/monnaie.js`, `payment_screen.js`, fenêtre « La
      monnaie se rend en espèces » qui nomme le mode). Rejeté pour « Parts
      égales » : payer plus que sa part sur un mode autre qu'Espèces (payer
      pour un autre) reste permis tant que l'addition n'est pas dépassée,
      aucune monnaie n'est rendue ;
    - un « Emporté » du client sur un journal d'espèces était pris pour
      Espèces : il est reconnu comme Emporté (`plan_paiement.cle_du_mode`) ;
    - base à plusieurs sociétés : rien n'est posé (avant : la société de la
      caisse, avec le contrôle « nom déjà pris ») ;
    - NIU refusé par `base_vat` : posé sans ce contrôle, à part, le nom et
      le RC restent posés (avant : rien n'était posé) ;
    - fichier de la société avec un BOM : lu ;
    - fiche de réglages suivie : ni NIU ni RC en double (ci-dessus), un
      « Emporté » créé à la main repris et rangé une fois après Espèces ;
    - écran de paiement à partir de 992 points (ordinateur) : la liste des
      modes défilait et cachait Emporté, Espèces et l'ardoise ; à 960 × 430,
      la ligne du paiement et « Valider » ne tenaient pas ;
    - textes : « mise à niveau » partout, espaces insécables devant « : »,
      « ; », « » » et après « « » dans la fenêtre du bilan, « Après
      rechargement de la caisse sur chaque tablette », manifestes, guide et
      périmètre. Non changé : la liste des imprimantes de préparation, redite
      à chaque bilan.
  - **Revérifié (zips 18.0.1.0.8)** : tests sans Odoo 144, tous passent ;
    bases neuves, `/aite_pos_restaurant,/aite_resto_messager`, 530 tests
    (9 nouveaux : fiche de réglages, plusieurs sociétés, BOM, numéros
    gardés, NIU refusé, trois « Emporté » créés à la main, ticket sans
    doublon, monnaie hors espèces) : Odoo du client 3 échecs, Odoo récent
    4 échecs, les connus (aucun nouveau), dont les tours de « J'envoie »
    (`TestToursEnvoiHorloge`) sans échec ; après le dernier changement (le
    RC déjà dans la société n'est plus signalé), `TestSocieteClient`,
    `TestModesPaiement` et `TestToursTicketSociete` relancés : 47 tests,
    aucun échec, sur les deux ; démonstration 12 tests sans échec sur les
    deux. Mise à niveau réelle par `-u aite_pos_restaurant`, base de
    production, sur les deux Odoo, depuis **d834346** (zips express
    18.0.1.0.7), **39390da** (18.0.1.0.6) et **639b1f6** (18.0.1.0.5),
    avec et sans le fichier de la société : caisse ouverte avec deux ventes,
    mise à niveau, fermeture, mise à niveau (Emporté ajouté après Espèces,
    un seul), mise à niveau sans changement, société renommée puis mise à
    niveau (nom gardé) : 12 essais, 0 ERROR, versions 18.0.1.0.23 /
    18.0.1.0.8. Depuis d834346 sur une base où la fiche de réglages a été
    faite (valeurs fictives, une journée de ventes fermée) : un seul
    « Emporté » (celui du client, même id, même journal), en-tête, N° TVA
    vide, RC, logo (image blanche) inchangés, seconde mise à niveau sans
    changement ; ticket de 80 mm en PDF avant et après identique (« NIU : … »
    et « RC : … » une fois chacun). Captures (deviceScaleFactor 2) : écran
    de paiement 600 × 960, 960 × 600 et 1 280 × 800, fermeture, bilan du
    menu, « J'envoie » sur une tablette 10 minutes en retard (avant la
    correction : R29 trois fois sur quatre ; après : quatre « Envoyé »,
    aucune ligne « outdated »). **Non essayé** sur la vraie tablette,
    l'imprimante du restaurant, la base du client ni Odoo Enterprise.
- **`aite_resto_messager` 18.0.1.0.9 — les VIP de la disposition finale
  (19/12/2026, revue le 20/12/2026)** (client, 19/12/2026 : « Voici la
  disposition final des tables. Refais le plan de table » ; puis deux
  dessins à la main, un par VIP, le haut de la feuille étant le haut du
  plan). Le premier plan tiré du premier dessin (VIP 1 de 8 tables, VIP 2
  de 11, 53 tables) n'a jamais été livré : la 18.0.1.0.9 pose directement
  celui des deux dessins. Ce changement ne touche ni `aite_pos_restaurant`
  (18.0.1.0.24 par ailleurs, voir plus bas) ni `aite_resto_messager_demo`
  18.0.1.0.7 (la démonstration vend aux tables 1 à 10, qui ne bougent pas).
  - **Salle « Salle » : 57 tables** (47 avant) — Hall 1 13, Hall 2 13,
    VIP 1 11, Bridge 4, VIP 2 12, Comptoir 4 :
    - **VIP 1** (200 à 210) : 210 209 208 207 / 206 205 204 (à gauche, au
      centre, à droite) / 203 202 201 200, un espace plus grand entre la
      rangée du milieu et celle du bas ;
    - **VIP 2** (100 à 111) : 111 110 109 108 / 107 106 105 104 / 103 102
      101 100 ;
    - halls, Bridge, Comptoir et salle « À emporter » (300 à 339)
      inchangés ; seule la table 211 reste retirée.
  - **Dessin paysage** (cadre 1 016 × 621 inchangé, tables 150 × 46) :
    colonnes des rangées de 4 à 196, 357, 518, 679 (celles du Comptoir),
    rangée de 3 du VIP 1 à 196, 437, 679 ; VIP 1 aux hauteurs 80, 130 et
    200 (24 pixels vides avant la rangée du bas, 4 entre les autres), VIP 2
    à 390, 440, 490 (comme en 18.0.1.0.5). Le nom « VIP 1 » monte au-dessus
    de la nouvelle rangée du haut : `data/fond_salle.png` refaite ; à la
    mise à niveau, l'image de 18.0.1.0.6 à 0.8 (reconnue à son empreinte
    exacte) est remplacée, une image du client n'est jamais touchée.
  - **Dessin portrait** (600 × 800) : VIP sur 4 colonnes (gauches 140,
    222, 304, 386 ; rangée de 3 à 140, 263, 386), tables du centre 74 × 64
    (13,3 × 11,5 mm ; 101 × 67 avant, Comptoir 74 × 67) ; VIP 1 aux hauteurs 44, 122 et 220
    (34 points vides avant la rangée du bas, 14 entre les autres), Bridge
    101 × 64 à 307 et 385, VIP 2 à 472, 550, 628, Comptoir à 729 ; halls
    inchangés. Pour que neuf rangées tiennent au centre, l'espace sous un
    nom de bloc est compté au plus juste (largeur des noms, 20 points
    entre deux blocs). `data/fond_salle_portrait.png` refaite (l'empreinte
    de 18.0.1.0.6 à 0.8 gardée pour la reconnaître).
  - **Mise à niveau d'une base de 18.0.1.0.6 à 18.0.1.0.8** (le cas du
    client, restaurant ouvert), une fois (registre `salle_plan_0109:`) :
    tables des VIP restées à leur place déplacées (mêmes enregistrements,
    additions ouvertes comprises) ; 107 à 111, 206 à 210 : la table
    archivée de ce numéro est réactivée et mise à sa place (même
    enregistrement, ventes passées avec), créée seulement si aucune table
    ne porte ce numéro ; aucune table archivée ; tout ou rien : caisse
    ouverte, rien ne bouge (la notification dit de fermer la caisse puis
    de relancer) ; tables du client (déplacées, ajoutées, en double,
    archivées par lui) jamais touchées, nommées dans la notification. Une
    base de 18.0.1.0.5 passe directement au plan de 57 tables (seule la
    211 archivée).
  - **Vérifié** (20/12/2026) : tests sans Odoo 160, tous passent ; bases
    neuves, `/aite_pos_restaurant,/aite_resto_messager`, 545 tests (dont
    `TestSalle.test_base_neuve_deux_salles_57_et_40_tables` et
    `TestSalle.test_plan_vip_image_paysage_de_0108_remplacee`) : Odoo du
    client 3 échecs, Odoo récent 4 échecs, les connus (aucun nouveau).
    Base neuve de démonstration : « Salle » 57 tables, « À emporter » 40.
    Mises à niveau réelles (`-u aite_pos_restaurant`, base de
    démonstration) depuis **bba016e** (0.8), **d834346** (0.7) et
    **39390da** (0.6), et depuis 639b1f6 (0.5) passée par bba016e (tables
    107 à 111 et 206 à 211 archivées), sur les deux Odoo (8 essais) :
    caisse ouverte avec une addition sur 105 et une sur 205 → rien ne
    bouge, notification « attend : la caisse est ouverte (…) 21 tables à
    poser » ; additions encaissées, caisse fermée → 57 tables, 57 places
    portrait valides, image paysage remplacée (empreinte `3b620ce7…`),
    additions sur leurs tables (mêmes enregistrements) ; sur la base
    passée par 0.5, 107 à 111 et 206 à 210 réactivées (mêmes
    identifiants), 211 seule archivée ; sur les autres, créées ;
    troisième mise à niveau sans changement ; 0 ERROR. Captures
    (deviceScaleFactor 2, Odoo récent) 600 × 960, 960 × 600, 1 280 × 800,
    comparées table par table aux dessins : 57 tables, aucun
    chevauchement, rien hors de l'écran, aucune pastille coupée, noms des
    blocs à leur place. **Non essayé** sur la vraie tablette, la base du
    client ni Odoo Enterprise.
- **`aite_pos_restaurant` 18.0.1.0.24 et `aite_resto_messager` 18.0.1.0.9 —
  garder l'employé identifié (19/12/2026)** (demande du client : « pour le
  code des serveurs et caissières on doit pouvoir configurer le délai
  d'inactivité car en pratique entrer le code à chaque fois est un peu
  lourd »). `aite_resto_messager_demo` 18.0.1.0.7 inchangé.
  - **Le réglage** : Point de Vente → Configuration → Paramètres, bloc du
    restaurant, juste après « Délai avant l'orange » : « Garder l'employé
    identifié (minutes sans activité) », par caisse, de 0 à 30 (au-delà,
    refusé : « de 0 (le code à chaque table) à 30 minutes »). **0 d'office :
    rien ne change** (le code à chaque table ; après 5 minutes sans toucher
    l'écran, retour au plan). Une phrase « ce qui va se passer » suit le
    nombre tapé. Il se change aussi pendant le service ; il s'applique
    quand la tablette est rechargée.
  - **De 1 à 30 minutes** : après un code juste, l'employé (serveur,
    caissière, superviseur, manager) reste identifié **sur cette
    tablette** : il touche ses tables, « Commandes », le paiement, sans
    retaper son code. Son nom et le cadenas « Verrouiller » s'affichent sur
    le plan, dans la rangée des salles (sur une tablette debout de 600
    points, le nom et le cadenas seuls ; le plan garde la même échelle,
    mesuré). Toucher le nom : un autre employé prend la main en tapant son
    code ; toucher le cadenas : le plan se verrouille tout de suite. Chaque
    tablette a sa propre identification. La caissière qui ouvre la caisse
    avec son code reste de même identifiée ensuite.
  - **Une seule règle d'inactivité** : N minutes sans toucher l'écran →
    retour au plan **verrouillé**, le code est redemandé (avec 0, les 5
    minutes d'avant). Un paiement commencé (une ligne de paiement saisie)
    n'est pas interrompu. Le rechargement de la page, la fermeture du
    navigateur et le cadenas de la barre d'Odoo verrouillent toujours.
  - **Les droits ne changent jamais** ; les gestes du responsable (niveau
    superviseur et plus : annuler ce qui est parti, l'ardoise, les espèces,
    le remboursement, la fermeture de la caisse) **redemandent toujours le
    code**, même à un manager gardé ; le changement de prix et les remises
    restent fermés à un employé gardé.
  - **Le risque, dit dans l'aide du réglage, le bilan, le guide et ces
    notes** : pendant le délai, un autre serveur qui prend la tablette
    commande sous le nom affiché (journal des saisies, ventes du serveur).
    D'où le nom toujours visible et le cadenas « Verrouiller », à toucher en
    posant la tablette.
  - **Le Messager** : `aite_resto_messager` pose une fois le réglage à
    **5 minutes** sur la caisse « Restaurant » (installation et mise à
    niveau ; registre `reglage:delai_identification:`), jamais réécrit
    ensuite ; un réglage déjà changé par le client (autre que 0) est
    gardé ; une ligne au bilan de la mise à niveau dit le réglage et le
    risque.
  - **Vérifié** : tests sans Odoo 159 (5 nouveaux : la règle du délai et
    des gestes du responsable, en Python et en JavaScript, comparées) ;
    bases neuves, `/aite_pos_restaurant,/aite_resto_messager`, 544 tests
    (10 nouveaux, dont 3 parcours `TestToursIdentification` : réglage à 0
    inchangé ; délai de 2 minutes, tables 5 et 2 sans code, « Commandes »,
    inactivité → plan verrouillé, cadenas, prise de main par un autre
    employé, annulation de ce qui est parti sous code pour un manager
    gardé, espèces, remboursement et ardoise sous code, rechargement
    verrouillé, paiement commencé non interrompu) : Odoo du client 3
    échecs, Odoo récent 4 échecs, les connus (aucun nouveau). Mises à
    niveau réelles (`-u aite_pos_restaurant`, base de démonstration)
    depuis **bba016e** (0.8) et **d834346** (0.7), sur les deux Odoo :
    5 posé une fois avec sa ligne au bilan ; réglé à 3 par le client puis
    mise à niveau → 3 gardé ; réglé à 0 puis mise à niveau → 0 gardé ;
    0 ERROR. Captures (deviceScaleFactor 2) : Paramètres à 5 et à 0 ;
    plan verrouillé puis avec l'employé gardé en 600 × 960, 960 × 600 et
    1 280 × 800 : même échelle du plan, rangée des salles de 44 pixels,
    nom et cadenas dans l'écran, aucune table dessous ; une autre table
    sans code ; après le cadenas, code redemandé. **Non essayé** sur la
    vraie tablette, la base du client ni Odoo Enterprise.
  - **Limite** : sur l'Odoo du client (mars 2025), quand le délai est
    passé, le premier toucher suivant ramène la caisse au plan (comportement
    d'Odoo, déjà là avant cette version) : un paiement commencé laissé
    plus de N minutes sans toucher y revient au premier toucher (rien n'est
    perdu : l'addition reste ouverte). Sur l'Odoo récent, il reste sur le
    paiement.
- **`aite_pos_restaurant` 18.0.1.0.24 et `aite_resto_messager` 18.0.1.0.9 —
  une couleur par envoi (20/12/2026)** (client, 19/12/2026 : « Il faut aussi
  séparer les couleurs. Quand je clique sur J'envoie, la couleur change à
  chaque fois, pour qu'on sache qu'il y a une nouvelle commande »).
  `aite_resto_messager_demo` 18.0.1.0.7 inchangé.
  - **Le réglage** : Point de Vente → Configuration → Paramètres, bloc du
    restaurant, juste après « Délai avant l'orange » : case « Une couleur
    par envoi », par caisse, **décochée d'office : rien ne change** (vert,
    orange). Sous la case cochée, les six couleurs numérotées. Se change à
    tout moment ; s'applique quand la tablette est rechargée. La phrase du
    délai suit la case (« … prend un cadre noir sur le plan … »).
  - **Cochée, sur le plan** : chaque « J'envoie » qui fait vraiment partir
    quelque chose donne à la table la couleur suivante, sur toutes les
    tablettes. Palette d'Okabe et Ito (faite pour les daltoniens), dans un
    ordre où deux envois qui se suivent sont le plus éloignés possible,
    vision normale et trois daltonismes simulés : 1 bleu `#0072B2`
    (numéro blanc), 2 rose `#CC79A7`, 3 jaune `#F0E442`, 4 vert `#009E73`,
    5 vermillon `#D55E00` (numéro blanc), 6 bleu ciel `#56B4E9` (numéro
    `#212529` sur 2, 3, 4, 6) ; au 7e envoi, la suite reprend au bleu.
    Écart de couleur (ΔE 2000) le plus petit entre deux des six : 26,4 en
    vision normale, 20,7 protanopie, 17,9 deutéranopie, 16,1 tritanopie ;
    entre deux envois qui se suivent : 22,7 au moins ; contre le gris des
    tables libres : toutes nettement à part ; contraste du numéro : 3,9
    (vermillon) à 11,7 (jaune). Ouverte sans rien d'envoyé : **blanche,
    contour en tirets** ; libre ou payée : **grise** (inchangé).
  - **Le délai** (60 minutes) : le vert et l'orange ne servent plus ; une
    table ouverte depuis plus que le délai garde la couleur de son envoi et
    prend un **cadre noir** (intérieur, noir puis blanc, visible sur les six
    couleurs) ; sa durée s'écrit **en blanc sur noir**. La durée reste
    affichée sur chaque table. Légende : « Gris : libre · Blanc : ouverte,
    rien d'envoyé · 1 2 3 4 5 6 : une couleur par envoi · Cadre noir :
    ouverte depuis plus de 60 min, proposez l'addition · Pastille rouge : pas
    encore envoyé » (+ « ×2 : deux groupes »).
  - **Le compte est au serveur** (`pos.order.aite_numero_envoi`, que la
    caisse n'écrit jamais : retiré de ce qu'elle envoie, comme l'heure
    d'ouverture). Une synchronisation où la quantité de préparation d'une
    ligne monte (ce que le serveur suit déjà pour verrouiller ce qui est
    parti), hors division et réunion, sur une addition encore en cours, est
    un envoi : l'addition prend le plus grand numéro des additions ouvertes
    de sa table (la table, ses tables réunies, ses groupes « 12B ») plus un.
    Le numéro revient aux autres tablettes avec l'addition (synchronisation
    d'Odoo) ; la table affiche le plus grand de ses additions ouvertes. Ne
    comptent pas : le même envoi reçu deux fois (double toucher, réponse
    perdue puis nouvel essai, tablette qui revient en ligne), « Rien n'est
    parti » (R29 : le serveur garde la préparation la plus récente, rien ne
    monte), un bon d'annulation seul, une note seule, ce qui part au
    paiement (l'addition n'est plus en cours). Hors ligne, « J'envoie » est
    refusé (inchangé) : rien ne change.
  - **Groupes, déplacements** : un envoi d'un groupe (12B) fait passer toute
    la table à la couleur suivante ; le groupe payé, la table garde la
    couleur du dernier envoi encore ouvert. « Déplacer ou réunir » : vers une
    table libre, l'addition garde son numéro ; réunie à une autre, celle
    d'arrivée garde le plus grand des deux ; une part divisée garde celui de
    l'addition divisée. Pendant ces déplacements seulement, le serveur accepte
    le numéro de la caisse s'il est plus grand et déjà donné dans la session
    (un numéro forgé est refusé). Tables à emporter : même règle. Table payée
    puis rouverte : blanche, puis bleue au premier envoi.
  - **Mise à niveau** (`migrations/18.0.1.0.24/post-migrate.py`) : les
    additions en cours qui ont déjà envoyé quelque chose prennent le numéro 1
    (bleu), les autres 0. **Le Messager** : la case est cochée UNE fois
    (registre `reglage:couleur_par_envoi:<caisse>`), à l'installation comme
    à la mise à niveau, même caisse ouverte ; décochée ensuite par le
    client, jamais recochée ; cochée par le client avant : gardée, rien
    n'est dit. Le bilan le dit (« « Une couleur par envoi » est cochée
    (…) »).
  - **Limites** : deux tablettes qui envoient au même instant pour deux
    groupes de la même table peuvent recevoir le même numéro (la couleur ne
    change alors qu'une fois) ; sur l'Odoo du client (mars 2025), qui ne date
    pas les envois, une copie ancienne d'un second poste peut faire
    redescendre la préparation puis la remonter, et compter un envoi de
    trop (même limite que ce qui est parti, voir plus haut) ; le libellé
    « Délai avant l'orange » reste tel quel quand la case est cochée (sa
    phrase commence alors par « ce délai ne met plus la table à
    l'orange »).
  - **Vérifié** (20/12/2026) : tests sans Odoo 169, tous passent (dont
    9 nouveaux : règles, palette mesurée, `couleurs.js` sous Node.js) ;
    bases neuves, `/aite_pos_restaurant,/aite_resto_messager`, 565 tests
    (20 nouveaux, dont les parcours `AiteCouleurEnvoiTour`,
    `AiteCouleurEnvoiAutrePosteTour` et `AiteCouleurEnvoiR29Tour`, ce
    dernier sauté sur l'Odoo du client qui ne connaît pas R29) : Odoo du
    client 3 échecs, Odoo récent 4 échecs, les connus (aucun nouveau) ;
    démonstration 12 tests sans échec sur les deux. Case décochée : tous
    les parcours d'avant vérifient que le plan n'a aucune couleur d'envoi.
    Mises à niveau réelles (`-u aite_pos_restaurant`, base de
    démonstration, caisse ouverte avec la table 5 envoyée deux fois et la
    table 6 ouverte sans envoi) depuis **bba016e** (0.23 / 0.8) et
    **d834346** (0.22 / 0.7), sur les deux Odoo : case cochée, registre
    posé, ligne au bilan ; table 5 → 1, table 6 → 0 ; case décochée puis
    nouvelle mise à niveau : reste décochée, rien au bilan ; 0 ERROR.
    Captures (deviceScaleFactor 2, Odoo récent) 600 × 960, 960 × 600,
    1 280 × 800 : tables à 0 à 7 envois, délai dépassé (cadre noir, durée en
    blanc sur noir), pastille rouge, groupe, légende entière à l'écran,
    rien hors de l'écran ; la légende plus longue prend une ligne de plus :
    le plan rapetisse un peu (échelle 1,000 → 0,975 en 600 × 960, 0,749 →
    0,712 en 960 × 600, 1,066 → 1,024 en 1 280 × 800). **Non essayé** sur
    la vraie tablette, la base du client ni Odoo Enterprise.
- **Contrôles avant les zips 18.0.1.0.9 (20/12/2026) : corrections** —
  `aite_pos_restaurant` 18.0.1.0.24, `aite_resto_messager` 18.0.1.0.9
  (mêmes versions, non livrées) et **`aite_pos_credit` 18.0.2.0.9** (le
  bouton de l'ardoise ; JavaScript seul, aucune donnée : pris au
  redémarrage du service, sans mise à niveau). Deux contrôles (logique et
  sécurité ; écrans et textes) des trois entrées ci-dessus.
  - **Prise de main par le nom** (sécurité) : un employé qui prenait la
    main en touchant le nom sur le plan, avec son code, gardait ce code
    pour les gestes de responsable (annuler ce qui est parti, espèces,
    remboursement, fermeture, prix, ardoise) jusqu'à sa première table : un
    manager pouvait laisser derrière lui une tablette où ces gestes
    passaient sans code. Corrigé : la prise de main sur le plan garde la
    personne et oublie le code (`aiteApresPriseEnMainParLeNom`) ; ces
    gestes redemandent le code. Parcours `AiteIdentificationGardeeTour`
    complété (Fanta prend la main, aucun geste de responsable sans code,
    l'annulation d'une ligne envoyée demande le code).
  - **« Mettre sur ardoise »** (bouton d'`aite_pos_credit`) : il lisait le
    droit sans le code, donc un manager gardé l'avait sans code alors que
    le mode « Ardoise client » le redemandait. Corrigé : le bouton suit la
    même règle (`aiteConfirmerArdoise`, code redemandé au manager gardé).
    Nouveau parcours `AiteIdentificationBoutonArdoiseTour` (test
    `TestToursArdoiseGardee`, dans `aite_resto_messager`).
  - **Plan** : les groupes d'une table sont lus en un seul passage, et une
    seule fois par table pour la couleur (le plan relisait toutes les
    additions pour chaque table) ; « Envoyé : . » vide ne s'affiche plus
    sur l'Odoo du client ; espace en trop dans la légende retiré.
  - **Textes** : phrase du délai (« ce délai ne met plus la table à
    l'orange ») ; bilan (« Délai avant l'orange », 60 minutes d'office) ;
    guide (« Bon réflexe », versions de l'en-tête, prise de main) ; notes
    et feuille de route (versions).
  - **Non retenus** : pastille rouge à cheval sur le coin de la table en
    portrait (place d'Odoo, visible, ne touche aucune autre table) ;
    contraste du numéro sur le vermillon (3,9 en blanc, 4,2 en noir :
    aucun n'atteint 4,5 ; numéro grand et gras) ; cadre noir serré en
    960 × 600 et notification qui couvre un instant le nom (passagers) ;
    « 96 tables » créées pour 97 sur une base neuve : la table 1 posée
    d'office par Odoo est reprise et replacée, pas créée (le bilan dit
    juste) ; libellé « Délai avant l'orange » gardé (réglage générique du
    module, sa phrase le dit).
  - **Vérifié** (20/12/2026) : tests sans Odoo 169, tous passent ; bases
    neuves, `/aite_pos_restaurant,/aite_resto_messager`, 566 tests (1
    nouveau) : Odoo du client 3 échecs, Odoo récent 4 échecs, les connus
    (aucun nouveau ; les parcours du délai et des couleurs passent).
    Mises à niveau réelles (`-u aite_pos_restaurant`) de bases de
    production installées avec **bba016e** (zips 18.0.1.0.8), **d834346**
    (18.0.1.0.7, fiche de réglages faite, valeurs fictives) et **39390da**
    (18.0.1.0.6), une journée de ventes encaissées puis caisse fermée,
    fichier de la société, sur les deux Odoo : 0 ERROR ; « Salle » 57
    tables, « À emporter » 40 ; délai 5 minutes, case des couleurs
    cochée ; ventes, paiements et sessions identiques avant et après ;
    second passage sans aucun changement. Le menu « Poser la carte Le
    Messager » montre le bilan 18.0.1.0.9 (celui de la première mise à
    niveau ; une seconde, qui n'a rien à poser, le remplace par le sien).
    Dossiers remplacés **sans redémarrer** le service (base de bba016e,
    serveur lancé, « Mettre à niveau » par XML-RPC) : arrêt sur « Le
    champ "pos_aite_couleur_par_envoi" n'existe pas dans le modèle
    "res.config.settings" », versions inchangées ; après redémarrage, le
    même geste réussit (57 tables), sur les deux Odoo : d'où le
    redémarrage en tête du LISEZMOI. Captures (Odoo récent, base de
    production mise à niveau depuis d834346, société fictive,
    deviceScaleFactor 2) : plan « Salle » 600 × 960, 960 × 600,
    1 280 × 800 (57 tables, aucun chevauchement, rien hors de l'écran),
    plan aux couleurs d'envoi 0 à 7 avec délai dépassé, groupe, pastille
    rouge et légende entière, Paramètres, employé identifié (nom et
    cadenas, table suivante sans code, cadenas qui verrouille), bilan du
    menu. **Non essayé** sur la base du client, la vraie tablette ni Odoo
    Enterprise.

## 3. Le parcours mesuré à l'écran (`AiteParcoursTour`)

Un service complet, de l'ouverture de la caisse à sa fermeture, puis le
lendemain (réouverture, fermeture sans vente), joué dans Chrome sur une caisse
au service à table contrôlé ; une étape par touche, et chaque ligne de la
partie 1.2 de la spécification jouée au moins une fois (revue de 6b).

| Rôle — geste | Partie 1.2 | Mesuré |
|---|---|---|
| Tous — prendre son poste | 0 | le tour commence sur le plan, la fenêtre du code ouverte d'elle-même |
| Caissière — ouvrir la caisse le matin | 5 | **5** (et **5** le lendemain, fond prérempli) |
| Serveur — ouvrir une table et envoyer | 7 + n | **9** (n = 2), **8** (n = 1) |
| Serveur — ajouter à sa table et envoyer | 6 + n | **7** (n = 1) |
| Serveur — imprimer l'addition | 6 | **6** (imprimante de tickets simulée) |
| Serveur — retirer un produit pas encore envoyé | 3 (2 si la ligne est sélectionnée) | **2** (ligne sélectionnée) |
| Serveur — changer le nombre de personnes | 2 | **2** |
| Serveur — produit épuisé refusé | — | **1** (« Produit épuisé », rien n'est ajouté) |
| Serveur + chef — annuler un produit envoyé, sur le poste du serveur | 3 + 5, + 1 si plus d'une unité | **9** (2 unités envoyées) |
| Chef seul — annuler un produit envoyé | 9 | **9** |
| Chef seul — annuler une table qui a des produits envoyés | 8 | **8** |
| Caissière — encaisser en espèces, somme exacte | 8 | **8** |
| Caissière — encaisser au poste d'un serveur resté identifié | 7 | **7** |
| Manager — prendre la main sur une addition ouverte au nom d'une caissière, puis encaisser | 8 | **8** |
| Caissière — deux parts d'une addition divisée | 14 + n | **15** (n = 1) ; la caisse revient d'elle-même à la table, la caissière toujours identifiée |
| Chef — sortir des espèces | 7 + saisie | **18** (7 + « 1000 » + « Monnaie ») |
| Chef — fermer la caisse, sans table ouverte | 7 + chiffres | **11** (4 chiffres) |
| Chef — fermer avec des tables ouvertes et les annuler | + 2 | **13** (7 + 4 chiffres + 2), avec 2 tables ouvertes |
| Manager — encaisser une table ouverte par une autre | 8 | **8** (« ouverte par » reste figé) |
| Une table servie de bout en bout | 27 + n | **30** (n = 3) |
| Le service, de l'ouverture à la dernière table (hors fermetures et lendemain) | — | **221** |

Le serveur garde ensuite ce qui a été fait (vérifié en Python après le
tour) : caisse ouverte par la caissière et fermée par le chef de salle, deux
fois ; six additions payées pour 5 500 FCFA, une sortie de 1 000, 4 500
comptés à la fermeture et repris en fond le lendemain ; « ouverte par » et
« encaissée par » de chaque addition (la table d'Awa encaissée par le
manager garde « ouverte par Awa ») ; la part « 4B » rattachée à son origine ;
cinq annulations, toutes autorisées par le chef de salle (deux produits, une
table, deux tables à la fermeture), aucune sans code ; le produit retiré
avant envoi n'est ni une saisie ni une annulation ; le produit épuisé n'a
jamais été ajouté ; le stock suit (la bouteille d'une table annulée à la
fermeture ne sort pas). La fenêtre de fermeture dit « Entrée ou sortie
d'espèces » et « 6 commandes », puis « 0 commande » le lendemain.

## 4. Installer, mettre à niveau

- **Restaurant seul** : `docs/INSTALLATION.md`, §9 (4 dossiers ; base créée
  avec le pays Cameroun ; ce qui est posé d'office ; les comptes ; ce que fait
  le manager avant le premier service).
- **Mise à niveau** d'une base qui a déjà ces modules : fermer les caisses,
  déposer les dossiers (jamais remplacer le répertoire entier), redémarrer,
  Apps (mode développeur) → « Mettre à jour la liste des Apps » → **Mettre à
  niveau** `aite_pos_restaurant`, `aite_pos_analytics`, `aite_pos_credit` ;
  installer à la main « AITE — Analyses du restaurant par employé » s'il est
  resté « Non installé ». Ne rien désinstaller pour une mise à niveau ; ne
  jamais retirer des fichiers avant d'avoir désinstallé le module depuis Apps.
- **Base hôtelière (client pilote)** : mettre à niveau `aite_pos_analytics`
  (18.0.2.1.6) et `aite_pos_credit` (18.0.2.0.6) ; redémarrer pour
  `aite_hotel_pos_link`. `aite_pos_restaurant` n'y est pas installé : les
  caisses ne changent pas. Vérifié sur une copie de la base de développement
  hôtelière (`dev/run_tests.sh` : « TOUT EST VERT »).
- **Ce que la mise à niveau fait seule** : la migration 18.0.2.0.6
  d'`aite_pos_credit` annule les ardoises restées ouvertes sur une commande
  annulée sans remboursement, et **signale au journal** (sans y toucher)
  celles qui sont déjà remboursées ou rattachées à une addition encore
  ouverte ; la vue de l'analyse AITE est recréée avec les familles.

## 5. Écart à nos choix par défaut : Q17

| Choix par défaut | Ce que fait le lot 1 | Pourquoi |
|---|---|---|
| Q17 : « pas de délai d'inactivité au départ » | Après **5 minutes** sans toucher l'écran, le poste revient au plan verrouillé ; la personne suivante retape son code. Le délai n'est pas réglable (REST-02-P2, lot 2). | REST-17 critère 2 exige le plan affiché sur un poste laissé seul 10 minutes, et le plan est verrouillé. Sans ce délai, ce critère dépendrait de la discipline du personnel. |

## 6. Écarts à la spécification

Regroupés par sujet ; chacun a été décidé et écrit au moment de son
incrément.

**Mise en service et réglages**
- Vue des réglages héritée de celle du Point de Vente (elle vise aussi les
  listes de `pos_hr`) ; la case est placée juste après « Est un
  bar/restaurant » (sa phrase dit « ci-dessous »), pas en fin de bloc.
- Caisse « Restaurant » posée au seul **premier** chargement du plan
  comptable de chaque société.
- Ses **Espèces** reprennent le journal d'espèces libre du plan comptable
  (la partie 4.4 prescrivait `_create_cash_payment_method({'name':
  "Espèces"})`, c'est-à-dire un second journal « Espèces ») ; un journal
  n'est créé que si aucun n'est libre (vérification finale).
- **Toute caisse créée ensuite** reçoit d'office des Espèces (journal libre,
  sinon créé à son nom, « Espèces Bar ») : non prévu par la spécification,
  qui ne parlait que de la caisse « Restaurant » (vérification finale : sans
  cela, une seconde caisse n'avait pas d'espèces).
- Le mode s'appelle **« Cash » en anglais** et « Espèces » en français (nom
  traduisible d'Odoo ; la spécification écrivait « Espèces » seul), et le
  français chargé après l'installation le renomme « Espèces »
  (vérification finale).
- Réglages d'`aite_pos_credit` renommés `aite_credit_*` et migration
  18.0.2.0.6 : non prévus par la spécification.
- Les réglages du Point de Vente sont réservés à Administration /
  Paramètres : c'est AITE qui coche la case et règle le délai, pas le
  compte du manager de la partie 4.4.
- Profil du manager : Administrateur du Point de Vente, Employés
  « Gestionnaire : Gérer tous les employés » (la spécification écrivait
  « Agent ») **et Facturation** (sans lui, Odoo refuse le rapport de session
  dès qu'une vente est payée).
- « Autoriser la vente sans table » se change caisse fermée, comme la case
  (la partie 4.3 ne le disait que de la case). Délai et refus des épuisés se
  changent caisse ouverte et s'appliquent à la réouverture ; ordre des
  réglages : case, délai, vente sans table, refus.
- Délai de moins d'une minute refusé par une contrainte (texte ajouté) ; un
  délai vide vaut 60 ; la phrase passe au singulier pour 1 minute.
- `_barcode = False` dès l'incrément 1 ; deux tours de fumée non prévus
  (`AiteModeActifTour`, `AiteModeInactifTour`).
- La phrase de la case décrit le lot 1 complet : l'incrément 1 n'a jamais été
  livré seul (point de l'incrément 1, réglé par cette livraison d'ensemble).

**Le code, le plan, les gestes réservés**
- `aite_ouvrir_caisse`, `aite_fermer_caisse` et `aite_autoriser_annulation`
  rendent `{'erreur': message}` au lieu de lever une erreur (la fenêtre
  reste ouverte, rien dans le journal) ; les gardes du serveur lèvent
  toujours une erreur.
- « Ouverte par » et « fermée par » (et leurs notes) sont écrits à
  l'ouverture et à la fermeture **effectives**, pas dans les requêtes ;
  fermer une caisse pas encore ouverte répond R3.
- Le compte de la caisse ne ferme plus depuis la gestion sans code ; seul un
  responsable du Point de Vente le fait. Les champs de session sont protégés
  en écriture et en création.
- Le plan se reverrouille après un geste du menu ≡ ; la fermeture réutilise
  le code de la visite si la personne a le droit de fermer (T3).
- R14 remplace aussi la fenêtre d'Odoo à la confirmation de la fermeture.
- « Obtenir des codes QR » reste dans le menu ≡ sur petit écran (le masquer
  demanderait de dépendre de `pos_self_order`).
- Hors mode, `aitePeut` rend toujours vrai ; « Retour » remplace « Discard »
  sur toutes les fenêtres numériques, hors mode compris.
- Bouton d'ardoise : décision d'arbitrage sur AH-02 — hors mode, exactement
  le comportement d'avant ; en mode, manager seul et seulement s'il existe un
  mode « ardoise ».

**La table et le journal des saisies**
- Code et personnes dans une seule fenêtre, en deux étapes, avec une
  relecture du serveur entre les deux ; R5 affiché dans la fenêtre ; « 9 et
  plus » ouvre son pavé sous les huit boutons ; étape des personnes aussi pour
  une vente « + » portée sur une table libre.
- L'addition quittée est enregistrée à **chaque** changement d'addition
  courante (onglet, liste, sélecteur, numéro tapé), au nom de qui l'a
  remplie (T19 étendu), sauf pendant une division ou un déplacement.
- Une table touchée ne reprend qu'une addition résiduelle (jamais enregistrée
  ni réservée) ; pas de synchronisation de plus après une division.
- Phrase d'état au-dessus de l'addition ; bouton des personnes masqué sur une
  vente sans table ou une part ; rangée principale sans icône.
- Numéro inconnu : « Retour » depuis le plan laisse le plan verrouillé, depuis
  l'écran de commande ramène à l'addition d'avant. R4 a une variante pour la
  vente sans table.
- Heure reçue de la caisse acceptée seulement si elle est plus ancienne et
  pas dans le futur ; textes des notes de traçage écrits par nous (la
  spécification ne les donnait pas) ; journal : libellés « Employé » et
  « Article ».
- Espaces insécables dans tous les textes de la caisse (« ? » et « : » ne
  passent plus seuls à la ligne).

**Les annulations**
- La demande d'annulation prend aussi sa nature (produit, table,
  fermeture) ; pour une table ou la fermeture, le serveur annule tout ce
  qu'il sait parti et rend les quantités annulées ; une clé rejouée ailleurs
  ou une ligne en double : « Demande d'annulation incomplète. » ; motif
  disparu : « Motif inconnu : rouvrez la fenêtre d'annulation. » (textes
  ajoutés).
- Bon d'annulation fait de la seule ligne annulée (au lieu de la fonction
  d'Odoo qui enverrait aussi les autres produits pas encore partis).
- « Annulation sans code » écrite à l'annulation et à la suppression d'une
  addition, d'où qu'elles viennent ; « Retrait sans code » pour toute baisse
  ou suppression directe d'une ligne envoyée et toute part négative hors
  remboursement.
- Pavé : ⌫ et « +/- » ramènent d'abord librement une ligne à ce qui est
  parti, puis ouvrent la fenêtre ; « +/- » sur une ligne pas envoyée la
  retire (jamais de ligne négative hors remboursement) ; filet « Quantité
  négative » (titre et texte ajoutés).
- Fenêtre : code inconnu → R1 dans la fenêtre ; code sans le droit → R8 en
  notification ; R24 dans la fenêtre ; R27 : la fenêtre reste, même clé au
  nouvel essai ; R26 : la fenêtre se ferme ; un motif archivé pendant que la
  fenêtre est ouverte est accepté.
- Fermeture : fenêtre de confirmation d'Odoo avec nos textes et le titre
  « Fermer la caisse », variante au singulier ; pas de fenêtre de motif si
  aucune table n'a de produit envoyé ; pas de notification après
  l'annulation d'une table ou à la fermeture.
- Libellés de champs distincts (« Employé demandeur » / « Demandée par »,
  « Responsable » / « Autorisée par », « Fiche du motif » / « Motif ») ;
  icône du menu Restaurant ; colonne « Nature » masquée par défaut ; bouton
  « Annulations » de la fiche réservé au groupe de lecture.
- Auteur d'une trace sans code : la gestion est reconnue à l'action du menu
  « Action » ou à un compte autre que celui qui a ouvert la session ; la
  tablette doit donc être ouverte sous le compte de la caisse.

**Couleurs et stock**
- Le refus des épuisés n'est pas dans `addLineToCurrentOrder` (que la note
  cuisine et d'autres modules utilisent pour autre chose) mais aux gestes qui
  ajoutent : toucher, code-barres, fenêtre de configuration, pavé.
- Avant tout refus, le stock est relu sur le serveur : à 2 ou moins (T20),
  et aussi quand la quantité demandée dépasse le reste connu ; un produit
  sans suivi n'attend jamais ; une erreur du serveur laisse vendre.
- Pavé : un chiffre qui demande une relecture est appliqué au retour du
  serveur s'il est encore celui du pavé, de la même ligne, de la même
  addition ; les gestes passent l'un après l'autre (double toucher sur la
  dernière bouteille : le second est refusé), attente bornée à 10 s.
- Le disponible peut être négatif ; il est limité à la société de la
  caisse ; tables libres marquées « libre » ; pastille de couleur dans la
  légende.

**Rapports et analyses**
- Le tableau croisé de l'analyse AITE s'ouvre toujours par catégorie de
  produit (une base hôtelière garde ses rapports) ; les lignes Famille >
  Sous-famille viennent du favori « Ventes par famille » (partie 5.4).
- Le champ « Famille » est un champ de recherche (nom exact d'abord, puis
  « contient »), pas un filtre « contient » sur les trois niveaux.
- Liste propre à « Personnes et tables » (Date, Table, Personnes, Articles,
  Ouverte par, Encaissée par, Total en FCFA, sommes) : la spécification ne
  la décrivait pas.
- Bloc du rapport de fermeture seulement pour une caisse au service à table
  contrôlé, et pas dans le rapport par employé de `pos_hr` ; quantités
  écrites par le serveur dans la langue de l'utilisateur (« 1,5 »).
- Crochet de désinstallation de la passerelle (sans lui, Odoo emporterait la
  vue de l'analyse).
- La « première » famille d'un article est triée sur le nom anglais du champ
  traduisible (`name->>'en_US'`) ; la vue relit aussi les familles et les
  produits à jour (`flush_model` sur les catégories de caisse et les
  produits), en plus des commandes.

**Outillage et tests**
- Scénario de l'incrément 5 : la Guinness remplace la Castel pour le stock
  (Odoo refuse de changer le suivi d'un produit déjà vendu) ; tours joués
  au-delà de la spécification (couleurs à 60 et 90 minutes, REST-17 critère
  3, mémoire du stock forcée à 0, réglage décoché, tours des correctifs,
  code-barres).
- Écarts d'étape, devenus sans objet avec la livraison complète : pas de
  fichiers de sécurité à l'incrément 1 (ajoutés à l'incrément 4) ; scénario
  de l'incrément 1 écrit après le code (les corrections, elles, ont été
  jouées en rouge d'abord) ; Q19 (R4) inerte jusqu'à l'incrément 3, puis en
  vigueur avec R19 ; drapeaux de déplacement, « Remboursement » masqué, « + »
  masqué et R17 pris en avance à l'incrément 2 ; compteurs en logique pure à
  l'incrément 3 (champs à l'incrément 6) ; « Retrait sans code » écrit au
  journal à partir de l'incrément 4 ; tour de prise en main réécrit à
  l'incrément 3 (le manager encaisse par le code de « J'encaisse »).
- Le scénario novice se joue aussi sur la base de travail `aite_resto` : il
  reprend l'équipe, la salle et les familles de la graine, ferme le temps du
  scénario la session « Contrôle d'ouverture » qu'Odoo rouvre après chaque
  fermeture (rollback final), et ne s'arrête que sur une caisse vraiment en
  service (ouverte ou en cours de fermeture).
- La graine ne pose aucune taxe : les prix de la carte sont des prix TTC
  ronds ; ses codes d'employés sont des codes de démonstration (le premier
  chiffre suit le niveau).
- `dev/setup_env.sh` garde le thème MuK dans `dev/odoo.conf` quand il y
  était : préparer la base du restaurant ne retire pas le thème d'`aite_dev`.

**Revue de la partie 6b (outillage, documentation, recette)**
- Fenêtre de fermeture d'Odoo, en mode : « Entrée ou sortie d'espèces »
  (bouton), « Entrées et sorties d'espèces » (détail des mouvements) et
  « {n} commande » / « {n} commandes » remplacent « Cash entrant/sortant » et
  « 1 commandes » ; ces textes ne figurent pas dans la partie 1.4 (règle 6 :
  pas d'anglais résiduel, et le même geste porte le même nom que dans le menu
  ≡). `aite_pos_restaurant` passe en 18.0.1.0.6.
- Favori « Ventes par famille » : en plus des lignes Famille > Sous-famille
  (partie 5.4), aucune colonne (une colonne « Total » avec ses quatre
  mesures, au lieu de quatre mesures répétées pour chaque catégorie de
  produit) ; `aite_pos_analytics` passe en 18.0.2.1.6 (donnée).
- `dev/setup_env.sh` et `dev/run_tests.sh restaurant` refusent une base qui
  n'est pas du bon genre (nouveau fichier `dev/etat_base.py`) : la variable
  `ODOO_DB` est gardée (elle sert aussi aux bases jetables), mais elle ne peut
  plus désigner la base hôtelière en mode restaurant.
- `AiteParcoursTour` joue toutes les lignes de la partie 1.2 (la consigne de
  6b n'en demandait qu'une partie), puis le lendemain : réouverture avec le
  fond prérempli et fermeture sans vente ; 516 étapes.
- `recette/build_xlsx.py` et `build_plan.py` : 50 lignes libres après le
  dernier cas dans les formules, nombre de modules compté dans `addons/`,
  version du cahier dans `cas_de_test.py`, conditions préalables propres au
  restaurant seul.

## 7. Limites (à dire au client)

**Partie 8.3 de la spécification**
- **L'identité est affirmée par le poste.** Comme dans `pos_hr`, le code est
  comparé sur la tablette (empreinte sans sel) : suffisant pour savoir qui a
  fait quoi, pas une sécurité forte. Les codes d'ouverture, de fermeture et
  d'annulation sont vérifiés par le serveur, mais restent lisibles de la même
  façon. Une badgeuse pour les supérieurs est au lot 2 (Q18).
- **Le déplacement est déclaratif** : quelqu'un qui modifie le code de la page
  pourrait faire passer un retrait pour un déplacement (même niveau
  d'attaque que la falsification de l'identité).
- **Le code de la visite reste en mémoire** du poste jusqu'au verrou suivant.
- **« Garder l'employé identifié » (18.0.1.0.24)** : avec un délai de 1 à
  30 minutes, la tablette laissée sans cadenas commande sous le nom affiché
  jusqu'à la fin du délai ; quelqu'un d'autre qui la prend pendant ce temps
  passe pour l'employé affiché dans le journal des saisies. Les gestes du
  responsable redemandent le code, les droits ne changent pas. Toucher
  « Verrouiller » en posant la tablette ; 0 remet le code à chaque table.
- **Hors connexion**, on vend sans contrôle de stock, sans annulation, sans
  ouverture ni fermeture de caisse (Q59) ; les saisies faites pendant la
  coupure sont attribuées à la personne identifiée quand l'addition est
  enfin enregistrée.
- **Deux postes peuvent encore ouvrir la même table libre** dans la seconde
  qui sépare la relecture du serveur de l'enregistrement de l'addition.
- **Les horloges des tablettes** doivent être à l'heure : l'heure d'ouverture
  vient du serveur, mais la durée et la couleur sont comptées par chaque
  poste.
- **Le stock** suppose le mode « temps réel » d'Odoo (réglage par défaut) ; un
  produit suivi vendu dans une **formule** n'est pas contrôlé (Q69).
- **Les filets de la caisse** rendent un message que seul le pavé affiche ; un
  module tiers qui baisse une quantité sans le lire (fidélité, cartes
  cadeaux) n'afficherait rien ; le serveur trace quand même.

**Trouvées en développement**
- Le **refus des épuisés est fait par le poste** : une vente qui le contourne
  (requête forgée, module tiers, poste hors connexion) n'est ni refusée ni
  tracée par le serveur, et le disponible peut devenir négatif. Un produit
  dont « Suivre l'inventaire » change pendant le service est vu à la
  réouverture de la caisse.
- Le **prix et la remise d'une ligne envoyée** ne sont pas surveillés : la
  touche « Prix » est réservée au manager et les remises sont décochées, mais
  une requête forgée du compte de la caisse peut baisser un prix sans trace.
- Un **remboursement** est reconnu à sa ligne d'origine, déclarée par le
  poste : une requête forgée qui la pose sur une ligne négative échappe au
  « Retrait sans code ».
- Une trace sans code écrite par le compte de la caisse **depuis la gestion**
  sans passer par le menu « Action » (suppression depuis la liste) est au
  nom de l'employé de l'addition.
- Un second poste resté sur une **copie ancienne** qui renvoie une ligne plus
  basse fait noter deux fois la même unité au journal des saisies (le
  serveur ne la distingue pas d'un vrai retrait suivi d'un ajout).
- Deux postes sur la même table : la synchronisation d'Odoo peut tracer à
  tort « Annulation sans code » sur une addition en double ; deux demandes
  d'annulation simultanées avec la même clé écrivent une ligne ERROR « bad
  query » dans le journal du serveur (Odoo rejoue la seconde, qui rend la
  première réponse).
- Une tablette dont l'horloge retarde peut faire garder au serveur sa propre
  copie de ce qui est parti (le verrou, baissé par le serveur, n'en dépend
  pas).
- Le pavé d'Odoo ignore plus de deux touches très rapprochées : ⌫ ⌫ tapé
  trop vite est perdu.
- **« Tableau » au lieu de « Table »** dans la barre du plan et la colonne
  « Table » de « Commandes » (collision de traductions d'Odoo : « Table » est
  traduit « Tableau » par des modules installés avec le Point de Vente).
  Constaté aussi sur une base **restaurant seul**, sans aucun module
  hôtelier, et **instable** : sur la même base, la caisse ouverte par le
  tableau de bord (« Ouvrir la caisse ») comme par son adresse directe a
  affiché « Tableau » avant le premier service, puis « Table » après ; les
  captures de `captures/restaurant/` montrent « Table ». Le client du
  restaurant peut donc le voir. À traiter avec les traductions (AH-09).
- La notification après « J'envoie » reprend, comme les compteurs du bouton
  d'Odoo, le nom de la famille la plus fine du produit, tel quel, sous la
  forme « famille × quantité » : « Envoyé : Pizzas × 1, Bière × 2. » avec la
  carte de démonstration (la partie 1.4 donnait l'exemple « 2 Boisson,
  1 Nourriture »). Jusqu'en 18.0.1.0.8, elle disait « 1 Pizzas, 2 Bière » : le
  nom de la famille n'était pas accordé au nombre (recette) ; la forme
  « famille × quantité » n'en demande aucun. Les vidéos de `docs/guides/videos`
  montrent encore l'ancien texte (`docs/videos/ECARTS.md`).
- **Après chaque fermeture, la tablette rouvre une session** en « Contrôle
  d'ouverture » (comportement d'Odoo : la page se recharge et Odoo crée la
  session suivante). Tant qu'elle existe, Odoo grise « Service à table
  contrôlé » et « Autoriser la vente sans table » dans les réglages, et
  l'administrateur ne peut pas supprimer cette session (droits d'Odoo). Le
  délai de l'orange et le refus des épuisés, eux, se changent à tout
  moment.
- **« Articles »** est un décimal (un produit pesé compte 0,5) et s'affiche
  « 20,00 » dans le tableau croisé ; les montants du tableau croisé n'ont
  pas « FCFA » (format d'Odoo).
- **Caisses mêlées** : « Ventes sans table » et « Personnes et tables »
  comptent aussi les ventes d'une caisse qui n'est pas au service à table,
  quand plusieurs caisses partagent la base.
- La passerelle `aite_pos_analytics_hr` ne s'installe seule qu'à
  l'installation : sur une base où `aite_pos_analytics` et
  `aite_pos_restaurant` étaient déjà installés, l'installer à la main.
- Le prix moyen par personne reste celui du tableau de bord standard d'Odoo,
  qui compte les ventes sans table et les remboursements comme des personnes
  (REST-26-P1, lot 2). La carte « par caissier » du tableau de bord AITE lit
  toujours le compte Odoo (hors lot 1).
- Le rendu du rapport par employé de `pos_hr` écrit un avertissement « t-key »
  d'Odoo dans le journal du serveur (sans effet à l'écran).
- **Société créée ensuite, succursale** : la caisse « Restaurant » n'est
  posée au chargement du plan comptable que si la société a un entrepôt.
  Or Odoo 18 ne crée d'entrepôt d'office que pour la première société de la
  base (et dans ses tests) : une société ou une succursale créée ensuite dans
  la gestion n'a pas sa caisse, et le journal du serveur porte l'avertissement
  « caisse « Restaurant » non créée » (essai hors tests : plan chargé,
  0 entrepôt, 0 caisse). Le cas du client (une base, une société) n'est pas
  touché ; pour une seconde société, la suite est à trancher (point 28).
- **Hôtel avec restaurant : un seul journal d'espèces pour deux tiroirs.**
  Les Espèces de la caisse « Restaurant » sont sur le journal d'espèces du
  plan comptable ; la réception de l'hôtel, tant que son « Journal des
  encaissements » n'est pas réglé, encaisse les folios en espèces sur le
  premier journal d'espèces de la société, c'est-à-dire le même (essai de la
  revue : base du restaurant, puis `aite_hotel_pos_link` installé : la
  réception et la caisse sur CSH1 ; avant la correction du journal, la
  caisse avait le sien). Pour un hôtel avec restaurant, AITE règle à
  l'installation **Paramètres → Gestion Hôtelière → Comptabilité des
  règlements → « Journal des encaissements »** sur un journal d'espèces
  propre à la réception (créé dans Facturation → Configuration →
  Comptabilité → Journaux). Le client pilote ne reçoit pas `aite_pos_restaurant` dans
  cette livraison (point 20) ; s'il le reçoit un jour, régler ce journal
  d'abord.
- **Les marges d'`aite_pos_analytics` remplacent celles d'Odoo** (depuis la
  première version, donc dans la 18.0.2.1.4 livrée ; sans lien avec le
  lot 1) : le module redéfinit les champs d'Odoo « Coût total » et « Marge »
  des lignes de caisse (coût = prix de revient du produit figé à la vente,
  dans la monnaie de la société). Le coût réel d'Odoo (premier entré premier
  sorti, valorisation en temps réel, conversion dans la monnaie de la
  caisse) n'est plus calculé, y compris dans les rapports d'Odoo ; trois
  tests d'Odoo (`TestPosMargin`) échouent pour cette raison, aussi sur une
  base qui n'a qu'`aite_pos_analytics`. Voir les points à valider.
- Le nom d'application d'`aite_pos_analytics` porte encore le nom du client
  pilote (« AITE — POS Analytics (LAVERANDAH) ») : visible dans les
  Applications d'un autre client (AH-11).

## 8. Ce qui n'a pas été essayé

À jouer avant de le promettre au client, sur sa tablette et sur
l'hébergement réel (partie 8.2 de la spécification, et ce que les tours ne
peuvent pas jouer) :
- **Enterprise** : écran de cuisine (`pos_preparation_display`), réservation
  de tables, et les deux sélecteurs d'écran visés par texte ou par position
  (« Fermer la caisse », libellé de « J'envoie ») ;
- une imprimante de cuisine réelle : le bon d'annulation imprimé et ce qui
  part avec lui ; « Bon d'annulation envoyé. » n'a jamais été vu ;
- deux postes réels sur la même table (« Commande dépassée » et R29,
  annulation sur un poste resté sur une copie ancienne, même table libre
  ouverte à deux) ; le canal temps réel derrière l'hébergement ; R27 hors
  connexion ;
- le délai de 5 minutes et la minuterie de 30 s de l'écran de commande
  mesurés à l'écran (les tours appellent l'étape directement ; la minuterie
  du plan, elle, a été vue à l'écran) ;
- la taille des touches et des gros boutons sur la tablette du client, la
  lisibilité des couleurs, le temps de la requête de stock sur le réseau du
  client ;
- la lecture d'un code-barres GS1 ou de quantité ; une horloge de tablette
  déréglée ;
- les libellés d'Odoo restés en anglais hors de nos écrans (« Backend »,
  « Your logo » : AH-09) ;
- une imprimante de tickets réelle : l'addition et le bon de sortie
  d'espèces ont été joués avec une imprimante simulée (sans imprimante, Odoo
  affiche un aperçu : une touche de plus pour le fermer) ;
- les touches de la partie 3 ont été comptées dans Chrome à 1 280 × 800, pas
  sur la tablette du client ; le retrait d'un produit pas encore envoyé n'a
  été compté que ligne déjà sélectionnée (2 touches, pas 3) ;
- les trois comptes du §9.5 d'INSTALLATION créés à la main jusqu'au bout :
  la graine les crée par programme, avec les mêmes droits, et le scénario
  novice vérifie ces droits.

## 9. Tests de la livraison

Bases jetables, Odoo 18 Community, chaque base créée comme l'écran de
création (Cameroun, français, sans démonstration) ; une seule base, un seul
Odoo à la fois. Chiffres du rejeu final de la partie 6b (14/11/2026, après
la revue) ; ceux des incréments 1 à 6a sont dans les corps de leurs commits.
- **Installation à froid** des modules du restaurant (`pos_restaurant`,
  `pos_hr`, `aite_pos_restaurant`, `aite_pos_credit`, `aite_pos_analytics`) :
  sortie 0 en 64 s, 0 ligne ERROR ou WARNING d'Odoo ; la passerelle
  `aite_pos_analytics_hr` installée seule ; caisse « Restaurant » cochée
  (délai 60, refus des épuisés coché, vente sans table décochée) ; FCFA ;
  aucun modèle hôtelier ; favori « Ventes par famille » sans colonne.
- **Installation par l'écran** (développeur), en suivant
  `docs/INSTALLATION.md` §9 dans le navigateur (base créée par l'écran de
  création d'Odoo, modules activés par Apps) : 29 contrôles sur 31 du premier
  coup, les 2 écarts étant deux libellés de la fiche produit, corrigés dans
  le §9 ; ce parcours-là ouvrait les écrans par leur adresse.
- **Chemins de menus du §9 suivis clic par clic** (revue de 6b : trois
  chemins étaient faux, corrigés) : menu des applications, puis le menu,
  puis l'entrée, avec les comptes administrateur, manager, chef de salle et
  caisse de la graine : 22 contrôles OK, 0 erreur JavaScript (dont « Mettre
  à jour la liste des Apps » en mode développeur, les six réglages du bloc
  Restaurant, « Mettre la quantité à jour », « Niveau en caisse » et « Code
  caisse » sur la fiche d'un nouvel employé, la fenêtre du code à
  l'ouverture de la caisse par « Ouvrir la caisse »).
- **Tests Odoo** d'`aite_pos_restaurant`, `aite_pos_credit`,
  `aite_pos_analytics` et `aite_pos_analytics_hr`, sans mise à niveau : 440
  tests, 0 échec, 0 erreur, 39 tours de caisse réellement joués dans Chrome
  (« tour succeeded »), 0 ligne ERROR ou WARNING ; avec `aite_hotel_pos_link`
  installé : 481 tests, 0 échec, 39 tours ; seul test sauté : le kit
  (Fabrication absente). Vérification finale (base neuve, code final, après
  les corrections du journal, des Espèces et de la marge) : 447 tests (6 de
  plus dans `TestInstallation`, 1 dans `TestPosMargins`), 0 échec, 0 erreur,
  39 tours, 0 ligne ERROR ou WARNING ; sautés : les deux tests de la note de
  chambre et le kit ; puis `aite_hotel_pos_link` installé (journaux, modes
  et caisses inchangés) : ses 41 tests et les deux tests de la note de
  chambre, 43 tests, 0 échec, 0 erreur. Les tests d'installation activent le
  français s'il manque : ils passent aussi sur une base en anglais.
- **`AiteParcoursTour`** : toutes les lignes de la partie 1.2 (partie 3),
  516 étapes ; il échoue bien si une mesure s'écarte de la partie 1.2 (essais
  du développeur : compte faux, valeur attendue fausse) et si la fenêtre de
  fermeture affiche encore « Cash entrant/sortant » (essai de la revue :
  rouge avant la correction).
- **Tours standard d'Odoo** (base en anglais, `pos_hr`, `pos_restaurant`,
  `pos_hr_restaurant`) : 43 tests, 0 échec, 55 tours ; une seule ligne
  ERROR, connue (bibliothèque `rlPyCairo` absente).
- **Suites standard complètes du Point de Vente d'Odoo** (chasse aux
  régressions et vérification finale, 14/11/2026 ; bases en anglais,
  Cameroun, sans démonstration ; tests joués sans mise à niveau) : une base
  de référence sans nos modules (`pos_restaurant`, `pos_hr`) contre une base
  avec nos modules, test par test. Mêmes modules du Point de Vente installés
  des deux côtés (`sale` et `sale_stock` en plus avec nos modules :
  `aite_pos_credit` dépend de `sale`). Code final : `pos_hr` 12 tests,
  `pos_restaurant` 31 (1 sauté par Odoo), `pos_hr_restaurant` 0,
  `pos_online_payment` 10, `pos_online_payment_self_order` 1 : 0 échec des
  deux côtés, mêmes tours (15, 40, 4, 1) ; `pos_self_order` 44 : 11 échecs et
  7 erreurs d'Odoo, les mêmes des deux côtés ; au total « 11 failed,
  7 error(s) of 98 tests » des deux côtés, sans aucune différence test par
  test. `point_of_sale` : référence « 2 failed, 1 error(s) of 401 tests »
  (échecs d'Odoo : `test_product_combo_price`, bureau et mobile ; erreur :
  `TestPointOfSale.test_no_default_pricelist`). Avec nos modules, après la
  seule correction du journal (un seul journal « Espèces ») : 7 échecs de
  plus (les deux tours de fermeture de caisse, en version bureau et mobile,
  et trois tests de marge), l'erreur de `test_report_listing` et la
  préparation de `TestPointOfSale` en erreur (« 9 failed, 2 error(s) of
  399 tests »). Code final : « 5 failed, 1 error(s) of 399 tests », 216 tours ;
  restent les deux échecs d'Odoo, les trois tests de marge (§7, point 27) et
  la préparation de `TestPointOfSale`, qui crée une société pendant le
  chargement du Point de Vente, avant `sale_stock` : même erreur sur la
  référence dès que `sale` est installé, sans aucun module AITE ; sans effet
  hors des tests (d'où 399 tests au lieu de 401). Lignes ERROR du journal
  hors résultats de tests : la préparation de `TestPointOfSale` et les deux
  tours combo d'Odoo ; la ligne ERROR « read-only transaction » du tour
  d'Odoo `test_receipt_screen_edit_payment_lines` (défaut d'`aite_pos_analytics`,
  §2) a disparu ; 0 WARNING.
- **Scénario novice** (`dev/run_tests.sh restaurant`) : 155 vérifications,
  0 KO, sur la base de travail `aite_resto` créée par `dev/setup_env.sh
  --restaurant`, et sur une base où la caisse a servi puis fermé (session
  « Contrôle d'ouverture » en attente, cas qui rendait le script rouge avant
  la revue) ; audit des menus : 6 menus, aucun problème ; tests purs :
  vague 1 28, restaurant 29, socle 18 fichiers. Vérification finale sur une
  base neuve préparée comme `aite_resto` (création, installation, graine) :
  155 vérifications (une de plus : aucun journal d'espèces laissé libre à
  côté de celui de la caisse), 0 KO, audit de 6 menus, « TOUT EST VERT » ;
  vert aussi avec une seconde caisse « Bar » gardée (son journal « Espèces
  Bar ») ; le premier contrôle écrit (« un seul journal d'espèces ») y était
  rouge à tort. La base de travail `aite_resto` existante a été installée
  avant la correction : elle a encore un journal d'espèces libre (CSH1) à
  côté de celui de la caisse (CSH2), et cette vérification y est rouge
  (essai sur une copie) tant qu'elle n'est pas recréée : `PGPASSWORD=odoo
  dropdb -h localhost -U odoo aite_resto && rm -rf
  dev/filestore/filestore/aite_resto`, puis `dev/setup_env.sh
  --restaurant`.
- **Garde-fous** : `dev/setup_env.sh --restaurant` sur une copie de la base
  hôtelière, ou sur une base sans restaurant, s'arrête en erreur sans rien y
  installer (modules, produits, comptes et caisses inchangés) ;
  `dev/run_tests.sh restaurant` refuse une base absente, hôtelière ou sans
  restaurant ; le mode hôtel refuse la base du restaurant.
- **Graine relancée** : rien n'est créé deux fois (mêmes comptes en base
  avant et après).
- **Non-régression de l'hôtel** : copie de la base de développement
  hôtelière, mise à niveau d'`aite_pos_credit` (migration 18.0.2.0.6 jouée)
  et d'`aite_pos_analytics` (18.0.2.1.4 → 18.0.2.1.6), 0 ligne ERROR ou
  WARNING, puis `dev/run_tests.sh` : scénarios 38, 36, 46 et 33
  vérifications, 0 KO, audit de 38 menus, « TOUT EST VERT » (rejoué à
  l'identique par la vérification finale, code final).
- **Captures** (`captures/restaurant/`, 23 images, 2,8 Mo) prises par
  `tests/restaurant/shots.py` sur une copie de la base du restaurant, 0
  erreur JavaScript, 0 ligne ERROR ou WARNING du serveur, regardées une à
  une.
- **Cahier de recette** régénéré : 250 cas dont 104 du domaine R (R104 :
  un seul journal d'espèces, une caisse créée ensuite a ses Espèces), PDF de
  24 pages, totaux recalculés par LibreOffice sur une copie (250, R 104).
- **Enterprise** : aucune base Enterprise n'était disponible ; rien n'y a
  été joué, rien n'a été simulé.
- `dev/run_tests.sh` n'a pas été joué sur la base de développement hôtelière
  elle-même, mais sur une copie jetable (consigne : la base de travail n'est
  jamais modifiée par les essais).

## 10. Points à valider par AITE

1. **Q17, délai de 5 minutes.** Le poste revient au plan verrouillé après
   5 minutes sans activité (partie 5). Question au client : « Acceptez-vous
   ce retour automatique, sachant que sans lui un poste laissé seul ne
   montre plus le plan ? »
2. **Encaissement par le manager à la place d'une caissière restée
   identifiée** (REST-02 critère 2, cas résiduel) : il doit toucher le nom en
   haut et taper son code. Garde-t-on ce geste, ou demande-t-on le code à
   chaque « J'encaisse » (4 touches de plus par encaissement) ?
3. **Passage en force d'un produit épuisé par un supérieur (19d)** : hors
   lot 1 ; en attendant, R11 fait enregistrer l'entrée de stock par le
   manager. Le client accepte-t-il d'attendre le lot 2 ?
4. **Compte de la caisse « Utilisateur »** : le plan se dessine dans la
   gestion et la réunion de tables passe seulement par « Déplacer ou
   réunir ». Valide-t-on ce choix, laissé ouvert dans le périmètre ?
5. **« Suivi des modifications de commandes » décoché** alors que le
   périmètre le cochait : le journal AITE le remplace. Le confirme-t-on au
   client ?
6. **Deux classements de familles** (familles de la caisse et catégories de
   produit) à tenir tant que le tableau de bord AITE et l'onglet « Par
   catégorie » lisent la catégorie de produit, et l'analyse s'ouvre par
   catégorie (familles par le favori). Les reprend-on au lot 2 ?
7. **Fermer au-delà de l'écart maximum** réservé au manager (Q8) ; **Mobile
   Money** créé comme mode manuel, sans « Carte » (Q56). Valide-t-on ces deux
   choix par défaut ? (Le Messager a répondu à Q56 le 18/12/2026 : Orange
   Money, Mobile Money, Banque, Espèces, posés sur sa caisse par
   `aite_resto_messager` 18.0.1.0.6 ; la caisse générique d'`aite_pos_restaurant`
   garde Espèces et Mobile Money.)
8. **Enterprise** : quand et sur quelle base joue-t-on le tour de fumée
   (écran de cuisine, réservation de tables, deux sélecteurs par texte ou
   position) avant la livraison ?
9. **Droit Facturation du manager** : sans lui, Odoo refuse le rapport de
   session dès qu'une vente est payée. L'ajoute-t-on à la partie 4.4 de la
   spécification (il est déjà dans la graine et dans INSTALLATION) ?
10. **Qui règle la caisse** : la case, le délai de l'orange, la vente sans
    table et le refus des épuisés sont dans les réglages du Point de Vente,
    réservés à l'administrateur d'Odoo. AITE garde-t-il ces réglages, ou
    donne-t-on au manager l'accès aux réglages ?
11. **« Articles » décimal et montants sans « FCFA »** dans le tableau croisé
    (format d'Odoo) : passe-t-on « Articles » en entier (au prix des
    quantités pesées), et accepte-t-on l'affichage des montants ?
12. **Caisses mêlées** : les ventes d'une caisse hors service à table
    comptent dans « Ventes sans table » et « Personnes et tables ».
    Le dit-on au client, ou filtre-t-on ces rapports par caisse ?
13. **Qui est « la gestion »** pour une trace sans code : la tablette doit
    être ouverte sous le compte de la caisse, et une addition supprimée depuis
    la liste de la gestion par ce même compte est au nom de l'employé de
    l'addition. Est-ce acceptable ?
14. **Prix et remise d'une ligne envoyée** non surveillés (requête forgée) :
    garde-t-on cette limite, ou trace-t-on au lot 2, et comment distinguer
    alors les vrais changements de prix du manager ?
15. **Refus des épuisés fait par le poste seul** : garde-t-on la limite, ou
    ajoute-t-on au lot 2 une note dans l'historique de l'addition quand une
    synchronisation fait passer le disponible sous zéro ?
16. **Relecture du stock quand la quantité demandée dépasse le reste connu**
    (écart léger à T20, qui ne relisait qu'à 2 ou moins) : la valide-t-on ?
17. **« Tableau » au lieu de « Table »** dans la barre du plan, constaté aussi
    sur un restaurant seul, de façon instable (avant le premier service, puis
    plus après) : le client du restaurant comme le client pilote peuvent le
    voir. Le traite-t-on avant la livraison du lot 1, ou avec les
    traductions (AH-09, lot 2) ?
18. **Textes ajoutés hors spécification** : « Pas de quantité négative sur
    une addition : pour retirer un produit, touchez ⌫. » (titre « Quantité
    négative ») ; « Demande d'annulation incomplète. » ; « Motif inconnu :
    rouvrez la fenêtre d'annulation. » ; « Le délai avant l'orange doit être
    d'au moins 1 minute. » ; le libellé « Ce qui va se passer ». Les
    valide-t-on tels quels ?
19. **Ardoises signalées par la migration 18.0.2.0.6** chez le client pilote
    (déjà remboursées, ou rattachées à une addition encore ouverte) : qui les
    reprend, et quand ?
20. **Livraison au client pilote** : lui livre-t-on maintenant
    `aite_pos_credit` 18.0.2.0.6 (AH-01 change la naissance des ardoises),
    `aite_pos_analytics` 18.0.2.1.6 et la correction d'`aite_hotel_pos_link`
    (version inchangée, redémarrage seul) ?
21. **Passerelle installée à la main** sur une base où l'analyse et le
    restaurant étaient déjà installés : acceptable, ou prévoit-on une
    installation automatique à la mise à niveau ?
22. **Noms hérités du client pilote** dans les fiches d'applications et les
    cartes (AH-11 : « AITE — POS Analytics (LAVERANDAH) », « Top bières »,
    « Consignes d'emballages ») et **étude comparative** (AH-10) : les
    corrige-t-on avant toute présentation au client du restaurant ?
23. **TVA de la carte** : Odoo pose d'office sur chaque nouveau produit la TVA
    de 19,25 % hors taxes (un prix de 1 000 FCFA est encaissé 1 193 FCFA,
    constaté sur une base neuve) ; la graine de démonstration ne pose aucune
    taxe. Quelle taxe « prix TTC » AITE règle-t-il avec le comptable du client
    avant la saisie de la carte ?
24. **Essais sur place** (partie 8 ci-dessus) : quand les joue-t-on sur la
    tablette et l'hébergement du client, imprimantes de cuisine et deux
    postes compris ?
25. **Changer la case ou la vente sans table sur une caisse déjà utilisée** :
    après chaque fermeture, la tablette rouvre une session « Contrôle
    d'ouverture » qui grise ces deux réglages, et l'administrateur ne peut pas
    la supprimer. Accepte-t-on cette contrainte d'Odoo (faire ces réglages
    avant la mise en service), ou faut-il un moyen de les changer ensuite ?
26. **Compte de la notification « Envoyé : … »** : par famille la plus fine
    du produit, comme les compteurs du bouton « J'envoie » d'Odoo, sous la
    forme « famille × quantité » (« Pizzas × 1, Bière × 2 ») : le nom de la
    famille est repris tel quel, sans accord à faire.
    Garde-t-on ce compte, ou compte-t-on par famille de premier niveau
    (« Nourriture × 1, Boisson × 2 », l'exemple de la partie 1.4) ?
27. **Marges d'`aite_pos_analytics`** (constat de la chasse aux régressions,
    antérieur au lot 1, voir le §7) : garde-t-on le coût figé à la vente sous
    les noms des champs d'Odoo, ou renomme-t-on les champs AITE (migration
    chez le client pilote, tableaux de bord AITE à reprendre) pour rendre à
    Odoo ses marges au coût réel ?
28. **Société créée ensuite ou succursale** (§7) : Odoo 18 ne lui crée pas
    d'entrepôt, donc pas de caisse « Restaurant ». Crée-t-on d'office son
    entrepôt (et donc sa caisse), ou AITE crée-t-il l'entrepôt et la caisse
    à la main pour chaque nouvelle société ?
