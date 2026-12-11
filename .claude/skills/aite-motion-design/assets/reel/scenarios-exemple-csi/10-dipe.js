// Vidéo 10 : produire le fichier DIPE C04 de contrôle depuis le lot fictif, le lire, puis imprimer l'état de contrôle.
// Les pièces jointes « DIPE_ » du lot fictif sont supprimées avant et après le tournage.
'use strict';
const fs = require('fs');
const path = require('path');
const { cap, D } = require('../commun');
const { pause } = require('../odoo');

const ACTION = 'CSI SIRH : produire le DIPE C04 (lots)';
const ETAT = 'CSI SIRH État DIPE (contrôle)';

async function lotFictif(s) {
  const lots = await s.rpc('hr.payslip.run', 'search_read', [[['name', '=', D.LOT]]], { fields: ['id'] });
  if (lots.length !== 1) throw new Error('lot fictif introuvable : tourner la vidéo 05 d\'abord');
  return lots[0].id;
}

async function sansFichiersDipe(s) {
  const id = await lotFictif(s);
  const pj = await s.rpc('ir.attachment', 'search', [[['res_model', '=', 'hr.payslip.run'], ['res_id', '=', id], ['name', '=like', 'DIPE\\_%']]]);
  if (pj.length) await s.rpc('ir.attachment', 'unlink', [pj]);
}

module.exports = {
  slug: '10-dipe', numero: '10', kicker: 'Paie · Nouveauté CSI SIRH', titre: 'La DIPE de contrôle',
  mission: 'Le fichier DIPE C04 du mois, au format de la CNPS, produit depuis le lot : ici en mode contrôle, non déposable. L\'état de contrôle liste les totaux et les anomalies.',
  voix: {
    ouverture: 'La D I P E de contrôle. Depuis le lot, une action produit le fichier C04 du mois, au format attendu par la CNPS. Ici, en mode contrôle : le fichier n\'est pas déposable. Un état imprimé liste les totaux et les anomalies.',
    retenir: 'À retenir. La D I P E part du lot, ou de bulletins cochés, d\'un seul mois et d\'une seule société. Le fichier est joint au lot. Les numéros de la société, numéro D I P E, clé et numéro employeur CNPS, se renseignent sur la fiche de la société. Le format et le dépôt restent à valider avec la CNPS et le comptable.',
    fin: 'La suite : valider la paie et préparer l\'écriture comptable.',
  },
  retenir: {
    titre: 'La DIPE de contrôle',
    puces: ['Lot › ⚙ Actions › « CSI SIRH : produire le DIPE C04 (lots) » : fichier « DIPE_<société>_<AAAA-MM>_C04_CONTROLE.txt », joint au lot.',
      'Lot › ⚙ › Imprimer › « CSI SIRH État DIPE (contrôle) » : totaux et anomalies (identifiants manquants…).',
      'Mode contrôle : fichier non déposable tant que le format n\'est pas validé.'],
    avalider: 'format du fichier, identifiants CNPS de la société et dépôt, avec la CNPS et le comptable',
  },
  preparer: async s => { await sansFichiersDipe(s); },
  etapes: [
    { cle: 'lot', legende: 'Le lot du mois',
      voix: 'On part du lot de décembre.',
      actions: async s => {
        await s.menu('Paie', 'Fiches de paie', 'Lots');
        await s.clic(s.page.locator('.o_data_row').filter({ hasText: D.LOT }).first().locator('td.o_data_cell').first(), { attente: 1000 });
        await pause(400);
      } },
    { cle: 'action', legende: '⚙ Actions › produire le DIPE C04 (lots)',
      voix: 'Engrenage, Actions : produire le D I P E C04 du lot. Odoo télécharge aussitôt le fichier texte.',
      actions: async (s, { dossier }) => {
        fs.mkdirSync(dossier, { recursive: true });
        const [dl] = await Promise.all([s.page.waitForEvent('download', { timeout: 90000 }), s.engrenage(ACTION)]);
        const f = path.join(dossier, 'dipe.txt');
        await dl.saveAs(f);
        await s.texte(fs.readFileSync(f, 'utf8'), dl.suggestedFilename());
        await pause(600);
      } },
    { cle: 'texte', legende: 'Le fichier C04 : une ligne par salarié',
      voix: 'Le fichier compte une ligne par salarié, en colonnes de largeur fixe : identifiant de l\'employeur, période et numéro CNPS du salarié, puis les montants, brut, taxable, cotisable et impôt, enfin le matricule et le nom. Le nom du fichier se termine par contrôle.',
      actions: async s => {
        await pause(3500);
        await cap(s, '10_dipe_fichier');
        await s.fermerVisionneuse();
      } },
    { cle: 'piece', legende: 'Le fichier est joint au lot',
      voix: 'Le fichier reste joint au lot, dans son historique : on le retrouve à tout moment.',
      actions: async s => {
        // L'historique n'est pas relu après le téléchargement : on rouvre le lot pour voir la pièce jointe.
        await s.clic(s.page.locator('.o_breadcrumb .breadcrumb-item a').filter({ hasText: 'Lots' }).first(), { attente: 900 });
        await s.clic(s.page.locator('.o_data_row').filter({ hasText: D.LOT }).first().locator('td.o_data_cell').first(), { attente: 1000 });
        const trombone = s.page.locator('.o-mail-Chatter-topbar button').filter({ has: s.page.locator('.fa-paperclip') }).first();
        if (await trombone.count()) await s.clic(trombone, { attente: 700 });
        const pj = s.page.locator('.o-mail-AttachmentCard, .o-mail-AttachmentContainer').filter({ hasText: 'DIPE_' }).first();
        if (await pj.count()) { await pj.scrollIntoViewIfNeeded(); await s.anneau(pj, 2000); }
        await pause(800);
        await cap(s, '10_dipe_piece_jointe');
      } },
    { cle: 'etat', legende: '⚙ › Imprimer › État DIPE (contrôle)',
      voix: 'Dans l\'engrenage, menu Imprimer : l\'état de contrôle de la D I P E. Il reprend, bulletin par bulletin, les montants déclarés et leurs totaux, avec les règles retenues et les points encore à confirmer.',
      actions: async s => {
        await s.engrenage(ETAT, { sousMenu: 'Imprimer' });
        await s.attendre(1500); await pause(1500);
        await cap(s, '10_etat_dipe');
        await s.defiler(500, '.o_content'); await pause(1800);
        await cap(s, '10_etat_dipe_suite');
        await s.defiler(1500, '.o_content'); await pause(1500);
        await cap(s, '10_etat_dipe_fin');
        await sansFichiersDipe(s);
      } },
  ],
};
