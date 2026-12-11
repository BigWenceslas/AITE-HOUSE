// Tournage sur l'écran réel d'une base de TEST (liste blanche REEL_BASES_TEST) : connexion, masquage, curseur visible,
// légendes, anneau de désignation, enregistrement par screencast CDP et captures pour le guide.
//
// Identifiants : variables OD_URL, OD_LOGIN, OD_PASS, jamais écrites dans un fichier.
// Refuse toute adresse absente de REEL_BASES_TEST (jamais une base de production).
// Masquage : les noms des vrais salariés et des utilisateurs sont lus dans la session (mémoire du
// navigateur seulement) et remplacés à l'écran par « Salarié n°id » / « Gestionnaire paie » avant
// l'affichage ; les photos des vrais salariés sont floutées. Les salariés fictifs (nom « DEMO … »)
// restent lisibles.
'use strict';
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');

// Liste blanche des copies de test, séparées par des virgules (ex. https://client-test.odoo.com).
const BASES_TEST = (process.env.REEL_BASES_TEST || '').split(',').map(x => x.trim().replace(/\/+$/, '')).filter(Boolean);
const LARGEUR = 1440, HAUTEUR = 810, ECHELLE = 4 / 3;   // 1920 × 1080 en sortie
const POLICES = process.env.REEL_POLICES || path.resolve(__dirname, '../../../livrables/avenant/fonts');

function url() {
  const u = (process.env.OD_URL || BASES_TEST[0] || '').replace(/\/+$/, '');
  if (!BASES_TEST.includes(u)) throw new Error('Base refusée (copie de test uniquement) : ' + u);
  return u;
}

const pause = ms => new Promise(r => setTimeout(r, ms));

// ------------------------------------------------------------------ script injecté --
function scriptPage() {
  const police = f => 'data:font/woff2;base64,' + fs.readFileSync(path.join(POLICES, f)).toString('base64');
  const polices = { titre: police('space-grotesk-latin-700-normal.woff2'), texte: police('ibm-plex-sans-latin-500-normal.woff2') };
  return 'window.__REEL_POLICES = ' + JSON.stringify(polices) + ';\n' + fs.readFileSync(path.join(__dirname, 'page.js'), 'utf8');
}

// -------------------------------------------------------------------- session --
class Session {
  constructor(page, ctx, browser) { this.page = page; this.ctx = ctx; this.browser = browser; this.x = LARGEUR / 2; this.y = HAUTEUR / 2; }

  static async ouvrir({ echelle = ECHELLE } = {}) {
    if (!process.env.OD_LOGIN || !process.env.OD_PASS) throw new Error('OD_LOGIN et OD_PASS requis');
    const proxy = process.env.HTTPS_PROXY || process.env.https_proxy;
    // Facteur d'échelle forcé (et non émulé) : le screencast rend alors des images 1920 × 1080 nettes.
    const browser = await chromium.launch({ proxy: proxy ? { server: proxy } : undefined,
      args: ['--font-render-hinting=none', '--force-device-scale-factor=' + echelle, `--window-size=${LARGEUR},${HAUTEUR}`] });
    const ctx = await browser.newContext({ viewport: null, locale: 'fr-FR', timezoneId: 'Africa/Douala' });
    await ctx.addInitScript({ content: scriptPage() });
    const page = await ctx.newPage();
    page.setDefaultTimeout(45000);
    const s = new Session(page, ctx, browser);
    await s.connexion();
    return s;
  }

  async connexion() {
    const p = this.page;
    await p.goto(url() + '/web/login', { waitUntil: 'domcontentloaded' });
    await p.fill('form.oe_login_form input[name="login"]', process.env.OD_LOGIN);
    await p.fill('form.oe_login_form input[name="password"]', process.env.OD_PASS);
    await Promise.all([p.waitForURL(/\/odoo/, { timeout: 60000 }), p.click('form.oe_login_form button[type="submit"]')]);
    await this.chargerMasque();
  }

