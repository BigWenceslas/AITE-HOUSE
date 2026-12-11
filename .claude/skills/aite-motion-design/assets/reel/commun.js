// Réglages communs aux scénarios : dossier des captures du guide, données fictives.
'use strict';
const path = require('path');
const D = require('./donnees');

const CAPTURES = process.env.REEL_CAPTURES || path.resolve(__dirname, '../../../livrables/formation/captures_guide_paie');
const cap = (s, nom, opts) => s.capture(path.join(CAPTURES, nom + '.jpg'), opts);
const fr = iso => iso.split('-').reverse().join('/');      // 2026-12-01 → 01/12/2026
const montant = n => String(n);                             // Odoo met lui-même les séparateurs

module.exports = { CAPTURES, cap, fr, montant, D };
