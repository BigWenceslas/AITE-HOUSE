# -*- coding: utf-8 -*-
"""Essayer une voix ElevenLabs avant de produire la série du SIRH CSI SARL.

    python3 docs/videos/essai_voix.py --voix-id <ID>

1. Vérifie l'accès et la voix, sans dépenser de crédit.
2. Fait lire un court texte qui réunit les mots délicats des voix off
   (sigles, montants, références) : environ 500 caractères, autant de crédits.

Le fichier est écrit dans ``<dossier>/essais/`` (``../csi-videos`` par
défaut), jamais dans le dépôt. La clé vient de ``ELEVENLABS_API_KEY``, du
``.env`` du dossier de travail, ou d'un « API credential » de l'environnement
cloud que le proxy ajoute aux requêtes (voir ``produire.cle_elevenlabs``).
"""

import argparse
import json
import os
import sys
import urllib.error
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import produire  # noqa: E402

# Les mots délicats de la série du SIRH CSI SARL, écrits comme ils se disent (ecouter.py, A_REECRIRE).
TEXTE = ("Bonjour. Voici la voix des guides vidéo du S I R H de C S I. Le gestionnaire de paie calcule le lot du mois, "
         "imprime le bulletin A quatre en P D F, puis l'envoie par imèl, avec l'accord du salarié. La D I P E de "
         "contrôle, la déclaration CNPS, reprend le brut, l'IRPP et la taxe de développement local. Le net à payer, "
         "cinq cent quarante-huit mille trois cent vingt francs CFA, part au compte 422000. Au kiosque des "
         "présences, chaque salarié tape son code personnel. Connectez-vous à Odoo avec votre adresse imèl.")


def verifier(voix_id, dossier, modele):
    """Lit la fiche de la voix : vérifie la clé et l'identifiant, sans crédit.

    Une clé sans la permission *Voices → Read* ne lit pas la fiche ; la
    vérification passe alors par une synthèse à texte vide, qui ne facture
    aucun caractère : elle ne demande que *Text to Speech*, comme les vidéos.
    """
    requete = urllib.request.Request('https://api.elevenlabs.io/v1/voices/%s' % voix_id)
    cle = produire.cle_elevenlabs(dossier)
    if cle:
        requete.add_header('xi-api-key', cle)
    try:
        with urllib.request.urlopen(requete, timeout=30) as reponse:
            fiche = json.load(reponse)
    except urllib.error.HTTPError as erreur:
        detail = erreur.read().decode(errors='replace')[:300]
        if erreur.code == 401 and 'voices_read' in detail:
            produire.elevenlabs(dossier, '', voix_id, modele, os.devnull)
            print('voix : fiche illisible (la clé n\'a pas Voices → Read), synthèse vérifiée sur un texte vide')
            return
        sys.exit('Accès refusé (%s) : %s\n%s' % (erreur.code, detail, produire.AIDE_CLE))
    langues = [l.get('language') for l in fiche.get('verified_languages') or []]
    print('voix :', fiche.get('name'), '|', fiche.get('category'), '| langues vérifiées :', ', '.join(langues) or '?')


def main():
    p = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    p.add_argument('--voix-id', required=True, help='identifiant de la voix ElevenLabs')
    p.add_argument('--dossier', default=os.path.abspath(os.path.join(produire.RACINE, '..', 'csi-videos')))
    p.add_argument('--modele', default='eleven_multilingual_v2')
    p.add_argument('--verifier-seulement', action='store_true', help='seulement l\'accès, sans synthèse')
    args = p.parse_args()

    verifier(args.voix_id, args.dossier, args.modele)
    if args.verifier_seulement:
        return
    sortie = os.path.join(args.dossier, 'essais', 'essai-%s.mp3' % args.voix_id)
    os.makedirs(os.path.dirname(sortie), exist_ok=True)
    produire.elevenlabs(args.dossier, TEXTE, args.voix_id, args.modele, sortie)
    print('échantillon : %s (%d caractères lus)' % (sortie, len(TEXTE)))


if __name__ == '__main__':
    main()
