// Vidéo 07 : imprimer le bulletin de paie CSI SARL (PDF A4) de DEMO Alain et le lire zone par zone.
'use strict';
const path = require('path');
const { execFileSync } = require('child_process');
const { CAPTURES } = require('../commun');
const { pause } = require('../odoo');

const SALARIE = 'DEMO Alain';
let pdf = null;

module.exports = {
  slug: '07-bulletin-pdf', numero: '07', kicker: 'Paie · Le bulletin imprimé', titre: 'Imprimer le bulletin de paie',
  mission: 'Le bulletin CSI SARL au format A4 : en-tête de l\'employeur, cadre du salarié, rubriques, cumuls et net à payer.',
  voix: {
    ouverture: 'Imprimer le bulletin de paie. Le modèle C S I tient sur une page A4 : l\'employeur, le salarié, les rubriques, les cumuls et le net à payer. On le lit zone par zone.',
    retenir: 'À retenir. Le bouton Imprimer produit le bulletin C S I au format P D F. Tant que le bulletin n\'est pas validé, il porte la mention document provisoire. Les mentions de la société, N I U, numéro CNPS et cachet, se renseignent sur la fiche de la société. Taux et plafonds imprimés restent à confirmer.',
    fin: 'La suite : envoyer les bulletins aux salariés par imèl.',
  },
  retenir: {
    titre: 'Le bulletin imprimé',
    puces: ['Bouton « Imprimer » du bulletin : modèle « Bulletin de paie CSI SARL », fichier « Bulletin de paie SLIP/… - MM-AAAA.pdf ».',
      'Bandeau « document provisoire » tant que le bulletin n\'est pas validé.',
      'Cases vides « à compléter » : renseigner la fiche salarié, le contrat (catégorie, échelon) et la société (NIU, n° CNPS employeur, cachet).'],
    avalider: 'mentions obligatoires du bulletin, taux et plafonds imprimés, ancienneté (CP-08), par le référent paie',
  },
  etapes: [
    { cle: 'ouvrir', legende: 'Ouvrir le bulletin du salarié',
      voix: 'Depuis la liste des bulletins, on ouvre celui du chef de chantier, calculé et en attente.',
      actions: async s => {
        await s.menu('Paie', 'Fiches de paie', 'Toutes les fiches de paie', { garderRideau: true });
        await s.rechercher('DEMO'); await s.rideau(false); await pause(600);
        await s.clic(s.page.locator('.o_data_row').filter({ hasText: SALARIE }).first(), { attente: 1000 });
        await pause(400);
      } },
    { cle: 'imprimer', legende: 'Imprimer : le bulletin CSI SARL en PDF',
      voix: 'Le bouton Imprimer produit le bulletin au modèle C S I, en P D F.',
      actions: async (s, { dossier }) => {
        pdf = await s.pdf(() => s.clic(s.bouton('Imprimer'), { attente: 300 }), path.join(dossier, 'pdf'), 'bulletin', { resolution: 130 });
        execFileSync('pdftoppm', ['-r', '150', '-jpeg', '-singlefile', '-f', '1', '-l', '1', pdf.fichier, path.join(CAPTURES, '07_bulletin_pdf')]);
        // La case EMPLOYEUR porte le vrai cachet et une signature manuscrite : floutée partout.
        execFileSync('python3', [path.join(__dirname, '..', 'flouter_cachet.py'), path.join(CAPTURES, '07_bulletin_pdf.jpg'), ...pdf.pages]);
        await s.visionneuse(pdf.pages, { titre: path.basename(pdf.fichier) });
      } },
    { cle: 'entete', legende: 'En-tête : employeur, période, paiement',
      voix: 'En haut, l\'employeur et la période. Le bandeau rappelle que le bulletin n\'est pas encore validé : c\'est un document provisoire.',
      actions: async s => { await s.zoomVisionneuse(1.6, '50% 0%', 1100); await pause(1500); } },
    { cle: 'salarie', legende: 'Le cadre du salarié',
      voix: 'Le cadre du salarié : matricule, catégorie et échelon, ancienneté, numéro CNPS, emploi, département, N I U, type de contrat et horaire.',
      actions: async s => { await s.defilerVisionneuse(150, 2200); await pause(1200); } },
    { cle: 'rubriques', legende: 'Les rubriques : gains, retenues, part patronale',
      voix: 'Puis les rubriques : salaire de base, prime d\'ancienneté, primes et indemnités en gains, cotisations et impôts en retenues, et la part patronale à droite.',
      actions: async s => { await s.defilerVisionneuse(330, 2600); await pause(1500); } },
    { cle: 'cumuls', legende: 'Cumuls, net à payer et signatures',
      voix: 'En pied de page : les cumuls de la période et de l\'année, le net à payer en vert, le net en lettres, et les cases de signature.',
      // La visionneuse est agrandie autour de son bord haut : le bas de la page ne se voit qu'en déplaçant
      // l'origine du zoom vers le bas, une fois la page défilée jusqu'au bout.
      actions: async s => {
        await Promise.all([s.defilerVisionneuse(2000, 2600), s.zoomVisionneuse(1.6, '50% 100%', 2600)]);
        await pause(1500);
      } },
    { cle: 'page', legende: 'La page entière',
      voix: 'Vue d\'ensemble de la page. Le fichier porte la référence du bulletin et le mois.',
      actions: async s => { await s.zoomVisionneuse(1, '50% 0%', 1000); await s.defilerVisionneuse(0, 1200); await pause(1500); await s.fermerVisionneuse(); } },
  ],
};
