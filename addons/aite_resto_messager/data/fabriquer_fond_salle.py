#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Fabrique data/fond_salle.png : l'image de fond de la salle « Salle » du
Messager, qui porte les NOMS DES BLOCS (Hall 1, VIP 1, Bridge, VIP 2, Hall 2,
Comptoir) et « Entrée du public ». Ce script n'est pas chargé par Odoo : il
sert à refaire l'image quand le plan change. (Jusqu'en 18.0.1.0.4, l'image
portait aussi « À EMPORTER » : les tables à emporter ont depuis leur propre
salle, sans image.)

    python3 addons/aite_resto_messager/data/fabriquer_fond_salle.py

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


def fabriquer(sortie=SORTIE):
    plan = charger_plan()
    police = next((p for p in POLICES if os.path.exists(p)), None)
    if not police:
        sys.exit("Police DejaVu Sans Bold introuvable : installez-la (paquet fonts-dejavu).")
    fonte = ImageFont.truetype(police, TAILLE_POLICE)
    image = Image.new('RGBA', plan.EMPRISE, (0, 0, 0, 0))
    dessin = ImageDraw.Draw(image)
    for texte, gauche, haut in plan.ETIQUETTES:
        # Ancre « ls » : à gauche, sur la ligne de base, pour que tous les
        # noms soient alignés malgré les accents des capitales.
        dessin.text((gauche, haut + plan.HAUTEUR_ETIQUETTE - 1), texte, font=fonte,
                    fill=COULEUR, anchor='ls')
        boite = dessin.textbbox((gauche, haut + plan.HAUTEUR_ETIQUETTE - 1), texte, font=fonte,
                                anchor='ls')
        if boite[1] < haut - 1 or boite[3] > haut + plan.HAUTEUR_ETIQUETTE + 2:
            sys.exit("« %s » sort de sa bande : %r" % (texte, boite))
    image.save(sortie, optimize=True)
    return image.size


if __name__ == '__main__':
    print("%s : %d × %d pixels" % ((SORTIE,) + fabriquer()))
