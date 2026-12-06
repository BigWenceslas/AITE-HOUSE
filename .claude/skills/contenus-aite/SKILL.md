---
name: contenus-aite
description: Rédige et produit les visuels réseaux sociaux d'AITE Consulting signés par le Directeur Général avec sa photo — citations, affiches de motivation, conseils pratiques numérotés, pensées sur fond sombre avec photo ronde, annonces de recrutement — au format carré, portrait ou story, avec la légende du post et les hashtags. À utiliser dès qu'il est question d'un post LinkedIn, Facebook ou Instagram d'AITE, d'une citation ou pensée du DG, d'une phrase de motivation, d'un conseil pratique à publier, d'une offre d'emploi ou d'un flyer de recrutement, du calendrier éditorial ou du studio de contenus : « fais une citation sur la délégation », « un conseil sur les sauvegardes », « prépare les posts de la semaine », « refais le visuel du mercredi en story ».
---

# Contenus réseaux sociaux AITE

Le studio est dans `studio-contenus/` (lire son `README.md`). Tout visuel passe par
son moteur : ne pas dessiner de visuel à la main ni avec un autre outil.

**Avant d'écrire, lire `references/ligne-editoriale.md`** : la ligne tirée de la stratégie
commerciale et marketing du DG. Elle prime sur les règles plus anciennes ci-dessous. En bref :
écrire pour le décideur qui signe (coûts, délais, risques, comparatifs, preuves), enseigner
quelque chose à chaque publication, citer uniquement les références et chiffres de la plaquette,
et finir chaque légende par l'appel à l'action unique (Diagnostic Digital 360°, WhatsApp).
Le DG a rejeté les publications « juste motivation » et les conseils génériques sans lien avec
une décision d'achat.

## Produire une publication

1. Rédiger selon les règles ci-dessous, en choisissant le modèle :
   - `affiche` : une phrase de motivation, 18 à 75 caractères ;
   - `conseil` : `titre` de 20 à 58 caractères, 3 ou 4 `points` de 25 à 90 caractères
     commençant par un impératif (vouvoiement), `numero` = suivant du calendrier ;
   - `citation` : une pensée du DG, 70 à 190 caractères ;
   - `sombre` : même usage qu'une citation (une pensée, 40 à 190 caractères), en version
     sobre sur fond sombre, photo du DG en médaillon rond ;
   - `recrutement` : offre d'emploi. `titre` = intitulé du poste (relief sur 1 ou 2 mots),
     `texte` = 2 ou 3 étiquettes séparées par « · » (lieu, secteur), `etiquette` = pastille
     (« Nous recrutons »), `points` = rubriques `# Vos missions`, `# Votre profil`, puis
     `# Pour postuler` (affichée en encadré : e-mail en relief, objet du mail). 4 points
     au plus par rubrique, 60 caractères au plus chacun ; le détail va dans la légende.
     Ne rien promettre (contrat, salaire, avantages, dates) que la direction n'a pas
     confirmé : lister ces points à faire valider en livrant le visuel.
   Mettre en relief 1 à 4 mots avec des astérisques simples, une seule fois par texte.
2. Ajouter l'entrée à `studio-contenus/contenus/publications.json` (même structure
   que les autres, `id` du type `S11-lundi`, photo différente de la publication
   précédente : `boubou`, `blazer` ou `tunique`).
3. Générer : `cd studio-contenus && node generer.js studio && node generer.js visuels --id <id>`
   (`--format tous` pour le portrait et la story).
4. Regarder l'image produite dans `sortie/` avant de la présenter : texte lisible,
   rien de coupé, relief au bon endroit. Corriger le texte plutôt que le moteur.
5. Livrer l'image et la légende prête à coller, hashtags compris.

## Règles d'écriture

- Voix du DG : dirigeant pragmatique, exigeant et bienveillant, qui parle de terrain
  (PME, hôtels, administrations, équipes). Français impeccable, accents sur les
  majuscules, phrases courtes, verbes d'action.
- Citations **originales** : vérifier qu'aucune citation célèbre, aucun proverbe connu
  ni aucune formule d'un autre auteur n'est attribué au DG. Une citation célèbre peut être
  publiée (modèle `sombre`, champ `auteur` : « — Sénèque, Lettres à Lucilius ») si son
  attribution est confirmée par une source fiable (œuvre précise, Wikiquote hors
  « attribuées », Quote Investigator) ; écarter les citations apocryphes.
- Aucun chiffre, statistique ou nom de client inventé : seuls les références et chiffres
  de la plaquette (liste dans `references/ligne-editoriale.md`) sont publiables. Pas de
  superlatifs, pas de jargon (« synergie », « disruptif », « booster »), pas de clichés de
  développement personnel, jamais « nous sommes leaders ». Conseils exacts et prudents.
- Légende : 450 à 900 caractères en 3 paragraphes (ce que le décideur apprend, le concret
  et la preuve, l'appel à l'action Diagnostic Digital 360° par WhatsApp), au plus un emoji.
  4 à 6 hashtags en CamelCase sans accents, dont `#AITEConsulting` et un mot-clé local
  (`#Douala`, `#Cameroun`).
- Devise maison, citable telle quelle : « On ne vend pas de la technologie, on vend la
  fin d'un problème de gestion. »

Signature par défaut : Cyrille Donald ABOLO, Directeur Général, AITE Consulting
(champ `signature` de `publications.json`).

