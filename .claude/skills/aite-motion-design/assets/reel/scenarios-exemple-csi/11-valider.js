// Vidéo 11 : valider un bulletin fictif (« Créer une entrée brouillon ») et lire l'écriture de paie en brouillon.
// L'écriture n'est JAMAIS comptabilisée : le bouton « Publier » (comptabiliser) est seulement montré, jamais cliqué. Après le tournage, le
// bulletin est annulé (Odoo supprime l'écriture brouillon), remis en brouillon et recalculé : il revient « En attente ».
'use strict';
const { cap } = require('../commun');
const { pause } = require('../odoo');

const SALARIE = 'DEMO Diane';

async function bulletin(s) {
  const ps = await s.rpc('hr.payslip', 'search_read', [[['employee_id.name', '=', SALARIE], ['payslip_run_id.name', 'ilike', '(démo)']]],
    { fields: ['id', 'state', 'move_id'] });
  if (ps.length !== 1) throw new Error('bulletin de ' + SALARIE + ' introuvable dans le lot fictif');
  return ps[0];
}

// Remet le bulletin « En attente », sans écriture : annuler (supprime l'écriture brouillon), brouillon, recalcul.
async function enAttente(s) {
  let b = await bulletin(s);
  if (b.move_id) {
    const m = await s.rpc('account.move', 'read', [[b.move_id[0]], ['state', 'journal_id']]);
    if (m[0].state === 'posted') throw new Error('écriture ' + b.move_id[0] + ' comptabilisée : arrêt, à traiter à la main');
  }
  if (b.state === 'done' || b.state === 'paid') await s.rpc('hr.payslip', 'action_payslip_cancel', [[b.id]]);
  b = await bulletin(s);
  if (b.state === 'cancel') await s.rpc('hr.payslip', 'action_payslip_draft', [[b.id]]);
  b = await bulletin(s);
  if (b.state === 'draft') await s.rpc('hr.payslip', 'compute_sheet', [[b.id]]);
  b = await bulletin(s);
  if (b.move_id) {
    const m = await s.rpc('account.move', 'read', [[b.move_id[0]], ['state']]);
    if (m.length && m[0].state === 'draft') await s.rpc('account.move', 'unlink', [[b.move_id[0]]]);
  }
  return bulletin(s);
}

module.exports = {
  slug: '11-valider', numero: '11', kicker: 'Paie · Clôture du mois', titre: 'Valider la paie et préparer l\'écriture',
  mission: 'Valider un bulletin le fige et prépare l\'écriture de paie, en brouillon, dans le journal Paie. Le comptable la contrôle et la comptabilise.',
  voix: {
    ouverture: 'Valider la paie. Le bouton Créer une entrée brouillon valide le bulletin et prépare l\'écriture de paie, en brouillon. C\'est le comptable qui la contrôle et la comptabilise.',
    retenir: 'À retenir. On valide après contrôle : le bulletin validé ne se recalcule plus, et ses prestations sont validées. L\'écriture reste en brouillon dans le journal Paie jusqu\'à sa comptabilisation par le comptable. Les comptes utilisés restent à confirmer par le comptable de C S I.',
    fin: 'Dernière vidéo : l\'analyse de la paie.',
  },
  retenir: {
    titre: 'Valider et comptabiliser',
    puces: ['Bulletin ou lot › « Créer une entrée brouillon » : bulletin « Fait », écriture en brouillon dans le journal Paie.',
      'Le comptable contrôle l\'écriture (comptes, débit = crédit) puis la comptabilise : bouton « Publier ».',
      'Corriger un bulletin validé : « Annuler » (l\'écriture brouillon est supprimée), « Remettre en brouillon », recalculer.'],
    avalider: 'comptes SYSCOHADA des règles et journal Paie, par le comptable de CSI SARL',
  },
  preparer: async s => { const b = await enAttente(s); if (b.state !== 'verify') throw new Error('bulletin non « En attente » : ' + b.state); },
  etapes: [
    { cle: 'ouvrir', legende: 'Un bulletin contrôlé, « En attente »',
      voix: 'On ouvre un bulletin contrôlé, encore en attente.',
      actions: async s => {
        await s.menu('Paie', 'Fiches de paie', 'Toutes les fiches de paie', { garderRideau: true });
        await s.rechercher('DEMO'); await s.rideau(false); await pause(600);
        await s.clic(s.page.locator('.o_data_row').filter({ hasText: SALARIE }).first(), { attente: 1000 });
        await pause(400);
      } },
    { cle: 'valider', legende: '« Créer une entrée brouillon » : le bulletin est validé',
      voix: 'Créer une entrée brouillon. Le bulletin passe à l\'état Fait : il est validé, et ne se recalcule plus.',
      actions: async s => {
        await s.clic(s.bouton('Créer une entrée brouillon'), { attente: 1200 });
        const ok = s.page.locator('.modal-footer button.btn-primary').first();
        if (await ok.isVisible().catch(() => false)) await s.clic(ok, { attente: 1200 });
        await s.attendre(800);
        await s.anneau(s.page.locator('.o_statusbar_status').first(), 2000); await pause(600);
        await cap(s, '11_bulletin_valide');
      } },
    { cle: 'ecriture', legende: 'L\'écriture de paie, en brouillon',
      voix: 'L\'écriture de paie est prête, en brouillon, dans le journal Paie : salaires, cotisations, impôt et net à payer, chacun sur son compte.',
      actions: async s => {
        const bi = s.page.locator('.oe_stat_button').filter({ hasText: /Pièce|Écriture|Ecriture/ }).first();
        if (await bi.count()) await s.clic(bi, { attente: 1200 });
        else {
          await s.clic(s.onglet('Autres informations'), { attente: 600 });
          await s.clic(s.champ('move_id').locator('a, .o_form_uri').first(), { attente: 1200 });
        }
        await s.attendre(800); await pause(800);
        await cap(s, '11_ecriture_brouillon');
      } },
    { cle: 'comptabiliser', legende: '« Publier » comptabilise : réservé au comptable (non cliqué)',
      voix: 'Le bouton Publier comptabilise l\'écriture : il est réservé au comptable, après contrôle. Ici, on ne clique pas.',
      actions: async s => {
        await s.anneau(s.page.locator('.o_form_statusbar button:visible').filter({ hasText: /^\s*Publier/ }).first(), 2600); await pause(800);
        await cap(s, '11_comptabiliser');
        await enAttente(s);
      } },
  ],
};
