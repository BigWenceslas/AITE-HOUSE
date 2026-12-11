// Vidéo 09 : imprimer le livre de paie CSI SARL (A4 paysage) depuis le lot fictif et le lire.
'use strict';
const path = require('path');
const { execFileSync } = require('child_process');
const { CAPTURES, cap, D } = require('../commun');
const { pause } = require('../odoo');

let pdf = null;

module.exports = {
  slug: '09-livre', numero: '09', kicker: 'Paie · Nouveauté CSI SIRH', titre: 'Le livre de paie',
  mission: 'Le livre de paie du lot : une ligne par salarié, une colonne par rubrique, les totaux du mois. Il s\'imprime depuis le lot ou depuis une sélection de bulletins.',
  voix: {
    ouverture: 'Le livre de paie. Il récapitule les bulletins du mois : une ligne par salarié, une colonne par rubrique, et les totaux. Il s\'imprime depuis le lot, au format A4 paysage.',
    retenir: 'À retenir. Le livre de paie s\'imprime depuis le lot, ou depuis des bulletins cochés dans la liste. Tant que des bulletins ne sont pas validés, il porte la mention document provisoire. Ses colonnes restent à valider par le comptable de C S I.',
    fin: 'La suite : produire la D I P E de contrôle.',
  },
  retenir: {
    titre: 'Le livre de paie',
    puces: ['Lot › ⚙ › Imprimer › « Livre de paie CSI SARL » (ou bulletins cochés › Imprimer › même rapport).',
      'A4 paysage : une ligne par salarié (matricule, nom), une colonne par rubrique, totaux du lot.',
      'Mention « document provisoire » tant qu\'un bulletin n\'est pas validé.'],
    avalider: 'colonnes et présentation du livre, par le comptable de CSI SARL',
  },
  etapes: [
    { cle: 'lot', legende: 'Le lot du mois',
      voix: 'On ouvre le lot de décembre.',
      actions: async s => {
        await s.menu('Paie', 'Fiches de paie', 'Lots');
        await s.clic(s.page.locator('.o_data_row').filter({ hasText: D.LOT }).first().locator('td.o_data_cell').first(), { attente: 1000 });
        await pause(400);
      } },
    { cle: 'imprimer', legende: '⚙ › Imprimer › Livre de paie CSI SARL',
      voix: 'Dans l\'engrenage, menu Imprimer : Livre de paie C S I S A R L.',
      actions: async (s, { dossier }) => {
        pdf = await s.pdf(() => s.engrenage('Livre de paie CSI SARL', { sousMenu: 'Imprimer' }), path.join(dossier, 'pdf'), 'livre', { resolution: 110 });
        execFileSync('pdftoppm', ['-r', '150', '-jpeg', '-singlefile', '-f', '1', '-l', '1', pdf.fichier, path.join(CAPTURES, '09_livre_de_paie')]);
        await s.visionneuse(pdf.pages, { titre: path.basename(pdf.fichier), paysage: true });
      } },
    { cle: 'entete', legende: 'En-tête : société, période, lot',
      voix: 'En haut : la société, la période et le lot. Le bandeau rappelle que le document est provisoire : les bulletins ne sont pas encore validés.',
      actions: async s => { await s.zoomVisionneuse(1.8, '50% 0%', 1100); await pause(2600); } },
    { cle: 'lignes', legende: 'Une ligne par salarié, une colonne par rubrique',
      voix: 'Puis une ligne par salarié : matricule, nom, jours payés, et une colonne par rubrique : salaire de base, brut, cotisations, impôts.',
      actions: async s => { await s.zoomVisionneuse(1.8, '0% 12%', 1600); await pause(2600); } },
    { cle: 'totaux', legende: 'Les totaux du lot',
      voix: 'À droite, le net à payer, les charges patronales et le coût employeur. Sur la dernière ligne, les totaux du lot : ils servent au contrôle avec la comptabilité.',
      actions: async s => { await s.zoomVisionneuse(1.8, '100% 22%', 1800); await pause(2800); } },
    { cle: 'page', legende: 'Le livre en entier',
      voix: 'Sous le tableau, une légende explique chaque colonne.',
      actions: async s => {
        await s.zoomVisionneuse(1, '50% 0%', 1000); await pause(1500);
        await s.fermerVisionneuse();
      } },
  ],
};
