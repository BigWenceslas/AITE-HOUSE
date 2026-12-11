# Paie UCAC-ICAM — charte des guides vidéo

Deux sources : les couleurs du logo UCAC-ICAM (logo de la société sur
l'instance) pour les scènes, et l'interface d'Odoo 18 relevée sur l'instance
(09/12/2026) pour les écrans rejoués. Les captures des guides
(`docs/guides/captures`) servent de modèle visuel. Les valeurs complètes sont
dans `shared/paie.css`.

## Le ton

Un outil de gestion, calme et sûr de lui. Le vert UCAC porte les scènes, le
rouge UCAC ne sert qu'à désigner : le poste dont parle la vidéo, l'étape en
cours, le geste à faire. L'interface est rejouée telle qu'elle est.

## Palette

| Rôle | Valeur | Source |
|---|---|---|
| Fond des scènes | `#04261D` → `#063A2C` | vert UCAC `#008060` assombri |
| Vert (cartes, cercles) | `#0A4D3A`, `#008060` | logo UCAC |
| Rouge (désigner) | `#C02028`, clair `#F6B9BC` | logo UCAC |
| Brun (diagonale, filet) | `#8A4B2A` | brun UCAC `#682808` éclairci |
| Barre du haut d'Odoo | `#FFFFFF`, textes `#1F2937` | instance |
| Boutons principaux | `#714B67`, texte blanc | instance |
| Boutons secondaires | `#E7E9ED`, texte `#374151` | instance |
| Liens, fil d'Ariane | `#017E84` | instance |
| Textes de l'interface | `#111827`, `#374151`, `#4B5563` | instance |
| Filets, fond | `#D8DADD`, `#F9FAFB` | instance |

Toutes les teintes de texte passent le contraste WCAG AA vérifié par
`hyperframes check`.

## Typographie

Inter seule (`shared/fonts`, licence OFL), celle que rend Odoo 18. Les
montants en chiffres tabulaires ; le bulletin imprimé en Liberation Sans,
comme le PDF.

## Échelle

L'interface est rejouée à environ ×1,5 de sa taille d'écran : corps 14 → 21 px,
titres de scène 56 px, ouverture 92 px. Assez grand pour se lire sur un
téléphone.

## Règles dures

- Pas de capture d'écran, pas d'émoji : les icônes sont redessinées en SVG.
- Un changement d'état est un changement d'en-tête (boutons et barre d'état
  de la fiche), jamais un fondu de couleur.
- Une seule action désignée à la fois : un clic, ou un anneau rouge.
- Les boutons d'un en-tête suivent les conditions d'affichage des vues et les
  droits du profil filmé (le gestionnaire de paie n'a pas « Payer »).

## Données de démonstration

Une seule source, `demo.py` : les fiches fictives de la base de test
(EXEMPLE Jean au Cameroun, EXEMPLE Marie au Congo), avec les montants que la
base calcule. Aucun vrai salarié n'apparaît : ni nom, ni matricule, ni numéro
de sécurité sociale, ni date d'embauche. Le compte de connexion montré est
fictif (`exemple.paie`).

**Mention** : « Salaires et profils fictifs » reste affichée en haut à droite
de la première à la dernière image de chaque vidéo.

## Logos

`logos/ucac.png` (logo de la société, recadré) et `logos/aite.png` (AITE
Consulting, rédacteur), posés sur une carte blanche. Jamais redessinés.

## Ouverture

La signature, 2,5 s, la même pour toute la série : le filet rouge du haut se
trace, le logo UCAC-ICAM se pose au centre sur un trait rouge qu'un reflet
parcourt, « Paie » monte lettre par lettre, « UCAC-ICAM · Cameroun et
Congo » en rouge clair. Puis le titre du rôle entre, avec la voix.

## Son

La voix off d'abord (Kokoro, `ff_siwis`). Deux bruitages seulement,
synthétisés par `sons.py` : à l'ouverture, un souffle puis deux notes de
carillon quand le logo se pose ; à chaque clic du curseur, un clic qui
s'entend à peine. Pas de musique.

## Fin de vidéo

Logo UCAC-ICAM, logo AITE sous-titré « Rédaction », « Paie UCAC-ICAM », le
titre du guide, et « UCAC-ICAM · Paie sur Odoo 18 · Rédaction : AITE
Consulting ».
