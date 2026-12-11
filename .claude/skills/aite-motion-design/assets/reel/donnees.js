// Données FICTIVES de démonstration sur la copie de test (jamais en production : odoo.js refuse
// toute autre base). Tout ce qui est créé porte « DEMO » dans son nom (salariés, contrats) ou
// « (démo) » (lot, département), pour être retrouvé et supprimé par nettoyer().
// Accord de l'utilisateur du 08/12/2026 : plusieurs salariés fictifs, supprimés à la fin.
//
//   OD_LOGIN=… OD_PASS=… node docs/videos/reel/donnees.js creer      # salariés 2 à 6 + contrats
//   OD_LOGIN=… OD_PASS=… node docs/videos/reel/donnees.js etat
//   OD_LOGIN=… OD_PASS=… node docs/videos/reel/donnees.js nettoyer   # retire tout
'use strict';
const { Session } = require('./odoo');

const SOCIETE = 1;                 // CSI SARL
const HORAIRE = 1;                 // Standard 40 hours/week (société 1)
const TYPE_STRUCTURE = 6;          // CSI SARL — mensuel
const CDI = 1, CDD = 2;            // types de contrat
const DEPARTEMENT = 'Démonstration (démo)';
const LOT = 'Paie décembre 2026 (démo)';
const MOIS = ['2026-12-01', '2026-12-31'];

// Le salarié n°1 (DEMO Alain) est créé devant la caméra (vidéos 01 et 02) : FICHE_ALAIN et
// CONTRAT_ALAIN servent au tournage et, au besoin, à le recréer sans caméra.
const FICHE_ALAIN = {
  name: 'DEMO Alain', job_title: 'Chef de chantier', work_email: 'demo.alain@exemple.cm', mobile_phone: '600000001',
  private_email: 'alain.demo@exemple.cm', x_accord_bulletin_email: true, ssnid: '9990000001', x_cnps_cle: '01',
  x_niu: 'M099900000001A', x_prenom: 'Alain', x_date_anciennete: '2019-09-02', birthday: '1988-04-12',
  gender: 'male', marital: 'married', children: 2, legal_name: 'DEMO Alain', registration_number: 'DEMO-001',
  place_of_birth: 'Douala', lang: 'fr_FR',
};
const CONTRAT_ALAIN = {
  name: 'DEMO Alain — CDI', date_start: '2024-03-01', contract_type_id: CDI, wage: 350000,
  x_prime_transport: 27500, x_prime_securite: 22500, x_indemnite_logement: 75000,
  x_categorie: 'Catégorie V (fictive)', x_echelon: 'Échelon 3 (fictif)',
};

const AUTRES = [
  { fiche: { name: 'DEMO Béatrice', job_title: 'Comptable', private_email: 'beatrice.demo@exemple.cm', x_accord_bulletin_email: true,
      ssnid: '9990000002', x_cnps_cle: '02', x_niu: 'M099900000002B', x_prenom: 'Béatrice', x_date_anciennete: '2021-01-04',
      birthday: '1991-07-23', gender: 'female', marital: 'single', registration_number: 'DEMO-002', mobile_phone: '600000002' },
    contrat: { date_start: '2021-01-04', contract_type_id: CDI, wage: 480000, x_prime_caisse: 30000, x_prime_transport: 27500,
      x_indemnite_representation: 45000, x_categorie: 'Catégorie VI (fictive)', x_echelon: 'Échelon 2 (fictif)' } },
  { fiche: { name: 'DEMO Christian', job_title: 'Maçon', ssnid: '9990000003', x_cnps_cle: '03', x_niu: 'M099900000003C',
      x_prenom: 'Christian', birthday: '1996-02-09', gender: 'male', marital: 'single', registration_number: 'DEMO-003', mobile_phone: '600000003' },
    contrat: { date_start: '2026-06-01', date_end: '2027-05-31', contract_type_id: CDD, wage: 85000, x_prime_panier: 12500,
      x_prime_salissure: 17500, x_indemnites_habillement: 12500, x_categorie: 'Catégorie II (fictive)', x_echelon: 'Échelon 1 (fictif)' } },
  { fiche: { name: 'DEMO Diane', job_title: 'Directrice technique', private_email: 'diane.demo@exemple.cm', x_accord_bulletin_email: true,
      ssnid: '9990000004', x_cnps_cle: '04', x_niu: 'M099900000004D', x_prenom: 'Diane', x_date_anciennete: '2015-05-04',
      birthday: '1979-11-30', gender: 'female', marital: 'married', children: 3, registration_number: 'DEMO-004', mobile_phone: '600000004' },
    contrat: { date_start: '2015-05-04', contract_type_id: CDI, wage: 950000, x_indemnite_logement: 175000, x_indemnite_vehicule: 120000,
      x_prime_sujetion_ou_gestion: 60000, x_an_logement: 80000, x_categorie: 'Catégorie XII (fictive)', x_echelon: 'Échelon 4 (fictif)' } },
  { fiche: { name: 'DEMO Emmanuel', job_title: 'Magasinier', private_email: 'emmanuel.demo@exemple.cm', x_accord_bulletin_email: true,
      ssnid: '9990000005', x_cnps_cle: '05', x_niu: 'M099900000005E', x_prenom: 'Emmanuel', x_date_anciennete: '2023-02-01',
      birthday: '1993-09-17', gender: 'male', marital: 'single', registration_number: 'DEMO-005', mobile_phone: '600000005' },
    contrat: { date_start: '2023-02-01', contract_type_id: CDI, wage: 250000, x_prime_magasin: 35000, x_prime_transport: 22500,
      x_categorie: 'Catégorie IV (fictive)', x_echelon: 'Échelon 2 (fictif)' } },
  { fiche: { name: 'DEMO Fanny', job_title: 'Assistante administrative', ssnid: '9990000006', x_cnps_cle: '06', x_niu: 'M099900000006F',
      x_prenom: 'Fanny', birthday: '2000-03-05', gender: 'female', marital: 'single', registration_number: 'DEMO-006', mobile_phone: '600000006' },
    contrat: { date_start: '2026-12-14', date_end: '2027-06-13', contract_type_id: CDD, wage: 160000, x_prime_transport: 17500,
      x_categorie: 'Catégorie III (fictive)', x_echelon: 'Échelon 1 (fictif)' } },
];

