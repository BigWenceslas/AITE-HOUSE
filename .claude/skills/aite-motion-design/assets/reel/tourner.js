// Tourne une vidéo sur l'écran réel de la copie de test.
//
//   node docs/videos/reel/tourner.js <slug> --textes          # écrit <dossier>/textes.json (voix off)
//   OD_LOGIN=… OD_PASS=… node docs/videos/reel/tourner.js <slug>   # enregistre (après voix.py)
//   OD_LOGIN=… OD_PASS=… node docs/videos/reel/tourner.js <slug> --captures   # captures du guide seulement
//
// Dossier de travail : $REEL_DOSSIER (défaut ../aite-videos/reel), hors du dépôt.
'use strict';
const fs = require('fs');
const path = require('path');
const { Session, jouer, etapesCompletes } = require('./odoo');

const DOSSIER = process.env.REEL_DOSSIER || path.resolve(__dirname, '../../../../aite-videos/reel');

(async () => {
  const [slug, ...opts] = process.argv.slice(2);
  if (!slug) throw new Error('slug manquant');
  const scenario = require(path.join(__dirname, 'scenarios', slug + '.js'));
  const dossier = path.join(DOSSIER, slug);
  fs.mkdirSync(dossier, { recursive: true });
  if (opts.includes('--textes')) {
    const textes = {};
    for (const e of etapesCompletes(scenario)) if (e.voix) textes[e.cle] = e.voix;
    fs.writeFileSync(path.join(dossier, 'textes.json'), JSON.stringify(textes, null, 1));
    console.log(Object.keys(textes).length, 'phrases →', path.join(dossier, 'textes.json'));
    return;
  }
  const captures = opts.includes('--captures');
  const s = await Session.ouvrir();
  try {
    await jouer(s, scenario, dossier, { capturesSeulement: captures });
  } catch (e) {
    await s.page.screenshot({ path: path.join(dossier, 'erreur.png') }).catch(() => {});
    throw e;
  } finally {
    await s.fermer();
  }
  console.log('tournage terminé :', dossier);
})().catch(e => { console.error('ERREUR', e && e.stack || e); process.exit(1); });
