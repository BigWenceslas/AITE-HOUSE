// Vidéo 05 : créer le lot de décembre et générer les bulletins des six salariés fictifs.
'use strict';
const { cap, D } = require('../commun');
const { pause } = require('../odoo');

// Retire le lot fictif et ses bulletins laissés par une prise précédente (jamais un lot réel : nom « (démo) »).
async function sansLot(s) {
  const lots = await s.rpc('hr.payslip.run', 'search_read', [[['name', '=', D.LOT]]], { fields: ['id', 'slip_ids'] });
  for (const l of lots) {
    const ps = await s.rpc('hr.payslip', 'search_read', [[['payslip_run_id', '=', l.id]]], { fields: ['id', 'employee_id', 'state'] });
    if (ps.some(p => !/^DEMO /.test(p.employee_id[1]))) throw new Error('le lot ' + l.id + ' contient un bulletin réel : arrêt');
    const ids = ps.map(p => p.id);
    if (ids.length) {
      await s.rpc('hr.payslip', 'action_payslip_cancel', [ids]).catch(() => {});
      await s.rpc('hr.payslip', 'unlink', [ids]);
    }
    await s.rpc('hr.payslip.run', 'unlink', [[l.id]]);
  }
}

module.exports = {
  slug: '05-lot', numero: '05', kicker: 'Paie · Le mois', titre: 'Générer les bulletins du mois',
  mission: 'Un lot regroupe les bulletins d\'une période. On le crée, puis on génère les bulletins des salariés choisis : Odoo les calcule aussitôt.',
  voix: {
    ouverture: 'Générer les bulletins du mois. On crée un lot pour décembre, puis on génère d\'un coup les bulletins des salariés choisis. Odoo les calcule aussitôt.',
    retenir: 'À retenir. Un lot par mois et par société. Avant de générer : contrats en cours, absences et congés validés. Les bulletins générés sont déjà calculés, au statut En attente : on peut encore les corriger avant de les valider.',
    fin: 'La suite : contrôler un bulletin, et saisir les éléments variables du mois.',
  },
  retenir: {
    titre: 'Le lot de bulletins',
    puces: ['Paie › Fiches de paie › Lots › Nouveau : nom, période (du 1er au dernier jour du mois).',
      '« Générer les fiches de paie » : filtrer par département ou choisir les salariés ; seuls les contrats « En cours » sont proposés.',
      'Les bulletins générés sont calculés et « En attente » : contrôle et corrections avant validation.'],
    avalider: 'calendrier de paie et date de paiement (CP-37), par le référent paie',
  },
  preparer: async s => { await sansLot(s); },
  etapes: [
    { cle: 'lots', legende: 'Paie › Fiches de paie › Lots',
      voix: 'Dans la Paie, menu Fiches de paie, puis Lots. Chaque lot regroupe les bulletins d\'une période.',
      actions: async s => {
        await s.menu('Paie', 'Fiches de paie', 'Lots');
        await pause(700); await cap(s, '05_lots');
      } },
    { cle: 'nouveau', legende: 'Nouveau lot : nom et période',
      voix: 'Nouveau. On nomme le lot, puis on indique la période : du premier au trente et un décembre.',
      actions: async s => {
        await s.clic(s.page.locator('.o_list_button_add, .o_control_panel_main_buttons button').filter({ hasText: 'Nouveau' }).first(), { attente: 800 });
        await s.saisir(s.entree('name'), D.LOT);
        await s.date('date_start', '01/12/2026');
        await s.date('date_end', '31/12/2026');
        await pause(500); await cap(s, '05_lot_nouveau');
      } },
    { cle: 'generer', legende: 'Générer les fiches de paie : filtrer par département',
      voix: 'Le bouton Générer les fiches de paie ouvre la liste des salariés sous contrat. On filtre sur le département : ici, les six salariés fictifs.',
      actions: async s => {
        await s.enregistrer(); await pause(400);
        await s.clic(s.bouton('Générer les fiches de paie'), { attente: 1000 });
        const m = s.page.locator('.modal-dialog').last();
        await s.choisir(m.locator('.o_field_widget[name="department_id"] input').first(), 'Démonstration');
        await s.attendre(800); await pause(600);
        await cap(s, '05_generer', { cible: '.modal-dialog .modal-content' });
      } },
    { cle: 'calcul', legende: 'Générer : les bulletins sont créés et calculés',
      voix: 'Générer. Odoo crée un bulletin par salarié et le calcule aussitôt, avec les jours travaillés, les absences et les congés de la période.',
      actions: async s => {
        const m = s.page.locator('.modal-dialog').last();
        await s.clic(m.locator('.modal-footer button').filter({ hasText: /^\s*Générer\s*$/ }).first(), { attente: 2500 });
        await pause(800); await cap(s, '05_lot_genere');
      } },
    { cle: 'bulletins', legende: 'Les bulletins du lot, au statut « En attente »',
      voix: 'Le bouton Fiches de paie du lot affiche les six bulletins, au statut En attente : salaire de base, brut et net de chacun.',
      actions: async s => {
        await s.clic(s.page.locator('.oe_stat_button').filter({ hasText: /Fiches de paie/ }).first(), { attente: 1000 });
        await pause(800); await cap(s, '05_bulletins_du_lot');
      } },
  ],
};
