# -*- coding: utf-8 -*-
"""Chargé de relation clientèle — contrôler la provision et les pièces, transmettre.

Sources : docs/dsi/guides/postes/GUIDE_ROLE_CRC.pdf ; libellés relevés dans
views/transfer_request_views.xml (boutons de la bande et leurs conditions
d'affichage), wizards/wizard_crc_transmission_frontdesk_views.xml,
l'assistant « Contrôle de Provision » (capture roles/crc_04_provision.png)
et data/type_transfer_data.xml (pièces d'un « Achat de biens »).
"""

import demo
from ecrans import (liste_transferts, assistant, as_ligne, as_sec, bouton_bande, cell_puce, champ, documents, entete_formulaire, fenetre,
                    info, lien, num, radios, section, vue_fiche, vue_liste, zone)
from moteur import (anneau, cacher, clic, cocher, defiler, etat, fermer, montrer, ouvrir, pause, saisir, survol,
                    valider_ligne, vue)

NOM, MATRICULE, COURRIEL = demo.PERSONNES['crc']

LISTE = liste_transferts('v-liste', 'Transferts à Traiter', demo.file('contrôle CRC'),
                         facette='Mon portefeuille', pager='1-5 / 5', initiale=True)

FEUILLE = (
    entete_formulaire()
    + section('Informations generales', [
        champ('TFR N°', demo.REFERENCE), champ('Agence', demo.AGENCE),
        champ("Donneur d'ordre", demo.CLIENT), champ('Date de soumission', demo.DATE_DEPOT),
        champ('Gestionnaire client', NOM), champ('Compte bancaire', demo.COMPTE)], colonnes=3)
    + section('Informations du transfert', [
        champ("Type d'importation", demo.TYPE_IMPORT), champ('Montant', demo.MONTANT, 'f-montant'),
        champ('Devise', demo.DEVISE), champ('Motif du transfert', demo.MOTIF, 'f-motif'),
        champ('Nom / Name', demo.BENEFICIAIRE), champ('Pays', demo.PAYS_BENEF)], colonnes=3)
    + documents([(i, n, f, 'En attente', 'attente') for i, n, f in demo.PIECES_BIEN],
                colonne_validation='Validation CRC', titre='Documents fournis',
                onglets=['Documents fournis', 'Documents KYC/LCB-FT', 'Documents apurement', "Preuves d'Exécution",
                         'Historique des rejets', 'Historique de traitement'])
)

AVANT = [bouton_bande('b-synth', 'Vue synthèse', 'teal'),
         bouton_bande('b-prov', 'Contrôle de provision', 'texte', 'ok'),
         bouton_bande('b-retour', 'Retour Client', 'orange', 'retour'),
         bouton_bande('b-impr', 'Imprimer', 'blanc', 'imprimer')]
APRES = [bouton_bande('b-synth2', 'Vue synthèse', 'teal'),
         bouton_bande('b-tfd', 'Transmission FrontDesk', 'vert', 'envoi'),
         bouton_bande('b-tchef', 'Transmission Chef Agence', 'marine', 'envoi'),
         bouton_bande('b-retour2', 'Retour Client', 'orange', 'retour'),
         bouton_bande('b-impr2', 'Imprimer', 'blanc', 'imprimer')]

# Une fois le dossier transmis, il n'est plus à l'étape du CRC : ses boutons
# (visibles seulement à l'état « contrôle CRC ») disparaissent de la bande.
TRANSMIS = [bouton_bande('b-synth3', 'Vue synthèse', 'teal'),
            bouton_bande('b-impr3', 'Imprimer', 'blanc', 'imprimer')]

FICHE = vue_fiche('v-fiche', 'Transferts à Traiter', demo.REFERENCE, AVANT, 'contrôle CRC', FEUILLE,
                  boutons_apres=[APRES, TRANSMIS])

