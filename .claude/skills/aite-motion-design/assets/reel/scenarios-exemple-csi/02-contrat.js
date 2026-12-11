// Vidéo 02 : créer le contrat de travail de DEMO Alain (fictif) et le passer « En cours ».
'use strict';
const { cap, D } = require('../commun');
const { pause } = require('../odoo');
const C = D.CONTRAT_ALAIN;

// Retire un éventuel contrat de DEMO Alain laissé par une prise précédente.
async function sansContrat(s) {
  const e = await s.rpc('hr.employee', 'search_read', [[['name', '=', D.FICHE_ALAIN.name]]], { fields: ['id'] });
  if (!e.length) throw new Error('DEMO Alain absent : tourner d\'abord la vidéo 01');
  const c = await s.rpc('hr.contract', 'search_read', [[['employee_id', '=', e[0].id]]], { fields: ['id', 'state'] });
  for (const x of c) {
    if (x.state !== 'cancel') await s.rpc('hr.contract', 'write', [[x.id], { state: 'cancel' }]);
    await s.rpc('hr.contract', 'unlink', [[x.id]]);
  }
}

module.exports = {
  slug: '02-contrat', numero: '02', kicker: 'Paie · Le contrat', titre: 'Créer le contrat de travail',
  mission: 'Le contrat porte tout ce que la paie calcule chaque mois : structure salariale, horaire, salaire de base, primes et indemnités.',
  voix: {
    ouverture: 'Créer le contrat de travail. C\'est lui qui porte ce que la paie calcule chaque mois : la structure salariale, l\'horaire, le salaire de base, les primes et les indemnités.',
    retenir: 'À retenir. Le type de structure doit être CSI SARL mensuel, et l\'horaire le même que sur la fiche. Seul un contrat en cours produit un bulletin. Un montant saisi est versé tous les mois tant qu\'on ne le vide pas. Et certains champs ne sont lus par aucune règle : ils sont listés dans le guide.',
    fin: 'La suite : les congés et les jours fériés, puis les absences et leur effet sur le salaire.',
  },
  retenir: {
    titre: 'Le contrat',
    puces: ['Type de structure « CSI SARL — mensuel » ; horaire identique à celui de la fiche ; source de la prestation « Horaire de travail ».',
      'Seul un contrat « En cours » produit un bulletin. Une prime saisie est versée chaque mois tant qu\'elle n\'est pas vidée.',
      'Sans effet sur la paie : Indemnité de transport, Indemnite heure suppl, Prime de technicité, d\'assiduité, rendement, et les indemnités de départ (à saisir sur le bulletin).'],
    avalider: 'taux, forfaits et plafonds des primes et avantages (CP-04, CP-05, CP-14, CP-19), par le référent paie',
  },
  preparer: async s => { await sansContrat(s); },
  etapes: [
    { cle: 'liste', legende: 'Paie › Contrats › Contrats',
      voix: 'Dans l\'application Paie, menu Contrats, puis Contrats. La recherche sur démo affiche les contrats des salariés fictifs, déjà en cours.',
      actions: async s => {
        await s.menu('Paie', 'Contrats', 'Contrats');
        await s.rechercher('DEMO'); await pause(600);
        const vue = s.page.locator('.o_switch_view.o_list, .o_cp_switch_buttons .o_list').first();
        if (await vue.count()) await s.clic(vue, { attente: 600 });
        await cap(s, '02_liste_contrats');
      } },
    { cle: 'employe', legende: 'Nouveau contrat : référence et salarié',
      voix: 'Nouveau. On donne une référence au contrat, puis on choisit le salarié. Odoo reprend alors son département, son poste et son horaire de travail.',
      actions: async s => {
        await s.clic(s.page.locator('.o_control_panel_main_buttons button, .o-kanban-button-new, .o_list_button_add').filter({ hasText: 'Nouveau' }).first(), { attente: 700 });
        await s.saisir(s.entree('name'), 'DEMO Alain — CDI');
        await s.many2one('employee_id', 'DEMO Alain');
        await pause(700);
      } },
    { cle: 'dates', legende: 'Dates, horaire et source de la prestation',
      voix: 'La date de début du contrat. Pour un C D I, la date de fin reste vide. L\'horaire de travail doit être celui de la fiche : il produit les jours travaillés. La source de la prestation reste sur Horaire de travail.',
      actions: async s => {
        await s.date('date_start', '01/03/2024');
        await s.anneau(s.champ('date_end'), 1500); await pause(900);
        await s.anneau(s.champ('resource_calendar_id'), 1800); await pause(1000);
        await s.anneau(s.champ('work_entry_source'), 1800); await pause(800);
      } },
    { cle: 'structure', legende: 'Type de structure salariale et type de contrat',
      voix: 'À droite, le type de structure salariale : CSI SARL mensuel. C\'est lui qui choisit les règles de calcul et le modèle du bulletin. Puis le type de contrat, imprimé sur le bulletin.',
      actions: async s => {
        await s.anneau(s.champ('structure_type_id'), 2200); await pause(1200);
        await s.many2one('contract_type_id', 'CDI', 'Contrat à durée indéterminée (CDI)');
        await pause(500); await cap(s, '02_contrat_haut');
      } },
    { cle: 'salaire', legende: 'Informations sur le salaire : salaire de base',
      voix: 'Onglet Informations sur le salaire. Salaire fixe, payé chaque mois. Le salaire de base mensuel se saisit ici. Il est réduit au prorata des absences non payées.',
      actions: async s => {
        await s.clic(s.onglet('Informations sur le salaire'));
        await s.saisir(s.entree('wage'), String(C.wage));
        await pause(500);
      } },
    { cle: 'primes', legende: 'Primes : une prime saisie est versée chaque mois',
      voix: 'Le groupe Primes. On saisit la prime de transport et la prime de sécurité. Attention : le champ Indemnité de transport, juste au-dessus, n\'est lu par aucune règle. C\'est Prime de transport qui est payée.',
      actions: async s => {
        await s.saisir(s.entree('x_prime_transport'), String(C.x_prime_transport));
        await s.saisir(s.entree('x_prime_securite'), String(C.x_prime_securite));
        await s.anneau(s.champ('x_indemnite_transport'), 2600); await pause(1400);
        await s.anneau(s.champ('x_prime_transport'), 1800); await pause(600);
        await cap(s, '02_primes');
      } },
    { cle: 'indemnites', legende: 'Indemnités et avantages en nature',
      voix: 'Le groupe Indemnités. L\'indemnité de logement est versée avec le salaire. Les lignes A N, plus haut, sont des avantages en nature : ils entrent dans les assiettes mais ne sont pas versés.',
      actions: async s => {
        await s.saisir(s.entree('x_indemnite_logement'), String(C.x_indemnite_logement));
        await s.anneau(s.champ('x_an_logement'), 2200); await pause(1200);
        await cap(s, '02_indemnites');
      } },
    { cle: 'csi', legende: 'Bloc CSI SIRH : catégorie et échelon',
      voix: 'En bas du contrat, le bloc CSI SIRH : la catégorie et l\'échelon, imprimés sur le bulletin. Ici des valeurs fictives : la grille de CSI reste à fournir.',
      actions: async s => {
        await s.saisir(s.entree('x_categorie'), C.x_categorie);
        await s.saisir(s.entree('x_echelon'), C.x_echelon);
        await pause(400);
        await cap(s, '02_bloc_csi', { cible: s.page.locator('.o_horizontal_separator').filter({ hasText: 'CSI SIRH' }).locator('xpath=ancestor::div[contains(@class,"o_inner_group")][1]').first(), marge: 20 });
      } },
    { cle: 'enregistrer', legende: 'Enregistrer, puis passer le contrat « En cours »',
      voix: 'On enregistre. Le contrat est encore au statut Nouveau : il ne produit pas de bulletin. Un clic sur En cours l\'active.',
      actions: async s => {
        await s.enregistrer(); await pause(500);
        await s.page.mouse.wheel(0, -3000); await pause(500);
        const enCours = s.page.locator('.o_statusbar_status button').filter({ hasText: 'En cours' }).first();
        await s.anneau(enCours, 1500); await pause(900);
        await s.clic(enCours, { attente: 900 });
        await pause(500); await cap(s, '02_contrat_en_cours');
      } },
  ],
};
