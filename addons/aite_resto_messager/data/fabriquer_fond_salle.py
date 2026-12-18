#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Fabrique data/fond_salle.png : l'image de fond de la salle « Salle » du
Messager, qui porte les NOMS DES BLOCS (Hall 1, VIP 1, Bridge, VIP 2, Hall 2,
Comptoir) et « Entrée du public ». Ce script n'est pas chargé par Odoo : il
sert à refaire l'image quand le plan change. (Jusqu'en 18.0.1.0.4, l'image
portait aussi « À EMPORTER » : les tables à emporter ont depuis leur propre
salle, sans image.)

Il fabrique aussi data/fond_salle_portrait.png : les mêmes noms, placés pour
le dessin portrait (``plan_salle.ETIQUETTES_PORTRAIT``, cadre
``plan_salle.CADRE_PORTRAIT``, police de ``plan_salle.TAILLE_POLICE_PORTRAIT``
pixels) : la caisse la dessine sous les tables quand la tablette est tenue
en portrait (aite_pos_restaurant).

    python3 addons/aite_resto_messager/data/fabriquer_fond_salle.py            # les deux
    python3 addons/aite_resto_messager/data/fabriquer_fond_salle.py portrait   # une seule

Les images livrées sont reconnues par leur empreinte : si l'image paysage
est refaite, ajouter sa nouvelle empreinte à
``plan_salle.EMPREINTES_FONDS_PAYSAGE_DU_MODULE`` (sinon une salle qui a la
nouvelle image ne recevrait pas l'image portrait) ; si l'image portrait est
refaite, mettre sa nouvelle empreinte dans
``plan_salle.EMPREINTE_FOND_PORTRAIT`` et garder l'ancienne dans
``plan_salle.EMPREINTES_FOND_PORTRAIT_ANCIENNES`` (les salles qui ont
l'ancienne reçoivent la nouvelle à la mise à niveau). Les tests purs
(tests/restaurant) le vérifient.

Pourquoi une image : Odoo sait afficher une image de fond sous les tables
d'une salle (champ « Floor Background Image » de la salle). Il la dessine à sa
taille réelle, calée en haut à gauche du plan, et elle défile avec les
tables : un nom écrit à (196, 85) dans l'image reste au-dessus de la table
posée à (196, 100), quelle que soit la taille de l'écran.

Règles de l'image :
- fond transparent : la couleur de la salle reste celle d'Odoo ;
- exactement la taille de l'emprise du plan (``plan_salle.EMPRISE``) : Odoo
  agrandit la zone qui défile à la taille de l'image, elle ne doit donc
  jamais dépasser les tables ;
- un pixel d'image pour un pixel d'écran (Odoo ne sait pas réduire une image
  plus fine) ;
- les textes et leur place viennent de ``plan_salle.ETIQUETTES``.

Demande : Pillow (déjà demandé par Odoo) et la police DejaVu Sans Bold.
"""
import importlib.util
import os
import sys

from PIL import Image, ImageDraw, ImageFont

ICI = os.path.dirname(os.path.abspath(__file__))
SORTIE = os.path.join(ICI, 'fond_salle.png')
SORTIE_PORTRAIT = os.path.join(ICI, 'fond_salle_portrait.png')
POLICES = ('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',
           '/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf',
           '/Library/Fonts/DejaVuSans-Bold.ttf')
TAILLE_POLICE = 12
COULEUR = (73, 80, 87, 255)     # gris foncé, lisible sur le fond clair de la salle


def charger_plan():
    chemin = os.path.join(ICI, '..', 'models', 'plan_salle.py')
    spec = importlib.util.spec_from_file_location('plan_salle', chemin)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def fabriquer(sortie=SORTIE, portrait=False):
    plan = charger_plan()
    police = next((p for p in POLICES if os.path.exists(p)), None)
    if not police:
        sys.exit("Police DejaVu Sans Bold introuvable : installez-la (paquet fonts-dejavu).")
    if portrait:
        taille, etiquettes = plan.CADRE_PORTRAIT, plan.ETIQUETTES_PORTRAIT
        bande, taille_police = plan.HAUTEUR_ETIQUETTE_PORTRAIT, plan.TAILLE_POLICE_PORTRAIT
    else:
        taille, etiquettes = plan.EMPRISE, plan.ETIQUETTES
        bande, taille_police = plan.HAUTEUR_ETIQUETTE, TAILLE_POLICE
    fonte = ImageFont.truetype(police, taille_police)
    image = Image.new('RGBA', taille, (0, 0, 0, 0))
    dessin = ImageDraw.Draw(image)
    for texte, gauche, haut in etiquettes:
        # Ancre « ls » : à gauche, sur la ligne de base, pour que tous les
        # noms soient alignés malgré les accents des capitales.
        dessin.text((gauche, haut + bande - 1), texte, font=fonte, fill=COULEUR, anchor='ls')
        boite = dessin.textbbox((gauche, haut + bande - 1), texte, font=fonte, anchor='ls')
        if boite[1] < haut - 1 or boite[3] > haut + bande + 2 or boite[2] > taille[0]:
            sys.exit("« %s » sort de sa bande : %r" % (texte, boite))
    image.save(sortie, optimize=True)
    return image.size


if __name__ == '__main__':
    quoi = sys.argv[1] if len(sys.argv) > 1 else 'tout'
    if quoi in ('tout', 'paysage'):
        print("%s : %d × %d pixels" % ((SORTIE,) + fabriquer()))
    if quoi in ('tout', 'portrait'):
        print("%s : %d × %d pixels" % ((SORTIE_PORTRAIT,) + fabriquer(SORTIE_PORTRAIT, portrait=True)))
