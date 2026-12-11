// Vidéo 12 : l'analyse de la paie (tableau croisé dynamique), filtrée sur les salariés fictifs.
// L'analyse ne retient que les bulletins validés : les six bulletins du lot fictif sont validés avant le tournage
// (écritures en brouillon, jamais comptabilisées), puis remis « En attente » et leurs écritures supprimées à la fin.
// L'écran reste caché (rideau) tant que le filtre DEMO n'est pas posé : l'analyse montre d'abord toute la société.
'use strict';
const { cap, D } = require('../commun');
const { pause } = require('../odoo');

async function bulletins(s) {
  const ps = await s.rpc('hr.payslip', 'search_read', [[['payslip_run_id.name', '=', D.LOT]]], { fields: ['id', 'state', 'move_id', 'employee_id'] });
  if (ps.length !== 6 || ps.some(p => !/^DEMO /.test(p.employee_id[1]))) throw new Error('lot fictif inattendu : arrêt');
  return ps;
}

async function sansEcritureComptabilisee(s, ps) {
  const moves = ps.filter(p => p.move_id).map(p => p.move_id[0]);
  if (!moves.length) return;
  const m = await s.rpc('account.move', 'read', [moves, ['state']]);
  if (m.some(x => x.state === 'posted')) throw new Error('écriture comptabilisée sur un bulletin fictif : arrêt, à traiter à la main');
}

// Valide les bulletins « En attente » du lot fictif (comme « Créer une entrée brouillon »).
async function valides(s) {
  const ps = await bulletins(s);
  await sansEcritureComptabilisee(s, ps);
  const ids = ps.filter(p => p.state === 'verify').map(p => p.id);
  if (ids.length) await s.rpc('hr.payslip', 'action_payslip_done', [ids]);
  const apres = await bulletins(s);
  if (apres.some(p => p.state !== 'done')) throw new Error('validation incomplète');
}

// Remet chaque bulletin « En attente » : annuler (supprime l'écriture brouillon), brouillon, recalcul.
async function enAttente(s) {
  let ps = await bulletins(s);
  await sansEcritureComptabilisee(s, ps);
  const faits = ps.filter(p => p.state === 'done').map(p => p.id);
  if (faits.length) await s.rpc('hr.payslip', 'action_payslip_cancel', [faits]);
  ps = await bulletins(s);
  const annules = ps.filter(p => p.state === 'cancel').map(p => p.id);
  if (annules.length) await s.rpc('hr.payslip', 'action_payslip_draft', [annules]);
  ps = await bulletins(s);
  const brouillons = ps.filter(p => p.state === 'draft').map(p => p.id);
  if (brouillons.length) await s.rpc('hr.payslip', 'compute_sheet', [brouillons]);
  ps = await bulletins(s);
  const restes = ps.filter(p => p.move_id).map(p => p.move_id[0]);
  if (restes.length) {
    const m = await s.rpc('account.move', 'read', [restes, ['state']]);
    const brouillon = m.filter(x => x.state === 'draft').map(x => x.id);
    if (brouillon.length) await s.rpc('account.move', 'unlink', [brouillon]);
  }
  ps = await bulletins(s);
  if (ps.some(p => p.state !== 'verify' || p.move_id)) throw new Error('remise en attente incomplète');
}

// Coche ou décoche une mesure du tableau croisé dynamique (menu « Mesures » ouvert).
async function mesure(s, nom) {
  await s.clic(s.page.locator('.o-dropdown--menu .dropdown-item').filter({ hasText: new RegExp('^\\s*' + nom.replace(/[.*+?^${}()|[\]\\]/g, '\\$&') + '\\s*$') }).first(), { attente: 500 });
}

