// Vidéo 08 : envoyer les bulletins du lot fictif par e-mail (action CSI SIRH), lire le bilan, les notes de l'historique
// et l'e-mail mis en file. Base de test neutralisée : aucun e-mail ne part ; les e-mails en file sont supprimés aussitôt.
'use strict';
const { cap, D } = require('../commun');
const { pause } = require('../odoo');

const ACTION = 'CSI SIRH : envoyer les bulletins du lot par e-mail';

async function bulletinsDuLot(s) {
  const lots = await s.rpc('hr.payslip.run', 'search_read', [[['name', '=', D.LOT]]], { fields: ['id'] });
  if (lots.length !== 1) throw new Error('lot fictif introuvable : tourner la vidéo 05 d\'abord');
  const ps = await s.rpc('hr.payslip', 'search_read', [[['payslip_run_id', '=', lots[0].id]]], { fields: ['id', 'employee_id'] });
  if (ps.some(p => !/^DEMO /.test(p.employee_id[1]))) throw new Error('le lot fictif contient un bulletin réel : arrêt');
  return ps;
}

// Les e-mails de bulletin en file pour les bulletins fictifs : jamais envoyés, supprimés.
async function sansEmails(s, ids) {
  const mails = await s.rpc('mail.mail', 'search', [[['model', '=', 'hr.payslip'], ['res_id', 'in', ids]]]);
  if (mails.length) await s.rpc('mail.mail', 'unlink', [mails]);
  return mails.length;
}

// Remet le lot fictif dans l'état « jamais envoyé » : date d'envoi vide, ni e-mail en file ni note d'une prise précédente.
async function avantEnvoi(s) {
  const ps = await bulletinsDuLot(s);
  const ids = ps.map(p => p.id);
  await sansEmails(s, ids);
  await s.rpc('hr.payslip', 'write', [ids, { x_date_envoi_bulletin: false }]);
  const notes = await s.rpc('mail.message', 'search', [['&', '&', ['model', '=', 'hr.payslip'], ['res_id', 'in', ids], '|',
    ['body', 'ilike', 'Bulletin mis en file'], ['body', 'ilike', 'Bulletin non envoyé']]]);
  if (notes.length) await s.rpc('mail.message', 'unlink', [notes]);
  // DEMO Fanny : accord coché mais aucune adresse personnelle (cas « à remettre sur papier »).
  const fanny = await s.rpc('hr.employee', 'search_read', [[['name', '=', 'DEMO Fanny']]], { fields: ['id', 'private_email'] });
  if (fanny.length !== 1 || fanny[0].private_email) throw new Error('DEMO Fanny : fiche inattendue');
  await s.rpc('hr.employee', 'write', [[fanny[0].id], { x_accord_bulletin_email: true }]);
}

// Ouvre un bulletin du lot depuis la liste du bouton « Fiches de paie ».
async function ouvrirBulletin(s, salarie) {
  await s.clic(s.page.locator('.o_data_row').filter({ hasText: salarie }).first().locator('td.o_data_cell').nth(1), { attente: 900 });
}

const note = (s, texte) => s.page.locator('.o-mail-Message').filter({ hasText: texte }).first();

