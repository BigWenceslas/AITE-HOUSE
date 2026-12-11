// Vidéo 03 : types de congés, jours fériés, plan de cumul, et une demande de congé annuel (DEMO Béatrice).
'use strict';
const { cap } = require('../commun');
const { pause } = require('../odoo');

const SALARIE = 'DEMO Béatrice';
const DU = '21/12/2026', AU = '23/12/2026';

// Retire les congés de DEMO Béatrice laissés par une prise précédente.
async function sansConge(s) {
  const l = await s.rpc('hr.leave', 'search_read', [[['employee_id.name', '=', SALARIE]]], { fields: ['id', 'state'] });
  for (const x of l) {
    if (['validate', 'validate1'].includes(x.state)) await s.rpc('hr.leave', 'action_refuse', [[x.id]]).catch(() => {});
    await s.rpc('hr.leave', 'action_reset_confirm', [[x.id]]).catch(() => {});
    await s.rpc('hr.leave', 'unlink', [[x.id]]).catch(() => {});
  }
}

module.exports = {
  slug: '03-conges', numero: '03', kicker: 'Congés · Paramétrage et demande', titre: 'Congés et jours fériés',
  mission: 'Les types de congés décident de ce qui est payé ; les jours fériés et les congés validés arrivent sur le bulletin par les prestations.',
  voix: {
    ouverture: 'Congés et jours fériés. On voit d\'abord le paramétrage : les types de congés, les jours fériés et le plan d\'acquisition. Puis on saisit et on valide un congé annuel pour une salariée fictive.',
    retenir: 'À retenir. C\'est le type de prestation du congé qui décide s\'il est payé : seule l\'absence injustifiée est retenue sur le salaire. Les jours fériés se saisissent pour chaque société. Et un congé doit être validé avant de générer les bulletins du mois.',
    fin: 'La suite : les absences non payées, et les prestations qui les portent jusqu\'au bulletin.',
  },
  retenir: {
    titre: 'Congés et jours fériés',
    puces: ['Le type de prestation du type de congé décide de la paie : seule « Absence Injustifiée » est non rémunérée dans la structure CSI SARL.',
      'Jours fériés : Congés › Configuration › Jours fériés, une liste par société ; ils sont payés.',
      'Valider les congés AVANT de générer le lot : « Calculer la feuille » ne relit pas les jours travaillés.'],
    avalider: 'acquisition 1,25 jour par mois, plafond 30 jours, report 12 mois (CP-22) ; liste des jours fériés (CP-25), par le référent paie',
  },
  preparer: async s => { await sansConge(s); },
  etapes: [
    { cle: 'types', legende: 'Congés › Configuration › Types de congés',
      voix: 'Dans l\'application Congés, menu Configuration, Types de congés. Chaque type est relié à un type de prestation : c\'est lui qui dit à la paie si le congé est payé ou non.',
      actions: async s => {
        await s.menu('Congés', 'Configuration', 'Types de congés');
        await pause(800); await cap(s, '03_types_conges');
      } },
    { cle: 'type_annuel', legende: 'Le congé annuel payé',
      voix: 'Le congé annuel payé : il est validé par le gestionnaire des congés, et pris en jours. Aujourd\'hui il est réglé sans limite : aucun solde n\'est contrôlé, en attendant la reprise des soldes.',
      actions: async s => {
        await s.clic(s.page.locator('.o_data_row td').filter({ hasText: /^Congé annuel payé$/ }).first(), { attente: 900 });
        await s.anneau(s.champ('leave_validation_type'), 2000); await pause(1000);
        await s.anneau(s.champ('requires_allocation'), 2200); await pause(800);
        await cap(s, '03_type_conge_annuel');
      } },
    { cle: 'type_prestation', legende: 'Type de prestation : ce que voit la paie',
      voix: 'Plus bas, le type de prestation : Congés payés. Pour l\'absence injustifiée et le congé sans solde, c\'est Absence injustifiée, le seul type non payé de la structure CSI SARL.',
      actions: async s => {
        const tp = s.champ('work_entry_type_id');
        await s.anneau(tp, 2600); await pause(1200);
        await cap(s, '03_type_prestation');
      } },
    { cle: 'feries', legende: 'Congés › Configuration › Jours fériés',
      voix: 'Les jours fériés : menu Configuration, Jours fériés. Ils sont saisis pour chaque société. Noël, le vingt-cinq décembre, sera payé comme un jour férié sur le bulletin de décembre.',
      actions: async s => {
        await s.menu('Congés', 'Configuration', 'Jours fériés');
        await pause(700);
        const noel = s.page.locator('.o_data_row').filter({ hasText: '25/12/2026' }).first();
        if (await noel.count()) await s.anneau(noel, 2600);
        await pause(1000); await cap(s, '03_jours_feries');
      } },
    { cle: 'plan', legende: 'Plan de cumul : 1,25 jour par mois (à confirmer)',
      voix: 'Le plan de cumul Congés pour tous prévoit un jour et quart par mois, dans la limite de trente jours. Ces valeurs sont à confirmer par le référent paie, et le plan n\'est encore attribué à personne.',
      actions: async s => {
        await s.menu('Congés', 'Configuration', 'Plans de cumul de congés');
        await pause(600);
        await s.clic(s.page.locator('.o_data_row td, .o_kanban_record').filter({ hasText: 'Congés pour Tous' }).first(), { attente: 900 });
        await pause(800); await cap(s, '03_plan_cumul');
      } },
    { cle: 'demande', legende: 'Congés › Management › Congés › Nouveau',
      voix: 'Le gestionnaire saisit maintenant une demande pour une salariée : menu Management, Congés, Nouveau. On choisit la salariée, le type Congé annuel payé, puis les dates.',
      actions: async s => {
        await s.menu('Congés', 'Management', 'Congés');
        const vue = s.page.locator('.o_cp_switch_buttons .o_list, .o_switch_view.o_list').first();
        if (await vue.count()) await s.clic(vue, { attente: 500 });
        await s.clic(s.page.locator('.o_control_panel_main_buttons button, .o_list_button_add').filter({ hasText: 'Nouveau' }).first(), { attente: 900 });
        await s.many2one('employee_id', SALARIE);
        await s.many2one('holiday_status_id', 'Congé annuel', 'Congé annuel payé');
        await s.periode('request_date_from', DU, AU);
        await pause(800); await cap(s, '03_demande_conge');
      } },
    { cle: 'approuver', legende: 'Enregistrer, puis Approuver',
      voix: 'On enregistre : la demande attend une approbation. Le gestionnaire des congés l\'approuve, et le congé passe à Validé. Trois jours ouvrés, payés, qui apparaîtront dans les jours travaillés du bulletin.',
      actions: async s => {
        await s.enregistrer(); await pause(600);
        const b = s.page.locator('.o_form_statusbar button, .o_statusbar_buttons button').filter({ hasText: /^\s*Approuver\s*$/ }).first();
        await s.clic(b, { attente: 1200 });
        await pause(600); await cap(s, '03_conge_valide');
      } },
  ],
};
