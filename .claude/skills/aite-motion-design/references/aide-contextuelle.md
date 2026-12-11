# Aide contextuelle dans PGest (non réalisée — marche à suivre)

Dans `saas-motion-docs`, chaque écran compliqué porte une icône « ? » qui
ouvre sa fiche de documentation. Dans PGest, l'équivalent demande une
évolution du module `pgest_transfer` : à décider avec la banque, puis à
livrer comme toute évolution (recette rejouée, mise à jour `-u`).

## Le principe, transposé à Odoo

1. **Une table unique profil → vidéo**, dans le module : un champ calculé sur
   `res.users` (ou un paramètre système) qui donne, pour l'utilisateur
   connecté, le nom de la vidéo de son poste (`02-crc.mp4`…), à partir de
   ses groupes (`pgest_transfer.group_*`).
2. **Les vidéos servies par le module** : copier les versions compressées
   dans `addons/pgest_transfer/static/videos/` (≈ 4 Mo chacune). Elles
   alourdissent le module : alternative, les déposer sur un serveur interne
   de la banque et ne garder dans le module que leur adresse.
3. **Le point d'entrée** :
   - personnel : une entrée « Mon guide vidéo » dans le menu de l'utilisateur
     (en haut à droite), ou un bouton « ? » dans la bande d'actions des
     fiches de demande (`views/transfer_request_views.xml`), qui ouvre une
     fenêtre avec la vidéo du poste ;
   - clients : une tuile « Guide vidéo » sur l'accueil de l'Espace Client
     (`views/portal_templates.xml`), vers `01-client.mp4`.
4. **Fenêtre** : une action client (`ir.actions.client`) ou un assistant
   qui affiche `<video controls preload="none" poster="…">` ; jamais de
   lecture automatique avec le son.

## Contrôles après livraison

- chaque profil voit la vidéo de **son** poste, et seulement elle ;
- la page de connexion et les écrans du circuit n'ont pas changé de
  comportement (recette `outils/recette/rejouer_tout.py`) ;
- le module ne charge pas les vidéos tant qu'on ne les ouvre pas
  (`preload="none"`).
