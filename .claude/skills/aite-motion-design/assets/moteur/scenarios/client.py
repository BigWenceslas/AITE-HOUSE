# -*- coding: utf-8 -*-
"""Espace Client — déposer une demande, joindre ses pièces, suivre son dossier.

Sources : docs/dsi/guides/GUIDE_ESPACE_CLIENT.pdf ; libellés relevés dans
views/portal_templates.xml (accueil, formulaire en cinq écrans, « Précédent »
/ « Suivant » / « Enregistrer le brouillon », « Documents à fournir »,
« Enregistrer les documents », « Soumettre la demande », colonnes et statuts
de « Mes transferts ») et views/auth_login_templates.xml (connexion client).
"""

import demo
from ecrans import ICONES, e, p_accueil, p_champ, p_ecran, p_etapes, p_liste, p_vue, portail, puce, valeur_inline
from moteur import anneau, animer, choisir, cacher, clic, classe, etat, montrer, pause, saisir, vue

ACCUEIL = p_accueil('p-accueil', demo.CLIENT, [
    ('t-transferts', '8', 'Mes transferts', 'Créer et suivre vos demandes', 'echange'),
    ('t-domi', '2', 'Mes domiciliations', 'Dossiers biens & services', 'document'),
    ('t-benef', '3', 'Mes bénéficiaires', 'Gérer vos bénéficiaires', 'personnes'),
], initiale=True)


def grille(*champs):
    return '<div class="p-grille">%s</div>' % ''.join(champs)


ECRANS = (
    p_ecran('e1', "1. Informations générales et donneur d'ordre", grille(
        p_champ('Agence', 'f-agence', valeur=demo.AGENCE),
        p_champ("Donneur d'ordre", 'f-donneur', valeur=demo.CLIENT),
        p_champ('Compte bancaire à débiter', 'f-compte', '— Sélectionner —'),
        p_champ('Résident', 'f-resident', valeur='OUI / YES')), initiale=True)
    + p_ecran('e2', '2. Identité du bénéficiaire / Identification of the beneficiary', grille(
        p_champ('Bénéficiaire', 'f-benef', '— Sélectionner —'),
        p_champ('Ville', 'f-ville', '—'),
        p_champ('Pays', 'f-pays', '—'),
        p_champ('Rue', 'f-rue', '—')))
    + p_ecran('e3', "3. Banque du bénéficiaire / Beneficiary's bank", grille(
        p_champ('Compte bancaire du bénéficiaire', 'f-cpt-benef', '— Sélectionner —'),
        p_champ('SWIFT / BIC', 'f-swift', '—'),
        p_champ('IBAN', 'f-iban', '—'),
        p_champ('Nom de la banque du bénéficiaire', 'f-banque', '—')))
    + p_ecran('e4', '4. Informations du transfert', grille(
        p_champ("Type d'importation", 'f-type', '— Sélectionner —'),
        p_champ('Motif du transfert', 'f-motif', '— Sélectionner —'),
        p_champ('Dossier de domiciliation de biens', 'f-domi', '— Sélectionner un dossier validé —'),
        p_champ('Montant', 'f-montant', ''),
        p_champ('Devise', 'f-devise', '—'),
        p_champ('Frais supportés par', 'f-frais', '—')))
    + p_ecran('e5', '5. Récapitulatif de la demande',
              '<div class="recap">%s</div>' % ''.join(
                  '<div><div class="l">%s</div><div class="v">%s</div></div>' % (e(l), e(v)) for l, v in [
                      ("Donneur d'ordre", demo.CLIENT), ('Compte à débiter', demo.COMPTE),
                      ('Bénéficiaire', demo.BENEFICIAIRE), ('Pays', demo.PAYS_BENEF),
                      ('Motif du transfert', demo.MOTIF), ('Domiciliation', demo.DOMICILIATION),
                      ('Montant', demo.MONTANT), ('Frais supportés par', 'OUR — Donneur d\'ordre')]))
)

