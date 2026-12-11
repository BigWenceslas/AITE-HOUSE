# Inspiration

Où regarder avant d'écrire une nouvelle ouverture, un nouveau type de scène,
une transition, ou la série d'un nouvel outil — et comment s'en servir sans
sortir de la méthode. Liens vérifiés en octobre 2026.

## Comment s'en servir

1. **Regarder trois à cinq références du même registre** (banque, fintech,
   logiciel métier, back-office) plutôt que les plus spectaculaires.
2. **Noter ce qu'on retient**, en mots : le rythme (combien de temps dure un
   plan), la façon de désigner le geste (anneau, zoom, curseur), les
   transitions, la typographie qui bouge, l'ouverture et la fin, la place du
   son.
3. **Le traduire dans le vocabulaire du moteur** : les gestes existants
   (`entree`, `anneau`, `compter`, `defiler`, `vue`, `ouvrir`…), la feuille de
   style de la charte, `sons.py`. Un effet nouveau devient un geste nouveau
   (`references/composition.md`), déterministe : pas d'horloge, pas de hasard.
4. **Ne rien copier** : ni l'interface ni le logo d'un autre produit, ni ses
   images, ni sa musique. Une animation téléchargée (LottieFiles, Rive) ne
   s'utilise que selon sa licence ; une vidéo vue sur What Ships reste à son
   auteur.
5. **Garder la charte** : un outil calme et sûr de lui, l'or pour désigner,
   pas d'effet pour l'effet. Une idée qui ne passe pas la planche contact ou
   le contraste ne passe pas.
6. **Réseau** : dans un environnement cloud, Claude ne lit un site que s'il
   est autorisé dans les réglages réseau. En octobre 2026, `prompt-motion.com`
   (sans « www ») et `whatships.com` le sont ; les autres sites de cette
   liste se consultent soi-même, ou se font autoriser. Un site refusé se
   signale à l'utilisateur, avec l'adresse exacte à autoriser ; on ne le
   contourne pas.

## Vidéos de lancement et de démonstration

| Site | Ce qu'on y trouve | À regarder pour |
|---|---|---|
| [Prompt Motion](https://prompt-motion.com/) | des vidéos motion faites avec Claude, chacune avec le prompt ou le skill qui l'a produite ; filtres Prompt, Skill, Popular | des animations transposables telles quelles (même famille d'outils : Claude, HTML, GSAP) et la façon d'écrire une consigne ou un skill de motion |
| [What Ships](https://whatships.com/) | plus de 2 000 vidéos de lancement, démos et parcours de startups publiés sur X, classés (IA, outils développeurs, design, motion, productivité…), avec durée et lien vers le post d'origine | le rythme d'un lancement (de 12 s à 1 min 30), les ouvertures, le cadrage d'une interface, la tendance du moment |
| [What Ships — Outils](https://whatships.com/tools/) | éditeurs, outils de motion et de maquettes (Ultramock, ui.camera…), outils d'IA, dont des agents de motion (launchvideo.dev, Motion) | des idées de mise en scène d'interface ; ces outils ne remplacent pas le moteur |
| [What Ships — Studios](https://whatships.com/studios/) | des studios et designers spécialisés dans les films de lancement | des portfolios cohérents d'un film à l'autre |
| [Page Flows](https://pageflows.com/) | des enregistrements vidéo de parcours réels dans des applications (inscription, paiement, réglages) ; payant | l'enchaînement réel d'un parcours, à rejouer en étapes |

## Écrans et parcours d'applications

Pour composer les écrans rejoués d'un nouvel outil (`ecrans.py`), à côté des
captures de recette de l'outil lui-même :

| Site | Ce qu'on y trouve |
|---|---|
| [Mobbin](https://mobbin.com/) | captures et parcours d'applications web et mobiles publiées ; gratuit limité |
| [Refero](https://refero.design/) | références d'interfaces web (tableaux de bord, réglages, tarifs) avec leur style détaillé (couleurs, espacements, composants) ; gratuit limité |

## Animation et motion design

| Site | Ce qu'on y trouve | Licence |
|---|---|---|
| [GSAP Showcase](https://gsap.com/showcase/) | des sites animés avec GSAP, le moteur d'animation de nos vidéos ; le code des exemples est dans les collections CodePen de GreenSock | code des sites non fourni |
| [Codrops](https://tympanus.net/codrops/demos/) | plus de 500 démos d'interfaces animées (survols, transitions, SVG) | MIT |
| [Awwwards](https://www.awwwards.com/) | des sites primés, filtrables par technologie (dont GSAP) | à regarder seulement |
| [Dribbble](https://dribbble.com/) et [Behance](https://www.behance.net/) | des plans courts d'animation d'interface et de motion graphics (chercher « UI animation », « product video ») | à regarder seulement |
| [LottieFiles](https://lottiefiles.com/) et [Rive](https://rive.app/community/) | des animations vectorielles (icônes, illustrations) | selon chaque fichier |

## Principes du mouvement

| Source | Ce qu'on y prend |
|---|---|
| [Material Design 3 — Motion](https://m3.material.io/styles/motion) | des durées (autour de 200 à 300 ms dans une interface, rarement plus de 400 ms) et des courbes d'accélération |
| [Apple — Human Interface Guidelines, Motion](https://developer.apple.com/design/human-interface-guidelines/motion) | le mouvement sert à orienter, confirmer, montrer ce qui change — jamais pour lui-même |

Une vidéo se regarde, elle ne se manipule pas : nos gestes durent un peu plus
que dans une interface (0,4 à 0,7 s), et chaque étape laisse le temps de lire
sa légende.

## HyperFrames, l'outil de rendu

| Ressource | Ce qu'on y trouve |
|---|---|
| [Catalogue HyperFrames](https://hyperframes.heygen.com/catalog) | plus de 50 blocs et composants (transitions, graphiques animés, effets) ; `npx hyperframes catalog`, puis `npx hyperframes add <bloc>` |
| [Guide d'écriture des consignes](https://hyperframes.heygen.com/guides/prompting) | comment décrire une vidéo à un agent |
| Les skills livrés avec le paquet | `~/.npm/_npx/*/node_modules/hyperframes/dist/skills/` : règles de composition, parcours types (dont « talking-head-recut », montage d'un présentateur) |
