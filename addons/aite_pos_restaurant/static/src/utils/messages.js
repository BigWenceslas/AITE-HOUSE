/** Messages de la caisse du restaurant (spécification, parties 1.4 et 1.5).
 *
 * Écrits en français dans le code, comme dans les autres modules AITE. Les
 * refus que le serveur vérifie (ouverture, fermeture, espèces) reviennent
 * aussi de Python, mot pour mot : la caisse affiche alors le message reçu.
 *
 * Typographie : une espace insécable (`ESP`) avant « : » et « ? », à
 * l'intérieur des guillemets et dans « votre code », pour qu'un signe ou un
 * mot ne passe pas seul à la ligne dans les petites fenêtres de la caisse. */

/** Espace insécable. */
const ESP = "\u00a0";

/** Une quantité à l'écran : « 2 », « 1,5 ». */
export function nombre(quantite) {
    const n = Number(quantite) || 0;
    return Number.isInteger(n) ? String(n) : String(Math.round(n * 1000) / 1000).replace(".", ",");
}

export const MESSAGES = {
    R1: "Code inconnu. Retapez votre code.",
    R3:
        "La caisse n'est pas encore ouverte. La caissière ou un chef de salle " +
        "doit l'ouvrir avec son code.",
    R5: "Il faut au moins une personne à table.",
    R4: (table, nom) =>
        `Table ${table}${ESP}: c'est la table de ${nom}. Seuls ${nom}, la caissière ` +
        "ou un chef de salle peuvent la modifier.",
    /** R4 pour une vente sans table (« + ») : elle n'a pas de numéro de table,
     * seulement le numéro de son onglet. */
    R4vente: (numero, nom) =>
        `Vente sans table ${numero}${ESP}: c'est la vente de ${nom}. Seuls ${nom}, ` +
        "la caissière ou un chef de salle peuvent la modifier.",
    R10: `Vous ne pouvez pas encaisser. Appelez la caissière${ESP}: elle tapera son code ici.`,
    R13: "Seul un chef de salle ou le manager ferme la caisse.",
    R14:
        `L'écart de caisse dépasse le maximum autorisé${ESP}: seul le manager peut ` +
        "fermer. Recomptez, ou appelez le manager.",
    R15: "Seul un chef de salle ou le manager peut sortir ou entrer des espèces.",
    R16: "Seul le manager peut rembourser une addition payée.",
    R17: "La vente sans table n'est pas ouverte ici. Ouvrez une table du plan.",
    R19: (table, nom) =>
        `La table ${table} est celle de ${nom}${ESP}: la caissière ou un chef de salle peut ` +
        "réunir ces tables.",
    R21: "Seuls la caissière, le chef de salle et le manager impriment le rapport des ventes.",
    R27: (geste) =>
        `Pas de réseau${ESP}: ${geste} est impossible pour l'instant. Réessayez dans un moment.`,
    R29:
        `Rien n'est parti${ESP}: un autre poste a modifié cette table. Vérifiez ` +
        `l'addition, puis touchez de nouveau «${ESP}J'envoie${ESP}».`,
    R30:
        `Toute l'addition est sélectionnée${ESP}: il n'y a rien à diviser. Encaissez ` +
        "la table directement.",
    // Incrément 4 : annuler ce qui est parti
    R8:
        "Ce code ne peut pas annuler. Il faut celui d'un chef de salle, d'un superviseur " +
        "ou du manager.",
    R9: (quantite, produit) =>
        `Déjà envoyé${ESP}: ${nombre(quantite)} ${produit}. Pour l'annuler, un chef de salle ` +
        "tape son code.",
    R24: "Écrivez en quelques mots pourquoi.",
    R26: "Ce produit vient d'être annulé sur un autre poste. Rien n'a changé ici.",
    /** Le filet du modèle : une quantité négative hors remboursement (revue
     * de l'incrément 4 ; texte que la spécification ne donne pas). */
    quantiteNegative: `Pas de quantité négative sur une addition${ESP}: pour retirer un produit, touchez ⌫.`,
    // Incrément 5 : les produits épuisés (titre `TITRES.produitEpuise`)
    /** Une imprimante de préparation n'a pas répondu (une seule alerte,
     * même pour plusieurs exemplaires ou plusieurs imprimantes). */
    // `adresses` : les Epson dont la tablette doit accepter le certificat
    // (Odoo servi en https ; relecture de 18.0.1.0.14).
    bonNonImprime: (noms, adresses = []) =>
        `${noms.length > 1 ? "Les imprimantes" : "L'imprimante"} ${noms
            .map((nom) => `«${ESP}${nom}${ESP}»`)
            .join(", ")} n'${noms.length > 1 ? "ont" : "a"} pas répondu${ESP}: le bon n'est pas ` +
        `sorti. La commande est enregistrée comme envoyée${ESP}: prévenez le poste de vive voix, ` +
        `puis vérifiez que l'imprimante est allumée et reliée au réseau.` +
        (adresses.length
            ? ` Odoo est ouvert en https${ESP}: si c'est la première fois sur cette tablette, ` +
              `ouvrez une fois ${adresses.map((ip) => "https://" + ip).join(", ")} dans le ` +
              `navigateur et acceptez le certificat de l'imprimante, puis revenez à la caisse.`
            : ""),
    // Plusieurs groupes sur une même table (demande du Messager).
    R32: (table) =>
        `La table ${table} a déjà 4 groupes. Encaissez un groupe avant d'en ouvrir un autre.`,
    R33: (table) => `Ce groupe est déjà à la table ${table}.`,
    // Rapport avant fermeture (18.0.1.0.26) : il vient du serveur.
    // Une addition dont des produits n'ont jamais atteint le serveur ne
    // s'annule pas sans réseau : la trace « Annulée sans envoi » serait
    // perdue (18.0.1.0.26, contrôle du 20/12/2026).
    annulationHorsLigne: (table) =>
        `Pas de réseau${ESP}: la table ${table} n'est pas annulée. Ses produits doivent ` +
        "d'abord arriver au serveur. Réessayez quand le réseau revient.",
    rapportHorsLigne:
        `Pas de réseau${ESP}: le rapport avant fermeture vient du serveur. Réessayez ` +
        "quand le réseau revient.",
    R11: (produit) =>
        `Plus de ${produit} en stock. Si la bouteille est bien là, demandez au manager ` +
        `d'enregistrer l'entrée de stock${ESP}: la vente repassera aussitôt.`,
};

