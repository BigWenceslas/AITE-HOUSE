#!/usr/bin/env python3
"""
build_pdf.py — Génère les PDF du dossier « mairie » d'AITE Consulting à partir des fichiers
Markdown de docs/mairie/.

PDF produits (dans docs/mairie/pdf/) :
  AITE_Proposition_digitalisation_mairie_Odoo.pdf   <- PROPOSITION_DIGITALISATION_ODOO.md
  AITE_Etude_fonctionnement_mairie_Cameroun.pdf     <- ETUDE_FONCTIONNEMENT_MAIRIE_CAMEROUN.md
  AITE_Sources_et_points_a_confirmer.pdf            <- SOURCES.md
  AITE_Dossier_mairie_complet.pdf                   <- les trois, avec une page de garde commune

Utilisation (depuis n'importe quel dossier) :
  python3 docs/mairie/pdf/build/build_pdf.py              # les quatre PDF
  python3 docs/mairie/pdf/build/build_pdf.py etude        # un seul (proposition|etude|sources|complet)
  python3 docs/mairie/pdf/build/build_pdf.py --date 20/01/2027   # autre date de page de garde

Chaîne de rendu :
  1. Markdown -> HTML avec python-markdown (extensions tables, toc, fenced_code, sane_lists).
     Le « Sommaire » écrit à la main dans les .md est remplacé par un sommaire cliquable,
     avec numéros de page ; le titre « # » devient la page de garde.
  2. Typographie française (espaces insécables avant : ; ! ? %, dans « », après n° et art.),
     apostrophe typographique, mise en évidence de chaque « à confirmer » (fond pêche).
  3. Schémas Mermaid : rendus en SVG par mermaid.js (node_modules/mermaid, installé avec
     mermaid-cli par « npm install » dans ce dossier) dans Chromium, polices AITE préchargées,
     pour que les libellés soient mesurés avec la police imprimée (mmdc les rognait) ; résultat
     mis en cache dans cache/ (clé = code + thème). Repli : mermaid-cli (mmdc) ; à défaut,
     mermaid.js dans la page ; à défaut encore, le code reste dans un encadré. Un schéma très
     large (plus de 1300 px et plus de 1,5 fois plus large que haut) est placé sur une page
     A4 paysage, avec les titres qui le précèdent.
  4. PDF A4 par Chromium (Playwright pour Node, installation globale) via render.js :
     en-tête et pied de page « page X / Y », signets, liens internes. Deux passes : la
     première sert à lire la page de chaque titre (destinations nommées du PDF) pour
     numéroter le sommaire ; la page de garde est rendue à part, pleine page sans pied,
     puis substituée à la page 1 avec pypdf.

Fichiers : style.css (feuille d'impression), render.js (Chromium), assets/ (logo et polices
de la charte AITE, licence OFL), cache/ (SVG des schémas), out/ (HTML intermédiaires).
Prérequis : python3 -m pip install markdown pypdf ; Node 18+ avec Playwright et Chromium ;
facultatif : (cd docs/mairie/pdf/build && PUPPETEER_SKIP_DOWNLOAD=1 npm install).
"""
import argparse
import base64
import hashlib
import html
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

import markdown
from markdown.extensions.toc import slugify  # ids ASCII : destinations PDF fiables
from pypdf import PdfReader, PdfWriter
from pypdf.generic import NameObject

BUILD = os.path.dirname(os.path.abspath(__file__))
PDF_DIR = os.path.dirname(BUILD)
SRC_DIR = os.path.dirname(PDF_DIR)
OUT = os.path.join(BUILD, "out")
CACHE = os.path.join(BUILD, "cache")
ASSETS = os.path.join(BUILD, "assets")
FONTS = os.path.join(ASSETS, "fonts")

