# Ce qui change par rapport à saas-motion-docs

`saas-motion-docs` documente un SaaS Next.js : fiches MDX compilées au build,
vidéos intégrées dans la doc, icône « ? » dans l'application. PGest est un
module Odoo documenté par des guides PDF produits par un générateur Python.
Voici ce qui a été gardé, adapté ou laissé de côté.

| Phase du skill d'origine | Dans PGest | Pourquoi |
|---|---|---|
| 0. Système de doc MDX | **Remplacé** par les guides PDF existants (`docs/dsi/guides/`, générés par `docs/generateur/guides.py`) | Odoo n'a pas de doc MDX ; les guides PDF sont le livrable reconnu par la banque |
| 0. Fichiers de traduction comme source des libellés | **Remplacé** par les vues XML, les assistants, les modèles et `fonctions_par_profil.json` | Les libellés d'Odoo vivent dans les vues (`string=`) et les modèles ; `i18n/*.po` ne couvre que l'anglais |
| 1. Design system depuis `globals.css` | Depuis `bgfi_tokens.scss`, `bgfi_primary_variables.scss`, `bgfi_portal.scss` | Même principe |
| 2. Analyse : routes, écrans | Profils et guides : une vidéo **par profil**, pas par écran | La banque forme par poste, pas par écran |
| 3. Fiches MDX d'abord | **Sans objet** : les guides PDF existent déjà | On ne réécrit pas un livrable validé |
| 4. Un projet HyperFrames écrit à la main par vidéo | Un **générateur** (`docs/videos/moteur.py`) : scénario Python → composition | Quatorze vidéos de même structure : un moteur commun garantit la cohérence et rend les corrections globales |
| 4. Captures interdites | Gardé | Les captures de recette servent de modèle visuel seulement |
| 5. Traductions | Français seul pour l'instant | La série est destinée au personnel et aux clients francophones ; l'anglais reste possible (même moteur) |
| 5. Compression `compress-all.sh` | Intégrée à `produire.py --rendu` | Un seul outil |
| 6. Vidéos dans `public/videos/`, icône « ? » | `docs/dsi/guides/videos/` + page `index.html` ; l'icône « ? » est une évolution du module à décider | Modifier le module dépasse la production de vidéos |
| 7. Voix off posée après le rendu (`narrate.py`) | Voix **dans la composition** : chaque phrase est une piste `<audio>` calée sur sa scène, et la scène s'allonge pour la contenir | Durées pilotées par la voix dès la construction : plus de mixage après coup |

## Ce que l'environnement a imposé

- **CDN bloqué** (cdn.jsdelivr.net refusé par la politique réseau) : GSAP est
  installé depuis npm et servi en local.
- **huggingface.co bloqué** : la retranscription Whisper n'est pas possible
  ici ; le contrôle de prononciation passe par le phonétiseur de Kokoro
  (`ecouter.py`, hors ligne).
- **Chrome headless shell** téléchargé par `npx hyperframes browser ensure`.

## Ce qui a coûté des itérations

Voir `composition.md` : visibilité qui traverse les calques, éléments qui
apparaissent un instant avant leur entrée, dérogations du contrôle de mise en
page, bande de boutons trop large.
