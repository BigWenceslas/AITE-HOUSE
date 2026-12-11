// Vidéo 04 : absences non payées (absence injustifiée, congé sans solde en heures), prestations, régénération.
'use strict';
const { cap } = require('../commun');
const { pause } = require('../odoo');

const ABSENT = 'DEMO Emmanuel', SANS_SOLDE = 'DEMO Christian';

async function sansConges(s, noms) {
  const l = await s.rpc('hr.leave', 'search_read', [[['employee_id.name', 'in', noms]]], { fields: ['id', 'state'] });
  for (const x of l) {
    if (['validate', 'validate1'].includes(x.state)) await s.rpc('hr.leave', 'action_refuse', [[x.id]]).catch(() => {});
    await s.rpc('hr.leave', 'action_reset_confirm', [[x.id]]).catch(() => {});
    await s.rpc('hr.leave', 'unlink', [[x.id]]).catch(() => {});
  }
}

const nouveauConge = async s => {
  await s.menu('Congés', 'Management', 'Congés');
  const vue = s.page.locator('.o_cp_switch_buttons .o_list, .o_switch_view.o_list').first();
  if (await vue.count()) await s.clic(vue, { attente: 500 });
  await s.clic(s.page.locator('.o_control_panel_main_buttons button, .o_list_button_add').filter({ hasText: 'Nouveau' }).first(), { attente: 900 });
};
const boutonEtat = (s, texte) => s.page.locator('.o_form_statusbar button, .o_statusbar_buttons button').filter({ hasText: new RegExp('^\\s*' + texte + '\\s*$') }).first();

module.exports = {
  slug: '04-absences', numero: '04', kicker: 'Congés · Effet sur la paie', titre: 'Absences et prestations',
  mission: 'Une absence non payée réduit le salaire de base au prorata des heures. Elle passe par les prestations, qui alimentent les jours travaillés du bulletin.',
  voix: {
    ouverture: 'Absences et prestations. Une absence injustifiée ou un congé sans solde réduit le salaire de base. On voit comment la saisir, et comment elle arrive jusqu\'au bulletin.',
    retenir: 'À retenir. Seul le type de prestation Absence injustifiée est non payé dans la structure C S I. Le salaire de base est réduit au prorata réel des heures. Saisir et valider les absences avant de générer les bulletins ; après coup, régénérer les prestations, puis recréer le bulletin.',
    fin: 'La suite : générer le lot de bulletins du mois.',
  },
  retenir: {
    titre: 'Absences et prestations',
    puces: ['« Absence injustifiée » (en jours) et « Congé sans solde » (en heures, double validation) produisent la prestation « Absence Injustifiée », non rémunérée.',
      'Salaire de base réduit au prorata réel des heures ; certaines primes au trentième par jour d\'absence.',
      'Absence saisie après la génération : « Regénérer les prestations », puis recréer le bulletin (« Calculer la feuille » ne relit pas les jours).'],
    avalider: 'prorata au réel des heures (CP-19), traitement de l\'absence injustifiée (CP-20), circuit de validation (CP-23), par le référent paie',
  },
  preparer: async s => { await sansConges(s, [ABSENT, SANS_SOLDE]); },
  etapes: [
    { cle: 'absence', legende: 'Absence injustifiée : deux jours',
      voix: 'Menu Management, Congés, Nouveau. Pour ce salarié, le type Absence injustifiée, du dix au onze décembre : deux jours.',
      actions: async s => {
        await nouveauConge(s);
        await s.many2one('employee_id', ABSENT);
        await s.many2one('holiday_status_id', 'Absence inj', 'Absence injustifiée');
        await s.periode('request_date_from', '10/12/2026', '11/12/2026');
        await pause(700); await cap(s, '04_absence_injustifiee');
      } },
    { cle: 'absence_ok', legende: 'Enregistrer et approuver',
      voix: 'On enregistre, puis on approuve. L\'absence est validée par le gestionnaire des congés.',
      actions: async s => {
        await s.enregistrer(); await pause(500);
        await s.clic(boutonEtat(s, 'Approuver'), { attente: 1200 });
        await pause(600);
      } },
    { cle: 'sans_solde', legende: 'Congé sans solde : en heures',
      voix: 'Le congé sans solde se demande en heures. Ici, une demi-journée, le seize décembre, de huit heures à midi.',
      actions: async s => {
        await nouveauConge(s);
        await s.many2one('employee_id', SANS_SOLDE);
        await s.many2one('holiday_status_id', 'Congé sans', 'Congé sans solde');
        await s.periode('request_date_from', '16/12/2026');
        await s.heures('08:00', '12:00');
        await pause(700); await cap(s, '04_conge_sans_solde');
      } },
    { cle: 'double', legende: 'Double validation : Approuver, puis Valider',
      voix: 'Ce type demande deux validations : le responsable du salarié approuve, puis le gestionnaire des congés valide.',
      actions: async s => {
        await s.enregistrer(); await pause(500);
        await s.clic(boutonEtat(s, 'Approuver'), { attente: 1200 });
        await pause(500);
        await s.clic(boutonEtat(s, 'Valider'), { attente: 1200 });
        await pause(600); await cap(s, '04_sans_solde_valide');
      } },
    { cle: 'type_prestation', legende: 'Le type de prestation « Absence Injustifiée »',
      voix: 'Dans la Paie, menu Configuration, Types de prestations. Absence injustifiée est déclarée non rémunérée dans la structure C S I. C\'est elle qui réduit le salaire.',
      actions: async s => {
        await s.menu('Paie', 'Configuration', 'Types de prestations');
        await pause(500);
        await s.clic(s.page.locator('.o_data_row td').filter({ hasText: /^Absence Injustifiée$/ }).first(), { attente: 900 });
        await pause(600); await cap(s, '04_type_prestation_absence');
      } },
    { cle: 'prestations', legende: 'Paie › Prestations › Prestations',
      voix: 'Les prestations sont les journées de chaque salarié, telles que la paie les lira : présence, congé, jour férié ou absence.',
      actions: async s => {
        await s.menu('Paie', 'Prestations', 'Prestations');
        await s.rechercher('DEMO'); await pause(900);
        await cap(s, '04_prestations');
      } },
    { cle: 'regenerer', legende: 'Regénérer les prestations',
      voix: 'Si une absence ou un jour férié est saisi après coup, le bouton Regénérer les prestations refait les journées des salariés choisis sur la période. Les changements manuels sont perdus.',
      actions: async s => {
        await s.clic(s.bouton('Regénérer les prestations'), { attente: 900 });
        const m = s.page.locator('.modal-dialog').last();
        for (const [i, n] of ['DEMO Emmanuel', 'DEMO Christian'].entries()) {
          await s.choisir(m.locator('.o_field_widget[name="employee_ids"] input').first(), n, n, { vider: i === 0 });
        }
        await pause(400);
        await s.saisir(m.locator('.o_field_widget[name="date_from"] input').first(), '01/12/2026'); await s.page.keyboard.press('Enter');
        await s.clic(m.locator('.modal-title').first(), { attente: 200 });
        await s.saisir(m.locator('.o_field_widget[name="date_to"] input').first(), '31/12/2026'); await s.page.keyboard.press('Enter');
        await s.clic(m.locator('.modal-title').first(), { attente: 200 });
        await pause(500); await cap(s, '04_regenerer', { cible: '.modal-dialog .modal-content' });
        await s.clic(m.locator('.modal-footer button').filter({ hasText: /Regénérer/ }).first(), { attente: 1500 });
        await pause(800);
      } },
  ],
};
