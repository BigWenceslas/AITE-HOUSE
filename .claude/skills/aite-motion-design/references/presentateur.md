# Le mode présentateur

Une personne s'enregistre face caméra en lisant le script de la vidéo ; son
enregistrement remplace la voix de synthèse, et son image s'incruste en
médaillon en haut à droite pendant que l'interface rejouée déroule le
scénario. La méthode ne change pas : le scénario reste la référence (rien
d'inventé), la voix pilote les durées, les mêmes contrôles s'appliquent.

## Ce que ça donne

- Ouverture : la signature plein cadre, médaillon caché.
- Ensuite, toutes les scènes (titre, poste, circuit, connexion, écran, à
  retenir, fin) se resserrent à 82 % vers la gauche ; le présentateur occupe
  la colonne de droite : un médaillon rond de 300 px, liseré blanc, son nom
  et sa fonction dessous. L'interface n'est jamais masquée.
- La légende des étapes reste pleine largeur en bas ; le curseur et les
  anneaux dorés tombent juste (ils mesurent leurs cibles après réduction).
- Les bruitages (son d'ouverture, clics) restent sous la voix.

## Pas à pas

### 1. Le script

```
python3 docs/videos/produire.py <profil> --script
```

Écrit `<dossier>/scripts/script-<slug>.md` : les parties dans l'ordre de
passage à l'écran (ouverture, poste, circuit, connexion, étapes, à retenir,
fin), chacune avec son texte et sa durée visée (~15 caractères par seconde).
Le présentateur peut reformuler à l'oral, sans ajouter d'information : ce
qu'il dit doit rester ce que l'image montre.

### 2. La prise

À transmettre au présentateur :

- **Une seule prise**, d'une traite. Entre deux parties, **deux secondes de
  silence** en regardant la caméra (on peut sourire, ne pas bouger les
  lèvres). À l'intérieur d'une partie, les respirations normales ne gênent pas.
- **Cadrage** : visage et épaules au centre de l'image (le médaillon garde un
  carré au centre) ; à défaut, `--recadrage largeur:hauteur:x:y`.
- **Lumière** de face, fond calme, pas de contre-jour.
- **Son** : micro proche (casque, cravate ou téléphone à 30 cm), pièce sans
  écho, sans musique ni bruit de fond.
- Format : MP4 ou MOV, 16:9 ou 9:16, 25 ou 30 images/s ; un téléphone suffit.
- Une prise d'essai de 20 secondes d'abord, pour vérifier son et cadrage.

### 3. Le découpage et la planche

```
python3 docs/videos/produire.py <profil> --presentateur prise.mp4 \
    --presentateur-nom "Prénom Nom" --presentateur-fonction "Fonction" --planche
```

Le journal donne, partie par partie, ses bornes dans l'enregistrement, sa
durée et la durée visée par le script ; « ⚠ à vérifier » signale une partie
deux fois plus courte ou plus longue que prévu (une pause oubliée, deux
parties confondues). Relire la planche : médaillon rond, nom lisible, rien de
masqué.

### 4. Le rendu

```
python3 docs/videos/produire.py <profil> --presentateur prise.mp4 ... --rendu
```

La vidéo sort dans `<dossier>/presentateur/` : elle ne remplace jamais une
vidéo livrée, sauf `--sortie` explicite.

## Comment c'est construit

- `presentateur.py`
  - `preparer` : extrait le son (mono 48 kHz, passe-haut 80 Hz, −16 LUFS),
    repère les silences (`silencedetect`, −38 dB, 0,45 s), garde les n − 1
    plus longs comme coupes entre les n parties, découpe la voix de chaque
    partie (marge 0,15 s) et la normalise comme une phrase de synthèse.
  - `piste_video` : la piste du médaillon, de la durée de la vidéo, recadrée
    en carré 560 px, 30 images/s. Pour chaque scène, le présentateur depuis
    0,45 s avant sa parole (le délai `AVANT_VOIX` de la voix), jusqu'à la scène
    suivante ; s'il a fini avant, la dernière image se fige plutôt que de
    montrer le début de la partie suivante. Bornes calées sur la grille des
    images : sans cela, les arrondis s'additionnent et les lèvres dérivent.
  - `script` : le texte à lire.
