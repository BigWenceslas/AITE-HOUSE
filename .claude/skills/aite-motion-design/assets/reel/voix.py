# -*- coding: utf-8 -*-
"""Voix off d'une vidéo tournée sur l'écran réel : Kokoro, voix ff_siwis (gratuite, locale).

    python3 docs/videos/reel/voix.py <slug>

Lit <dossier>/textes.json (écrit par tourner.js --textes), synthétise chaque phrase avec la chaîne
de produire.py (cache, normalisation du volume) et écrit voix/durees.json et voix/fichiers.json :
tourner.js règle la durée de chaque étape sur sa phrase.
"""
import json
import os
import re
import sys

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(ICI))
import produire  # noqa: E402

DOSSIER = os.environ.get('REEL_DOSSIER') or os.path.abspath(os.path.join(ICI, '..', '..', '..', '..', 'aite-videos', 'reel'))


# Ce qui s'écrit d'une façon et se dit d'une autre (lexique de ecouter.py, ramené à l'oral).
ORAL = [(r'\bCSI\b', 'C S I'), (r'\bSARL\b', 'S A R L'), (r'\bFCFA\b', 'francs CFA'), (r'\bDIPE\b', 'D I P E'),
        (r'\bCDI\b', 'C D I'), (r'\bCDD\b', 'C D D'), (r'\bSIRH\b', 'S I R H'), (r'\bAITE\b', 'aïte'),
        (r'\bAV01\b', 'A V zéro un'), (r'\bRAPANC\b', 'rappel d\'ancienneté'), (r'\bIRPP\b', 'I R P P'),
        (r'\be-?mails?\b', 'imèl'), (r'\bPDF\b', 'P D F')]


def oral(texte):
    for motif, dit in ORAL:
        texte = re.sub(motif, dit, texte)
    return texte


def main():
    slug = sys.argv[1]
    dossier = os.path.join(DOSSIER, slug)
    textes = {c: oral(v) for c, v in json.load(open(os.path.join(dossier, 'textes.json'), encoding='utf-8')).items()}
    fichiers, durees = produire.synthetiser(os.path.dirname(DOSSIER), textes)
    os.makedirs(os.path.join(dossier, 'voix'), exist_ok=True)
    json.dump(durees, open(os.path.join(dossier, 'voix', 'durees.json'), 'w'), indent=1)
    json.dump(fichiers, open(os.path.join(dossier, 'voix', 'fichiers.json'), 'w'), indent=1)
    total = sum(durees.values())
    print('%d phrases, %d min %02d s de voix' % (len(durees), total // 60, total % 60))


if __name__ == '__main__':
    main()