  async rpc(model, method, args = [], kwargs = {}) {
    return this.page.evaluate(async ([model, method, args, kwargs]) => {
      const r = await fetch('/web/dataset/call_kw/' + model + '/' + method, { method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ jsonrpc: '2.0', method: 'call', params: { model, method, args, kwargs } }) });
      const j = await r.json(); if (j.error) throw new Error(JSON.stringify(j.error.data && j.error.data.message || j.error));
      return j.result;
    }, [model, method, args, kwargs]);
  }

  // Les noms réels ne quittent pas le navigateur : ils sont lus et rangés dans sessionStorage.
  async chargerMasque() {
    await this.page.evaluate(async () => {
      const appel = async (model, domain, fields) => {
        const r = await fetch('/web/dataset/call_kw/' + model + '/search_read', { method: 'POST', headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ jsonrpc: '2.0', method: 'call', params: { model, method: 'search_read', args: [domain],
            kwargs: { fields, context: { active_test: false } } } }) });
        return (await r.json()).result || [];
      };
      const emp = await appel('hr.employee', [['name', 'not ilike', 'DEMO ']], ['id', 'name', 'work_contact_id']);
      const usr = await appel('res.users', [['share', '=', false]], ['id', 'name', 'login']);
      const demo = await appel('hr.employee', [['name', 'ilike', 'DEMO ']], ['id']);
      const regles = [];
      const COURANTS = /^(test|tests|admin|administrator|administrateur|administration|demo|démo|stagiaire|bureau|public|portal|odoobot|user|utilisateur|dg|rh|paie|comptable|comptabilité|comptabilite|compta|technique|technicien|direction|directeur|directrice|informatique|travaux|logistique|chantier|magasin|achat|achats|vente|ventes|service|services|secrétariat|secretariat|accueil|caisse|finance|finances|qhse|sécurité|securite|support|contact|info|gestion|manager|responsable|employé|employe|salarié|salarie|commercial|projet|projets|stock|atelier|maintenance|ressources|humaines|juridique|qualité|qualite)$/i;
      const ajouter = (nom, r) => {
        if (!nom || nom.length < 4 || /^demo /i.test(nom) || COURANTS.test(nom.trim())) return;
        regles.push([nom, r]);
        const mots = nom.trim().split(/\s+/);
        if (mots.length >= 2) regles.push([mots.slice().reverse().join(' '), r]);   // « Prénom NOM » / « NOM Prénom »
      };
      // Les utilisateurs d'abord : leur nom vaut « Gestionnaire paie » même s'ils ont aussi une fiche salarié.
      for (const u of usr) { ajouter(u.name, 'Gestionnaire paie'); if (u.login && u.login.includes('@')) regles.push([u.login, 'gestionnaire@exemple.cm']); }
      const vus = new Set(regles.map(r => r[0].toLowerCase()));
      for (const e of emp) if (!vus.has((e.name || '').toLowerCase())) ajouter(e.name, 'Salarié n°' + e.id);
      regles.sort((a, b) => b[0].length - a[0].length);   // stable : à longueur égale, l'utilisateur reste devant
      sessionStorage.setItem('reel-noms', JSON.stringify(regles));
      sessionStorage.setItem('reel-ids-demo', JSON.stringify(demo.map(d => d.id)));
    });
    // Recharge pour appliquer le masque dès le premier affichage.
    await this.page.reload({ waitUntil: 'domcontentloaded' });
    await this.attendre();
  }

  async rafraichirIdsDemo() {
    await this.page.evaluate(async () => {
      const r = await fetch('/web/dataset/call_kw/hr.employee/search_read', { method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ jsonrpc: '2.0', method: 'call', params: { model: 'hr.employee', method: 'search_read',
          args: [[['name', 'ilike', 'DEMO ']]], kwargs: { fields: ['id'], context: { active_test: false } } } }) });
      sessionStorage.setItem('reel-ids-demo', JSON.stringify(((await r.json()).result || []).map(d => d.id)));
    });
  }

  // Odoo a fini : plus de requête en cours ni d'écran de chargement.
  async attendre(min = 300) {
    const p = this.page;
    await pause(min);
    try { await p.waitForLoadState('domcontentloaded', { timeout: 30000 }); } catch (e) {}
    try {
      await p.waitForFunction(() => (window.__reelEnCours || 0) === 0 && performance.now() - (window.__reelFin || 0) > 250 &&
        !document.querySelector('.o_loading_indicator, .o_blockUI'), null, { timeout: 30000, polling: 50 });
    } catch (e) {}
    await pause(120);
  }

  async aller(chemin) { await this.page.goto(url() + chemin, { waitUntil: 'domcontentloaded' }); await this.attendre(600); }

  // ------------------------------------------------------------ gestes visibles --
  async deplacer(x, y, duree = 650) {
    const n = Math.max(8, Math.round(duree / 16));
    const x0 = this.x, y0 = this.y;
    for (let i = 1; i <= n; i++) {
      const t = i / n, e = t < .5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2;
      await this.page.mouse.move(x0 + (x - x0) * e, y0 + (y - y0) * e);
      await pause(duree / n);
    }
    this.x = x; this.y = y;
  }

  loc(cible) { return typeof cible === 'string' ? this.page.locator(cible).first() : cible; }

  async viser(cible, { duree = 650, dx = 0.5, dy = 0.5 } = {}) {
    const l = this.loc(cible);
    await l.waitFor({ state: 'visible' });
    await l.scrollIntoViewIfNeeded();
    const b = await l.boundingBox();
    await this.deplacer(b.x + b.width * dx, b.y + b.height * dy, duree);
    return l;
  }

  async clic(cible, opts = {}) {
    await this.viser(cible, opts);
    await pause(120);
    (this.clics = this.clics || []).push(Date.now() / 1000);
    await this.page.mouse.down(); await pause(70); await this.page.mouse.up();
    await this.attendre(opts.attente ?? 350);
  }

  async saisir(cible, texte, { vider = true, delai = 45 } = {}) {
    await this.clic(cible, { attente: 120 });
    const l = this.loc(cible);
    const champ = (await l.evaluate(e => e.matches('input,textarea,[contenteditable]'))) ? l : l.locator('input,textarea,[contenteditable]').first();
    if (vider) { await champ.press('Control+A'); await champ.press('Backspace'); }
    await champ.pressSequentially(String(texte), { delay: delai });
    await pause(200);
  }

  // Champ many2one / sélection à autocomplétion : tape puis choisit la proposition.
  async choisir(champ, texte, proposition = texte, { vider = true } = {}) {
    await this.saisir(champ, texte, { vider });   // vider = false pour une 2e étiquette (Retour arrière ôterait la 1re)
    const item = this.page.locator('.o-autocomplete--dropdown-menu .dropdown-item, .o-autocomplete--dropdown-item a, .o-autocomplete--dropdown-item')
      .filter({ hasText: proposition }).first();
    await item.waitFor({ state: 'visible' });
    await pause(250);
    await this.clic(item, { duree: 420 });
  }

  champ(nom) { return this.page.locator(`.o_form_view .o_field_widget[name="${nom}"]`).first(); }
  entree(nom) { return this.page.locator(`.o_form_view .o_field_widget[name="${nom}"] input, .o_form_view .o_field_widget[name="${nom}"] textarea`).first(); }
  bouton(texte) { return this.page.locator('button:visible, a.btn:visible').filter({ hasText: texte }).first(); }
  onglet(texte) { return this.page.locator('.o_notebook .nav-link').filter({ hasText: texte }).first(); }

  async anneau(cible, duree = 1600) {
    const l = this.loc(cible); await l.scrollIntoViewIfNeeded();
    const b = await l.boundingBox();
    await this.page.evaluate(([b, d]) => {
      const a = document.getElementById('reel-anneau'); if (!a) return;
      Object.assign(a.style, { left: (b.x - 6) + 'px', top: (b.y - 6) + 'px', width: (b.width + 12) + 'px', height: (b.height + 12) + 'px', opacity: 1 });
      setTimeout(() => { a.style.opacity = 0; }, d);
    }, [b, duree]);
  }

  async legende(numero, texte) {
    await this.page.evaluate(([n, t]) => {
      sessionStorage.setItem('reel-legende', JSON.stringify([n, t]));
      const l = document.getElementById('reel-legende'); if (!l) return;
      if (!t) { l.style.display = 'none'; return; }
      l.querySelector('.n').textContent = n; l.querySelector('.t').textContent = t; l.style.display = 'flex';
    }, [numero, texte]);
  }

  // Cache le contenu de l'écran (pas la barre de recherche) le temps de poser un filtre, même à travers un rechargement.
  // niveau 'contenu' : la barre de recherche reste visible ; 'action' : tout l'écran sous les menus est caché.
  async rideau(actif, niveau = 'contenu') {
    const cle = niveau === 'action' ? 'reel-rideau-action' : 'reel-rideau';
    await this.page.evaluate(([a, c]) => { sessionStorage.setItem(c, a ? '1' : '0'); document.documentElement.classList.toggle(c, a); }, [!!actif, cle]);
    await pause(actif ? 100 : 400);
  }

  async defiler(dy, cible = '.o_content, .o_form_view .o_form_sheet_bg') {
    await this.page.mouse.wheel(0, dy); await pause(500);
  }

  // Capture pour le guide : page entière visible, ou un élément / une zone.
  async capture(fichier, { cible = null, marge = 12, masquerLegende = true } = {}) {
    fs.mkdirSync(path.dirname(fichier), { recursive: true });
    const debutTrou = Date.now() / 1000;
    if (masquerLegende) await this.page.evaluate(() => { for (const i of ['reel-legende', 'reel-curseur']) { const e = document.getElementById(i); if (e) e.dataset.v = e.style.display, e.style.display = 'none'; } });
    // La souris quitte l'écran le temps de la capture : pas d'infobulle de survol.
    await this.page.mouse.move(LARGEUR - 2, HAUTEUR - 2);
    await pause(450);
    const opts = { path: fichier, type: fichier.endsWith('.png') ? 'png' : 'jpeg' };
    if (opts.type === 'jpeg') opts.quality = 90;
    if (cible) {
      const b = await this.loc(cible).boundingBox();
      opts.clip = { x: Math.max(0, b.x - marge), y: Math.max(0, b.y - marge), width: Math.min(LARGEUR, b.width + 2 * marge), height: Math.min(HAUTEUR, b.height + 2 * marge) };
    }
    await this.page.screenshot(opts);
    await this.page.mouse.move(this.x || 0, this.y || 0);
    if (masquerLegende) await this.page.evaluate(() => { for (const i of ['reel-legende', 'reel-curseur']) { const e = document.getElementById(i); if (e && e.dataset.v !== undefined) e.style.display = e.dataset.v; } });
    await pause(120);
    // Les images de ce moment (légende et curseur cachés) sont retirées au montage.
    (this.trous = this.trous || []).push([debutTrou, Date.now() / 1000]);
  }

  // ------------------------------------------------------------- gestes Odoo --
  // Navigation visible : menu principal → application → menu → sous-menu.
  // garderRideau : l'écran ouvert reste caché (rideau « contenu ») jusqu'à ce que le scénario ait posé son filtre
  // et appelé rideau(false) ; pour les listes qui montrent d'abord des données réelles (bulletins, analyse).
  async menu(app, haut, bas, { garderRideau = false } = {}) {
    // Déjà dans Odoo : on passe par le bouton des applications (pas de rechargement, pas d'écran blanc).
    const accueil = this.page.locator('.o_navbar_apps_menu button, .o_navbar_apps_menu .dropdown-toggle').first();
    if (await accueil.isVisible().catch(() => false)) await this.clic(accueil, { attente: 500 });
    else await this.aller('/odoo');
    // L'accueil de la Paie (tableau de bord : effectifs et coût employeur de la société) n'est pas filmé.
    const voile = app === 'Paie' && !!haut;
    if (voile) await this.rideau(true, 'action');
    await this.clic(this.page.locator('.o_app, .o_menuitem').filter({ hasText: app }).first(), { attente: 600 });
    if (garderRideau) await this.rideau(true);
    if (haut) {
      const m = this.page.locator('.o_menu_sections > *').filter({ hasText: haut }).first();
      await this.clic(m, { attente: 250 });
      if (bas) await this.clic(this.page.locator('.o-dropdown--menu .dropdown-item').filter({ hasText: new RegExp('^\\s*' + bas.replace(/[.*+?^${}()|[\]\\]/g, '\\$&') + '\\s*$') }).first(), { attente: 600 });
    }
    await this.attendre(400);
    if (voile) await this.rideau(false, 'action');
  }

  async enregistrer() {
    const b = this.page.locator('.o_form_button_save:visible').first();
    if (await b.count()) await this.clic(b, { attente: 700 });
  }

  // Champ date : tape la date (JJ/MM/AAAA) puis ferme le calendrier.
  async date(nom, valeur) {
    await this.saisir(this.entree(nom), valeur);
    await this.page.keyboard.press('Enter'); await pause(250);
    await this.page.keyboard.press('Escape').catch(() => {}); await pause(200);
  }

  // Champ « du … au … » d'Odoo (un seul widget, deux saisies).
  async periode(nom, du, au) {
    const e = this.page.locator(`.o_form_view .o_field_widget[name="${nom}"] input`);
    for (const [i, v] of [[0, du], [1, au]]) {
      if (v == null) continue;
      await this.saisir(e.nth(i), v);
      await this.page.keyboard.press('Enter'); await pause(250);
      await this.page.keyboard.press('Escape').catch(() => {}); await pause(250);
    }
  }

  // Heures d'un congé en heures : « Heures personnalisables », puis De / Au (HH:MM).
  async heures(de, a) {
    await this.cocher('request_unit_hours'); await this.attendre(300);
    for (const [nom, v] of [['request_hour_from', de], ['request_hour_to', a]]) {
      await this.saisir(this.entree(nom), v);
      await this.page.keyboard.press('Enter'); await pause(300);
      await this.page.keyboard.press('Escape').catch(() => {}); await pause(200);
    }
    await this.attendre(300);
  }

  async selection(nom, libelle) {
    const sel = this.page.locator(`.o_form_view .o_field_widget[name="${nom}"] select`).first();
    await this.viser(sel); await pause(150);
    await sel.selectOption({ label: libelle }); await pause(400);
  }

  async cocher(nom) {
    const c = this.page.locator(`.o_form_view .o_field_widget[name="${nom}"] input[type="checkbox"]`).first();
    await this.viser(c); await pause(120);
    if (!(await c.isChecked())) await c.click({ force: true });
    await pause(300);
  }

  async many2one(nom, texte, proposition = texte) { await this.choisir(this.entree(nom), texte, proposition); }

  // Menu ⚙ (actions et impressions) d'une fiche ou d'une liste avec sélection.
  async engrenage(texte, { sousMenu = null } = {}) {
    const cog = this.page.locator('.o_cp_action_menus .dropdown-toggle, .o_cp_action_menus button').first();
    await this.clic(cog, { attente: 300 });
    if (sousMenu) {
      const sm = this.page.locator('.o-dropdown--menu .dropdown-item, .o-dropdown--menu .o-dropdown').filter({ hasText: sousMenu }).first();
      await this.clic(sm, { attente: 300 });
    }
    await this.clic(this.page.locator('.o-dropdown--menu .dropdown-item').filter({ hasText: texte }).last(), { attente: 600 });
  }

  // Recherche dans le panneau de contrôle : tape, puis choisit « Rechercher <champ> pour : … ».
  async rechercher(texte, champ = null) {
    await this.saisir('.o_searchview_input', texte);
    await pause(400);
    if (champ) await this.clic(this.page.locator('.o_searchview_autocomplete li, .o-dropdown--menu li').filter({ hasText: champ }).first());
    else { await this.page.keyboard.press('Enter'); await this.attendre(500); }
  }

  // Un document PDF produit par Odoo : on le télécharge, on en fait des images, et on l'affiche
  // en plein écran dans une visionneuse (le Chromium sans interface n'ouvre pas les PDF).
  async pdf(declencheur, dossier, nom, { resolution = 110 } = {}) {
    fs.mkdirSync(dossier, { recursive: true });
    const [dl] = await Promise.all([this.page.waitForEvent('download', { timeout: 90000 }), declencheur()]);
    const fichier = path.join(dossier, nom + '.pdf');
    await dl.saveAs(fichier);
    const { execFileSync } = require('child_process');
    for (const f of fs.readdirSync(dossier)) if (f.startsWith(nom + '-') && f.endsWith('.png')) fs.unlinkSync(path.join(dossier, f));
    execFileSync('pdftoppm', ['-r', String(resolution), '-png', fichier, path.join(dossier, nom)]);
    const pages = fs.readdirSync(dossier).filter(f => f.startsWith(nom + '-') && f.endsWith('.png')).sort();
    return { fichier, pages: pages.map(p => path.join(dossier, p)) };
  }

  async visionneuse(pages, { titre = '', paysage = false } = {}) {
    const donnees = pages.map(p => 'data:image/png;base64,' + fs.readFileSync(p).toString('base64'));
    await this.page.evaluate(([imgs, titre, paysage]) => {
      let v = document.getElementById('reel-pdf'); if (v) v.remove();
      v = document.createElement('div'); v.id = 'reel-pdf';
      v.innerHTML = '<div class="barre"><span class="ic">PDF</span><span>' + titre + '</span></div><div class="defil">' +
        imgs.map(s => '<img class="page' + (paysage ? ' paysage' : '') + '" src="' + s + '"/>').join('') + '</div>';
      document.body.appendChild(v); void v.offsetWidth; v.style.opacity = 1;
    }, [donnees, titre, paysage]);
    await pause(700);
  }

  async defilerVisionneuse(y, duree = 2500) {
    await this.page.evaluate(([y, d]) => {
      const el = document.querySelector('#reel-pdf .defil'); if (!el) return;
      const y0 = el.scrollTop, t0 = performance.now();
      const pas = t => { const k = Math.min(1, (t - t0) / d); el.scrollTop = y0 + (y - y0) * (k < .5 ? 2 * k * k : 1 - Math.pow(-2 * k + 2, 2) / 2); if (k < 1) requestAnimationFrame(pas); };
      requestAnimationFrame(pas);
    }, [y, duree]);
    await pause(duree + 150);
  }

  async zoomVisionneuse(echelle, origine = '50% 0%', duree = 900) {
    await this.page.evaluate(([e, o, d]) => {
      const el = document.querySelector('#reel-pdf .defil'); if (!el) return;
      el.style.transition = 'transform ' + d + 'ms ease, transform-origin ' + d + 'ms ease'; el.style.transformOrigin = o; el.style.transform = 'scale(' + e + ')';
    }, [echelle, origine, duree]);
    await pause(duree + 100);
  }

  async fermerVisionneuse() {
    await this.page.evaluate(() => { const v = document.getElementById('reel-pdf'); if (v) { v.style.opacity = 0; setTimeout(() => v.remove(), 500); } });
    await pause(550);
  }

  // Un fichier texte (DIPE) affiché en plein écran.
  async texte(contenu, titre = '') {
    await this.page.evaluate(([c, t]) => {
      let v = document.getElementById('reel-pdf'); if (v) v.remove();
      v = document.createElement('div'); v.id = 'reel-pdf';
      const pre = document.createElement('pre'); pre.className = 'txt'; pre.textContent = c;
      // Lignes longues (DIPE : ~190 caractères) : la police est réduite pour que la ligne entière tienne à l'écran.
      const large = Math.max(...c.split('\n').map(l => l.trimEnd().length), 1);
      pre.style.fontSize = Math.min(15, Math.floor(1180 / (large * 0.61) * 10) / 10) + 'px';
      v.innerHTML = '<div class="barre"><span class="ic">TXT</span><span></span></div><div class="defil"></div>';
      v.querySelector('.barre span:last-child').textContent = t; v.querySelector('.defil').appendChild(pre);
      document.body.appendChild(v); void v.offsetWidth; v.style.opacity = 1;
    }, [contenu, titre]);
    await pause(700);
  }

  async carte(html) { await this.page.evaluate(h => window.__reelCarte && window.__reelCarte(h), html); await pause(html ? 650 : 700); }

  async fermer() { await this.browser.close(); }
}