const ctxSociete = { allowed_company_ids: [SOCIETE], active_test: false };

async function departement(s) {
  const r = await s.rpc('hr.department', 'search_read', [[['name', '=', DEPARTEMENT]]], { fields: ['id'], context: ctxSociete });
  if (r.length) return r[0].id;
  return s.rpc('hr.department', 'create', [{ name: DEPARTEMENT, company_id: SOCIETE }], { context: ctxSociete });
}

let _pays = null;
async function pays(s) {
  if (_pays === null) _pays = ((await s.rpc('res.country', 'search_read', [[['code', '=', 'CM']]], { fields: ['id'] }))[0] || {}).id || false;
  return _pays;
}

async function salarieParNom(s, nom) {
  const r = await s.rpc('hr.employee', 'search_read', [[['name', '=', nom]]], { fields: ['id', 'work_contact_id', 'contract_id', 'bank_account_id'], context: ctxSociete });
  return r[0] || null;
}

async function creerSalarie(s, fiche) {
  const dep = await departement(s);
  let e = await salarieParNom(s, fiche.name);
  const vals = Object.assign({ company_id: SOCIETE, department_id: dep, resource_calendar_id: HORAIRE, tz: 'Africa/Douala',
    legal_name: fiche.name, lang: 'fr_FR', employee_type: 'employee', country_id: await pays(s) }, fiche);
  if (!e) { await s.rpc('hr.employee', 'create', [vals], { context: ctxSociete }); e = await salarieParNom(s, fiche.name); }
  // Compte bancaire fictif, au nom du contact de travail du salarié.
  if (!e.bank_account_id && e.work_contact_id) {
    const num = 'CM21 99999 00000 0000000' + fiche.registration_number.slice(-3) + ' 00 (fictif)';
    try {
      // create() direct échoue sur cisest2 (« missing vals_list ») ; l'enregistrement de l'interface passe.
      const existe = await s.rpc('res.partner.bank', 'search_read', [[['partner_id', '=', e.work_contact_id[0]]]], { fields: ['id'], context: ctxSociete });
      const b = existe.length ? existe[0].id : (await s.rpc('res.partner.bank', 'web_save', [[], { acc_number: num, partner_id: e.work_contact_id[0] }],
        { specification: { id: {} }, context: ctxSociete }))[0].id;
      await s.rpc('hr.employee', 'write', [[e.id], { bank_account_id: b }], { context: ctxSociete });
    } catch (err) { console.log('  compte bancaire non créé pour', fiche.name, ':', String(err.message).slice(0, 120)); }
  }
  return e.id;
}

async function creerContrat(s, employeId, nom, contrat) {
  const dep = await departement(s);
  const deja = await s.rpc('hr.contract', 'search_read', [[['employee_id', '=', employeId], ['state', 'in', ['draft', 'open']]]], { fields: ['id'], context: ctxSociete });
  if (deja.length) return deja[0].id;
  const vals = Object.assign({ name: nom + ' — ' + (contrat.contract_type_id === CDD ? 'CDD' : 'CDI'), employee_id: employeId, company_id: SOCIETE,
    department_id: dep, resource_calendar_id: HORAIRE, structure_type_id: TYPE_STRUCTURE, work_entry_source: 'calendar',
    wage_type: 'monthly', schedule_pay: 'monthly' }, contrat);
  const id = await s.rpc('hr.contract', 'create', [vals], { context: ctxSociete });
  await s.rpc('hr.contract', 'write', [[id], { state: 'open' }], { context: ctxSociete });
  return id;
}

