// Script injecté dans chaque page d'Odoo pendant le tournage (voir odoo.js).
// Curseur visible, onde du clic, anneau, légende, et masquage avant affichage :
//  - noms des vrais salariés et des utilisateurs (liste lue dans la session, gardée en sessionStorage) ;
//  - toute adresse e-mail et tout numéro de téléphone qui ne sont pas fictifs ;
//  - photos des vrais salariés et des utilisateurs (floutées).
// Les salariés fictifs (« DEMO … », e-mails @exemple.cm, téléphones 6000000xx) restent lisibles.
(() => {
  if (window.__reel) return; window.__reel = true;
  const P = window.__REEL_POLICES || {};
  const css = `
    @font-face { font-family: 'Space Grotesk'; font-weight: 700; src: url('${P.titre}') format('woff2'); }
    @font-face { font-family: 'IBM Plex Sans'; font-weight: 500; src: url('${P.texte}') format('woff2'); }
    #reel-curseur { position: fixed; left: 0; top: 0; width: 26px; height: 26px; z-index: 2147483647;
      pointer-events: none; transform: translate(-3px,-2px); display: none;
      filter: drop-shadow(0 2px 3px rgba(0,0,0,.35)); }
    #reel-onde { position: fixed; z-index: 2147483646; pointer-events: none; width: 44px; height: 44px;
      margin: -22px 0 0 -22px; border-radius: 50%; border: 3px solid #F0921F; opacity: 0; }
    #reel-onde.go { animation: reelOnde .55s ease-out; }
    @keyframes reelOnde { from { transform: scale(.3); opacity: 1 } to { transform: scale(1.5); opacity: 0 } }
    #reel-anneau { position: fixed; z-index: 2147483645; pointer-events: none; border: 3px solid #F0921F;
      border-radius: 8px; box-shadow: 0 0 0 4px rgba(240,146,31,.25); opacity: 0; transition: opacity .25s; }
    #reel-legende { position: fixed; left: 24px; bottom: 22px; z-index: 2147483644; pointer-events: none;
      display: none; align-items: stretch; max-width: 72%; border-radius: 10px; overflow: hidden;
      box-shadow: 0 6px 22px rgba(27,10,31,.35); font-family: 'IBM Plex Sans', sans-serif; }
    #reel-legende .n { background: #F0921F; color: #2B1600; font: 700 17px 'Space Grotesk', sans-serif;
      padding: 10px 14px; display: flex; align-items: center; }
    #reel-legende .n:empty { display: none; }
    #reel-legende .t { background: #2C1031; color: #EFE6F1; font-weight: 500; font-size: 17px;
      padding: 10px 16px; line-height: 1.3; }
    .reel-flou { filter: blur(7px) !important; }
    .reel-flou-ligne { filter: blur(6px) !important; }
    html.reel-rideau .o_content, html.reel-rideau-action .o_action_manager > :not(.o_home_menu) { visibility: hidden !important; }
    #reel-pdf { position: fixed; inset: 0; z-index: 2147483640; background: rgba(38,16,43,.93); opacity: 0; transition: opacity .45s;
      display: flex; flex-direction: column; font-family: 'IBM Plex Sans', sans-serif; }
    #reel-pdf .barre { height: 46px; display: flex; align-items: center; gap: 12px; padding: 0 22px; color: #EFE6F1; font-size: 15px;
      background: #1B0A1F; box-shadow: 0 2px 8px rgba(0,0,0,.3); flex: none; }
    #reel-pdf .ic { background: #F0921F; color: #2B1600; font-weight: 700; border-radius: 5px; padding: 2px 8px; font-size: 12px; }
    #reel-pdf .defil { flex: 1; overflow: hidden auto; padding: 22px 0 60px; display: flex; flex-direction: column; align-items: center; gap: 22px; }
    #reel-pdf img.page { width: 760px; background: #fff; box-shadow: 0 10px 34px rgba(0,0,0,.45); }
    #reel-pdf img.page.paysage { width: 1240px; }
    #reel-pdf pre.txt { background: #fff; color: #1F2937; padding: 26px 30px; margin: 0; width: 1240px; box-sizing: border-box;
      font: 13px/1.55 'DejaVu Sans Mono', monospace; white-space: pre; overflow: hidden; box-shadow: 0 10px 34px rgba(0,0,0,.45); }
    .database_expiration_panel, .o_database_expiration_panel, .o_neutralize_banner, #oe_neutralize_banner { display: none !important; }
    #reel-carte { position: fixed; inset: 0; z-index: 2147483643; opacity: 0; transition: opacity .6s ease;
      background: radial-gradient(1200px 700px at 78% 18%, #4A1850 0%, rgba(74,24,80,0) 60%), linear-gradient(160deg, #2C1031, #1B0A1F);
      color: #EFE6F1; font-family: 'IBM Plex Sans', sans-serif; display: flex; flex-direction: column; justify-content: center;
      padding: 0 110px; box-sizing: border-box; }
    #reel-carte .filet { position: absolute; left: 0; right: 0; top: 0; height: 7px;
      background: linear-gradient(90deg, #8E2A8E 0 40%, #F0921F 40% 70%, #2E8CB2 70%); }
    #reel-carte .k { font: 700 15px 'Space Grotesk', sans-serif; letter-spacing: .24em; text-transform: uppercase; color: #F7B964; }
    #reel-carte h1 { font: 700 58px/1.08 'Space Grotesk', sans-serif; color: #fff; margin: 18px 0 18px; max-width: 1050px; }
    #reel-carte .m { font-size: 23px; line-height: 1.5; color: #D9C9DD; max-width: 980px; }
    #reel-carte .trait { width: 120px; height: 5px; background: #F0921F; border-radius: 3px; margin-top: 30px; }
    #reel-carte .pied { position: absolute; left: 110px; right: 110px; bottom: 44px; display: flex; justify-content: space-between;
      font-size: 15px; color: #BFA9C4; }
    #reel-carte ul { list-style: none; padding: 0; margin: 10px 0 0; max-width: 1080px; }
    #reel-carte li { position: relative; padding-left: 34px; margin: 0 0 18px; font-size: 24px; line-height: 1.45; color: #EFE6F1; }
    #reel-carte li::before { content: ''; position: absolute; left: 0; top: 11px; width: 14px; height: 14px; border-radius: 4px; background: #F0921F; }
    #reel-carte .avalider { display: inline-block; margin-top: 8px; padding: 6px 12px; border-radius: 8px; background: rgba(240,146,31,.16);
      color: #F7B964; font-size: 17px; }
    #reel-carte .marques { display: flex; align-items: center; gap: 28px; margin-top: 34px; }
    #reel-carte .csi { background: #fff; color: #26102B; border-radius: 14px; padding: 16px 26px; font: 700 40px 'Space Grotesk', sans-serif; }
    #reel-carte .csi small { font-size: 22px; letter-spacing: .12em; margin-left: 8px; }
    #reel-carte .aite { background: #fff; border-radius: 14px; padding: 12px 20px; }
    #reel-carte .aite img { height: 58px; display: block; }
    .o_user_menu img, .o_user_menu .o_avatar { filter: blur(6px) grayscale(1) !important; }
  `;
  const svg = '<svg viewBox="0 0 24 24" width="26" height="26"><path d="M3 2 L3 19 L7.6 14.6 L10.6 21.4 L13.4 20.2 L10.5 13.5 L17 13.5 Z" fill="#fff" stroke="#1B0A1F" stroke-width="1.4" stroke-linejoin="round"/></svg>';
  function monter() {
    if (!document.body || !document.head || document.getElementById('reel-style')) return;
    const st = document.createElement('style'); st.id = 'reel-style'; st.textContent = css; document.head.appendChild(st);
    const c = document.createElement('div'); c.id = 'reel-curseur'; c.innerHTML = svg; document.body.appendChild(c);
    const o = document.createElement('div'); o.id = 'reel-onde'; document.body.appendChild(o);
    const a = document.createElement('div'); a.id = 'reel-anneau'; document.body.appendChild(a);
    const l = document.createElement('div'); l.id = 'reel-legende'; l.innerHTML = '<div class="n"></div><div class="t"></div>'; document.body.appendChild(l);
    const pos = JSON.parse(sessionStorage.getItem('reel-pos') || 'null');
    if (pos) { c.style.left = pos[0] + 'px'; c.style.top = pos[1] + 'px'; c.style.display = 'block'; }
    const leg = JSON.parse(sessionStorage.getItem('reel-legende') || 'null');
    if (leg && leg[1]) { l.querySelector('.n').textContent = leg[0]; l.querySelector('.t').textContent = leg[1]; l.style.display = 'flex'; }
  }
  document.addEventListener('DOMContentLoaded', monter); monter();
  window.addEventListener('mousemove', e => {
    const c = document.getElementById('reel-curseur'); if (!c) return;
    c.style.display = 'block'; c.style.left = e.clientX + 'px'; c.style.top = e.clientY + 'px';
    sessionStorage.setItem('reel-pos', JSON.stringify([e.clientX, e.clientY]));
  }, true);
  window.addEventListener('mousedown', e => {
    const o = document.getElementById('reel-onde'); if (!o) return;
    o.style.left = e.clientX + 'px'; o.style.top = e.clientY + 'px';
    o.classList.remove('go'); void o.offsetWidth; o.classList.add('go');
  }, true);

  // Requêtes en cours (hors bus de notifications) : odoo.js attend qu'elles soient finies.
  window.__reelEnCours = 0;
  const suivre = u => !/websocket|longpolling|\/bus\//.test(String(u || ''));
  const fetchOrig = window.fetch;
  window.fetch = function (entree, init) {
    const u = typeof entree === 'string' ? entree : (entree && entree.url);
    if (!suivre(u)) return fetchOrig.apply(this, arguments);
    window.__reelEnCours++;
    return fetchOrig.apply(this, arguments).finally(() => { window.__reelEnCours--; window.__reelFin = performance.now(); });
  };
  const ouvrir = XMLHttpRequest.prototype.open, envoyer = XMLHttpRequest.prototype.send;
  XMLHttpRequest.prototype.open = function (m, u) { this.__reelSuivi = suivre(u); return ouvrir.apply(this, arguments); };
  XMLHttpRequest.prototype.send = function () {
    if (this.__reelSuivi) { window.__reelEnCours++; this.addEventListener('loadend', () => { window.__reelEnCours--; window.__reelFin = performance.now(); }); }
    return envoyer.apply(this, arguments);
  };

  // Carte plein écran (ouverture, à retenir, fin), posée sur la page puis retirée en fondu.
  window.__reelCarte = (html) => {
    let c = document.getElementById('reel-carte');
    if (!html) { if (c) { c.style.opacity = 0; setTimeout(() => c.remove(), 650); } return; }
    if (!c) { c = document.createElement('div'); c.id = 'reel-carte'; document.body.appendChild(c); }
    c.innerHTML = html; c.style.opacity = 0; void c.offsetWidth; c.style.opacity = 1;
  };

  // Rideau : le contenu reste caché pendant qu'on pose un filtre (montants réels de la société).
  if (sessionStorage.getItem('reel-rideau') === '1') document.documentElement.classList.add('reel-rideau');
  if (sessionStorage.getItem('reel-rideau-action') === '1') document.documentElement.classList.add('reel-rideau-action');
  // ---------------------------------------------------------------- masquage --
  const echapper = s => s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
  const COURRIEL = /[\w.+-]+@[\w-]+(?:\.[\w-]+)+/g;
  const TELEPHONE = /(?<![\d\p{L}])(?:\+?237[\s.]?)?[62]\d{8}(?!\d)/gu;
  let regles = null, cle = null;
  function charger() {
    const brut = sessionStorage.getItem('reel-noms');
    if (brut === cle) return regles;
    cle = brut;
    try {
      // Un nom d'un seul mot (compte générique ou nom de famille seul) n'est remplacé qu'à la casse exacte :
      // « Technique » ne doit pas réécrire « Directrice technique ».
      regles = (JSON.parse(brut || '[]') || []).map(([n, r]) =>
        [new RegExp('(?<![\\p{L}\\p{N}])' + echapper(n).replace(/\s+/g, '\\s+') + '(?![\\p{L}\\p{N}])', /\s/.test(n.trim()) ? 'giu' : 'gu'), r]);
    } catch (e) { regles = []; }
    return regles;
  }
  function remplacerTexte(s) {
    if (!s || s.length < 3) return s;
    let t = s;
    for (const [re, r] of charger()) { re.lastIndex = 0; if (re.test(t)) { re.lastIndex = 0; t = t.replace(re, r); } }
    t = t.replace(COURRIEL, m => /exemple\.cm$|example\.com$/i.test(m) ? m : 'courriel@masque.cm');
    t = t.replace(TELEPHONE, m => /6000000\d\d$/.test(m.replace(/\D/g, '')) ? m : '6•• ••• •••');
    return t;
  }
  function parcourir(racine) {
    const w = document.createTreeWalker(racine, NodeFilter.SHOW_TEXT);
    let n; while ((n = w.nextNode())) {
      if (n.parentElement && n.parentElement.closest('#reel-legende, #reel-carte, #reel-pdf, script, style')) continue;
      const v = remplacerTexte(n.nodeValue); if (v !== n.nodeValue) n.nodeValue = v;
    }
  }
  const obs = new MutationObserver(muts => {
    for (const m of muts) {
      if (m.target && m.target.parentElement && m.target.parentElement.closest && m.target.parentElement.closest('#reel-carte, #reel-legende')) continue;
      if (m.type === 'characterData') { const v = remplacerTexte(m.target.nodeValue); if (v !== m.target.nodeValue) m.target.nodeValue = v; }
      for (const n of m.addedNodes || []) {
        if (n.nodeType === 3) { const v = remplacerTexte(n.nodeValue); if (v !== n.nodeValue) n.nodeValue = v; }
        else if (n.nodeType === 1 && !(n.closest && n.closest('#reel-carte, #reel-legende'))) parcourir(n);
      }
    }
  });
  function observer() {
    if (!document.body) return;
    obs.observe(document.body, { childList: true, subtree: true, characterData: true });
    parcourir(document.body); document.title = remplacerTexte(document.title);
  }
  document.addEventListener('DOMContentLoaded', observer); observer();
  // Champs de saisie et photos : vérifiés avant chaque image affichée.
  function cadre() {
    for (const i of document.querySelectorAll('input, textarea')) {
      if (i === document.activeElement || i.type === 'password') continue;
      const v = remplacerTexte(i.value); if (v !== i.value) i.value = v;
      if (i.placeholder) { const p = remplacerTexte(i.placeholder); if (p !== i.placeholder) i.placeholder = p; }
    }
    const permis = JSON.parse(sessionStorage.getItem('reel-ids-demo') || '[]');
    for (const img of document.querySelectorAll('img[src*="/web/image"]')) {
      const s = img.getAttribute('src') || '';
      const m = s.match(/hr\.employee(?:\.public)?\/(\d+)/) || s.match(/model=hr\.employee(?:\.public)?&id=(\d+)/) || s.match(/id=(\d+)&model=hr\.employee/);
      const personne = /res\.users|res\.partner|hr\.employee/.test(s);
      img.classList.toggle('reel-flou', personne && !(m && permis.includes(+m[1])));
    }
    // Une ligne ou une carte qui porte un salarié réel (nom masqué) est floutée en entier : ses montants aussi.
    // Filet de sécurité : dans une liste de salaires (colonnes « Salaire… »), toute ligne ou tout groupe qui n'est pas
    // fictif (DEMO, « (démo) ») est flouté, même sans nom de salarié (totaux d'un lot réel, groupe « Aucun »).
    const salaires = new Map();
    const deSalaires = t => {
      if (!t) return false;
      if (!salaires.has(t)) { const h = t.querySelector('thead'); salaires.set(t, !!h && /\bSalaires?\b|Net à payer|Coût employeur/i.test(h.textContent || '')); }
      return salaires.get(t);
    };
    for (const r of document.querySelectorAll('.o_data_row, .o_group_header, .o_kanban_record, .o_gantt_row_header, .o_calendar_renderer .fc-event, .o_pivot tbody tr')) {
      const txt = r.textContent || '';
      const reel = /Salarié n°\d/.test(txt) ||
        (r.matches('.o_data_row, .o_group_header') && !/DEMO|\(démo\)|Démonstration/.test(txt) && deSalaires(r.closest('table')));
      if (reel !== r.classList.contains('reel-flou-ligne')) r.classList.toggle('reel-flou-ligne', reel);
    }
    // Les totaux d'une liste qui contient un salarié réel sont floutés aussi.
    for (const f of document.querySelectorAll('.o_list_renderer tfoot tr, .o_pivot thead tr:last-child')) {
      const tab = f.closest('table');
      const reel = !!(tab && tab.querySelector('.reel-flou-ligne'));
      if (reel !== f.classList.contains('reel-flou-ligne')) f.classList.toggle('reel-flou-ligne', reel);
    }
    const t = remplacerTexte(document.title); if (t !== document.title) document.title = t;
    requestAnimationFrame(cadre);
  }
  requestAnimationFrame(cadre);
})();