PIED = ('<div class="p-pied"><span class="bp secondaire" id="b-prec">Précédent</span>'
        '<span class="bp primaire" id="b-suiv">Suivant</span>'
        '<span class="bp vert masque" id="b-brouillon" style="position:absolute;right:0">Enregistrer le brouillon</span></div>')

FORMULAIRE = p_vue('p-form', '<div class="p-titre">Nouvelle demande</div>' + p_etapes('et')
                   + '<div class="p-form">%s%s</div>' % (ECRANS, PIED))

PIECES = ''.join(
    '<div class="ligne-fichier" id="%s" style="grid-template-columns:1fr 390px 150px"><span>%s</span>'
    '<span class="fic" id="%s-fic">%s%s</span><span>%s</span></div>'
    # L'icône garde sa taille, quelle que soit la longueur du nom de fichier.
    % (i, e(n), i, ICONES['telecharger'].replace('<svg', '<svg width="22" height="22" style="flex:none"'),
       valeur_inline(i + '-nom'),
       puce('Manquant', 'gris', i + '-etat'))
    for i, n, _ in demo.PIECES_BIEN)

DOSSIER = p_vue('p-dossier', (
    '<div style="display:flex;align-items:center;gap:20px"><div class="p-titre">%s</div>%s</div>'
    '<div class="p-form" style="height:auto;padding-bottom:34px">'
    '<div class="onglets"><span class="onglet actif">Documents à fournir</span><span class="onglet">Documents KYC</span></div>'
    '<div style="font-size:19px;color:#3E4F60;margin-bottom:10px">Pièces exigées pour le motif « %s » :</div>%s'
    '<div style="display:flex;gap:14px;margin-top:26px">'
    '<span class="bp primaire" id="b-enreg-docs">Enregistrer les documents</span>'
    '<span class="bp vert" id="b-soumettre">Soumettre la demande</span></div></div>')
    % (demo.REFERENCE, puce('Brouillon', 'gris', 'dossier-etat'), e(demo.MOTIF), PIECES))

LISTE = p_vue('p-liste', '<div class="p-titre">Mes transferts</div>' + p_liste([
    ('m-1', demo.REFERENCE, '07/10/2026', demo.BENEFICIAIRE, demo.MONTANT, 'En cours', 'teal', False),
    ('m-2', 'TRF0000131', '—', demo.BENEFICIAIRE, '$ 2 150,00', 'Brouillon', 'gris', True),
    ('m-3', 'TRF0000109', '22/09/2026', 'NORD OUTILLAGE SAS', '€ 3 900,00', 'À corriger', 'orange', False),
    ('m-4', 'TRF0000097', '14/09/2026', demo.BENEFICIAIRE, '$ 8 400,00', 'Relance', 'orange', False),
    ('m-5', 'TRF0000088', '02/09/2026', 'NORD OUTILLAGE SAS', '€ 5 000,00', 'Accepté', 'vert', False),
]))

ECRAN = portail([ACCUEIL, FORMULAIRE, DOSSIER, LISTE], demo.CLIENT)


def suivant(n):
    """Passe de l'écran n à l'écran n+1 du formulaire."""
    return [clic('#b-suiv', d=0.5),
            classe('#et-%d' % (n - 1), ajouter=['fait'], retirer=['actif'], avec=True, decale=0.6),
            classe('#et-%d' % n, ajouter=['actif'], avec=True),
            animer('#et-rail', {'scaleX': (n - 1) / 4.0}, {'scaleX': n / 4.0}, d=0.5, avec=True),
            vue('e%d' % (n + 1), groupe='form', avec=True)]


