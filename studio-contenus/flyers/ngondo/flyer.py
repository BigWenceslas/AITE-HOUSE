"""Flyers « Bonne fête du Ngondo » pour AITE Consulting et La Vérandah.

Usage : python3 flyer.py DOSSIER_SORTIE
Écrit un HTML par marque et par format ; node ../journee-sida/rendre.js DOSSIER_SORTIE les transforme en PNG.
"""
import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'journee-sida'))
from flyer import A, b64, POLICES, ICONES, FORMATS  # polices, icônes et formats communs

# Textes (vérifiés avant publication : voir LEGENDES dans le dossier de sortie).
TEXTES = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'textes.json')))

MARQUES = {
    'aite': dict(
        logo=A('logo', 'aite-consulting.png'), photo=A('photos', 'boubou.webp'), photo_l=894, ph=(470, 600, 690),
        acc='#F0921F', acc2='#8E2A8E', pied='#43124A', ic='#8E2A8E',
        signature=('Cyrille Donald ABOLO', 'Directeur Général, AITE Consulting'),
        contacts=[('lieu', 'Makepe, Bloc F, Douala'), ('tel', '(+237) 656 80 10 98 · 673 37 33 67'),
                  ('mail', 'info@aite-consulting.com'), ('web', 'www.aite-consulting.com')],
    ),
    'verandah': dict(
        logo=A('verandah', 'logo', 'la-verandah.png'), photo=A('photos', 'tunique.webp'), photo_l=1063, ph=(490, 660, 690),
        acc='#D9AE55', acc2='#1F6B3A', pied='#0E3522', ic='#1F6B3A',
        signature=('Cyrille Donald ABOLO', 'La Vérandah · Makepe'),
        contacts=[('lieu', 'Makepe, en face de l’église Sainte Monique, Douala'), ('tel', 'Appels et WhatsApp : 656 80 10 98')],
    ),
}

