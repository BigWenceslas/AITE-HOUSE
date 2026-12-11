# Odoo 18 et le SIRH : ce qu'apportent les séries CSI SARL et UCAC-ICAM

Le moteur PGest (`assets/moteur/`) a été adapté deux fois au **SIRH d'AITE**
(modules `l10n_cm_payroll`, `l10n_cg_hr_payroll`, `hr_loan_advance` sur
Odoo 18). Les deux adaptations sont versionnées dans ce skill :

| Dossier | Origine | Ce qu'elle a de plus |
|---|---|---|
| `assets/odoo18/` | SIRH CSI SARL (dépôt `cis-sarl-sirh`, branche `claude/hopeful-gates-2wv5a9`, `docs/videos/`), 9 vidéos par fonctionnalité | la bibliothèque Odoo 18 la plus complète : kanban, tableau de bord, kiosque, menu déroulant, assistant, aperçu PDF, bulletin A4, page paysage, messagerie du salarié, fichier téléchargé, fil d'Ariane ; gestes `cocher_ligne` et `surligner` ; `BRIEF.md` et `ECARTS.md` ; slug ou nom de scénario au choix |
| `assets/odoo18/variante-ucac/` | Paie UCAC-ICAM (dépôt `aite-ucac-cm-cng`, `docs/videos/`), 12 vidéos par guide | barre du haut à plusieurs applications (`apps`), choix de la société (multi-pays CM et CG), onglets, barre d'états, bouton intelligent, tableau de calcul, icônes d'une fiche modifiée, confirmation, bulletin PDF ; gestes `deplier` et `entete` ; police Inter embarquée |
| `assets/reel/` | SIRH CSI SARL (même branche, `docs/videos/reel/`), 12 vidéos **filmées** sur la base de test | voir `tournage-reel.md` |

**Point de départ d'une nouvelle série Odoo 18 : `assets/odoo18/`**, en
reprenant au besoin un composant de `variante-ucac/ecrans.py` (la classe CSS
correspondante est dans `variante-ucac/paie.css` ; la recopier dans
`shared/sirh.css` en même temps que la fonction). Les chemins par défaut de
`produire.py` (`livrables/videos`, `../csi-videos`) sont ceux du dépôt CSI :
les changer dès la copie (`--dossier`, `SORTIE_DEPOT`, `ORDRE`, `GUIDES`).

## Les deux découpages

| | CSI SARL : une vidéo par fonctionnalité | UCAC-ICAM : une vidéo par guide |
|---|---|---|
| Ouverture | carte du client, trait orange, « SIRH » | logo du client sur le trait rouge, « Paie » |
| Scène 2 | la fonctionnalité : à quoi elle sert, qui, avant, ce qui en sort | le poste : mission, périmètre, ce qui arrive, ce qui repart |
| Scène 3 | carte des huit modules, la fonctionnalité en orange | circuit de la paie, du paramétrage au paiement |
| Connexion | e-mail, mot de passe (Odoo Online) | e-mail, mot de passe, choix de la société |
| À retenir | la règle et, si elle est provisoire, son choix CP-nn à valider | la règle du poste |
| Fin | renvoi au guide de formation | renvoi au guide PDF |

Pour la chaîne YouTube, le SIRH se présente **sans client** : données d'une
société fictive, aucun logo CSI ni UCAC, aucune règle « à confirmer » d'un
client (voir `series-produits.md`).

## Les règles apprises sur ces deux séries

1. **Chaque libellé a une source.** `BRIEF.md` donne, vidéo par vidéo, le
   fichier et la ligne du dépôt (ou la section du guide) d'où vient chaque
   libellé. Un libellé standard d'Odoo que le dépôt n'atteste pas va dans
   `ECARTS.md` (écran, libellé montré, ce qu'il faut vérifier) avant le
   rendu ; une capture de la base suffit ensuite à le lever.
2. **Deux sources du dépôt qui se contredisent** (« Action » contre
   « Actions », chemin de menu) : prendre la plus récente côté client, la
   noter dans `ECARTS.md`, aligner l'autre document.
3. **Données fictives et vérifiées absentes.** Ids hors de la plage de la base
   (901 à 912 quand la base va de 1 à 34), noms cherchés dans les exports
   avant le premier enregistrement, adresses en `exemple.invalid`. La mention
   « Salaires et profils fictifs » reste à l'écran du début à la fin.
4. **Jamais un taux montré comme définitif** tant que le client ne l'a pas
   validé ; choisir les montants pour qu'aucun taux ne se lise par division.
5. **Ce qui n'est pas Odoo** (messagerie du salarié, aperçu PDF, navigateur)
   est imité sans marque et déclaré dans `ECARTS.md`.
6. **Le menu, le bouton, l'onglet montrés sont ceux du profil filmé** :
   relever les groupes des menus et les conditions d'affichage des boutons.
7. **Une image de plus de trois secondes sans voix** est signalée par
   `produire.py` : allonger la phrase ou scinder l'étape.
8. Son : voix, son d'ouverture et clic, rien d'autre ; mono, −16 LUFS,
   crêtes à −2 dBFS. Pour YouTube, voir `son-et-musique.md`.
9. **Aucun commit de vidéo** sans validation de la planche et de la vidéo par
   l'utilisateur ; projets, voix et rendus pleine qualité restent hors du
   dépôt.