DOCS = {
    "proposition": {
        "md": "PROPOSITION_DIGITALISATION_ODOO.md",
        "pdf": "AITE_Proposition_digitalisation_mairie_Odoo.pdf",
        "kicker": "Proposition",
        "cover_title": "Digitaliser une mairie camerounaise avec Odoo 18",
        "short": "Proposition de digitalisation avec Odoo 18",
        "desc": "Architecture, processus → Odoo, modules, lots, charges, risques, questions au client",
        "toc_depth": 3,
    },
    "etude": {
        "md": "ETUDE_FONCTIONNEMENT_MAIRIE_CAMEROUN.md",
        "pdf": "AITE_Etude_fonctionnement_mairie_Cameroun.pdf",
        "kicker": "Étude préalable",
        "cover_title": "Comment fonctionne une mairie au Cameroun",
        "short": "Étude du fonctionnement d’une mairie",
        "desc": "Institutions, finances, état civil, urbanisme, domaine, marchés, personnel, numérique",
        "toc_depth": 3,
    },
    "sources": {
        "md": "SOURCES.md",
        "pdf": "AITE_Sources_et_points_a_confirmer.pdf",
        "kicker": "Sources",
        "cover_title": "Bibliographie commune et points à confirmer",
        "short": "Sources et points à confirmer",
        "desc": "305 sources avec leur niveau de preuve, points à confirmer, textes primaires",
        "toc_depth": 2,
    },
}
COMPLET = {
    "pdf": "AITE_Dossier_mairie_complet.pdf",
    "kicker": "Dossier d’avant-vente",
    "cover_title": "Digitalisation d’une mairie camerounaise avec Odoo 18",
    "short": "Dossier mairie — Odoo 18",
    "parts": ["proposition", "etude", "sources"],
}

MERMAID_THEME = {
    "theme": "base",
    "fontFamily": "IBM Plex Sans, sans-serif",
    "themeVariables": {
        "fontFamily": "IBM Plex Sans, sans-serif",
        "fontSize": "14px",
        "primaryColor": "#F6ECF6",
        "primaryBorderColor": "#8E2A8E",
        "primaryTextColor": "#1C1620",
        "secondaryColor": "#E8F2F7",
        "tertiaryColor": "#FDF1E2",
        "lineColor": "#6E6675",
        "textColor": "#1C1620",
        "clusterBkg": "#FAF8FB",
        "clusterBorder": "#C9B3C9",
        "edgeLabelBackground": "#FFFFFF",
        "actorBkg": "#F6ECF6",
        "actorBorder": "#8E2A8E",
        "actorTextColor": "#1C1620",
        "signalColor": "#3F3A45",
        "signalTextColor": "#1C1620",
        "noteBkgColor": "#FDF1E2",
        "noteBorderColor": "#F0921F",
        "noteTextColor": "#7A5A34",
        "activationBkgColor": "#E8F2F7",
    },
    "flowchart": {"htmlLabels": True, "curve": "basis", "padding": 8, "nodeSpacing": 20,
                  "rankSpacing": 30, "wrappingWidth": 160},
    "sequence": {"useMaxWidth": True, "wrap": True, "messageFontSize": 13, "actorFontSize": 13},
}

# Plages Unicode des sous-ensembles « latin » et « latin-ext » des polices (fontsource).
RANGE_LATIN = ("U+0000-00FF, U+0131, U+0152-0153, U+02BB-02BC, U+02C6, U+02DA, U+02DC, U+0304, "
               "U+0308, U+0329, U+2000-206F, U+20AC, U+2122, U+2191, U+2193, U+2212, U+2215, "
               "U+FEFF, U+FFFD")
RANGE_LATIN_EXT = ("U+0100-02BA, U+02BD-02C5, U+02C7-02CC, U+02CE-02D7, U+02DD-02FF, U+0304, "
                   "U+0308, U+0329, U+1D00-1DBF, U+1E00-1E9F, U+1EF2-1EFF, U+2020, U+20A0-20AB, "
                   "U+20AD-20C0, U+2113, U+2C60-2C7F, U+A720-A7FF")


# --------------------------------------------------------------------------- polices