module.exports = {
  slug: '12-analyse', numero: '12', kicker: 'Paie · Les rapports', titre: 'L\'analyse de la paie',
  mission: 'Un tableau croisé dynamique des bulletins validés : une ligne par salarié, une colonne par rubrique choisie. On filtre, on choisit les mesures, on exporte.',
  voix: {
    ouverture: 'L\'analyse de la paie. Un tableau croisé des bulletins validés : on choisit les salariés, les rubriques et la période, puis on l\'exporte vers un tableur.',
    retenir: 'À retenir. L\'analyse ne compte que les bulletins validés. Chaque rubrique du bulletin y est une mesure, sous son libellé. Renommer une rubrique ou la retirer de la structure change ce rapport. Pensez à filtrer avant de partager un écran : l\'analyse montre d\'abord toute la société.',
    fin: 'Fin de la série. Le guide détaillé reprend chaque écran, pas à pas.',
  },
  retenir: {
    titre: 'L\'analyse de la paie',
    puces: ['Paie > Analyse > Paie : vue « Tableau croisé dynamique » ; seuls les bulletins validés y figurent.',
      'Filtrer (salarié, département, période), puis « Mesures » : une mesure par rubrique du bulletin.',
      'Bouton de téléchargement : export du tableau vers un tableur.'],
    avalider: 'rubriques à suivre chaque mois et destinataires du rapport, par le référent paie et le comptable',
  },
  preparer: async s => { await valides(s); },
  etapes: [
    { cle: 'ouvrir', legende: 'Paie > Analyse > Paie, filtré sur les salariés',
      voix: 'Menu Analyse, puis Paie. On filtre d\'abord sur les salariés voulus : ici, les salariés fictifs.',
      actions: async s => {
        await s.menu('Paie', 'Analyse', 'Paie', { garderRideau: true });
        await s.attendre(800);
        await s.rechercher('DEMO', 'Employé');
        await s.clic(s.page.locator('.o_switch_view.o_pivot'), { attente: 1200 });
        await s.attendre(800);
        await s.rideau(false); await pause(900);
        await cap(s, '12_analyse_pivot');
      } },
    { cle: 'lignes', legende: 'Une ligne par salarié',
      voix: 'Les lignes sont groupées par département. Un clic sur le département, puis Employé : une ligne par salarié.',
      actions: async s => {
        const total = s.page.locator('.o_pivot tbody tr:first-child th.o_pivot_header_cell_closed, .o_pivot tbody th.o_pivot_header_cell_closed').first();
        if (await total.count()) {
          await s.clic(total, { attente: 500 });
          await s.clic(s.page.locator('.o-dropdown--menu .dropdown-item').filter({ hasText: /^\s*Employé\s*$/ }).first(), { attente: 900 });
        }
        await pause(800);
      } },
    { cle: 'mesures', legende: 'Mesures : une par rubrique du bulletin',
      voix: 'Par défaut : le nombre de bulletins, le net, le brut et les jours de congé. Le menu Mesures liste en plus chaque rubrique du bulletin, précédée de C M. On ajoute le salaire de base, l\'impôt sur le revenu et la cotisation vieillesse du salarié.',
      actions: async s => {
        await s.clic(s.page.locator('.o_control_panel button, .o_pivot_buttons button').filter({ hasText: 'Mesures' }).first(), { attente: 600 });
        await pause(500);
        for (const m of ['CM: Salaire de base', 'CM: IRPP principal', 'CM: PVID EMPLOYE']) await mesure(s, m);
        await cap(s, '12_mesures');
        await s.page.keyboard.press('Escape'); await pause(300);
        await s.attendre(600); await pause(600);
        await cap(s, '12_analyse_rubriques');
      } },
    { cle: 'exporter', legende: 'Télécharger : le tableau dans un tableur',
      voix: 'Le bouton de téléchargement exporte le tableau, tel qu\'il est affiché, dans un fichier tableur.',
      actions: async s => {
        const dl = s.page.locator('.o_pivot_download, button[aria-label*="Télécharger"], button[title*="Télécharger"]').first();
        if (await dl.count()) await s.anneau(dl, 2200);
        await pause(1200);
        await enAttente(s);
      } },
  ],
};
