"""Flyers « Journée mondiale de lutte contre le VIH/sida » (1er décembre) pour AITE Consulting et La Vérandah.

Usage : python3 flyer.py DOSSIER_SORTIE
Écrit un HTML par marque et par format, puis node rendre.js les transforme en PNG.
"""
import base64, json, os, sys

ICI = os.path.dirname(os.path.abspath(__file__))
STUDIO = os.path.normpath(os.path.join(ICI, '..', '..'))
A = lambda *p: os.path.join(STUDIO, 'assets', *p)

def b64(chemin):
    ext = chemin.rsplit('.', 1)[1]
    mime = {'png': 'image/png', 'jpg': 'image/jpeg', 'webp': 'image/webp', 'woff2': 'font/woff2'}[ext]
    return f'data:{mime};base64,' + base64.b64encode(open(chemin, 'rb').read()).decode()

POLICES = ''.join(
    f"@font-face{{font-family:'{fam}';font-weight:{w};src:url({b64(A('polices', f))}) format('woff2');}}"
    for fam, w, f in [
        ('Oswald', 500, 'oswald-latin-500-normal.woff2'), ('Oswald', 700, 'oswald-latin-700-normal.woff2'),
        ('Oswald', 700, 'oswald-latin-ext-700-normal.woff2'),
        ('Montserrat', 400, 'montserrat-latin-400-normal.woff2'), ('Montserrat', 600, 'montserrat-latin-600-normal.woff2'),
        ('Montserrat', 700, 'montserrat-latin-700-normal.woff2'), ('Montserrat', 600, 'montserrat-latin-ext-600-normal.woff2'),
        ('Great Vibes', 400, 'great-vibes-latin-400-normal.woff2'),
    ])

# Ruban rouge dessiné (boucle en haut, deux pans qui se croisent).
RUBAN = '''<svg class="ruban" viewBox="0 0 220 470" xmlns="http://www.w3.org/2000/svg">
<defs>
 <linearGradient id="r1" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#F0344A"/><stop offset=".55" stop-color="#D0182E"/><stop offset="1" stop-color="#8E0B1C"/></linearGradient>
 <linearGradient id="r2" x1="1" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#E52A40"/><stop offset="1" stop-color="#A50F22"/></linearGradient>
 <filter id="om" x="-30%" y="-30%" width="160%" height="160%"><feDropShadow dx="6" dy="10" stdDeviation="8" flood-color="#5A0010" flood-opacity=".28"/></filter>
</defs>
<g filter="url(#om)" fill="none" stroke-linecap="butt">
 <path d="M150 450 C 120 360, 62 270, 62 170 C 62 70, 158 70, 158 170 C 158 230, 120 300, 96 340" stroke="url(#r1)" stroke-width="48"/>
 <path d="M96 340 C 82 370, 74 410, 66 452" stroke="url(#r2)" stroke-width="48"/>
 <path d="M70 175 C 70 100, 150 100, 150 175" stroke="#FF8A97" stroke-opacity=".35" stroke-width="6"/>
</g>
</svg>'''

# Globe stylisé en filigrane (méridiens et parallèles).
def globe():
    l = ['<svg class="globe" viewBox="-110 -110 220 220" xmlns="http://www.w3.org/2000/svg"><g fill="none" stroke="#D0182E" stroke-opacity=".08" stroke-width="1.4">',
         '<circle r="100"/>']
    for rx in (25, 50, 75):
        l.append(f'<ellipse rx="{rx}" ry="100"/>')
    for y in (-70, -40, 0, 40, 70):
        import math
        rx = math.sqrt(100 ** 2 - y ** 2)
        l.append(f'<ellipse cy="{y}" rx="{rx:.1f}" ry="{rx*0.12:.1f}"/>')
    l.append('<line x1="0" y1="-100" x2="0" y2="100"/></g></svg>')
    return ''.join(l)