def font_faces(url_prefix=None, data_uri=False, only=None, display="block"):
    """Règles @font-face pour Space Grotesk et IBM Plex Sans (fichiers de la charte AITE).
    display="swap" pour l'en-tête et le pied de page : avec "block", Chromium peut imprimer
    le texte invisible si la police n'est pas encore prête."""
    out = []
    for fn in sorted(os.listdir(FONTS)):
        m = re.match(r"(space-grotesk|ibm-plex-sans)-(latin|latin-ext)-(\d{3})-(normal|italic)\.woff2$", fn)
        if not m:
            continue
        fam = "Space Grotesk" if m.group(1) == "space-grotesk" else "IBM Plex Sans"
        if only and (fam, m.group(3), m.group(4)) not in only:
            continue
        if data_uri:
            with open(os.path.join(FONTS, fn), "rb") as fh:
                src = "data:font/woff2;base64," + base64.b64encode(fh.read()).decode()
        else:
            src = url_prefix + fn
        rng = RANGE_LATIN if m.group(2) == "latin" else RANGE_LATIN_EXT
        out.append("@font-face{font-family:'%s';font-style:%s;font-weight:%s;font-display:%s;"
                   "src:url(%s) format('woff2');unicode-range:%s}"
                   % (fam, m.group(4), m.group(3), display, src, rng))
    return "\n".join(out)


# --------------------------------------------------------------------------- schémas Mermaid

def find_chromium():
    for p in (os.environ.get("CHROMIUM_PATH"), "/opt/pw-browsers/chromium"):
        if p and os.path.exists(p):
            return p
    return shutil.which("chromium") or shutil.which("chromium-browser") or shutil.which("google-chrome")


def render_mermaid(code, idx):
    """Renvoie (mode, contenu) : ('svg', svg) | ('js', code) | ('code', code)."""
    os.makedirs(CACHE, exist_ok=True)
    key = hashlib.sha256((json.dumps(MERMAID_THEME, sort_keys=True) + code).encode()).hexdigest()[:16]
    cached = os.path.join(CACHE, key + ".svg")
    mermaid_js = os.path.join(BUILD, "node_modules", "mermaid", "dist", "mermaid.min.js")
    # 1) mermaid.js (version livrée avec mermaid-cli) dans Chromium, polices AITE préchargées :
    #    le texte est mesuré avec la police réellement imprimée.
    if not os.path.exists(cached) and os.path.exists(mermaid_js):
        os.makedirs(OUT, exist_ok=True)
        with open(os.path.join(OUT, "fonts.css"), "w", encoding="utf-8") as fh:
            fh.write(font_faces(url_prefix="../assets/fonts/"))
        page = os.path.join(OUT, "mermaid.html")
        with open(page, "w", encoding="utf-8") as fh:
            fh.write('<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8">'
                     '<link rel="stylesheet" href="fonts.css">'
                     '<script src="../node_modules/mermaid/dist/mermaid.min.js"></script></head>'
                     '<body style="font-family:\'IBM Plex Sans\'"><script>(async()=>{'
                     'await Promise.all([document.fonts.load("14px \'IBM Plex Sans\'"),'
                     'document.fonts.load("600 14px \'IBM Plex Sans\'")]);'
                     'document.body.setAttribute("data-ready","1")})();</script></body></html>')
        try:
            node_render([{"mermaid": True, "html": page, "code": code, "config": MERMAID_THEME,
                          "id": "schema-" + key, "out": cached}])
        except Exception as exc:
            print("  rendu mermaid.js en échec :", exc, file=sys.stderr)
    # 2) repli : mermaid-cli (mmdc). Il mesure le texte avant le chargement des polices AITE,
    #    d'où des libellés parfois rognés : à n'utiliser que si le rendu 1 échoue.
    if not os.path.exists(cached):
        mmdc = os.path.join(BUILD, "node_modules", ".bin", "mmdc")
        chrome = find_chromium()
        if os.path.exists(mmdc) and chrome:
            with tempfile.TemporaryDirectory() as td:
                src = os.path.join(td, "in.mmd")
                with open(src, "w", encoding="utf-8") as fh:
                    fh.write(code)
                with open(os.path.join(td, "cfg.json"), "w") as fh:
                    json.dump(MERMAID_THEME, fh)
                with open(os.path.join(td, "pp.json"), "w") as fh:
                    json.dump({"executablePath": chrome, "args": ["--no-sandbox"]}, fh)
                with open(os.path.join(td, "fonts.css"), "w") as fh:
                    fh.write(font_faces(data_uri=True, only={("IBM Plex Sans", "400", "normal"),
                                                             ("IBM Plex Sans", "600", "normal")}))
                cmd = [mmdc, "-i", src, "-o", cached, "-c", os.path.join(td, "cfg.json"),
                       "-p", os.path.join(td, "pp.json"), "-C", os.path.join(td, "fonts.css"),
                       "-b", "white", "-I", "schema-" + key, "-q"]
                try:
                    subprocess.run(cmd, check=True, timeout=180, capture_output=True)
                except Exception as exc:  # repli plus bas
                    print("  mermaid-cli indisponible ou en échec :", exc, file=sys.stderr)
                    if os.path.exists(cached):
                        os.remove(cached)
    if os.path.exists(cached):
        with open(cached, encoding="utf-8") as fh:
            svg = fh.read()
        svg = re.sub(r"^<\?xml[^>]*>\s*", "", svg)
        return "svg", svg
    if os.path.exists(os.path.join(BUILD, "node_modules", "mermaid", "dist", "mermaid.min.js")):
        return "js", code
    return "code", code