def decor(W, Hs, acc):
    """Ciel du soir, soleil, fleuve en vagues et pirogue avec pagayeurs, en SVG (Hs = hauteur de la scène)."""
    hz = Hs * 0.56  # horizon
    vagues = []
    for k in range(9):
        y = hz + 26 + k * (Hs - hz) / 9
        a = 10 + k * 2.2
        d = f'M0 {y:.0f} ' + ' '.join(f'Q {x + 45:.0f} {y - a:.0f} {x + 90:.0f} {y:.0f} T {x + 180:.0f} {y:.0f}' for x in range(-40, W + 180, 180))
        vagues.append(f'<path d="{d}" fill="none" stroke="#9FD4E8" stroke-opacity="{0.10 + k * 0.025:.2f}" stroke-width="{2 + k * 0.4:.1f}"/>')
    # Pirogue effilée, proue relevée, avec six pagayeurs stylisés.
    px, py, L = W * 0.06, hz + 92, W * 0.50
    coque = (f'<path d="M{px:.0f} {py - 26:.0f} Q {px + 20:.0f} {py + 8:.0f} {px + 70:.0f} {py + 14:.0f} L {px + L - 60:.0f} {py + 14:.0f} '
             f'Q {px + L - 10:.0f} {py + 8:.0f} {px + L + 14:.0f} {py - 34:.0f} Q {px + L - 30:.0f} {py - 6:.0f} {px + L - 70:.0f} {py - 2:.0f} '
             f'L {px + 70:.0f} {py - 2:.0f} Q {px + 26:.0f} {py - 6:.0f} {px:.0f} {py - 26:.0f} Z" fill="#0A1626"/>')
    rameurs = []
    for i in range(6):
        x = px + 95 + i * (L - 190) / 5
        rameurs.append(f'<circle cx="{x:.0f}" cy="{py - 58:.0f}" r="9" fill="#0A1626"/>'
                       f'<path d="M{x - 9:.0f} {py - 2:.0f} Q {x - 10:.0f} {py - 30:.0f} {x:.0f} {py - 46:.0f} Q {x + 10:.0f} {py - 30:.0f} {x + 9:.0f} {py - 2:.0f} Z" fill="#0A1626"/>'
                       f'<path d="M{x + 18:.0f} {py - 52:.0f} L {x - 26:.0f} {py + 34:.0f}" stroke="#0A1626" stroke-width="4" stroke-linecap="round"/>'
                       f'<ellipse cx="{x - 28:.0f}" cy="{py + 38:.0f}" rx="5" ry="11" transform="rotate(28 {x - 28:.0f} {py + 38:.0f})" fill="#0A1626"/>')
    reflet = f'<ellipse cx="{px + L / 2:.0f}" cy="{py + 26:.0f}" rx="{L * 0.55:.0f}" ry="10" fill="#000" fill-opacity=".25"/>'
    sx, sy, sr = W * 0.72, hz - 6, W * 0.13
    return f'''<svg class="scene" width="{W}" height="{Hs:.0f}" viewBox="0 0 {W} {Hs:.0f}" xmlns="http://www.w3.org/2000/svg">
<defs>
 <linearGradient id="ciel" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0B1E3A"/><stop offset=".55" stop-color="#3B2A55"/>
  <stop offset=".82" stop-color="#C2553A"/><stop offset="1" stop-color="#F2A23C"/></linearGradient>
 <linearGradient id="eau" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1D4E6E"/><stop offset="1" stop-color="#061629"/></linearGradient>
 <radialGradient id="sol"><stop offset="0" stop-color="#FFE7A6"/><stop offset=".6" stop-color="#F7B54A"/><stop offset="1" stop-color="#F7B54A" stop-opacity="0"/></radialGradient>
 <linearGradient id="refl" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#F7B54A" stop-opacity=".55"/><stop offset="1" stop-color="#F7B54A" stop-opacity="0"/></linearGradient>
</defs>
<rect width="{W}" height="{hz:.0f}" fill="url(#ciel)"/>
<circle cx="{sx:.0f}" cy="{sy:.0f}" r="{sr * 1.9:.0f}" fill="url(#sol)" opacity=".55"/>
<circle cx="{sx:.0f}" cy="{sy:.0f}" r="{sr:.0f}" fill="#FFD27A"/>
<rect y="{hz:.0f}" width="{W}" height="{Hs - hz:.0f}" fill="url(#eau)"/>
<rect x="{sx - sr * 0.9:.0f}" y="{hz:.0f}" width="{sr * 1.8:.0f}" height="{(Hs - hz) * 0.8:.0f}" fill="url(#refl)"/>
<path d="M0 {hz:.0f} L{W * 0.18:.0f} {hz - 14:.0f} L{W * 0.30:.0f} {hz - 6:.0f} L{W * 0.42:.0f} {hz - 18:.0f} L{W * 0.55:.0f} {hz - 4:.0f} L{W:.0f} {hz - 10:.0f} L{W} {hz:.0f} Z" fill="#14243A" opacity=".9"/>
{''.join(vagues)}{reflet}{coque}{''.join(rameurs)}
</svg>'''