ICONES = {
    'lieu': '<svg viewBox="0 0 24 24"><path d="M12 2a7 7 0 0 0-7 7c0 5 7 13 7 13s7-8 7-13a7 7 0 0 0-7-7zm0 9.5A2.5 2.5 0 1 1 12 6.5a2.5 2.5 0 0 1 0 5z" fill="#fff"/></svg>',
    'tel': '<svg viewBox="0 0 24 24"><path d="M6.6 10.8a15.2 15.2 0 0 0 6.6 6.6l2.2-2.2c.3-.3.7-.4 1-.2 1.1.4 2.3.6 3.6.6.6 0 1 .4 1 1V20c0 .6-.4 1-1 1A17 17 0 0 1 3 4c0-.6.4-1 1-1h3.5c.6 0 1 .4 1 1 0 1.3.2 2.5.6 3.6.1.3 0 .7-.2 1z" fill="#fff"/></svg>',
    'mail': '<svg viewBox="0 0 24 24"><path d="M3 5h18v14H3z" fill="none" stroke="#fff" stroke-width="2"/><path d="M3 6l9 7 9-7" fill="none" stroke="#fff" stroke-width="2"/></svg>',
    'web': '<svg viewBox="0 0 24 24"><g fill="none" stroke="#fff" stroke-width="1.8"><circle cx="12" cy="12" r="9"/><ellipse cx="12" cy="12" rx="4" ry="9"/><path d="M3 12h18M5 7h14M5 17h14"/></g></svg>',
}

MARQUES = {
    'aite': dict(
        logo=A('logo', 'aite-consulting.png'), photo=A('photos', 'blazer.webp'),
        c1='#8E2A8E', c2='#F0921F', c3='#2E8CB2', pied='#43124A', icone='#8E2A8E',
        message='Faites-vous <b>dépister</b>, protégez-vous et protégez les autres. Ensemble, faisons <b>reculer le sida</b>.',
        signature=('Cyrille Donald ABOLO', 'Directeur Général, AITE Consulting'),
        contacts=[('lieu', 'Makepe, Bloc F, Douala'), ('tel', '(+237) 656 80 10 98 · 673 37 33 67'),
                  ('mail', 'info@aite-consulting.com'), ('web', 'www.aite-consulting.com')],
    ),
    'verandah': dict(
        logo=A('verandah', 'logo', 'la-verandah.png'), photo=A('photos', 'boubou.webp'),
        c1='#1F6B3A', c2='#D9AE55', c3='#9E1B2E', pied='#0E3522', icone='#1F6B3A',
        message='La fête, oui. Le risque, non : <b>on se protège</b>, mola. Fais ton <b>dépistage</b> et connais ton statut.',
        signature=('Cyrille Donald ABOLO', 'La Vérandah · Makepe'),
        contacts=[('lieu', 'Makepe, en face de l’église Sainte Monique, Douala'), ('tel', 'Appels et WhatsApp : 656 80 10 98')],
    ),
}

FORMATS = {'carre': (1080, 1080), 'portrait': (1080, 1350), 'story': (1080, 1920)}