# --------------------------------------------------------------------------- Markdown -> HTML

SKIP_TAGS = {"pre", "code", "svg", "style", "script", "title"}


def transform_text(seg, mark=True):
    """Typographie française et mise en évidence des « à confirmer » sur un segment de texte."""
    s = seg.replace("'", "’")
    s = re.sub(r"« ", "«\u00a0", s)
    s = re.sub(r" »", "\u00a0»", s)
    s = re.sub(r" :(?=\s|$|<)", "\u00a0:", s)
    s = re.sub(r" ([;!?%])", "\u202f\\1", s)
    s = re.sub(r"\b(n°|art\.|§) ", "\\1\u00a0", s)
    s = re.sub(r"(\d) (?=\d{3}\b)", "\\1\u202f", s)
    s = re.sub(r"(\d) ([–→]) (?=\d)", "\\1\u202f\\2\u202f", s)
    if mark:
        s = re.sub(r"([àÀ] confirmer)", r'<mark class="aconf">\1</mark>', s)
    return s


def process_text_nodes(h):
    parts = re.split(r"(<[^>]+>)", h)
    stack = []
    out = []
    in_heading = False
    for p in parts:
        if p.startswith("<"):
            m = re.match(r"<(/?)([a-zA-Z0-9]+)", p)
            if m:
                tag = m.group(2).lower()
                if tag in ("h1", "h2", "h3", "h4"):
                    in_heading = not m.group(1)
                if tag in SKIP_TAGS and not p.endswith("/>"):
                    if m.group(1):
                        if tag in stack:
                            stack.remove(tag)
                    else:
                        stack.append(tag)
            out.append(p)
        elif stack == ["code"] and p:
            # code en ligne : points de coupure après _ . / (colonnes étroites des tableaux)
            out.append(re.sub(r"([_./])(?=[^\s])", "\\1<wbr>", p))
        elif stack or not p:
            out.append(p)
        else:
            out.append(transform_text(p, mark=not in_heading))  # pas de surlignage dans les titres
    return "".join(out)


