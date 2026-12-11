# -*- coding: utf-8 -*-
"""Floute la case EMPLOYEUR (cachet et signature manuscrite) d'une page de bulletin CSI SARL.

    python3 docs/videos/reel/flouter_cachet.py page1.png [page2.jpg …]

Le gabarit du bulletin a une hauteur fixe (30 lignes de rubriques) : la case de signature de
l'employeur occupe toujours la même zone de la page A4. La signature est celle d'une personne
réelle : elle ne doit apparaître ni dans le guide ni dans les vidéos.
"""
import sys

from PIL import Image, ImageFilter

ZONE = (0.075, 0.862, 0.600, 0.929)   # gauche, haut, droite, bas (fractions de la page)

for chemin in sys.argv[1:]:
    im = Image.open(chemin)
    l, h = im.size
    boite = tuple(int(v * (l if i % 2 == 0 else h)) for i, v in enumerate(ZONE))
    zone = im.crop(boite).filter(ImageFilter.GaussianBlur(radius=max(8, l // 90)))
    im.paste(zone, boite)
    opts = {'quality': 90} if chemin.lower().endswith(('.jpg', '.jpeg')) else {}
    im.save(chemin, **opts)
    print('flouté :', chemin)
