"""Flyers Ngondo, deuxième modèle (inspiré des affiches « Bonne fête du Ngondo » montrées par le DG) :
fond tropical de palmes, éclats de couleur en diagonale, grand titre doré en relief, photo du DG en pied,
bandeaux de contacts en bas.

Usage : python3 modele-b.py DOSSIER_SORTIE [--photos-ngondo]  (photos du Ngondo à la place de celle du DG)  puis  node ../journee-sida/rendre.js DOSSIER_SORTIE
"""
import json, math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'journee-sida'))
from flyer import A, b64, POLICES, FORMATS

MARQUES = {
    'aite': dict(
        nom='AITE Consulting', logo=A('logo', 'aite-consulting.png'), photo=A('photos', 'boubou.webp'),
        eclat1='#F0921F', eclat2='#8E2A8E', eclat3='#FFFFFF', bande1='#F0921F', bande2='#2A0B2F', txt1='#2A0B2F',
        signature='Cyrille Donald ABOLO · Directeur Général',
        message='<b>AITE Consulting</b> souhaite une bonne célébration du Ngondo à tout le peuple Sawa.',
        l1='MAKEPE, BLOC F, DOUALA · INFO@AITE-CONSULTING.COM', l2='TÉL : 656 80 10 98 / 673 37 33 67',
        l2b='WWW.AITE-CONSULTING.COM',
    ),
    'verandah': dict(
        nom='La Vérandah', logo=A('verandah', 'logo', 'la-verandah.png'), photo=A('photos', 'tunique.webp'),
        eclat1='#D9AE55', eclat2='#B3263C', eclat3='#FFFFFF', bande1='#D9AE55', bande2='#0E3522', txt1='#0E3522',
        signature='Cyrille Donald ABOLO · La Vérandah, Makepe',
        message='<b>La Vérandah</b> souhaite une bonne célébration du Ngondo à tout le peuple Sawa, mola !',
        l1='MAKEPE, EN FACE DE L’ÉGLISE SAINTE MONIQUE, DOUALA', l2='APPELS ET WHATSAPP : 656 80 10 98', l2b='',
    ),
}

def palme(x, y, longueur, angle, courbe, teinte, n=26):
    """Une palme : nervure courbe et folioles de part et d'autre."""
    a = math.radians(angle)
    ex, ey = x + longueur * math.cos(a), y + longueur * math.sin(a)
    cx, cy = (x + ex) / 2 - courbe * math.sin(a), (y + ey) / 2 + courbe * math.cos(a)
    pts = []
    for i in range(1, n + 1):
        t = i / (n + 1)
        px = (1 - t) ** 2 * x + 2 * (1 - t) * t * cx + t * t * ex
        py = (1 - t) ** 2 * y + 2 * (1 - t) * t * cy + t * t * ey
        dx = 2 * (1 - t) * (cx - x) + 2 * t * (ex - cx); dy = 2 * (1 - t) * (cy - y) + 2 * t * (ey - cy)
        d = math.degrees(math.atan2(dy, dx))
        lf = longueur * 0.34 * math.sin(math.pi * (0.15 + 0.85 * t))
        for s in (-1, 1):
            r = math.radians(d + s * 52)
            qx, qy = px + lf * math.cos(r), py + lf * math.sin(r)
            mx, my = (px + qx) / 2 + s * 8 * math.cos(r + math.pi / 2), (py + qy) / 2 + s * 8 * math.sin(r + math.pi / 2)
            pts.append(f'<path d="M{px:.0f} {py:.0f} Q {mx:.0f} {my:.0f} {qx:.0f} {qy:.0f}" stroke="{teinte}" stroke-width="{max(5, longueur / 60):.0f}" stroke-linecap="round" fill="none"/>')
    return (f'<path d="M{x:.0f} {y:.0f} Q {cx:.0f} {cy:.0f} {ex:.0f} {ey:.0f}" stroke="{teinte}" stroke-width="{max(4, longueur / 90):.0f}" fill="none"/>'
            + ''.join(pts))

