// Vidéo 06 : contrôler un bulletin (jours travaillés, calcul) et saisir un acompte (AV01) sur DEMO Emmanuel.
'use strict';
const { cap, D } = require('../commun');
const { pause } = require('../odoo');

const SALARIE = 'DEMO Emmanuel', ACOMPTE = 30000;

async function bulletin(s) {
  const ps = await s.rpc('hr.payslip', 'search_read', [[['employee_id.name', '=', SALARIE], ['payslip_run_id.name', '=', D.LOT]]], { fields: ['id', 'state'] });
  if (!ps.length) throw new Error('bulletin de ' + SALARIE + ' absent : tourner d\'abord la vidéo 05');
  return ps[0];
}
// Retire l'acompte d'une prise précédente et recalcule.
async function sansAcompte(s) {
  const b = await bulletin(s);
  const i = await s.rpc('hr.payslip.input', 'search_read', [[['payslip_id', '=', b.id]]], { fields: ['id'] });
  if (i.length) { await s.rpc('hr.payslip.input', 'unlink', [i.map(x => x.id)]); await s.rpc('hr.payslip', 'compute_sheet', [[b.id]]); }
}
const ligne = (s, texte) => s.page.locator('.o_field_widget[name="line_ids"] .o_data_row').filter({ hasText: texte }).first();
// Le calcul compte une centaine de lignes, 40 par page : on tourne les pages jusqu'à la ligne cherchée.
async function aLaLigne(s, texte) {
  for (let i = 0; i < 4; i++) {
    if (await ligne(s, texte).count()) return ligne(s, texte);
    await s.clic(s.page.locator('.o_field_widget[name="line_ids"] .o_pager_next').first(), { attente: 600 });
  }
  return ligne(s, texte);
}

module.exports = {
  slug: '06-bulletin', numero: '06', kicker: 'Paie · Le bulletin', titre: 'Contrôler un bulletin et saisir un acompte',
  mission: 'Lire les jours travaillés et le calcul d\'un bulletin, puis ajouter un élément variable du mois : ici un acompte, retiré du net.',
  voix: {
    ouverture: 'Contrôler un bulletin, et saisir un élément variable du mois. On ouvre le bulletin d\'un salarié qui a deux jours d\'absence injustifiée, puis on lui ajoute un acompte.',
    retenir: 'À retenir. Les jours travaillés viennent des prestations : une absence non payée réduit le salaire de base. Les éléments du mois, acompte, rappel d\'ancienneté ou indemnité de départ, se saisissent dans les autres entrées, puis Calculer la feuille. Mais Calculer la feuille ne relit pas les jours travaillés.',
    fin: 'La suite : imprimer le bulletin de paie C S I.',
  },
  retenir: {
    titre: 'Contrôler et compléter un bulletin',
    puces: ['« Jours travaillés & entrées » : une ligne par type de prestation (Présences, Jours fériés, Absence Injustifiée…).',
      'Autres entrées : Acompte sur salaire, Rappel de prime d\'ancienneté, Indemnités de départ (IE01 à IE08), montant positif, puis « Calculer la feuille ».',
      '« Calculer la feuille » recalcule les lignes, pas les jours : une absence saisie après coup demande de régénérer les prestations et de recréer le bulletin.'],
    avalider: 'acompte déduit du net (CP-33), indemnités de départ (CP-10), rappel d\'ancienneté (CP-08), par le référent paie',
  },
  preparer: async s => { await sansAcompte(s); },
  etapes: [
    { cle: 'ouvrir', legende: 'Paie › Fiches de paie › Toutes les fiches de paie',
      voix: 'Menu Fiches de paie, Toutes les fiches de paie. On recherche les bulletins fictifs, puis on ouvre celui du magasinier.',
      actions: async s => {
        await s.menu('Paie', 'Fiches de paie', 'Toutes les fiches de paie', { garderRideau: true });
        await s.rechercher('DEMO'); await s.rideau(false); await pause(700);
        await cap(s, '06_liste_bulletins');
        await s.clic(s.page.locator('.o_data_row').filter({ hasText: SALARIE }).first(), { attente: 1000 });
      } },
    { cle: 'jours', legende: 'Jours travaillés : présences, jour férié, absence',
      voix: 'Premier onglet, Jours travaillés et entrées. Une ligne par type de prestation : vingt jours de présence, Noël payé comme jour férié, et deux jours d\'absence injustifiée, à zéro franc.',
      actions: async s => {
        const jt = s.page.locator('.o_field_widget[name="worked_days_line_ids"] .o_data_row');
        await s.anneau(jt.filter({ hasText: 'Absence Injustifiée' }).first(), 2400); await pause(1300);
        await s.anneau(jt.filter({ hasText: 'Jours fériés' }).first(), 1800); await pause(600);
        await cap(s, '06_jours_travailles');
      } },
    { cle: 'calcul', legende: 'Calcul de salaire : le salaire de base réduit',
      voix: 'Onglet Calcul de salaire : le salaire de base est réduit au prorata des heures d\'absence. Les primes au trentième aussi, comme la prime de magasin. Les lignes en bleu sont à zéro.',
      actions: async s => {
        await s.clic(s.onglet('Calcul de salaire'), { attente: 600 });
        await s.anneau(ligne(s, 'Salaire de base'), 2200); await pause(1200);
        await s.anneau(ligne(s, 'Prime de magasin'), 1800); await pause(600);
        await cap(s, '06_calcul_salaire');
      } },
    { cle: 'net', legende: 'En bas du calcul : brut, cotisations, net',
      voix: 'Plus bas, les cotisations et l\'impôt, puis le net à payer. Taux et plafonds restent à confirmer par le référent paie.',
      actions: async s => {
        const net = await aLaLigne(s, 'Salaire net');
        await net.scrollIntoViewIfNeeded(); await pause(500);
        await s.anneau(net, 2200); await pause(900);
        await cap(s, '06_net');
      } },
    { cle: 'saisie', legende: 'Autres entrées : Acompte sur salaire',
      voix: 'Retour au premier onglet. Sous les jours travaillés, Autres entrées : Ajouter une ligne, type Acompte sur salaire, et le montant, toujours positif. Puis on enregistre.',
      actions: async s => {
        await s.clic(s.onglet('Jours travaillés'), { attente: 600 });
        const liste = s.page.locator('.o_field_widget[name="input_line_ids"]');
        await s.clic(liste.locator('.o_field_x2many_list_row_add a').first(), { attente: 600 });
        await s.choisir(liste.locator('.o_selected_row .o_field_widget[name="input_type_id"] input').first(), 'Acompte', 'Acompte sur salaire');
        await s.saisir(liste.locator('.o_selected_row .o_field_widget[name="amount"] input').first(), String(ACOMPTE));
        await pause(500); await cap(s, '06_autre_entree');
        await s.enregistrer(); await pause(500);
      } },
    { cle: 'calculer', legende: 'Calculer la feuille : l\'acompte est retiré du net',
      voix: 'Calculer la feuille. Dans le calcul, la ligne Acompte sur salaire apparaît en retenue, et le net baisse d\'autant.',
      actions: async s => {
        await s.clic(s.bouton('Calculer la feuille'), { attente: 1500 });
        await s.clic(s.onglet('Calcul de salaire'), { attente: 600 });
        const a = await aLaLigne(s, 'Acompte sur salaire');
        await a.scrollIntoViewIfNeeded(); await pause(400);
        await s.anneau(a, 2200); await pause(1000);
        await s.anneau(ligne(s, 'Salaire net'), 1800); await pause(600);
        await cap(s, '06_acompte_calcule');
      } },
  ],
};