// ------------------------------------------------------------- enregistreur --
// Screencast CDP : une image JPEG à chaque changement d'écran, horodatée ; montage.py en fait
// une vidéo à cadence fixe. Les marques (début des étapes) sont dans la même horloge.
class Enregistreur {
  constructor(session, dossier) { this.s = session; this.dossier = dossier; this.images = []; this.marques = []; this.n = 0; }

  async demarrer() {
    fs.mkdirSync(path.join(this.dossier, 'images'), { recursive: true });
    this.cdp = await this.s.ctx.newCDPSession(this.s.page);
    this.cdp.on('Page.screencastFrame', async ({ data, metadata, sessionId }) => {
      const f = path.join(this.dossier, 'images', String(++this.n).padStart(6, '0') + '.jpg');
      fs.writeFileSync(f, Buffer.from(data, 'base64'));
      this.images.push({ f: path.basename(f), t: metadata.timestamp || Date.now() / 1000 });
      try { await this.cdp.send('Page.screencastFrameAck', { sessionId }); } catch (e) {}
    });
    await this.cdp.send('Page.startScreencast', { format: 'jpeg', quality: 92, maxWidth: 1920, maxHeight: 1080, everyNthFrame: 1 });
    this.t0 = Date.now() / 1000;
    // Force une première image.
    await this.s.page.evaluate(() => { document.body.style.outline = '0px solid transparent'; });
    await pause(300);
  }