def page(m, fmt):
    M = MARQUES[m]; W, H = FORMATS[fmt]
    contacts = ''.join(f'<div class="ct"><span class="ic">{ICONES[i]}</span><span>{t}</span></div>' for i, t in M['contacts'])
    return f'''<!doctype html><html><head><meta charset="utf-8"><style>
{POLICES}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:{W}px;height:{H}px;overflow:hidden}}
body{{position:relative;font-family:'Montserrat',sans-serif;color:#141414;
 background:radial-gradient(120% 80% at 50% 35%,#FFFFFF 0%,#F4F2F2 70%,#E9E6E6 100%)}}
.diag{{position:absolute;left:-60px;top:0;width:{int(W*0.42)}px;height:{ {'carre':250,'portrait':270,'story':420}[fmt] }px;
 background:linear-gradient(to top right,transparent 49.6%,{M['c1']} 49.8%,{M['c1']} 50.4%,transparent 50.6%)}}
.diag2{{position:absolute;left:-60px;top:14px;width:{int(W*0.42)}px;height:{ {'carre':250,'portrait':270,'story':420}[fmt] }px;
 background:linear-gradient(to top right,transparent 49.7%,{M['c2']} 49.85%,{M['c2']} 50.15%,transparent 50.3%)}}
.bande{{position:absolute;left:0;right:0;top:0;height:14px;background:linear-gradient(90deg,{M['c1']} 0 55%,{M['c2']} 55% 80%,{M['c3']} 80%)}}
.logo{{position:absolute;left:44px;top:40px;height:{150 if m=='verandah' else 120}px;background:#fff;border-radius:18px;padding:12px 16px;
 box-shadow:0 6px 22px rgba(0,0,0,.12)}}
.logo img{{height:100%;display:block}}
.globe{{position:absolute;right:-{int(W*0.18)}px;bottom:{int(H*0.12)}px;width:{int(W*0.95)}px;height:{int(W*0.95)}px}}
.haut{{position:absolute;left:0;right:0;top:{ {'carre':44,'portrait':70,'story':230}[fmt] }px;text-align:center}}
.date{{display:inline-flex;align-items:center;gap:26px;font-family:'Oswald';font-weight:700;color:#C8102E;line-height:.95;font-size:46px}}
.date i{{display:block;width:110px;height:3px;background:#C8102E;opacity:.8}}
.date div{{text-align:center}}
.titre{{font-family:'Oswald';font-weight:700;text-transform:uppercase;letter-spacing:.5px;line-height:1.02;margin-top:14px;
 font-size:{ {'carre':60,'portrait':66,'story':74}[fmt] }px;color:#141414}}
.vih{{font-family:'Oswald';font-weight:700;line-height:.95;margin-top:4px;font-size:{ {'carre':150,'portrait':176,'story':196}[fmt] }px;
 background:linear-gradient(90deg,#8E0B1C,#E0192F 45%,#8E0B1C);-webkit-background-clip:text;background-clip:text;color:transparent;
 filter:drop-shadow(0 6px 10px rgba(140,10,28,.18))}}
.ruban{{position:absolute;left:{ {'carre':70,'portrait':80,'story':90}[fmt] }px;bottom:{ {'carre':230,'portrait':300,'story':700}[fmt] }px;
 height:{ {'carre':390,'portrait':470,'story':520}[fmt] }px;transform:rotate(-8deg)}}
.photo{{position:absolute;right:{ {'carre':-10,'portrait':-20,'story':-30}[fmt] }px;bottom:{ {'carre':150,'portrait':175,'story':640}[fmt] }px;
 height:{ {'carre':520,'portrait':640,'story':600}[fmt] }px}}
.photo img{{height:100%;display:block;filter:drop-shadow(-10px 10px 22px rgba(0,0,0,.18))}}
.sig{{position:absolute;right:30px;bottom:{ {'carre':160,'portrait':188,'story':650}[fmt] }px;text-align:right;background:rgba(255,255,255,.92);
 padding:10px 16px;border-radius:12px;border-left:5px solid {M['c2']}}}
.sig b{{display:block;font-size:22px;color:{M['c1']};letter-spacing:.3px}} .sig span{{font-size:17px;color:#555}}
.msg{{position:absolute;left:{ {'carre':330,'portrait':340,'story':70}[fmt] }px;right:{ {'carre':330,'portrait':(400 if m=='verandah' else 330),'story':70}[fmt] }px;
 bottom:{ {'carre':250,'portrait':330,'story':430}[fmt] }px;{'background:#fff;border-radius:22px;padding:30px 34px;box-shadow:0 8px 30px rgba(0,0,0,.08);border-top:6px solid #C8102E;' if fmt=='story' else ''}font-size:{ {'carre':29,'portrait':33,'story':38}[fmt] }px;line-height:1.3;font-weight:600;
 color:#1E1E1E;text-align:center}}
.msg b{{color:#C8102E;font-weight:700}}
.pied{{position:absolute;left:0;right:0;bottom:{ {'carre':0,'portrait':0,'story':260}[fmt] }px;background:#fff;
 border-top:6px solid {M['c1']};padding:{'22px 40px' if fmt=='carre' else '28px 44px'};
 display:grid;grid-template-columns:{'1fr 1fr' if len(M['contacts'])>2 else '1fr'};gap:12px 28px;box-shadow:0 -6px 24px rgba(0,0,0,.08)}}
.ct{{display:flex;align-items:center;gap:14px;font-size:{24 if len(M['contacts'])>2 else 27}px;font-weight:600;color:#2A2A2A}}
.ic{{flex:none;width:44px;height:44px;border-radius:50%;background:{M['icone']};display:grid;place-items:center}}
.ic svg{{width:24px;height:24px}}
.bas{{position:absolute;left:0;right:0;bottom:0;height:260px;background:{M['pied']};display:{'flex' if fmt=='story' else 'none'};
 align-items:flex-start;justify-content:center;padding-top:40px;color:#fff;font-family:'Oswald';font-weight:500;font-size:34px;letter-spacing:1px}}
</style></head><body>
<div class="bande"></div>
{globe()}
<div class="logo"><img src="{b64(M['logo'])}"></div>
<div class="haut">
 <div class="date"><i></i><div>1<sup style="font-size:.55em">er</sup><br>DÉC</div><i></i></div>
 <div class="titre">Journée mondiale<br>de lutte contre le</div>
 <div class="vih">VIH SIDA</div>
</div>
{RUBAN}
<div class="photo"><img src="{b64(M['photo'])}"></div>
<div class="sig"><b>{M['signature'][0]}</b><span>{M['signature'][1]}</span></div>
<div class="msg">{M['message']}</div>
<div class="pied">{contacts}</div>
<div class="bas">ENSEMBLE CONTRE LE VIH</div>
</body></html>'''

