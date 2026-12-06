---
name: contenus-verandah
description: Rédige et produit les visuels réseaux sociaux de La Vérandah (cave · lounge · restaurant à Makepe, Douala) — vœux du mois, annonces, ambiance après le travail et week-end, mise en avant de la cave, photo pleine page avec programme, pensées du promoteur avec sa photo ronde — au format carré, portrait ou story, avec la légende et les hashtags. À utiliser dès qu'il est question d'une publication, d'une affiche, d'un flyer, d'un statut WhatsApp ou d'un post Facebook ou Instagram pour La Vérandah ou La Verandah : « fais un post pour la Verandah », « bon mois de décembre pour la Verandah », « mets nos whiskies en avant », « une affiche pour vendredi soir ».
---

# Contenus de La Vérandah

Le studio est dans `studio-contenus/` (lire la section « La Vérandah » de son
`README.md`). Tout visuel passe par son moteur (`src/rendu-verandah.js`).

## Produire une publication

1. Choisir le modèle : `vd-annonce` (vœux, annonce), `vd-ambiance` (invitation,
   ambiance), `vd-carte` (sélection de la cave), `vd-photo` (photo pleine page et
   programme), `vd-sombre` (pensée du promoteur sur fond sombre avec sa photo ronde :
   `boubou`, `blazer` ou `tunique`). Champs et longueurs : voir les libellés du studio (`champs` de
   chaque modèle dans `src/rendu-verandah.js`).
2. Ajouter l'entrée à `studio-contenus/contenus/verandah.json` (`id` du type
   `VD-JJ-MM-jour`, `alcool: false` pour un visuel qui ne parle pas d'alcool).
3. Générer : `cd studio-contenus && node generer.js studio --marque verandah && node generer.js visuels --marque verandah --id <id> --format tous`.
4. Regarder l'image dans `sortie/verandah/` avant de la présenter, puis livrer
   l'image et la légende prête à coller.

## Règles

- Faits connus uniquement : nom, cave · lounge · restaurant, adresse (Makepe, en face
  de l'église Sainte Monique), appels et WhatsApp 656 80 10 98, produits vus sur les
  affiches (Guinness, Heineken, Jack Daniel's, Johnnie Walker Red Label, Chivas
  Regal 12 ans, Moët & Chandon, Ruinart, vins rouges, blancs et rosés). Horaires,
  prix, plats, soirées, terrasse, livraison : seulement si le gérant les donne.
- Pas de chicha dans les publications, pas d'incitation à boire, pas d'alcool au
  volant, pas de mineurs. Mention santé sur tout visuel et toute légende qui parlent
  d'alcool : « L'abus d'alcool est dangereux pour la santé. À consommer avec modération. »
- Ton chaleureux et convivial, français naturel de Douala, sans superlatif mensonger.
  Ce n'est pas AITE Consulting : pas de mention d'AITE ni de son DG.
- Hashtags : #LaVerandah, #Douala, #Makepe…, en CamelCase sans accents.
- Citation célèbre : modèle `vd-sombre` avec le champ `auteur` (« — Jean de La Fontaine »),
  seulement si l'attribution est confirmée par une source fiable ; jamais prêtée au promoteur.

## Préférence du DG

Proposer **toujours 3 publications au choix**, de préférence des **conseils pratiques sur le
métier** (service et conservation des vins et champagnes, accords, consommation responsable,
accueil) : modèle `vd-sombre`, étiquette « Le conseil de la cave », une phrase claire ; mention
santé sur tout conseil qui parle d'alcool.

Ton : **français camerounais**, chaleureux et direct (« la famille », « on est ensemble », « ça va gâter »,
« mola », « les gars »…), sans caricature ; pour AITE, visuels sobres et légendes au ton local.

Week-end (validé par le DG le 7 nov. 2026) : **une phrase, pas une liste**, tutoiement, un emoji au plus,
une question en fin de légende. AITE : modèle `affiche`, esprit repos et ressourcement. La Vérandah :
modèle `vd-ambiance` (vendredi, samedi : invitation, « tu viens avec qui ? ») et `vd-sombre` le dimanche ;
de vraies photos du lieu dès que le DG en fournit. Les conseils numérotés restent pour la semaine.

## Le dimanche (retours du DG, 14-15 novembre 2026)

Refusés : « la marmite se repose, viens manger » (pas original), puis la Journée du souvenir des victimes de la route (deuil sur la page d'un lieu qui sert de l'alcool), la causerie après la réunion, le match des Lions du lundi (pas bons). Ce qui marche le dimanche :
- se poser, être ensemble, remercier les clients ; jamais de deuil, d'accident ni de journée commémorative ; un événement du lundi va dans le post du lundi ;
- court et direct, dans le ton de la phrase du DG (« C'est lundi, mola ! … on se retrouve le soir à La Vérandah »), une raison concrète de venir aujourd'hui, rien d'inventé ;
- exemples retenus : « Après la messe, pas besoin d'aller loin : on traverse. » (La Vérandah est en face de l'église Sainte Monique) ; « « On se voit », tu lui dis depuis des mois. C'est aujourd'hui. » ;
- pas le même thème qu'AITE le même jour.
- Consigne du DG (15 novembre) : partir de l'actualité qui fait parler les clients, avec ses mots : « Après le 2-0, on se capte à La Vérandah, au calme. » (victoire des Lions 2-0 sur la Namibie à Japoma) ; « se capter » = se retrouver. Le dimanche reste « au calme ». Refusés le 15 : « après la messe, on traverse » (l'église comme argument de vente), « on se voit, c'est aujourd'hui », « à deux ou à dix ».
- Week-end du 21-22 novembre : refusés comme trop sages (« on fête ça », « le groupe parle depuis lundi », « on se capte au calme ») ; le DG veut **plus festif et un ton plus camerounais** (« C'est comment, mola ? », « ça va chauffer ce soir », « ça sort ce soir, on va bien se mettre », « lundi peut attendre »).
- Week-end du 28-29 novembre : refusés « novembre nous quitte, ça va gâter », « Décembre arrive, on se chauffe », « la paie a tombé » (sujet sensible), « c'est toi qui vas lancer l'ambiance », « hier soir, ça a chauffé » (soirée inventée), et les sketchs « je suis en route », « ton gars sûr », « il a dit « je reste à la maison » ». Une recherche sur les publications qui font réagir est résumée dans les règles : une raison concrète de venir, l'humour sur la vie du client, une question d'avis en légende (pas de « tague / like / partage »).
- Vendredi : le style « on ne dure pas au boulot » est validé ; le varier sans le recopier.

- Dimanche 6 décembre : première série refusée sans raison (Tottenham–Arsenal, « tournée des tantes », « chemise de lundi repassée », « la vaisselle attendra »). Hypothèse : petits détails domestiques et « on se capte » répété. Préférer l’esprit des fêtes, le lieu, les gens, et varier les expressions.

- Dimanche 6 décembre : deuxième série aussi refusée sans raison (bouteille « appelle tes gens », cousin qui rentre, « famille à table, amis au lounge », « sous la même véranda », « te faire plaisir »). Troisième série : invitations directes nommant La Vérandah, comme les textes validés.