  marquer(cle) { this.marques.push({ cle, t: Date.now() / 1000 }); }

  async arreter() {
    await pause(400);
    this.t1 = Date.now() / 1000;
    await this.cdp.send('Page.stopScreencast');
    fs.writeFileSync(path.join(this.dossier, 'enregistrement.json'),
      JSON.stringify({ t0: this.t0, t1: this.t1, images: this.images, marques: this.marques,
        clics: (this.s.clics || []).filter(t => t >= this.t0 && t <= this.t1),
        trous: (this.s.trous || []).filter(([a, b]) => b >= this.t0 && a <= this.t1) }, null, 1));
  }
}

// ---------------------------------------------------------------- scénario --
// Une étape : { cle, numero, legende, voix (texte), actions: async s => {} }. La durée de la voix
// (voix/<cle>.json, produit par voix.py) fixe la durée minimale de l'étape.
async function jouer(session, scenario, dossier, { capturesSeulement = false } = {}) {
  const journal = (...m) => console.log(new Date().toISOString().slice(11, 19), ...m);
  const rapide = !!process.env.REEL_RAPIDE;            // mise au point : ni voix ni enregistrement
  const fDurees = path.join(dossier, 'voix', 'durees.json');
  const durees = !rapide && fs.existsSync(fDurees) ? JSON.parse(fs.readFileSync(fDurees, 'utf8')) : {};
  if (rapide) capturesSeulement = true;
  const rec = new Enregistreur(session, dossier);
  if (scenario.preparer) await scenario.preparer(session);
  if (!capturesSeulement) await rec.demarrer();
  for (const e of etapesCompletes(scenario)) {
    const debut = Date.now();
    rec.marquer(e.cle); journal('étape', e.cle);
    if (e.legende) await session.legende(e.numero || '', e.legende); else if (e.cle !== 'ouverture') await session.legende('', '');
    await e.actions(session, { dossier, capturesSeulement });
    const voix = rapide ? 0 : (durees[e.cle] || 0) * 1000 + (e.respiration ?? 700);
    const reste = voix - (Date.now() - debut);
    if (reste > 0) await pause(reste);
    if (e.apres) await e.apres(session);
  }
  await session.legende('', '');
  if (!capturesSeulement) await rec.arreter();
}