def fond(W, H, M):
    v = ['#1E6B3E', '#2A8A4E', '#145230', '#3FA060']
    palmes = [
        palme(-40, -30, W * 0.62, 38, 90, v[0]), palme(W * 0.15, -60, W * 0.55, 80, -60, v[2]),
        palme(W + 40, H * 0.08, W * 0.58, 160, -80, v[1]), palme(W + 30, H * 0.45, W * 0.5, 200, 70, v[2]),
        palme(-50, H * 0.55, W * 0.55, -20, -70, v[1]), palme(W * 0.55, -40, W * 0.45, 120, 50, v[3]),
    ]
    e1, e2 = M['eclat1'], M['eclat2']
    return f'''<svg class="fond" width="{W}" height="{H}" viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg">
<defs><radialGradient id="g" cx=".55" cy=".35" r=".9"><stop offset="0" stop-color="#1B5A3A"/><stop offset=".6" stop-color="#0C2F20"/><stop offset="1" stop-color="#05170F"/></radialGradient>
<linearGradient id="eau" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2C7FA8"/><stop offset="1" stop-color="#0B2E48"/></linearGradient></defs>
<rect width="{W}" height="{H}" fill="url(#g)"/>
<g opacity=".55">{''.join(palmes)}</g>
<path d="M0 0 L{W * 0.30:.0f} 0 L0 {H * 0.20:.0f} Z" fill="{e1}"/>
<path d="M{W * 0.30:.0f} 0 L{W * 0.37:.0f} 0 L0 {H * 0.25:.0f} L0 {H * 0.20:.0f} Z" fill="#FFFFFF" opacity=".9"/>
<path d="M{W:.0f} {H * 0.30:.0f} L{W:.0f} {H * 0.40:.0f} L{W * 0.80:.0f} {H * 0.36:.0f} Z" fill="{e2}"/>
<path d="M0 {H * 0.70:.0f} L{W * 0.26:.0f} {H * 0.82:.0f} L0 {H * 0.86:.0f} Z" fill="{e2}"/>
<path d="M{W:.0f} {H * 0.66:.0f} L{W * 0.84:.0f} {H * 0.80:.0f} L{W:.0f} {H * 0.76:.0f} Z" fill="#FFFFFF" opacity=".95"/>
</svg>'''

NG = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'photos')
PHOTOS_NGONDO = '--photos-ngondo' in sys.argv

def cadre(nom, l, x, y, rot, cote='left'):
    return (f'<div class="cadre" style="{cote}:{x}px;top:{y}px;width:{l}px;transform:rotate({rot}deg)">'
            f'<img src="{b64(os.path.join(NG, nom + ".jpg"))}"></div>')

def collage(fmt):
    if fmt == 'carre':
        return cadre('dignitaire', 340, 50, 118, -3) + cadre('fleuve', 410, 50, 668, 3)
    if fmt == 'portrait':
        return cadre('dignitaire', 390, 40, 150, -3) + cadre('fleuve', 450, 40, 800, 3)
    return (cadre('dignitaire', 360, 40, 1050, -4) + cadre('fleuve', 520, 40, 1020, 3, 'right')
            + cadre('case-sacree', 500, 50, 1380, -2, 'right'))