SCENARIO = {
    'slug': '01-client',
    'profil': 'client',
    'titre': "L'Espace Client",
    'kicker': 'Guide vidéo · Clients de la banque',
    'mission': 'Déposer une demande de transfert, suivre son traitement, tenir ses bénéficiaires et ses domiciliations.',
    'guide': "Espace Client — guide de l'utilisateur (PDF)",
    'poste_kicker': '1 · Objectif de ce guide',
    'poste_titre': "Votre espace en un coup d'œil",
    'cartes': [
        ('Déposer', 'Vos demandes de transfert, avec leurs pièces justificatives.'),
        ('Suivre', "L'avancement de chaque dossier, jusqu'à son exécution."),
        ('Consulter', 'Vos domiciliations, leur solde, et vos bénéficiaires.'),
    ],
    'poste': [
        ('Votre espace', 'Déposer, compléter et suivre vos demandes de transfert international'),
        ('Votre identifiant', 'Votre matricule client, du type CL00001 — pas votre adresse e-mail'),
        ('Votre interlocuteur', 'Votre gestionnaire, chargé de relation clientèle dans votre agence'),
        ('Ce que vous retrouvez', 'Vos transferts, vos domiciliations, vos bénéficiaires et vos pièces'),
    ],
    'circuit': {
        'actifs': ['client'],
        'progres': 'tout',
        'titre': 'Le parcours de votre demande',
        'note': 'Vous <b>déposez</b> la demande ; la banque l\'instruit, de votre gestionnaire jusqu\'à '
                'l\'exécution du virement — et vous <b>suivez chaque étape</b> depuis votre espace.',
    },
    'connexion': {'mode': 'client', 'matricule': demo.CLIENT_MATRICULE, 'courriel': demo.CLIENT_COURRIEL},
    'ecran': ECRAN,
    'vues_initiales': {'portail': 'p-accueil', 'form': 'e1'},
    'etapes': [
        {'titre': 'Créer une demande',
         'texte': '« Nouvelle demande » depuis l\'accueil de votre espace.',
         'voix': 'Depuis l\'accueil de votre espace, le bouton Nouvelle demande ouvre le formulaire.',
         'gestes': [anneau('#t-transferts', d=1.0), clic('#p-accueil-nouvelle'), vue('p-form', groupe='portail')]},
        {'titre': 'Le donneur d\'ordre, le bénéficiaire, les banques',
         'texte': 'Cinq écrans courts ; « Précédent » permet de revenir à tout moment.',
         'voix': 'La saisie tient en cinq écrans courts. Choisissez le compte à débiter, puis le bénéficiaire '
                 'et son compte : sa banque se remplit d\'elle-même.',
         'gestes': [clic('#f-compte', fx=0.3), choisir('f-compte', demo.COMPTE)]
                   + suivant(1)
                   + [clic('#f-benef', fx=0.3), choisir('f-benef', demo.BENEFICIAIRE),
                      choisir('f-ville', demo.VILLE_BENEF, avec=True), choisir('f-pays', demo.PAYS_BENEF, avec=True),
                      choisir('f-rue', demo.RUE_BENEF, avec=True)]
                   + suivant(2)
                   + [clic('#f-cpt-benef', fx=0.3), choisir('f-cpt-benef', demo.IBAN_BENEF),
                      choisir('f-swift', demo.BIC_BENEF, avec=True), choisir('f-iban', demo.IBAN_BENEF, avec=True),
                      choisir('f-banque', demo.BANQUE_BENEF, avec=True)]},
        {'titre': 'Le transfert, puis le récapitulatif',
         'texte': 'Le motif fixe les pièces à fournir ; un BIEN exige une domiciliation validée.',
         'voix': 'Indiquez le type d\'importation et le motif : il détermine les pièces à fournir. Pour un bien, '
                 'choisissez votre domiciliation validée, puis saisissez le montant et la devise. Le récapitulatif '
                 'reprend tout ; la demande s\'enregistre en brouillon.',
         'gestes': suivant(3)
                   + [clic('#f-type', fx=0.3), choisir('f-type', 'BIEN'),
                      clic('#f-motif', fx=0.3), choisir('f-motif', demo.MOTIF),
                      clic('#f-domi', fx=0.3), choisir('f-domi', demo.DOMICILIATION),
                      clic('#f-montant', fx=0.3), saisir('f-montant', '6 300,00'),
                      choisir('f-devise', 'USD'), choisir('f-frais', "OUR — Donneur d'ordre", avec=True)]
                   + suivant(4)
                   + [cacher('#b-suiv', d=0.2), montrer('#b-brouillon', y=0, avec=True),
                      pause(0.6), clic('#b-brouillon'), vue('p-dossier', groupe='portail')]},
        {'titre': 'Joindre les pièces, puis soumettre',
         'texte': 'Chaque pièce exigée se dépose ici ; « Soumettre la demande » l\'envoie à la banque.',
         'voix': 'Déposez chaque pièce exigée : un PDF, une image ou un document bureautique. Enregistrez les '
                 'documents, puis soumettez la demande : elle part chez votre gestionnaire, et son statut passe à En cours.',
         'gestes': [clic('#doc-1-fic', fx=0.2, d=0.6),
                    choisir('doc-1-nom', 'proforma_euro_supplies.pdf'), etat('#doc-1-etat', 'Fourni', 'vert'),
                    clic('#doc-2-fic', fx=0.2, d=0.45), choisir('doc-2-nom', 'contrat_2026_014.pdf'),
                    etat('#doc-2-etat', 'Fourni', 'vert'),
                    clic('#doc-3-fic', fx=0.2, d=0.45), choisir('doc-3-nom', 'di_2026_7781.pdf'),
                    etat('#doc-3-etat', 'Fourni', 'vert'),
                    clic('#b-enreg-docs'), clic('#b-soumettre'), etat('#dossier-etat', 'En cours', 'teal'),
                    pause(0.8)]},
        {'titre': 'Suivre son dossier',
         'texte': 'Brouillon, En cours, À corriger, Relance, Accepté ou Rejeté : le statut dit tout.',
         'voix': 'Dans Mes transferts, le statut dit où en est chaque dossier. À corriger : votre gestionnaire '
                 'vous l\'a renvoyé, le motif est sur la fiche. Un brouillon jamais soumis peut être supprimé.',
         'gestes': [vue('p-liste', groupe='portail'), anneau('#m-1-etat', d=0.9), anneau('#m-3-etat', d=1.1),
                    anneau('#m-4-etat', d=0.9), anneau('#m-5-etat', d=0.9), anneau('#m-2-suppr', d=1.2)]},
    ],
    'retenir': {
        'kicker': 'À retenir',
        'regle': 'Une demande soumise ne se modifie plus et ne se supprime plus.',
        'sous': 'Tant qu\'elle est au statut Brouillon, vous pouvez la corriger — ou la supprimer.',
        'puces': [
            'Vous vous connectez avec votre matricule client, jamais avec votre adresse e-mail.',
            'Un bénéficiaire doit être contrôlé par votre gestionnaire avant que la demande n\'aboutisse.',
            'Après une période d\'inactivité, la session expire : reconnectez-vous, rien n\'est perdu.',
        ],
    },
    'voix': {
        'ouverture': 'L\'Espace Client : vos transferts internationaux, déposés et suivis sans vous déplacer en agence.',
        'poste': 'Votre espace réunit vos demandes, vos domiciliations et vos bénéficiaires. Votre interlocuteur reste '
                 'votre gestionnaire, dans votre agence.',
        'circuit': 'Vous déposez la demande ; la banque l\'instruit jusqu\'à l\'exécution du virement, et vous suivez '
                   'chaque étape.',
        'connexion': 'Connectez-vous avec votre matricule client et votre mot de passe, puis saisissez le code à six '
                     'chiffres reçu par courriel.',
        'retenir': 'Retenez-le : une demande soumise ne se modifie plus. Tant qu\'elle est en brouillon, vous pouvez '
                   'la corriger, ou la supprimer.',
        'fin': 'Le guide de l\'Espace Client détaille chaque écran.',
    },
    'vignette': {'etape': 1, 'apres': 2.15},
}