def classify_tables(h):
    def repl(m):
        tbl = m.group(0)
        thead = re.search(r"<thead>(.*?)</thead>", tbl, re.S)
        ncols = len(re.findall(r"<th[ >]", thead.group(1))) if thead else 0
        first = re.search(r"<th[^>]*>(.*?)</th>", tbl, re.S)
        cls = ""
        if ncols == 6 and first and re.sub("<[^>]+>", "", first.group(1)).strip() == "n":
            cls = "t-biblio"
        elif ncols >= 5:
            cls = "t-wide"
        return tbl.replace("<table>", '<table class="%s">' % cls, 1) if cls else tbl
    return re.sub(r"<table>.*?</table>", repl, h, flags=re.S)


def strip_md(text):
    """Retire le titre « # » et le sommaire écrit à la main ; renvoie (titre, texte)."""
    lines = text.split("\n")
    title = ""
    if lines and lines[0].startswith("# "):
        title = lines[0][2:].strip()
        lines = lines[1:]
    out, skip = [], False
    for i, ln in enumerate(lines):
        if re.match(r"^##\s+Sommaire\s*$", ln):
            skip = True
            # retire aussi le filet « --- » qui précède le sommaire
            while out and out[-1].strip() in ("", "---"):
                out.pop()
            continue
        if skip:
            if ln.startswith("## "):
                skip = False
                while out and out[-1].strip() in ("",):
                    out.pop()
                out.append("")
                out.append("---")
                out.append("")
            else:
                continue
        out.append(ln)
    return title, "\n".join(out)


def md_to_html(key):
    cfg = DOCS[key]
    with open(os.path.join(SRC_DIR, cfg["md"]), encoding="utf-8") as fh:
        text = fh.read()
    title, text = strip_md(text)

    schemas = []

    def grab(m):
        schemas.append(m.group(1))
        return "\n\n@@SCHEMA%d@@\n\n" % (len(schemas) - 1)
    text = re.sub(r"^```mermaid\s*\n(.*?)\n```\s*$", grab, text, flags=re.S | re.M)

    prefix = key[0] + "-"
    md = markdown.Markdown(
        extensions=["tables", "toc", "fenced_code", "sane_lists"],
        extension_configs={"toc": {"slugify": lambda v, sep: prefix + slugify(v, sep),
                                   "toc_depth": "2-4"}},
    )
    h = md.convert(text)
    h = process_text_nodes(h)
    h = classify_tables(h)

    uses_js = False
    for i, code in enumerate(schemas):
        mode, content = render_mermaid(code, i)
        if mode == "svg":
            vb = re.search(r'viewBox="[-0-9.]+ [-0-9.]+ ([0-9.]+) ([0-9.]+)"', content)
            w, hh = (float(vb.group(1)), float(vb.group(2))) if vb else (0, 1)
            if w > 1300 and w / hh > 1.5:
                # schéma très large : page A4 paysage dédiée, avec les titres qui le précèdent
                fig = '<figure class="schema paysage-fig">%s</figure>' % content
                pat = r"((?:<h[2-4][^>\n]*>[^\n]*?</h[2-4]>\s*)*)<p>@@SCHEMA%d@@</p>" % i
                h = re.sub(pat, lambda m: '<div class="paysage">%s%s</div>' % (m.group(1), fig), h)
                continue
            fig = '<figure class="schema">%s</figure>' % content
        elif mode == "js":
            uses_js = True
            fig = '<figure class="schema"><pre class="mermaid-src">%s</pre></figure>' % html.escape(content)
        else:
            fig = ('<figure class="schema code"><pre><code>%s</code></pre>'
                   '<figcaption>Schéma Mermaid (code source, rendu indisponible)</figcaption></figure>'
                   % html.escape(content))
        h = re.sub(r"<p>@@SCHEMA%d@@</p>" % i, lambda _m: fig, h)
    return title, h, uses_js


def headings(h, depth):
    """Liste (niveau, id, texte) des titres h2..h<depth> du HTML."""
    res = []
    for m in re.finditer(r'<h([2-4]) id="([^"]+)">(.*?)</h\1>', h, re.S):
        lvl = int(m.group(1))
        if lvl <= depth:
            txt = re.sub(r"<[^>]+>", "", m.group(3))
            res.append((lvl, m.group(2), txt))
    return res


