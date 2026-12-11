# -*- coding: utf-8 -*-
"""Monte une vidéo tournée sur l'écran réel : images du screencast, voix off, bruitages.

    python3 docs/videos/reel/montage.py <slug> [--sortie DOSSIER]

1. Les images JPEG horodatées (enregistrement.json) deviennent une vidéo à 30 images/s.
2. Chaque phrase de la voix off est posée au début de son étape (marques), les clics reçoivent un
   bruitage discret (sons.py), l'ouverture son carillon.
3. Copie web H.264 + AAC mono à la sonie de la série (produire.compresser), vignette, planche
   contact (une image toutes les 4 s) pour la relecture.
"""
import argparse
import json
import os
import subprocess
import sys

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(ICI))
import produire  # noqa: E402
import sons  # noqa: E402

DOSSIER = os.environ.get('REEL_DOSSIER') or os.path.abspath(os.path.join(ICI, '..', '..', '..', '..', 'aite-videos', 'reel'))
DECALAGE_VOIX = 0.35      # la voix part un peu après le début de l'étape
IPS = 30


def lancer(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit('Échec : %s\n%s' % (' '.join(cmd[:6]), r.stderr[-3000:]))
    return r


def video_muette(dossier, rec):
    trous = rec.get('trous', [])
    images = sorted((i for i in rec['images'] if not any(a - 0.05 <= i['t'] <= b + 0.1 for a, b in trous)), key=lambda i: i['t'])
    t0, t1 = rec['t0'], rec['t1']
    liste = os.path.join(dossier, 'images.txt')
    with open(liste, 'w') as f:
        precedent, debut = None, t0
        for img in images:
            if img['t'] < t0:
                precedent = img
                continue
            if precedent is None:
                precedent = img
            f.write("file 'images/%s'\nduration %.4f\n" % (precedent['f'], max(0.0, img['t'] - debut)))
            precedent, debut = img, img['t']
        f.write("file 'images/%s'\nduration %.4f\n" % (precedent['f'], max(0.04, t1 - debut)))
        f.write("file 'images/%s'\n" % precedent['f'])
    sortie = os.path.join(dossier, 'muette.mp4')
    lancer(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', liste,
            '-vf', 'fps=%d,scale=1920:1080:flags=lanczos,format=yuv420p' % IPS,
            '-c:v', 'libx264', '-preset', 'medium', '-crf', '16', sortie])
    return sortie, t1 - t0


def piste_voix(dossier, rec, duree):
    fichiers = json.load(open(os.path.join(dossier, 'voix', 'fichiers.json')))
    entrees, filtres, n = [], [], 0
    for m in rec['marques']:
        f = fichiers.get(m['cle'])
        if not f:
            continue
        retard = int(round((m['t'] - rec['t0'] + DECALAGE_VOIX) * 1000))
        entrees += ['-i', f]
        filtres.append('[%d:a]adelay=%d|%d[v%d]' % (n, retard, retard, n))
        n += 1
    evenements = [(max(0.0, t - rec['t0']), 'clic') for t in rec.get('clics', [])]
    ouverture = next((m for m in rec['marques'] if m['cle'] == 'ouverture'), None)
    if ouverture:
        evenements.append((max(0.0, ouverture['t'] - rec['t0']), 'ouverture'))
    bruitages = sons.piste(evenements, duree, os.path.join(dossier, 'bruitages.wav'))
    entrees += ['-i', bruitages]
    filtres.append('[%d:a]anull[v%d]' % (n, n))
    n += 1
    filtres.append('%samix=inputs=%d:normalize=0:duration=longest,apad,atrim=0:%.3f[a]'
                   % (''.join('[v%d]' % i for i in range(n)), n, duree))
    sortie = os.path.join(dossier, 'voix.wav')
    lancer(['ffmpeg', '-v', 'error', '-y'] + entrees + ['-filter_complex', ';'.join(filtres), '-map', '[a]',
                                                       '-ar', '48000', '-ac', '1', sortie])
    return sortie


def planche(dossier, video, pas=4):
    sortie = os.path.join(dossier, 'planche.jpg')
    lancer(['ffmpeg', '-v', 'error', '-y', '-i', video, '-vf', 'fps=1/%d,scale=480:-1,tile=6x8' % pas,
            '-frames:v', '1', '-q:v', '4', sortie])
    return sortie


def main():
    p = argparse.ArgumentParser()
    p.add_argument('slug')
    p.add_argument('--sortie', default=os.path.join(DOSSIER, '_livrees'))
    a = p.parse_args()
    dossier = os.path.join(DOSSIER, a.slug)
    rec = json.load(open(os.path.join(dossier, 'enregistrement.json')))
    muette, duree = video_muette(dossier, rec)
    voix = piste_voix(dossier, rec, duree)
    complete = os.path.join(dossier, 'complete.mp4')
    lancer(['ffmpeg', '-v', 'error', '-y', '-i', muette, '-i', voix, '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
            '-c:a', 'pcm_s16le', '-shortest', complete.replace('.mp4', '.mov')])
    os.replace(complete.replace('.mp4', '.mov'), complete.replace('.mp4', '.mov'))
    scenario = {'profil': a.slug, 'titre': a.slug}
    produire.slug_de = lambda profil: profil      # le slug des vidéos réelles est déjà « NN-nom »
    os.makedirs(a.sortie, exist_ok=True)
    instant = next((m['t'] - rec['t0'] + 2.5 for m in rec['marques'] if m['cle'] not in ('ouverture',)), 3.0)
    cible, vignette = produire.compresser(complete.replace('.mp4', '.mov'), scenario, dossier, False, instant, a.sortie)
    print('vidéo :', cible, '(%d min %02d s, %.1f Mo)' % (duree // 60, duree % 60, os.path.getsize(cible) / 1e6))
    print('vignette :', vignette)
    print('planche :', planche(dossier, cible))


if __name__ == '__main__':
    main()