def page(m, fmt):
    M = MARQUES[m]; T = TEXTES[m]; W, H = FORMATS[fmt]
    t = lambda c, p, s: {'carre': c, 'portrait': p, 'story': s}[fmt]
    Hs = H - t(150, 170, 430)  # hauteur de la scène (au-dessus du pied)
    contacts = ''.join(f'<div class="ct"><span class="ic">{ICONES[i]}</span><span>{x}</span></div>' for i, x in M['contacts'])
    return f'''<!doctype html><html><head><meta charset="utf-8"><style>
{POLICES}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:{W}px;height:{H}px;overflow:hidden}}
body{{position:relative;font-family:'Montserrat',sans-serif;color:#fff;background:#061629}}
.scene{{position:absolute;left:0;top:0}}
.logo{{position:absolute;left:40px;top:36px;height:{t(104,120,140)}px;background:#fff;border-radius:16px;padding:10px 14px;box-shadow:0 8px 26px rgba(0,0,0,.35)}}
.logo img{{height:100%;display:block}}
.haut{{position:absolute;left:0;right:0;top:{t(150,190,300)}px;text-align:center}}
.sur{{display:inline-flex;align-items:center;gap:20px;font-family:'Oswald';font-weight:500;letter-spacing:6px;font-size:{t(30,34,40)}px;color:{M['acc']}}}
.sur i{{width:80px;height:2px;background:{M['acc']}}}
.bonne{{font-family:'Great Vibes';font-size:{t(84,96,116)}px;line-height:1;margin-top:{t(4,8,16)}px;color:#FFF4DE;text-shadow:0 4px 18px rgba(0,0,0,.45)}}
.ngondo{{font-family:'Oswald';font-weight:700;letter-spacing:6px;line-height:.92;font-size:{t(170,196,230)}px;
 background:linear-gradient(180deg,#FFE7A6 0%,#F2B347 55%,#C9782A 100%);-webkit-background-clip:text;background-clip:text;color:transparent;
 filter:drop-shadow(0 8px 16px rgba(0,0,0,.45))}}
.date{{font-family:'Oswald';font-weight:500;letter-spacing:3px;font-size:{t(28,32,38)}px;color:#FFF4DE;margin-top:{t(6,10,14)}px}}
.photo{{position:absolute;right:{t(-30,-40,-60)}px;bottom:{t(150,170,430)}px;height:{t(*M['ph'])}px}}
.photo img{{height:100%;display:block;filter:drop-shadow(-12px 8px 24px rgba(0,0,0,.5))}}
.msg{{position:absolute;left:{t(40,44,50)}px;width:{t(560,580,640)}px;bottom:{t(176,200,500)}px;background:rgba(6,22,41,.78);backdrop-filter:blur(4px);
 border-left:6px solid {M['acc']};border-radius:18px;padding:{t('22px 26px','26px 30px','30px 34px')};font-size:{t(25,28,33)}px;line-height:1.35}}
.msg .duala{{display:block;font-family:'Great Vibes';font-size:{t(46,52,62)}px;color:{M['acc']};line-height:1.1;margin-bottom:6px}}
.msg b{{color:{M['acc']};font-weight:700}}
.sig{{margin-top:14px;font-size:{t(19,20,23)}px;color:#D6E3EE}} .sig b{{display:block;color:#fff;font-size:{t(22,24,27)}px}}
.pied{{position:absolute;left:0;right:0;bottom:{t(0,0,260)}px;height:{t(150,170,170)}px;background:#fff;border-top:6px solid {M['acc']};
 padding:0 40px;display:grid;align-content:center;grid-template-columns:{'1fr 1fr' if len(M['contacts']) > 2 else '1fr'};gap:12px 26px}}
.ct{{display:flex;align-items:center;gap:14px;font-size:{23 if len(M['contacts']) > 2 else 27}px;font-weight:600;color:#222}}
.ic{{flex:none;width:44px;height:44px;border-radius:50%;background:{M['ic']};display:grid;place-items:center}}
.ic svg{{width:24px;height:24px}}
.bas{{position:absolute;left:0;right:0;bottom:0;height:260px;background:{M['pied']};display:{'flex' if fmt == 'story' else 'none'};
 justify-content:center;padding-top:46px;font-family:'Oswald';font-weight:500;font-size:36px;letter-spacing:3px;color:{M['acc']}}}
</style></head><body>
{decor(W, Hs, M['acc'])}
<div class="logo"><img src="{b64(M['logo'])}"></div>
<div class="haut">
 <div class="sur"><i></i>{T['sur']}<i></i></div>
 <div class="bonne">Bonne fête du</div>
 <div class="ngondo">NGONDO</div>
 {f'<div class="date">{T["date"]}</div>' if T.get('date') else ''}
</div>
<div class="photo"><img src="{b64(M['photo'])}"></div>
<div class="msg">{f'<span class="duala">{T["duala"]}</span>' if T.get('duala') else ''}{T['message']}
 <div class="sig"><b>{M['signature'][0]}</b>{M['signature'][1]}</div></div>
<div class="pied">{contacts}</div>
<div class="bas">{T['bas']}</div>
</body></html>'''

if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True); liste = []
    for m in MARQUES:
        for fmt, (W, H) in FORMATS.items():
            p = os.path.join(out, f'{"AITE" if m == "aite" else "LA-VERANDAH"}-ngondo-{fmt}.html')
            open(p, 'w').write(page(m, fmt)); liste.append([p, W, H])
    json.dump(liste, open(os.path.join(out, 'liste.json'), 'w'))