module.exports = {
  slug: '08-email', numero: '08', kicker: 'Paie · Nouveauté CSI SIRH', titre: 'Envoyer les bulletins par e-mail',
  mission: 'Une action envoie chaque bulletin du lot à l\'adresse personnelle du salarié, seulement s\'il a donné son accord. Les autres bulletins sont à remettre sur papier.',
  voix: {
    ouverture: 'Envoyer les bulletins par imèl. Une action C S I envoie chaque bulletin à l\'adresse personnelle du salarié, seulement s\'il a donné son accord sur sa fiche. Sinon, le bulletin est à remettre sur papier.',
    retenir: 'À retenir. L\'envoi part du lot, ou d\'une sélection de bulletins. L\'accord et l\'adresse personnelle se renseignent sur la fiche du salarié. Un envoi en lot saute les bulletins déjà envoyés ; pour renvoyer, on part du bulletin. Le départ réel se contrôle dans les imèls d\'Odoo. Sur la base de test, rien ne part.',
    fin: 'La suite : imprimer le livre de paie du lot.',
  },
  retenir: {
    titre: 'L\'envoi par e-mail',
    puces: ['Lot › ⚙ Actions › « CSI SIRH : envoyer les bulletins du lot par e-mail » (ou bulletins cochés › Actions › « … envoyer le bulletin par e-mail »).',
      'Envoi à l\'adresse e-mail personnelle, seulement si « Accepte le bulletin par e-mail » est coché sur la fiche du salarié ; sinon : papier.',
      'Trace : note dans l\'historique du bulletin, date d\'envoi ; un envoi en lot saute les bulletins déjà envoyés.'],
    avalider: 'règle d\'envoi et accord du salarié (CP-46), par CSI SARL et le référent paie',
  },
  preparer: async s => { await avantEnvoi(s); },
  etapes: [
    { cle: 'lot', legende: 'Le lot du mois',
      voix: 'On part du lot de décembre, avec ses six bulletins calculés.',
      actions: async s => {
        await s.menu('Paie', 'Fiches de paie', 'Lots');
        await s.clic(s.page.locator('.o_data_row').filter({ hasText: D.LOT }).first().locator('td.o_data_cell').first(), { attente: 1000 });
        await pause(600); await cap(s, '08_lot');
      } },
    { cle: 'action', legende: '⚙ Actions › envoyer les bulletins du lot par e-mail',
      voix: 'Dans le menu Actions, l\'engrenage, on choisit : envoyer les bulletins du lot par imèl. Odoo contrôle, pour chaque salarié, son accord et son adresse personnelle, puis produit le P D F de chaque bulletin et prépare l\'imèl. Cela prend quelques secondes.',
      actions: async s => {
        await s.engrenage(ACTION);
        await s.attendre(1200);
      } },
    { cle: 'bilan', legende: 'Le bilan : envoyés, et à remettre sur papier',
      voix: 'Odoo affiche le bilan : quatre bulletins mis en file d\'envoi, deux à remettre sur papier. Les salariés sont désignés par leur numéro : l\'un n\'a pas donné son accord, l\'autre n\'a pas d\'adresse personnelle.',
      actions: async s => {
        const n = s.page.locator('.o_notification').filter({ hasText: 'Envoi des bulletins' }).first();
        await n.waitFor({ timeout: 15000 });
        await pause(500); await s.anneau(n, 2600); await pause(1500);
        await cap(s, '08_bilan_envoi');
        await s.clic(n.locator('.o_notification_close, button.btn-close').first(), { attente: 300 }).catch(() => {});
      } },
    { cle: 'envoye', legende: 'Historique du bulletin : « mis en file d\'envoi »',
      voix: 'Dans le bulletin d\'un salarié qui a donné son accord, l\'historique garde une note : bulletin mis en file d\'envoi à son adresse personnelle.',
      actions: async s => {
        await s.clic(s.page.locator('.oe_stat_button').filter({ hasText: 'Fiches de paie' }).first(), { attente: 1000 });
        await ouvrirBulletin(s, 'DEMO Alain');
        const n = note(s, 'mis en file d\'envoi');
        await n.scrollIntoViewIfNeeded(); await pause(400);
        await s.anneau(n, 2400); await pause(900);
        await cap(s, '08_note_envoye');
      } },
    { cle: 'papier', legende: 'Sans accord : « à remettre sur papier »',
      voix: 'Pour un salarié sans accord, aucun imèl : la note dit que le bulletin est à lui remettre sur papier.',
      actions: async s => {
        await s.clic(s.page.locator('.o_breadcrumb .breadcrumb-item a').last(), { attente: 900 });
        await ouvrirBulletin(s, 'DEMO Christian');
        const n = note(s, 'remettre sur papier');
        await n.scrollIntoViewIfNeeded(); await pause(400);
        await s.anneau(n, 2400); await pause(900);
        await cap(s, '08_note_papier');
      } },
    { cle: 'email', legende: 'Paramètres › Technique › E-mails : l\'e-mail en file',
      voix: 'En mode développeur, Paramètres, Technique, imèls : l\'imèl attend dans la file. Destinataire : l\'adresse personnelle. Objet : le bulletin du mois. Le P D F du bulletin est joint. Sur la base de test, il ne partira pas.',
      actions: async s => {
        const ps = await bulletinsDuLot(s);
        const alain = ps.find(p => p.employee_id[1] === 'DEMO Alain');
        const mails = await s.rpc('mail.mail', 'search', [[['model', '=', 'hr.payslip'], ['res_id', '=', alain.id]]], { limit: 1 });
        if (!mails.length) throw new Error('aucun e-mail en file pour DEMO Alain');
        await s.page.evaluate(id => odoo.__WOWL_DEBUG__.root.env.services.action.doAction(
          { type: 'ir.actions.act_window', res_model: 'mail.mail', res_id: id, views: [[false, 'form']], name: 'E-mails' }), mails[0]);
        await s.attendre(1000); await pause(500);
        await s.anneau(s.champ('email_to'), 2000); await pause(300);
        await s.anneau(s.champ('subject'), 1800); await pause(300);
        await cap(s, '08_email_file');
        const pj = s.onglet('Pièces jointes');
        if (await pj.count()) {
          await s.clic(pj, { attente: 600 });
          await s.anneau(s.page.locator('.o_notebook .tab-pane.active .o_field_widget').first(), 1800); await pause(600);
          await cap(s, '08_email_piece_jointe');
        }
        await sansEmails(s, ps.map(p => p.id));
      } },
  ],
};