async function creer(s) {
  const ids = [];
  for (const a of AUTRES) {
    const e = await creerSalarie(s, a.fiche);
    const c = await creerContrat(s, e, a.fiche.name, a.contrat);
    ids.push([a.fiche.name, e, c]);
  }
  await s.rafraichirIdsDemo();
  return ids;
}

async function etat(s) {
  const emp = await s.rpc('hr.employee', 'search_read', [[['name', 'ilike', 'DEMO ']]], { fields: ['id', 'name', 'active'], context: ctxSociete });
  const ct = await s.rpc('hr.contract', 'search_read', [[['employee_id.name', 'ilike', 'DEMO ']]], { fields: ['id', 'name', 'state', 'wage'], context: ctxSociete });
  const ps = await s.rpc('hr.payslip', 'search_read', [[['employee_id.name', 'ilike', 'DEMO ']]], { fields: ['id', 'number', 'state', 'payslip_run_id', 'move_id'], context: ctxSociete });
  const lv = await s.rpc('hr.leave', 'search_read', [[['employee_id.name', 'ilike', 'DEMO ']]], { fields: ['id', 'holiday_status_id', 'state', 'request_date_from', 'request_date_to'], context: ctxSociete });
  const lots = await s.rpc('hr.payslip.run', 'search_read', [[['name', 'ilike', '(démo)']]], { fields: ['id', 'name', 'state'], context: ctxSociete });
  return { salaries: emp, contrats: ct, bulletins: ps, conges: lv, lots };
}