def toc_html(entries, pages=None):
    """entries : (classe, id, texte). pages : {id: n} (sinon « 00 » pour la première passe)."""
    items = []
    for cls, hid, txt in entries:
        pg = str(pages.get(hid, "")) if pages else "00"
        items.append('<li class="%s"><a href="#%s"><span class="t">%s</span><span class="dots"></span>'
                     '<span class="pg">%s</span></a></li>' % (cls, hid, txt, pg))
    return ('<nav class="toc"><h2 class="toc-title" id="sommaire">Sommaire</h2><ol>%s</ol>'
            '<p class="toc-legend">Les intitulés sont cliquables. Les points '
            '<mark class="aconf">à confirmer</mark> sont surlignés dans tout le document.</p></nav>'
            % "".join(items))


# --------------------------------------------------------------------------- gabarits

IDENTITE = ("AITE Consulting — Makepe Bloc F, Douala, Cameroun · RCCM RC/DLA/2019/B/1043 · "
            "(+237) 656 80 10 98 · info@aite-consulting.com · www.aite-consulting.com")


def cover_html(meta, date, current=None):
    logo = "../assets/aite-logo.jpg"
    rows = []
    for i, k in enumerate(["proposition", "etude", "sources"], 1):
        d = DOCS[k]
        mark = " — <em>ce document</em>" if current == k else ""
        rows.append('<li><span class="num">%d</span><div><div>%s%s</div><div class="desc">%s</div></div></li>'
                    % (i, html.escape(d["short"]), mark, html.escape(d["desc"])))
    label = "Contenu du dossier" if current is None else "Le dossier comprend"
    return f"""
<section class="cover">
  <div class="cover-band">
    <div class="ring1"></div><div class="ring2"></div>
    <div class="cover-logo"><img src="{logo}" alt="AITE Consulting"></div>
    <div class="cover-signature">Transformation digitale</div>
    <div class="cover-kicker">{html.escape(meta['kicker'])}</div>
    <h1>{html.escape(meta['cover_title'])}</h1>
    <div class="cover-sub">Commune cliente&nbsp;: à préciser</div>
  </div>
  <div class="cover-body">
    <div class="cover-cards">
      <div class="cover-card"><div class="lbl">Date</div><div class="val">{date}</div></div>
      <div class="cover-card"><div class="lbl">Émetteur</div><div class="val">AITE Consulting, Douala</div></div>
      <div class="cover-card"><div class="lbl">Statut</div><div class="val">Document de travail</div></div>
    </div>
    <div class="cover-contents"><div class="lbl">{label}</div><ol>{''.join(rows)}</ol></div>
    <div class="cover-note"><strong>Document de travail — AITE Consulting.</strong> Aucun prix n’y figure.
      Les points <mark class="aconf">à confirmer</mark> sont surlignés&nbsp;; ils doivent être levés avant
      tout cahier des charges ou paramétrage.</div>
  </div>
  <div class="cover-foot"><div class="rule"></div>{html.escape(IDENTITE)}</div>
</section>"""


def header_footer(short, date):
    ff = font_faces(data_uri=True, display="swap",
                    only={("IBM Plex Sans", "400", "normal"), ("IBM Plex Sans", "600", "normal")})
    base = ("<style>%s .hf{font-family:'IBM Plex Sans',sans-serif;font-size:7.5pt;color:#A39BAA;width:100%%;"
            "margin:0 16mm;display:flex;justify-content:space-between;align-items:flex-end;"
            "-webkit-print-color-adjust:exact;letter-spacing:.03em}"
            ".hf b{color:#8E2A8E;font-weight:600}</style>" % ff)
    header = (base + '<div class="hf" style="border-bottom:0.5pt solid #E7E3EC;padding-bottom:3pt">'
              '<span><b>AITE Consulting</b> · %s</span><span>Document de travail · %s</span></div>'
              % (html.escape(short), date))
    footer = (base + '<div class="hf" style="border-top:0.5pt solid #E7E3EC;padding-top:3pt">'
              '<span>AITE Consulting — Makepe Bloc F, Douala, Cameroun · www.aite-consulting.com</span>'
              '<span>page <b class="pageNumber"></b> / <span class="totalPages"></span></span></div>')
    return header, footer


