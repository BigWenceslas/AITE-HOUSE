# Appliquer la méthode à un autre outil

Le moteur de référence est livré avec ce skill (`assets/moteur/`, avec le mode
présentateur). Il a été écrit pour PGest : la chaîne de production se garde,
la charte, les écrans, les données et les scénarios se refont. Compter une
vidéo pilote validée avant d'écrire la série.

## 1. Installer le moteur dans le dépôt de l'outil

Copier `assets/moteur/` dans `docs/videos/` du dépôt (ou un dossier
équivalent), avec un dossier de travail hors du dépôt pour les sorties
(`../<outil>-videos`). Les vidéos compressées seules entrent dans le dépôt.

## 2. Les points d'adaptation, fichier par fichier

| Fichier | Ce qui est propre à PGest | Quoi faire |
|---|---|---|
| `produire.py` | `ORDRE` (les profils), `GUIDES` (le guide PDF de chaque profil), `SORTIE_DEPOT` (`docs/dsi/guides/videos`), les chemins des polices (`addons/pgest_transfer/static/src/fonts`) et des logos (`docs/generateur/logos/logo_bgfi.png`, `logo_aite.png`) dans `ecrire_projet`, le nom `PGest` dans `meta.json`, la page de la série (`PAGE` : titre, bandeau, pied) | remplacer par les profils, guides, chemins et textes de l'outil |
| `moteur.py` | la signature (`'PGest'`, « Transferts internationaux & domiciliations », logo `bgfi.png`), le pied de l'ouverture, la scène de connexion (matricule, annuaire Active Directory, code à six chiffres, Espace Client), les nœuds du circuit (`NOEUDS`) et ses deux zones (Agence, Direction centrale), la scène de fin (logos, « PGest », signature « BGFI Bank Cameroun · Transformation digitale · AITE Consulting »), le titre de la page | reprendre les textes et le circuit de l'outil ; une connexion différente (SSO, sans double facteur) se réécrit dans `scene_connexion` |
| `shared/pgest.css` | les jetons de couleur BGFI, les composants Odoo et portail | refaire les jetons depuis la charte de l'outil ; garder les règles de mise en page (scènes, légende, curseur, médaillon) |
| `ecrans.py` | la fenêtre Odoo (barre, menus, liste, fiche, assistant, onglets, documents, tableau de bord) et le portail client | composer les écrans de l'outil sur le même modèle : une fonction par composant, des identifiants stables pour les gestes |
| `demo.py` | les personnes fictives, la demande `TRF0000128`, les montants | une seule source de données fictives pour toute la série |
| `scenarios/` | `crc.py`, `client.py` (modèles) | un fichier par profil |
| `essai_voix.py` | le texte d'essai (mots délicats de PGest) | les sigles et mots difficiles de l'outil |
| `ecouter.py` | le lexique de prononciation (Kokoro) | les sigles de l'outil |
| `sons.py`, `presentateur.py`, `shared/pgest-motion.js` | rien | garder |

## 3. Où trouver les libellés exacts

| Technologie | Libellés, titres, états | Qui voit quoi |
|---|---|---|
| Odoo | vues XML (`string=`), assistants, modèles (`string=`, sélections) | groupes, `ir.model.access`, règles, attributs `invisible=` / `groups=` |
| React, Vue, Next.js | fichiers de traduction (`i18n`, `locales/*.json`), composants | garde des routes, rôles côté serveur |
| Django | gabarits, formulaires, `verbose_name`, `gettext` | permissions, groupes |
| Laravel, Symfony | fichiers de langue, gabarits Blade/Twig | politiques, rôles |

Toujours croiser avec le guide utilisateur de l'outil (ou ses captures de
recette) ; un écart entre le guide et le code se signale, il ne se tranche
pas dans la vidéo.

## 4. L'ordre de travail

1. **La charte** : jetons de couleur, police, logos, ton (DESIGN.md).
2. **Les écrans** : composer les écrans du premier profil depuis les captures,
   à l'échelle ×1,5 ; vérifier le contraste avec `hyperframes check`.
3. **Les données fictives** (`demo.py`) : une demande qui traverse le circuit.
4. **Une vidéo pilote** : un profil, voix Kokoro, planche relue, validation par
   l'utilisateur.
5. **La voix définitive** : essai ElevenLabs ou prise d'un présentateur.
6. **La série** : un scénario par profil, toutes les voix, puis les rendus.

## 5. Points d'attention

- Les données de recette contiennent souvent des personnes réelles : jamais à
  l'écran.
- Les sigles de l'outil se testent à l'oreille avant la série (texte d'essai).
- Le circuit (les nœuds) doit refléter le vrai flux de l'outil ; pour un outil
  sans circuit, remplacer la scène par une carte des modules, ou la retirer de
  `construire()`.
- La page de la série et l'aide contextuelle dépendent de la documentation de
  l'outil : à décider avec l'utilisateur.