def page(m, fmt):
    M = MARQUES[m]; W, H = FORMATS[fmt]
    t = lambda c, p, s: {'carre': c, 'portrait': p, 'story': s}[fmt]
    story = fmt == 'story'
    pied = t(128, 140, 170)
    col = f'left:0;right:0;top:{t(0, 0, 190)}px;align-items:center;text-align:center' if story else \
          f'left:{t(455, 470, 0)}px;right:{t(36, 40, 0)}px;top:{t(150, 190, 0)}px;align-items:center;text-align:center'
    return f'''<!doctype html><html><head><meta charset="utf-8"><style>
{POLICES}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:{W}px;height:{H}px;overflow:hidden}}
body{{position:relative;font-family:'Montserrat',sans-serif;color:#fff;background:#05170F}}
.fond{{position:absolute;left:0;top:0}}
.logo{{position:absolute;right:36px;top:30px;height:{t(96, 112, 140)}px;background:#fff;border-radius:16px;padding:9px 13px;box-shadow:0 8px 24px rgba(0,0,0,.4)}}
.logo img{{height:100%;display:block}}
.photo{{position:absolute;left:{t(-40, -50, -40)}px;bottom:{pied}px;height:{t(800, 1010, 770)}px}}
.photo img{{height:100%;display:block;filter:drop-shadow(10px 6px 26px rgba(0,0,0,.55))}}
.cadre{{position:absolute;background:#fff;padding:10px 10px 10px;box-shadow:0 14px 34px rgba(0,0,0,.55)}}
.cadre img{{width:100%;display:block}}
.col{{position:absolute;{col};display:flex;flex-direction:column}}
.bonne{{font-family:'Great Vibes';font-size:{t(74, 84, 112)}px;line-height:1;text-shadow:0 4px 14px rgba(0,0,0,.6)}}
.or{{position:relative;font-family:'Oswald';font-weight:700;line-height:.9;letter-spacing:2px}}
.or .ombre{{position:absolute;left:0;right:0;top:0;color:#5A3208;
 text-shadow:1px 1px 0 #6B3D0C,2px 2px 0 #6B3D0C,3px 3px 0 #5A3208,4px 4px 0 #5A3208,5px 5px 0 #4A2806,6px 6px 0 #4A2806,
 7px 7px 0 #3A1F04,8px 8px 0 #3A1F04,10px 12px 18px rgba(0,0,0,.6)}}
.or .face{{position:relative;background:linear-gradient(180deg,#FFF6C8 0%,#F7D46A 28%,#D9982A 52%,#FFE08A 62%,#B9741A 100%);
 -webkit-background-clip:text;background-clip:text;color:transparent}}
.ngondo{{font-size:{t(158, 166, 250)}px}}
.annee{{font-size:{t(104, 112, 150)}px;margin-top:{t(2, 4, 6)}px}}
.bandeau{{margin-top:{t(18, 22, 30)}px;background:linear-gradient(90deg,#B9741A,#E2A83E 50%,#B9741A);color:#2A1503;font-family:'Oswald';font-weight:700;
 letter-spacing:3px;font-size:{t(28, 30, 38)}px;padding:{t('8px 22px', '9px 26px', '12px 34px')};box-shadow:0 6px 18px rgba(0,0,0,.45)}}
.msg{{margin-top:{t(20, 26, 36)}px;font-size:{t(25, 28, 34)}px;line-height:1.35;font-weight:600;max-width:{t(560, 560, 860)}px;text-shadow:0 2px 10px rgba(0,0,0,.7)}}
.msg b{{color:{M['eclat1']};font-weight:700}}
.sig{{margin-top:{t(10, 14, 18)}px;font-size:{t(18, 20, 24)}px;color:#DCEBDD}}
.tag{{position:absolute;{'right:70px;bottom:' + str(pied + t(26, 30, 60)) + 'px' if not story else ('left:70px;bottom:' + str(pied + 40) + 'px' if PHOTOS_NGONDO else 'right:60px;bottom:' + str(pied + 120) + 'px')};background:#fff;color:#111;
 font-family:'Oswald';font-weight:700;font-size:{t(30, 32, 40)}px;letter-spacing:1px;padding:6px 18px;transform:rotate(-6deg);box-shadow:0 6px 16px rgba(0,0,0,.4)}}
.b1{{position:absolute;left:0;right:0;bottom:{pied // 2}px;height:{pied // 2}px;background:{M['bande1']};color:{M['txt1']};display:flex;align-items:center;
 justify-content:center;font-family:'Oswald';font-weight:500;font-size:{t(22, 23, 26)}px;letter-spacing:2px}}
.b2{{position:absolute;left:0;right:0;bottom:0;height:{pied // 2}px;background:{M['bande2']};display:flex;align-items:center;justify-content:center;gap:34px;
 font-family:'Oswald';font-weight:700;font-size:{t(27, 28, 32)}px;letter-spacing:4px;color:#fff}}
.b2 span{{font-weight:500;letter-spacing:2px;font-size:.8em;color:{M['eclat1']}}}
</style></head><body>
{fond(W, H, M)}
<div class="logo"><img src="{b64(M['logo'])}"></div>
{collage(fmt) if PHOTOS_NGONDO else f'<div class="photo"><img src="{b64(M["photo"])}"></div>'}
<div class="col">
 <div class="bonne">Bonne fête du</div>
 <div class="or ngondo"><div class="ombre">NGONDO</div><div class="face">NGONDO</div></div>
 <div class="or annee"><div class="ombre">2026</div><div class="face">2026</div></div>
 <div class="bandeau">EPENE · L’ÉVEIL</div>
 <div class="msg">{M['message']}</div><div class="sig">{M['signature']}</div>
</div>
<div class="tag">#Ngondo2026</div>
<div class="b1">{M['l1']}</div>
<div class="b2">{M['l2']}{f'<span>{M["l2b"]}</span>' if M['l2b'] and fmt != 'carre' else ''}</div>
</body></html>'''

if __name__ == '__main__':
    out = [a for a in sys.argv[1:] if not a.startswith('--')][0]; os.makedirs(out, exist_ok=True); liste = []
    for m in MARQUES:
        for fmt, (W, H) in FORMATS.items():
            p = os.path.join(out, f'{"AITE" if m == "aite" else "LA-VERANDAH"}-ngondo-{'c' if PHOTOS_NGONDO else 'b'}-{fmt}.html')
            open(p, 'w').write(page(m, fmt)); liste.append([p, W, H])
    json.dump(liste, open(os.path.join(out, 'liste.json'), 'w'))