export const TITRES = {
    table: (numero) => `Table ${numero} — votre${ESP}code`,
    ouvrir: "Votre code pour ouvrir la caisse",
    encaisser: "Code de la personne qui encaisse",
    fermer: "Votre code pour fermer la caisse",
    especes: "Votre code — entrée ou sortie d'espèces",
    commandes: "Votre code — liste des commandes",
    rapport: "Votre code — rapport des ventes",
    rapportFermeture: "Votre code — rapport avant fermeture",
    prendreLaMain: `Qui prend la main${ESP}? Tapez votre code`,
    // Garder l'employé identifié (demande du Messager du 19/12/2026) : un
    // geste de responsable avec une identification gardée redemande le code.
    rembourser: "Votre code — rembourser",
    ardoise: "Votre code — ardoise",
    personnes: (numero) => `Table ${numero} — combien de personnes${ESP}?`,
    /** La table a plusieurs groupes (« 12 », « 12B ») : lequel ouvrir. */
    quelGroupe: (numero) => `Table ${numero} — quel groupe${ESP}?`,
    /** Une vente sans table (« + ») : le numéro de son onglet. */
    venteSansTable: (numero) => `Vente sans table ${numero} — votre${ESP}code`,
    // Incrément 4 : la fenêtre d'annulation
    annulerProduit: (produit, table) => `Annuler ${produit} — table ${table}`,
    annulerTable: (table) => `Annuler la table ${table}`,
    annulerTables: (liste) => `Annuler les tables encore ouvertes${ESP}: ${liste}`,
    /** Le filet du modèle (set_quantity) : titre de la fenêtre d'Odoo. */
    produitDejaEnvoye: "Produit déjà envoyé",
    quantiteNegative: "Quantité négative",
    fermerLaCaisse: "Fermer la caisse",
    // Incrément 5 : R11 (REST-19 critère 1)
    produitEpuise: "Produit épuisé",
    /** La fenêtre des additions d'une table divisée (constat du client). */
    additions: (table) => `Les additions de la table ${table}`,
    /** La même fenêtre quand aucune addition n'est plus sur une table
     * (l'origine payée) : les noms des additions. */
    additionsSansTable: (noms) => `Les additions ${noms.join(", ")}`,
    /** Partager à parts égales (demande du Messager). */
    combienPaient: `Combien de personnes paient${ESP}?`,
    bonNonImprime: "Bon non imprimé",
};