- `moteur.py` : `Video(..., presentateur={'video', 'nom', 'fonction'})` ;
  chaque `poser_voix` relève le début de sa scène (`plages`) ; le médaillon
  est une piste `<video>` muette, `data-start="0"`, dans des conteneurs **non
  minutés** ; il entre avec le titre du rôle.
- `pgest.css` : `#root.avec-presentateur` resserre les scènes
  (`scale(.82)`, origine `0 464px`) ; `.presentateur` place le médaillon ;
  la vidéo est rognée par `clip-path: circle()`.
- `produire.py` : `--script`, `--presentateur`, `--presentateur-nom`,
  `--presentateur-fonction`, `--recadrage` ; un seul profil par enregistrement.

Le correctif complet, à appliquer au dépôt PGest sur demande :
`assets/mode-presentateur.diff` (`git apply` depuis la racine).

## Ce que l'essai a vérifié (octobre 2026, CRC)

Une prise de test : les dix phrases du CRC lues d'une traite avec deux
secondes de silence, un léger bruit de pièce, une image qui affiche son propre
minutage.

| Contrôle | Résultat |
|---|---|
| Découpage | 10 parties sur 10, coupes sur les silences de 2,1 à 2,4 s |
| Bornes | à 0,1–0,3 s des bornes réelles (fins de phrase douces : marge portée à 0,15 s) |
| Synchronisation image/voix | écart de 9 à 17 ms (moins d'une image), sans dérive d'une scène à l'autre |
| `hyperframes check` | passé, 0 erreur, contraste AA 50/50 |
| Rendu | complet, médaillon rond, interface entière |

## Limites et variantes

- **Une scène plus longue que la parole** (gestes longs) fige l'image du
  présentateur. Le prévenir : garder deux secondes de silence en regardant la
  caméra limite ces images figées ; sinon allonger la phrase.
- **Vérifier le texte prononcé** ou **monter une prise libre** (sans script)
  demande une transcription : `hyperframes transcribe prise.mp4 --json`
  (Parakeet ou Whisper `large-v3` pour le français). Les modèles se
  téléchargent depuis huggingface.co : si le réseau de l'environnement le
  refuse, demander à l'utilisateur de l'autoriser. Prise libre : transcrire,
  proposer le découpage en scènes à l'utilisateur, écrire le scénario qui
  colle à ce qui est dit (libellés toujours tirés du code), puis le même
  chemin.
- **Présentateur détouré** (sans médaillon, en pied de cadre) :
  `hyperframes remove-background prise.mp4 -o sujet.webm` (modèle u2net,
  depuis github.com) donne une vidéo transparente ; plus lent (quelques
  minutes par minute de vidéo) et sensible à la lumière. Envelopper la vidéo
  dans un conteneur non minuté et animer ce conteneur, jamais la vidéo.
- **Autre position** : la règle `.presentateur` (coin, taille) et la réduction
  des scènes vont ensemble ; vérifier la planche après tout changement.
- **Plusieurs langues** : une prise par langue, un rendu par prise.

## Dépannage

| Message | Cause | Que faire |
|---|---|---|
| « n parties attendues, m seulement trouvées » | pauses trop courtes, ou bruit de fond au-dessus de −38 dB | nouvelle prise avec des silences nets ; sinon ajuster `SILENCE_DB` |
| « ⚠ à vérifier » sur une partie | une pause oubliée ou en trop | réécouter la partie ; refaire la prise si l'ordre est faux |
| `video_nested_in_timed_element` au check | une vidéo minutée dans un calque minuté | garder les conteneurs du médaillon non minutés |
| médaillon carré | `border-radius` ne rogne pas une vidéo au rendu | `clip-path: circle()` sur la vidéo |
| médaillon noir ou gris | vidéo non décodée | `snapshot` d'une scène : la piste doit apparaître ; vérifier le codec H.264 |
