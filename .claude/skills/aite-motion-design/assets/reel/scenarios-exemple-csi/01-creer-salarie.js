// Vidéo 01 : créer la fiche d'un salarié (DEMO Alain, fictif), onglet par onglet.
'use strict';
const { cap, fr, D } = require('../commun');
const { pause } = require('../odoo');
const A = D.FICHE_ALAIN;

module.exports = {
  slug: '01-creer-salarie', numero: '01', kicker: 'Paie · Le salarié', titre: 'Créer la fiche d\'un salarié',
  mission: 'Tout ce que la paie, le bulletin et la DIPE lisent sur la fiche : identité, coordonnées, numéros CNPS et NIU, matricule, compte bancaire.',
  voix: {
    ouverture: 'Créer la fiche d\'un salarié. On remplit, onglet par onglet, ce que la paie, le bulletin et la déclaration CNPS vont lire. Le salarié de cette vidéo est fictif.',
    retenir: 'À retenir. Le numéro CNPS se saisit dans Numéro de sécurité sociale, le matricule dans l\'onglet Paie. La case d\'accord et l\'adresse imèl privée commandent l\'envoi du bulletin par imèl. La date d\'ancienneté sert à la prime d\'ancienneté.',
    fin: 'La suite : le contrat de travail, dans la vidéo suivante. Chaque champ est détaillé dans le guide de la paie.',
  },
  retenir: {
    titre: 'La fiche du salarié',
    puces: ['N° CNPS : champ « Numéro de sécurité sociale » ; matricule : onglet Paie, « Numéro d\'enregistrement de l\'employé ».',
      'Envoi du bulletin par e-mail : adresse e-mail privée + case « Accepte le bulletin par e-mail ».',
      '« Date d\'ancienneté » : point de départ de la prime d\'ancienneté (vide : date de début du contrat).'],
    avalider: 'règle de l\'ancienneté (CP-08) et envoi par e-mail (CP-46), par le référent paie',
  },
  preparer: async s => { await D.nettoyer(s, () => {}, { noms: [A.name] }); await s.rafraichirIdsDemo(); },
  etapes: [
    { cle: 'liste', legende: 'Ouvrir l\'application Employés',
      voix: 'Depuis le menu principal, on ouvre l\'application Employés. Une recherche sur le mot démo affiche les salariés fictifs de la démonstration.',
      actions: async s => { await s.menu('Employés'); await s.rechercher('DEMO'); await pause(600); await cap(s, '01_liste_salaries'); } },
    { cle: 'nom', legende: 'Nouvelle fiche : nom et titre du poste',
      voix: 'Le bouton Nouveau ouvre une fiche vide. On saisit le nom, puis le titre du poste : il sera imprimé comme emploi occupé sur le bulletin.',
      actions: async s => {
        await s.clic(s.page.locator('.o_control_panel_main_buttons button, .o-kanban-button-new, .o_list_button_add').filter({ hasText: 'Nouveau' }).first(), { attente: 700 });
        await s.saisir(s.entree('name'), A.name);
        await s.saisir(s.entree('job_title'), A.job_title);
      } },
    { cle: 'pro', legende: 'Coordonnées professionnelles',
      voix: 'Viennent ensuite les coordonnées professionnelles : l\'adresse imèl et le téléphone portable.',
      actions: async s => {
        await s.saisir(s.entree('work_email'), A.work_email);
        await s.saisir(s.entree('mobile_phone'), A.mobile_phone);
      } },
    { cle: 'departement', legende: 'Département et responsable',
      voix: 'À droite, le département, imprimé sur le bulletin, et le responsable du salarié. Le département sert aussi à filtrer les salariés quand on génère un lot de bulletins.',
      actions: async s => {
        await s.many2one('department_id', 'Démonstration');
        await s.many2one('parent_id', 'DEMO Diane');
        await pause(500); await cap(s, '01_fiche_haut');
      } },
    { cle: 'travail', legende: 'Informations professionnelles : horaire et validateurs',
      voix: 'Onglet Informations professionnelles. L\'horaire de travail doit être le même que celui du contrat. Le validateur des congés est la personne qui approuve ses demandes.',
      actions: async s => {
        await s.clic(s.onglet('Informations professionnelles'));
        await s.anneau(s.champ('resource_calendar_id'), 2200); await pause(900);
        await s.anneau(s.champ('leave_manager_id'), 2000); await pause(700);
        await cap(s, '01_onglet_professionnel');
      } },
    { cle: 'prive', legende: 'Informations privées : e-mail et accord',
      voix: 'Onglet Informations privées. L\'adresse imèl privée reçoit le bulletin, à condition de cocher la case Accepte le bulletin par imèl : c\'est l\'accord écrit du salarié.',
      actions: async s => {
        await s.clic(s.onglet('Informations privées'));
        await s.saisir(s.entree('private_email'), A.private_email);
        await s.cocher('x_accord_bulletin_email');
        await s.anneau(s.champ('x_accord_bulletin_email'), 1800); await pause(600);
      } },
    { cle: 'cnps', legende: 'N° CNPS, clé, NIU et date d\'ancienneté',
      voix: 'Le numéro CNPS se saisit dans le champ Numéro de sécurité sociale, suivi de sa clé. Puis le N I U, le prénom pour la déclaration, et la date d\'ancienneté.',
      actions: async s => {
        await s.many2one('country_id', 'Cameroun');
        await s.saisir(s.entree('ssnid'), A.ssnid);
        await s.saisir(s.entree('x_cnps_cle'), A.x_cnps_cle);
        await s.saisir(s.entree('x_niu'), A.x_niu);
        await s.saisir(s.entree('x_prenom'), A.x_prenom);
        await s.date('x_date_anciennete', fr(A.x_date_anciennete));
        await pause(400); await cap(s, '01_onglet_prive_cnps');
      } },
    { cle: 'famille', legende: 'Naissance et situation familiale',
      voix: 'La date de naissance est exigée par la déclaration CNPS. La situation familiale et le nombre d\'enfants se renseignent aussi, même si aucune règle de paie ne les lit aujourd\'hui.',
      actions: async s => {
        await s.date('birthday', fr(A.birthday));
        await s.saisir(s.entree('place_of_birth'), A.place_of_birth);
        await s.selection('gender', 'Masculin');
        await s.selection('marital', 'Marié');
        await s.saisir(s.entree('children'), String(A.children));
        await pause(400); await cap(s, '01_onglet_prive_famille');
      } },
    { cle: 'paie', legende: 'Onglet Paie : nom légal et matricule',
      voix: 'Onglet Paie. Le nom légal est celui du bulletin et de la déclaration. Le matricule se saisit dans Numéro d\'enregistrement de l\'employé.',
      actions: async s => {
        await s.clic(s.onglet('Paie'));
        await s.saisir(s.entree('legal_name'), A.legal_name);
        await s.saisir(s.entree('registration_number'), A.registration_number);
        await pause(400); await cap(s, '01_onglet_paie');
      } },
    { cle: 'enregistrer', legende: 'Enregistrer la fiche',
      voix: 'On enregistre. Le salarié existe : son contact de travail est créé, ce qui permet maintenant de lui ajouter un compte bancaire.',
      actions: async s => { await s.enregistrer(); await pause(600); } },
    { cle: 'banque', legende: 'Ajouter le compte bancaire',
      voix: 'Dans Informations privées, le champ Compte bancaire : on tape le numéro, puis Créer et modifier. Le compte est au nom du salarié. Enregistrer et fermer, puis enregistrer la fiche.',
      actions: async s => {
        await s.clic(s.onglet('Informations privées'));
        await s.saisir(s.entree('bank_account_id'), 'CM21 99999 00000 0000000001 00 (fictif)');
        await pause(900);
        await s.clic(s.page.locator('.o-autocomplete--dropdown-menu li').filter({ hasText: /Créer et modifier/ }).first(), { attente: 900 });
        await pause(600); await cap(s, '01_compte_bancaire', { cible: '.modal-dialog .modal-content' });
        await s.clic(s.page.locator('.modal-footer button').filter({ hasText: /Enregistrer/ }).first(), { attente: 900 });
        await s.enregistrer();
      } },
    { cle: 'fin_fiche', legende: 'La fiche est prête pour le contrat',
      voix: 'La fiche est prête. Le bouton Contrats, en haut, mène au contrat de travail : c\'est l\'objet de la vidéo suivante.',
      actions: async s => {
        await s.page.mouse.wheel(0, -2000); await pause(500);
        await s.rafraichirIdsDemo();
        await s.anneau(s.page.locator('.oe_stat_button').filter({ hasText: 'Contrats' }).first(), 2500);
        await pause(800); await cap(s, '01_fiche_complete');
      } },
  ],
};