## Préférence du DG

Proposer **toujours 3 publications au choix** pour AITE (et 3 pour La Vérandah quand les deux
marques sont demandées), de préférence des **conseils pratiques sur les domaines d'activité**
(ERP, stock, paie, réseaux, sécurité, Microsoft 365, dématérialisation…). Le DG a jugé trop
littéraires les citations anciennes (Boileau, La Fontaine).

Ton : **français camerounais**, chaleureux et direct (« la famille », « on est ensemble », « ça va gâter »,
« mola », « les gars »…), sans caricature ; pour AITE, visuels sobres et légendes au ton local.

Week-end (validé par le DG le 7 nov. 2026) : **une phrase, pas une liste**, tutoiement, un emoji au plus,
une question en fin de légende. AITE : modèle `affiche`, esprit repos et ressourcement. La Vérandah :
modèle `vd-ambiance` (vendredi, samedi : invitation, « tu viens avec qui ? ») et `vd-sombre` le dimanche ;
de vraies photos du lieu dès que le DG en fournit. Les conseils numérotés restent pour la semaine.

## Vidéos « Astuce IA »

Série de vidéos verticales (1080 × 1920, 40 à 50 s, voix off française, sous-titres incrustés) sur des astuces concrètes d’IA au bureau, tous outils confondus (ChatGPT, Gemini, Copilot, Claude, Le Chat de Mistral). Outil et méthode : `studio-contenus/videos-astuce-ia/README.md`. Chaque fonction montrée vient de la page d’aide officielle de l’éditeur, vérifiée le jour même ; prononciation contrôlée par retranscription.

## Le dimanche (retours du DG, 14-15 novembre 2026)

Refusés : « saluer tes voisins » (pas original), puis un dimanche sur la Journée du souvenir des victimes de la route, un conseil « photographie le cahier de la réunion », un tutoriel WhatsApp (pas bons). Ce qui marche le dimanche :
- une seule idée parmi trois : couper, remercier, préparer la semaine calmement ; aucun conseil technique ni tâche à faire, aucun mot de travail (client, dossier), aucune promotion : les conseils restent en semaine ;
- une phrase de 15 mots au plus, un seul passage en relief ; légende de 2 ou 3 phrases courtes, sans chiffre, date ni fait encyclopédique, et une question simple ;
- aucun thème triste ou commémoratif, aucun sujet choisi seulement parce qu'il est au calendrier ;
- l'originalité vient du vécu de Douala (la ville qui baisse le volume, la mama des beignets-haricots, l'uniforme repassé du dimanche soir), jamais d'un fait personnel du DG inventé ;
- pas le même thème que La Vérandah le même jour.

- Consigne du DG (15 novembre) : le dimanche d'AITE, c'est **le repos et profiter en famille**, ou une **citation** vérifiée (moderne, pas littéraire : ex. Anne Lamott, TED 2017, « Presque tout se remet à fonctionner si on le débranche quelques minutes… vous y compris. »). Retenus : « ton seul programme, c'est de rire avec ceux que tu aimes », « une sieste après le ndolé du dimanche ».
- Week-end du 21-22 novembre : le DG a refusé les scènes de famille douces (appelle ta mère, le match de l'enfant, le ludo) et demandé **de la motivation** (bilan de la semaine, recharger pour attaquer lundi) **et une citation vérifiée** (retenue : Thomas Sankara, « Il faut oser inventer l'avenir. », entretien de 1985).
- Jeudi 26 novembre : le DG a d'abord demandé le modèle rond (pensée), puis « d'autres publications avec l'ancien format » : en semaine, le **conseil en 4 points** reste le format de référence d'AITE ; le modèle rond sert de variante.
- Week-end du 28-29 novembre : trois séries refusées. Citations trop connues (Mandela « la colline », Ngannou « les rêves »), clichés (semer/récolter, taximan qui fait le plein), calendrier seul (« décembre appartient à ceux qui finissent fort »), comparaison qui rabaisse (« les autres ont lâché mardi »), galères (« le pays est dur », « le réseau a lâché », « charge-toi aussi »). Une 4ᵉ série de 5 propositions au choix a été envoyée (« Regarde d'où tu es parti lundi », Embiid « Improbable ne veut pas dire impossible », « même le patron éteint l'ordinateur », le marché à l'aube, « tu continues sur ta lancée »). Quand le DG refuse sans dire pourquoi, proposer un choix plus large (4 ou 5) plutôt qu'une nouvelle série de 3.
- Jeudi 3 décembre : série refusée (licences 2027, Atlantic Cocoa SharePoint, Microsoft 365 pendant les congés) ; remplacée par 5 conseils au choix. Toujours vérifier qu'une offre ne décrit que ce que dit la ligne éditoriale (Diagnostic 360° : 90 minutes, gratuit).

- Dimanche 6 décembre : première série refusée sans raison (Boseman « savoure tes victoires », « tu as tenu… lundi tu accélères », « parole tenue… lundi », « la meilleure préparation pour lundi, c’est ton lit »). Hypothèse : trop centré sur « lundi ». Varier les angles du dimanche (famille, fierté, confiance, ambition).

- Dimanche 6 décembre : deuxième série aussi refusée sans raison (famille « elle dîne avec toi », « ils copient ton courage », « le tambour… assume ta place », « voir grand… », Kipchoge). Troisième série : phrases courtes et énergiques, proches des textes validés.