export const TEXTES = {
    // Rapport avant fermeture (18.0.1.0.26)
    rapportAvantFermeture: "Rapport avant fermeture",
    rapportFermetureTitre: (session) =>
        session ? `Rapport avant fermeture — ${session}` : "Rapport avant fermeture",
    imprimerLeRapport: "J'imprime le rapport",
    fermerLeRapport: "Fermer",
    planEtat: "Touchez une table, puis tapez votre code.",
    // Garder l'employé identifié (demande du Messager du 19/12/2026) : sur le
    // plan, le nom de l'employé gardé (le toucher : un autre prend la main),
    // la phrase et le cadenas.
    planIdentifie: "touchez une table, sans code.",
    planNomTitre: "Un autre employé ? Touchez ici et tapez votre code",
    verrouiller: "Verrouiller",
    verrouillerTitre: "Verrouiller la tablette : le code sera redemandé",
    codeRedemande: "Ce geste demande de retaper le code.",
    caisseFermee:
        "La caisse est fermée. La caissière ou un chef de salle tape son code pour l'ouvrir.",
    ouvrirLaCaisse: "Ouvrir la caisse",
    neSaitPasEncaisser: (nom) =>
        `${nom} ne peut pas encaisser${ESP}: la caissière tape son code ici.`,
    // « Envoyé : Pizzas × 1, Bière × 2. » : le nom de la famille est repris
    // tel quel ; la forme « famille × quantité » ne demande aucun accord
    // (« 1 Pizzas, 2 Bière » ne s'accordait pas : recette).
    familleQuantite: (famille, quantite) => `${famille}${ESP}×${ESP}${quantite}`,
    envoye: (compte) => `Envoyé${ESP}: ${compte}.`,
    /** « J'envoie » quand une imprimante de préparation n'a pas répondu : la
     * notification ne dit pas seulement « Envoyé » (relecture de 18.0.1.0.13). */
    envoyeSansBon: (compte, noms) =>
        `Envoyé${ESP}: ${compte}, mais ${noms.length > 1 ? "les bons" : "le bon"} ` +
        `${noms.map((nom) => `«${ESP}${nom}${ESP}»`).join(", ")} ` +
        `${noms.length > 1 ? "ne sont pas sortis" : "n'est pas sorti"}${ESP}: prévenez de vive voix.`,
    retour: "Retour",
    // Incrément 3 : la table
    neufEtPlus: "9 et plus",
    valider: "Valider",
    personnes: (nombre) => (nombre === 1 || nombre === 0 ? `${nombre} personne` : `${nombre} personnes`),
    addition: "Addition",
    diviser: "Diviser l'addition",
    deplacer: "Déplacer ou réunir",
    annulerLaTable: "Annuler la table",
    // Plusieurs groupes sur une même table (demande du Messager).
    nouveauGroupe: "Nouveau groupe à cette table",
    /** Sur un groupe (« 12B »), « Annuler la table » dit ce qu'il annule. */
    annulerCeGroupe: "Annuler ce groupe",
    groupeOuvert: (nom) => `Nouveau groupe${ESP}: table ${nom}. Saisissez sa commande.`,
    /** Un bouton de la fenêtre « quel groupe ? » : « 3 articles · 12 500 FCFA »,
     * « 1 article · 2 500 FCFA », « Aucun produit ». Le montant arrive au
     * format de la caisse. */
    groupeDetail: (articles, montant) => {
        if (!(articles > 0)) {
            return "Aucun produit";
        }
        const compte = articles === 1 ? "1 article" : `${nombre(articles)} articles`;
        return `${compte} · ${montant}`;
    },
    /** Les deux premiers produits du groupe, puis « … » s'il y en a d'autres. */
    groupeProduits: (noms) =>
        noms.length > 2 ? `${noms.slice(0, 2).join(", ")}, …` : noms.join(", "),
    creerLaPart: "Créer l'addition à part",
    // « Addition » sur une table divisée : toutes les additions ouvertes.
    additionsOuvertes: (nombreDAdditions) =>
        nombreDAdditions > 1
            ? `${nombreDAdditions} additions encore ouvertes, une par ticket.`
            : "1 addition encore ouverte.",
    /** Une imprimante tombée en panne en cours de route : les tickets déjà
     * partis ne sont pas repris dans la fenêtre. */
    additionsDejaImprimees: (nombre) =>
        nombre > 1
            ? `${nombre} additions déjà imprimées ne sont pas reprises ici.`
            : "1 addition déjà imprimée n'est pas reprise ici.",
    totalDesAdditions: "Total des additions",
    imprimerLesAdditions: "J'imprime les additions",
    table: (numero) => `Table ${numero}`,
    venteSansTable: "Vente sans table",
    ouvertePar: (nom) => `ouverte par ${nom}`,
    // Incrément 4 : annuler ce qui est parti
    dejaEnvoye: (quantite) => `Déjà envoyé${ESP}: ${nombre(quantite)}.`,
    dejaEnvoyeListe: (liste) => `Déjà envoyé${ESP}: ${liste}`,
    /** « 2 Coca-Cola, 1 Water ». */
    envoi: (quantite, produit) => `${nombre(quantite)} ${produit}`,
    combien: `Combien${ESP}?`,
    tout: (quantite) => `${nombre(quantite)} (tout)`,
    codeChef: "Code d'un chef de salle",
    pourquoi: `Pourquoi${ESP}?`,
    precision: "Précision",
    annulationFaite: (quantite, produit, nom) =>
        `Annulation faite${ESP}: ${nombre(quantite)} ${produit}, par ${nom}.`,
    bonEnvoye: "Bon d'annulation envoyé.",
    /** À la fermeture, des tables encore ouvertes (une seule : au singulier). */
    tablesOuvertes: (nombreDeTables, liste) =>
        nombreDeTables === 1
            ? `1 table est encore ouverte${ESP}: ${liste}. Encaissez-la, ou annulez-la avec ` +
              "un motif, avant de fermer."
            : `${nombreDeTables} tables sont encore ouvertes${ESP}: ${liste}. Encaissez-les, ` +
              "ou annulez-les avec un motif, avant de fermer.",
    voirLesTables: "Voir les tables",
    annulerCesTables: "Annuler ces tables",
    // Revue de 6b : la fenêtre de fermeture d'Odoo dit comme le menu ≡.
    especes: "Entrée ou sortie d'espèces",
    mouvementsEspeces: "Entrées et sorties d'espèces",
    /** « 0 commande : », « 1 commande : », « 6 commandes : ». */
    commandes: (nombreDeCommandes) =>
        nombreDeCommandes > 1
            ? `${nombreDeCommandes} commandes${ESP}:`
            : `${nombreDeCommandes} commande${ESP}:`,
    annuler: "annuler",
    // Incrément 5 : la légende du plan (partie 1.4), une partie par couleur
    // (la feuille de style pose une pastille de la couleur devant chacune).
    // `groupes` (réglage « Plusieurs groupes sur une même table » coché) : une
    // partie de plus, dont la pastille est le « ×2 » du plan lui-même.
    // `couleurs` (réglage « Une couleur par envoi » coché) : le blanc d'une
    // table ouverte sans envoi, les six couleurs des envois (numérotées, dans
    // leur ordre) et le cadre noir du délai remplacent le vert et l'orange.
    legendeParties: (delai, groupes = false, couleurs = false) => [
        { cle: "libre", texte: `Gris${ESP}: libre` },
        ...(couleurs
            ? [
                  { cle: "envoi-0", texte: `Blanc${ESP}: ouverte, rien d'envoyé` },
                  { cle: "envois", couleurs: [1, 2, 3, 4, 5, 6], texte: `${ESP}: une couleur par envoi` },
                  {
                      cle: "cadre",
                      texte: `Cadre noir${ESP}: ouverte depuis plus de ${delai}${ESP}min, proposez l'addition`,
                  },
              ]
            : [
                  { cle: "vert", texte: `Vert${ESP}: ouverte` },
                  {
                      cle: "orange",
                      texte: `Orange${ESP}: ouverte depuis plus de ${delai}${ESP}min, proposez l'addition`,
                  },
              ]),
        { cle: "pastille", texte: `Pastille rouge${ESP}: pas encore envoyé` },
        ...(groupes ? [{ cle: "groupes", pastille: "×2", texte: TEXTES.legendeGroupes }] : []),
    ],
    /** La suite de la pastille « ×2 » de la légende : « ×2 : deux groupes à la
     * table ». */
    legendeGroupes: `${ESP}: deux groupes`,
    /** « Gris : libre · Vert : ouverte · Orange : … · Pastille rouge : … »
     * (et « · ×2 : deux groupes » avec `groupes` ; avec `couleurs` :
     * « Blanc : … · 123456 : une couleur par envoi · Cadre noir : … »). */
    legende: (delai, groupes = false, couleurs = false) =>
        TEXTES.legendeParties(delai, groupes, couleurs)
            .map(
                (partie) =>
                    `${partie.pastille || (partie.couleurs || []).join("")}${partie.texte}`
            )
            .join(" · "),
    // Partager à parts égales (demande du Messager : « diviser la facture à
    // part égale par le nombre de personnes qui doivent payer »). Les
    // montants arrivent au format de la caisse (« 33 333 FCFA »).
    partager: "Partager à parts égales",
    plusDePersonnes: "Plus",
    chaquePersonne: (montant) =>
        `Chaque personne paiera ${montant}${ESP}; le dernier paie ce qui reste.`,
    /** Avec l'arrondi des espèces, les parts peuvent différer d'un pas. */
    chaquePersonneEntre: (min, max) =>
        `Chaque personne paiera entre ${min} et ${max}${ESP}; le dernier paie ce qui reste.`,
    /** Des paiements sont déjà faits : le partage porte sur le reste dû. */
    resteAPartager: (montant) => `Reste dû partagé${ESP}: ${montant}.`,
    part: (rang, nombre, montant) => `Part ${rang} sur ${nombre}${ESP}: ${montant}`,
    /** La dernière part, quand l'arrondi des espèces la change. */
    partEspeces: (rang, nombre, montant, especes) =>
        `Part ${rang} sur ${nombre}${ESP}: ${montant} (${especes} en espèces)`,
    /** Une part intermédiaire payée en espèces au-delà de la part. */
    monnaieARendre: (montant) => `Monnaie à rendre${ESP}: ${montant}`,
    /** « Valider » refusé : de la monnaie à rendre au-delà des espèces
     * payées (utils/monnaie.js). */
    monnaieHorsEspecesTitre: "La monnaie se rend en espèces",
    monnaieHorsEspeces: (monnaie, mode) =>
        `Monnaie à rendre${ESP}: ${monnaie}. Odoo la sort du tiroir des Espèces, ` +
        `mais elle vient d'un paiement sur «${ESP}${mode}${ESP}». ` +
        `Sur «${ESP}${mode}${ESP}», tapez le montant restant dû, pas le billet ` +
        "donné par le client. Si le client paie en espèces, touchez Espèces.",
    partsReglees: (nombre) => `Les ${nombre} parts sont encaissées. Validez le paiement.`,
    additionReglee: "Toute l'addition est encaissée. Validez le paiement.",
    annulerLePartage: "Annuler le partage",
    /** Sous les paiements, sur le ticket. */
    partagee: (nombre) => `Partagée en ${nombre} parts égales`,
    // Les bons de préparation (18.0.1.0.13).
    bonSurPlace: "Sur place",
    bonAEmporter: "À emporter",
    bonVersAEmporter: "Sur place → À emporter",
    bonVersSurPlace: "À emporter → Sur place",
    bonPar: (nom) => `Par${ESP}: ${nom}`,
    bonNouveau: "Nouveau",
    bonAnnule: "Annulé",
    bonNote: "Note",
    bonNoteGenerale: "Note générale",
    bonNoteRetiree: "(note retirée)",
    /** La note d'un plat déjà parti, effacée (relecture de 18.0.1.0.13). */
    bonNoteRetireeDe: (ancienne) => `Note retirée${ESP}: ${ancienne}`,
    exemplaire: (rang, total) => `Exemplaire ${rang}/${total}`,
    // Les familles de la carte (18.0.1.0.14).
    /** Sur l'addition groupée, la fin de chaque famille. */
    sousTotal: (famille) => `Sous-total ${famille}${ESP}: `,
    /** La rubrique des produits sans famille, du pourboire et des remises. */
    familleAutres: "Autres",
    /** Le compte de « J'envoie » pour les plats sans famille. */
    sansFamille: "Sans famille",
    /** « 35 min » ; à partir d'une heure, « 1 h 05 ». */
    duree: (minutes) => {
        if (minutes < 60) {
            return `${minutes} min`;
        }
        const heures = Math.floor(minutes / 60);
        return `${heures} h ${String(minutes % 60).padStart(2, "0")}`;
    },
};
