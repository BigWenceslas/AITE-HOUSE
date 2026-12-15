#!/usr/bin/env node
/*
 * render.js — moteur de rendu PDF du dossier « mairie » (AITE Consulting).
 *
 * Appelé par build_pdf.py ; ne pas lancer à la main sauf pour déboguer :
 *   node render.js job.json
 *
 * job.json : { "tasks": [ { "html": "/chemin/doc.html", "pdf": "/chemin/doc.pdf",
 *                           "title": "...", "header": "<gabarit>", "footer": "<gabarit>",
 *                           "margin": {top,bottom,left,right}, "cover": false } ] }
 *
 * - Chromium via Playwright (installation globale de Node ; chromium.launch() sans option,
 *   repli sur /opt/pw-browsers/chromium si le navigateur par défaut est introuvable).
 * - Attend que la page pose body[data-ready="1"] (polices chargées, schémas rendus) :
 *   jamais d'attente « networkidle ».
 * - cover=true : rend uniquement la page de garde, pleine page, sans en-tête ni pied.
 */
'use strict';
const fs = require('fs');
const path = require('path');

function loadPlaywright() {
  try { return require('playwright'); } catch (e) { /* essai suivant */ }
  const { execSync } = require('child_process');
  const root = execSync('npm root -g').toString().trim();
  return require(path.join(root, 'playwright'));
}

(async () => {
  const job = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
  const { chromium } = loadPlaywright();
  let browser;
  try {
    browser = await chromium.launch();
  } catch (e) {
    browser = await chromium.launch({ executablePath: '/opt/pw-browsers/chromium' });
  }
  const context = await browser.newContext();
  for (const t of job.tasks) {
    const page = await context.newPage();
    page.on('console', (m) => { if (m.type() === 'error') console.error('[page]', m.text()); });
    if (t.mermaid) {
      // Schéma Mermaid -> SVG, mesuré avec les polices AITE déjà chargées (pas de texte rogné).
      await page.goto('file://' + t.html, { waitUntil: 'load' });
      await page.waitForSelector('body[data-ready="1"]', { state: 'attached', timeout: 60000 });
      const svg = await page.evaluate(async ({ code, config, id }) => {
        mermaid.initialize(Object.assign({ startOnLoad: false }, config));
        const out = await mermaid.render(id, code);
        return out.svg;
      }, { code: t.code, config: t.config, id: t.id });
      fs.writeFileSync(t.out, svg);
      await page.close();
      console.log('Schéma rendu :', path.basename(t.out));
      continue;
    }
    await page.goto('file://' + t.html, { waitUntil: 'load' });
    await page.waitForSelector('body[data-ready="1"]', { state: 'attached', timeout: 120000 });
    if (t.cover) {
      await page.evaluate(() => document.documentElement.classList.add('cover-only'));
      await page.pdf({
        path: t.pdf, format: 'A4', printBackground: true, pageRanges: '1',
        margin: { top: '0', bottom: '0', left: '0', right: '0' },
        displayHeaderFooter: false,
      });
    } else {
      await page.pdf({
        path: t.pdf, format: 'A4', printBackground: true, preferCSSPageSize: true,
        displayHeaderFooter: true,
        headerTemplate: t.header, footerTemplate: t.footer,
        margin: t.margin,
      });
    }
    await page.close();
    console.log('PDF rendu :', path.basename(t.pdf), t.cover ? '(page de garde)' : '');
  }
  await browser.close();
})().catch((e) => { console.error(e); process.exit(1); });