def page_html(title, body, uses_js):
    js = ""
    if uses_js:
        js = ('<script src="../node_modules/mermaid/dist/mermaid.min.js"></script>'
              "<script>mermaid.initialize(Object.assign({startOnLoad:false}, %s));</script>"
              % json.dumps(MERMAID_THEME))
    ready = """<script>
(async () => {
  try { await document.fonts.ready; } catch (e) {}
  if (window.mermaid) {
    document.querySelectorAll('pre.mermaid-src').forEach(p => p.classList.add('mermaid'));
    try { await mermaid.run({ querySelector: 'pre.mermaid' }); } catch (e) { console.error(e); }
  }
  document.body.setAttribute('data-ready', '1');
})();
</script>"""
    return f"""<!DOCTYPE html>
<html lang="fr"><head><meta charset="utf-8">
<title>{html.escape(title)}</title>
<link rel="stylesheet" href="fonts.css">
<link rel="stylesheet" href="../style.css">
{js}
</head><body>
{body}
{ready}
</body></html>"""


# --------------------------------------------------------------------------- PDF

def node_render(tasks):
    job = os.path.join(OUT, "job.json")
    with open(job, "w", encoding="utf-8") as fh:
        json.dump({"tasks": tasks}, fh)
    subprocess.run(["node", os.path.join(BUILD, "render.js"), job], check=True)


def dest_pages(pdf_path):
    r = PdfReader(pdf_path)
    idx = {p.indirect_reference.idnum: i + 1 for i, p in enumerate(r.pages)}
    pages = {}
    for name, d in r.named_destinations.items():
        try:
            pages[str(name).lstrip("/")] = idx[d.page.idnum]
        except Exception:
            pass
    return pages


def replace_cover(full_pdf, cover_pdf, out_pdf, title, subject, entries=()):
    """Substitue la page de garde pleine page à la page 1, ajoute métadonnées et signets."""
    pages = dest_pages(full_pdf)
    w = PdfWriter(clone_from=full_pdf)
    cov = PdfReader(cover_pdf).pages[0]
    tmp = w.add_page(cov)
    p0 = w.pages[0]
    # références indirectes (raw_get) : le flux de contenu reste un objet indirect valide
    p0[NameObject("/Contents")] = tmp.raw_get("/Contents")
    p0[NameObject("/Resources")] = tmp.raw_get("/Resources")
    if "/Annots" in p0:
        del p0["/Annots"]
    w.remove_page(len(w.pages) - 1)
    # Signets (Chromium n'en produit pas sans PDF balisé) : niveaux 1 et 2 du sommaire
    w.add_outline_item("Page de garde", 0)
    w.add_outline_item("Sommaire", pages.get("sommaire", 2) - 1)  # le sommaire suit la page de garde
    parent = None
    top = "part" if any(c == "part" for c, _, _ in entries) else "l2"
    for cls, hid, txt in entries:
        if hid not in pages:
            continue
        label = html.unescape(txt)
        if cls == top:
            parent = w.add_outline_item(label, pages[hid] - 1)
        else:
            w.add_outline_item(label, pages[hid] - 1, parent=parent)
    w.page_mode = "/UseOutlines"
    w.add_metadata({"/Title": title, "/Author": "AITE Consulting", "/Subject": subject,
                    "/Keywords": "mairie, commune, Cameroun, Odoo 18, digitalisation, AITE Consulting"})
    with open(out_pdf, "wb") as fh:
        w.write(fh)