def page_verandah(fmt):
    M = MARQUES['verandah']; W, H = FORMATS[fmt]
    rep = json.load(open(A('photos', 'reperes.json')))['boubou']
    D = {'carre': 150, 'portrait': 200, 'story': 240}[fmt]
    k = 0.6 * D / (rep['menton'] - rep['teteHaut'])
    bx, by = D / 2 - rep['visageX'] * k, D * 0.13 - rep['teteHaut'] * k
    t = lambda c, p, s: {'carre': c, 'portrait': p, 'story': s}[fmt]
    contacts = ''.join(f'<div class="ct"><span class="ic">{ICONES[i]}</span><span>{x}</span></div>' for i, x in M['contacts'])
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>
{POLICES}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:{W}px;height:{H}px;overflow:hidden}}
body{{position:relative;font-family:'Montserrat',sans-serif;color:#F6EFE6;
 background:radial-gradient(circle at 18% 22%,rgba(255,176,80,.16) 0 6%,transparent 7%),
  radial-gradient(circle at 84% 14%,rgba(255,205,130,.12) 0 4%,transparent 5%),
  radial-gradient(circle at 76% 58%,rgba(240,110,120,.10) 0 8%,transparent 9%),
  radial-gradient(circle at 10% 70%,rgba(255,170,90,.08) 0 5%,transparent 6%),
  radial-gradient(120% 90% at 50% 40%,#3A1A14 0%,#1A0C08 60%,#0B0504 100%)}}
.cadre{{position:absolute;inset:{t(22,24,24)}px {t(22,24,24)}px {t(22,24,284)}px;border:2px solid rgba(217,174,85,.55);border-radius:26px}}
.col{{position:absolute;left:0;right:0;top:{t(46,60,150)}px;bottom:{t(150,175,460)}px;display:flex;flex-direction:column;align-items:center;text-align:center}}
.logo{{background:#fff;border-radius:16px;padding:8px 14px;height:{t(100,132,150)}px;box-shadow:0 8px 26px rgba(0,0,0,.4)}}
.logo img{{height:100%;display:block}}
.date{{margin-top:{t(18,26,40)}px;display:flex;align-items:center;gap:22px;font-family:'Oswald';font-weight:700;color:#D9AE55;font-size:{t(34,38,46)}px;letter-spacing:3px}}
.date i{{width:90px;height:2px;background:#D9AE55}}
.titre{{margin-top:{t(6,10,16)}px;font-family:'Oswald';font-weight:500;text-transform:uppercase;font-size:{t(44,50,54)}px;line-height:1.05;letter-spacing:1px}}
.vih{{font-family:'Oswald';font-weight:700;font-size:{t(118,156,190)}px;line-height:.98;color:#E3243A;text-shadow:0 0 40px rgba(227,36,58,.35)}}
.milieu{{flex:1;width:100%;display:flex;align-items:center;justify-content:center;gap:{t(30,40,40)}px;padding:0 {t(70,70,60)}px}}
.ruban{{position:static;height:{t(220,330,430)}px;flex:none;transform:rotate(-6deg)}}
.txt{{text-align:left;max-width:{t(560,600,640)}px}}
.acc{{font-family:'Great Vibes';color:#D9AE55;font-size:{t(58,66,80)}px;line-height:1.05}}
.msg{{margin-top:10px;font-size:{t(27,31,37)}px;line-height:1.35;font-weight:400}}
.msg b{{color:#fff;font-weight:700;border-bottom:3px solid #D9AE55}}
.prom{{display:flex;align-items:center;gap:18px;margin-top:{t(6,14,30)}px}}
.med{{width:{D}px;height:{D}px;border-radius:50%;border:6px solid #D9AE55;background:#B32A40 url({b64(M['photo'])}) no-repeat;
 background-size:{894*k:.0f}px auto;background-position:{bx:.0f}px {by:.0f}px;box-shadow:0 10px 30px rgba(0,0,0,.5)}}
.nom{{text-align:left}} .nom b{{display:block;font-size:{t(24,26,30)}px}} .nom span{{font-size:{t(18,20,22)}px;color:#E6D6C4}}
.pied{{position:absolute;left:0;right:0;bottom:{t(0,0,260)}px;height:{t(130,150,170)}px;background:#1F6B3A;border-top:4px solid #D9AE55;
 display:flex;flex-direction:column;justify-content:center;gap:12px;padding:0 50px}}
.ct{{display:flex;align-items:center;gap:14px;font-size:{t(26,28,30)}px;font-weight:600;color:#fff}}
.ic{{flex:none;width:44px;height:44px;border-radius:50%;background:#0E3522;display:grid;place-items:center}}
.ic svg{{width:24px;height:24px}}
.bas{{position:absolute;left:0;right:0;bottom:0;height:260px;background:#0E3522;display:{'flex' if fmt=='story' else 'none'};
 justify-content:center;padding-top:40px;font-family:'Oswald';font-weight:500;font-size:34px;letter-spacing:2px;color:#D9AE55}}
</style></head><body>
<div class="cadre"></div>
<div class="col">
 <div class="logo"><img src="{b64(M['logo'])}"></div>
 <div class="date"><i></i>1<sup style="font-size:.55em;margin-left:-18px">ER</sup>DÉCEMBRE<i></i></div>
 <div class="titre">Journée mondiale de lutte contre le</div>
 <div class="vih">VIH / SIDA</div>
 <div class="milieu">{RUBAN}<div class="txt"><div class="acc">La fête, oui. Le risque, non.</div>
  <div class="msg">Chez nous, on aime l’ambiance, mola, mais <b>on se protège</b>. Fais ton <b>dépistage</b> et connais ton statut.</div></div></div>
 <div class="prom"><div class="med"></div><div class="nom"><b>Cyrille Donald ABOLO</b><span>La Vérandah · Makepe</span></div></div>
</div>
<div class="pied">{contacts}</div>
<div class="bas">ENSEMBLE CONTRE LE VIH</div>
</body></html>"""

if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True); liste = []
    for m in MARQUES:
        for fmt, (W, H) in FORMATS.items():
            nom = f'{"AITE" if m=="aite" else "LA-VERANDAH"}-journee-sida-{fmt}'
            p = os.path.join(out, nom + '.html'); open(p, 'w').write(page_verandah(fmt) if m == 'verandah' else page(m, fmt)); liste.append([p, W, H])
    json.dump(liste, open(os.path.join(out, 'liste.json'), 'w'))