PROVISION = assistant(
    'as-prov', 'Contrôle de Provision',
    '<div style="display:grid;grid-template-columns:1fr 1fr;gap:20px">%s%s</div>' % (
        as_ligne('Client', demo.CLIENT), as_ligne('Montant', demo.MONTANT))
    + as_sec('Contrôle de provision (obligatoire)')
    + radios([('r-oui', 'OUI - Provision disponible', False), ('r-non', 'NON - Pas de provision', False),
              ('r-der', 'DÉROGATION', False)])
    + as_sec('Commentaire (obligatoire si NON ou DÉROGATION)')
    + zone('z-prov', 'OBLIGATOIRE si NON : indiquez la raison du rejet. OBLIGATOIRE si DÉROGATION : expliquez la dérogation.')
    + info('<b>Information :</b><br>• <b>OUI</b> : Provision disponible → Vous pourrez transmettre au Chef d\'Agence ou au FrontDesk'
           '<br>• <b>NON</b> : Pas de provision → La demande sera REJETÉE et le client notifié → <b>Commentaire OBLIGATOIRE</b>'
           '<br>• <b>DÉROGATION</b> : Dérogation accordée → <b>Commentaire OBLIGATOIRE</b>'),
    [('as-prov-ok', 'Valider le Contrôle', 'primaire', None), ('as-prov-non', 'Annuler', 'gris', None)], haut=14)

TRANSMISSION = assistant(
    'as-tfd', 'Transmettre directement au FrontDesk',
    info('<b>Transmission au FrontDesk</b><br>Cette action transmet la demande <b>directement au FrontDesk</b> '
         'en sautant l\'étape Chef d\'Agence.')
    + '<div style="height:18px"></div>'
    + zone('z-tfd', 'Indiquez la raison de cette transmission directe (obligatoire)...'),
    [('as-tfd-ok', 'Valider et transmettre', 'primaire', 'ok'), ('as-tfd-non', 'Annuler', 'gris', None)], haut=150)

ECRAN = fenetre(['Tableau de bord', 'Espace Agence', 'Comptes Clients'], demo.AGENCE, NOM[0], [LISTE, FICHE],
                actif='Espace Agence', calques=PROVISION + TRANSMISSION)