def build(name, date):
    os.makedirs(OUT, exist_ok=True)
    if name == "complet":
        meta = COMPLET
        body_parts, entries, uses_js = [], [], False
        for i, k in enumerate(meta["parts"], 1):
            title, h, js = md_to_html(k)
            uses_js |= js
            pid = "partie-%d" % i
            body_parts.append('<div class="part-head" id="%s"><div class="ring"></div><div class="k">Partie %d · %s</div>'
                              '<h1>%s</h1></div>%s' % (pid, i, html.escape(DOCS[k]["kicker"]),
                                                       html.escape(title), h))
            entries.append(("part", pid, "Partie %d — %s" % (i, html.escape(title))))
            entries += [("l%d" % lvl, hid, txt) for lvl, hid, txt in headings(h, 2)]
        content = "".join(body_parts)
        pdf_title = "Dossier mairie — Digitalisation d’une mairie camerounaise avec Odoo 18 — AITE Consulting"
        current = None
    else:
        meta = DOCS[name]
        title, h, uses_js = md_to_html(name)
        entries = [("l%d" % lvl, hid, txt) for lvl, hid, txt in headings(h, meta["toc_depth"])]
        content = '<h1 class="doc-title">%s</h1>%s' % (html.escape(title), h)
        pdf_title = "%s — AITE Consulting" % title
        current = name

    with open(os.path.join(OUT, "fonts.css"), "w", encoding="utf-8") as fh:
        fh.write(font_faces(url_prefix="../assets/fonts/"))
    header, footer = header_footer(meta["short"], date)
    margin = {"top": "19mm", "bottom": "17mm", "left": "16mm", "right": "16mm"}
    stem = os.path.splitext(meta["pdf"])[0]
    html_path = os.path.join(OUT, stem + ".html")
    final_pdf = os.path.join(PDF_DIR, meta["pdf"])
    pass1 = os.path.join(OUT, stem + ".pass1.pdf")
    pass2 = os.path.join(OUT, stem + ".pass2.pdf")
    cover_pdf = os.path.join(OUT, stem + ".cover.pdf")

    def write(pages):
        body = cover_html(meta, date, current) + toc_html(entries, pages) + '<main>%s</main>' % content
        with open(html_path, "w", encoding="utf-8") as fh:
            fh.write(page_html(pdf_title, body, uses_js))

    write(None)
    node_render([{"html": html_path, "pdf": pass1, "header": header, "footer": footer, "margin": margin}])
    pages = dest_pages(pass1)
    missing = [e for e in entries if e[1] not in pages]
    if missing:
        print("  attention : %d titre(s) sans numéro de page" % len(missing), file=sys.stderr)
    write(pages)
    node_render([{"html": html_path, "pdf": pass2, "header": header, "footer": footer, "margin": margin},
                 {"html": html_path, "pdf": cover_pdf, "cover": True}])
    if len(PdfReader(pass2).pages) != len(PdfReader(pass1).pages):
        print("  attention : le nombre de pages a changé entre les deux passes", file=sys.stderr)
    replace_cover(pass2, cover_pdf, final_pdf, pdf_title, meta["cover_title"], entries)
    n = len(PdfReader(final_pdf).pages)
    print("=> %s : %d pages, %.0f Ko" % (meta["pdf"], n, os.path.getsize(final_pdf) / 1024))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    ap.add_argument("docs", nargs="*", metavar="doc",
                    help="proposition | etude | sources | complet (par défaut : les quatre)")
    ap.add_argument("--date", default="15/12/2026", help="date de la page de garde (JJ/MM/AAAA)")
    a = ap.parse_args()
    tous = ["proposition", "etude", "sources", "complet"]
    for d in a.docs:
        if d not in tous:
            ap.error("document inconnu : %s (choix : %s)" % (d, ", ".join(tous)))
    for d in (a.docs or tous):
        print("Construction :", d)
        build(d, a.date)


if __name__ == "__main__":
    main()