// ------------------------------------------------------------------ cartes --
const echap = s => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
const LOGO_AITE = (() => { try { return 'data:image/png;base64,' + fs.readFileSync(process.env.REEL_LOGO_AITE || path.resolve(__dirname, '../../../livrables/avenant/img/aite.png')).toString('base64'); } catch (e) { return ''; } })();
// Marque du client et pied de carte : REEL_CLIENT (« CSI|SARL »), REEL_PIED.
const [CLIENT, CLIENT_SUITE] = (process.env.REEL_CLIENT || 'AITE|SIRH').split('|');
const PIED = `<div class="pied"><span>${(process.env.REEL_PIED || 'AITE SIRH · Odoo 18 · AITE Consulting').replace(/</g, '&lt;')}</span><span>Écrans réels de la base de test · données fictives</span></div>`;
const cartes = {
  ouverture: sc => `<div class="filet"></div><div class="k">Guide vidéo ${echap(sc.numero)} · ${echap(sc.kicker || 'Paie')}</div>` +
    `<h1>${echap(sc.titre)}</h1><div class="m">${echap(sc.mission)}</div><div class="trait"></div>${PIED}`,
  retenir: sc => `<div class="filet"></div><div class="k">À retenir</div><h1>${echap(sc.retenir.titre || sc.titre)}</h1>` +
    `<ul>${sc.retenir.puces.map(x => `<li>${echap(x)}</li>`).join('')}</ul>` +
    (sc.retenir.avalider ? `<div class="avalider">À valider : ${echap(sc.retenir.avalider)}</div>` : '') + PIED,
  fin: sc => `<div class="filet"></div><div class="k">Pour aller plus loin</div><h1>${echap(sc.fin || 'Guide détaillé de la paie, du salarié aux rapports')}</h1>` +
    `<div class="m">Chaque écran est détaillé, pas à pas, dans le guide remis avec ces vidéos.</div>` +
    `<div class="marques"><div class="csi">${echap(CLIENT)}<small>${echap(CLIENT_SUITE || '')}</small></div>${LOGO_AITE ? `<div class="aite"><img src="${LOGO_AITE}"/></div>` : ''}</div>${PIED}`,
};

// Étapes ajoutées autour du scénario : ouverture, à retenir, fin.
function etapesCompletes(sc) {
  return [
    { cle: 'ouverture', voix: sc.voix.ouverture, actions: async s => { await s.carte(cartes.ouverture(sc)); } ,
      apres: async s => { await s.carte(null); } },
    ...sc.etapes.map((e, i) => Object.assign({ numero: `${i + 1}/${sc.etapes.length}` }, e)),
    { cle: 'retenir', voix: sc.voix.retenir, actions: async s => { await s.legende('', ''); await s.carte(cartes.retenir(sc)); } },
    { cle: 'fin', voix: sc.voix.fin, actions: async s => { await s.carte(cartes.fin(sc)); } },
  ];
}

module.exports = { Session, Enregistreur, jouer, pause, url, cartes, etapesCompletes, LARGEUR, HAUTEUR };