// Retire tout ce qui a été créé pour la démonstration. Chaque étape est tolérante : relancer
// nettoyer() reprend là où une étape aurait échoué.
async function nettoyer(s, journal = console.log, { noms = null } = {}) {
  const essayer = async (quoi, f) => { try { const r = await f(); journal('  ✓', quoi, r === undefined ? '' : r); } catch (e) { journal('  ✗', quoi, String(e.message || e).slice(0, 300)); } };
  const cherche = (m, dom, champs = ['id']) => s.rpc(m, 'search_read', [dom], { fields: champs, context: ctxSociete });
  const empIds = (await cherche('hr.employee', noms ? [['name', 'in', noms]] : [['name', 'ilike', 'DEMO ']])).map(e => e.id);
  const bulletins = await cherche('hr.payslip', [['employee_id', 'in', empIds]], ['id', 'state', 'move_id']);
  const lots = noms ? [] : (await cherche('hr.payslip.run', [['name', 'ilike', '(démo)']])).map(r => r.id);
  const bIds = bulletins.map(b => b.id);
  await essayer('e-mails en file des bulletins', async () => {
    const m = await cherche('mail.mail', ['|', '&', ['model', '=', 'hr.payslip'], ['res_id', 'in', bIds], '&', ['model', '=', 'hr.payslip.run'], ['res_id', 'in', lots]]);
    if (m.length) await s.rpc('mail.mail', 'unlink', [m.map(x => x.id)]); return m.length;
  });
  await essayer('écritures brouillon des bulletins', async () => {
    const moves = [...new Set(bulletins.filter(b => b.move_id).map(b => b.move_id[0]))];
    const brouillons = moves.length ? await cherche('account.move', [['id', 'in', moves], ['state', '=', 'draft']]) : [];
    if (brouillons.length) await s.rpc('account.move', 'unlink', [brouillons.map(m => m.id)], { context: { force_delete: true } });
    return brouillons.length + '/' + moves.length;
  });
  await essayer('annulation des bulletins', async () => {
    const a = bulletins.filter(b => !['draft', 'cancel'].includes(b.state)).map(b => b.id);
    if (a.length) await s.rpc('hr.payslip', 'action_payslip_cancel', [a]); return a.length;
  });
  await essayer('suppression des bulletins', async () => { if (bIds.length) await s.rpc('hr.payslip', 'unlink', [bIds]); return bIds.length; });
  await essayer('pièces jointes des bulletins', async () => {
    const at = bIds.length ? await cherche('ir.attachment', [['res_model', '=', 'hr.payslip'], ['res_id', 'in', bIds]]) : [];
    if (at.length) await s.rpc('ir.attachment', 'unlink', [at.map(x => x.id)]); return at.length;
  });
  await essayer('lots', async () => {
    if (lots.length) { try { await s.rpc('hr.payslip.run', 'action_draft', [lots]); } catch (e) {} await s.rpc('hr.payslip.run', 'unlink', [lots]); } return lots.length;
  });
  await essayer('congés', async () => {
    const l = await cherche('hr.leave', [['employee_id', 'in', empIds]], ['id', 'state']);
    const actifs = l.filter(x => x.state !== 'refuse').map(x => x.id);
    if (actifs.length) { try { await s.rpc('hr.leave', 'action_refuse', [actifs]); } catch (e) {} }
    if (l.length) { try { await s.rpc('hr.leave', 'action_reset_confirm', [l.map(x => x.id)]); } catch (e) {} await s.rpc('hr.leave', 'unlink', [l.map(x => x.id)]); }
    return l.length;
  });
  await essayer('allocations', async () => {
    const a = await cherche('hr.leave.allocation', [['employee_id', 'in', empIds]]);
    if (a.length) { try { await s.rpc('hr.leave.allocation', 'action_refuse', [a.map(x => x.id)]); } catch (e) {} await s.rpc('hr.leave.allocation', 'unlink', [a.map(x => x.id)]); }
    return a.length;
  });
  // Une prestation validée (bulletin passé « Fait », vidéos 11 et 12) ne peut être ni modifiée ni supprimée,
  // même par l'administrateur (règle Odoo « only non validated work_entries updated »). Elle retient alors son
  // contrat et son salarié, qui sont archivés au lieu d'être supprimés.
  let validees = 0;
  await essayer('prestations', async () => {
    const w = await cherche('hr.work.entry', [['employee_id', 'in', empIds]], ['id', 'state']);
    const autres = w.filter(x => x.state !== 'validated').map(x => x.id);
    validees = w.length - autres.length;
    if (autres.length) await s.rpc('hr.work.entry', 'unlink', [autres]);
    return autres.length + ' supprimée(s), ' + validees + ' validée(s) conservée(s)';
  });
  const supprimerOuArchiver = async (modele, ids) => {
    if (!ids.length) return 0;
    try { await s.rpc(modele, 'unlink', [ids]); return ids.length + ' supprimé(s)'; }
    catch (e) { if (!validees) throw e; await s.rpc(modele, 'write', [ids, { active: false }]); return ids.length + ' archivé(s) (prestations validées)'; }
  };
  await essayer('contrats', async () => {
    const c = await cherche('hr.contract', [['employee_id', 'in', empIds]]);
    if (c.length) await s.rpc('hr.contract', 'write', [c.map(x => x.id), { state: 'cancel' }]);
    return supprimerOuArchiver('hr.contract', c.map(x => x.id));
  });
  const contacts = (await cherche('hr.employee', [['id', 'in', empIds]], ['work_contact_id'])).filter(e => e.work_contact_id).map(e => e.work_contact_id[0]);
  await essayer('comptes bancaires', async () => {
    const b = contacts.length ? await cherche('res.partner.bank', [['partner_id', 'in', contacts]]) : [];
    if (b.length) { await s.rpc('hr.employee', 'write', [empIds, { bank_account_id: false }]); await s.rpc('res.partner.bank', 'unlink', [b.map(x => x.id)]); }
    return b.length;
  });
  await essayer('salariés', async () => supprimerOuArchiver('hr.employee', empIds));
  await essayer('contacts de travail', async () => {
    if (contacts.length) { try { await s.rpc('res.partner', 'unlink', [contacts]); } catch (e) { await s.rpc('res.partner', 'write', [contacts, { active: false }]); return 'archivés'; } }
    return contacts.length;
  });
  if (!noms) await essayer('département', async () => {
    const d = await cherche('hr.department', [['name', '=', DEPARTEMENT]]);
    if (d.length) await s.rpc('hr.department', 'unlink', [d.map(x => x.id)]); return d.length;
  });
}

module.exports = { SOCIETE, HORAIRE, TYPE_STRUCTURE, CDI, CDD, DEPARTEMENT, LOT, MOIS, FICHE_ALAIN, CONTRAT_ALAIN, AUTRES,
  departement, salarieParNom, creerSalarie, creerContrat, creer, etat, nettoyer, ctxSociete };

if (require.main === module) {
  (async () => {
    const cmd = process.argv[2] || 'etat';
    const s = await Session.ouvrir();
    try {
      if (cmd === 'creer') console.log(JSON.stringify(await creer(s)));
      else if (cmd === 'alain') { const e = await creerSalarie(s, FICHE_ALAIN); console.log('salarié', e, 'contrat', await creerContrat(s, e, 'DEMO Alain', CONTRAT_ALAIN)); }
      else if (cmd === 'nettoyer') await nettoyer(s);
      console.log(JSON.stringify(await etat(s), null, 1));
    } finally { await s.fermer(); }
  })().catch(e => { console.error('ERREUR', e.message || e); process.exit(1); });
}