SCENARIO = {
    'slug': '02-crc',
    'profil': 'crc',
    'titre': 'Chargé de relation clientèle',
    'kicker': 'Guide vidéo · Agence',
    'mission': 'Contrôler la provision et les pièces d\'une demande, puis la transmettre.',
    'guide': 'Guide du chargé de relation clientèle (PDF)',
    'cartes': [
        ('Contrôler la provision', 'Le compte à débiter couvre-t-il le montant ? Trois réponses : OUI, DÉROGATION, NON.'),
        ('Contrôler les pièces', 'Chaque pièce justificative et chaque document KYC : validé ou rejeté, avec un motif.'),
        ('Transmettre', 'Au chef d\'agence pour arbitrage, ou droit au Front Desk pour un dossier sans difficulté.'),
    ],
    'poste': [
        ('Mission', 'Contrôler la provision et les pièces, puis transmettre'),
        ('Périmètre', 'Les clients de votre portefeuille, dans votre agence'),
        ('Ce qui vous arrive', 'Les demandes et les domiciliations déposées par vos clients'),
        ('Ce qui repart de vous', 'Un dossier contrôlé, vers le chef d\'agence ou le Front Desk — ou renvoyé au client'),
    ],
    'circuit': {
        'actifs': ['crc'],
        'note': 'La demande arrive chez vous <b>dès que le client la soumet</b>. Vous la transmettez au '
                '<b>chef d\'agence</b> pour arbitrage, ou directement au <b>Front Desk</b>.',
    },
    'connexion': {'mode': 'interne', 'matricule': MATRICULE, 'courriel': COURRIEL},
    'ecran': ECRAN,
    'vues_initiales': {'odoo': 'v-liste'},
    'etapes': [
        {'titre': 'Ouvrir sa file de travail',
         'texte': 'Espace Agence, filtre « Mon portefeuille » : vos clients, dans l\'ordre d\'arrivée.',
         'voix': 'Dans Espace Agence, le filtre Mon portefeuille ne garde que vos clients. Ouvrez la demande.',
         'gestes': [anneau('#v-liste-facette', d=1.1), survol('#l-1', decale=0.1), clic('#l-1', fx=0.3),
                    vue('v-fiche')]},
        {'titre': 'Lire le dossier',
         'texte': 'Donneur d\'ordre, bénéficiaire, montant et motif : tout est sur la fiche.',
         'voix': 'La fiche réunit le donneur d\'ordre, le bénéficiaire, le montant et le motif du transfert.',
         'gestes': [pause(0.3), defiler('#v-fiche-defil', -150, d=1.0), anneau('#f-montant', d=1.0),
                    anneau('#f-motif', d=1.0)]},
        {'titre': 'Rendre l\'avis de provision',
         'texte': 'OUI, DÉROGATION ou NON — commentaire obligatoire pour NON et DÉROGATION.',
         'voix': 'Le bouton Contrôle de provision ouvre l\'assistant. Oui, dérogation ou non : '
                 'un commentaire est obligatoire pour non et pour dérogation.',
         'gestes': [clic('#b-prov'), ouvrir('as-prov'), clic('#r-oui', fx=0.06), cocher('#r-oui', avec=True),
                    pause(0.3), clic('#as-prov-ok'), fermer('as-prov'),
                    cacher('#v-fiche-ga', d=0.25), montrer('#v-fiche-gb', y=0, avec=True, decale=0.1),
                    anneau('#b-tfd', d=1.1, decale=0.1)]},
        {'titre': 'Valider les pièces, puis transmettre',
         'texte': 'Chaque pièce se valide ou se rejette ; puis Transmission FrontDesk.',
         'voix': 'Validez chaque pièce justificative. Un rejet demande un motif, et ne rejette pas la demande : '
                 'le client dépose une nouvelle version. Puis transmettez au Front Desk avec un commentaire, '
                 'ou au chef d\'agence quand le dossier demande un arbitrage.',
         'gestes': [defiler('#v-fiche-defil', -560, d=0.9),
                    *valider_ligne('doc-1', d=0.6), *valider_ligne('doc-2', d=0.45), *valider_ligne('doc-3', d=0.45),
                    clic('#b-tfd'), ouvrir('as-tfd'), saisir('z-tfd', 'Provision disponible, pièces conformes.'),
                    clic('#as-tfd-ok'), fermer('as-tfd'),
                    cacher('#v-fiche-gb', d=0.25), montrer('#v-fiche-gc', y=0, avec=True, decale=0.1),
                    etat('#v-fiche-etat', 'Front Desk - Validation Documents', 'teal', avec=True), pause(0.6)]},
    ],
    'retenir': {
        'regle': 'Le contrôle de provision ouvre ou ferme le circuit.',
        'sous': 'Tant qu\'il n\'est pas rendu, aucun bouton de transmission n\'apparaît.',
        'puces': [
            'Un avis NON rejette la demande : le client reçoit le motif par courriel et sur son espace.',
            'Un retour client rouvre le dossier en « À corriger » ; il vous revient dès qu\'il est resoumis.',
            'Vous ne voyez que les dossiers de votre agence.',
        ],
    },
    'voix': {
        'ouverture': 'Chargé de relation clientèle : vous contrôlez la provision et les pièces, puis vous transmettez.',
        'poste': 'Vous suivez les clients de votre portefeuille, dans votre agence. Un dossier contrôlé repart '
                 'vers le chef d\'agence ou le Front Desk, ou revient au client pour correction.',
        'circuit': 'Vous êtes le premier contrôle de la banque : la demande arrive chez vous dès que le client la soumet.',
        'connexion': 'Connectez-vous avec votre matricule et votre mot de passe, puis saisissez le code à six chiffres '
                     'reçu par courriel.',
        'retenir': 'Retenez-le : tant que l\'avis de provision n\'est pas rendu, aucune transmission n\'est possible.',
        'fin': 'Le guide complet du poste détaille chaque écran.',
    },
    'vignette': {'etape': 3, 'apres': 3.8},
}
